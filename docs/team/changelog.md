# Changelog — AkunCalcu

> Registro cronológico de todos los cambios implementados por el equipo.

## Formato de entrada

```
### [FECHA] Título del cambio
**Sprint**: Sprint N
**User Story**: Como [usuario]...
**Archivos modificados**: lista de archivos
**Descripción**: qué se hizo y por qué.
```

---

## 2026-12-16 — FEAT-063: importar comprobantes de ARCA a Gastos

En Gastos hay un botón «Importar de ARCA»: se sube el CSV de Mis Comprobantes → Recibidos y aparece la lista de comprobantes. Cada uno se pasa a Gastos con un clic, que abre el alta ya completa (proveedor, fecha, total, número de factura y detalle de IVA en la descripción) para revisar y guardar. Si el proveedor no existe, se crea desde ahí con el CUIT del archivo. Un comprobante ya importado queda marcado y no se carga dos veces. Las notas de crédito y débito y los comprobantes en otra moneda no se importan. El archivo no se guarda. Pedido #4 de Romina (REQ-081).

---

## 2026-12-16 — FIX-035: total de «Ingresos previstos» en celular

En celular, el total de la semana queda alineado con su etiqueta a la izquierda; en escritorio sigue a la derecha.

---

## 2026-12-15 — FEAT-062: ingresos previstos por colocaciones

En la Agenda hay un botón «Ingresos previstos» con un reporte de lunes a sábado: lo que se espera cobrar en las colocaciones de la semana, que es el saldo actual de la venta de cada una. Para eso, las colocaciones tienen un campo «Venta» nuevo. Las que no tienen venta se marcan y no suman; una venta que se coloca en varios días suma una sola vez. Permiso nuevo «Ingresos por colocaciones» en Reportes. Pedido #2 de Romina (REQ-080).

---

## 2026-12-15 — FEAT-061: notas propias en la Agenda

En la Agenda hay un panel «Mis notas»: cada usuaria anota sus pendientes sin cargar un evento. Puede editarlas, tildarlas como hechas y borrarlas. Solo las ve ella, no mandan WhatsApp y no entran en el resumen. Se muestran todas las pendientes y las últimas 20 hechas. Pedido #3 de Romina (REQ-079).

---

## 2026-12-10 — FIX-034: formulario enviado dos veces en el mismo minuto

Si el cliente manda el formulario dos veces seguidas y los dos mails llegan juntos, el pedido ya no se reparte a las dos vendedoras: las altas se procesan de a una y la segunda copia se suma a la primera.

---

## 2026-11-20 — FIX-033: formulario web sin consulta

Si el cliente no escribe nada en la consulta, la solicitud igual trae nombre, email, teléfono y localidad (antes llegaba vacía).

---

## 2026-11-20 — FIX-032: pedidos del formulario web duplicados

Si el cliente manda el formulario dos veces, el pedido ya no se reparte a las dos vendedoras: dentro de las 24 h, el mismo email o teléfono se suma a la solicitud que ya existe.

---

## 2026-11-16 — FEAT-060: pedidos al desarrollo

Nuevo ítem **Pedidos al desarrollo** (y botones en Novedades): cualquier usuario levanta un pedido con título, etiqueta (Error, Mejora, Nueva funcionalidad, Consulta) y comentario, y lo sigue como un ticket. El administrador (acceso total) ve todos, filtra por estado y etiqueta, comenta y cambia el estado (Nuevo → En análisis → En desarrollo → Resuelto / Descartado); cada cambio queda en el hilo, y quien lo pidió puede responder. Migración `novedades/0002` (REQ-077).

---

## 2026-11-11 — FIX-031: selección masiva de perfiles

En Configuración › Perfiles vuelven a andar el check «todos», el contador, «Aplicar precio masivo» y los filtros. El rediseño «Taller» había borrado el script de la pantalla.

---

## 2026-11-11 — FEAT-059: simulador de conversación del agente

Nueva opción **Agente → Simulador**: se le escribe al asistente como si fuera un cliente y responde con la configuración real (firma, tono, modelo, horario y base de conocimiento). Chat con burbujas e indicador «escribiendo…», canal y fecha/hora simulada (para probar fuera de horario), y «Detrás de escena» en cada respuesta (conocimiento usado, acción que habría tomado, modelo y tokens). No envía nada a nadie. Primer uso del motor de conversación en Django (`agente/motor.py`), que después van a usar los canales reales; llama a OpenAI con `OPENAI_API_KEY`. Migración `agente/0002` (REQ-076, ADR-033).

---

## 2026-11-11 — FEAT-058: sección «Agente» (configuración del asistente de clientes)

Nuevo menú **Agente** en Operación, con cuatro opciones y permisos propios: **Configuración general** (firma, tono, modelo de IA, canales, modo prueba con números permitidos y derivación a dirección), **Horario de atención** (franjas por día y días cerrados), **Visitas técnicas** (técnicos, franjas, zonas, duración, cupo y costo) y **Base de conocimiento** (temas con buscador y paginación). Arranca con firma Matías Fariña, modelo `gpt-5-mini`, todos los canales apagados y modo prueba activo. App nueva `agente`, migración `agente/0001`. Es la Etapa 1a de REQ-075: el asistente todavía no conversa.

---

## 2026-11-11 — FEAT-057: «Agregar adicional» en el ítem del presupuesto

Botón «Agregar adicional» al lado de «Agregar Opcional» (aluminio) y en el cotizador de PVC (en US$). Cada adicional tiene etiqueta (con sugerencias de todos los presupuestos) y precio; con más de una unidad se elige «Por cada unidad» o «Total». No lleva margen y queda fuera del IVA. Se ve en la fila del ítem, en «Ver detalle» y en el PDF («Incluye: Albañilería»). Sin migración: se guarda en `resultado_json` del ítem. API nueva `/presupuestos/api/adicionales/etiquetas/` (REQ-074).

---

## 2026-11-11 — FEAT-056: checks «Flete expreso CABA» y «No incluye izaje»

En la configuración del presupuesto, debajo de «Incluye colocación», hay dos checks nuevos e independientes: «Flete expreso CABA» y «No incluye izaje». Se suman a la frase de Observaciones del PDF (ej.: «El presente presupuesto incluye flete y colocación, flete expreso CABA. No incluye izaje.»). Sin tildarlos, el PDF queda igual. Migración `presupuestos/0013` (REQ-073).

---

## 2026-11-10 — FEAT-055: resumen diario y semanal por WhatsApp

App nueva `resumenes`. De lunes a viernes a las 19:00 y los sábados a las 13:00, n8n le pide a Django los números del período (presupuestos creados, confirmados y sin respuesta hace 7+ días, ventas contra la semana anterior, fábrica, agenda, solicitudes y actividad por usuario). GPT-4o-mini solo los redacta y Django guarda el texto. A los números autorizados con la casilla nueva «Recibe el resumen» (se marcan desde la web, migración `gastos_diarios/0004`) les llega la plantilla «Tu resumen está listo» con el botón «Ver resumen», y al tocarlo reciben el resumen completo. Tres APIs con `RESUMEN_BOT_SECRET`. Migración `resumenes/0001` (ADR-031). El workflow `iEON0QIYoc8O9Bbk` queda inactivo hasta tener la plantilla aprobada y el webhook de Meta.

## 2026-11-10 — FEAT-054: optimizador de corte de perfiles de marco

Nuevo ítem **Optimizador** en Fábrica. Elegís pedidos liberados y el sistema acomoda los tramos de marco en barras, por perfil y color, descontando disco y despunte. Muestra barras usadas, metros, % de desperdicio y recortes a guardar, con cada barra dibujada a escala. Se guarda como plan numerado (con estado Vigente o Desactualizado si después cambió una orden) y se imprime una planilla A4 para el que corta. Al guardar, las órdenes pasan a la etapa Corte. Solo marco: hoja, contravidrio y travesaños quedan para después. Migración `optimizador/0001` (ADR-030).

## 2026-11-10 — FEAT-053: novedades del sistema

Nuevo ítem **Novedades** en el menú, con un contador de las que no leíste. Al entrar después de una novedad aparece una ventana con lo nuevo, y «Entendido» la cierra. La página Novedades muestra todo agrupado por mes, y cada persona ve solo lo de sus módulos. Las noticias salen solas de cada cambio que se sube al sistema: llegan como borrador a la **Bandeja de novedades**, donde un administrador las revisa y las publica. Primera GitHub Action del repo (`.github/workflows/novedades.yml`). Migración `novedades/0001` (ADR-029).

## 2026-11-10 — FEAT-052: croquis dibujado en la Orden de Fabricación

El bloque CROQUIS del PDF de la orden (y del pedido) dibuja la abertura del ítem de presupuesto de origen: marco, hojas, tirantes, paños fijos y ciegos, símbolo de apertura por paño y cotas, más un resumen en texto. Si la orden no tiene ítem, es una estructura o su abertura se corrigió, queda la grilla vacía. Si las medidas no coinciden con las del ítem, sale sin cotas. Se dibuja en el servidor con un espejo en Python del dibujo del cotizador (ADR-028). Sin migración ni librerías nuevas.

## 2026-11-10 — FEAT-051: abertura de la Orden de Fabricación elegida del catálogo

En la edición de la orden, la abertura deja de ser texto libre: se elige con los desplegables en cascada del cotizador (Extrusora → Línea → Tipo de abertura → Marco → Hoja → Vidrio, más Color). La cantidad de hojas sale de la hoja elegida. El servidor valida la combinación y escribe los mismos textos de siempre, así el PDF no cambia. Lo escrito a mano se conserva con un aviso. Pedidos de Fábrica puede leer las listas del catálogo (no calcular precios). Migración `plantillas/0018` (campo `seleccion_catalogo`, ADR-027).

## 2026-11-10 — FEAT-050: planilla de Medición en PDF (RF-03)

En el detalle de cualquier presupuesto, el botón **Medición** abre la planilla A4 «MEDICIÓN» con logo de Akun, nº de presupuesto, fecha, usuario responsable (quien la genera) y los datos del cliente (ID, domicilio, localidad, teléfono), más renglones de observaciones y firmas. Todo sale del presupuesto; no se guarda nada. Reutiliza la base común de PDF. Sin migración.

## 2026-11-09 — FEAT-049: planilla de Colocación en PDF y envío por WhatsApp (RF-02)

En el presupuesto confirmado con venta, el botón **Colocación** pide colocador, fecha y observaciones y abre la planilla A4 «COLOCACIÓN» con cliente, aberturas, importes y firmas, todo traído del presupuesto y de la venta. Después pregunta si se envía por WhatsApp a los números autorizados y la manda como plantilla de Meta con el PDF adjunto. Nace la base común de PDF internos en `core/pdf.py` (ADR-026). Sin migración.

## 2026-11-05 — Gastos diarios: eliminar un gasto

El staff puede eliminar un gasto desde `/gastos-diarios/` (botón de papelera, confirmación con SweetAlert2). Si el gasto ya estaba aprobado, también se da de baja (borrado lógico) la compra `CAJA-<id>` que generó, para que deje de sumar en comercial. Ruta `gastos_diarios:eliminar`, solo POST y solo staff.

## 2026-11-05 — FIX-028: los errores de clave de un usuario ya no bloquean a toda la oficina

El freno por intentos fallidos pasa de «por IP» a «por usuario + IP»: el que se equivoca 5 veces espera 30 minutos y el resto entra normal. El bloqueo manual de IP cierra la sesión y ya no deja el navegador en bucle. Ver `docs/fixes/_LOG.md`.

## 2026-10-30 — FIX-027: detalle del pedido de fábrica y PDF de la orden

Detalle en tarjetas por orden con stepper y botón «Pasar a X» (sin cortes en 1366 ni celular); PDF con hoja de ruta, ancho/alto separados y banda de revisión. Ver `docs/fixes/_LOG.md`.

---

## 2026-10-30 — Bot de gastos por WhatsApp migrado a Meta Cloud API (FIX-026)

**Sprint**: Fuera de plan
**Deploy**: n8n el 2026-10-30 (workflow `VfdJhVTZmKj7HoES` publicado y webhook de Meta apuntado a n8n). La parte de Django (registro de fallos, migración `security/0005`) se subió el 2026-11-05

