import json
from datetime import timedelta
import os
from unittest import skipUnless

from django.contrib.auth import get_user_model
from django.db import connection
from django.test import TestCase, TransactionTestCase
from django.urls import reverse
from django.utils import timezone

from gastos_diarios.models import NumeroAutorizado
from usuarios.models import PerfilAccesoUsuario, RolSistema

from .models import ConfiguracionSolicitudes, SolicitudPresupuesto
from .services import asignar_siguiente_vendedor, vendedores_pool
from .spam import clasificar_spam

User = get_user_model()

SECRET = 'testsecret'


class BaseSolicitudesTest(TestCase):
    def setUp(self):
        os.environ['SOLICITUDES_BOT_SECRET'] = SECRET
        self.rol_vendedor = RolSistema.objects.create(
            nombre='Vendedor', codigo='vendedor', acceso_total=False, activo=True,
        )

    def crear_vendedor(self, username, email=None, numero=None):
        email = email if email is not None else f'{username}@akun.com'
        user = User.objects.create_user(username=username, email=email, password='x')
        perfil = PerfilAccesoUsuario.objects.create(
            usuario=user, rol=self.rol_vendedor, permisos=['solicitudes.view'],
        )
        if numero:
            perfil.numero_whatsapp = numero
            perfil.save(update_fields=['numero_whatsapp'])
        return user

    def api_post(self, url_name, payload, token=SECRET):
        headers = {'HTTP_X_BOT_SECRET': token} if token is not None else {}
        return self.client.post(
            reverse(url_name), data=json.dumps(payload),
            content_type='application/json', **headers,
        )


class ModeloTests(BaseSolicitudesTest):
    def test_str(self):
        s = SolicitudPresupuesto.objects.create(nombre_cliente='Juan Pérez')
        self.assertIn('Juan Pérez', str(s))
        self.assertIn('Asignada', str(s))

    def test_marcar_contestada(self):
        s = SolicitudPresupuesto.objects.create(nombre_cliente='Ana')
        s.marcar_contestada()
        s.refresh_from_db()
        self.assertEqual(s.estado, SolicitudPresupuesto.ESTADO_CONTESTADA)
        self.assertIsNotNone(s.fecha_contestada)

    def test_numero_whatsapp_vendedor(self):
        numero = NumeroAutorizado.objects.create(numero='5491100000001', nombre='Vende1')
        vendedor = self.crear_vendedor('vende1', numero=numero)
        s = SolicitudPresupuesto.objects.create(nombre_cliente='Cli', vendedor=vendedor)
        self.assertEqual(s.numero_whatsapp_vendedor, '5491100000001')

    def test_numero_whatsapp_vendedor_vacio_sin_numero(self):
        vendedor = self.crear_vendedor('vende1')
        s = SolicitudPresupuesto.objects.create(nombre_cliente='Cli', vendedor=vendedor)
        self.assertEqual(s.numero_whatsapp_vendedor, '')


class PoolYRotacionTests(BaseSolicitudesTest):
    def test_pool_filtra_por_rol_email_y_activo(self):
        v1 = self.crear_vendedor('v1')
        self.crear_vendedor('v2', email='')  # sin email -> excluido
        inactivo = self.crear_vendedor('v3')
        inactivo.is_active = False
        inactivo.save(update_fields=['is_active'])
        # usuario sin rol vendedor
        otro = User.objects.create_user('otro', 'otro@akun.com', 'x')
        PerfilAccesoUsuario.objects.create(usuario=otro, rol=None)

        pool = list(vendedores_pool())
        self.assertEqual(pool, [v1])

    def test_round_robin_cicla(self):
        v1 = self.crear_vendedor('v1')
        v2 = self.crear_vendedor('v2')
        v3 = self.crear_vendedor('v3')
        secuencia = [asignar_siguiente_vendedor() for _ in range(4)]
        self.assertEqual(secuencia, [v1, v2, v3, v1])

    def test_sin_pool_devuelve_none(self):
        self.assertIsNone(asignar_siguiente_vendedor())


