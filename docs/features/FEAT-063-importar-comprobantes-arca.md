# FEAT-063 — Importar a Gastos los comprobantes recibidos de ARCA

**Estado:** Implementado
**Fecha:** 2026-12-16
**Requerimiento:** [REQ-081](../requerimientos/REQ-081-importar-comprobantes-arca-gastos.md) (pedido #4 de Romina en Novedades → Pedidos)

## Qué hace

Pasa a Gastos, **uno por uno**, los comprobantes del CSV que se baja de ARCA en **Mis Comprobantes →
Recibidos**, sin cargarlos a mano.

- **Subir el archivo:** en Gastos, botón **«Importar de ARCA»** (`/comercial/compras/importar-arca/`). Acepta
  solo `.csv` de hasta 1 MB y hasta 1000 comprobantes. Si el archivo no tiene las columnas de ARCA, no está
  en UTF-8 o trae más de 1000 filas, lo rechaza con un mensaje que dice qué pasó.
- **La lista:** cada comprobante con fecha, tipo (Factura A/B/C/M, Nota de crédito…), número
  `PPPPP-NNNNNNNN`, proveedor, CUIT e importe total. Arriba, cuántos hay, cuántos faltan importar y cuántos
  ya se importaron. «Subir otro archivo» vacía la lista.
- **Proveedor:** si ya hay una cuenta con ese CUIT (con o sin guiones), la fila dice «en el sistema: …» y
  tiene **«Importar»**. Si no, tiene **«Crear proveedor e importar»**: crea la cuenta de tipo Proveedores
  con la denominación y el CUIT del archivo (condición de IVA: Responsable Inscripto para A y M,
  Monotributista para C, vacía para B) y sigue al alta.
- **El alta precargada:** abre el formulario de siempre con un aviso «Importando Factura A … de …» y ya
  completos el proveedor, la fecha, el importe total, «con factura», el número de factura, el número de
  pedido y una descripción con neto gravado, IVA y otros tributos. La usuaria revisa, completa el tipo de
  gasto y guarda. **Nada se guarda sin confirmar.** Al guardar vuelve a la lista con «Gasto importado de ARCA».
- **Sin duplicados:** un comprobante ya importado (mismo CUIT, tipo, punto de venta y número) aparece como
  **«Ya importado»** con enlace al gasto, y no se puede volver a importar aunque se suba el archivo de nuevo.
  Si el gasto se borra, el comprobante vuelve a quedar disponible.
- **No se importan:** notas de crédito y de débito, y comprobantes en moneda extranjera. Se muestran con
  «No se importa» y el motivo.
- **El archivo no se guarda:** los datos quedan en la sesión de la usuaria mientras importa.
- **Permiso:** el mismo de **Gastos** (`comercial.gastos`).
- **Celular:** la lista queda en dos columnas: el comprobante (con fecha, proveedor y acción debajo) y el total.

## Criterios de aceptación

| Criterio | Estado |
|---|---|
| Opción «Importar de ARCA» en Gastos; un archivo con otro formato se rechaza con mensaje claro | ✅ |
| Lista con fecha, tipo, número, proveedor, CUIT e importe total | ✅ |
| Cada comprobante indica si el proveedor ya existe | ✅ |
| «Importar» abre el alta precargada; nada se guarda sin confirmar | ✅ |
| Si el proveedor no existe, se crea desde el mismo paso | ✅ |
| Un comprobante ya importado se marca «Ya importado» y no se importa dos veces | ✅ |
| Las notas de crédito se muestran pero no se importan | ✅ |
| El archivo no queda guardado en el servidor | ✅ |
| Solo accede quien tiene permiso de Gastos | ✅ |
| Tests: lectura del CSV, proveedor, duplicados y vistas | ✅ (44 tests nuevos) |

Probado en el navegador con un server local y el archivo real de noviembre (38 comprobantes): crear
proveedor, alta precargada, guardar, «Ya importado», celular (390 px) y escritorio. El archivo real no se
copió al repo; los tests usan datos inventados.

## Archivos

| Archivo | Cambio |
|---|---|
| `comercial/arca.py` | Nuevo: `leer_csv()` lee el CSV de ARCA y devuelve `ComprobanteArca` (número formateado, clave, si se importa y por qué no); `normalizar_cuit()` |
| `comercial/models.py` | `Compra.clave_arca` (`CUIT-tipo-PV-número`, con índice) |
| `comercial/migrations/0025_compra_clave_arca.py` | Agrega la columna vacía; no toca datos |
| `comercial/forms.py` | `clave_arca` excluido de `CompraForm`; `ImportarArcaForm` (solo `.csv`, hasta 1 MB) |
| `comercial/views.py` | Vistas `importar_arca` e `importar_arca_proveedor`; `compra_create` acepta `?arca=` para precargar y graba la clave al guardar |
| `comercial/urls.py` | `comercial:importar_arca` y `comercial:importar_arca_proveedor` |
| `usuarios/access_control.py` | Las dos rutas nuevas bajo `comercial.gastos` |
| `comercial/templates/comercial/compras/importar_arca.html` | Pantalla nueva (Taller) |
| `comercial/templates/comercial/compras/_arca_accion.html` | Acción de cada fila (escritorio y celular) |
| `comercial/templates/comercial/compras/form.html` | Aviso del comprobante y campos ocultos `arca` y `arca_clave` |
| `comercial/templates/comercial/compras/list.html` | Botón secundario «Importar de ARCA» |
| `comercial/tests_arca.py` | 44 tests |

## Decisiones técnicas

Ver [ADR-035](../team/decisions.md).

- **Uno por uno sobre el alta de siempre:** no hay un formulario nuevo de gasto; el alta recibe valores
  iniciales y sigue validando igual.
- **Lista en la sesión, no en la base:** el CSV no se guarda. La fila se identifica por su posición en la
  lista y, al guardar, el formulario manda también la clave del comprobante; si la lista cambió en otra
  pestaña, no se guarda nada y se pide volver a elegirlo.
- **Botón visible en cada fila, no kebab:** excepción a la regla 2 del design system. Importar es la única
  acción de la fila y el motivo de la pantalla; esconderla en un menú agrega un clic a cada comprobante.
- **Importe total, sin desglose:** Gastos no tiene campos de IVA ni percepciones; el detalle va en la descripción.
- **Revisión:** encontró que una lista reemplazada en otra pestaña marcaba el gasto con la clave de otro
  comprobante, y que más de 1000 filas se cortaban sin aviso. Los dos se corrigieron con test primero.

## Pendiente

- Si se hace doble clic muy rápido en «Guardar gasto», pueden quedar dos gastos del mismo comprobante. Riesgo bajo.
- Quien tiene solo permiso de Gastos puede crear proveedores desde ARCA (decisión del diseño).
- La lista no tiene páginas: un mes trae unos 40 comprobantes y el tope es 1000.
