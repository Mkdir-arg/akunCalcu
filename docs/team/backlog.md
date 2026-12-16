# Product Backlog — AkunCalcu

> Actualizado: 2026-10-29

## Leyenda
- 🟡 Pendiente
- 🔵 En sprint
- ✅ Completado
- ❌ Descartado

## Features pendientes

Origen: documento de requerimientos funcionales de Akun. Plan, orden y piezas compartidas en
[plan-rf-akun-2026-10.md](./plan-rf-akun-2026-10.md).

| ID | User Story | Complejidad | Estado |
|----|-----------|-------------|--------|
| US-053 | Como administrativo quiero ver siempre el panel de filtros de Ventas para buscar sin abrirlo cada vez (RF-025) | Pequeño | ✅ Sprint 1 |
| US-054 | Como administrativo quiero un ID único de cliente visible en Clientes, Presupuestos y Ventas, y su provincia (RF-023) | Mediano | ✅ Sprint 1 |
| US-055 | Como vendedor quiero dar de alta un cliente sin salir del formulario de presupuesto (RF-024) | Pequeño / Mediano | ✅ Sprint 1 |
| US-056 | Como vendedor quiero generar la planilla de Medición en PDF desde el presupuesto (RF-03) | Mediano | ✅ Completado (FEAT-050) |
| US-057 | Como coordinador quiero generar la planilla de Colocación en PDF desde el presupuesto confirmado y mandarla por WhatsApp (RF-02) | Mediano | ✅ Completado (FEAT-049) |
| US-058 | Como administrativo quiero que el recibo de Presupuestos sea el mismo que el de Ventas (RF-01) | Mediano | 🟡 Sprint 2 |
| US-059 | Como administrativo quiero la cuenta corriente de proveedores separada en pesos y en dólares (RF-004 + RF-017) | Grande | 🟡 Sprint 3 |
| US-060 | Como administrativo quiero ver los gastos por tipo separados en pesos y en dólares (RF-011) | Pequeño / Mediano | 🟡 Sprint 3 |
| US-061 | Como administración quiero que me avisen al cierre del mes las ventas en blanco sin facturar, en el sistema y por WhatsApp (RF-012) | Mediano | 🟡 Sprint 3 |
| US-062 | Como vendedor quiero ubicar varias aberturas sobre una pared y cotizarlas como una sola estructura, con plano y precio total ([REQ-062](../requerimientos/REQ-062-estructuras.md)) | Grande | ✅ Etapa 1 completada (FEAT-045); Etapa 2 pendiente |

---

## Completadas

| ID | User Story | Complejidad |
|----|-----------|-------------|
| US-001 | Como equipo de desarrollo, quiero un documento V1 del sistema para tener una referencia compartida | Pequeño ✅ |
| US-002 | Como vendedor, quiero enviar un audio de voz por Telegram con ítems de un pedido para que quede registrado en AkunCalcu | Grande ✅ |
| US-003 | Como administrador, quiero agregar, editar y eliminar de forma lógica los registros de Fábrica (Extrusoras, Líneas, Productos, Marcos, Hojas, Interiores, Perfiles, Accesorios, Vidrios, Tratamientos) para gestionar la configuración de la fábrica desde la interfaz web | Grande ✅ |
| US-004 | Como vendedor, quiero que al registrar el último pago de una venta (saldo = $0) me aparezca un popup para cambiar el estado a "Colocado" | Pequeño ✅ |
| US-005 | Como administrador, quiero agregar fórmulas de perfiles al configurar un Marco para definir automáticamente las dimensiones de los perfiles necesarios para fabricar ese marco | Mediano ✅ |
| US-006 | Como vendedor, quiero armar un presupuesto vinculado a un cliente, agregar N ítems con la lógica del cotizador, dejar comentarios y generar un PDF para el cliente | Grande ✅ |
| US-037 | Como responsable comercial, quiero que los pedidos de presupuesto que llegan por email se repartan automáticamente y por turnos entre los vendedores para que ninguno quede sin atender | Grande ✅ |
| US-038 | Como vendedor, quiero ver un diseño 3D de la abertura al calcular cada ítem del presupuesto para confirmar visualmente la configuración antes de guardarla | Grande ✅ |
| US-045 | Como responsable del sistema, quiero ver en una sola pantalla el estado de las integraciones para detectar en minutos una caída que hoy tarda días en descubrirse | Grande ✅ |
| US-049 | Como vendedor que arma un presupuesto en PVC, quiero subir el PDF de la cotización REHAU y que se carguen solos todos sus ítems, para no tipearlos uno por uno | Mediano ✅ |
| US-050 | Como vendedor que arma un presupuesto en PVC, quiero cargar la colocación en dólares para no convertirla a pesos a mano | Pequeño ✅ |
| US-051 | Como administrador del catálogo, quiero inactivar y reactivar productos para que el cotizador no los ofrezca sin perder su configuración | Pequeño ✅ |
| US-052 | Como administrador del catálogo, quiero seleccionar varios productos e inactivarlos o activarlos de una vez | Pequeño ✅ |
| US-067 | Como responsable de fábrica, quiero corregir la abertura de una orden eligiendo de los desplegables en cascada del cotizador para que la orden tenga siempre una combinación del catálogo y llegue completa al taller | Grande ✅ |
| US-068 | Como responsable de fábrica, quiero que la Orden de Fabricación traiga dibujada la abertura (sentido de apertura, paños fijos, travesaños) para que el taller fabrique sin interpretar el texto ni dibujarla a mano | Mediano ✅ |
| US-069 | Como integrante del equipo de Akuna, quiero ver las novedades del sistema al entrar para usar las funciones nuevas desde el primer día sin depender de que alguien me avise | Mediano ✅ |
| US-070 | Como responsable de fábrica, quiero elegir varios pedidos liberados y que el sistema calcule cómo cortar los perfiles de marco en barras para usar menos aluminio y darle al que corta una planilla clara (FEAT-054) | Grande ✅ |
| US-071 | Como dirección, quiero recibir por WhatsApp el resumen del día (lunes a viernes) y de la semana (sábado) con presupuestos, ventas, fábrica, agenda, solicitudes y actividad del equipo, para saber cómo va el negocio sin entrar al sistema (FEAT-055) | Mediano ✅ |
| US-077 | Como usuario de AkunCalcu, quiero levantar pedidos al desarrollo (título, etiqueta y comentario) desde Novedades para que el administrador los reciba, me responda y yo vea en qué estado está cada uno (FEAT-060) | Mediano ✅ |
| US-079 | Como usuaria de la oficina, quiero anotar mis propias notas en un apartado de la Agenda, separado de los eventos, para tener a mano mis pendientes sin cargar un evento ni mandar recordatorios (FEAT-061) | Pequeño ✅ |
| US-080 | Como administrativa, quiero vincular cada colocación de la agenda con su venta y sacar un reporte de lunes a sábado con lo que se espera cobrar en esas colocaciones, para saber cuánta plata entra en la semana (FEAT-062) | Mediano ✅ |
| US-081 | Como administrativa, quiero subir el archivo de comprobantes recibidos que bajo de ARCA y pasar cada comprobante a Gastos con un clic, revisando los datos antes de guardar, para no cargar a mano las facturas de los proveedores (FEAT-063) | Mediano ✅ |
| US-072 | Como dirección, quiero asignar tareas a los empleados con responsable, fecha límite y estado, para que nada encargado se pierda y se sume al resumen (REQ-072) | Mediano |