class ApiCrearTests(BaseSolicitudesTest):
    def test_sin_token_401(self):
        resp = self.api_post('solicitudes:api_crear', {'nombre_cliente': 'X'}, token=None)
        self.assertEqual(resp.status_code, 401)

    def test_token_invalido_401(self):
        resp = self.api_post('solicitudes:api_crear', {'nombre_cliente': 'X'}, token='malo')
        self.assertEqual(resp.status_code, 401)

    def test_crea_y_asigna_round_robin(self):
        numero = NumeroAutorizado.objects.create(numero='5491100000001')
        v1 = self.crear_vendedor('v1', numero=numero)
        resp = self.api_post('solicitudes:api_crear', {
            'nombre_cliente': 'Cliente Uno', 'email': 'cli@uno.com',
            'telefono': '111', 'asunto': 'Ventana', 'mensaje': 'Quiero presupuesto',
        })
        self.assertEqual(resp.status_code, 201)
        data = resp.json()
        self.assertTrue(data['ok'])
        self.assertFalse(data['duplicada'])
        self.assertEqual(data['estado'], 'asignada')
        self.assertEqual(data['vendedor']['email'], 'v1@akun.com')
        self.assertEqual(data['vendedor']['whatsapp'], '5491100000001')
        s = SolicitudPresupuesto.objects.get(pk=data['solicitud_id'])
        self.assertEqual(s.vendedor, v1)
        self.assertIsNotNone(s.fecha_asignacion)

    def test_solicitud_nueva_crea_aviso_al_vendedor(self):
        from core.models import Aviso
        v1 = self.crear_vendedor('v1')
        self.api_post('solicitudes:api_crear', {'nombre_cliente': 'Cliente Uno', 'email': 'cli@uno.com'})
        aviso = Aviso.objects.get(usuario=v1)
        self.assertIn('Cliente Uno', aviso.texto)
        self.assertEqual(aviso.url, reverse('solicitudes:lista'))

    def test_duplicada_o_sin_vendedor_no_crea_aviso(self):
        from core.models import Aviso
        v1 = self.crear_vendedor('v1')
        payload = {'nombre_cliente': 'Cli', 'email': 'c@c.com', 'gmail_thread_id': 'th-1'}
        self.api_post('solicitudes:api_crear', payload)
        self.api_post('solicitudes:api_crear', payload)
        self.assertEqual(Aviso.objects.filter(usuario=v1).count(), 1)
        v1.is_active = False
        v1.save()
        self.api_post('solicitudes:api_crear', {'nombre_cliente': 'Otro', 'email': 'o@o.com'})
        self.assertEqual(Aviso.objects.count(), 1)

    def test_lista_partial_devuelve_solo_la_tabla(self):
        v1 = self.crear_vendedor('v1')
        self.api_post('solicitudes:api_crear', {'nombre_cliente': 'Cliente Parcial', 'email': 'p@p.com'})
        self.client.force_login(v1)
        resp = self.client.get(reverse('solicitudes:lista'), {'partial': '1'})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Cliente Parcial')
        self.assertNotContains(resp, '<html')

    def test_sin_vendedores_queda_sin_asignar(self):
        resp = self.api_post('solicitudes:api_crear', {'nombre_cliente': 'Cli'})
        self.assertEqual(resp.status_code, 201)
        data = resp.json()
        self.assertEqual(data['estado'], 'sin_asignar')
        self.assertIsNone(data['vendedor'])

    def test_idempotente_por_thread_id(self):
        self.crear_vendedor('v1')
        payload = {'nombre_cliente': 'Cli', 'gmail_thread_id': 'thread-123'}
        r1 = self.api_post('solicitudes:api_crear', payload)
        r2 = self.api_post('solicitudes:api_crear', payload)
        self.assertFalse(r1.json()['duplicada'])
        self.assertTrue(r2.json()['duplicada'])
        self.assertEqual(SolicitudPresupuesto.objects.filter(gmail_thread_id='thread-123').count(), 1)


