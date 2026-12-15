# FEAT-062 — Ingresos previstos por colocaciones

**Estado:** Implementado
**Fecha:** 2026-12-15
**Requerimiento:** [REQ-080](../requerimientos/REQ-080-ingresos-previstos-colocaciones.md) (pedido #2 de Romina en Novedades → Pedidos)

## Qué hace

Reporte semanal, de **lunes a sábado**, con la plata que se espera cobrar en las colocaciones
agendadas. Al colocar se cobra lo que falta de la venta, así que el monto de cada colocación es el
**saldo actual** de su venta, según los pagos cargados en el sistema.

- **Vincular la venta:** en el formulario del evento, cuando el tipo es «Colocaciones», aparece el campo
  **Venta** (con buscador). Ofrece las ventas con saldo pendiente y muestra `PRES-xxx · Cliente · saldo $X`.
  Es opcional. Solo lo ve quien tiene acceso a **Ventas**; para los demás el campo no aparece y, si
  editan el evento, el vínculo que ya tenía se conserva.
- **El reporte:** `/agenda/ingresos/`, desde el botón **«Ingresos previstos»** de la Agenda (abre la
  semana que se está mirando). Muestra cada día con sus colocaciones (hora, título, colocador, venta,
  cliente y saldo), el subtotal del día y el **total de la semana**. Se navega a la semana anterior y
  la siguiente, y «Esta semana» vuelve a la actual.
- **Colocaciones sin venta:** aparecen con la marca «Sin venta» y no suman. Un aviso arriba dice cuántas
  son, para que nadie tome el total como completo. El botón «Vincular venta» abre el evento.
- **Misma venta en varios días:** suma una sola vez, el primer día; los siguientes dicen «Ya sumada».
- **No cuentan:** colocaciones canceladas o inactivas, ventas borradas (la fila queda como sin venta) y
  saldos a favor del cliente (una venta pagada de más cuenta $0).
- **Permiso:** «Ingresos por colocaciones», dentro de **Reportes** en Usuarios. Quien tiene acceso total
  lo ve sin hacer nada; a los demás hay que tildárselo.
- **Celular:** la tabla queda en dos columnas: la colocación (con la hora y la venta debajo) y el saldo.

## Criterios de aceptación

| Criterio | Estado |
|---|---|
| Campo «Venta» opcional con buscador en las colocaciones (número, cliente y saldo) | ✅ |
| Reporte de lunes a sábado, arranca en la semana actual, navega a la anterior y la siguiente | ✅ |
| Colocaciones por día con hora, título, venta, cliente y saldo; subtotal del día y total de la semana | ✅ |
| El monto es el saldo actual de la venta vinculada | ✅ |
| Las colocaciones sin venta se marcan, no suman, se cuentan y se pueden abrir para vincularlas | ✅ |
| Una venta repetida en la semana suma una sola vez | ✅ |
| No cuentan canceladas, inactivas ni ventas borradas | ✅ |
| Tests: campo, cálculo y vistas (login y acceso) | ✅ (28 tests nuevos) |

Probado en el navegador con un server local: total, venta repetida, vincular desde el formulario,
usuario sin acceso a Ventas, celular (390 px) y escritorio.

## Archivos

| Archivo | Cambio |
|---|---|
| `agenda/models.py` | `EventoAgenda.venta`: FK opcional a `comercial.Venta` (`SET_NULL`, `related_name='colocaciones'`) |
| `agenda/migrations/0009_eventoagenda_venta.py` | Agrega la columna vacía; no toca datos |
| `agenda/forms.py` | Campo `venta` solo con acceso a `comercial.ventas`; queryset con saldo > 0 más la ya vinculada; etiqueta con número, cliente y saldo |
| `agenda/reportes.py` | Nuevo: `ingresos_colocaciones(fecha)` arma días, filas, subtotales, total y cantidad sin venta |
| `agenda/views.py` | `user` al form en alta y edición; vista `ingresos_colocaciones`; `ver_ingresos` en la Agenda |
| `agenda/urls.py` | `agenda:ingresos_colocaciones` en `/agenda/ingresos/` |
| `usuarios/access_control.py` | Permiso `reportes.colocaciones` en el módulo Reportes |
| `agenda/templates/agenda/ingresos_colocaciones.html` | Pantalla nueva (Taller) |
| `agenda/templates/agenda/evento_form.html` | Campo Venta visible solo con tipo Colocaciones |
| `agenda/templates/agenda/evento_calendar.html` | Botón «Ingresos previstos» si el usuario tiene el permiso |
| `agenda/tests.py` | 28 tests |

## Decisiones técnicas

Ver [ADR-034](../team/decisions.md).

- **Vínculo explícito colocación → venta:** el número de pedido que se escribe en la agenda (1488,
  1500…) no coincide con la numeración de las ventas (`PRES-2026-xxxx`), así que no se puede deducir.
  En prod, al 15/12, ninguna de las 114 colocaciones se podía vincular sola: hay que hacerlo a mano.
- **Saldo actual, no un monto guardado:** el reporte siempre refleja los pagos cargados hasta ese momento;
  no hay un número que quede viejo.
- **Cálculo fuera de la vista (`agenda/reportes.py`):** se testea sin HTTP y queda disponible para el
  resumen de la dirección si más adelante se quiere sumar.
- **Sin paginación:** el reporte abarca una sola semana.
- **Revisión:** encontró un N+1 al mostrar el cliente del evento y que un saldo a favor restaba del total;
  los dos se corrigieron con test primero.

## Pendiente

- Hoy alguien con el permiso del reporte pero sin acceso a Ventas ve los enlaces a la venta y «Vincular
  venta», que lo devuelven a su pantalla de inicio. Nadie tiene esa combinación al 15/12.
