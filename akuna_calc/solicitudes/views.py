import json
import os

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from django.urls import reverse

from core.avisos import crear_aviso

from .forms import ReasignarSolicitudForm
from .models import SolicitudPresupuesto
from .services import (
    asignar_siguiente_vendedor, bloquear_reparto, buscar_reenvio, vendedores_pool,
)
from .spam import clasificar_spam


def _validar_token(request):
    token = request.headers.get('X-Bot-Secret', '')
    secret = os.environ.get('SOLICITUDES_BOT_SECRET', '')
    return bool(secret) and token == secret


def _payload_solicitud(solicitud, duplicada=False):
    vendedor = solicitud.vendedor
    vendedor_data = None
    if vendedor:
        vendedor_data = {
            'nombre': vendedor.get_full_name() or vendedor.username,
            'email': vendedor.email,
            'whatsapp': solicitud.numero_whatsapp_vendedor,
        }
    return {
        'ok': True,
        'duplicada': duplicada,
        # n8n usa este flag para decidir si reenvía el mail y manda el WhatsApp:
        # cubre en una sola condición el duplicado, el spam descartado y el caso
        # de que no haya vendedores en el pool.
        'notificar': (
            bool(vendedor_data)
            and not duplicada
            and solicitud.estado == SolicitudPresupuesto.ESTADO_ASIGNADA
        ),
        'solicitud_id': solicitud.pk,
        'estado': solicitud.estado,
        'vendedor': vendedor_data,
        'solicitud': {
            'nombre_cliente': solicitud.nombre_cliente,
            'telefono': solicitud.telefono,
            'email': solicitud.email,
            'asunto': solicitud.asunto,
        },
        'mensaje_whatsapp': solicitud.mensaje_whatsapp(),
    }


# ---------------------------------------------------------------------------
# API para n8n (auth por header X-Bot-Secret)
# ---------------------------------------------------------------------------

@csrf_exempt
@require_POST
def api_crear(request):
    """Crea una solicitud, la asigna al próximo vendedor (round-robin) y devuelve
    sus datos para que n8n reenvíe el mail y avise por WhatsApp. Idempotente por
    gmail_thread_id (si n8n reintenta, no duplica) y por cliente: el mismo email o
    teléfono en 24 h devuelve la solicitud existente (FIX-032)."""
    if not _validar_token(request):
        return JsonResponse({'error': 'No autorizado'}, status=401)

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'JSON inválido'}, status=400)

    thread_id = (data.get('gmail_thread_id') or '').strip()
    nombre_cliente = (data.get('nombre_cliente') or '').strip()[:200]
    email = (data.get('email') or '').strip()[:254]
    telefono = (data.get('telefono') or '').strip()[:50]
    mensaje = data.get('mensaje') or ''

    with transaction.atomic():
        # Primero el lock, antes de cualquier lectura (ver bloquear_reparto).
        bloquear_reparto()

        if thread_id:
            existente = SolicitudPresupuesto.objects.filter(gmail_thread_id=thread_id).first()
            if existente:
                return JsonResponse(_payload_solicitud(existente, duplicada=True))

        original = buscar_reenvio(email, telefono)
        if original:
            if mensaje.strip() and mensaje.strip() != original.mensaje.strip():
                fecha = timezone.localtime().strftime('%d/%m %H:%M')
                nota = f'Reenvío del cliente ({fecha}): {mensaje.strip()}'
                original.notas = f'{original.notas}\n{nota}'.strip()
                original.save(update_fields=['notas', 'updated_at'])
            return JsonResponse(_payload_solicitud(original, duplicada=True))

        solicitud = SolicitudPresupuesto(
            nombre_cliente=nombre_cliente,
            email=email,
            telefono=telefono,
            asunto=(data.get('asunto') or '').strip()[:300],
            mensaje=mensaje,
            gmail_thread_id=thread_id,
            origen='email',
        )

        es_spam, motivo = clasificar_spam(
            nombre_cliente=nombre_cliente, email=email, telefono=telefono, mensaje=mensaje,
        )
        if es_spam:
            # Se guarda igual (queda visible en el panel para rescatarla si fue un falso
            # positivo) pero NO se llama a asignar_siguiente_vendedor: el spam no le
            # gasta el turno de la rotación a nadie.
            solicitud.estado = SolicitudPresupuesto.ESTADO_DESCARTADA
            solicitud.notas = f'Descartada automáticamente ({motivo}).'
        else:
            vendedor = asignar_siguiente_vendedor()
            if vendedor:
                solicitud.vendedor = vendedor
                solicitud.estado = SolicitudPresupuesto.ESTADO_ASIGNADA
                solicitud.fecha_asignacion = timezone.now()
            else:
                solicitud.estado = SolicitudPresupuesto.ESTADO_SIN_ASIGNAR
        solicitud.save()

    if solicitud.vendedor_id and solicitud.estado == SolicitudPresupuesto.ESTADO_ASIGNADA:
        crear_aviso(
            solicitud.vendedor,
            f"Solicitud nueva de {solicitud.nombre_cliente or solicitud.email or 'un cliente'}",
            tipo='info',
            url=reverse('solicitudes:lista'),
        )

    return JsonResponse(_payload_solicitud(solicitud), status=201)