---

## Pendientes del rediseño Taller (propuestas de los mockups no implementadas)

Los mockups de [`design/*.dc.html`](./design/) traen mejoras funcionales que quedaron fuera porque el
rediseño era solo visual (REQ-064). Cada una necesita su propio `/idea` o `/feature`.

| Ítem | Mockup | Estado |
|------|--------|--------|
| Catálogo unificado con lista lateral | `Catalogo-*.dc.html` | 🟡 |
| KPIs nuevos en Inicio y en el dashboard comercial | `Inicio`, `Comercial-Dashboard` | 🟡 |
| «Crear presupuesto» desde una solicitud | `Solicitudes-Lista` | 🟡 |
| Enviar la factura por mail | `Factura-Detalle` | 🟡 |
| Resumen en vivo en Factura nueva | `Factura-Nueva` | 🟡 |
| Pestañas Facturación / Gastos | `GastosDiarios-Lista`, `Facturas-Lista` | 🟡 |
| Paginación y buscador en pedidos, facturas y backups | `Pedidos-Lista`, `Facturas-Lista`, `Backups-Lista` | 🟡 |
| Panel lateral de alta en Números y Puntos de venta | `Numeros-Lista`, `PuntosVenta-Lista` | 🟡 |
| Configuración de backup dentro del panel | `Backups-Lista` | 🟡 |
| Activar la app `contabilidad` (no está en `INSTALLED_APPS`) y `subtipos_cuenta` (sin URLs) | `Plan-Cuentas`, `Libro IVA`, `Balance`, `Estado-Resultados`, `Tipos-Cuenta` | 🟡 |
| Índices en `updated_at` de las tablas que usa el tiempo real | — | 🟡 |
| Fecha de modificación en `Cliente` (para que el tiempo real detecte ediciones) | — | 🟡 |
| Confirmar o revertir los desvíos de solo-visual (usuario sin pestañas, login Usuario/sin Regístrate, `_nav_comercial.html` sin filtrar por permiso) | [FEAT-046](../features/FEAT-046-rediseno-taller.md) | 🟡 |


## Ideas sin refinar

_Acá van las ideas crudas antes de convertirlas en user stories._

- **Estructuras** ("necesito poder armar las estructuras"): concepto inexistente en el cotizador. Esperando definición del cliente → `/idea`
- **Presupuestos de Luzo a PVC**: esperando un PDF de muestra para decidir si sirve el importador REHAU (REQ-049)
- **Puertas**: el cotizador ya tiene puertas (REQ-047); esperando qué falta según el cliente
- **Dibujos**: si lo pendiente es la imagen 3D por ítem en el PDF, retomar REQ-039

---

## Deuda técnica / fixes pendientes

_Detectados durante REQ-062 (2026-10-22); no se tocaron para no mezclar alcance._

- **Rutas sin registrar en `usuarios/access_control.py`** (`presupuestos-item-editar`, `presupuestos-items-reordenar`, `presupuestos-observaciones`, `perfiles-list`): dejan pasar a cualquier usuario logueado. Candidato a `/fix`
- **Ícono `fa-arrow-up-arrow-down`** del botón "Orden" en `presupuestos/detalle.html`: no existe en FontAwesome 6.4.0, el botón se ve sin ícono
- **`pricing/services/formula_parser.py:32` usa `ast.Num`**, que no existe en Python 3.14. Prod usa 3.12 y hoy anda; rompe el día que se suba de versión
- **Optimizador (FEAT-054):** con más de 3 pedidos se repiten los colores de las barras (`CLASES_PEDIDO=3` en `optimizador/services/plan.py`)
- **Optimizador:** `_resultado.html` usa colores hex a mano en vez de las variables `--t-*` del rediseño Taller
- **Optimizador:** N+1 en `optimizador/services/despiece.py` (consulta despiece y perfil por orden) al cargar «Nuevo plan»
