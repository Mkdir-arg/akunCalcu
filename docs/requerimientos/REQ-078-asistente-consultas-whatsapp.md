# REQ-078 — Asistente de consultas por WhatsApp con Claude
**Estado**: En desarrollo
**Fecha**: 2026-11-28
**Solicitante**: Dirección

## User story
Como dirección quiero preguntarle al sistema por WhatsApp, en texto o en audio, cosas como
«¿cuántas ventas tuvimos esta semana?» o «¿en qué quedó el PRES-2026-2350?», para tener el dato
real en segundos sin entrar al sistema.

## Disparadores (sin plantillas nuevas)
1. **Después del resumen**: llega `resumen_listo`, la persona toca «Ver resumen» y se abre la
   ventana de 24 h de Meta. Desde ahí puede seguir preguntando.
2. **En cualquier momento**: la persona escribe o manda un audio («quiero hacerte una consulta»
   o directamente la pregunta). Escribir primero abre la ventana de 24 h, así que la respuesta va
   como texto libre, sin plantilla.

`resumen_listo` se sigue usando solo para avisar del resumen. El asistente nunca escribe primero,
así que no necesita plantilla propia.

## Criterios de aceptación
- [ ] Un número con «Recibe el resumen» manda una pregunta **en texto** y recibe la respuesta con
      datos reales en menos de 20 segundos.
- [ ] Lo mismo **en audio**: se transcribe y se responde.
- [ ] «Quiero hacerte una consulta» sin pregunta concreta → le pregunta qué quiere saber.
- [ ] Una repregunta dentro de los 30 minutos («¿y la semana pasada?») se entiende en contexto.
- [ ] Las cifras de la respuesta coinciden con las de Django. Si ninguna consulta cubre la
      pregunta, responde que todavía no sabe consultar eso y no inventa.
- [ ] Un número **sin** «Recibe el resumen» sigue con el flujo de gastos como hoy.
- [ ] Con un gasto pendiente de confirmar, la respuesta («SÍ», el tipo, etc.) sigue confirmando el
      gasto.
- [ ] Un audio que es un gasto («nafta 20000») de un número con resumen se registra como gasto, no
      como pregunta.

## Descripción de la idea
Los números que reciben el resumen de la dirección pueden hacerle preguntas al sistema por
WhatsApp, en texto o en audio, y reciben la respuesta armada con datos reales de la base.
Ejemplos: «¿cuántas ventas tuvimos esta semana?», «¿cuántos presupuestos activos hay?»,
«¿en qué quedó el PRES-2026-2350?».

Un modelo de lenguaje (Claude) entiende la pregunta, elige qué consulta correr y redacta la
respuesta. **Los números los calcula siempre Django**: Claude no accede a la base, no escribe SQL
y no puede inventar cifras. Es la misma regla del resumen de la dirección (ADR-031).

## Problema que resuelve
Para saber un número, hoy la dirección tiene que entrar al sistema o esperar el resumen de las
19:00. Las preguntas puntuales del día («¿cuánto vendió Valeria esta semana?», «¿se confirmó el
presupuesto de tal cliente?») no tienen un canal rápido.

## Usuarios beneficiados
Solo los números con la casilla **«Recibe el resumen»** (`NumeroAutorizado.recibe_resumen`). Hoy
son 3. Uso estimado: varias preguntas por día.

## Valor para el negocio
- Contestar desde el celular, en segundos, lo que hoy exige una computadora.
- Usa los mismos cálculos que el resumen diario, así que los números coinciden con lo que la
  dirección ya lee.
- Si no se hace, el sistema sigue siendo útil solo para quien está sentado frente a la
  computadora.

## Decisiones tomadas (2026-11-28)
| Tema | Decisión |
|---|---|
| Modelo | **Claude** (API de Anthropic). Modelo por defecto: Claude Opus 5.5 |
| Quién puede preguntar | Solo los números con «Recibe el resumen». No se agrega otra casilla |
| Qué datos ve | Todo el negocio, sin filtrar por vendedor |
| Formato de la pregunta | Texto **y** audio (el audio se transcribe como en el bot de gastos) |
| Acceso a datos | Consultas fijas escritas en Django (*tool use*). Se descarta que Claude escriba SQL |

