import json
from datetime import date, datetime, time, timedelta
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from comercial.models import Cliente, Cuenta, TipoCuenta
from gastos_diarios.models import NumeroAutorizado

from .models import EventoAgenda


User = get_user_model()


def _aware(anio, mes, dia, hora=9, minuto=0):
    return timezone.make_aware(datetime(anio, mes, dia, hora, minuto), timezone.get_current_timezone())


class EventoAgendaModelTests(TestCase):

    def test_str(self):
        e = EventoAgenda.objects.create(
            titulo='Medición Pérez', tipo='mediciones', fecha_evento=date(2026, 6, 10), hora_envio=time(9, 0),
        )
        s = str(e)
        self.assertIn('Medición Pérez', s)
        self.assertIn('Mediciones', s)
        self.assertIn('Programado', s)

    def test_fecha_recordatorio_con_anticipacion(self):
        e = EventoAgenda(fecha_evento=date(2026, 6, 10), hora_envio=time(9, 0), anticipacion_dias=2)
        self.assertEqual(e.fecha_recordatorio(), date(2026, 6, 8))

    def test_pendiente_cuando_paso_la_hora(self):
        e = EventoAgenda.objects.create(
            titulo='Evento', fecha_evento=date(2026, 6, 10), hora_envio=time(9, 0),
        )
        self.assertTrue(e.esta_pendiente(_aware(2026, 6, 10, 10, 0)))

    def test_no_pendiente_antes_de_la_hora(self):
        e = EventoAgenda.objects.create(
            titulo='Evento', fecha_evento=date(2026, 6, 10), hora_envio=time(9, 0),
        )
        self.assertFalse(e.esta_pendiente(_aware(2026, 6, 10, 8, 0)))

    def test_con_anticipacion_dispara_antes(self):
        e = EventoAgenda.objects.create(
            titulo='Evento', fecha_evento=date(2026, 6, 10), hora_envio=time(9, 0),
            anticipacion_dias=2,
        )
        self.assertTrue(e.esta_pendiente(_aware(2026, 6, 8, 9, 30)))
        self.assertFalse(e.esta_pendiente(_aware(2026, 6, 7, 9, 30)))

    def test_enviado_no_vuelve_a_estar_pendiente(self):
        e = EventoAgenda.objects.create(
            titulo='Evento', fecha_evento=date(2026, 6, 10), hora_envio=time(9, 0),
            estado='enviado',
        )
        self.assertFalse(e.esta_pendiente(_aware(2026, 6, 10, 10, 0)))

    def test_marcar_enviado_pasa_a_enviado(self):
        e = EventoAgenda.objects.create(
            titulo='Evento', fecha_evento=date(2026, 6, 10), hora_envio=time(9, 0),
        )
        e.marcar_enviado()
        e.refresh_from_db()
        self.assertEqual(e.estado, 'enviado')
        self.assertIsNotNone(e.ultimo_envio)

    def test_ocurre_en_devuelve_true_en_la_fecha(self):
        e = EventoAgenda(fecha_evento=date(2026, 6, 10), hora_envio=time(9, 0))
        self.assertTrue(e.ocurre_en(date(2026, 6, 10)))
        self.assertFalse(e.ocurre_en(date(2026, 6, 11)))

    def test_proximo_envio_relativo_urgencias(self):
        hoy = date(2026, 6, 10)
        casos = [
            (date(2026, 6, 10), 'hoy', 'Hoy'),
            (date(2026, 6, 11), 'pronto', 'Mañana'),
            (date(2026, 6, 15), 'pronto', 'En 5 días'),
            (date(2026, 6, 5), 'vencido', 'Vencido'),
            (date(2026, 6, 30), 'normal', '30/06/2026'),
        ]
        for fecha, urgencia, texto in casos:
            e = EventoAgenda(titulo='E', fecha_evento=fecha, hora_envio=time(9, 0))
            rel = e.proximo_envio_relativo(hoy=hoy)
            self.assertEqual(rel['urgencia'], urgencia, fecha)
            self.assertIn(texto, rel['texto'], fecha)

    def test_proximo_envio_relativo_none_si_no_programado(self):
        e = EventoAgenda(titulo='E', fecha_evento=date(2026, 6, 10), hora_envio=time(9, 0), estado='enviado')
        self.assertIsNone(e.proximo_envio_relativo(hoy=date(2026, 6, 10)))

    def test_hora_agenda_prefiere_hora_evento(self):
        e = EventoAgenda(fecha_evento=date(2026, 6, 10), hora_envio=time(9, 0), hora_evento=time(14, 30))
        self.assertEqual(e.hora_agenda(), time(14, 30))

    def test_hora_agenda_cae_en_hora_envio_si_no_hay_horario(self):
        e = EventoAgenda(fecha_evento=date(2026, 6, 10), hora_envio=time(9, 0))
        self.assertEqual(e.hora_agenda(), time(9, 0))

    def test_hora_evento_no_afecta_el_scheduling(self):
        e = EventoAgenda.objects.create(
            titulo='Colocación', fecha_evento=date(2026, 6, 10), hora_envio=time(9, 0),
            hora_evento=time(14, 30),
        )
        self.assertTrue(e.esta_pendiente(_aware(2026, 6, 10, 10, 0)))
        self.assertFalse(e.esta_pendiente(_aware(2026, 6, 10, 8, 0)))