El bot de gastos por voz estaba muerto desde el 2026-08-28: su entrada dependía de Evolution API, que se dio de baja ese
día, y nada lo detectaba. Se reescribió el workflow para hablar directo con la Cloud API de Meta (verificación del
webhook, descarga del audio por Graph API, respuestas por `/messages`). De paso, el mismo webhook recibe los estados de
entrega: cuando Meta rechaza un mensaje saliente (agenda, solicitudes o gastos) queda registrado en el nodo "Fallo de
Envio" en vez de perderse. Detalle en `docs/n8n/n8n-gastos-diarios-whatsapp-workflow.md`.

## 2026-10-30 — Circuito de pedidos de fábrica, Etapa 1 (REQ-063 → FEAT-048)

**Sprint**: Fuera de plan
**Deploy**: todavía no; está en la rama `feat/req-063-pedidos-fabrica`. Migración `plantillas/0017` (reversible, no borra datos)

El pedido de fábrica ahora tiene estados (Recibido, En fábrica, En producción, Terminado, Entregado, Cancelado) y cada
orden pasa por Corte, Armado, Vidriado y Lista, con historial de quién y cuándo. «Liberar a fábrica» pide el checklist
completo y avisa si falta la seña; entregar actualiza la venta; cancelar el presupuesto cancela el pedido. Editar una orden
ya liberada sube la revisión y avisa a fábrica hasta que confirmen «Ya la reimprimí». PDF de orden con detalle precargado
del cotizador, casillas SÍ / NO y control de etapas; PDF del pedido completo con carátula. Numeración PF sin `count()+1`.
Permisos nuevos `fabrica.pedidos_gestion` y `fabrica.tablero`; tiempo real en pedidos y órdenes. ADR-025. Tests:
plantillas + presupuestos 298 OK; suite completa igual a la línea base. Pendiente: Etapa 2 (tablero, QR), Playwright.

---

## 2026-10-29 — Rediseño «Taller» y actualización en vivo (REQ-064/065 → FEAT-046/047)

**Sprint**: Fuera de plan
**Deploy**: todavía no; está en la rama `development` (no se mergea a `main` sin OK). Migraciones de `core` (`Aviso`, `EdicionActiva`)

Todas las pantallas pasan al sistema visual Taller (sidebar agrupada, topbar con Dólar BNA y campanita,
`taller.css`, includes `core/ui/*`, kebab de fila, badges por estado, toasts). Solo visual: los PDF y las
funciones no cambian. Además, polling cada 20 s (`/core/api/live/`): listados que avisan o se refrescan,
avisos (presupuesto confirmado, pedido por voz, backup fallido, solicitud asignada), Dólar y KPIs, y aviso de
edición simultánea. El polling no renueva la sesión ni cuenta como actividad. ADR-023 (paleta) y ADR-024
(polling en vez de WebSockets). Suite igual a la línea base (25 failures + 9 errors). Pendiente: confirmar
los desvíos de solo-visual (usuario sin pestañas, login, pestañas nuevas), recorrido con Playwright y las
propuestas de los mockups, que quedaron en el backlog.

---

## 2026-10-22 — Estructuras: aberturas sobre una pared cotizadas como un conjunto, Etapa 1 (REQ-062 → FEAT-045)

**Sprint**: Fuera de plan (Sprint 1 RF Akun en curso)
**Deploy**: sin migración

Botón "Agregar estructura" en presupuestos de aluminio: editor con pared, hasta 12 aberturas
arrastrables (grilla de 10 mm e imán), medidas exactas en mm y perfil de unión opcional que cobra las
juntas como tirantes. Cada abertura se configura con el cotizador existente en "modo módulo". El
precio se recalcula siempre en el servidor. La estructura es un renglón del presupuesto (miniatura,
desglose, editar, eliminar, reordenar), suma el recargo de renovación una vez, sale en el PDF con
plano en el anexo y al confirmar genera una orden de fabricación por módulo (M1..Mn) con numeración
corrida. Ítem con JSON, sin modelo nuevo (ADR-022). 424 tests (solo las 4 fallas de baseline) y 14
escenarios probados en Chrome. Sin probar con el catálogo real de producción. Etapa 2 (cotas
encadenadas, antepechos, duplicar abertura, flechas del teclado) pendiente.

---

## 2026-10-20 — Sprint 1 plan RF Akun: clientes (REQ-053/054/055 → FEAT-042/043/044)

**Sprint**: Sprint 1 — plan RF Akun
**Deploy**: migraciones `core/0002_seed_provincias` + `comercial/0024_cliente_provincia`

- **FEAT-042** (RF-025): el panel de filtros de Ventas queda siempre visible; sin botón ni chips.
- **FEAT-043** (RF-023): ID de cliente `C-00123` (pk formateado, sin migración) en listados, detalles, selects, búsquedas, Excel de ventas y PDF del presupuesto; Provincia opcional del cliente con las 24 jurisdicciones cargadas. `Cliente.datos_documento()` como fuente única para documentos.
- **FEAT-044** (RF-024): botón "+" en el formulario de presupuesto con el modal de alta compartido con Ventas y ruta `cliente_create_rapido` para quien tiene Clientes, Ventas o Presupuestos. Arregla el aviso de éxito y los errores del modal de Ventas.

---

## 2026-09-05 — Inactivar o activar varios productos de una vez (REQ-052, extiende FEAT-041)

**Sprint**: Sin sprint activo
**Deploy**: sin migración

Casillas por fila y "seleccionar todos los visibles" en el ABM de productos; barra con la cantidad y
los botones Inactivar / Activar seleccionados / Limpiar; confirmación y un único POST
(`productos_estado_masivo`). 7 tests con mocks.

---

## 2026-09-05 — Inactivar y reactivar productos desde el ABM (FEAT-041)

**Sprint**: Sin sprint activo
**Deploy**: sin migración

**FEAT-041 / REQ-051.** El tacho del ABM de productos ya era una baja lógica (`bloqueado='Si'`) que
el cotizador excluía, pero el listado ocultaba al producto y no había forma de reactivarlo. Ahora el
listado muestra activos e inactivos con su badge (el filtro Activos/Inactivos pasa a servir), el botón
se llama **Inactivar** y explica que se puede volver atrás, y el inactivo tiene **Activar**. Sin campo
nuevo: se reutiliza `bloqueado`. Efecto visible: los productos "eliminados" hasta hoy reaparecen como
Inactivos. 6 tests con mocks (tabla legacy).

---

## 2026-09-04 — Colocación en dólares en presupuestos PVC (FEAT-040)

**Sprint**: Sin sprint activo
**Deploy**: sin migración

**FEAT-040 / REQ-050 (extiende ADR-010).** En Configuración de obra de un presupuesto PVC, la
colocación (obra nueva) y el recargo por unidad (renovación) se cargan en **US$** y se guardan en
pesos convertidos con la cotización del presupuesto; al reabrir se ve el equivalente en US$. Los
resúmenes del detalle y la advertencia de "colocación baja" muestran US$ en PVC. **Los presupuestos
existentes conservan sus pesos exactos**: sin migración de datos. Aluminio sin cambios. 6 tests.

---

## 2026-09-04 — Importar cotizaciones REHAU (PDF) a presupuestos PVC (FEAT-039)

**Sprint**: Sin sprint activo
**Deploy**: pendiente (sin migración)

**FEAT-039 / REQ-049 / ADR-021.** En un presupuesto PVC, el botón **Importar cotización** lee el PDF
que genera el software de REHAU y muestra una vista previa editable (tipología, descripción,
cantidad, unitario USD, precio en pesos en vivo, advertencia si el total neto del PDF no cierra).
Al confirmar crea los ítems con la misma cuenta que la carga manual (`_fields_item_pvc`, extraída
de `_fields_item_desde_post`) y deja constancia en el Historial. Sin librería nueva: `pypdf` ya
venía con xhtml2pdf. Las medidas no se importan (están solo en el dibujo). Ruta registrada en el
control de acceso bajo `presupuestos.view`. 22 tests nuevos; el de PDF reales espera los archivos
en `presupuestos/test_data/` (fuera del repo por datos personales).

---

## 2026-09-03 — Aperturas configurables (FEAT-037) y el plano técnico con cotas en cotizador, PDF y presupuesto (FEAT-038)

**Sprint**: Sin sprint activo
**Deploys**: `0bdec4e` (26/08, pestaña Plano) · `994adf9` y `63c9afc` (PDF: primero en la celda, después anexo) · `42c1fb9`, `7a7d4bb`, `321bad3` (aperturas; migración `pricing/0007` aplicada al arrancar)

**FEAT-038 / REQ-048 / ADR-020 — Elevación técnica con cotas.** Un módulo JS puro calcula las cotas
(alto, paños y total: los paños parten el ancho total, 895 + 895 = 1790 como en los planos de la
fábrica) y otro devuelve el plano en SVG. Se ve en el cotizador (pestañas 3D / Plano, overlay de
cotas sobre el 3D que se desvanece al girar), en el PDF como **anexo "Planos de las aberturas"**
con los ítems numerados, y como miniatura en la página del presupuesto. La versión con el dibujo
dentro de la celda de la tabla se descartó el mismo día por ilegible.

**FEAT-037 / REQ-047 / ADR-019 — Aperturas configurables.** Catálogo de 11 aperturas en código
(corrediza, abrir 1 y 2 hojas, oscilobatiente, banderola, brazo de empuje, proyectante con
tijera, puerta 1 y 2 hojas, puerta corrediza, paño fijo); selector múltiple "Aperturas admitidas"
en el ABM de productos (tabla nueva `ProductoApertura`); bloque **Apertura** en el cotizador con
lado de bisagra y movimiento/carril por hoja; el dato viaja en el snapshot sin migración; el 3D,
el plano 2D y el PDF lo siguen, y el perfil se pinta con el color de la terminación. La tipología
**no se partió**: la apertura carga la distinción del símbolo. Convención única: izquierda y
derecha vista de frente; Int./Ext. es el carril.

**Sobre el proceso**: mitad de FEAT-037 salió a producción por un commit del usuario desde el IDE
(`42c1fb9`) antes de que el cotizador tuviera el campo; quedó consistente y retrocompatible, y se
completó en `7a7d4bb`. Verificado en prod: migración aplicada, APIs y ABM sin 500, módulos JS
servidos. El visor 3D con apertura es lo único que no se verificó fuera del navegador.

---

## 2026-08-18 — Reporte por fecha de pedido, revestimientos en el catálogo de vidrios y el botón Recalcular (FIX-024, FEAT-036, FIX-025)

**Sprint**: Sin sprint activo
**Deploy**: commit `530552e`, Railway 2026-08-18 20:50 UTC — `pricing.0006_vidrio_tipo` aplicada al arrancar

Tres entregas en la misma tanda:

**FIX-024 — El Detalle de Ventas daba $0,00 con ventas visibles en el listado.** El listado incluye
la venta si su `fecha_pago` **o la de cualquiera de sus pagos** cae en el rango; el reporte miraba
solo el campo de cabecera, que en esas 13 ventas era de julio o estaba vacío (y `NULL >= fecha` nunca
es verdadero). A pedido del usuario el reporte pasa a filtrar, ordenar y mostrar por la **fecha del
pedido** (`created_at`), la misma que el listado muestra bajo el número. Los totales dan distinto que
antes para cualquier rango, y las ventas sin pago ahora aparecen.

**FEAT-036 / REQ-046 / ADR-018 — Revestimientos en el catálogo de vidrios.** Campo `Vidrio.tipo`
(*Vidrio* / *Revestimiento*) que filtra los dos selectores del editor de secciones desde un solo
catálogo. Reemplaza a `MaterialCiego`, que nunca se había puesto en servicio (su ABM no tenía link y
el catálogo estaba vacío). La sección conserva el discriminador `tipo: 'ciego'` pero referencia
`codigo` en vez de `id`; el calculador y el PDF mantienen un fallback por `id` para los presupuestos
ya guardados. Migración `pricing/0006` con `SeparateDatabaseAndState` porque la tabla es legacy
(`managed=False`) y Django no emite DDL: el `ALTER TABLE ... DEFAULT 'vidrio'` deja todo lo existente
clasificado como Vidrio.

**FIX-025 — El botón Recalcular del cotizador quedaba muerto.** Estaba `disabled` por
`!config.marco_id`, y cambiar Producto/Línea/Extrusora resetea el marco: el botón seguía visible pero
inerte, y el mensaje que lo explicaba se pintaba fuera de la vista. Ahora solo se deshabilita mientras
calcula, el error se muestra en el footer sticky y es transitorio.

**Verificado en producción**: `CONVERT_TZ` funciona (1795 zonas en `mysql.time_zone_name`), así que
los lookups `__date` del reporte no devuelven vacío. Deploy sin tracebacks ni 500s.

