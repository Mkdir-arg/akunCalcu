# REQ-080 — Reporte semanal de ingresos previstos por colocaciones
**Estado**: Implementado
**Derivó en**: [FEAT-062](../features/FEAT-062-ingresos-previstos-colocaciones.md)
**Fecha**: 2026-12-15
**Solicitante**: Romina (pedido #2 en Novedades → Pedidos, 24/11/2026)
**Relacionado con**: módulo `agenda` (eventos tipo «Colocaciones») y `comercial.Venta` (saldo)

## Descripción de la idea
Pedido textual: «Necesitamos que mediante las colocaciones que se agendan en la semana, se pueda sacar
un reporte de los ingresos previstos de lunes a sábado».

La idea: al colocar se cobra lo que falta de la venta, así que los ingresos previstos de la semana son
la suma de los **saldos** de las ventas que se colocan esa semana.

### Diagnóstico de datos (prod, 15/12/2026)
Hoy la colocación **no está vinculada** a su venta:
- 114 colocaciones entre −90 y +60 días; 112 tienen «número de pedido», pero solo 4 coinciden con una
  venta. Ese número (1488, 1500…) es una numeración propia que no está en ningún modelo del sistema
  (las ventas usan `PRES-2026-xxxx` y los clientes no coinciden con ese presupuesto).
- El campo `cliente` del evento no se usa (0 de 114); el cliente va escrito en el título.

**Decisión del usuario:** vincular cada colocación a su venta y tomar el saldo de la venta.

## User Story
> **US-080** — Como administrativa quiero vincular cada colocación de la agenda con su venta y sacar un
> reporte de lunes a sábado con lo que se espera cobrar en esas colocaciones, para saber cuánta plata
> entra en la semana.

## Criterios de aceptación
- [x] En el formulario del evento, cuando el tipo es «Colocaciones», hay un campo **Venta** con buscador
      (número, cliente y saldo). Es opcional: un evento sin venta se sigue pudiendo guardar.
- [x] Hay un reporte **«Ingresos previstos por colocaciones»** de una semana de **lunes a sábado**, que
      arranca en la semana actual y permite ir a la anterior y la siguiente.
- [x] Por cada día muestra sus colocaciones (hora, título, venta, cliente y saldo) y el subtotal del día;
      al final, el **total de la semana**.
- [x] El monto de cada colocación es el **saldo actual** de la venta vinculada.
- [x] Las colocaciones **sin venta vinculada** aparecen en el reporte marcadas «Sin venta vinculada», no
      suman y se informa cuántas son, para que nadie tome el total como completo. Desde ahí se puede
      abrir el evento para vincularla.
- [x] Si la misma venta se coloca en más de un día de la semana, su saldo se suma **una sola vez**.
- [x] No cuentan las colocaciones canceladas ni inactivas, ni las ventas borradas.
- [x] Tests: campo nuevo, cálculo del total (incluye sin venta y venta repetida), vistas (login, acceso).

## Fuera de alcance
- Vincular automáticamente las colocaciones viejas (el número de la agenda no sirve para eso).
- Exportar a Excel o PDF.
- Montos en dólares: el saldo de la venta ya está en pesos.

## Complejidad
Mediano (cerca de un día).