## Viabilidad técnica
Se puede hacer con el stack actual. Lo único nuevo es la librería `anthropic` y la variable
`ANTHROPIC_API_KEY` en el servicio `web` de Railway.

Flujo:
1. Meta → webhook único del workflow de gastos en n8n (`VfdJhVTZmKj7HoES`).
2. n8n transcribe el audio (si es audio) y manda el texto a Django:
   `POST /asistente/api/mensaje/` con `X-Bot-Secret`.
3. Django decide el camino:
   - El número no tiene «Recibe el resumen» → sigue el flujo de gastos de siempre.
   - Hay un gasto pendiente de confirmar → es la respuesta a ese gasto (flujo actual de
     `api_responder`).
   - Si no, va a Claude con las consultas disponibles. Si Claude detecta que el mensaje es un
     gasto y no una pregunta, se lo devuelve al flujo de gastos.
4. Claude pide una o más consultas → Django las corre (solo lectura) → Claude redacta.
5. Django devuelve el texto y n8n lo manda por WhatsApp. Es texto libre, sin plantilla, porque
   la persona escribió primero (ventana de 24 h).

Consultas de la primera etapa (reusan `resumenes/services.py`):
1. `ventas(desde, hasta, vendedor?)`: cantidad, monto y comparación con el período anterior.
2. `presupuestos(estado?, desde?, hasta?, vendedor?)`: cuántos hay, monto total y los 5 más
   grandes.
3. `ver_presupuesto(numero o cliente)`: detalle de uno.
4. `pedidos_fabrica(estado?, solo_atrasados?)`.
5. `agenda(desde, hasta)`.

Historial corto por número (por ejemplo, los últimos 30 minutos), para que funcionen las
repreguntas («¿y la semana pasada?»).

Costo estimado con Opus 5.5: unos US$ 0,05 por pregunta, alrededor de US$ 30 por mes con 20
preguntas por día. Con *prompt caching* de la parte fija (instrucciones y consultas) baja.

## Apps / módulos afectados
- **`asistente`** (app nueva): endpoint, circuito con Claude, consultas e historial.
- **`resumenes`**: se reusan sus funciones de cálculo, y quizás haya que exponer algunas como
  públicas.
- **`gastos_diarios`**: lectura de `NumeroAutorizado.recibe_resumen` y del gasto pendiente. Sin
  cambios de modelo.
- **n8n** workflow de gastos: rama nueva antes de «Es Mensaje».
- **`usuarios/access_control.py`**: la ruta nueva va en `PUBLIC_ROUTE_KEYS` (trampa conocida de
  las API para n8n).

## Complejidad estimada
Mediano (unos 3 o 4 días para la primera etapa).

## Riesgos
1. **Choque con REQ-075** (agente de clientes por el mismo número de WhatsApp): hay que acordar
   el reparto. Los números internos van al asistente y el resto al agente de clientes.
2. **Choque con el bot de gastos**: un audio o texto de un número con «Recibe el resumen» puede
   ser un gasto o una pregunta. Se resuelve con el orden del paso 3, pero hay que probarlo con
   casos reales.
3. **Datos sin cerrar**: los presupuestos casi nunca pasan a confirmado o cancelado. Responder
   «¿cuántos activos hay?» con la base actual da un número inflado.
4. **Una respuesta equivocada llega directo a la dirección**: por eso Claude solo redacta lo que
   devuelven las consultas, y cada consulta lleva tests contra datos conocidos.

## Preguntas abiertas
- Qué cuenta como **«presupuesto activo»**. Propuesta: «enviado» en los últimos 30 días, igual
  que en el resumen.
- Si cada respuesta se guarda en el sistema (auditoría de quién preguntó qué).
- Qué hacer cuando la pregunta no está cubierta por ninguna consulta. Propuesta: responder «eso
  todavía no lo sé consultar» y registrarla para sumar consultas después.

## Derivó en
_Pendiente — usar /feature REQ-078 para iniciar el desarrollo_