**Pendiente**: cargar los revestimientos en `/pricing/config/vidrios/` con Tipo = Revestimiento.
Hasta entonces el botón "Ciego (chapa/panel)" muestra lista vacía.

---

## 2026-08-13 — Los ítems con travesaño y revestimiento ya no dicen "(TODO VIDRIO)" (FIX-023)

**Pedido:** "Las descripciones dicen (TODO VIDRIO) pero hay algunas que son con travesaño; esas tienen que decir vidrio y Revestimiento" (visto en el presupuesto 864 de producción).
**Archivos:** `presupuestos/pdf_descriptions.py`, `presupuestos/tests.py`. **Sin migración.**
**Descripción:** El nombre del producto en la base ("PUERTA MODELO 1 **(TODO VIDRIO)** VIDRIO SIMPLE") fluía tal cual al PDF aunque el ítem se hubiera cotizado con travesaños y secciones de revestimiento. Ahora, si el snapshot tiene al menos una sección de material ciego, el render reemplaza "TODO VIDRIO" por "**VIDRIO Y REVESTIMIENTO**" en título, resumen técnico, resumen compacto y narrativa. Se ajusta al renderizar (no se toca el dato guardado), así que **los presupuestos existentes se corrigen solos** al regenerar el PDF. Un travesaño con todas las secciones de vidrio conserva "(TODO VIDRIO)", que sigue siendo cierto. Tests: 2 nuevos, `presupuestos` 149 OK. Detalle en `docs/fixes/_LOG.md`.

## 2026-08-12 — El PDF ya no dice "Opcionales:": ahora dice "Incluye:" (FIX-022)

**Pedido:** "Hay que sacar la palabra opcional que aparece por ejemplo cuando ponemos premarco, porque lo primero que preguntan los clientes es si no está incluido".
**Archivos:** `presupuestos/pdf_descriptions.py`, `presupuestos/tests.py`. **Sin migración.**
**Descripción:** El resumen de cada ítem en el PDF del presupuesto decía "Opcionales: PREM - Premarco" — vocabulario interno del cotizador filtrado al documento del cliente, que lo leía como "no incluido". Ahora dice "**Incluye:** PREM - Premarco" (y la narrativa "incluye premarco"), que responde la duda por adelantado. Como el texto queda persistido en el snapshot de cada ítem, la regeneración detecta la redacción vieja y la corrige sola al volver a generar el PDF: **los presupuestos existentes se arreglan sin migración de datos**. Los rótulos "Opcionales" de la pantalla interna del cotizador quedan como están (el cliente no los ve). Tests: 1 nuevo de regresión + 2 asserts actualizados, `presupuestos` 147 OK. Detalle en `docs/fixes/_LOG.md`.

## 2026-08-01 — El cotizador ya deja recalcular después de editar (FIX-021)

**Pedido:** "Agrega un botón en Agregar ítem, en el pop up un recalcular porque si edito algo no lo puedo recalcular".
**Archivos:** `presupuestos/templates/presupuestos/detalle.html`, `presupuestos/tests.py`. **Sin backend, sin migración.**
**Descripción:** El CTA del footer era excluyente: con resultado calculado, "Calcular precio" desaparecía y sólo quedaba "Agregar al presupuesto". Además nada invalidaba el resultado al editar la configuración, así que el panel y el total seguían mostrando el precio anterior sin avisar. Se agregó el botón **Recalcular** (junto al de guardar) y la detección de resultado viejo comparando la **firma** del payload calculado contra la configuración actual: banner ámbar sobre el resultado, el total del footer reemplazado por "Precio desactualizado — recalculá" y Recalcular en primario. **No** se bloquea el guardado: el precio grabado se recalcula server-side de todas formas (`_fields_item_desde_post` nunca confió en el resultado del cliente), así que no hubo presupuestos mal guardados por este bug — lo que fallaba era que el vendedor podía leer y dictar un precio distinto al que se iba a guardar. Tests: `RecalcularEnCotizadorTest` (2), suite `presupuestos` + `pricing` 251 con el baseline conocido. Detalle en `docs/fixes/_LOG.md`.

## 2026-08-01 — Los tirantes divisores ahora pueden ser verticales (FEAT-034)

**Pedido:** "Cuando selecciono Tirantes divisores quiero poder seleccionar la orientación Vertical u Horizontal y en base a eso es cómo se ve el diagrama 3D".
**Archivos:** `pricing/serializers.py`, `pricing/services/calculator.py`, `presupuestos/pdf_descriptions.py`, `presupuestos/views.py`, `presupuestos/templates/presupuestos/detalle.html`, `static/js/viewer3d.js`, `pricing/tests.py`, `presupuestos/tests.py`. **Sin migración.**
**Descripción:** FEAT-031 dividía la abertura siempre en bandas horizontales; la división vertical estaba anotada como fuera de alcance. Ahora el cotizador tiene un toggle **Horizontal (default) / Vertical**: en vertical se carga el **ancho** de cada sección (izq→der) y la suma debe dar el ancho de la abertura. El pedido hablaba del 3D, pero la orientación **no podía quedarse en el dibujo**: define el área de cada sección (`ancho_sección × alto_abertura`) y la longitud del perfil del tirante (el alto, no el ancho) — un 3D en columnas con precio calculado en bandas habría dado presupuestos mal cotizados, así que el cálculo entró en el alcance. En las secciones, `alto_mm` fue reemplazado por **`medida_mm`** (la medida sobre el eje que se divide) porque el nombre viejo miente en vertical y ese dato queda guardado para siempre y se le muestra al taller; la lectura es retrocompatible en un único helper, así que **los ítems ya presupuestados conservan precio y dibujo sin migrar nada**. El review detectó que el tramo de `calculate()` que elige los ejes no tenía cobertura —un ancho/alto cruzado ahí cotiza mal sin romper ningún test— y se extrajo a `_cotizar_tirantes()` con kwargs obligatorios + 5 tests de wiring. Tests: `pricing` + `presupuestos` 249 corridos con el baseline conocido (1 failure + 3 errors por tablas legacy ausentes en SQLite), sin regresiones; además el JSX compila con Babel y se verificó numéricamente que el reparto de medidas cierra exacto y que las columnas del visor cubren el hueco sin solapes. **Pendiente de verificación manual con Docker/MySQL:** el render 3D real y el cálculo de punta a punta. **Limitación heredada:** el visor sigue sin dibujar tirantes en corredizas ni batientes de 2 hojas (se nota más ahora, porque dividir en columnas es habitual justo ahí). Detalle en `docs/features/FEAT-034-orientacion-tirantes-divisores.md`.

## 2026-08-01 — Panel de salud de las integraciones + latido de Gmail (FEAT-035)

**Pedido:** "Panel de salud del sistema", elegido después de que en una sola sesión aparecieran dos bugs y una caída de 25 horas, los tres invisibles. El sistema no tenía forma de decir "hace X horas que no leo un mail".
**Archivos:** `security/health.py` (nuevo), `security/models.py` (`HeartbeatIntegracion`, migración `0004`), `security/views.py`, `security/urls.py`, `security/middleware.py`, `security/templates/security/salud.html` + `_salud_fila.html` (nuevos), `security/test_salud.py` (nuevo), `usuarios/access_control.py`, `.env.example`, `docs/n8n/n8n-salud-heartbeat.{json,md}` (nuevos).
**Descripción:** Pantalla **Seguridad → Salud del sistema** (`/security/salud/`) con semáforo OK / Atención / Falla / Sin datos sobre los workflows de n8n, el backup a Drive, las migraciones pendientes y la lectura de Gmail. La decisión que organiza el diseño: **el silencio no significa lo mismo en todos lados** — en un workflow con cron, no haber corrido en N horas ES una falla (umbral 26 h para un diario); en uno con trigger por evento como el reparto, 24 h sin ejecuciones puede ser normal, así que un umbral daría falsos positivos. Y por la API de n8n no hay forma de distinguir "no llegaron mails" de "no puedo leer la casilla": cuando el OAuth de Gmail expiró, n8n no dejó ni una ejecución de error. De ahí el **latido**: un workflow de 3 nodos (`iDrsq7vyGPHG7qAb`) que cada 15 min lee 1 mail y hace `POST /security/salud/api/heartbeat/`; si el OAuth cae, el nodo de Gmail falla —**no tiene `onError` a propósito**—, el latido no llega y el panel marca Falla en 45 min en vez de 25 horas. Efecto lateral valioso: **si n8n está caído tampoco late**, así que quedó como canario de cualquier caída del servicio. El panel renderiza los chequeos locales al instante y pide los de n8n por AJAX, para que un n8n lento no cuelgue la página; cada chequeo corre aislado, así que uno que explote no tumba el resto. El backup se mide por la última ejecución del workflow y no por el registro local, porque Django marca el `Backup` **antes** de que n8n suba el archivo (por eso los 9 días de fallas fueron invisibles). Endpoint JSON con doble auth (sesión con acceso total o `X-Bot-Secret`) que nunca expone la API key, listo para el aviso automático de la fase 2. Tests: 44 nuevos, 118 OK en 4 apps; el Reviewer encontró que `_horas_desde` usaba `django.utils.timezone.utc`, **inexistente en Django 6**, en una rama que ningún test cubría. **En su primer uso real el panel detectó una caída de n8n de 11 horas** (01/08 02:16→13:25 UTC: no corrió el backup de las 00:00 ni el recordatorio de las 08:00) y que la `N8N_API_KEY` de Railway era inválida. Detalle en FEAT-035 y ADR-017.

## 2026-07-31 — El reparto perdía mails: procesaba 1 por lote y descartaba el resto (FIX-020)

**Pedido:** "Quiero saber si crearon las tareas a los vendedores correctamente". La respuesta fue que no: se descubrió que el workflow procesaba un solo mail por poll.
**Archivos:** workflow n8n `PlXLIyyN2wyFYICD` (nodos `Extraer mail`, `Parsear Formulario`, `Parsear IA`), `docs/n8n/n8n-solicitudes-reparto.json`, `docs/n8n/test-nodos-reparto.js` (nuevo).
**Descripción:** Los 3 nodos Code corrían en modo *all items* pero usaban `$input.first()` y devolvían un único ítem: de cada lote del trigger (hasta 20 mails) se procesaba **1** y el resto se perdía **sin error ni alerta**. Medido: 35 mails traídos en dos polls, 2 procesados, **33 perdidos** — incluidos 7 formularios web del 30/07 con un lead real. El bug venía desde la creación del workflow (cualquier ráfaga de 2+ mails en el mismo minuto). `Parsear IA` tenía además un cruce de datos: tomaba el `gmail_thread_id` del **primer** mail con `.first()`, pegándole el hilo de un mail a la clasificación de otro. Fix: los 3 nodos a `mode: runOnceForEachItem` (n8n itera solo, la pérdida desaparece por construcción) y el hilo resuelto con `$('Extraer mail').item` (ítem pareado) + fallback al `threadId` del trigger para no perder la idempotencia. Se descartó mapear `$input.all()` con índices porque el IF intermedio filtra ítems y los arrays no alinean: habría cambiado pérdida por corrupción. **Hallazgo secundario:** el JSON de `docs/n8n/` estaba desincronizado (8 nodos vs 11, sin la rama del formulario web y con el `-from:me` que excluye los formularios) — reimportarlo rompía producción; se regeneró desde el vivo. Tests: harness nuevo en Node con 13 casos que lee los `jsCode` del JSON versionado (3 reproducen el bug con el código viejo); Django intacto, 50 OK. **Publicado en producción 19:36** (`activeVersionId` `151fa192`), credenciales y filtros verificados intactos. **No recupera lo ya perdido** ni agrega alertas: si el trigger se cae, el sistema sigue callado. Detalle en `docs/fixes/_LOG.md`.

## 2026-07-31 — El spam del formulario web ya no se asigna ni gasta turno de la rotación (FIX-019)