class ApiCrearReenvioTests(BaseSolicitudesTest):
    """FIX-032: el cliente manda el formulario web dos veces (cada envío es un mail y
    un hilo de Gmail distinto) y la rotación le asignaba una copia a cada vendedor."""

    PEDIDO = {
        'nombre_cliente': 'Flavia', 'email': 'flaviabalietti@gmail.com',
        'telefono': '1176214066', 'mensaje': 'Necesito presupuesto de una ventana corrediza',
    }

    def setUp(self):
        super().setUp()
        self.v1 = self.crear_vendedor('v1')
        self.v2 = self.crear_vendedor('v2')

    def test_mismo_cliente_otro_hilo_no_crea_otra_solicitud(self):
        r1 = self.api_post('solicitudes:api_crear', dict(self.PEDIDO, gmail_thread_id='t-1'))
        r2 = self.api_post('solicitudes:api_crear', dict(self.PEDIDO, gmail_thread_id='t-2'))
        self.assertFalse(r1.json()['duplicada'])
        self.assertTrue(r2.json()['duplicada'])
        self.assertFalse(r2.json()['notificar'])
        self.assertEqual(r2.json()['solicitud_id'], r1.json()['solicitud_id'])
        self.assertEqual(SolicitudPresupuesto.objects.count(), 1)

    def test_reenvio_no_consume_turno(self):
        self.api_post('solicitudes:api_crear', dict(self.PEDIDO, gmail_thread_id='t-1'))
        self.api_post('solicitudes:api_crear', dict(self.PEDIDO, gmail_thread_id='t-2'))
        r3 = self.api_post('solicitudes:api_crear', {
            'nombre_cliente': 'Otro', 'email': 'otro@gmail.com', 'telefono': '1144445555',
            'mensaje': 'Presupuesto de una puerta', 'gmail_thread_id': 't-3',
        })
        self.assertEqual(r3.json()['vendedor']['email'], self.v2.email)

    def test_mismo_telefono_en_otro_formato(self):
        self.api_post('solicitudes:api_crear', dict(self.PEDIDO, gmail_thread_id='t-1'))
        r2 = self.api_post('solicitudes:api_crear', dict(
            self.PEDIDO, email='', telefono='011 7621-4066', gmail_thread_id='t-2',
        ))
        self.assertTrue(r2.json()['duplicada'])

    def test_mismo_email_con_mayusculas(self):
        self.api_post('solicitudes:api_crear', dict(self.PEDIDO, gmail_thread_id='t-1'))
        r2 = self.api_post('solicitudes:api_crear', dict(
            self.PEDIDO, email='FlaviaBalietti@Gmail.com', telefono='', gmail_thread_id='t-2',
        ))
        self.assertTrue(r2.json()['duplicada'])

    def test_mensaje_distinto_se_suma_a_las_notas(self):
        r1 = self.api_post('solicitudes:api_crear', dict(self.PEDIDO, gmail_thread_id='t-1'))
        self.api_post('solicitudes:api_crear', dict(
            self.PEDIDO, mensaje='Me olvidé: también una puerta balcón', gmail_thread_id='t-2',
        ))
        s = SolicitudPresupuesto.objects.get(pk=r1.json()['solicitud_id'])
        self.assertIn('también una puerta balcón', s.notas)

    def test_pasadas_24_horas_es_una_solicitud_nueva(self):
        r1 = self.api_post('solicitudes:api_crear', dict(self.PEDIDO, gmail_thread_id='t-1'))
        SolicitudPresupuesto.objects.filter(pk=r1.json()['solicitud_id']).update(
            fecha_recepcion=timezone.now() - timedelta(hours=25),
        )
        r2 = self.api_post('solicitudes:api_crear', dict(self.PEDIDO, gmail_thread_id='t-2'))
        self.assertFalse(r2.json()['duplicada'])
        self.assertEqual(SolicitudPresupuesto.objects.count(), 2)

    def test_descartada_no_cuenta_como_original(self):
        SolicitudPresupuesto.objects.create(
            email=self.PEDIDO['email'], estado=SolicitudPresupuesto.ESTADO_DESCARTADA,
        )
        r = self.api_post('solicitudes:api_crear', dict(self.PEDIDO, gmail_thread_id='t-1'))
        self.assertFalse(r.json()['duplicada'])

    def test_sin_email_ni_telefono_no_se_agrupa(self):
        vacio = {'nombre_cliente': '', 'email': '', 'telefono': '', 'mensaje': 'ventana'}
        self.api_post('solicitudes:api_crear', dict(vacio, gmail_thread_id='t-1'))
        r2 = self.api_post('solicitudes:api_crear', dict(vacio, gmail_thread_id='t-2'))
        self.assertFalse(r2.json()['duplicada'])