class EventoVisitaClienteTests(TestCase):

    def setUp(self):
        self.cliente = Cliente.objects.create(
            nombre='Juan', apellido='Pérez', direccion='Calle 123', localidad='La Plata',
            telefono='2211234567',
        )

    def test_maps_url_con_coordenadas(self):
        e = EventoAgenda(titulo='V', fecha_evento=date(2026, 6, 10), hora_envio=time(9, 0),
                         tipo='mediciones', lat=-34.92, lng=-57.95)
        self.assertIn('query=-34.92,-57.95', e.maps_url())

    def test_maps_url_por_direccion(self):
        e = EventoAgenda(titulo='V', fecha_evento=date(2026, 6, 10), hora_envio=time(9, 0),
                         tipo='mediciones', direccion='Calle 123, La Plata')
        self.assertIn('maps/search', e.maps_url())
        self.assertIn('Calle', e.maps_url())

    def test_mensaje_incluye_cliente_direccion_y_maps(self):
        e = EventoAgenda.objects.create(
            titulo='Medición Pérez', tipo='mediciones', fecha_evento=date(2026, 6, 10), hora_envio=time(9, 0),
            cliente=self.cliente, direccion='Calle 123, La Plata', lat=-34.92, lng=-57.95,
        )
        msg = e.mensaje()
        self.assertIn('Juan', msg)
        self.assertIn('Pérez', msg)
        self.assertIn('2211234567', msg)
        self.assertIn('Calle 123', msg)
        self.assertIn('google.com/maps', msg)

    def test_mensaje_incluye_numero_pedido(self):
        e = EventoAgenda.objects.create(
            titulo='Medición Pérez', tipo='mediciones', fecha_evento=date(2026, 6, 10), hora_envio=time(9, 0),
            numero_pedido='1234',
        )
        self.assertIn('Pedido N° 1234', e.mensaje())

    def test_mensaje_sin_numero_pedido_no_lo_menciona(self):
        e = EventoAgenda.objects.create(
            titulo='Medición Pérez', tipo='mediciones', fecha_evento=date(2026, 6, 10), hora_envio=time(9, 0),
        )
        self.assertNotIn('Pedido', e.mensaje())

    def test_mensaje_incluye_hora_evento(self):
        e = EventoAgenda.objects.create(
            titulo='Colocación Pérez', tipo='colocaciones', fecha_evento=date(2026, 6, 10),
            hora_envio=time(9, 0), hora_evento=time(14, 30),
        )
        msg = e.mensaje()
        self.assertIn('10/06/2026', msg)
        self.assertIn('🕐 14:30 hs', msg)

    def test_mensaje_sin_hora_evento_no_muestra_reloj(self):
        e = EventoAgenda.objects.create(
            titulo='Colocación Pérez', tipo='colocaciones', fecha_evento=date(2026, 6, 10),
            hora_envio=time(9, 0),
        )
        msg = e.mensaje()
        self.assertIn('10/06/2026', msg)
        self.assertNotIn('🕐', msg)

    def test_cliente_info_sin_login_redirige(self):
        self.assertEqual(self.client.get(reverse('agenda:cliente_info', args=[self.cliente.pk])).status_code, 302)

    def test_cliente_info_con_login(self):
        User.objects.create_user(username='admin', password='pass1234', is_staff=True)
        self.client.login(username='admin', password='pass1234')
        resp = self.client.get(reverse('agenda:cliente_info', args=[self.cliente.pk]))
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(data['telefono'], '2211234567')
        self.assertIn('La Plata', data['direccion'])


