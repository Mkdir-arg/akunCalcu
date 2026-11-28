"""Conversación con Claude para el asistente de WhatsApp (REQ-078).

Claude solo elige qué consulta correr y redacta; las cifras salen de `consultas.py`.
"""
import json
import logging
from datetime import timedelta

import anthropic
from django.utils import timezone

from . import consultas
from .models import MensajeAsistente

logger = logging.getLogger(__name__)

MODELO = 'claude-opus-5-5'
MAX_VUELTAS = 5
MINUTOS_HISTORIAL = 30
MAX_HISTORIAL = 10
TEXTO_ERROR = 'No pude consultar ahora, probá en un rato.'
TEXTO_REHUSO = 'No puedo responder eso. Probá con otra pregunta.'
TEXTO_AGOTADO = 'No pude armar la respuesta. Probá con una pregunta más puntual.'

SISTEMA = """Sos el asistente interno de la dirección de Akuna Aberturas, por WhatsApp. Respondés en español rioplatense, breve y directo.

Reglas:
- Usá SOLO las cifras que devuelven las herramientas. Nunca inventes ni calcules cifras nuevas (ni sumas, ni porcentajes propios).
- Si ninguna herramienta cubre la pregunta, respondé: «Eso todavía no lo sé consultar».
- Si el mensaje es solo «quiero hacerte una consulta» o algo parecido, preguntá qué quiere saber.
- Si el mensaje dicta uno o más gastos («nafta 20000», «compré tornillos 5000») y no es una pregunta, llamá a la herramienta es_un_gasto.
- Si una herramienta devuelve un error, explicalo en una frase y pedí el dato que falta.
- Formato WhatsApp: *negrita*, guiones para listas, sin tablas ni títulos con #. Máximo unos 1200 caracteres.
- Montos como $ 1.250.000. Fechas como dd/mm.
- La fecha de hoy viene al comienzo del mensaje del usuario: usala para resolver «esta semana», «ayer», «el mes pasado». La semana va de lunes a domingo."""

_FECHA = {'type': ['string', 'null'], 'description': 'Fecha YYYY-MM-DD'}


def _opciones(*valores):
    # La API no acepta enum junto a un type con null: el null va como alternativa aparte.
    return {'anyOf': [{'type': 'string', 'enum': list(valores)}, {'type': 'null'}]}


def _herramienta(nombre, descripcion, propiedades):
    return {
        'name': nombre,
        'description': descripcion,
        'strict': True,
        'input_schema': {
            'type': 'object',
            'properties': propiedades,
            'required': list(propiedades),
            'additionalProperties': False,
        },
    }


HERRAMIENTAS = [
    _herramienta(
        'ventas',
        'Cantidad y monto de ventas en un período, comparado con el período anterior de igual largo.',
        {'desde': {'type': 'string', 'description': 'Fecha YYYY-MM-DD'},
         'hasta': {'type': 'string', 'description': 'Fecha YYYY-MM-DD, inclusive'}},
    ),
    _herramienta(
        'presupuestos',
        'Cantidad, monto total y los 5 mayores presupuestos. Sin estado = activos (enviados de los últimos 30 días).',
        {'estado': _opciones('borrador', 'enviado', 'confirmado', 'vencido', 'cancelado'),
         'desde': _FECHA, 'hasta': _FECHA,
         'vendedor': {'type': ['string', 'null'], 'description': 'Nombre, apellido o usuario del vendedor'}},
    ),
    _herramienta(
        'ver_presupuesto',
        'Estado y datos de un presupuesto, por número (PRES-...) o por nombre de cliente.',
        {'texto': {'type': 'string', 'description': 'Número PRES-... o nombre del cliente'}},
    ),
    _herramienta(
        'pedidos_fabrica',
        'Pedidos de fábrica: conteo por estado y los primeros 5. Sin estado excluye entregados y cancelados.',
        {'estado': _opciones('recibido', 'en_fabrica', 'en_produccion', 'terminado', 'entregado', 'cancelado'),
         'solo_atrasados': {'type': ['boolean', 'null']}},
    ),
    _herramienta(
        'agenda',
        'Eventos de la agenda (colocaciones, mediciones, servicio técnico, etc.) en un rango de fechas.',
        {'desde': {'type': 'string', 'description': 'Fecha YYYY-MM-DD'},
         'hasta': {'type': 'string', 'description': 'Fecha YYYY-MM-DD, inclusive'}},
    ),
    _herramienta(
        'es_un_gasto',
        'Usala cuando el mensaje dicta gastos para registrar y no es una pregunta.',
        {'motivo': {'type': 'string', 'description': 'Por qué el mensaje es un gasto'}},
    ),
]

_CONSULTAS = {
    'ventas': consultas.ventas,
    'presupuestos': consultas.presupuestos,
    'ver_presupuesto': consultas.ver_presupuesto,
    'pedidos_fabrica': consultas.pedidos_fabrica,
    'agenda': consultas.agenda,
}