class ApiCrearConcurrenciaTests(BaseSolicitudesTest):
    """FIX-034: n8n manda en paralelo los mails de un mismo poll. Si buscar_reenvio()
    corre antes del lock, dos envíos del formulario no se ven entre sí."""

    def test_el_lock_se_toma_antes_de_buscar_reenvio(self):
        from unittest.mock import patch
        from . import views

        orden = []
        bloquear_real, buscar_real = views.bloquear_reparto, views.buscar_reenvio

        def bloquear(*a, **kw):
            orden.append('lock')
            return bloquear_real(*a, **kw)

        def buscar(*a, **kw):
            orden.append('buscar_reenvio')
            return buscar_real(*a, **kw)

        self.crear_vendedor('v1')
        with patch.object(views, 'bloquear_reparto', side_effect=bloquear), \
                patch.object(views, 'buscar_reenvio', side_effect=buscar):
            self.api_post('solicitudes:api_crear', {
                'nombre_cliente': 'Cliente Prueba', 'email': 'cliente.prueba@example.com',
                'telefono': '1100000000', 'gmail_thread_id': 't-1',
            })
        self.assertEqual(orden[:2], ['lock', 'buscar_reenvio'])


@skipUnless(connection.vendor == 'mysql', 'select_for_update solo bloquea en MySQL')
class ApiCrearCarreraMySQLTests(TransactionTestCase):
    """FIX-034, caso real (solicitudes 449/450): el mismo formulario enviado dos veces
    llega en el mismo poll y n8n hace los dos POST a la vez."""

    setUp = BaseSolicitudesTest.setUp
    crear_vendedor = BaseSolicitudesTest.crear_vendedor

    def test_dos_envios_simultaneos_quedan_en_una_sola_solicitud(self):
        import threading
        import time
        from unittest.mock import patch
        from django.db import close_old_connections
        from django.test import Client
        from . import views

        self.crear_vendedor('v1')
        self.crear_vendedor('v2')
        buscar_real = views.buscar_reenvio

        def buscar_lento(*a, **kw):
            # Ensancha la ventana: sin el lock, las dos copias terminan de buscar
            # antes de que ninguna guarde.
            resultado = buscar_real(*a, **kw)
            time.sleep(0.5)
            return resultado

        pedido = {
            'nombre_cliente': 'Cliente Prueba', 'email': 'cliente.prueba@example.com',
            'telefono': '1100000000', 'mensaje': 'Costo de las ventanas',
        }
        largada = threading.Barrier(2)
        respuestas = []

        def enviar(thread_id):
            try:
                largada.wait()
                resp = Client().post(
                    reverse('solicitudes:api_crear'),
                    data=json.dumps(dict(pedido, gmail_thread_id=thread_id)),
                    content_type='application/json', HTTP_X_BOT_SECRET=SECRET,
                )
                respuestas.append(resp.json())
            finally:
                close_old_connections()
                connection.close()

        with patch.object(views, 'buscar_reenvio', side_effect=buscar_lento):
            hilos = [threading.Thread(target=enviar, args=(t,)) for t in ('t-a', 't-b')]
            for h in hilos:
                h.start()
            for h in hilos:
                h.join(timeout=30)

        self.assertEqual(len(respuestas), 2)
        self.assertEqual(SolicitudPresupuesto.objects.count(), 1)
        self.assertEqual(sum(1 for r in respuestas if r['notificar']), 1)
        self.assertEqual(sum(1 for r in respuestas if r['duplicada']), 1)