class EventoRelacionesTests(TestCase):

    def setUp(self):
        self.tipo_cta = TipoCuenta.objects.create(tipo='colocadores', descripcion='Colocadores')
        self.colocador = Cuenta.objects.create(
            nombre='García Colocaciones', tipo_cuenta=self.tipo_cta, activo=True,
        )
        self.tecnico = User.objects.create_user(username='tecnico1', password='pass', first_name='Carlos')
        self.cliente = Cliente.objects.create(nombre='Ana', apellido='López', telefono='2219999999')

    def test_colocaciones_guarda_colocador(self):
        e = EventoAgenda.objects.create(
            titulo='Colocación ventana', tipo='colocaciones',
            fecha_evento=date(2026, 6, 20), hora_envio=time(9, 0),
            colocador=self.colocador,
        )
        e.refresh_from_db()
        self.assertEqual(e.colocador, self.colocador)

    def test_mediciones_guarda_tecnico(self):
        e = EventoAgenda.objects.create(
            titulo='Medición obra', tipo='mediciones',
            fecha_evento=date(2026, 6, 20), hora_envio=time(9, 0),
            tecnico=self.tecnico,
        )
        e.refresh_from_db()
        self.assertEqual(e.tecnico, self.tecnico)

    def test_llamar_guarda_cliente(self):
        e = EventoAgenda.objects.create(
            titulo='Llamar a Ana', tipo='llamar',
            fecha_evento=date(2026, 6, 20), hora_envio=time(9, 0),
            cliente=self.cliente,
        )
        e.refresh_from_db()
        self.assertEqual(e.cliente, self.cliente)

    def test_campos_opcionales_son_nulos_por_defecto(self):
        e = EventoAgenda.objects.create(
            titulo='Pendiente', tipo='pendientes',
            fecha_evento=date(2026, 6, 20), hora_envio=time(9, 0),
        )
        self.assertIsNone(e.colocador)
        self.assertIsNone(e.tecnico)
        self.assertIsNone(e.cliente)


@patch.dict('os.environ', {'TELEGRAM_BOT_SECRET': 'test-secret'})
class ApiAgendaTests(TestCase):

    def setUp(self):
        self.num = NumeroAutorizado.objects.create(numero='5491155555555', nombre='Mati', activo=True)

    def _evento_pendiente(self):
        ayer = timezone.localdate() - timedelta(days=1)
        e = EventoAgenda.objects.create(
            titulo='Llamado', descripcion='Llamar a Pérez', tipo='llamar',
            fecha_evento=ayer, hora_envio=time(0, 1),
        )
        e.destinatarios.add(self.num)
        return e

    def test_pendientes_sin_secret_401(self):
        resp = self.client.post(reverse('agenda:api_pendientes'), content_type='application/json')
        self.assertEqual(resp.status_code, 401)

    def test_pendientes_devuelve_evento_con_destinatarios(self):
        self._evento_pendiente()
        resp = self.client.post(reverse('agenda:api_pendientes'), content_type='application/json',
                                HTTP_X_BOT_SECRET='test-secret')
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(data['cantidad'], 1)
        evento = data['eventos'][0]
        self.assertEqual(evento['destinatarios'][0]['numero'], '5491155555555')
        self.assertIn('Llamado', evento['mensaje'])

    def test_marcar_enviado(self):
        e = self._evento_pendiente()
        resp = self.client.post(reverse('agenda:api_marcar_enviado'),
                                data=json.dumps({'ids': [e.pk]}), content_type='application/json',
                                HTTP_X_BOT_SECRET='test-secret')
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()['marcados'], 1)
        e.refresh_from_db()
        self.assertEqual(e.estado, 'enviado')


class EventoViewsTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username='admin', password='pass1234', is_staff=True)
        self.num = NumeroAutorizado.objects.create(numero='5491155555555', activo=True)

    def test_calendario_sin_login_redirige(self):
        self.assertEqual(self.client.get(reverse('agenda:calendario')).status_code, 302)

    def test_calendario_escalas_y_form_renderizan(self):
        self.client.login(username='admin', password='pass1234')
        for escala in ('dia', 'semana', 'mes'):
            resp = self.client.get(reverse('agenda:calendario'), {'escala': escala})
            self.assertEqual(resp.status_code, 200, escala)
        self.assertEqual(self.client.get(reverse('agenda:crear')).status_code, 200)

    def test_calendario_con_login_200(self):
        self.client.login(username='admin', password='pass1234')
        self.assertEqual(self.client.get(reverse('agenda:calendario')).status_code, 200)

    def test_calendario_es_la_raiz_de_agenda(self):
        self.assertEqual(reverse('agenda:calendario'), '/agenda/')

    def test_calendario_muestra_evento_del_mes(self):
        self.client.login(username='admin', password='pass1234')
        e = EventoAgenda.objects.create(
            titulo='Medición calendario', tipo='mediciones',
            fecha_evento=date(2026, 7, 15), hora_envio=time(9, 0),
        )
        e.destinatarios.add(self.num)
        resp = self.client.get(reverse('agenda:calendario'), {'anio': 2026, 'mes': 7})
        self.assertContains(resp, 'Medición calendario')

    def test_crear_evento(self):
        self.client.login(username='admin', password='pass1234')
        resp = self.client.post(reverse('agenda:crear'), {
            'titulo': 'Medición obra', 'descripcion': 'Medir aberturas', 'tipo': 'mediciones',
            'fecha_evento': '2026-06-20', 'hora_envio': '09:00', 'anticipacion_dias': 0,
            'destinatarios': [self.num.pk], 'activo': 'on',
        })
        self.assertEqual(resp.status_code, 302)
        self.assertTrue(EventoAgenda.objects.filter(titulo='Medición obra').exists())

    def test_crear_evento_con_hora_evento(self):
        self.client.login(username='admin', password='pass1234')
        resp = self.client.post(reverse('agenda:crear'), {
            'titulo': 'Colocación obra Díaz', 'tipo': 'colocaciones',
            'fecha_evento': '2026-06-20', 'hora_evento': '14:30', 'hora_envio': '09:00',
            'anticipacion_dias': 0, 'destinatarios': [self.num.pk], 'activo': 'on',
        })
        self.assertEqual(resp.status_code, 302)
        e = EventoAgenda.objects.get(titulo='Colocación obra Díaz')
        self.assertEqual(e.hora_evento, time(14, 30))

    def test_crear_evento_sin_hora_evento_es_valido(self):
        self.client.login(username='admin', password='pass1234')
        resp = self.client.post(reverse('agenda:crear'), {
            'titulo': 'Pendiente sin horario', 'tipo': 'pendientes',
            'fecha_evento': '2026-06-20', 'hora_envio': '09:00', 'anticipacion_dias': 0,
            'destinatarios': [self.num.pk], 'activo': 'on',
        })
        self.assertEqual(resp.status_code, 302)
        e = EventoAgenda.objects.get(titulo='Pendiente sin horario')
        self.assertIsNone(e.hora_evento)

    def test_crear_evento_con_numero_pedido(self):
        self.client.login(username='admin', password='pass1234')
        resp = self.client.post(reverse('agenda:crear'), {
            'titulo': 'Servicio técnico Gómez', 'tipo': 'servicio_tecnico', 'numero_pedido': 'P-0456',
            'fecha_evento': '2026-06-20', 'hora_envio': '09:00', 'anticipacion_dias': 0,
            'destinatarios': [self.num.pk], 'activo': 'on',
        })
        self.assertEqual(resp.status_code, 302)
        e = EventoAgenda.objects.get(titulo='Servicio técnico Gómez')
        self.assertEqual(e.numero_pedido, 'P-0456')
        self.assertIn('Pedido N° P-0456', e.mensaje())

    def test_crear_sin_destinatarios_falla(self):
        self.client.login(username='admin', password='pass1234')
        resp = self.client.post(reverse('agenda:crear'), {
            'titulo': 'Sin dest', 'tipo': 'pendientes', 'fecha_evento': '2026-06-20',
            'hora_envio': '09:00', 'anticipacion_dias': 0, 'activo': 'on',
        })
        self.assertEqual(resp.status_code, 200)
        self.assertFalse(EventoAgenda.objects.filter(titulo='Sin dest').exists())

    def test_eliminar_evento(self):
        self.client.login(username='admin', password='pass1234')
        e = EventoAgenda.objects.create(titulo='Borrar', fecha_evento=date(2026, 6, 20), hora_envio=time(9, 0))
        resp = self.client.post(reverse('agenda:eliminar', args=[e.pk]))
        self.assertEqual(resp.status_code, 302)
        self.assertFalse(EventoAgenda.objects.filter(pk=e.pk).exists())

    def test_sidebar_resalta_agenda_en_subrutas(self):
        from usuarios.access_control import build_sidebar_modules
        for route in ('agenda:calendario', 'agenda:crear'):
            modules = build_sidebar_modules(self.user, route)
            agenda_mod = next(m for m in modules if m['label'] == 'Agenda')
            self.assertTrue(agenda_mod['active'], route)


class NotaAgendaModelTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username='romina', password='pass1234')

    def test_str_muestra_autora_y_texto(self):
        from .models import NotaAgenda
        nota = NotaAgenda.objects.create(autor=self.user, texto='Llamar a Pérez por el vidrio')
        self.assertIn('romina', str(nota))
        self.assertIn('Llamar a Pérez', str(nota))

    def test_nueva_nota_queda_pendiente(self):
        from .models import NotaAgenda
        nota = NotaAgenda.objects.create(autor=self.user, texto='Pedir precio de herrajes')
        self.assertFalse(nota.hecha)

    def test_orden_pendientes_primero_y_mas_nuevas_arriba(self):
        from .models import NotaAgenda
        vieja = NotaAgenda.objects.create(autor=self.user, texto='vieja')
        hecha = NotaAgenda.objects.create(autor=self.user, texto='hecha', hecha=True)
        nueva = NotaAgenda.objects.create(autor=self.user, texto='nueva')
        self.assertEqual(list(NotaAgenda.objects.all()), [nueva, vieja, hecha])


