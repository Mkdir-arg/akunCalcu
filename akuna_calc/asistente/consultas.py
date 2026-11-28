"""Consultas de SOLO LECTURA que el asistente puede pedir (REQ-078).

Todas devuelven dicts JSON-serializables. Los números salen siempre de acá: Claude solo redacta.
"""
import re
from datetime import date, timedelta
from decimal import Decimal

from django.db.models import Q
from django.utils import timezone

from agenda.models import EventoAgenda
from plantillas.models import PedidoFabrica
from presupuestos.models import Presupuesto
from resumenes.services import DIAS_VENTANA, _limites, _monto, _nombre, _ventas

LIMITE_PRESUPUESTOS = 5
LIMITE_PEDIDOS = 5
LIMITE_AGENDA = 10
LIMITE_BUSQUEDA = 5


class FechaInvalida(ValueError):
    pass


def _fecha(valor, campo):
    if valor in (None, ''):
        return None
    try:
        return date.fromisoformat(str(valor))
    except ValueError:
        raise FechaInvalida(f'{campo} debe tener formato YYYY-MM-DD')


def _rango_obligatorio(desde, hasta):
    d, h = _fecha(desde, 'desde'), _fecha(hasta, 'hasta')
    if d is None or h is None:
        raise FechaInvalida('desde y hasta son obligatorios (YYYY-MM-DD)')
    if h < d:
        raise FechaInvalida('hasta no puede ser anterior a desde')
    return d, h


def ventas(desde=None, hasta=None):
    try:
        d, h = _rango_obligatorio(desde, hasta)
    except FechaInvalida as e:
        return {'error': str(e)}
    dias = (h - d).days + 1
    h_ant = d - timedelta(days=1)
    d_ant = h_ant - timedelta(days=dias - 1)
    inicio, fin = _limites(d, h)
    inicio_ant, fin_ant = _limites(d_ant, h_ant)
    return {
        'desde': d.isoformat(), 'hasta': h.isoformat(),
        **_ventas(inicio, fin, inicio_ant, fin_ant),
        'periodo_anterior_desde': d_ant.isoformat(), 'periodo_anterior_hasta': h_ant.isoformat(),
    }


def _fila_presupuesto(p):
    return {
        'numero': p.numero,
        'cliente': str(p.cliente),
        'vendedor': _nombre(p.created_by),
        'monto': _monto(p.total),
        'estado': p.get_estado_display(),
        'fecha': timezone.localtime(p.created_at).date().isoformat(),
    }


def presupuestos(estado=None, desde=None, hasta=None, vendedor=None):
    try:
        d, h = _fecha(desde, 'desde'), _fecha(hasta, 'hasta')
    except FechaInvalida as e:
        return {'error': str(e)}
    validos = dict(Presupuesto.ESTADO_CHOICES)
    if estado and estado not in validos:
        return {'error': f'estado inválido; valores posibles: {", ".join(validos)}'}
    activos = not estado
    criterio = ''
    if activos:
        estado = 'enviado'
        if d is None and h is None:
            d = timezone.localdate() - timedelta(days=DIAS_VENTANA)
            criterio = 'activos = enviados creados en los últimos 30 días'
    qs = Presupuesto.objects.filter(estado=estado, deleted_at__isnull=True).select_related('cliente', 'created_by')
    if d:
        qs = qs.filter(created_at__gte=_limites(d, d)[0])
    if h:
        qs = qs.filter(created_at__lt=_limites(h, h)[1])
    if vendedor and vendedor.strip():
        v = vendedor.strip()
        qs = qs.filter(
            Q(created_by__first_name__icontains=v) | Q(created_by__last_name__icontains=v)
            | Q(created_by__username__icontains=v)
        )
    filas = list(qs)
    top = sorted(filas, key=lambda p: p.total, reverse=True)[:LIMITE_PRESUPUESTOS]
    return {
        'estado': estado,
        'criterio': criterio,
        'desde': d.isoformat() if d else None,
        'hasta': h.isoformat() if h else None,
        'cantidad': len(filas),
        'monto_total': _monto(sum((p.total for p in filas), Decimal('0'))),
        'mayores': [_fila_presupuesto(p) for p in top],
    }