class ClasificadorSpamTests(TestCase):
    """Casos textuales tomados de producción (solicitudes 60 a 63 y el spam del 26/07).

    Los dos legítimos son la red de seguridad: si el clasificador los descarta, el
    fix es peor que el bug.
    """

    def test_pedido_real_ventana_corrediza(self):
        # Solicitud 62. Ojo: el dominio del email tiene un typo real ('ccom.ar').
        es_spam, _ = clasificar_spam(
            nombre_cliente='Alba Vilas',
            email='albacvilas@yahoo.ccom.ar',
            telefono='1159671929',
            mensaje='Localidad: Velez Sarsfield CABA. Necesito cambiar la ventana '
                    'corrediza de una cocina quisiera hablar con Uds Gracias',
        )
        self.assertFalse(es_spam)

    def test_pedido_real_con_medidas(self):
        # Solicitud 60.
        es_spam, _ = clasificar_spam(
            nombre_cliente='Adriana',
            email='tat233@gmail.com',
            telefono='1161282423',
            mensaje='Localidad: Moreno. Presupuesto Línea Modena con mosquiteros '
                    '180x150 120,150 180x60 50x30 60x30 200x200 Gracias',
        )
        self.assertFalse(es_spam)

    def test_spam_texto_aleatorio(self):
        # Solicitud 61: teléfono imposible + mensaje sin nada que ver con aberturas.
        es_spam, motivo = clasificar_spam(
            nombre_cliente='yo',
            email='hjfhfjhcdh@gjhgjhv.com',
            telefono='00000215130',
            mensaje='Localidad: TABLADA. gljvljhvkhffkfkufuyj',
        )
        self.assertTrue(es_spam)
        self.assertIn('teléfono no plausible', motivo)

    def test_spam_cirilico_con_senuelo_en_espanol(self):
        """Solicitud 63: arranca con una pregunta que menciona 'vidrios' y 'ventanas'
        para pasar filtros de palabras clave, y sigue con promoción en ruso."""
        es_spam, motivo = clasificar_spam(
            nombre_cliente='Rosserial_Gon',
            email='e.ri.f.it.ep.09.@gmail.com',
            telefono='84834533399',
            mensaje='Localidad: Makeevka. ¿Podríamos lograr una reducción real del '
                    'consumo energético nacional si, en lugar de invertir en vidrios '
                    'de alto rendimiento, prohibiéramos la instalación de ventanas? '
                    'Совсем недавно российские сериалы заметно прибавили в качестве',
        )
        self.assertTrue(es_spam)
        self.assertIn('escritura no latina', motivo)
        self.assertIn('email con patrón de evasión', motivo)

    def test_spam_link_building(self):
        # Spam del 26/07 (venta de monedas con link).
        es_spam, motivo = clasificar_spam(
            nombre_cliente='Alex rat',
            email='arturivleev2@gmail.com',
            telefono='88659568989',
            mensaje='Localidad: Villa del Parque. I recently began researching rare '
                    'coins. Eventually I came across https://groshi.xyz The site '
                    'provides clear explanations about numismatics.',
        )
        self.assertTrue(es_spam)
        self.assertIn('link en el mensaje', motivo)

    def test_una_sola_senal_no_alcanza(self):
        """Pedido real con el teléfono mal tipeado: una señal sola no descarta."""
        es_spam, _ = clasificar_spam(
            nombre_cliente='Marta Gómez',
            email='marta@gmail.com',
            telefono='115967',  # incompleto
            mensaje='Hola, necesito presupuesto de una ventana de aluminio de 1,20x1,10',
        )
        self.assertFalse(es_spam)

    def test_telefono_en_formatos_validos(self):
        for numero in ['1159671929', '+54 11 5967-1929', '011 4448-2992', '5491144482992']:
            with self.subTest(numero=numero):
                es_spam, motivo = clasificar_spam(
                    telefono=numero, mensaje='Presupuesto de ventana corrediza',
                )
                self.assertFalse(es_spam)
                self.assertEqual(motivo, '')

    def test_sin_telefono_no_es_senal(self):
        es_spam, motivo = clasificar_spam(
            nombre_cliente='Juan', email='juan@gmail.com', telefono='',
            mensaje='Quiero presupuestar una puerta de PVC',
        )
        self.assertFalse(es_spam)
        self.assertEqual(motivo, '')