class NotaAgendaViewsTests(TestCase):

    def setUp(self):
        from .models import NotaAgenda
        self.Nota = NotaAgenda
        self.user = User.objects.create_user(username='romina', password='pass1234', is_staff=True)
        self.otra = User.objects.create_user(username='laura', password='pass1234', is_staff=True)
        self.mia = NotaAgenda.objects.create(autor=self.user, texto='Mi nota')
        self.ajena = NotaAgenda.objects.create(autor=self.otra, texto='Nota de Laura')

    def _login(self):
        self.client.login(username='romina', password='pass1234')

    def test_crear_sin_login_redirige_y_no_crea(self):
        resp = self.client.post(reverse('agenda:nota_crear'), {'texto': 'x'})
        self.assertEqual(resp.status_code, 302)
        self.assertIn('/login/', resp.url)
        self.assertFalse(self.Nota.objects.filter(texto='x').exists())

    def test_crear_guarda_con_la_autora_y_vuelve_a_la_vista(self):
        self._login()
        resp = self.client.post(reverse('agenda:nota_crear'), {
            'texto': 'Pedir precio de herrajes', 'next': '/agenda/?escala=semana',
        })
        self.assertRedirects(resp, '/agenda/?escala=semana', fetch_redirect_response=False)
        nota = self.Nota.objects.get(texto='Pedir precio de herrajes')
        self.assertEqual(nota.autor, self.user)

    def test_crear_con_texto_vacio_no_crea(self):
        self._login()
        antes = self.Nota.objects.count()
        resp = self.client.post(reverse('agenda:nota_crear'), {'texto': '   '})
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(self.Nota.objects.count(), antes)

    def test_next_externo_vuelve_al_calendario(self):
        self._login()
        resp = self.client.post(reverse('agenda:nota_crear'), {
            'texto': 'Nota', 'next': 'https://malicioso.example/',
        })
        self.assertRedirects(resp, reverse('agenda:calendario'), fetch_redirect_response=False)

    def test_get_no_permitido(self):
        self._login()
        self.assertEqual(self.client.get(reverse('agenda:nota_crear')).status_code, 405)
        self.assertEqual(self.client.get(reverse('agenda:nota_eliminar', args=[self.mia.pk])).status_code, 405)

    def test_editar_propia(self):
        self._login()
        resp = self.client.post(reverse('agenda:nota_editar', args=[self.mia.pk]), {'texto': 'Texto nuevo'})
        self.assertEqual(resp.status_code, 302)
        self.mia.refresh_from_db()
        self.assertEqual(self.mia.texto, 'Texto nuevo')

    def test_editar_ajena_da_404(self):
        self._login()
        resp = self.client.post(reverse('agenda:nota_editar', args=[self.ajena.pk]), {'texto': 'hackeo'})
        self.assertEqual(resp.status_code, 404)
        self.ajena.refresh_from_db()
        self.assertEqual(self.ajena.texto, 'Nota de Laura')

    def test_marcar_y_desmarcar_hecha(self):
        self._login()
        url = reverse('agenda:nota_hecha', args=[self.mia.pk])
        self.client.post(url)
        self.mia.refresh_from_db()
        self.assertTrue(self.mia.hecha)
        self.client.post(url)
        self.mia.refresh_from_db()
        self.assertFalse(self.mia.hecha)

    def test_marcar_ajena_da_404(self):
        self._login()
        resp = self.client.post(reverse('agenda:nota_hecha', args=[self.ajena.pk]))
        self.assertEqual(resp.status_code, 404)
        self.ajena.refresh_from_db()
        self.assertFalse(self.ajena.hecha)

    def test_eliminar_propia(self):
        self._login()
        resp = self.client.post(reverse('agenda:nota_eliminar', args=[self.mia.pk]))
        self.assertEqual(resp.status_code, 302)
        self.assertFalse(self.Nota.objects.filter(pk=self.mia.pk).exists())

    def test_eliminar_ajena_da_404(self):
        self._login()
        resp = self.client.post(reverse('agenda:nota_eliminar', args=[self.ajena.pk]))
        self.assertEqual(resp.status_code, 404)
        self.assertTrue(self.Nota.objects.filter(pk=self.ajena.pk).exists())

    def test_calendario_muestra_solo_mis_notas(self):
        self._login()
        for escala in ('dia', 'semana', 'mes'):
            resp = self.client.get(reverse('agenda:calendario'), {'escala': escala})
            self.assertContains(resp, 'Mis notas', msg_prefix=escala)
            self.assertContains(resp, 'Mi nota', msg_prefix=escala)
            self.assertNotContains(resp, 'Nota de Laura', msg_prefix=escala)

    def test_rutas_de_notas_exigen_acceso_a_agenda(self):
        from usuarios.access_control import ROUTE_ACCESS_MAP
        for ruta in ('agenda:nota_crear', 'agenda:nota_editar', 'agenda:nota_hecha', 'agenda:nota_eliminar'):
            self.assertIn('agenda.view', ROUTE_ACCESS_MAP.get(ruta, []), ruta)

    def test_eliminar_desde_kebab_vuelve_a_la_vista_por_query(self):
        self._login()
        url = reverse('agenda:nota_eliminar', args=[self.mia.pk]) + '?next=/agenda/%3Fescala%3Ddia'
        resp = self.client.post(url)
        self.assertRedirects(resp, '/agenda/?escala=dia', fetch_redirect_response=False)

    def test_nota_de_mas_de_1000_caracteres_no_se_guarda(self):
        self._login()
        antes = self.Nota.objects.count()
        self.client.post(reverse('agenda:nota_crear'), {'texto': 'x' * 1001})
        self.assertEqual(self.Nota.objects.count(), antes)
        self.client.post(reverse('agenda:nota_editar', args=[self.mia.pk]), {'texto': 'x' * 1001})
        self.mia.refresh_from_db()
        self.assertEqual(self.mia.texto, 'Mi nota')

    def test_muestra_todas_las_pendientes_y_solo_las_ultimas_20_hechas(self):
        self.mia.delete()
        hechas = [self.Nota.objects.create(autor=self.user, texto=f'hecha {i}', hecha=True) for i in range(25)]
        pendientes = [self.Nota.objects.create(autor=self.user, texto=f'pendiente {i}') for i in range(22)]
        self._login()
        resp = self.client.get(reverse('agenda:calendario'))
        notas = resp.context['notas']
        self.assertEqual([n for n in notas if not n.hecha], list(reversed(pendientes)))
        self.assertEqual([n for n in notas if n.hecha], list(reversed(hechas))[:20])
        self.assertEqual(resp.context['notas_pendientes'], 22)
        self.assertEqual(resp.context['hechas_ocultas'], 5)
        self.assertContains(resp, '5 notas hechas más viejas no se muestran')