**Pedido:** Análisis del estado del reparto de solicitudes por mail. Se detectó que 2 de las 4 últimas asignaciones eran spam del formulario web de la página, que se asignaba a una vendedora real, le consumía el turno del round-robin y le disparaba mail + WhatsApp.
**Archivos:** `solicitudes/spam.py` (nuevo), `solicitudes/models.py` (estado `descartada`, migración `0002`), `solicitudes/views.py`, `solicitudes/templates/solicitudes/solicitud_list.html`, `solicitudes/tests.py`, `docs/n8n/n8n-solicitudes-reparto.json`.
**Descripción:** La rama `Parsear Formulario` del workflow n8n hardcodea `es_presupuesto: true` y nunca pasa por el clasificador de IA, y `api_crear` llamaba a `asignar_siguiente_vendedor()` antes de mirar el contenido. Se arregló **en Django** (no solo en n8n) porque es el único punto por el que pasan todas las solicitudes y es donde se consume el turno. Nuevo `clasificar_spam()`: heurística por puntaje sin dependencias externas, 5 señales de 1 punto (escritura no latina, teléfono no plausible para Argentina, URL en el mensaje, email con patrón de evasión de Gmail, ausencia de vocabulario de aberturas) y **umbral 2**, así que una sola rareza no descarta. A propósito no valida dominios de email: hay clientes reales con typos. El spam queda con estado nuevo `descartada` (visible en el panel con el motivo, reasignable para rescatar un falso positivo) y **sin tocar el puntero de la rotación**. Nuevo flag `notificar` en el payload de la API, que el IF `Es Nueva` de n8n ahora evalúa con la expresión retrocompatible `($json.notificar ?? !$json.duplicada)` para que el orden de deploy no importe. Tests: 19 nuevos con los textos reales de producción — incluidos los 2 pedidos legítimos como red de seguridad — `solicitudes` 39 OK, suite de 4 apps 201 OK. **Deployado y verificado:** migración `solicitudes/0002` el 31/07 18:26 y workflow republicado 18:28. Detalle en `docs/fixes/_LOG.md`.

## 2026-07-30 — Orden manual de los ítems del presupuesto (FEAT-033)

**Pedido:** "Al lado de los botones (24 items, Agregar) quiero un botón que diga Orden; al tocarlo poder arrastrar los ítems para arriba o para abajo, guardar ese orden, y que ese orden sea el que se ve en el PDF."
**Archivos:** `presupuestos/views.py` (view `reordenar_items`; `agregar_item` usa `max+1`), `presupuestos/urls.py`, `presupuestos/templates/presupuestos/detalle.html` (botón + modal + JS), `presupuestos/tests.py`.
**Descripción:** Botón **"Orden"** en la sección Items que abre un modal con la lista arrastrable (**drag & drop nativo de HTML5, sin librería nueva**, más flechas ▲▼ para que funcione en touch). Al guardar, se persiste `ItemPresupuesto.orden = 1..N` en una transacción; el endpoint filtra ids ajenos, duplicados e inválidos, y manda al final los ítems que no vinieron en la lista. **Sin migración**: el campo `orden` y el `ordering = ['orden','created_at']` ya existían, y como el detalle y el PDF usan `presupuesto.items.all()`, el orden se refleja en los dos automáticamente. Los ítems nuevos pasan a usar `max(orden)+1` (con `count()` colisionaban con el último tras reordenar). El botón sólo aparece con 2+ ítems y si el presupuesto no está confirmado/cancelado. Tests: 11 nuevos OK; suites 253 con el baseline legacy. Detalle en FEAT-033.

## 2026-07-27 — Opcional de tipo "unidad" (cantidad × precio en el cotizador) (FEAT-032)

**Pedido:** "En /opcionales/crear/ quiero un tipo 'unidad' que tenga un costo, y que al cotizar te pida la cantidad, multiplique cantidad × precio y lo sume al cotizador."
**Archivos:** `plantillas/models.py` (choice `unidad` + campo `precio_unidad`, migración `0016`), `plantillas/forms.py`, `plantillas/templates/plantillas/opcional_form.html`, `pricing/services/calculator.py` (`_calcular_opcionales`), `pricing/catalog_views.py` (`OpcionalesListView`), `presupuestos/pdf_descriptions.py` (`_serialize_options`), `presupuestos/templates/presupuestos/detalle.html`, `pricing/tests.py`.
**Descripción:** Nuevo tipo de opcional de fábrica **"Unidad"** con `precio_unidad`. En el cotizador, al agregar ese opcional aparece un input de **cantidad** (default 1) y el precio es `cantidad × precio_unidad`, sumado al total y mostrado en el desglose (panel y modal de ítems guardados). En el ABM, el precio por unidad se muestra solo para el tipo unidad y las secciones de fórmulas/perfiles/accesorios se ocultan para ese tipo. La cantidad viaja en el payload del opcional (`{id, cantidad}`, retrocompatible) y se persiste en el snapshot (`_serialize_options`) para reconstruir al editar. Disponible para todos los productos (como `otro`). `precio_unidad` es opcional en el form y se normaliza a 0 en `clean()` (evita romper el alta de los otros tipos — regresión detectada y corregida en el Reviewer). Rama `feat/req-042-opcional-unidad` (main intacto). Tests: 5 nuevos OK, sin regresiones (217 corridos, baseline legacy 1 fail + 3 errors). **Pendiente deploy:** migración `plantillas/0016`.
## 2026-07-27 — Tirantes divisores con relleno por sección en el cotizador (FEAT-031)

**Pedido:** "Para Fábrica: hay productos con tirantes que dividen la abertura (ej. una puerta con tirante a cierta altura → vidrio arriba y chapa abajo). Poder decir a qué altura va, que calcule el área de cada cuadrado y elegir el material que rellena cada área. Es dinámico: puede tener 2, 3, 4 tirantes."
**Archivos:** `pricing/models.py` (+ migración `0005_materialciego`), `pricing/forms.py`, `pricing/config_views.py`, `pricing/catalog_views.py`, `pricing/urls.py`, `pricing/serializers.py`, `pricing/services/calculator.py`, `presupuestos/views.py`, `presupuestos/pdf_descriptions.py`, `presupuestos/templates/presupuestos/detalle.html`, `static/js/viewer3d.js`, `usuarios/access_control.py`, tests de `pricing` y `presupuestos`, + templates `config/materiales_ciegos.html` y `material_ciego_form.html`.
**Descripción:** En el cotizador de aluminio de un presupuesto, "Dividir con tirantes" permite cargar el alto de cada sección (arriba→abajo; N secciones = N-1 tirantes) y asignar a cada una un **vidrio** o un **material ciego** (chapa/panel) del catálogo nuevo. El motor calcula el precio como Σ (área × precio/m² de cada sección) + el/los perfiles de los tirantes (peso × precio_kg, que también entran al tratamiento) + el resto igual que antes; sin tirantes el cálculo queda **idéntico**. Se agrega un **ABM de materiales ciegos** (staff-only, permiso `fabrica.materiales_ciegos`) y el visor 3D dibuja las bandas/tirantes (panel opaco en las ciegas). La estructura viaja en `resultado_json` + `snapshot_item` (sin migración en `presupuestos`); el PDF la menciona en la narrativa. Validación: alturas > 0 y suma == alto (cliente + serializer). **Alcance v1**: solo horizontal, 1 paño (puerta/paño fijo); multi-hoja, grilla vertical, rebaje por sección y bajada a la orden de fabricación quedan fuera. ADR-016. Tests: 16 nuevos OK, sin regresiones. **Pendiente deploy:** correr `pricing/0005` en Docker/Railway + cargar materiales ciegos + verificación visual real.

## 2026-07-24 — El recargo de renovación no se aplicaba a productos terciarizados (FIX-018)

**Pedido:** "En el presupuesto 559 no se está aplicando el Recargo renovación por unidad. ¿Puede ser porque es terciarizado y ellos ingresan el valor del ítem?"
**Archivos:** `akuna_calc/presupuestos/views.py`, `akuna_calc/presupuestos/tests.py`.
**Descripción:** Exactamente eso: en `_fields_item_desde_post`, la rama de productos terciarizados devolvía el precio manual sin el bloque de recargo por renovación que sí tienen PVC y aluminio, y sin grabar `recargo_renovacion_unitario_aplicado` en `resultado_json`. Ahora suma el recargo al precio unitario y persiste el desglose igual que las otras ramas (aplica a agregar y editar ítem, comparten helper). Los ítems ya cargados se corrigen re-guardando la "Configuración de obra" del presupuesto o editando el ítem. Test de regresión nuevo; presupuestos 122 OK. Sin migración. Detalle en FIX-018.

## 2026-07-24 — Graficador 3D de aberturas en el cotizador de presupuestos (FEAT-030)

**Pedido:** "En /presupuestos/, al calcular un ítem, mostrar al lado un diseño 3D de la abertura interpretando los parámetros ingresados (como los cotizadores comerciales de ventanas)."
**Archivos:** `pricing/tipologia.py` (nuevo: clasificador de tipología, función pura), `static/js/viewer3d.js` (nuevo: visor 3D Three.js como módulo ESM autocontenido), `pricing/catalog_views.py` + `pricing/config_views.py` (exponen `cantidad_hojas` + `tipologia`), `presupuestos/templates/presupuestos/detalle.html` (import map + loader lazy + `useEffect`/canvas en el modal), `pricing/tests.py`.
**Descripción:** Al calcular un ítem de aluminio, el modal muestra un 3D paramétrico rotable de la abertura, generado desde los parámetros: tipología clasificada por palabras clave sobre `producto.descripcion` + `cantidad_hojas` (corrediza/batiente/oscilo/proyectante/paño fijo/puerta), medidas a escala, hojas, opcionales (mosquitero/premarco) y vidrio (DVH/gris/bronce/esmerilado). **Three.js puro** (no React Three Fiber) como módulo estático con import map desde CDN, cargado **perezosamente** al abrir el modal → sin build, sin migración. Clasificador en el backend como fuente única de verdad. Bug corregido en dev: `style={{}}` de JSX chocaba con el parser de plantillas de Django (se usan clases Tailwind). ADR-015. Tests: clasificador 12/12, presupuestos 121/121, sin regresiones. **Fase 2 pendiente:** PNG por ítem en la lista + PDF; color de perfil y mano como dato; verificación visual manual con Docker.

## 2026-07-23 — Fusionar duplicados (merge) bajo Seguridad (FEAT-029)

**Pedido:** "En Seguridad, transferir datos: hay duplicados (ej. cliente Matias y Matias Fariña). Elegir origen y destino, pasar todo lo relacionado del origen al destino y borrar el origen." Definido: destino intacto, baja lógica del origen, entidades Cliente/Proveedor/Cuenta con selector de tipo, solo admin/acceso total.
**Archivos:** `security/merge.py` (nuevo: registry + `preview_merge` + `merge_records`), `security/views.py` (view `fusionar`), `security/urls.py`, `security/templates/security/fusionar.html`, `usuarios/access_control.py` (ítem `seguridad.fusionar`), `security/tests.py`.
**Descripción:** Reasignación **genérica** de FKs vía `Modelo._meta.related_objects` (cubre Venta/Presupuesto/Agenda/Factura para Cliente y Compra/Agenda-colocador para Cuenta, y cualquier FK futura) con `_base_manager.update()`; baja lógica del origen (`delete()` → `deleted_at`); todo atómico + `AuditLog` (WARNING). `proveedor` y `cuenta` son el mismo modelo (Cuenta; proveedor filtra por tipo). Solo acceso total. Sin migración. Tests: security 5 nuevos OK; 210 OK en apps relacionadas; comercial baseline 24/6 (sin regresiones).

## 2026-07-23 — Bandeja del vendedor en el home + crear presupuesto desde la solicitud (FEAT-028)

**Pedido:** "Si soy vendedor, en /home/ quiero ver una tabla con mis solicitudes asignadas, y esa tarea se relaciona a un presupuesto." Se pensó el flujo completo para no duplicar (solicitud → presupuesto → venta/pedido).
**Archivos:** `presupuestos/models.py` (FK OneToOne `Presupuesto.solicitud` + migración `0012_presupuesto_solicitud`), `presupuestos/views.py` (`crear` acepta `?solicitud`/`?cliente`, vincula y cierra la solicitud), `presupuestos/templates/presupuestos/form.html`, `comercial/views.py` (`cliente_create` prellena por query params + `next`), `core/views.py` + `core/templates/core/home.html` (tabla "Mis solicitudes pendientes" para rol vendedor), `solicitudes/views.py` (`marcar_contestada` honra `next` + guard de propiedad), `usuarios/access_control.py` (marcar_contestada también con `dashboard.view`).
**Descripción:** El vendedor ve en el home sus solicitudes asignadas sin atender. "Crear presupuesto" abre el alta precargada con los datos del pedido (elige Cliente existente o crea uno nuevo prellenado, sin duplicar); al guardar, el presupuesto queda vinculado (OneToOne) y la solicitud pasa a **contestada** (sale del home y del recordatorio). `ClienteForm.clean_email` valida **email único** (no permite crear dos clientes con el mismo email). Se reusa el estado `contestada` (sin estado nuevo) y por eso **se dio de baja la detección de "contestada por email"** (WF3, nunca construido, redundante). Migración aditiva. Requiere asignar al rol Vendedor los accesos Dashboard + Presupuestos. Tests: 157 OK (solicitudes+presupuestos+core+comercial), sin regresiones.

