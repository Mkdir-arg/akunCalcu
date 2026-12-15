import calendar as _calendar
import json
import os
from datetime import date, timedelta
from urllib.parse import quote

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DeleteView, UpdateView

from usuarios.access_control import user_has_route_access

from .forms import EventoAgendaForm, NotaAgendaForm
from .models import EventoAgenda, NotaAgenda
from .reportes import ingresos_colocaciones as calcular_ingresos_colocaciones


# Las pendientes se muestran todas; de las hechas, solo las más nuevas.
NOTAS_HECHAS_VISIBLES = 20

NOMBRES_MES = [
    '', 'Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio',
    'Julio', 'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre',
]


def _validar_token(request):
    token = request.headers.get('X-Bot-Secret', '')
    secret = os.environ.get('TELEGRAM_BOT_SECRET', '')
    return bool(secret) and token == secret


class EventoCreateView(LoginRequiredMixin, CreateView):
    model = EventoAgenda
    form_class = EventoAgendaForm
    template_name = 'agenda/evento_form.html'
    success_url = reverse_lazy('agenda:calendario')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        messages.success(self.request, "Evento agendado correctamente.")
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titulo'] = 'Nuevo evento'
        return ctx


class EventoUpdateView(LoginRequiredMixin, UpdateView):
    model = EventoAgenda
    form_class = EventoAgendaForm
    template_name = 'agenda/evento_form.html'
    success_url = reverse_lazy('agenda:calendario')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def form_valid(self, form):
        messages.success(self.request, "Evento actualizado correctamente.")
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titulo'] = 'Editar evento'
        return ctx


class EventoDeleteView(LoginRequiredMixin, DeleteView):
    model = EventoAgenda
    success_url = reverse_lazy('agenda:calendario')

    def form_valid(self, form):
        messages.success(self.request, "Evento eliminado.")
        return super().form_valid(form)


@login_required
def calendario(request):
    from datetime import date as _date, timedelta
    hoy = timezone.localdate()
    escala = request.GET.get('escala', 'mes')
    if escala not in ('mes', 'semana', 'dia'):
        escala = 'mes'

    eventos_qs = list(EventoAgenda.objects.filter(activo=True).exclude(estado='cancelado'))
    ctx = {'hoy': hoy, 'escala': escala}

    if escala == 'mes':
        try:
            anio = int(request.GET.get('anio', hoy.year))
            mes  = int(request.GET.get('mes',  hoy.month))
        except (TypeError, ValueError):
            anio, mes = hoy.year, hoy.month
        if not 1 <= mes <= 12:
            anio, mes = hoy.year, hoy.month

        cal = _calendar.Calendar(firstweekday=0)
        semanas = []
        for semana in cal.monthdatescalendar(anio, mes):
            fila = []
            for dia in semana:
                fila.append({
                    'fecha': dia,
                    'in_month': dia.month == mes,
                    'is_today': dia == hoy,
                    'eventos': [e for e in eventos_qs if e.ocurre_en(dia)],
                })
            semanas.append(fila)

        mes_prev, anio_prev = (12, anio - 1) if mes == 1 else (mes - 1, anio)
        mes_next, anio_next = (1, anio + 1) if mes == 12 else (mes + 1, anio)
        ctx.update({
            'semanas': semanas,
            'anio': anio, 'mes': mes,
            'nombre_mes': NOMBRES_MES[mes],
            'mes_prev': mes_prev, 'anio_prev': anio_prev,
            'mes_next': mes_next, 'anio_next': anio_next,
        })

    elif escala == 'semana':
        try:
            fecha_ref = _date.fromisoformat(request.GET.get('fecha', str(hoy)))
        except (ValueError, TypeError):
            fecha_ref = hoy
        lunes = fecha_ref - timedelta(days=fecha_ref.weekday())
        dias_semana = []
        for i in range(7):
            dia = lunes + timedelta(days=i)
            dias_semana.append({
                'fecha': dia,
                'is_today': dia == hoy,
                'eventos': sorted([e for e in eventos_qs if e.ocurre_en(dia)], key=lambda e: e.hora_agenda()),
            })
        ctx.update({
            'dias_semana': dias_semana,
            'lunes': lunes,
            'domingo': lunes + timedelta(days=6),
            'sem_prev': str(lunes - timedelta(days=7)),
            'sem_next': str(lunes + timedelta(days=7)),
            'nombre_mes_lunes': NOMBRES_MES[lunes.month],
            'nombre_mes_domingo': NOMBRES_MES[(lunes + timedelta(days=6)).month],
        })

    elif escala == 'dia':
        try:
            fecha_ref = _date.fromisoformat(request.GET.get('fecha', str(hoy)))
        except (ValueError, TypeError):
            fecha_ref = hoy
        DIAS_ES = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado', 'Domingo']
        ctx.update({
            'fecha_dia': fecha_ref,
            'eventos_dia': sorted([e for e in eventos_qs if e.ocurre_en(fecha_ref)], key=lambda e: e.hora_agenda()),
            'dia_prev': str(fecha_ref - timedelta(days=1)),
            'dia_next': str(fecha_ref + timedelta(days=1)),
            'nombre_dia': DIAS_ES[fecha_ref.weekday()],
            'nombre_mes_dia': NOMBRES_MES[fecha_ref.month],
        })

    mis_notas = NotaAgenda.objects.filter(autor=request.user)
    pendientes = list(mis_notas.filter(hecha=False))
    hechas = list(mis_notas.filter(hecha=True)[:NOTAS_HECHAS_VISIBLES])
    ctx['notas'] = pendientes + hechas
    ctx['notas_pendientes'] = len(pendientes)
    ctx['hechas_ocultas'] = max(mis_notas.filter(hecha=True).count() - NOTAS_HECHAS_VISIBLES, 0)
    ctx['nota_form'] = NotaAgendaForm()
    ctx['volver'] = request.get_full_path()
    ctx['volver_q'] = quote(ctx['volver'], safe='/')
    ctx['ver_ingresos'] = user_has_route_access(request.user, 'agenda:ingresos_colocaciones')
    return render(request, 'agenda/evento_calendar.html', ctx)