# --- REQ-080: ingresos previstos por colocaciones ---------------------------

from decimal import Decimal

from comercial.models import Venta
from usuarios.models import PerfilAccesoUsuario

from .forms import EventoAgendaForm


LUNES = date(2026, 12, 14)


def _venta(numero, cliente, total, sena=0):
    return Venta.objects.create(numero_pedido=numero, cliente=cliente, valor_total=total, sena=sena)


def _colocacion(fecha, venta=None, titulo='Colocación', **extra):
    datos = {'titulo': titulo, 'tipo': 'colocaciones', 'fecha_evento': fecha,
             'hora_envio': time(8, 0), 'venta': venta}
    datos.update(extra)
    return EventoAgenda.objects.create(**datos)


def _usuario_con_permisos(username, permisos):
    u = User.objects.create_user(username=username, password='pass1234')
    PerfilAccesoUsuario.objects.create(usuario=u, permisos=permisos)
    return u


class IngresosColocacionesCalculoTests(TestCase):

    def setUp(self):
        self.cliente = Cliente.objects.create(
            nombre='Juan', apellido='Pérez', direccion='Calle 123', localidad='La Plata', telefono='2211234567',
        )

    def _calcular(self, fecha=LUNES):
        from .reportes import ingresos_colocaciones
        return ingresos_colocaciones(fecha)

    def test_semana_va_de_lunes_a_sabado(self):
        r = self._calcular()
        self.assertEqual([d['fecha'] for d in r['dias']], [LUNES + timedelta(days=i) for i in range(6)])

    def test_fecha_de_mitad_de_semana_se_lleva_al_lunes(self):
        r = self._calcular(LUNES + timedelta(days=3))
        self.assertEqual(r['lunes'], LUNES)

    def test_total_suma_el_saldo_de_las_ventas_de_la_semana(self):
        _colocacion(LUNES, _venta('PRES-1', self.cliente, 1000, sena=400))
        _colocacion(LUNES + timedelta(days=5), _venta('PRES-2', self.cliente, 500))
        r = self._calcular()
        self.assertEqual(r['total'], Decimal('1100'))
        self.assertEqual(r['dias'][0]['subtotal'], Decimal('600'))
        self.assertEqual(r['dias'][5]['subtotal'], Decimal('500'))

    def test_domingo_y_otras_semanas_no_entran(self):
        _colocacion(LUNES + timedelta(days=6), _venta('PRES-1', self.cliente, 1000))
        _colocacion(LUNES - timedelta(days=1), _venta('PRES-2', self.cliente, 1000))
        _colocacion(LUNES + timedelta(days=7), _venta('PRES-3', self.cliente, 1000))
        r = self._calcular()
        self.assertEqual(r['total'], 0)
        self.assertEqual(sum(len(d['filas']) for d in r['dias']), 0)

    def test_colocacion_sin_venta_se_lista_y_no_suma(self):
        e = _colocacion(LUNES + timedelta(days=1), titulo='Sin vincular')
        r = self._calcular()
        fila = r['dias'][1]['filas'][0]
        self.assertEqual(fila['evento'], e)
        self.assertIsNone(fila['venta'])
        self.assertIsNone(fila['monto'])
        self.assertEqual(r['sin_venta'], 1)
        self.assertEqual(r['total'], 0)

    def test_misma_venta_en_la_semana_suma_una_sola_vez(self):
        v = _venta('PRES-1', self.cliente, 1000)
        _colocacion(LUNES, v)
        _colocacion(LUNES + timedelta(days=2), v)
        r = self._calcular()
        self.assertEqual(r['total'], Decimal('1000'))
        self.assertFalse(r['dias'][0]['filas'][0]['ya_contada'])
        segunda = r['dias'][2]['filas'][0]
        self.assertTrue(segunda['ya_contada'])
        self.assertIsNone(segunda['monto'])
        self.assertEqual(r['dias'][2]['subtotal'], 0)

    def test_cancelada_inactiva_y_otros_tipos_no_entran(self):
        v = _venta('PRES-1', self.cliente, 1000)
        _colocacion(LUNES, v, estado='cancelado')
        _colocacion(LUNES, v, activo=False)
        _colocacion(LUNES, v, tipo='mediciones')
        r = self._calcular()
        self.assertEqual(r['total'], 0)
        self.assertEqual(len(r['dias'][0]['filas']), 0)

    def test_colocacion_ya_avisada_si_entra(self):
        _colocacion(LUNES, _venta('PRES-1', self.cliente, 1000), estado='enviado')
        self.assertEqual(self._calcular()['total'], Decimal('1000'))

    def test_venta_borrada_cuenta_como_sin_venta(self):
        v = _venta('PRES-1', self.cliente, 1000)
        v.deleted_at = timezone.now()
        v.save()
        _colocacion(LUNES, v)
        r = self._calcular()
        self.assertEqual(r['total'], 0)
        self.assertEqual(r['sin_venta'], 1)
        self.assertIsNone(r['dias'][0]['filas'][0]['venta'])

    def test_filas_ordenadas_por_hora(self):
        _colocacion(LUNES, titulo='Tarde', hora_evento=time(15, 0))
        _colocacion(LUNES, titulo='Mañana', hora_evento=time(9, 0))
        r = self._calcular()
        self.assertEqual([f['evento'].titulo for f in r['dias'][0]['filas']], ['Mañana', 'Tarde'])

    def test_venta_con_saldo_a_favor_no_resta_del_total(self):
        pagada_de_mas = _venta('PRES-9', self.cliente, 100000, sena=150000)
        self.assertLess(pagada_de_mas.saldo, 0)
        _colocacion(LUNES, pagada_de_mas)
        _colocacion(LUNES, _venta('PRES-10', self.cliente, 80000))
        r = self._calcular()
        self.assertEqual(r['total'], 80000)
        self.assertEqual(r['dias'][0]['filas'][0]['monto'], 0)

    def test_mostrar_el_cliente_del_evento_no_consulta_por_fila(self):
        for _ in range(3):
            _colocacion(LUNES, cliente=self.cliente)
        with self.assertNumQueries(1):
            r = self._calcular()
            [f['evento'].cliente for d in r['dias'] for f in d['filas']]