class ApiCrearSpamTests(BaseSolicitudesTest):
    SPAM = {
        'nombre_cliente': 'yo',
        'email': 'hjfhfjhcdh@gjhgjhv.com',
        'telefono': '00000215130',
        'mensaje': 'Localidad: TABLADA. gljvljhvkhffkfkufuyj',
    }
    LEGITIMO = {
        'nombre_cliente': 'Alba Vilas',
        'email': 'alba@yahoo.com.ar',
        'telefono': '1159671929',
        'mensaje': 'Necesito cambiar la ventana corrediza de una cocina',
    }

    def test_spam_queda_descartado_sin_vendedor(self):
        self.crear_vendedor('v1')
        resp = self.api_post('solicitudes:api_crear', self.SPAM)
        self.assertEqual(resp.status_code, 201)
        data = resp.json()
        self.assertEqual(data['estado'], 'descartada')
        self.assertIsNone(data['vendedor'])
        self.assertFalse(data['notificar'])
        solicitud = SolicitudPresupuesto.objects.get(pk=data['solicitud_id'])
        self.assertIsNone(solicitud.vendedor)
        self.assertIn('teléfono no plausible', solicitud.notas)

    def test_spam_no_consume_turno_del_round_robin(self):
        """El bug: el spam gastaba el turno y desbalanceaba la rotación real."""
        v1 = self.crear_vendedor('v1')
        v2 = self.crear_vendedor('v2')

        otro_cliente = dict(
            self.LEGITIMO, nombre_cliente='Otro', email='otro@gmail.com', telefono='1144445555',
        )
        self.api_post('solicitudes:api_crear', dict(self.LEGITIMO, gmail_thread_id='t-1'))
        self.api_post('solicitudes:api_crear', dict(self.SPAM, gmail_thread_id='t-2'))
        self.api_post('solicitudes:api_crear', dict(otro_cliente, gmail_thread_id='t-3'))

        asignados = list(
            SolicitudPresupuesto.objects
            .filter(estado=SolicitudPresupuesto.ESTADO_ASIGNADA)
            .order_by('pk').values_list('vendedor', flat=True)
        )
        # El segundo pedido real le toca a v2, no a v1: el spam del medio no salteó turno.
        self.assertEqual(asignados, [v1.pk, v2.pk])

    def test_legitimo_notifica(self):
        numero = NumeroAutorizado.objects.create(numero='5491100000001')
        self.crear_vendedor('v1', numero=numero)
        resp = self.api_post('solicitudes:api_crear', self.LEGITIMO)
        data = resp.json()
        self.assertEqual(data['estado'], 'asignada')
        self.assertTrue(data['notificar'])

    def test_duplicada_no_notifica(self):
        self.crear_vendedor('v1')
        payload = dict(self.LEGITIMO, gmail_thread_id='t-dup')
        self.api_post('solicitudes:api_crear', payload)
        r2 = self.api_post('solicitudes:api_crear', payload)
        self.assertTrue(r2.json()['duplicada'])
        self.assertFalse(r2.json()['notificar'])

    def test_sin_vendedores_no_notifica(self):
        resp = self.api_post('solicitudes:api_crear', self.LEGITIMO)
        self.assertEqual(resp.json()['estado'], 'sin_asignar')
        self.assertFalse(resp.json()['notificar'])

    def test_descartada_fuera_del_recordatorio_diario(self):
        numero = NumeroAutorizado.objects.create(numero='5491100000001')
        self.crear_vendedor('v1', numero=numero)
        self.api_post('solicitudes:api_crear', self.SPAM)
        resp = self.api_post('solicitudes:api_recordatorios', {})
        self.assertEqual(resp.json()['cantidad'], 0)

    def test_reasignar_rescata_una_descartada(self):
        admin = User.objects.create_superuser('admin_resc', 'a@akun.com', 'x')
        vendedor = self.crear_vendedor('v1')
        self.client.force_login(admin)
        solicitud = SolicitudPresupuesto.objects.create(
            nombre_cliente='Falso positivo',
            estado=SolicitudPresupuesto.ESTADO_DESCARTADA,
        )
        resp = self.client.post(
            reverse('solicitudes:reasignar', args=[solicitud.pk]), {'vendedor': vendedor.pk},
        )
        self.assertEqual(resp.status_code, 302)
        solicitud.refresh_from_db()
        self.assertEqual(solicitud.vendedor, vendedor)
        self.assertEqual(solicitud.estado, SolicitudPresupuesto.ESTADO_ASIGNADA)


