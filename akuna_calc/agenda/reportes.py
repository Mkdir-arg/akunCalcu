from datetime import timedelta
from decimal import Decimal

from .models import EventoAgenda


DIAS_REPORTE = 6  # lunes a sábado


def ingresos_colocaciones(fecha):
    """Saldo que falta cobrar de las ventas con colocación en la semana de `fecha`.

    Cada venta suma una sola vez, el primer día en que aparece; las colocaciones
    sin venta (o con la venta borrada) se listan pero no suman.
    """
    lunes = fecha - timedelta(days=fecha.weekday())
    sabado = lunes + timedelta(days=DIAS_REPORTE - 1)
    eventos = (
        EventoAgenda.objects
        .filter(tipo='colocaciones', activo=True, fecha_evento__range=(lunes, sabado))
        .exclude(estado='cancelado')
        .select_related('venta__cliente', 'colocador', 'cliente')
    )
    por_dia = {lunes + timedelta(days=i): [] for i in range(DIAS_REPORTE)}
    for evento in eventos:
        por_dia[evento.fecha_evento].append(evento)

    contadas = set()
    dias = []
    total = Decimal('0')
    sin_venta = 0
    for dia, eventos_dia in por_dia.items():
        filas = []
        subtotal = Decimal('0')
        for evento in sorted(eventos_dia, key=lambda e: (e.hora_agenda(), e.pk)):
            venta = evento.venta if evento.venta and evento.venta.deleted_at is None else None
            ya_contada = venta is not None and venta.pk in contadas
            monto = None
            if venta is None:
                sin_venta += 1
            elif not ya_contada:
                contadas.add(venta.pk)
                monto = max(venta.saldo, Decimal('0'))  # un saldo a favor no se cobra
                subtotal += monto
            filas.append({'evento': evento, 'venta': venta, 'monto': monto, 'ya_contada': ya_contada})
        total += subtotal
        dias.append({'fecha': dia, 'filas': filas, 'subtotal': subtotal})

    return {
        'lunes': lunes,
        'sabado': sabado,
        'dias': dias,
        'total': total,
        'sin_venta': sin_venta,
        'cantidad': sum(len(d['filas']) for d in dias),
    }
