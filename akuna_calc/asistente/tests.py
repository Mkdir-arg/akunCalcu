import json
from datetime import date, datetime, time, timedelta
from decimal import Decimal
from types import SimpleNamespace
from unittest import mock

import anthropic
from django.contrib.auth.models import User
from django.test import TestCase
from django.utils import timezone

from agenda.models import EventoAgenda
from comercial.models import Cliente, Venta
from gastos_diarios.models import GastoDiario, NumeroAutorizado
from plantillas.models import PedidoFabrica
from presupuestos.models import Presupuesto

from . import consultas
from .models import MensajeAsistente

SECRETO = 'secreto-asistente'
NUMERO = '5491167252190'
URL = '/asistente/api/mensaje/'


def _aware(d, hora=12):
    return timezone.make_aware(datetime(d.year, d.month, d.day, hora), timezone.get_current_timezone())


def _texto(texto, stop='end_turn'):
    return SimpleNamespace(
        stop_reason=stop, content=[SimpleNamespace(type='text', text=texto)],
        usage=SimpleNamespace(input_tokens=10, output_tokens=5, cache_read_input_tokens=0),
    )


def _tool(nombre, entrada, id='tu_1'):
    bloque = SimpleNamespace(type='tool_use', id=id, name=nombre, input=entrada)
    return SimpleNamespace(
        stop_reason='tool_use', content=[bloque],
        usage=SimpleNamespace(input_tokens=10, output_tokens=5, cache_read_input_tokens=0),
    )


class ModeloTests(TestCase):
    def test_str(self):
        m = MensajeAsistente.objects.create(numero=NUMERO, rol='pregunta', texto='hola')
        self.assertIn(NUMERO, str(m))
        self.assertIn('hola', str(m))