## 2026-07-21 — Pricing: fin de la pérdida silenciosa de datos en config (FIX-016)

**Pedido:** "Se pierden algunas Fórmulas de Vidrio en `/pricing/config/hojas/`: las cargamos y se borran, no sabemos por qué." Auditoría adversarial que encontró 10 puntos de pérdida silenciosa de datos.
**Archivos modificados:** `akuna_calc/pricing/config_views.py`, `templates/pricing/config/{hoja_form,marco_form,vidrio_form}.html`, `pricing/tests.py`.
**Descripción:** El bug reportado: al guardar por el botón normal, las fórmulas de rebaje de un vidrio atado solo por la FK legacy (`vidrios.Idhoja`, sin fila en `vidrio_hojas`) usaban `.update()` sobre 0 filas → no se persistían. Se resolvió con el helper `_guardar_formulas_vidrio_hoja` (usa `update_or_create`, también cubre `relacion_id` desincronizado). Se arreglaron además: marcadores de sección (`formulas_present`/`accesorios_present`/`relaciones_hojas_enviadas`) para que **vaciar** una sección persista el borrado; **`marco_edit`** renumera la tabla de accesorios en el submit (antes borrar uno del medio perdía los siguientes); mensaje de éxito **condicional** (no más "guardado OK" engañoso); `vidrio_edit` valida el código **antes** de `form.save()` (evita guardado parcial) y `_reemplazar_relaciones_vidrio_hoja` acepta `scope_hoja_ids` para preservar relaciones de hojas bloqueadas; guard de submit en `hoja_form` para no perder lo cargado si falta el marco (gateado por `cascadeReady`). Quedaron **fuera a pedido**: el editor de fórmulas de Marco (regex que pisa fórmulas complejas) y la deprecación de la FK legacy `Vidrio.hoja_id`. Revisado adversarialmente (2 agentes) — se detectó y corrigió una regresión del guard de marco. Sin migración. Detalle en FIX-016.

## 2026-07-21 — Formato de números argentino + IVA del PDF de presupuestos (FIX-017)

**Pedido:** "Que los montos usen los puntos y comas: `$1.459.951,02` en vez de `$1459951,02`."
**Archivos modificados:** `presupuestos/templates/presupuestos/{detalle,lista}.html`, `facturacion/.../libro_iva_ventas.html`, `gastos_diarios/.../gasto_list.html`, `configuracion/.../general.html`, `contabilidad/.../{balance_general,estado_resultados}.html`, `presupuestos/views.py` (`pdf`), `presupuestos/tests.py`.
**Descripción:** Se reemplazó `floatformat:2` por el filtro `formato_numero` (estilo AR) en los montos de los módulos activos (se agregó `{% load custom_filters %}` donde faltaba). **No se tocaron** los `floatformat` dentro de JavaScript de `comercial/reportes` (alimentan gráficos vía `parseFloat` y se romperían con puntos de miles). `contabilidad` no está en `INSTALLED_APPS` (inerte) — se formateó igual por si se activa. De paso se corrigió el PDF de presupuestos en pesos, que mostraba `IVA = 21% de solo los ítems` (ignoraba la colocación) y los números no cerraban → ahora usa `get_iva_desglosado()`. Sin migración. Tests: presupuestos 118 + facturacion/gastos/configuracion 46 OK.

## 2026-07-21 — Presupuestos: Colocación en obra nueva (FEAT-026)

**Pedido (Romina):** "Obra nueva = colocación (valor que ponen las chicas). Que aparezca debajo del subtotal el renglón 'Colocación', y que el IVA se calcule sobre subtotal + colocación. Renovación dejalo como está. Y cuando 'Incluye colocación' está tildado, el monto no puede ser 0; si es menor a $100.000, alertar antes de confirmar."
**Archivos modificados:** `presupuestos/models.py` (`get_monto_colocacion`), `presupuestos/views.py` (`pdf`, `_procesar_confirmacion`), `presupuestos/forms.py` (label → "Colocación"), `templates/presupuestos/{pdf,detalle}.html`, `presupuestos/tests.py`.
**Descripción:** En **obra nueva** el valor `recargo_obra_nueva` es la **Colocación**: se muestra como renglón bajo el Subtotal en el PDF y en el detalle (label "Colocación"), y el IVA es 21% de (subtotal + colocación). Renovación intacto. **Validación al confirmar**: si `incluye_colocacion` está tildado y el monto aplicable (`get_monto_colocacion()`: colocación en obra nueva / recargo por unidad en renovación) es 0, **se bloquea la confirmación** (server-side en `_procesar_confirmacion` + SweetAlert client-side); si el monto es **menor a $100.000**, alerta "¿confirmar igual?" antes de confirmar. Sin cambio de modelo ni migración. Tests: 118 OK.

## 2026-07-21 — Presupuestos: cambiar estado desde Confirmado + buscador único (FEAT-027)

**Pedido:** (1) "Que un presupuesto Confirmado pueda cambiar de estado." (2) "Que el buscador del listado busque cualquier cosa de la tabla, no solo el cliente."
**Archivos modificados:** `presupuestos/views.py` (`cambiar_estado`, `lista`, helper `_termino_a_decimal`), `templates/presupuestos/{detalle,lista}.html`, `presupuestos/tests.py`.
**Descripción:** (1) `cambiar_estado` ahora permite salir de "confirmado" (solo cambia la etiqueta; la Venta y el Pedido de fábrica generados **quedan** — se avisa con SweetAlert2); "cancelado" sigue bloqueado; re-confirmar (con venta ya creada) solo re-marca sin duplicar. (2) El filtro del listado pasó de `cliente` a un buscador único `q` que matchea número, cliente (nombre/apellido/razón social), estado, usuario creador (si tiene permiso) y total (si el término es numérico; helper `_termino_a_decimal` sanitiza inf/nan y montos fuera de rango para no romper en MySQL). Sin migración. Tests: 118 OK.

## 2026-07-19 — Recordatorio de solicitudes: resumen diario 8:00 (ajuste de FEAT-025)

**Pedido:** el recordatorio por WhatsApp no debe ser cada hora ni un mensaje por solicitud, sino **1 vez por día a las 08:00** y **un solo mensaje por vendedor con el listado** de todas sus solicitudes sin contestar.
**Archivos:** `solicitudes/models.py` (manager `pendientes()` reemplaza a `pendientes_recordatorio`; método `resumen_corto()`), `solicitudes/views.py` (`api_recordatorios` agrupa por vendedor y arma el listado en una sola línea), `solicitudes/tests.py`, `docs/n8n/*` (workflow Recordatorios recreado: cron `0 8 * * *`, un WhatsApp por vendedor). Sin migración (solo lógica).
**Nota:** el listado va en una sola línea (`Cliente (tel) · …`) porque Meta no permite saltos de línea en params de plantilla. Requiere **deploy** del código (push → Railway) antes de reactivar el workflow. Tests: 22 OK (`solicitudes`).

## 2026-07-18 — Reparto automático de solicitudes de presupuesto (FEAT-025)

**Pedido:** "Hoy llega un mail al mail de la empresa y a mano distribuyo los pedidos de presupuesto a los mail de los empleados; quiero automatizarlo con n8n." Definido: reparto **round-robin** entre usuarios con rol **vendedor** (tomando su Email), aviso por **WhatsApp + Gmail**, marcar contestada **manual y automático**, recordatorio **cada 1 hora**, casilla **Gmail/Workspace**.
**Archivos:** app nueva `akuna_calc/solicitudes/` (models, services, views, forms, urls, admin, tests, template, migración 0001); `usuarios/models.py` (FK `numero_whatsapp`), `usuarios/forms.py` + `templates/usuarios/user_form.html`, `usuarios/access_control.py`, `usuarios/migrations/0004` y `0005` (seed rol vendedor); `security/middleware.py`; `akuna_calc/settings.py`, `akuna_calc/urls.py`, `.env.example`; `docs/n8n/n8n-solicitudes-presupuesto-workflow.md`.
**Descripción:** n8n toma el mail (Gmail Trigger), lo clasifica/extrae con IA y hace `POST /solicitudes/api/crear/` (header `X-Bot-Secret` → env `SOLICITUDES_BOT_SECRET`). Django crea la `SolicitudPresupuesto`, la asigna al próximo vendedor por **round-robin** (puntero `ConfiguracionSolicitudes.ultimo_vendedor` tomado con `select_for_update`, ADR-014) y devuelve nombre/email/whatsapp para que n8n reenvíe el mail y avise por WhatsApp. El WhatsApp del vendedor reusa `NumeroAutorizado` vía FK en el perfil. Panel `/solicitudes/` con filtros, paginación, "Marcar contestada" (SweetAlert2) y "Reasignar". Recordatorio horario y "contestada" automática vía endpoints que consume un cron de n8n (idempotencia por `gmail_thread_id`). **Sin desplegar:** faltan correr migraciones (solicitudes/0001, usuarios/0004, usuarios/0005), setear `SOLICITUDES_BOT_SECRET` y conectar credenciales en n8n. Tests: 21 OK (solicitudes) + 88 OK sin regresiones (usuarios/agenda/gastos_diarios/security).

## 2026-07-08 — Confirmar presupuesto: se elimina el popup de seña (revisión de FEAT-019)

**Pedido:** "Al confirmar se crean venta + pedido; hay que eliminar el popup de seña. Está bien que se registre la venta, pero no el pago inicial, porque con solo el monto faltan datos (factura, forma de pago…)."
**Archivos modificados:** `akuna_calc/presupuestos/views.py` (`_procesar_confirmacion`, `_crear_venta_desde_presupuesto`), `templates/presupuestos/detalle.html` (se quitó el popup SweetAlert2 de seña y los `data-*`), `tests.py`.
**Descripción:** Confirmar un presupuesto ahora es **directo** (elegir "Confirmado" + "Actualizar estado", sin popup). Crea la **Venta sin seña** (`sena=0`, saldo = total completo) + el Pedido de fábrica + las órdenes, igual que antes. La seña / primer pago se carga después con "Registrar pago" (que sí captura factura, forma de pago, retenciones, etc.). Para PVC la venta sigue quedando en dólares (`valor_total_usd`/`cotizacion_usd`) pero sin campos de seña. Se mantienen las validaciones de no-duplicar, total > 0 y PVC-con-cotización. Sin cambios de modelo ni migración. Tests: 120 OK (presupuestos+plantillas).

## 2026-07-08 — Botón "Comentario presupuesto" → Observaciones del PDF (FEAT-024)

**Pedido:** "Un botón al lado de los otros que muestre un popup para comentar, y que el comentario se vea en el presupuesto." Aclarado por el usuario: debe salir **en el presupuesto impreso** (no en los comentarios internos), **reemplazando** el texto.
**Archivos modificados:** `akuna_calc/presupuestos/views.py` (view `actualizar_notas`), `urls.py` (ruta `presupuestos-observaciones`), `templates/presupuestos/detalle.html`, `tests.py`.
**Descripción:** Botón "Comentario presupuesto" en la fila de acciones del detalle que abre un popup SweetAlert2 precargado con las Observaciones actuales; al guardar postea a `presupuestos-observaciones` y **reemplaza** `Presupuesto.notas`, que sale impreso en el PDF como "Observaciones". Distinto del **Historial de comentarios interno** (`ComentarioPresupuesto`, endpoint `comentar`), que queda intacto. Sin modelo ni migración (`notas`/`updated_by` ya existían). Tests: 99 OK.

## 2026-07-07 — "Agregar orden" abre el cotizador y crea la orden precargada (FEAT-023)

**Pedido:** "Cuando tocás Agregar orden se tiene que ver el pop up del cotizador."
**Archivos modificados:** `akuna_calc/plantillas/views.py` (`orden_create` `@require_POST` + campos de abertura), `templates/plantillas/pedido_detail.html` (botón abre modal + cotizador React con precio + form oculto), `templates/plantillas/orden_form.html` (revertido el modal liviano previo), `plantillas/tests.py`.
**Descripción:** El botón "Agregar orden" del detalle del pedido abre un popup de cotizador (selectores en cascada Extrusora→Línea→Producto→Marco→Hoja→Vidrio + Color, medidas, margen, cantidad y cálculo de precio de referencia con vista previa). Al "Crear orden de fabricación" se crea la orden con la abertura precargada (Tipo/Línea/Color/Vidrio/Modelo/Cantidad de hojas) y redirige a su edición; el precio se muestra pero NO se guarda en la orden. Componente React propio y autocontenido (no se reusó el de presupuestos, atado a PVC/terciarizado/opcionales/edición) que reusa las APIs de catálogo y de cálculo de `pricing`; presupuestos intacto. Sin modelo ni migraciones. Tests: 23 OK en plantillas. (Reinterpretación de la primera versión, que ponía el cotizador en la pantalla de edición.)