def ver_presupuesto(texto=None):
    texto = (texto or '').strip()
    if not texto:
        return {'error': 'falta el número de presupuesto o el cliente'}
    qs = Presupuesto.objects.filter(deleted_at__isnull=True).select_related('cliente', 'created_by', 'venta')
    if re.match(r'^PRES-', texto, re.IGNORECASE):
        qs = qs.filter(numero__iexact=texto)
    else:
        for palabra in texto.split():
            qs = qs.filter(
                Q(cliente__nombre__icontains=palabra) | Q(cliente__apellido__icontains=palabra)
                | Q(cliente__razon_social__icontains=palabra)
            )
        qs = qs.order_by('-created_at')
    encontrados = list(qs[:LIMITE_BUSQUEDA])
    return {
        'encontrados': len(encontrados),
        'presupuestos': [
            {
                **_fila_presupuesto(p),
                'fecha_expiracion': p.fecha_expiracion.isoformat(),
                'tiene_venta': bool(p.venta_id and p.venta.deleted_at is None),
            }
            for p in encontrados
        ],
    }


def pedidos_fabrica(estado=None, solo_atrasados=None):
    validos = dict(PedidoFabrica.ESTADO_CHOICES)
    if estado and estado not in validos:
        return {'error': f'estado inválido; valores posibles: {", ".join(validos)}'}
    hoy = timezone.localdate()
    qs = PedidoFabrica.objects.prefetch_related('ordenes')
    if estado:
        qs = qs.filter(estado=estado)
    else:
        qs = qs.exclude(estado__in=PedidoFabrica.ESTADOS_CERRADOS)
    pedidos = list(qs)
    if solo_atrasados:
        desde_ventana = hoy - timedelta(days=DIAS_VENTANA)
        pedidos = [p for p in pedidos if p.esta_atrasado and p.fecha_comprometida >= desde_ventana]
    por_estado = {}
    for p in pedidos:
        nombre = p.get_estado_display()
        por_estado[nombre] = por_estado.get(nombre, 0) + 1
    pedidos.sort(key=lambda p: (p.fecha_comprometida is None, p.fecha_comprometida or hoy))
    return {
        'total': len(pedidos),
        'solo_atrasados': bool(solo_atrasados),
        'ventana_dias_atrasados': DIAS_VENTANA if solo_atrasados else None,
        'por_estado': por_estado,
        'detalle': [
            {
                'numero': p.numero, 'cliente': p.cliente, 'estado': p.get_estado_display(),
                'fecha_comprometida': p.fecha_comprometida.isoformat() if p.fecha_comprometida else None,
                'dias_atraso': (hoy - p.fecha_comprometida).days if p.esta_atrasado else 0,
            }
            for p in pedidos[:LIMITE_PEDIDOS]
        ],
    }


def agenda(desde=None, hasta=None):
    try:
        d, h = _rango_obligatorio(desde, hasta)
    except FechaInvalida as e:
        return {'error': str(e)}
    eventos = list(
        EventoAgenda.objects.filter(activo=True, fecha_evento__gte=d, fecha_evento__lte=h)
        .exclude(estado='cancelado')
        .select_related('cliente', 'colocador', 'tecnico')
        .order_by('fecha_evento', 'hora_evento')
    )
    return {
        'desde': d.isoformat(), 'hasta': h.isoformat(),
        'total': len(eventos),
        'detalle': [
            {
                'fecha': e.fecha_evento.isoformat(),
                'hora': e.hora_evento.strftime('%H:%M') if e.hora_evento else None,
                'tipo': e.get_tipo_display(),
                'cliente': str(e.cliente) if e.cliente_id else '',
                'responsable': e.colocador.nombre if e.colocador_id else (_nombre(e.tecnico) if e.tecnico_id else ''),
            }
            for e in eventos[:LIMITE_AGENDA]
        ],
    }