@csrf_exempt
@require_POST
def api_recordatorios(request):
    """Resumen diario: un ítem por vendedor con el listado (en una sola línea) de
    todas sus solicitudes asignadas sin contestar, para que n8n mande UN WhatsApp
    por vendedor. Lo dispara el cron diario de las 8:00."""
    if not _validar_token(request):
        return JsonResponse({'error': 'No autorizado'}, status=401)

    grupos = {}
    for solicitud in SolicitudPresupuesto.objects.pendientes():
        grupos.setdefault(solicitud.vendedor_id, []).append(solicitud)

    data = []
    for solicitudes in grupos.values():
        primera = solicitudes[0]
        whatsapp = primera.numero_whatsapp_vendedor
        if not whatsapp:
            continue
        vendedor = primera.vendedor
        listado = ' · '.join(s.resumen_corto() for s in solicitudes)
        data.append({
            'vendedor': vendedor.get_full_name() or vendedor.username,
            'whatsapp': whatsapp,
            'cantidad': len(solicitudes),
            'mensaje': listado,
            'ids': [s.pk for s in solicitudes],
        })

    return JsonResponse({'ok': True, 'solicitudes': data, 'cantidad': len(data)})


@csrf_exempt
@require_POST
def api_marcar_recordatorio(request):
    """Marca como enviado el recordatorio de las solicitudes indicadas (n8n lo llama
    después de mandar los WhatsApp)."""
    if not _validar_token(request):
        return JsonResponse({'error': 'No autorizado'}, status=401)

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'JSON inválido'}, status=400)

    ids = data.get('ids', [])
    if not isinstance(ids, list):
        return JsonResponse({'error': 'ids debe ser una lista'}, status=400)

    ahora = timezone.now()
    marcados = SolicitudPresupuesto.objects.filter(pk__in=ids).update(
        ultimo_recordatorio=ahora, updated_at=ahora,
    )
    return JsonResponse({'ok': True, 'marcados': marcados})


@csrf_exempt
@require_POST
def api_marcar_contestada(request):
    """Marca una solicitud como contestada. n8n la llama cuando detecta que el
    vendedor respondió en el hilo de Gmail (por gmail_thread_id)."""
    if not _validar_token(request):
        return JsonResponse({'error': 'No autorizado'}, status=401)

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'JSON inválido'}, status=400)

    solicitud_id = data.get('solicitud_id')
    thread_id = (data.get('gmail_thread_id') or '').strip()

    qs = SolicitudPresupuesto.objects.filter(estado=SolicitudPresupuesto.ESTADO_ASIGNADA)
    if solicitud_id:
        qs = qs.filter(pk=solicitud_id)
    elif thread_id:
        qs = qs.filter(gmail_thread_id=thread_id)
    else:
        return JsonResponse({'error': 'Falta solicitud_id o gmail_thread_id'}, status=400)

    marcadas = 0
    for solicitud in qs:
        solicitud.marcar_contestada()
        marcadas += 1

    return JsonResponse({'ok': True, 'marcadas': marcadas})


# ---------------------------------------------------------------------------
# Panel web
# ---------------------------------------------------------------------------

@login_required
def solicitud_list(request):
    estado = request.GET.get('estado', '')
    vendedor_id = request.GET.get('vendedor', '')

    qs = SolicitudPresupuesto.objects.select_related('vendedor')
    if estado:
        qs = qs.filter(estado=estado)
    if vendedor_id:
        qs = qs.filter(vendedor_id=vendedor_id)

    paginator = Paginator(qs, 20)
    page_obj = paginator.get_page(request.GET.get('page', 1))

    query_sin_page = '&'.join(
        f'{k}={v}' for k, v in (('estado', estado), ('vendedor', vendedor_id)) if v
    )
    contexto = {
        'page_obj': page_obj,
        'query_sin_page': query_sin_page,
        'estado_filter': estado,
        'vendedor_filter': vendedor_id,
        'vendedores': vendedores_pool(),
        'estado_choices': SolicitudPresupuesto.ESTADO_CHOICES,
    }
    if request.GET.get('partial') == '1':
        return render(request, 'solicitudes/_tabla.html', contexto)
    return render(request, 'solicitudes/solicitud_list.html', contexto)


@login_required
@require_POST
def solicitud_marcar_contestada(request, pk):
    from django.core.exceptions import PermissionDenied
    from usuarios.access_control import user_has_access
    solicitud = get_object_or_404(SolicitudPresupuesto, pk=pk)
    # El vendedor solo puede marcar sus propias solicitudes; el admin (solicitudes.view) cualquiera.
    if solicitud.vendedor_id != request.user.id and not user_has_access(request.user, 'solicitudes.view'):
        raise PermissionDenied
    solicitud.marcar_contestada()
    messages.success(request, "Solicitud marcada como contestada.")
    next_url = request.POST.get('next', '')
    if next_url.startswith('/'):
        return redirect(next_url)
    return redirect('solicitudes:lista')


@login_required
@require_POST
def solicitud_reasignar(request, pk):
    solicitud = get_object_or_404(SolicitudPresupuesto, pk=pk)
    form = ReasignarSolicitudForm(request.POST)
    if not form.is_valid():
        messages.error(request, "Seleccioná un vendedor válido para reasignar.")
        return redirect('solicitudes:lista')

    vendedor = form.cleaned_data['vendedor']
    solicitud.vendedor = vendedor
    # Reasignar una descartada es el rescate manual de un falso positivo del filtro.
    if solicitud.estado in (
        SolicitudPresupuesto.ESTADO_SIN_ASIGNAR, SolicitudPresupuesto.ESTADO_DESCARTADA,
    ):
        solicitud.estado = SolicitudPresupuesto.ESTADO_ASIGNADA
    # Reinicia el reloj del recordatorio: el nuevo vendedor recién recibe la solicitud.
    solicitud.fecha_asignacion = timezone.now()
    solicitud.ultimo_recordatorio = None
    solicitud.save(update_fields=[
        'vendedor', 'estado', 'fecha_asignacion', 'ultimo_recordatorio', 'updated_at',
    ])
    messages.success(request, f"Solicitud reasignada a {vendedor.get_full_name() or vendedor.username}.")
    return redirect('solicitudes:lista')