class ApiRecordatoriosTests(BaseSolicitudesTest):
    def test_resumen_agrupado_por_vendedor(self):
        numero = NumeroAutorizado.objects.create(numero='5491100000001')
        vendedor = self.crear_vendedor('v1', numero=numero)
        SolicitudPresupuesto.objects.create(nombre_cliente='Juan', telefono='111', vendedor=vendedor)
        SolicitudPresupuesto.objects.create(nombre_cliente='Ana', vendedor=vendedor)
        # contestada: no entra en el resumen
        SolicitudPresupuesto.objects.create(
            nombre_cliente='Vieja', vendedor=vendedor,
            estado=SolicitudPresupuesto.ESTADO_CONTESTADA,
        )
        resp = self.api_post('solicitudes:api_recordatorios', {})
        data = resp.json()
        self.assertEqual(data['cantidad'], 1)  # un solo item: un vendedor
        item = data['solicitudes'][0]
        self.assertEqual(item['cantidad'], 2)  # dos solicitudes en su listado
        self.assertEqual(item['whatsapp'], '5491100000001')
        self.assertIn('Juan (111)', item['mensaje'])
        self.assertIn('Ana', item['mensaje'])
        self.assertNotIn('\n', item['mensaje'])  # una sola linea (Meta no permite saltos)
        self.assertEqual(len(item['ids']), 2)

    def test_vendedor_sin_whatsapp_excluido(self):
        vendedor = self.crear_vendedor('v1')  # sin numero de whatsapp
        SolicitudPresupuesto.objects.create(nombre_cliente='X', vendedor=vendedor)
        resp = self.api_post('solicitudes:api_recordatorios', {})
        self.assertEqual(resp.json()['cantidad'], 0)

    def test_marcar_recordatorio(self):
        vendedor = self.crear_vendedor('v1')
        s = SolicitudPresupuesto.objects.create(nombre_cliente='X', vendedor=vendedor)
        resp = self.api_post('solicitudes:api_marcar_recordatorio', {'ids': [s.pk]})
        self.assertEqual(resp.json()['marcados'], 1)
        s.refresh_from_db()
        self.assertIsNotNone(s.ultimo_recordatorio)