class EventoVentaTests(TestCase):

    def setUp(self):
        self.cliente = Cliente.objects.create(
            nombre='Juan', apellido='Pérez', direccion='Calle 123', localidad='La Plata', telefono='2211234567',
        )
        self.num = NumeroAutorizado.objects.create(numero='5491155555555', activo=True)
        self.admin = User.objects.create_user(username='jefa', password='pass1234', is_staff=True)

    def test_borrar_fisicamente_la_venta_deja_la_colocacion_sin_venta(self):
        # Venta.delete() es lógico; el SET_NULL cubre el borrado físico (queryset).
        v = _venta('PRES-1', self.cliente, 1000)
        e = _colocacion(LUNES, v)
        Venta.objects.filter(pk=v.pk).delete()
        e.refresh_from_db()
        self.assertIsNone(e.venta)

    def test_form_ofrece_ventas_con_saldo_y_no_borradas(self):
        con_saldo = _venta('PRES-1', self.cliente, 1000)
        pagada = _venta('PRES-2', self.cliente, 1000, sena=1000)
        borrada = _venta('PRES-3', self.cliente, 1000)
        borrada.deleted_at = timezone.now()
        borrada.save()
        qs = EventoAgendaForm(user=self.admin).fields['venta'].queryset
        self.assertIn(con_saldo, qs)
        self.assertNotIn(pagada, qs)
        self.assertNotIn(borrada, qs)

    def test_form_conserva_la_venta_ya_vinculada_aunque_este_pagada(self):
        pagada = _venta('PRES-2', self.cliente, 1000, sena=1000)
        e = _colocacion(LUNES, pagada)
        qs = EventoAgendaForm(instance=e, user=self.admin).fields['venta'].queryset
        self.assertIn(pagada, qs)

    def test_etiqueta_de_la_venta_muestra_pedido_cliente_y_saldo(self):
        v = _venta('PRES-1', self.cliente, 150000)
        campo = EventoAgendaForm(user=self.admin).fields['venta']
        self.assertEqual(campo.label_from_instance(v), 'PRES-1 · Juan Pérez · saldo $150.000,00')

    def test_form_sin_acceso_a_ventas_no_tiene_el_campo(self):
        u = _usuario_con_permisos('cristian', ['agenda.view'])
        self.assertNotIn('venta', EventoAgendaForm(user=u).fields)

    def test_crear_colocacion_con_venta(self):
        v = _venta('PRES-1', self.cliente, 1000)
        self.client.login(username='jefa', password='pass1234')
        resp = self.client.post(reverse('agenda:crear'), {
            'titulo': 'Colocación Pérez', 'tipo': 'colocaciones', 'fecha_evento': '2026-12-15',
            'hora_envio': '09:00', 'anticipacion_dias': 0, 'destinatarios': [self.num.pk],
            'activo': 'on', 'venta': v.pk,
        })
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(EventoAgenda.objects.get(titulo='Colocación Pérez').venta, v)

    def test_editar_sin_acceso_a_ventas_no_borra_el_vinculo(self):
        v = _venta('PRES-1', self.cliente, 1000)
        e = _colocacion(LUNES, v, titulo='Colocación Pérez')
        e.destinatarios.add(self.num)
        _usuario_con_permisos('cristian', ['agenda.view'])
        self.client.login(username='cristian', password='pass1234')
        resp = self.client.post(reverse('agenda:editar', args=[e.pk]), {
            'titulo': 'Colocación Pérez editada', 'tipo': 'colocaciones', 'fecha_evento': '2026-12-14',
            'hora_envio': '09:00', 'anticipacion_dias': 0, 'destinatarios': [self.num.pk], 'activo': 'on',
        })
        self.assertEqual(resp.status_code, 302)
        e.refresh_from_db()
        self.assertEqual(e.titulo, 'Colocación Pérez editada')
        self.assertEqual(e.venta, v)