## 2026-07-07 — Orden de Fabricación: PDF A4 corporativo + datos de contacto en Configuración — Etapa 2 (REQ-035 / FEAT-022)

**User Story:** Como responsable de fábrica, quiero imprimir cada orden de fabricación como PDF A4 con el diseño de Akun, para reemplazar la planilla papel.
**Archivos modificados:** `akuna_calc/plantillas/{views,urls,tests}.py` y templates (`orden_pdf.html` nuevo, botón PDF en `pedido_detail`/`orden_form`); `akuna_calc/configuracion/{models,forms,views,urls}.py` + `general.html` y `datos_empresa_form.html` (nuevo) + migración `0003_seed_datos_empresa.py`; `usuarios/access_control.py`.
**Descripción:** PDF A4 de la orden (xhtml2pdf, ADR-006) fiel a la maqueta: encabezado con logo/N°/fechas, datos del cliente, detalle de la abertura, sección Detalle completa + Estructura, panel de NOTA, tabla de medidas, croquis cuadriculado (Interior/Arriba/Exterior, para dibujar a mano) y pie con datos de contacto + firmas. Los datos de contacto salen de `ConfiguracionGeneral` (claves `empresa_*`, sembradas por data migration y editables en Configuración → Datos de contacto, solo staff), sin hardcodear. Cierra el REQ-035. Se resolvieron dos límites de xhtml2pdf (columnas más angostas que su padding y `height:100%`) con layouts de una sola columna. Migración `configuracion/0003` pendiente en Docker/Railway. Tests: 116 OK.

## 2026-07-07 — Órdenes de Fabricación dentro del pedido — Etapa 1 (REQ-035 / FEAT-021)

**User Story:** Como responsable de fábrica, quiero que cada pedido contenga una orden de fabricación por cada ítem del presupuesto confirmado y poder editar su detalle, para reemplazar la planilla papel.
**Archivos modificados:** `akuna_calc/plantillas/{models,forms,views,urls,admin,tests}.py`, migración `0015_ordenes_de_fabricacion.py`, `templates/plantillas/orden_form.html` (nuevo) y `pedido_detail.html`; `akuna_calc/presupuestos/{views,tests}.py`; `usuarios/access_control.py`.
**Descripción:** Modelos `OrdenFabricacion` (todos los campos de la planilla + nuevo `Estructura`) y `MedidaOrdenFabricacion` (tabla de medidas). Al confirmar un presupuesto (FEAT-019) se genera una orden por ítem precargada desde el snapshot del cotizador (tipo/línea/color/vidrio) + cliente + fecha comprometida + fila de medida. Alta manual de órdenes dentro de cualquier pedido; pantalla de edición con filas de medidas dinámicas; listado en el detalle del pedido. Es la **Etapa 1 de 2** del REQ-035 — la Etapa 2 (PDF A4 corporativo + datos de contacto desde `ConfiguracionGeneral`) queda pendiente. Migración `0015` pendiente en Docker/Railway (solo agrega 2 tablas). Tests: 114 OK (10 nuevos).

## 2026-07-07 — Eliminación del módulo de despiece; Pedidos de Fábrica queda solo (REQ-036 / FEAT-020)

**User Story:** Como administrador del sistema, quiero eliminar los módulos obsoletos de despiece para sacar código muerto y dejar Pedidos de Fábrica como contenedor exclusivo de las futuras Órdenes de Fabricación (REQ-035).
**Archivos modificados:** `akuna_calc/plantillas/{models,views,urls,forms,admin,tests}.py`, migración `0014_eliminar_modelos_despiece.py`, templates de `plantillas` (8 eliminados; `pedido_detail.html` reescrito, `pedido_list.html` con columna Presupuesto), `usuarios/access_control.py`. Eliminados: `services/formula_engine.py`, `management/commands/seed_plantillas.py`, `templatetags/`.
**Descripción:** Se borraron los 5 modelos del despiece (`ProductoPlantilla`, `CampoPlantilla`, `CalculoEjecucion`, `PedidoFabricaItem`, `PedidoFabricaFila`) con sus datos, 16 views y sus URLs, el motor de fórmulas propio y los permisos de menú `despiece.calcular/plantillas/historial`. `/plantillas/` redirige a pedidos. Se conservaron intactos `PedidoFabrica` (con la FK a presupuesto de FEAT-019) y todo el mundo de Opcionales de Fábrica + ABMs del cotizador (frontera verificada: cero referencias cruzadas). Ver ADR-013. Migración `0014` pendiente en Docker/Railway — al aplicarla se pierden los datos históricos del despiece (confirmado por el usuario). Tests: 104 OK en plantillas+presupuestos; pricing solo con su baseline preexistente (verificado vía git stash).

## 2026-07-07 — Confirmar presupuesto pide seña y genera venta + pedido de fábrica (REQ-034 / FEAT-019)

**User Story:** Como vendedor, quiero que al confirmar un presupuesto el sistema me pida la seña cobrada y genere automáticamente la venta en Comercial y el pedido de fábrica en Plantillas, para no cargar los mismos datos tres veces y que todo quede vinculado desde el origen.
**Archivos modificados:** `akuna_calc/plantillas/models.py` (+ migración `0013_pedidofabrica_presupuesto.py`), `akuna_calc/presupuestos/models.py`, `views.py`, `templates/presupuestos/detalle.html`, `tests.py`.
**Descripción:** Al elegir "Confirmado" en el detalle del presupuesto, un popup SweetAlert2 pide la seña (precargada al 50% o 70% del total según `modalidad_sena`, editable; en USD si el presupuesto es PVC con su cotización de cabecera, en pesos si es aluminio; obligatoria > 0 y ≤ total). Al aceptar, en una transacción atómica se confirma el presupuesto, se crea la Venta en `comercial` (número de pedido = número del presupuesto, seña cargada, saldo autocalculado) y se crea la cabecera del Pedido de fábrica `PF-XXXX` en `plantillas` (sin ítems; el despiece lo carga fábrica). Se activó la FK `Presupuesto.venta` (inerte desde la migración 0002) y se agregó la FK nullable `PedidoFabrica.presupuesto`; el detalle confirmado muestra links a ambos registros. Sin URLs nuevas. Validación fuerte en servidor. Ver ADR-012. Migración `plantillas/0013` pendiente de correr en Docker/Railway. Tests: 98 OK (15 nuevos).

## 2026-06-29 — Plazo de entrega en presupuesto + segundo teléfono en el PDF

**Archivos modificados:** `akuna_calc/presupuestos/models.py`, `forms.py`, `templates/presupuestos/detalle.html`, `templates/presupuestos/pdf.html`, `tests.py`, migración `0010_presupuesto_plazo_entrega_dias.py`.
**Descripción:** Se agregó el campo `plazo_entrega_dias` (PositiveIntegerField, opcional) a `Presupuesto`, editable en el panel "Configuración de obra". En el PDF se muestra en la zona superior de descripciones como "Plazo de entrega: X días" (solo si está cargado). Además se sumó el segundo teléfono de Akun (11 2297-6877) al lado del existente (11 4448-2992) en los datos de la empresa del PDF. Migración `0010` pendiente de correr en Docker/Railway.

## 2026-06-29 — Flete y colocación como checkboxes que varían la observación del PDF (FEAT-017)

**User Story:** Como vendedor, quiero tildar si el presupuesto incluye flete y/o colocación desde "Configuración de obra", para que la observación del PDF refleje exactamente lo acordado en lugar de un texto fijo.
**Archivos modificados:** `akuna_calc/presupuestos/models.py`, `forms.py`, `templates/presupuestos/detalle.html`, `templates/presupuestos/pdf.html`, `tests.py`, migración `0008_presupuesto_incluye_flete_colocacion.py`.
**Descripción:** Se agregaron los campos booleanos `incluye_flete` e `incluye_colocacion` (default False) al modelo `Presupuesto`, expuestos como checkboxes en el panel "Configuración de obra". El método `get_observaciones_pdf()` arma el texto de Observaciones del PDF según las 4 combinaciones (antes era fijo: "incluye flete y colocación"). Sin impacto en precios. Migración `0008` pendiente de correr en Docker/Railway.

## 2026-06-27 — Productos terciarizados con precio manual (REQ-033 / FEAT-016)

**User Story:** Como administrador de pricing, quiero marcar ciertos productos como terciarizados (no fabricados, ej. cortinas roller) sin cargarles precio, e ingresar el precio por m² al cotizarlos, para que el cotizador use ese precio en lugar de calcularlo por fórmula.
**Archivos modificados:** `akuna_calc/pricing/models.py`, `forms.py`, `serializers.py`, `catalog_views.py`, `services/calculator.py`, `templates/pricing/config/producto_form.html`, `templates/pricing/cotizador.html`, `tests.py`, `presupuestos/templates/presupuestos/detalle.html`, migración `0003_producto_terciarizado.py`.
**Descripción:** Se agregó el flag `terciarizado` a `Producto` (tabla legacy, migración RunSQL — ADR-011). El producto se da de alta sin precio; el precio por m² se ingresa al cotizar (input en el cotizador cuando el producto elegido es terciarizado, viaja en el payload). El calculator, si el producto es terciarizado, calcula `área × precio_manual_m2` (con margen) y saltea el despiece; error si falta el precio. Branch aislado (productos fabricados sin cambios). La migración queda pendiente de verificación en Docker/prod.

## 2026-06-27 — Fixes RF-006/013/016/018 y verificación RF-005/RF-008-seguridad

**Descripción:** FIX-009 (reporte de proveedores ya no oculta proveedores inactivos con movimientos), FIX-010 (filtro por dirección en ventas), FIX-011 (se quitó línea de fecha repetida en detalle de proveedores), FIX-012 (editar código/PK de un vidrio repuntando sus referencias). Se verificó por tests que RF-005 (cobranzas USD) y RF-008-seguridad (auditoría/backups/control de eliminación) ya estaban cubiertos. Ver `docs/fixes/_LOG.md`.

## 2026-06-19 — Presupuestos PVC siempre en dólares (REQ-032 / FEAT-015)

**User Story:** Como vendedor, quiero que un presupuesto de PVC se cotice y se muestre siempre en dólares (con su propia cotización), para que el cliente vea el presupuesto en la moneda real en la que se vende el PVC, igual que ocurre con las ventas en dólares en `comercial/ventas`.
**Archivos modificados:** `akuna_calc/presupuestos/models.py`, `forms.py`, `views.py`, `templates/presupuestos/form.html`, `detalle.html`, `pdf.html`, `lista.html`, `tests.py`, migración `0007_presupuesto_cotizacion_usd_presupuesto_tipo_material.py`.
**Descripción:** Se agregó `cotizacion_usd` a nivel de cabecera del presupuesto (obligatoria para PVC) y se eliminó el checkbox de USD por ítem. El cálculo interno sigue en pesos como base común; detalle, PDF y listado muestran los montos convertidos a USD cuando el presupuesto es PVC. Aluminio no cambia. Durante el deploy se detectó y corrigió un hueco de migración preexistente del campo `tipo_material` (commit previo sin migración), y un problema similar no relacionado en la app `productos` (migración de borrado de `Cotizacion`/`CotizacionItem` con tablas ya inexistentes); ambos se resolvieron con `migrate --fake` tras confirmar el estado real de las tablas en Railway.

---

## 2026-05-26 — Confirmación antes de reemplazar accesorio en hoja configurator (REQ-030 / FEAT-014)

**User Story:** Como configurador de hojas, quiero que el sistema me pida confirmación antes de reemplazar un accesorio ya cargado, para no perder configuraciones por un cambio accidental.
**Archivos modificados:** `akuna_calc/pricing/templates/pricing/config/hoja_form.html`
**Descripción:** Se agregó lógica JS en el listener `change` de `accesoriosBody` para detectar cuándo el usuario cambia un selector que ya tenía valor. En ese caso se muestra un modal SweetAlert2 con el nombre del accesorio anterior y el nuevo; al cancelar, el selector revierte usando `.trigger('change.select2')` sin re-disparar el autosave.