class VistaTests(TestCase):
    def setUp(self):
        NumeroAutorizado.objects.create(numero=NUMERO, recibe_resumen=True)
        patcher = mock.patch.dict('os.environ', {'RESUMEN_BOT_SECRET': SECRETO})
        patcher.start()
        self.addCleanup(patcher.stop)

    def post(self, cuerpo, secreto=SECRETO, raw=None):
        headers = {'HTTP_X_BOT_SECRET': secreto} if secreto else {}
        data = raw if raw is not None else json.dumps(cuerpo)
        return self.client.post(URL, data=data, content_type='application/json', **headers)

    def test_sin_secreto_403(self):
        self.assertEqual(self.post({'numero_origen': NUMERO, 'texto': 'x'}, secreto='').status_code, 403)
        self.assertEqual(self.post({'numero_origen': NUMERO, 'texto': 'x'}, secreto='otro').status_code, 403)

    def test_body_invalido_400(self):
        self.assertEqual(self.post(None, raw='no es json').status_code, 400)
        self.assertEqual(self.post({'numero_origen': NUMERO}).status_code, 400)

    @mock.patch('asistente.claude.llamar_api')
    def test_numero_sin_resumen_va_a_gasto(self, api):
        r = self.post({'numero_origen': '5491100000000', 'texto': 'nafta 20000'})
        self.assertEqual(r.json(), {'tipo': 'gasto'})
        api.assert_not_called()

    @mock.patch('asistente.claude.llamar_api')
    def test_borrador_pendiente_va_a_gasto(self, api):
        GastoDiario.objects.create(descripcion='nafta', monto=Decimal('100'), estado='borrador', numero_origen=NUMERO)
        r = self.post({'numero_origen': NUMERO, 'texto': 'si'})
        self.assertEqual(r.json(), {'tipo': 'gasto'})
        api.assert_not_called()

    @mock.patch('asistente.claude.llamar_api')
    def test_respuesta_de_claude_se_guarda(self, api):
        api.return_value = _texto('Hubo *3* ventas.')
        r = self.post({'numero_origen': NUMERO, 'texto': 'cuántas ventas hubo', 'es_audio': True})
        self.assertEqual(r.json(), {'tipo': 'respuesta', 'texto': 'Hubo *3* ventas.'})
        self.assertEqual(MensajeAsistente.objects.filter(numero=NUMERO).count(), 2)
        resp = MensajeAsistente.objects.get(rol='respuesta')
        self.assertEqual(resp.detalle['tokens']['input_tokens'], 10)
        self.assertFalse(resp.detalle['derivado_a_gastos'])

    @mock.patch('asistente.claude.llamar_api')
    def test_es_un_gasto_deriva(self, api):
        api.return_value = _tool('es_un_gasto', {'motivo': 'dicta un gasto'})
        r = self.post({'numero_origen': NUMERO, 'texto': 'nafta 20000'})
        self.assertEqual(r.json(), {'tipo': 'gasto'})
        self.assertTrue(MensajeAsistente.objects.get(rol='respuesta').detalle['derivado_a_gastos'])

    @mock.patch('asistente.claude.llamar_api')
    def test_error_de_anthropic_devuelve_texto_amable(self, api):
        api.side_effect = anthropic.APIConnectionError(request=mock.Mock())
        r = self.post({'numero_origen': NUMERO, 'texto': 'hola'})
        self.assertEqual(r.json(), {'tipo': 'respuesta', 'texto': 'No pude consultar ahora, probá en un rato.'})

    @mock.patch('asistente.claude.llamar_api')
    def test_historial_reciente_va_en_los_mensajes(self, api):
        MensajeAsistente.objects.create(numero=NUMERO, rol='pregunta', texto='ventas de hoy')
        MensajeAsistente.objects.create(numero=NUMERO, rol='respuesta', texto='2 ventas')
        viejo = MensajeAsistente.objects.create(numero=NUMERO, rol='pregunta', texto='muy viejo')
        MensajeAsistente.objects.filter(pk=viejo.pk).update(created_at=timezone.now() - timedelta(hours=2))
        api.return_value = _texto('ok')
        self.post({'numero_origen': NUMERO, 'texto': 'y ayer?'})
        mensajes = api.call_args[0][0]
        self.assertEqual([m['role'] for m in mensajes], ['user', 'assistant', 'user'])
        self.assertNotIn('muy viejo', json.dumps(mensajes))
        self.assertIn('y ayer?', mensajes[-1]['content'])

    @mock.patch('asistente.claude.llamar_api')
    def test_loop_con_tool_use_manda_todos_los_resultados_en_un_mensaje(self, api):
        primera = SimpleNamespace(
            stop_reason='tool_use',
            content=[
                SimpleNamespace(type='tool_use', id='a', name='ventas', input={'desde': '2026-11-02', 'hasta': '2026-11-08'}),
                SimpleNamespace(type='tool_use', id='b', name='agenda', input={'desde': 'mal', 'hasta': 'mal'}),
            ],
            usage=None,
        )
        api.side_effect = [primera, _texto('Listo')]
        r = self.post({'numero_origen': NUMERO, 'texto': 'resumen'})
        self.assertEqual(r.json()['texto'], 'Listo')
        self.assertEqual(api.call_count, 2)
        mensajes = api.call_args_list[1][0][0]
        self.assertEqual(mensajes[-2]['role'], 'assistant')
        self.assertIs(mensajes[-2]['content'], primera.content)
        ultimo = mensajes[-1]
        self.assertEqual(ultimo['role'], 'user')
        self.assertEqual([x['tool_use_id'] for x in ultimo['content']], ['a', 'b'])
        self.assertEqual(json.loads(ultimo['content'][0]['content'])['cantidad'], 0)
        self.assertIn('error', json.loads(ultimo['content'][1]['content']))
        self.assertEqual(MensajeAsistente.objects.get(rol='respuesta').detalle['herramientas'], ['ventas', 'agenda'])

    @mock.patch('asistente.claude.llamar_api')
    def test_agota_vueltas(self, api):
        api.return_value = _tool('ventas', {'desde': '2026-11-02', 'hasta': '2026-11-08'})
        r = self.post({'numero_origen': NUMERO, 'texto': 'x'})
        self.assertEqual(api.call_count, 5)
        self.assertEqual(r.json()['tipo'], 'respuesta')

    @mock.patch('asistente.claude.llamar_api')
    def test_refusal(self, api):
        api.return_value = SimpleNamespace(stop_reason='refusal', content=[], usage=None)
        r = self.post({'numero_origen': NUMERO, 'texto': 'x'})
        self.assertEqual(r.json()['tipo'], 'respuesta')
        self.assertTrue(r.json()['texto'])


class BaseDatos(TestCase):
    def setUp(self):
        self.vendedor = User.objects.create_user('vend', password='x', first_name='Ana', last_name='Paz')
        self.cliente = Cliente.objects.create(nombre='Juan', apellido='Gómez', direccion='Calle 1', localidad='CABA')
        self.hoy = timezone.localdate()

    def presupuesto(self, numero, total, creado, estado='enviado', venta=None):
        p = Presupuesto.objects.create(
            numero=numero, cliente=self.cliente, created_by=self.vendedor, total=Decimal(total),
            estado=estado, fecha_expiracion=self.hoy + timedelta(days=30), venta=venta,
        )
        Presupuesto.objects.filter(pk=p.pk).update(created_at=_aware(creado))
        return p

    def venta(self, total, creada):
        v = Venta.objects.create(numero_pedido='P1', cliente=self.cliente, valor_total=Decimal(total))
        Venta.objects.filter(pk=v.pk).update(created_at=_aware(creada))
        return v


