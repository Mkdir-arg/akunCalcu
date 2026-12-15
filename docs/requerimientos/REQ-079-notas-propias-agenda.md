# REQ-079 — Notas propias en la Agenda
**Estado**: Implementado
**Derivó en**: [FEAT-061](../features/FEAT-061-notas-propias-agenda.md)
**Fecha**: 2026-12-15
**Solicitante**: Romina (pedido #3 en Novedades → Pedidos, 24/11/2026)
**Relacionado con**: módulo `agenda` (eventos con recordatorio por WhatsApp)

## Descripción de la idea
Pedido textual: «Necesito poder poner un apartado en agenda, para que las chicas puedan poner
anotaciones propias (que no esté dentro de agenda)».

Hoy todo lo que se carga en la Agenda es un **evento**: tiene fecha, hora de envío, destinatarios
y manda un recordatorio por WhatsApp. No hay dónde anotar algo suelto («llamar a Pérez por el
vidrio», «pedir precio de herrajes») sin armar un evento.

Se agrega en la pantalla de la Agenda un panel **«Mis notas»**: un anotador personal de cada
usuaria, separado del calendario y sin avisos por WhatsApp.

## User Story
> **US-079** — Como usuaria de la oficina quiero anotar mis propias notas en un apartado de la
> Agenda, separado de los eventos, para tener a mano mis pendientes sin cargar un evento ni mandar
> recordatorios.

## Criterios de aceptación
- [x] En la pantalla de la Agenda hay un panel **«Mis notas»**, separado del calendario.
- [x] La usuaria escribe una nota (texto obligatorio) y la guarda; queda con su autora y la fecha de creación.
- [x] Cada usuaria ve **solo sus notas**; no puede ver, editar ni borrar las de otra (404).
- [x] Puede **editar** el texto de una nota.
- [x] Puede **marcarla como hecha** (queda tachada y abajo) y desmarcarla.
- [x] Puede **borrarla**, con confirmación SweetAlert2.
- [x] Las notas **no** aparecen en el calendario, **no** generan recordatorios por WhatsApp y **no** entran en el resumen de la dirección.
- [x] Tests: modelo (`__str__`), vistas (login requerido, usuaria ajena → 404, alta/edición/borrado).

Decisión de la revisión: se muestran todas las pendientes y solo las últimas 20 hechas.

## Fuera de alcance
- Notas compartidas entre usuarias.
- Fecha o recordatorio en la nota (para eso está el evento).

## Complejidad
Pequeño (2 a 3 horas).