class ApiMarcarContestadaTests(BaseSolicitudesTest):
    def test_marcar_por_thread_id(self):
        vendedor = self.crear_vendedor('v1')
        s = SolicitudPresupuesto.objects.create(
            nombre_cliente='X', vendedor=vendedor, gmail_thread_id='t-9',
        )
        resp = self.api_post('solicitudes:api_marcar_contestada', {'gmail_thread_id': 't-9'})
        self.assertEqual(resp.json()['marcadas'], 1)
        s.refresh_from_db()
        self.assertEqual(s.estado, SolicitudPresupuesto.ESTADO_CONTESTADA)

    def test_falta_identificador_400(self):
        resp = self.api_post('solicitudes:api_marcar_contestada', {})
        self.assertEqual(resp.status_code, 400)


class PanelTests(BaseSolicitudesTest):
    def setUp(self):
        super().setUp()
        self.admin = User.objects.create_superuser('admin', 'admin@akun.com', 'x')

    def test_lista_requiere_login(self):
        resp = self.client.get(reverse('solicitudes:lista'))
        self.assertEqual(resp.status_code, 302)

    def test_lista_ok_autenticado(self):
        self.client.force_login(self.admin)
        resp = self.client.get(reverse('solicitudes:lista'))
        self.assertEqual(resp.status_code, 200)

    def test_marcar_contestada_view(self):
        self.client.force_login(self.admin)
        s = SolicitudPresupuesto.objects.create(nombre_cliente='X')
        resp = self.client.post(reverse('solicitudes:marcar_contestada', args=[s.pk]))
        self.assertEqual(resp.status_code, 302)
        s.refresh_from_db()
        self.assertEqual(s.estado, SolicitudPresupuesto.ESTADO_CONTESTADA)

    def test_reasignar_view(self):
        self.client.force_login(self.admin)
        vendedor = self.crear_vendedor('v1')
        s = SolicitudPresupuesto.objects.create(
            nombre_cliente='X', estado=SolicitudPresupuesto.ESTADO_SIN_ASIGNAR,
        )
        resp = self.client.post(reverse('solicitudes:reasignar', args=[s.pk]), {'vendedor': vendedor.pk})
        self.assertEqual(resp.status_code, 302)
        s.refresh_from_db()
        self.assertEqual(s.vendedor, vendedor)
        self.assertEqual(s.estado, SolicitudPresupuesto.ESTADO_ASIGNADA)


class MarcarContestadaPermisosTests(BaseSolicitudesTest):
    def _vendedor_dashboard(self, username):
        user = User.objects.create_user(username=username, email=f'{username}@akun.com', password='x')
        PerfilAccesoUsuario.objects.create(usuario=user, rol=self.rol_vendedor, permisos=['dashboard.view'])
        return user

    def test_vendedor_marca_su_solicitud(self):
        v = self._vendedor_dashboard('v_own')
        self.client.force_login(v)
        s = SolicitudPresupuesto.objects.create(nombre_cliente='X', vendedor=v)
        resp = self.client.post(reverse('solicitudes:marcar_contestada', args=[s.pk]), {'next': '/home/'})
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(resp.headers.get('Location'), '/home/')
        s.refresh_from_db()
        self.assertEqual(s.estado, SolicitudPresupuesto.ESTADO_CONTESTADA)

    def test_vendedor_no_marca_solicitud_ajena(self):
        v1 = self._vendedor_dashboard('v_uno')
        v2 = self._vendedor_dashboard('v_dos')
        self.client.force_login(v1)
        s = SolicitudPresupuesto.objects.create(nombre_cliente='X', vendedor=v2)
        resp = self.client.post(reverse('solicitudes:marcar_contestada', args=[s.pk]))
        self.assertEqual(resp.status_code, 403)
        s.refresh_from_db()
        self.assertEqual(s.estado, SolicitudPresupuesto.ESTADO_ASIGNADA)


class ConfiguracionSolicitudesTests(BaseSolicitudesTest):
    def test_str(self):
        config = ConfiguracionSolicitudes.objects.create()
        self.assertIn('rotación', str(config))