class ConsultasTests(BaseDatos):
    def test_ventas_cantidad_monto_y_variacion(self):
        self.venta('1000', self.hoy)
        self.venta('500', self.hoy - timedelta(days=1))
        self.venta('500', self.hoy - timedelta(days=2))
        borrada = self.venta('999', self.hoy)
        Venta.objects.filter(pk=borrada.pk).update(deleted_at=timezone.now())
        d = consultas.ventas((self.hoy - timedelta(days=1)).isoformat(), self.hoy.isoformat())
        self.assertEqual(d['cantidad'], 2)
        self.assertEqual(d['monto'], 1500.0)
        self.assertEqual(d['periodo_anterior']['cantidad'], 1)
        self.assertEqual(d['variacion_pct'], 200.0)

    def test_fechas_invalidas_devuelven_error(self):
        self.assertIn('error', consultas.ventas('hoy', '2026-01-01'))
        self.assertIn('error', consultas.agenda('2026-01-05', '2026-01-01'))
        self.assertIn('error', consultas.presupuestos(desde='x'))

    def test_presupuestos_activos_son_enviados_de_30_dias(self):
        self.presupuesto('PRES-1', '1000', self.hoy)
        self.presupuesto('PRES-2', '3000', self.hoy - timedelta(days=10))
        self.presupuesto('PRES-3', '9000', self.hoy - timedelta(days=45))
        self.presupuesto('PRES-4', '7000', self.hoy, estado='confirmado')
        borrado = self.presupuesto('PRES-5', '8000', self.hoy)
        Presupuesto.objects.filter(pk=borrado.pk).update(deleted_at=timezone.now())
        d = consultas.presupuestos()
        self.assertEqual(d['cantidad'], 2)
        self.assertEqual(d['monto_total'], 4000.0)
        self.assertEqual([p['numero'] for p in d['mayores']], ['PRES-2', 'PRES-1'])
        self.assertEqual(consultas.presupuestos(estado='confirmado')['cantidad'], 1)
        self.assertEqual(consultas.presupuestos(vendedor='paz')['cantidad'], 2)
        self.assertEqual(consultas.presupuestos(vendedor='nadie')['cantidad'], 0)
        self.assertIn('error', consultas.presupuestos(estado='raro'))

    def test_ver_presupuesto_por_numero_y_por_cliente(self):
        self.presupuesto('PRES-2026-2350', '1000', self.hoy)
        d = consultas.ver_presupuesto('pres-2026-2350')
        self.assertEqual(d['encontrados'], 1)
        p = d['presupuestos'][0]
        self.assertEqual(p['numero'], 'PRES-2026-2350')
        self.assertEqual(p['estado'], 'Enviado')
        self.assertFalse(p['tiene_venta'])
        self.assertEqual(consultas.ver_presupuesto('gómez juan')['encontrados'], 1)
        self.assertEqual(consultas.ver_presupuesto('PRES-0')['encontrados'], 0)

    def test_pedidos_atrasados(self):
        PedidoFabrica.objects.create(numero='PF-1', cliente='A', estado='en_fabrica')
        PedidoFabrica.objects.create(numero='PF-2', cliente='B', estado='en_fabrica')
        PedidoFabrica.objects.create(numero='PF-3', cliente='C', estado='entregado')
        fechas = {'PF-1': self.hoy - timedelta(days=5), 'PF-2': self.hoy + timedelta(days=5)}
        general = consultas.pedidos_fabrica()
        self.assertEqual(general['total'], 2)
        self.assertEqual(general['por_estado'], {'En fábrica': 2})

        with mock.patch.object(PedidoFabrica, 'fecha_comprometida', new=property(
            lambda self: fechas.get(self.numero),
        )):
            atrasados = consultas.pedidos_fabrica(solo_atrasados=True)
        self.assertEqual(atrasados['total'], 1)
        self.assertEqual(atrasados['detalle'][0]['numero'], 'PF-1')
        self.assertEqual(atrasados['detalle'][0]['dias_atraso'], 5)

    def test_agenda_en_rango(self):
        base = {'hora_envio': time(8), 'created_by': self.vendedor}
        EventoAgenda.objects.create(titulo='a', tipo='mediciones', fecha_evento=self.hoy, hora_evento=time(9, 30),
                                    tecnico=self.vendedor, cliente=self.cliente, **base)
        EventoAgenda.objects.create(titulo='b', tipo='llamar', fecha_evento=self.hoy, estado='cancelado', **base)
        EventoAgenda.objects.create(titulo='c', tipo='llamar', fecha_evento=self.hoy + timedelta(days=20), **base)
        d = consultas.agenda(self.hoy.isoformat(), (self.hoy + timedelta(days=3)).isoformat())
        self.assertEqual(d['total'], 1)
        self.assertEqual(d['detalle'][0]['hora'], '09:30')
        self.assertEqual(d['detalle'][0]['responsable'], 'Ana Paz')
        self.assertEqual(d['detalle'][0]['tipo'], 'Mediciones')