class IngresosColocacionesViewTests(TestCase):

    def setUp(self):
        self.cliente = Cliente.objects.create(
            nombre='Juan', apellido='Pérez', direccion='Calle 123', localidad='La Plata', telefono='2211234567',
        )
        self.admin = User.objects.create_user(username='jefa', password='pass1234', is_staff=True)
        self.url = reverse('agenda:ingresos_colocaciones')

    def test_url(self):
        self.assertEqual(self.url, '/agenda/ingresos/')

    def test_sin_login_redirige(self):
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, 302)
        self.assertIn('login', resp['Location'])

    def test_muestra_total_y_colocaciones_de_la_semana(self):
        _colocacion(LUNES, _venta('PRES-1', self.cliente, 150000), titulo='Colocación Pérez')
        _colocacion(LUNES + timedelta(days=2), titulo='Colocación sin venta')
        self.client.login(username='jefa', password='pass1234')
        resp = self.client.get(self.url, {'fecha': '2026-12-16'})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Colocación Pérez')
        self.assertContains(resp, '150.000,00')
        self.assertContains(resp, 'Colocación sin venta')
        self.assertContains(resp, reverse('agenda:editar', args=[EventoAgenda.objects.get(titulo='Colocación sin venta').pk]))
        self.assertContains(resp, 'según los pagos cargados')
        self.assertEqual(resp.context['reporte']['lunes'], LUNES)

    def test_navegacion_entre_semanas(self):
        self.client.login(username='jefa', password='pass1234')
        resp = self.client.get(self.url, {'fecha': '2026-12-16'})
        self.assertContains(resp, '?fecha=2026-12-07')
        self.assertContains(resp, '?fecha=2026-12-21')

    def test_fecha_invalida_usa_la_semana_actual(self):
        self.client.login(username='jefa', password='pass1234')
        resp = self.client.get(self.url, {'fecha': 'basura'})
        self.assertEqual(resp.status_code, 200)
        hoy = timezone.localdate()
        self.assertEqual(resp.context['reporte']['lunes'], hoy - timedelta(days=hoy.weekday()))

    def test_sin_permiso_de_reporte_no_entra(self):
        _usuario_con_permisos('cristian', ['agenda.view'])
        self.client.login(username='cristian', password='pass1234')
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, 302)
        self.assertNotIn('/agenda/ingresos/', resp['Location'])

    def test_con_permiso_de_reporte_entra(self):
        _usuario_con_permisos('vero', ['reportes.colocaciones'])
        self.client.login(username='vero', password='pass1234')
        self.assertEqual(self.client.get(self.url).status_code, 200)

    def test_ruta_registrada_en_permisos(self):
        from usuarios.access_control import ROUTE_ACCESS_MAP
        self.assertEqual(ROUTE_ACCESS_MAP['agenda:ingresos_colocaciones'], ['reportes.colocaciones'])

    def test_agenda_muestra_el_boton_solo_con_permiso(self):
        self.client.login(username='jefa', password='pass1234')
        self.assertContains(self.client.get(reverse('agenda:calendario')), 'Ingresos previstos')
        _usuario_con_permisos('cristian', ['agenda.view'])
        self.client.login(username='cristian', password='pass1234')
        self.assertNotContains(self.client.get(reverse('agenda:calendario')), 'Ingresos previstos')
