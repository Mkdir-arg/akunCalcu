# FEAT-061 — Notas propias en la Agenda

**Estado:** Implementado
**Fecha:** 2026-12-15
**Requerimiento:** [REQ-079](../requerimientos/REQ-079-notas-propias-agenda.md) (pedido #3 de Romina en Novedades → Pedidos)

## Qué hace

En la pantalla de la **Agenda** (`/agenda/`) hay un panel **«Mis notas»**: un anotador personal de
cada usuaria, separado de los eventos. Sirve para lo que no necesita fecha ni aviso («pedir precio de
herrajes», «llamar a Pérez por el vidrio»).

- **Dónde:** al costado del calendario en pantallas anchas; debajo en notebook chica y celular. Está
  en las tres escalas (Día, Semana y Mes).
- **Alta:** se escribe la nota y se toca «Agregar nota». Texto obligatorio, hasta 1000 caracteres.
- **Editar:** se toca el texto de la nota, se abre la edición en el lugar y se guarda.
- **Hecha:** la casilla de la izquierda la marca como hecha (queda tachada y abajo) o la vuelve a
  pendiente. Arriba se ve cuántas quedan pendientes.
- **Borrar:** desde el menú «⋯» de la nota, con confirmación de SweetAlert2.
- **Privacidad:** cada usuaria ve solo sus notas. Las notas no van al calendario, no mandan
  WhatsApp y no entran en el resumen de la dirección ni en el asistente de consultas.
- **Límite de hechas:** se muestran todas las pendientes y solo las **últimas 20 hechas**. Si hay más,
  un texto avisa cuántas no se muestran (siguen guardadas y se ven en el admin).

Después de cada acción la página vuelve a la misma vista que estaba mirando la usuaria.

## Criterios de aceptación

| Criterio | Estado |
|---|---|
| Panel «Mis notas» en la Agenda, separado del calendario | ✅ |
| Alta con texto obligatorio, guarda autora y fecha | ✅ |
| Cada usuaria ve solo sus notas; una ajena da 404 al editar, tildar o borrar | ✅ |
| Editar el texto de una nota | ✅ |
| Marcar como hecha (tachada y abajo) y desmarcar | ✅ |
| Borrar con confirmación SweetAlert2 | ✅ |
| No aparecen en el calendario, ni en WhatsApp, ni en el resumen de la dirección | ✅ |
| Tests de modelo y vistas | ✅ (19 tests nuevos) |

Probado en el navegador con un server local: agregar, editar, tildar, borrar, vista Semana y celular.

## Archivos

| Archivo | Cambio |
|---|---|
| `agenda/models.py` | Modelo `NotaAgenda` (autor, texto, hecha, fechas); orden: pendientes primero y más nuevas arriba |
| `agenda/migrations/0008_notaagenda.py` | Crea la tabla (no toca `EventoAgenda`) |
| `agenda/forms.py` | `NotaAgendaForm`: texto obligatorio, hasta 1000 caracteres, mensajes propios |
| `agenda/views.py` | `calendario` suma las notas al contexto; vistas POST `nota_crear`, `nota_editar`, `nota_hecha`, `nota_eliminar`; `_volver_a_agenda` |
| `agenda/urls.py` | `agenda:nota_crear`, `nota_editar`, `nota_hecha`, `nota_eliminar` (bajo `/agenda/notas/`) |
| `usuarios/access_control.py` | Las 4 rutas registradas en `agenda.view` |
| `agenda/templates/agenda/_notas.html` | Panel nuevo (Taller) |
| `agenda/templates/agenda/evento_calendar.html` | Grilla calendario + panel y JS de edición en el lugar |
| `agenda/admin.py` | Admin de notas |
| `agenda/tests.py` | 19 tests |

## Decisiones técnicas

- **Modelo aparte, no un tipo más de `EventoAgenda`:** un evento exige fecha, hora de envío y
  destinatarios y lo leen el envío de WhatsApp, el resumen y el asistente. Una tabla propia deja las
  notas fuera de todo eso sin tocar ningún filtro.
- **Visibilidad por queryset:** todas las vistas buscan con `autor=request.user` antes del
  `get_object_or_404`, así una nota ajena da 404 y no revela que existe.
- **Rutas registradas en `agenda.view`:** una ruta sin registrar en `ROUTE_ACCESS_MAP` queda abierta a
  cualquier usuario logueado; así quien no tiene acceso a la Agenda tampoco toca notas.
- **Volver a la misma vista:** las vistas reciben `next` por POST (formularios) o por la URL (el kebab
  de borrado hace un POST sin campos propios) y lo validan con `url_has_allowed_host_and_scheme`.
- **Largo máximo en el servidor:** el `maxlength` del navegador no alcanza; el form valida 1000
  caracteres (lo encontró la revisión).
- **Últimas 20 hechas (`NOTAS_HECHAS_VISIBLES`):** en vez de paginar un panel lateral, se ocultan las
  hechas más viejas. Decisión del usuario en la revisión.
- **Sin aviso en vivo:** el polling de `data-live="eventos"` no mira las notas; no hace falta porque
  cada usuaria ve solo las suyas.
