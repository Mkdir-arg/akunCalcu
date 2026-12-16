# REQ-081 — Importar a Gastos los comprobantes recibidos de ARCA
**Estado**: Implementado
**Derivó en**: [FEAT-063](../features/FEAT-063-importar-comprobantes-arca.md)
**Fecha**: 2026-12-16
**Solicitante**: Romina (pedido #4 en Novedades → Pedidos)
**Relacionado con**: módulo `comercial` (Gastos = modelo `Compra`, cuentas de proveedores = `Cuenta`)

## Descripción de la idea
Pedido textual: «Necesito poder importar a gastos, 1 x 1, los gastos que están en el registro que bajo de
ARCA para no tener que yo cargarlos».

El registro es el CSV de **Mis Comprobantes → Recibidos** de ARCA (separado por `;`, montos con coma
decimal, fechas `AAAA-MM-DD`). Columnas que importan: fecha de emisión, tipo de comprobante (código ARCA),
punto de venta, número, CUIT y denominación del emisor, moneda, neto gravado, IVA, otros tributos e
importe total.

### Archivo de muestra (noviembre 2026)
- 38 comprobantes de 26 proveedores, del 1 al 20/11, todos en pesos.
- Tipos: 30 Factura A (código 1), 5 Factura B (6), 2 Factura C (11) y 1 Nota de Crédito A (3).
- 8 comprobantes tienen «Otros tributos» (percepciones).

## User Story
> **US-081** — Como administrativa quiero subir el archivo de comprobantes recibidos que bajo de ARCA y
> pasar cada comprobante a Gastos con un clic, revisando los datos antes de guardar, para no tener que
> cargar a mano las facturas de los proveedores.

## Criterios de aceptación
- [x] En Gastos hay una opción **«Importar de ARCA»** para subir el CSV de comprobantes recibidos. Un archivo
      que no tenga ese formato se rechaza con un mensaje claro.
- [x] Se muestra la lista de comprobantes del archivo: fecha, tipo (Factura A/B/C, Nota de crédito…),
      número (`punto de venta-número`), proveedor, CUIT e importe total.
- [x] Cada comprobante indica si el proveedor **ya existe** (cuenta con ese CUIT) o no.
- [x] **Uno por uno:** cada fila tiene «Importar», que abre el alta de gasto **precargada** (proveedor, fecha,
      número de factura, importe total, con factura) para que la usuaria complete lo que falta (tipo de
      gasto, etc.) y guarde. Nada se guarda sin que ella confirme.
- [x] Si el proveedor no existe, se puede crear la cuenta de proveedor con la denominación y el CUIT del
      archivo desde el mismo paso.
- [x] Un comprobante que **ya se importó** (mismo CUIT, tipo, punto de venta y número) aparece marcado
      «Ya importado» y no se puede importar dos veces.
- [x] Las **notas de crédito** se muestran pero no se importan (ver Fuera de alcance).
- [x] El archivo no queda guardado en el servidor: sus datos se usan solo para esa importación.
- [x] Solo accede quien tiene permiso de **Gastos**.
- [x] Tests: lectura del CSV (formato, montos, tipos), detección de proveedor y de duplicados, vistas
      (login, acceso, precarga del alta).

## Fuera de alcance
- Importar todo de una vez (el pedido es uno por uno).
- Notas de crédito y débito: Gastos no admite montos negativos; se tratan aparte si hacen falta.
- Desglose de IVA y percepciones en el gasto: se importa el **importe total**; el detalle queda en la
  descripción.
- Comprobantes en moneda extranjera (el archivo de muestra no tiene).
- Bajar el archivo de ARCA automáticamente.

## Complejidad
Mediano (un día a un día y medio).
