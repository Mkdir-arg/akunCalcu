"""API del asistente de consultas por WhatsApp (REQ-078). Header X-Bot-Secret = RESUMEN_BOT_SECRET."""
import json
import os
import secrets

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from gastos_diarios.models import GastoDiario
from resumenes.services import destinatarios

from . import claude


def _secreto_valido(request):
    esperado = os.environ.get('RESUMEN_BOT_SECRET', '')
    recibido = request.META.get('HTTP_X_BOT_SECRET', '')
    return bool(esperado) and secrets.compare_digest(recibido.encode('utf-8'), esperado.encode('utf-8'))


def _prohibido():
    return JsonResponse({'error': 'forbidden'}, status=403)


@csrf_exempt
@require_POST
def api_mensaje(request):
    if not _secreto_valido(request):
        return _prohibido()
    try:
        cuerpo = json.loads(request.body or b'{}')
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({'error': 'json invalido'}, status=400)
    if not isinstance(cuerpo, dict):
        return JsonResponse({'error': 'json invalido'}, status=400)

    numero = ''.join(c for c in str(cuerpo.get('numero_origen') or '') if c.isdigit())
    texto = str(cuerpo.get('texto') or '').strip()
    if not numero or not texto:
        return JsonResponse({'error': 'numero_origen y texto son obligatorios'}, status=400)

    if numero not in destinatarios():
        return JsonResponse({'tipo': 'gasto'})
    if GastoDiario.objects.filter(numero_origen=numero, estado='borrador').exists():
        return JsonResponse({'tipo': 'gasto'})

    return JsonResponse(claude.responder(numero, texto, es_audio=bool(cuerpo.get('es_audio'))))