---

## 2026-05-24 — Backup automatizado de BD con n8n + Google Drive (REQ-028 / FEAT-012)

**User Story:** Como administrador de AkunCalcu, quiero que los backups de la base de datos se generen automáticamente todos los días y se guarden en Google Drive, para tener un respaldo externo confiable que sobreviva a reinicios de Railway.

**Archivos creados:**
- `akuna_calc/security/migrations/0003_backup_storage_location.py`
- `docs/n8n/n8n-backups-workflow.json`
- `docs/n8n/n8n-backups-workflow.md`
- `docs/features/FEAT-012-backup-automatizado-n8n-drive.md`
- `docs/requerimientos/REQ-028-backup-automatizado-n8n-drive.md`

**Archivos modificados:**
- `akuna_calc/security/models.py` — campo `storage_location` (`local` / `drive`).
- `akuna_calc/security/views.py` — endpoint `backup_api_create` (StreamingHttpResponse + subprocess + header `X-Bot-Secret`).
- `akuna_calc/security/urls.py` — ruta `backups/api/create/`.
- `akuna_calc/security/middleware.py` — exenciones para `/security/backups/api/` en `SECURITY_EXEMPT_PREFIXES` y `AuditMiddleware.EXCLUDED_PATHS`.
- `akuna_calc/security/tests.py` — `BackupApiCreateTest` (4 tests).
- `akuna_calc/security/templates/security/backup_list.html` — badge "Auto - Drive".
- `.env.example` — variable `BACKUP_BOT_SECRET`.

**Descripción:** Se incorpora un endpoint API protegido por header secret que ejecuta `mysqldump` y devuelve el SQL como respuesta binaria streameada. n8n lo invoca cada día a las 00:00 ARG y sube el archivo a la carpeta `Backups AkunCalcu/` de Google Drive. Los backups quedan registrados en `/security/backups/list/` con badge **"Auto - Drive"**. Reemplaza la dependencia del filesystem efímero del contenedor (Railway).

---

## 2026-05-26 — Modalidad de seña en presupuestos (REQ-029 / FEAT-013)

**User Story:** Como vendedor, quiero seleccionar una modalidad de seña al generar un presupuesto para definir claramente el porcentaje de adelanto y saldo a cobrar.

**Archivos creados:**
- `akuna_calc/presupuestos/migrations/0006_presupuesto_modalidad_sena.py`
- `docs/features/FEAT-013-modalidad-sena-presupuestos.md`

**Archivos modificados:**
- `akuna_calc/presupuestos/models.py` — nuevo campo `modalidad_sena` con choices cerrados y default `50_50`.
- `akuna_calc/presupuestos/forms.py` — `PresupuestoConfiguracionObraForm` incorpora selector de modalidad.
- `akuna_calc/presupuestos/templates/presupuestos/detalle.html` — selector ubicado debajo de "Tipo" en "Configuración de obra", más visualización en panel bloqueado y resumen.
- `akuna_calc/presupuestos/tests.py` — cobertura de default, render de opciones y persistencia.
- `docs/requerimientos/REQ-029-modalidad-sena-presupuestos.md` — requerimiento marcado como implementado.
- `docs/requerimientos/_INDEX.md` — índice de requerimientos actualizado.
- `docs/features/_INDEX.md` — índice de features actualizado.
- `docs/team/current-sprint.md` — registro de cierre documental fuera de sprint activo.
- `memory/MEMORY.md` — memoria técnica del proyecto actualizada.

**Descripción:** Se agregó la modalidad de seña al flujo de configuración de presupuestos, con dos combinaciones fijas (50/50 y 70/30), preservando el diseño existente del panel lateral. El dato queda persistido en `Presupuesto`, con valor por defecto para compatibilidad histórica, sin introducir nuevas rutas ni cambios de permisos.

---



**Tipo:** Hotfix urgente en producción.

**Síntoma:** Crear backup desde `/security/backups/list/` fallaba con `TLS/SSL error: self-signed certificate in certificate chain` y, tras un primer intento, con `unknown variable 'ssl-mode=DISABLED'`.

**Causa:** `default-mysql-client` en Debian slim es mariadb-client, que no soporta `--ssl-mode=DISABLED`.

**Solución:** Reemplazo del flag por `--skip-ssl`, portable entre clientes. Conexión va por red privada interna de Railway.

**Archivos modificados:**
- `akuna_calc/security/management/commands/create_backup.py`

**Commit:** `37c2858`. Ver `docs/hotfix/_LOG.md` (HFX-001) para detalle completo.

---

## 2026-05-17 — Buscador de accesorios en configurador de hojas (REQ-025 / FEAT-010)

## 2026-05-17 — Estandarización de selectores buscables en todo el sistema (REQ-026 / FEAT-011)

**User Story:** Como usuario de AkunCalcu, quiero que todos los selectores del sistema se vean y funcionen como el buscador de Tipo de Factura para tener una experiencia consistente y encontrar opciones más rápido en cualquier pantalla.

**Archivos creados:**
- `docs/features/FEAT-011-estandarizacion-selectores-buscables-sistema.md` — documentación final de la feature

**Archivos modificados:**
- `akuna_calc/core/templates/core/base.html` — helper global `window.AkunSelect2` y estilo Select2 compartido
- `akuna_calc/core/templates/core/includes/table_filters.html` — filtro de estado integrado al patrón global
- `akuna_calc/core/tests.py` — test del helper compartido
- `akuna_calc/comercial/forms.py` — widgets de filtros en cobranzas
- `akuna_calc/comercial/templates/comercial/reportes/reportes_cobranzas.html` — remoción de CSS local duplicado
- `akuna_calc/comercial/templates/comercial/ventas/form.html` — modal de cliente con helper global
- `akuna_calc/comercial/templates/comercial/compras/form.html` — modal de cuenta con helper global
- `akuna_calc/comercial/templates/comercial/ventas/list.html` — filtros integrados al patrón común
- `akuna_calc/comercial/tests.py` — regresión del render inicial de cobranzas
- `akuna_calc/pricing/forms.py` — selects dependientes integrados al patrón común
- `akuna_calc/pricing/templates/pricing/config/hoja_form.html` — helper compartido para perfiles y accesorios dinámicos
- `akuna_calc/pricing/templates/pricing/config/marco_form.html` — helper compartido para perfiles, accesorios y refresh de selects dependientes
- `akuna_calc/pricing/templates/pricing/config/perfiles.html` — filtros integrados al patrón común
- `akuna_calc/pricing/tests.py` — regresiones de `hoja_form` y `marco_form`
- `akuna_calc/facturacion/templates/facturacion/crear_factura.html` — reinicialización común de selects en formsets dinámicos
- `akuna_calc/presupuestos/forms.py` — selector de tipo de obra integrado al patrón común
- `akuna_calc/presupuestos/templates/presupuestos/lista.html` — filtro de estado integrado al patrón común
- `akuna_calc/presupuestos/templates/presupuestos/detalle.html` — selector de cambio de estado integrado al patrón común
- `akuna_calc/security/templates/security/audit_list.html` — filtros integrados al patrón común
- `akuna_calc/pedidos/templates/pedidos/pedidos_list.html` — filtro de estado integrado al patrón común
- `akuna_calc/gastos_diarios/templates/gastos_diarios/gasto_list.html` — filtro de estado integrado al patrón común
- `docs/requerimientos/REQ-026-estandarizar-selectores-buscables-sistema.md` — requerimiento marcado como implementado
- `docs/requerimientos/_INDEX.md` — índice actualizado
- `docs/features/_INDEX.md` — índice actualizado
- `docs/team/current-sprint.md` — cierre documental fuera de sprint activo
- `docs/team/changelog.md` — entrada de changelog de la feature
- `docs/team/design-system.md` — reglas del helper global, modales y excepciones `no-select2`
- `memory/MEMORY.md` — memoria del proyecto actualizada con el patrón común

**Descripción:** Se consolidó el patrón de Select2 del reporte de cobranzas como estándar visual y técnico del sistema. La configuración ahora vive en `core/base.html` mediante `window.AkunSelect2`, que también cubre selects dinámicos y modales. Solo quedaron excluidos los micro-selects inline donde el buscador empeora una interfaz compacta.

## 2026-05-17 — Buscador de accesorios en configurador de hojas (REQ-025 / FEAT-010)

**User Story:** Como usuario del módulo Fábrica, quiero buscar accesorios escribiendo dentro del campo Accesorio al editar una hoja para encontrar y seleccionar más rápido el accesorio correcto.

**Archivos creados:**
- `docs/features/FEAT-010-buscador-accesorios-config-hojas.md` — documentación final de la feature

**Archivos modificados:**
- `akuna_calc/pricing/templates/pricing/config/hoja_form.html` — buscador Select2 para accesorios dinámicos en edición de hojas
- `akuna_calc/pricing/tests.py` — test de renderizado del buscador de accesorios
- `docs/requerimientos/REQ-025-buscador-accesorios-config-hojas.md` — requerimiento marcado como implementado
- `docs/requerimientos/_INDEX.md` — índice actualizado
- `docs/features/_INDEX.md` — índice actualizado
- `docs/team/current-sprint.md` — cierre documental fuera de sprint activo
- `docs/team/changelog.md` — entrada de changelog de la feature
- `docs/team/design-system.md` — patrón para Select2 en selects dinámicos
- `memory/MEMORY.md` — memoria del proyecto actualizada

**Descripción:** Se mejoró la experiencia de configuración de hojas para que el campo Accesorio use búsqueda sobre Select2 también en filas agregadas dinámicamente. La persistencia no cambió: el sistema sigue enviando el código del accesorio y el autosave existente continúa funcionando sobre la misma estructura de nombres.

## 2026-05-09 — Roles y permisos por módulo y opción (REQ-019 / FEAT-009)

**User Story:** Como administrador, quiero definir al crear o editar un usuario qué módulos del sistema y qué opciones o subsecciones internas de cada módulo puede ver y usar, para controlar el acceso operativo según el rol de cada persona sin mostrar menús no autorizados.

**Archivos creados:**
- `akuna_calc/usuarios/access_control.py` — catálogo central de permisos y mapeo de rutas
- `akuna_calc/usuarios/context_processors.py` — menú lateral basado en permisos
- `akuna_calc/usuarios/middleware.py` — bloqueo por URL según permisos efectivos
- `akuna_calc/usuarios/migrations/0001_initial.py` — nuevos modelos de rol y perfil de acceso
- `akuna_calc/usuarios/migrations/0002_seed_admin_role.py` — siembra del rol Admin y perfiles iniciales
- `akuna_calc/usuarios/tests.py` — cobertura del flujo de permisos
- `docs/features/FEAT-009-roles-permisos-por-modulo-y-opcion.md` — documentación final de la feature

**Archivos modificados:**
- `akuna_calc/usuarios/models.py` — modelos `RolSistema` y `PerfilAccesoUsuario`
- `akuna_calc/usuarios/forms.py` — alta/edición con rol y permisos por módulo
- `akuna_calc/usuarios/views.py` — listados con resumen de acceso y toggle protegido por POST
- `akuna_calc/usuarios/templates/usuarios/user_form.html` — UI de permisos granulares
- `akuna_calc/usuarios/templates/usuarios/user_list.html` — resumen de rol/accesos y activación segura
- `akuna_calc/core/views.py` — login con redirección según primer módulo habilitado
- `akuna_calc/core/urls.py` — login personalizado
- `akuna_calc/core/templates/core/base.html` — sidebar filtrado por permisos
- `akuna_calc/core/templates/core/login.html` — mensajes de acceso y redirección
- `akuna_calc/akuna_calc/settings.py` — middleware y context processor de permisos
- `akuna_calc/security/views.py` — endurecimiento con `@login_required` en backups
- `akuna_calc/pricing/tests.py` — ajuste de redirect esperado al login actual
- `docs/requerimientos/REQ-019-roles-permisos-por-modulo-y-opcion.md` — requerimiento marcado como implementado
- `docs/requerimientos/_INDEX.md` — índice actualizado
- `docs/features/_INDEX.md` — índice actualizado
- `docs/team/current-sprint.md` — cierre documental fuera de sprint activo
- `docs/team/decisions.md` — ADR del registro central por nombre de ruta

**Descripción:** Se implementó un sistema de autorización transversal que separa rol y permisos operativos del `auth_user`, filtra el menú lateral según acceso efectivo, bloquea navegación manual por URL y crea un rol `Admin` con acceso total. La solución centraliza la autorización en un registro por `namespace:url_name`, manteniendo compatibilidad temporal con vistas legacy que todavía dependen de `is_staff`.