@login_required
def ingresos_colocaciones(request):
    hoy = timezone.localdate()
    try:
        fecha = date.fromisoformat(request.GET.get('fecha', ''))
    except ValueError:
        fecha = hoy
    reporte = calcular_ingresos_colocaciones(fecha)
    lunes = reporte['lunes']
    return render(request, 'agenda/ingresos_colocaciones.html', {
        'reporte': reporte,
        'hoy': hoy,
        'sem_prev': lunes - timedelta(days=7),
        'sem_next': lunes + timedelta(days=7),
        'es_esta_semana': lunes <= hoy <= lunes + timedelta(days=6),
    })


def _volver_a_agenda(request):
    # El kebab de borrado hace POST sin campos propios: `next` llega en la URL.
    destino = request.POST.get('next') or request.GET.get('next', '')
    if destino and url_has_allowed_host_and_scheme(
        destino, allowed_hosts={request.get_host()}, require_https=request.is_secure(),
    ):
        return redirect(destino)
    return redirect('agenda:calendario')


@login_required
@require_POST
def nota_crear(request):
    form = NotaAgendaForm(request.POST)
    if form.is_valid():
        nota = form.save(commit=False)
        nota.autor = request.user
        nota.save()
    else:
        messages.error(request, form.errors['texto'][0])
    return _volver_a_agenda(request)


@login_required
@require_POST
def nota_editar(request, pk):
    nota = get_object_or_404(NotaAgenda, pk=pk, autor=request.user)
    form = NotaAgendaForm(request.POST, instance=nota)
    if form.is_valid():
        form.save()
    else:
        messages.error(request, form.errors['texto'][0])
    return _volver_a_agenda(request)


@login_required
@require_POST
def nota_hecha(request, pk):
    nota = get_object_or_404(NotaAgenda, pk=pk, autor=request.user)
    nota.hecha = not nota.hecha
    nota.save(update_fields=['hecha', 'actualizado_en'])
    return _volver_a_agenda(request)


@login_required
@require_POST
def nota_eliminar(request, pk):
    nota = get_object_or_404(NotaAgenda, pk=pk, autor=request.user)
    nota.delete()
    messages.success(request, "Nota eliminada.")
    return _volver_a_agenda(request)


@login_required
def cliente_info(request, pk):
    """Datos del cliente para autocompletar la dirección en el form de visita."""
    from comercial.models import Cliente
    from django.shortcuts import get_object_or_404
    cliente = get_object_or_404(Cliente, pk=pk, deleted_at__isnull=True)
    direccion = cliente.direccion or ''
    if cliente.localidad:
        direccion = f"{direccion}, {cliente.localidad}".strip(', ')
    return JsonResponse({
        'nombre': cliente.nombre,
        'apellido': cliente.apellido,
        'telefono': cliente.telefono,
        'direccion': direccion,
    })


# --- API para n8n ---

@csrf_exempt
@require_POST
def api_pendientes(request):
    if not _validar_token(request):
        return JsonResponse({'error': 'No autorizado'}, status=401)

    eventos = EventoAgenda.objects.pendientes()
    data = []
    for evento in eventos:
        destinatarios = [
            {'numero': n.numero, 'nombre': n.nombre}
            for n in evento.destinatarios.all() if n.activo
        ]
        if not destinatarios:
            continue
        data.append({
            'id': evento.pk,
            'titulo': evento.titulo,
            'descripcion': evento.descripcion,
            'tipo': evento.tipo,
            'mensaje': evento.mensaje(),
            'destinatarios': destinatarios,
        })

    return JsonResponse({'ok': True, 'eventos': data, 'cantidad': len(data)})


@csrf_exempt
@require_POST
def api_marcar_enviado(request):
    if not _validar_token(request):
        return JsonResponse({'error': 'No autorizado'}, status=401)

    try:
        payload = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'JSON inválido'}, status=400)

    ids = payload.get('ids', [])
    if not isinstance(ids, list):
        return JsonResponse({'error': 'ids debe ser una lista'}, status=400)

    marcados = 0
    for evento in EventoAgenda.objects.filter(pk__in=ids):
        evento.marcar_enviado()
        marcados += 1

    return JsonResponse({'ok': True, 'marcados': marcados})