def llamar_api(mensajes):
    """Única puerta hacia Anthropic (los tests la reemplazan)."""
    client = anthropic.Anthropic(timeout=30.0, max_retries=1)
    return client.beta.messages.create(
        model=MODELO,
        max_tokens=4000,
        betas=['server-side-fallback-2026-07-01'],
        fallbacks='default',
        output_config={'effort': 'low'},
        cache_control={'type': 'ephemeral'},
        system=SISTEMA,
        tools=HERRAMIENTAS,
        messages=mensajes,
    )


def _historial(numero):
    desde = timezone.now() - timedelta(minutes=MINUTOS_HISTORIAL)
    filas = list(
        MensajeAsistente.objects.filter(numero=numero, created_at__gte=desde)
        .order_by('-created_at', '-id')[:MAX_HISTORIAL]
    )[::-1]
    mensajes = []
    for fila in filas:
        if fila.detalle.get('derivado_a_gastos'):
            continue
        rol = 'user' if fila.rol == MensajeAsistente.ROL_PREGUNTA else 'assistant'
        if mensajes and mensajes[-1]['role'] == rol:
            mensajes[-1]['content'] += '\n' + fila.texto
        else:
            mensajes.append({'role': rol, 'content': fila.texto})
    while mensajes and mensajes[0]['role'] != 'user':
        mensajes.pop(0)
    return mensajes


def _ejecutar(bloque):
    """Corre una herramienta de consulta. Devuelve (contenido_json, es_error)."""

    funcion = _CONSULTAS.get(bloque.name)
    entrada = bloque.input if isinstance(bloque.input, dict) else {}
    if funcion is None:
        return json.dumps({'error': f'herramienta desconocida: {bloque.name}'}), True
    try:
        return json.dumps(funcion(**entrada), ensure_ascii=False), False
    except Exception as exc:
        logger.exception('Falló la herramienta %s del asistente', bloque.name)
        return json.dumps({'error': str(exc)}), True


def _tokens(response):
    uso = getattr(response, 'usage', None)
    if uso is None:
        return {}
    return {
        'input_tokens': getattr(uso, 'input_tokens', 0),
        'output_tokens': getattr(uso, 'output_tokens', 0),
        'cache_read_input_tokens': getattr(uso, 'cache_read_input_tokens', 0) or 0,
    }


def _conversar(mensajes, detalle):
    """Loop manual de tool use. Devuelve ('respuesta', texto) o ('gasto', '')."""
    for _ in range(MAX_VUELTAS):
        response = llamar_api(mensajes)
        for clave, valor in _tokens(response).items():
            detalle['tokens'][clave] = detalle['tokens'].get(clave, 0) + (valor or 0)

        if response.stop_reason == 'tool_use':
            usos = [b for b in response.content if b.type == 'tool_use']
            if any(b.name == 'es_un_gasto' for b in usos):
                detalle['derivado_a_gastos'] = True
                return 'gasto', ''
            mensajes.append({'role': 'assistant', 'content': response.content})
            resultados = []
            for bloque in usos:
                detalle['herramientas'].append(bloque.name)
                contenido, es_error = _ejecutar(bloque)
                resultado = {'type': 'tool_result', 'tool_use_id': bloque.id, 'content': contenido}
                if es_error:
                    resultado['is_error'] = True
                resultados.append(resultado)
            mensajes.append({'role': 'user', 'content': resultados})
            continue

        if response.stop_reason == 'refusal':
            return 'respuesta', TEXTO_REHUSO
        texto = '\n'.join(b.text for b in response.content if b.type == 'text').strip()
        return 'respuesta', texto or TEXTO_AGOTADO
    return 'respuesta', TEXTO_AGOTADO


def responder(numero, texto, es_audio=False):
    """Devuelve {'tipo': 'respuesta'|'gasto', 'texto': ...} y guarda la conversación."""
    hoy = timezone.localdate()
    mensajes = _historial(numero)
    mensajes.append({'role': 'user', 'content': f'[Hoy es {hoy.isoformat()}, {_DIAS[hoy.weekday()]}]\n{texto}'})
    detalle = {'herramientas': [], 'tokens': {}, 'derivado_a_gastos': False, 'es_audio': es_audio}

    try:
        tipo, respuesta = _conversar(mensajes, detalle)
    except Exception:
        logger.exception('Error consultando a Anthropic desde el asistente')
        return {'tipo': 'respuesta', 'texto': TEXTO_ERROR}

    MensajeAsistente.objects.create(
        numero=numero, rol=MensajeAsistente.ROL_PREGUNTA, texto=texto, detalle={'es_audio': es_audio},
    )
    MensajeAsistente.objects.create(
        numero=numero, rol=MensajeAsistente.ROL_RESPUESTA,
        texto=respuesta or '(derivado a gastos)', detalle=detalle,
    )
    if tipo == 'gasto':
        return {'tipo': 'gasto'}
    return {'tipo': 'respuesta', 'texto': respuesta}


_DIAS = ['lunes', 'martes', 'miércoles', 'jueves', 'viernes', 'sábado', 'domingo']