## 2026-05-04 — Rediseño del PDF de presupuestos con descripción narrativa por ítem (REQ-016 / FEAT-008)

**User Story:** Como vendedor, quiero que el PDF del presupuesto describa cada ítem con una redacción comercial y técnica armada a partir de la configuración seleccionada, para enviarle al cliente un documento más claro, profesional y fácil de entender.

**Archivos creados:**
- `akuna_calc/presupuestos/pdf_descriptions.py` — helper para snapshot descriptivo, narrativa, resumen técnico y fallback legacy
- `docs/features/FEAT-008-rediseno-pdf-presupuestos-descripcion-narrativa.md` — documentación final de la feature

**Archivos modificados:**
- `akuna_calc/presupuestos/views.py` — persistencia de `snapshot_item` y contexto `items_pdf`
- `akuna_calc/presupuestos/templates/presupuestos/pdf.html` — nuevo diseño comercial del PDF
- `akuna_calc/presupuestos/tests.py` — cobertura del helper narrativo y render del PDF
- `docs/requerimientos/REQ-016-rediseno-pdf-presupuestos-descripcion-narrativa.md` — estado final del requerimiento
- `docs/requerimientos/_INDEX.md` — índice actualizado
- `docs/features/_INDEX.md` — índice actualizado
- `docs/team/current-sprint.md` — cierre documental de la implementación
- `docs/team/decisions.md` — ADR del snapshot descriptivo

**Descripción:** Se rediseñó el PDF de presupuestos para mostrar cada ítem como un bloque comercial con descripción narrativa, resumen técnico y precios. La metadata necesaria se congela al momento de crear el ítem dentro de `resultado_json.snapshot_item`, evitando migraciones y preservando estabilidad histórica aunque cambien los catálogos legacy.

---

## 2026-03-30 — Mejora Presupuestos: Paridad con Cotizador + UI (REQ-008 / FEAT-007)

**User Story:** Como vendedor, quiero que el cotizador embebido en presupuestos tenga las mismas funcionalidades que el cotizador principal (opcionales, desglose completo, mano de obra) y una UI mejorada, para poder armar presupuestos completos sin tener que ir al cotizador aparte.

**Archivos modificados:**
- `presupuestos/views.py` — KPIs con aggregate, filtro Q(), soporte opcionales_json
- `presupuestos/templates/presupuestos/lista.html` — tarjetas KPI, UI mejorada
- `presupuestos/templates/presupuestos/detalle.html` — cotizador React con opcionales + desglose completo + modal desglose

**Archivos eliminados:**
- `presupuestos/templates/presupuestos/item_form.html` — unificado en detalle.html

**Descripción:** Se llevó el cotizador embebido en presupuestos a paridad con el cotizador principal de pricing. Se agregó soporte de opcionales, desglose expandible completo, mano de obra, modal de desglose para ítems guardados, KPIs de resumen en la lista, y se unificó el código eliminando la duplicación entre item_form.html y detalle.html.

---

## 2026-03-28 — Pagos Parciales en Compras (REQ-007 / FEAT-006)

**User Story:** Como administrador, quiero registrar compras con monto total, seña y pagos parciales, y ver el detalle de cada compra con el saldo pendiente, para llevar el mismo control de deuda que tengo en ventas pero del lado de proveedores.

**Archivos modificados:**
- `comercial/models.py` — Compra refactorizado (`importe_abonado`→`valor_total`, +`sena`, `saldo`, `estado`, `notas_internas`), nuevo modelo `PagoCompra`
- `comercial/views.py` — 5 views nuevas + renombre en reportes/dashboard
- `comercial/forms.py` — CompraForm actualizado
- `comercial/urls.py` — 6 rutas nuevas
- `comercial/admin.py` — CompraAdmin actualizado + PagoCompraAdmin
- `comercial/templates/comercial/compras/form.html` — campos valor_total + seña
- `comercial/templates/comercial/compras/list.html` — columna saldo + botón Ver
- `core/views.py` — renombre en dashboard home

**Archivos creados:**
- `comercial/templates/comercial/compras/detail.html` — vista detalle completa
- `comercial/migrations/0014_rename_importe_abonado_compra_valor_total_and_more.py`

**Descripción:** Se replicó la lógica de seña + pagos parciales + saldo dinámico de Ventas al módulo de Compras. La vista de detalle incluye KPIs, barra de progreso, formulario de pago, timeline, notas internas y historial de pagos con edición/eliminación AJAX.

---

## 2026-03-11 — Módulo de Presupuestos — Paso 1 de Fábrica (REQ-006 / FEAT-005)

**User Story:** Como vendedor, quiero armar un presupuesto vinculado a un cliente, agregar múltiples ítems usando la lógica del cotizador, dejar comentarios de seguimiento y generar un PDF para entregar al cliente.

**App nueva:** `presupuestos` — 3 modelos, 9 views, 9 URLs, 5 templates, 12 tests.

**Archivos creados:**
- `presupuestos/` — app completa (models, forms, views, urls, tests, migrations, templates)

**Archivos modificados:**
- `akuna_calc/settings.py` — agrega `presupuestos` a `INSTALLED_APPS`
- `akuna_calc/urls.py` — agrega `path('presupuestos/', ...)`
- `core/templates/core/base.html` — link "Presupuestos" en el sidebar

**Decisiones técnicas:**
- PDF generado como HTML con `@media print` (sin librerías externas) — ver ADR-006
- Cotizador embebido en React en `item_form.html`, delega cálculo a `/pricing/api/pricing/calculate/`
- Presupuestos en estado `confirmado` o `cancelado` quedan bloqueados para edición
- Número autogenerado: `PRES-AAAA-NNN`

**Pendiente Fase 2:** Al confirmar un presupuesto → generar orden de producción en fábrica.

---

## 2026-03-06 — Página de detalle de cliente (REQ-005 / FEAT-004)

**User Story:** Como usuario del sistema, quiero ver una página de detalle de cada cliente que consolide toda su información y actividad comercial.
**Archivos modificados:** `comercial/views.py`, `comercial/urls.py`, `clientes/list.html`, `clientes/detail.html` (nuevo), `comercial/tests.py` (nuevo)
**Descripción:** Se creó la vista `/comercial/clientes/ver/<id>/` con KPIs, gráficos (Chart.js), historial de ventas, pagos y facturas electrónicas por cliente. Se agregó botón "Ver" en el listado.

---

## 2026-03-06 — Sistema de Fórmulas para Marcos (REQ-004 / FEAT-003)

**User Story:** Como administrador, quiero agregar fórmulas de perfiles al configurar un Marco para definir automáticamente las dimensiones de los perfiles necesarios para fabricar ese marco.

**Archivos modificados:**
- `akuna_calc/pricing/config_views.py` — nueva vista `api_get_perfiles`
- `akuna_calc/pricing/urls.py` — nueva URL `/pricing/api/perfiles-simple/`
- `akuna_calc/pricing/templates/pricing/config/marco_form.html` — fix de índices, nueva API de perfiles, carga de fórmulas existentes, JS en `extra_js`
- `akuna_calc/pricing/tests.py` — creado con 6 tests de status code

**Bugs corregidos:**
1. Fórmulas no se guardaban: re-numeración de índices en el submit
2. Selector de perfiles vacío: nueva vista simple sin DRF
3. Fórmulas en edición con timing frágil: datos inyectados server-side, cargados en el `.then()` del fetch

---

## 2026-03-06 — Popup para avanzar estado al completar pago (US-004)

**User Story:** Como vendedor, quiero que al registrar el último pago de una venta (saldo = $0) me aparezca un popup preguntando si deseo cambiar el estado a "Colocado".

**Archivos modificados:**
- `akuna_calc/comercial/views.py` — `venta_detail` + `registrar_pago` + nueva view `cambiar_estado_venta`
- `akuna_calc/comercial/urls.py` — nueva URL `api/venta/<pk>/cambiar-estado/`
- `akuna_calc/comercial/templates/comercial/ventas/detail.html` — popup SweetAlert2 condicional

**Descripción:** Al registrar un pago que deja el saldo en $0 y el estado es `pendiente`, se redirige con `?avanzar_estado=1`. El template detecta el flag y dispara un SweetAlert2. Si el usuario confirma, un fetch POST cambia el estado a `colocado` y recarga la página.

---

## 2026-03-05 — CRUD Fábrica ABM (US-003)

**User Story:** Como administrador, quiero agregar, editar y eliminar de forma lógica los registros de los ABMs de Fábrica para gestionar la configuración desde la interfaz web.

**Archivos creados:**
- `akuna_calc/pricing/forms.py` — 10 ModelForms (Create/Edit separados para Perfil, Accesorio, Vidrio por PK de texto)
- `akuna_calc/pricing/migrations/0003_add_bloqueado_to_legacy_tables.py` — RunSQL para agregar columna Bloqueado a tablas `productos`, `marco`, `hoja`, `interior`
- 10 templates de formulario: `extrusora_form.html`, `linea_form.html`, `producto_form.html`, `marco_form.html`, `hoja_form.html`, `interior_form.html`, `perfil_form.html`, `accesorio_form.html`, `vidrio_form.html`, `tratamiento_form.html`

**Archivos modificados:**
- `akuna_calc/pricing/models.py` — campo `bloqueado` agregado a Producto, Marco, Hoja, Interior
- `akuna_calc/pricing/config_views.py` — 30 vistas nuevas (create/edit/delete × 10 entidades)
- `akuna_calc/pricing/urls.py` — 30 nuevas URLs
- 10 templates de lista reescritos con design system, botón Agregar, columna Estado y acciones (editar/desactivar)

**Decisiones técnicas:**
- Modelos con `managed = False`: IDs generados manualmente via `max(id) + 1` para entidades con PK IntegerField
- Soft delete via campo `bloqueado = 'Si'` (convención existente en la DB legacy)
- Perfil/Accesorio/Vidrio tienen PK de texto (codigo) definido por el usuario → formularios Create/Edit separados

**Bugs corregidos:**
- Templates referenciaban `producto.nombre`, `perfil.nombre`, `perfil.id` — campos inexistentes. Corregido a `descripcion` y `codigo`.

---

## 2026-03-04 — Módulo de Pedidos Telegram (Bot de Voz)

**User Story:** Como vendedor de Akuna Aberturas, quiero enviar un audio de voz por Telegram con los ítems de un pedido, para que el sistema lo interprete automáticamente y lo registre como pedido en AkunCalcu.

**Archivos creados:**
- `akuna_calc/pedidos/__init__.py`
- `akuna_calc/pedidos/apps.py`
- `akuna_calc/pedidos/models.py` — modelos `PedidoTelegram` + `ItemPedidoTelegram`
- `akuna_calc/pedidos/views.py` — endpoints API + vista lista
- `akuna_calc/pedidos/urls.py`
- `akuna_calc/pedidos/migrations/0001_initial.py`
- `akuna_calc/pedidos/templates/pedidos/pedidos_list.html`
- `docs/n8n-pedidos-workflow.md` — JSON del workflow n8n listo para importar

**Archivos modificados:**
- `akuna_calc/akuna_calc/settings.py` — agregado `pedidos` a `INSTALLED_APPS`
- `akuna_calc/akuna_calc/urls.py` — agregado `path('pedidos/', ...)`
- `docker-compose.yml` — agregada variable `TELEGRAM_BOT_SECRET`

**Descripción:** Implementación completa del flujo de pedidos por voz vía Telegram. El bot transcribe el audio (Whisper), extrae ítems con GPT-4o-mini, crea un borrador en Django, pide confirmación al usuario y según la respuesta confirma o cancela el pedido. Ver en `http://localhost:8080/pedidos/`.

---

## 2026-03-04 — Documento V1 del sistema

**User Story:** Como equipo de desarrollo, quiero un documento V1 del sistema.
**Archivos creados:** `docs/V1-sistema.md`
**Descripción:** Análisis completo del sistema. Se documentaron 8 módulos, sus procesos, cálculos internos, arquitectura técnica, flujos de trabajo, integraciones y glosario del negocio.

---

## 2026-03-04 — Setup del equipo de agentes

**Descripción**: Se configuró la estructura del equipo de desarrollo con metodología Scrum guiado.
- Creado `CLAUDE.md` con roles, workflow y convenciones
- Creado `docs/team/` con backlog, sprint, decisions, changelog
- Creados comandos personalizados en `.claude/commands/`
- Inicializada memoria del proyecto en `memory/MEMORY.md`
