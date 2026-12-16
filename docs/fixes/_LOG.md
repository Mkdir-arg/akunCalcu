# Log de Fixes — AkunCalcu

> Registro de bugs corregidos en ciclo normal (dentro de sprint).
> Los fixes urgentes en producción están en `docs/hotfix/_LOG.md`.

## Formato de entrada

```
### FIX-XXX — Título del bug
**Fecha**: YYYY-MM-DD
**Reportado por**: [usuario/equipo]
**Severidad**: Baja / Media / Alta
**Feature afectada**: FEAT-XXX o módulo

**Síntoma**: Qué veía el usuario.
**Causa raíz**: Por qué ocurría.
**Solución**: Qué se cambió.
**Archivos modificados**: lista
```

---

## Fixes registrados

### FIX-035 — En celular, el total de «Ingresos previstos» quedaba corrido a la derecha
**Fecha**: 2026-12-16
**Reportado por**: equipo (prueba en prod de FEAT-062)
**Severidad**: Baja
**Feature afectada**: FEAT-062

**Síntoma**: En celular, el monto del «Total previsto» aparecía alineado a la derecha debajo de la etiqueta,
que estaba a la izquierda.
**Causa raíz**: El monto usaba la clase `.num` de Taller, que siempre alinea a la derecha; en celular el
bloque es tan angosto como la etiqueta y el número quedaba pegado a su borde derecho.
**Solución**: `tabular-nums` en lugar de `.num`; la alineación la da el contenedor (`sm:text-right`):
izquierda en celular, derecha en escritorio. Medido en el navegador a 390 px y 1440 px.
**Archivos modificados**: `agenda/templates/agenda/ingresos_colocaciones.html`

### FIX-034 — El formulario enviado dos veces en el mismo minuto seguía llegando a las dos vendedoras
**Fecha**: 2026-12-10
**Reportado por**: Usuario
**Severidad**: Media
**Feature afectada**: FEAT-025 (reparto de solicitudes), continuación de FIX-032

**Síntoma**: Un mismo pedido le llegaba a las dos vendedoras. Caso en prod: solicitudes 449 y 450, una a cada vendedora, 08/12 21:35, ejecución n8n 164223, las dos con `duplicada=false`. Revisadas las 59 ejecuciones del 28/11 al 10/12: 1 caso sobre 16 pedidos reales; el resto se repartió bien, con un solo mail por pedido.
**Causa raíz**: El cliente envió el formulario dos veces con segundos de diferencia y los dos mails entraron en el mismo poll del trigger de Gmail. El nodo HTTP `Crear Solicitud` de n8n manda un POST por ítem, todos a la vez. En `api_crear`, la búsqueda por hilo y `buscar_reenvio()` (FIX-032) corrían sin lock: las dos copias buscaban antes de que ninguna guardara, ninguna veía a la otra, y el lock de la rotación las atendía de a una dándole una a cada vendedora.
**Solución**: `services.bloquear_reparto()` toma el `select_for_update` de `ConfiguracionSolicitudes` (la misma fila de la rotación). `api_crear` hace todo, desde la búsqueda por hilo hasta el `save()`, en una transacción que empieza con ese lock, así la segunda copia espera y encuentra a la primera. El lock tiene que ser la primera lectura de la transacción: en MySQL (REPEATABLE READ) la foto de los datos se toma en la primera lectura común, y así se toma después de esperar. Test de carrera con dos hilos en MySQL 8 (`ApiCrearCarreraMySQLTests`, se saltea en SQLite): sin el fix crea 2 solicitudes, con el fix 1. Sin migración. Pendiente opcional: Batching de 1 ítem en el nodo `Crear Solicitud` de n8n.
**Archivos modificados**: `akuna_calc/solicitudes/services.py`, `akuna_calc/solicitudes/views.py`, `akuna_calc/solicitudes/tests.py`

### FIX-033 — Formulario web sin consulta: la solicitud quedaba sin datos del cliente
**Fecha**: 2026-11-20
**Reportado por**: Equipo (visto al analizar FIX-032)
**Severidad**: Media
**Feature afectada**: FEAT-025 (reparto de solicitudes, workflow n8n `PlXLIyyN2wyFYICD`)

**Síntoma**: La solicitud 389 (10/11) llegó al panel sin nombre, email ni teléfono, aunque el mail traía «Nombre Veronica, E-mail…, Teléfono…, CABA».
**Causa raíz**: Si el cliente deja vacía la consulta, el sitio no manda el rótulo «Escribí acá tu consulta o mensaje». La regex del nodo `Parsear Formulario` lo exigía, no matcheaba y caía al caso de respaldo, que manda todo vacío.
**Solución**: El bloque de la consulta es optativo en la regex; el mensaje se arma con lo que haya («Localidad: CABA.» si no hay consulta). Caso nuevo en `docs/n8n/test-nodos-reparto.js` con el cuerpo real. Guardado en n8n como borrador (la API key del MCP no puede publicar): **hay que tocar Publicar en la UI de n8n**.
**Archivos modificados**: `docs/n8n/n8n-solicitudes-reparto.json`, `docs/n8n/test-nodos-reparto.js`

### FIX-032 — El mismo pedido del formulario web llegaba a las dos vendedoras
**Fecha**: 2026-11-20
**Reportado por**: Usuario
**Severidad**: Media
**Feature afectada**: FEAT-025 (reparto de solicitudes)

**Síntoma**: Un mismo cliente aparecía dos veces en el panel de solicitudes, una asignada a cada vendedora, y las dos lo llamaban. Casos en prod: Elena de Paulet (408/409), Mariel (411/412) y Flavia (414/415), del 19 y 20/11.
**Causa raíz**: El cliente envía el formulario web otra vez a los 24-63 segundos. Cada envío llega como un mail nuevo, en otro hilo de Gmail, y `api_crear` solo detectaba repetidos por `gmail_thread_id`. La segunda copia se creaba y la rotación se la daba a la otra vendedora. Revisadas las 80 ejecuciones de n8n del 08 al 20/11: ningún mail se procesó dos veces; el problema no está en n8n.
**Solución**: `services.buscar_reenvio()` busca una solicitud no descartada del mismo email (sin distinguir mayúsculas) o teléfono (últimos 8 dígitos) recibida en las últimas 24 h. Si existe, `api_crear` no crea otra ni gasta turno de la rotación: suma el mensaje nuevo a las notas (si es distinto) y responde `duplicada=true`, con lo que n8n no reenvía el mail ni manda WhatsApp. Sin cambios en n8n ni migración.
**Archivos modificados**: `akuna_calc/solicitudes/services.py`, `akuna_calc/solicitudes/views.py`, `akuna_calc/solicitudes/tests.py`

### FIX-031 — En Configuración › Perfiles no andaba la selección masiva ni los filtros
**Fecha**: 2026-11-11
**Reportado por**: Usuario
**Severidad**: Media
**Feature afectada**: pricing — Configuración de perfiles (edición masiva de Precio/kg)

**Síntoma**: Al tocar el check «todos», el contador seguía en «0 perfiles seleccionados» y el botón «Aplicar precio masivo» no se habilitaba. Tampoco filtraban el buscador ni el filtro Activo/Inactivo.
**Causa raíz**: El rediseño «Taller» (commit `23c7cd3`) borró todo el bloque `<script>` de `perfiles.html`. Los checks y el botón quedaron sin código que los maneje. Las otras 9 pantallas de configuración también perdieron su script, pero solo tenían `confirmarDesactivar`, que hoy reemplaza el menú de acciones; no quedaron rotas.
**Solución**: Se restauró el script original en `{% block extra_js %}`: filtros, «seleccionar todos», contador, botón habilitado y confirmación con SweetAlert. Se quitó `confirmarDesactivar`, que ya no se usa. Se agregó un test que falla si el script vuelve a faltar.
**Archivos modificados**:
- `akuna_calc/pricing/templates/pricing/config/perfiles.html`
- `akuna_calc/pricing/tests.py` (`PerfilesConfigScriptTest`)

### FIX-030 — El visor 3D no dibuja los tirantes en ventanas corredizas ni en batientes de 2 hojas
**Fecha**: 2026-11-09
**Reportado por**: usuario
**Severidad**: Media
**Feature afectada**: Cotizador (presupuestos) — visor 3D

**Síntoma**: Al agregar tirantes (travesaños) en el cotizador, el visor 3D los mostraba en puertas y paños fijos pero no en ventanas corredizas ni en batientes de 2 hojas.
**Causa raíz**: En `viewer3d.js`, `build()` pasaba las secciones de tirantes (`tir3`) a `buildLeaf` en los modos fijo, batiente de 1 hoja, oscilobatiente y proyectante, pero no en `slide` (corrediza) ni en batiente de 2 hojas.
**Solución**: Se pasa `tir3` a `buildLeaf` en esos dos casos, así cada hoja dibuja sus secciones como en el resto de los modos. Pendiente aparte: el usuario reporta que en ventanas el tirante tampoco aparece en el precio ni en el PDF; el código de precio y PDF no filtra por tipo, se investiga con un caso real.
**Archivos modificados**:
- `akuna_calc/static/js/viewer3d.js`

### FIX-029 — El menú lateral colapsado no se puede volver a abrir
**Fecha**: 2026-11-09
**Reportado por**: usuario
**Severidad**: Alta
**Feature afectada**: Layout general (`core/base.html`)

**Síntoma**: En desktop, al colapsar el menú lateral no había forma de volver a abrirlo, ni recargando la página.
**Causa raíz**: El botón de toggle tenía la clase `sidebar-text`, que se oculta con el sidebar colapsado; el estado queda en `localStorage` y se reaplica en cada carga. Introducido en el rediseño `ae8a00d`.
**Solución**: Se quitó `sidebar-text` del botón; con el sidebar colapsado el logo y el botón se apilan dentro de los 80px. Las reglas de colapsado quedan solo para desktop (≥1024px) para no romper el drawer mobile. El botón actualiza `aria-expanded` y `aria-label`.
**Archivos modificados**:
- `akuna_calc/core/templates/core/base.html`

### FIX-028 — Un usuario que se equivoca la clave deja afuera a toda la oficina
**Fecha**: 2026-11-05
**Reportado por**: Usuario ("cuando intentan entrar desde una PC me dice que lo bloqueó por seguridad la IP")
**Severidad**: Alta (nadie de la oficina podía entrar durante 30 minutos)
**Feature afectada**: módulo `security` (control de intentos de login)

**Síntoma**: desde las PC de la oficina aparecía «Su IP ha sido bloqueada por razones de seguridad» y el navegador quedaba rebotando entre `/home/` y `/login/` (en los logs de Railway del 2026-11-05, 13:11 a 13:26). Desde el celular con datos móviles se podía entrar.
**Causa raíz**: `LoginAttemptMiddleware` contaba los logins fallidos **solo por IP** y, al llegar a `max_login_attempts` (5), creaba un `IPBlacklist` por `lockout_duration` (30 min). Toda la oficina sale por la misma IP pública, así que los errores de una persona bloqueaban a todas. Además, `SecurityMiddleware` mandaba al login sin cerrar la sesión; el login (`redirect_authenticated_user`) lo devolvía a `/home/` y se armaba el bucle.
**Solución**: ya no se bloquea la IP de forma automática. El freno pasa a ser por **usuario + IP**: `login_lockout_minutes()` cuenta los `LoginAttempt` fallidos de ese usuario desde esa IP dentro de la ventana de `lockout_duration`; con `max_login_attempts` fallos, `AkunLoginView` rechaza el intento (aun con la clave correcta) con «Demasiados intentos fallidos con este usuario. Probá de nuevo en X minutos» y ese rechazo no se registra como intento nuevo. El bloqueo manual de IP desde el admin se conserva y ahora cierra la sesión antes de redirigir (sin bucle). Sin migración. Los `IPBlacklist` automáticos que ya existían vencen solos.
**Archivos modificados**: `akuna_calc/security/middleware.py`, `akuna_calc/core/views.py`, `akuna_calc/security/test_login_lockout.py` (6 tests; 3 fallan con el código anterior)

### FIX-027 — Detalle del pedido de fábrica cortado en pantallas de 1366 y PDF de la orden poco legible para el taller
**Fecha**: 2026-10-30
**Reportado por**: Usuario
**Severidad**: Media
**Feature afectada**: FEAT-048 (circuito de pedidos de fábrica) / FEAT-046 (rediseño Taller)

**Síntoma**: En el detalle del pedido, la tabla de órdenes y el panel lateral se cortaban en pantallas de 1366 px y en el celular. El PDF de la orden era denso y difícil de leer en el taller.
**Causa raíz**: La tabla de 5 columnas más el aside de 300 px no entraban en el ancho útil; el PDF mezclaba lo importante con datos secundarios y mostraba la medida como un solo texto.
**Solución**: Detalle rediseñado en tarjetas por orden con stepper Corte → Armado → Vidriado → Lista, medidas en chips, botón primario «Pasar a X», aviso «Cambiada: reimprimir» con el motivo, avance «N de M órdenes listas» e historial plegado. PDF con hoja de ruta (total de unidades), hoja por orden con ancho y alto separados, banda de revisión con el motivo, características sin vacíos y pie con datos de la empresa. Ancho/alto se separan solo si ambos lados son números.
**Archivos modificados**:
- `akuna_calc/plantillas/models.py` (propiedad `pasos`), `views.py`
- `akuna_calc/plantillas/templates/plantillas/pedido_detail.html`, `_orden_pdf_estilos.html`, `_orden_hoja.html`, `pedido_pdf.html`, `orden_pdf.html`
- `akuna_calc/plantillas/templatetags/orden_pdf.py` (eliminado, ya sin uso)
- `akuna_calc/plantillas/tests_circuito.py`
**Tests**: plantillas + presupuestos + core + usuarios, 349 OK (1 skipped).

---

### FIX-026 — El bot de gastos por voz (WhatsApp) no recibía nada desde la baja de Evolution API
**Fecha**: 2026-10-30
**Reportado por**: Usuario ("creo que no está funcionando" la comunicación de la agenda por WhatsApp y los gastos de Darío)
**Severidad**: Alta (la función estaba muerta desde el 2026-08-28 sin ningún aviso)
**Feature afectada**: REQ-024 gastos diarios por voz (workflow n8n `VfdJhVTZmKj7HoES`); de rebote, agenda y solicitudes

**Síntoma**: Darío mandaba audios y el bot no respondía. En n8n el workflow figuraba activo con 0 ejecuciones.
**Causa raíz**: el trigger era un webhook de Evolution API. Evolution se dio de baja el 2026-08-28 (su URL devuelve `404 Application not found`); los envíos salientes de la agenda se migraron ese día a la Cloud API de Meta, pero la **entrada** de WhatsApp (que Meta seguía mandando a Evolution) nunca se repuntó a n8n. Nada lo medía: el panel de salud mide que los workflows corran, y este no corría porque nadie lo llamaba.
**Solución**: workflow reescrito contra la Cloud API de Meta directo (v2): verificación GET del webhook (`hub.challenge`), parseo del payload `entry/changes/value`, descarga del audio por Graph API (`/v21.0/{media_id}` → url), transcripción Whisper y respuestas por `/{phone_number_id}/messages`. Se agrega el nodo "Fallo de Envio": Meta reporta ahí los `statuses = failed` de **todos** los mensajes salientes (agenda, solicitudes, gastos), que antes se perdían en silencio. El webhook de Meta ya apunta a n8n y el workflow está publicado (verificado el 2026-11-05: activo y procesando mensajes). El nodo "Fallo de Envio" postea a `/security/salud/api/fallo-whatsapp/`: Django guarda el fallo en `FalloEnvioWhatsApp` (sin duplicar si Meta repite el aviso), avisa al staff en la campana y lo muestra en el panel de salud. Esa parte de Django se subió el 2026-11-05; hasta entonces los avisos de n8n daban 404 y se perdían.
**Archivos modificados**: `docs/n8n/n8n-gastos-diarios-whatsapp-workflow.{md,json}`, `docs/n8n/n8n-pedidos-workflow.md` (se saca del repo el secreto del bot escrito a mano), `akuna_calc/security/{models,views,urls,admin,health}.py`, `akuna_calc/security/migrations/0005_falloenviowhatsapp.py`, `akuna_calc/security/test_salud.py`, `akuna_calc/usuarios/access_control.py`, `docker-compose.yml`

### FIX-025 — El botón "Recalcular" del cotizador quedaba deshabilitado en silencio
**Fecha**: 2026-08-18
**Reportado por**: Usuario ("no está funcionando el botón de recalcular, tengo que cerrar y volver a abrir para ingresar los datos")
**Severidad**: Media (no afecta precios guardados, pero obliga a rehacer el ítem desde cero)
**Feature afectada**: FEAT-023 (cotizador React en presupuestos) / FIX-021 (botón Recalcular)

**Síntoma**: Después de calcular, si el usuario cambiaba la configuración el botón **Recalcular** dejaba de responder. La única salida visible era cerrar el modal y volver a cargar todos los datos.

**Causa raíz**: Dos cosas que se sumaban. (1) El botón era `disabled={loading || !config.marco_id}`, y cambiar **Extrusora, Línea o Producto** dispara la cascada de reseteo que pone `marco_id: null` — con `result` todavía cargado, el footer seguía mostrando Recalcular pero inerte. (2) `calcular()` ya tenía el mensaje `'Selecciona un marco primero'`, pero el bloque de error se pinta al pie de la **columna izquierda** de configuración, fuera de la vista de quien está mirando el footer. Botón muerto y sin explicación.

**Solución**: El botón ya no se deshabilita por configuración incompleta, solo mientras calcula (`disabled={loading}`) — `calcular()` valida y explica qué falta. El error se muestra **también en el footer sticky**, donde está el ojo al apretar el botón. Y se volvió transitorio (`useEffect(() => setError(null), [config])`): al tocar cualquier dato desaparece, porque si quedara fijo taparía el total. Mismo criterio en el botón "Calcular precio" inicial.

**Validación**: Verificado leyendo el JSX y el parseo del template. **No se pudo reproducir en navegador** (Docker abajo; Node disponible pero sin Babel para transpilar el JSX offline). El diagnóstico sale de la lectura del código.

**Archivos modificados**:
- `akuna_calc/presupuestos/templates/presupuestos/detalle.html`

---

### FIX-024 — El reporte de ventas daba $0,00 con ventas visibles en el listado
**Fecha**: 2026-08-18
**Reportado por**: Usuario (reporte desde 01/08 en blanco mientras `/comercial/ventas/` mostraba 13 ventas por $30.749.751,42)
**Severidad**: Alta (el reporte que se usa para medir ventas mostraba cero)
**Feature afectada**: Módulo `comercial` — Detalle de Ventas (`/comercial/reportes/`)

**Síntoma**: Filtrando el reporte desde el 01/08 decía "No hay ventas registradas con los filtros seleccionados" y total $0,00, mientras el listado de ventas con el mismo rango devolvía 13 registros.

**Causa raíz**: El listado y el reporte respondían **dos preguntas distintas con el mismo rótulo de filtro**. El listado incluye la venta si su `fecha_pago` **o la de cualquiera de sus `PagoVenta`** cae en el rango (`venta_q | pago_q`, deliberado). El reporte filtraba solo por `Venta.fecha_pago`, el campo de cabecera. Las 13 ventas tenían cobros de agosto registrados como pagos, pero su `fecha_pago` propia era de julio o estaba vacía. Agravante: `fecha_pago` es nullable y en SQL `NULL >= '2026-08-01'` no es verdadero, así que las ventas sin pago quedaban afuera con **cualquier** rango. Y el listado no muestra la fecha que usó para incluir la fila, así que en pantalla solo se veían fechas de julio.

**Solución**: A pedido del usuario, el reporte pasa a filtrar por la **fecha del pedido** (`created_at`), que es la que el listado muestra debajo del número de pedido. Se cambiaron también el **orden** y la **fecha mostrada** al mismo campo: un filtro que usa un campo y una columna que muestra otro es justamente lo que hizo parecer roto al reporte. Se usa `created_at__date__gte/lte` (patrón ya presente en el módulo) y `timezone.localtime()` para la fecha mostrada. El export a Excel usa la misma función, así que quedó alineado solo.

**Consecuencias esperadas**: las ventas sin fecha de pago ahora aparecen, y los totales dan distinto que antes para cualquier rango. Verificado en prod que `CONVERT_TZ` funciona (1795 zonas cargadas en `mysql.time_zone_name`), así que los lookups `__date` no devuelven vacío.

**Validación**: 4 tests nuevos (filtra por fecha de pedido y no por fecha de pago · incluye ventas sin fecha de pago · `fecha_hasta` cubre todo el último día · la fecha mostrada es la del pedido). 340 tests contra 323 del baseline, sin regresiones.

**Archivos modificados**:
- `akuna_calc/comercial/views.py` (`construir_reporte_ventas`)
- `akuna_calc/comercial/tests.py`

---

### FIX-023 — El PDF decía "(TODO VIDRIO)" en ítems cotizados con travesaños y revestimiento
**Fecha**: 2026-08-13
**Reportado por**: Usuario (presupuesto 864 en producción: ítems con travesaño cuya descripción contradecía lo cotizado)
**Severidad**: Media (no afecta precios, pero el PDF describe mal el producto que el cliente va a recibir)
**Feature afectada**: FEAT-031/034 (tirantes divisores con relleno por sección) / módulo `presupuestos` (PDF)

**Síntoma**: Los productos cuyo nombre en la base incluye "(TODO VIDRIO)" (ej. "PUERTA MODELO 1 (TODO VIDRIO) VIDRIO SIMPLE") imprimían ese texto en el PDF aunque el ítem se hubiera cotizado con travesaños y secciones de revestimiento (material ciego): el título decía "todo vidrio" y la abertura real lleva paños ciegos.

**Causa raíz**: El nombre del producto es un dato de la base pensado para la variante estándar (toda vidriada) y fluye tal cual al título, resumen técnico, resumen compacto y narrativa del ítem. Nada lo ajustaba cuando la configuración cotizada (tirantes con secciones `tipo='ciego'`) dejaba de ser "todo vidrio".

**Solución**: En `build_pdf_item_context` (único punto por donde salen los textos al PDF y al detalle), si el snapshot tiene travesaños con **al menos una sección de revestimiento**, se reemplaza "TODO VIDRIO" por "**VIDRIO Y REVESTIMIENTO**" (case-insensitive) en los cuatro textos renderizados. Se ajusta **al renderizar** y no en el snapshot guardado: así corrige también los presupuestos ya existentes sin migración, y el dato original queda intacto. Un travesaño con todas las secciones de vidrio conserva "(TODO VIDRIO)", que sigue siendo correcto. El título de la pantalla interna de detalle muestra `item.descripcion` (dato editable) y queda como está.

**Validación**: 2 tests nuevos (`test_todo_vidrio_pasa_a_vidrio_y_revestimiento_si_hay_seccion_ciega` y `test_todo_vidrio_se_conserva_sin_seccion_ciega`). `presupuestos`: 149 tests OK (SQLite local).

**Archivos modificados**: `akuna_calc/presupuestos/pdf_descriptions.py`, `akuna_calc/presupuestos/tests.py`. Sin migración.

### FIX-022 — El PDF decía "Opcionales:" y los clientes creían que el premarco no estaba incluido
**Fecha**: 2026-08-12
**Reportado por**: Usuario (feedback de ventas: "cada presupuesto que se manda, los clientes preguntan si no está incluido")
**Severidad**: Media (no afecta precios ni datos, pero genera una consulta del cliente en cada presupuesto con opcionales)
**Feature afectada**: FEAT-005 / módulo `presupuestos` (PDF del presupuesto)

**Síntoma**: Cuando un ítem se cotizaba con un opcional (premarco, mosquitero), el resumen del ítem en el PDF decía "**Opcionales:** PREM - Premarco". El cliente leía "opcional" y lo primero que preguntaba era si el premarco no estaba incluido en el precio, cuando sí lo está (el opcional se eligió al cotizar y forma parte del total).

**Causa raíz**: "Opcional" es vocabulario interno del cotizador (los ítems extra elegibles) que se filtraba tal cual al documento del cliente, en `build_technical_summary` ("Opcionales: …") y `build_narrative_from_snapshot` ("con opcionales …") de `presupuestos/pdf_descriptions.py`.

**Solución**: La redacción pasó a "**Incluye:** PREM - Premarco" (resumen técnico) e "incluye premarco" (narrativa), que además responde por adelantado la duda del cliente. Como el texto queda persistido en `resultado_json['snapshot_item']` de cada ítem, se extendió `_should_refresh_technical_summary` (y el equivalente para la narrativa en `build_pdf_item_context`) para regenerar el texto cuando detecta la redacción vieja: los presupuestos ya existentes se corrigen solos al volver a ver/imprimir el PDF, sin migración de datos. Los rótulos "Opcionales" dentro del cotizador (pantalla interna) quedan como están: el cliente no los ve y para el vendedor siguen siendo opcionales elegibles.

**Validación**: Test nuevo `test_build_pdf_item_context_regenera_redaccion_vieja_de_opcionales` (snapshot guardado con redacción vieja → el contexto del PDF sale con "Incluye:") + 2 asserts existentes actualizados. `presupuestos`: 147 tests OK (SQLite local).

**Archivos modificados**: `akuna_calc/presupuestos/pdf_descriptions.py`, `akuna_calc/presupuestos/tests.py`. Sin migración.

### FIX-021 — El cotizador no dejaba recalcular después de editar (y mostraba un precio viejo)
**Fecha**: 2026-08-01
**Reportado por**: Usuario ("agrega un botón Recalcular porque si edito algo no lo puedo recalcular")
**Severidad**: **Media** (no corrompe datos, pero el vendedor lee y puede dictar un precio que no es el que se guarda)
**Feature afectada**: FEAT-007 / FEAT-023 (cotizador embebido en el detalle del presupuesto)

**Síntoma**: En el pop-up *Agregar ítem*, una vez calculado el precio el botón **"Calcular precio" desaparecía**. Si el vendedor corregía una medida, el vidrio, un opcional o los tirantes, no tenía forma de volver a calcular sin cerrar el modal y cargar todo de nuevo. Peor: el panel de resultado y el total del footer seguían mostrando **el precio anterior**, sin ninguna señal de que ya no correspondía a lo que había en pantalla.

**Causa raíz**: El CTA del footer es un ternario excluyente (`esTerc ? … : result ? Guardar : Calcular`), así que la existencia de `result` tapaba el botón de calcular. Y nada invalidaba `result` al cambiar `config`: el resultado quedaba pegado en pantalla indefinidamente. El precio **guardado** siempre fue el correcto —`_fields_item_desde_post` recalcula con `calcular_precio()` al recibir el POST y no confía en el resultado del cliente—, así que no hay presupuestos mal grabados por esto; el problema es que lo que se ve y lo que se guarda podían diferir.

**Solución**: (1) Botón **"Recalcular"** en el footer, visible junto al de guardar cuando ya hay resultado, reusando el handler `calcular()`. (2) Detección de resultado viejo: al calcular se guarda la **firma** del payload usado (`resultSig`) y se compara con la configuración actual en cada render; si difieren, aparece un banner ámbar sobre el resultado ("este precio ya no corresponde"), el total del footer se reemplaza por *"Precio desactualizado — recalculá"* y el botón Recalcular pasa a primario. Se decidió **no bloquear** el guardado: el precio grabado se recalcula server-side igual, y trabar el flujo molestaría a quien corrige una medida a propósito. Cambiar la cantidad o la descripción no marca desactualizado (no afectan el precio unitario).

**Validación**: `RecalcularEnCotizadorTest` (2 tests) verifica que el botón y ambos avisos llegan al HTML renderizado y que un presupuesto bloqueado no expone el cotizador. `presupuestos` + `pricing`: 251 corridos con el baseline conocido (1 failure + 3 errors por tablas legacy ausentes en SQLite). El bloque React compila con Babel. Falta la prueba visual en Docker.

**Archivos modificados**: `akuna_calc/presupuestos/templates/presupuestos/detalle.html`, `akuna_calc/presupuestos/tests.py`. Sin backend, sin migración.

### FIX-020 — El reparto procesaba 1 mail por lote y perdía el resto en silencio
**Fecha**: 2026-07-31
**Reportado por**: Auditoría de asignaciones (se preguntó si los mails de ayer y hoy se habían asignado)
**Severidad**: **Alta** (pérdida silenciosa de pedidos de clientes reales)
**Feature afectada**: FEAT-025 (reparto automático de solicitudes de presupuesto)

**Síntoma**: El workflow leía hasta 20 mails por poll pero solo procesaba el primero y descartaba el resto **sin error, sin ejecución fallida y sin alerta**: los pedidos simplemente no existían para el sistema. Medido en dos polls del 31/07: la ejecución 56766 trajo 20 mails y salió 1; la 56768 trajo 15 y salió 1. **35 mails traídos, 2 procesados, 33 perdidos.** Entre lo perdido había 7 formularios web del 30/07, incluido un lead legítimo (consulta por ventanas a medida) que nunca se asignó a nadie. El bug existía desde la creación del workflow: cada vez que entraban 2+ mails en el mismo minuto se procesaba uno solo, así que veníamos perdiendo pedidos desde antes sin saberlo.

**Causa raíz**: Los tres nodos Code corrían en modo *Run Once for All Items* (el default) pero estaban escritos para un solo ítem: `Extraer mail` (`const msg = $input.first().json` + `return [{json:…}]`), `Parsear Formulario` (`$input.first().json.body`) y `Parsear IA` (`JSON.parse($input.first().json.choices[0]…)`). Irónicamente el trigger tenía `maxResults: 20` con la nota *"no se pierden en ráfaga"*: se subió el límite para no perder mails y el nodo siguiente tiraba 19 de los 20. `Parsear IA` tenía además un segundo defecto independiente: resolvía el hilo con `$('Extraer mail').first().json.gmail_thread_id`, es decir el thread del **primer** mail, así que con varios ítems le pegaba el hilo de un mail a la clasificación de otro (idempotencia contra el thread equivocado y posible cruce de datos entre pedidos).

**Solución**: Los 3 nodos Code pasaron a `mode: "runOnceForEachItem"` — n8n itera él mismo, así que la pérdida desaparece por construcción y el código queda más simple (`$json` en vez de `$input.first().json`, `return {json:…}` en vez de un array). En `Parsear IA` el hilo se resuelve con `$('Extraer mail').item.json.gmail_thread_id` (`.item` = ítem **pareado** vía `pairedItem`), con fallback a `$('Nuevo mail').item.json.threadId` para no quedar nunca con un `thread_id` vacío que desactivaría la idempotencia. **Se descartó la alternativa de mapear `$input.all()` con índices**: entre `Extraer mail` y `Parsear IA` está el IF `Es Formulario Web`, que filtra ítems, así que los arrays no alinean — se habría cambiado un bug de pérdida por uno de corrupción, más difícil de detectar. El resto del flujo ya manejaba N ítems nativamente (los IF y los nodos HTTP/Gmail corren una vez por ítem).

**Validación**: `docs/n8n/test-nodos-reparto.js` (nuevo), harness en Node que **lee los `jsCode` del JSON versionado**, así que testea exactamente lo desplegado. 13 tests OK: 3 reproducen el bug con el código anterior (1 de 5 ítems; thread `t0` asignado a ítems cuyo hilo era `t1`/`t3`) y el resto verifican el fix con un lote de 5 mails que imita un poll real (3 formularios + 2 de ruido), incluyendo el caso del IF que filtra ítems. Se corre con `node docs/n8n/test-nodos-reparto.js`. Django sin cambios (`solicitudes`+`core` 50 OK).

**Archivos modificados**: workflow n8n `PlXLIyyN2wyFYICD` (3 nodos Code), `docs/n8n/n8n-solicitudes-reparto.json`, `docs/n8n/test-nodos-reparto.js` (nuevo)

**Hallazgo secundario corregido en el mismo fix**: `docs/n8n/n8n-solicitudes-reparto.json` estaba **desincronizado del workflow real** — tenía 8 nodos en vez de 11 (faltaba toda la rama del formulario web: `Extraer mail`, `Es Formulario Web`, `Parsear Formulario`), el filtro `q` viejo con `-from:me` (que justamente excluye los formularios, porque llegan `from: AKUN <akunaberturas@gmail.com>`) y sin `maxResults`. Reimportarlo habría roto producción. Se regeneró completo desde el grafo en vivo, así que ahora sí sirve como respaldo.

**Estado en producción**: publicado el 2026-07-31 19:36 (`activeVersionId` `151fa192…`). Verificado con `mode: active`: los 3 modes aplicados, credenciales Gmail/OpenAI intactas, filtro `q`, `maxResults`, `onError` y las 9 conexiones sin cambios; `n8n_validate_workflow` valid, 0 errores; logs de n8n sin errores del trigger post-update.

**Lo que este fix NO hace**: no recupera lo ya perdido (`lastTimeChecked` pasó por esos mails; los 7 formularios del 30/07 hay que cargarlos a mano). Y **no agrega ninguna alerta**: si el trigger se cae de nuevo, el sistema sigue callado — los tres `onError: continueRegularOutput` y la falta de Error Trigger siguen pendientes. Ojo también que ahora `maxResults: 20` es real: un poll con 20 mails dispara hasta 20 llamadas a OpenAI, 20 POST, 20 mails y 20 WhatsApp (posible rate limit de Meta en ráfaga).

### FIX-019 — El spam del formulario web se asignaba a un vendedor y le gastaba el turno de la rotación
**Fecha**: 2026-07-31
**Reportado por**: Análisis del estado del reparto (MCP n8n + Railway)
**Severidad**: Media (mitad de las asignaciones recientes eran basura; el reparto quedaba desbalanceado en trabajo real)
**Feature afectada**: FEAT-025 (reparto automático de solicitudes de presupuesto)

**Síntoma**: Los pedidos que llegan por el formulario web de la página entraban al reparto sin ninguna validación de contenido. El spam se asignaba a una vendedora real, le consumía el turno del round-robin, le disparaba mail + WhatsApp y le quedaba en "Mis solicitudes pendientes" del home hasta marcarlo a mano. Medido en producción: de las 4 últimas solicitudes, 2 eran spam (61 "yo"/`hjfhfjhcdh@gjhgjhv.com`, 63 "Rosserial_Gon" con promoción en ruso), más una tercera el 26/07 (link-building a `groshi.xyz`). Por cómo cayó el orden, Veronica se llevó los 2 spam y Valeria los 2 pedidos reales.

**Causa raíz**: Dos capas. (1) En el workflow n8n `PlXLIyyN2wyFYICD`, las dos ramas del `if(m)` del nodo `Parsear Formulario` hardcodean `es_presupuesto: true`: al venir con subject "Nuevo formulario web", el IF `Es Formulario Web` desvía el mail y **nunca pasa por el clasificador de IA**. (2) En `api_crear` (`solicitudes/views.py`), `asignar_siguiente_vendedor()` se llamaba antes de mirar el contenido, y ese helper avanza el puntero `ConfiguracionSolicitudes.ultimo_vendedor` de forma incondicional. Se arregló en Django y no solo en n8n porque `api_crear` es el único punto por el que pasan todas las solicitudes (formulario + rama IA + orígenes futuros) y es donde se consume el turno.

**Solución**: Módulo nuevo `solicitudes/spam.py` con `clasificar_spam()`, heurística por puntaje sin dependencias externas. Cinco señales de 1 punto: escritura no latina (cirílico/CJK/árabe...), teléfono no plausible para Argentina (normaliza prefijo 54, el 9 de móvil y el 0 de larga distancia; tiene que quedar en 10 dígitos), URL en el mensaje, parte local del email con patrón de evasión de Gmail (4+ puntos o punto pegado a la `@`), y ausencia de vocabulario de aberturas. **Umbral 2**: una sola señal no descarta, así que un pedido real con el teléfono mal tipeado sigue entrando. A propósito no se valida el dominio del email: hay clientes reales con typos (`albacvilas@yahoo.ccom.ar`). Si da spam, `api_crear` **no llama a `asignar_siguiente_vendedor()`** (el turno queda intacto), guarda la solicitud con estado nuevo `descartada` y el motivo en `notas`. Se agregó el flag `notificar` al payload de la API (false si es duplicada, descartada, o si no hay vendedores) y el IF `Es Nueva` de n8n pasó a evaluarlo en vez de `duplicada` — con la expresión retrocompatible `($json.notificar ?? !$json.duplicada)`, para que el orden de deploy backend/workflow no importe. El panel muestra badge gris "Descartada" con el motivo en el tooltip y permite reasignarla, que es el rescate manual de un falso positivo.

**Validación**: 19 tests nuevos (`solicitudes` 39 OK; suite de `solicitudes core usuarios presupuestos` 201 OK) usando los textos reales de producción. Los dos casos legítimos (Adriana con medidas de línea Modena, Alba Vilas con ventana corrediza) son la red de seguridad: si el clasificador los descartara, el fix sería peor que el bug. El caso 63 es spam sofisticado — abre con una pregunta en español que menciona "vidrios" y "ventanas" para pasar filtros de palabras clave y sigue en ruso; lo agarran las otras tres señales.

**Archivos modificados**: `akuna_calc/solicitudes/spam.py` (nuevo), `akuna_calc/solicitudes/models.py`, `akuna_calc/solicitudes/migrations/0002_solicitud_estado_descartada.py` (nueva), `akuna_calc/solicitudes/views.py`, `akuna_calc/solicitudes/templates/solicitudes/solicitud_list.html`, `akuna_calc/solicitudes/tests.py`, `docs/n8n/n8n-solicitudes-reparto.json`

**Estado en producción**: migración `solicitudes/0002` aplicada el 2026-07-31 18:26 (deployment `c81e10cc`) y workflow n8n republicado 18:28 (`activeVersionId` `41d13913`), verificado con credenciales, filtro `q` y `jsCode` intactos.

**Riesgo asumido**: falso positivo. No se pierde nada — la solicitud queda en el panel como "Descartada" con el motivo y se reasigna con un click. Ojo que en la rama de IA el clasificador no ve el mail original sino el resumen de 1-3 líneas que escribe GPT, así que ahí la superficie de error es la calidad de ese resumen.

### FIX-018 — El recargo de renovación por unidad no se aplicaba a productos terciarizados
**Fecha**: 2026-07-24
**Reportado por**: Usuario (presupuesto 559 en producción)
**Severidad**: Media (presupuestos de renovación con terciarizados quedaban cotizados de menos)
**Feature afectada**: FEAT-016 (productos terciarizados) + `presupuestos` (recargos por tipo de obra)

**Síntoma**: En un presupuesto con tipo de obra "Renovación", al agregar un ítem de producto terciarizado (precio final manual) el precio del ítem no sumaba el "Recargo renovación por unidad". Los ítems de aluminio y PVC del mismo presupuesto sí lo sumaban.
**Causa raíz**: En `_fields_item_desde_post` (`presupuestos/views.py`), la rama de terciarizados devolvía el precio manual tal cual, sin el bloque `if presupuesto.tipo_obra == 'renovacion'` que sí tienen las ramas de PVC y aluminio. Tampoco grababa `recargo_renovacion_unitario_aplicado` en `resultado_json`, así que el desglose de recargos del detalle/PDF lo ignoraba.
**Solución**: La rama terciarizado ahora separa `precio_unitario_base` (el valor ingresado) del recargo y persiste `precio_unitario = base + recargo` junto con `recargo_renovacion_unitario_aplicado`/`recargo_renovacion_total_aplicado` en `resultado_json`, igual que las otras ramas. Aplica tanto a agregar como a editar ítem (comparten el helper). Test de regresión nuevo: `test_agregar_item_terciarizado_en_renovacion_aplica_recargo`. Tests de `presupuestos`: 122 OK. Sin migración.
**Archivos modificados**: `akuna_calc/presupuestos/views.py`, `akuna_calc/presupuestos/tests.py`
**Nota para datos existentes**: los ítems terciarizados ya cargados (ej. presupuesto 559) no se corrigen solos; basta volver a guardar la "Configuración de obra" del presupuesto (llama a `actualizar_items_por_configuracion`, que reaplica el recargo sobre `precio_unitario_base`) o editar el ítem.

### FIX-017 — Formato de números argentino + IVA mal desglosado en el PDF de presupuestos
**Fecha**: 2026-07-21
**Reportado por**: Usuario
**Severidad**: Media (UX + un desglose de IVA que no cerraba en el PDF)
**Feature afectada**: Transversal (montos en varios módulos) + `presupuestos` (PDF)

**Síntoma**: Los montos se mostraban sin separadores (`$1459951,02` en vez de `$1.459.951,02`). Además, el PDF de presupuestos en pesos mostraba `Subtotal = solo ítems` e `IVA = 21% de solo los ítems` (ignorando el recargo/colocación), por lo que Subtotal + IVA ≠ Total.
**Causa raíz**: Los templates usaban `floatformat:2`, que con la localización es-AR pone coma decimal pero **no** separadores de miles. El PDF calculaba `pdf_iva = get_total_items() * 0.21` en vez de sobre el subtotal completo.
**Solución**: Se reemplazó `floatformat:2` por el filtro `formato_numero` (`core/templatetags/custom_filters.py`, estilo `1.234.567,89`) en los montos de los módulos activos: `presupuestos` (detalle/lista), `facturacion` (libro IVA), `gastos_diarios`, `configuracion` (y `contabilidad`, que está inactivo). Se agregó `{% load custom_filters %}` donde faltaba. **No se tocaron** los `floatformat` dentro de JavaScript de `comercial/reportes` (alimentan gráficos con `parseFloat` y se romperían con puntos de miles). El PDF pasó a `pdf_iva = get_iva_desglosado()` (21% de subtotal + colocación). Tests: presupuestos 118 OK + facturacion/gastos/configuracion 46 OK.
**Archivos modificados**: `akuna_calc/presupuestos/views.py`, `presupuestos/templates/presupuestos/{detalle,lista,pdf}.html`, `facturacion/templates/facturacion/libro_iva_ventas.html`, `gastos_diarios/templates/gastos_diarios/gasto_list.html`, `configuracion/templates/configuracion/general.html`, `contabilidad/templates/contabilidad/{balance_general,estado_resultados}.html`, `presupuestos/tests.py`

### FIX-016 — Fórmulas de Vidrio (y otros datos) se pierden en silencio en /pricing/config
**Fecha**: 2026-07-21
**Reportado por**: Usuario (via /loop de análisis)
**Severidad**: Alta (pérdida silenciosa de datos cargados)
**Feature afectada**: Módulo `pricing` — configuración de hojas, marcos y vidrios

**Síntoma**: En `/pricing/config/hojas/` se cargaban las "Fórmulas de Vidrio" (rebaje_ancho/rebaje_alto) y desaparecían al guardar, sin aviso ("las cargamos y se borran"). Solo en algunos registros.
**Causa raíz**: En el guardado normal de `hoja_edit`, las filas de vidrio cuyo `relacion_id` venía vacío (vidrio atado solo por la FK legacy `vidrios.Idhoja`, sin fila en `vidrio_hojas`) se persistían con `VidrioHoja.objects.filter(...).update(...)`, que sobre 0 filas **no crea nada** y no lanza error → la fórmula se perdía en silencio. Una auditoría adversarial encontró 9 puntos más de la misma clase (vaciados que no persistían por guards del tipo `if 'perfil_0' in POST`, `marco_edit` que perdía accesorios al borrar uno del medio por índices no contiguos, mensaje de éxito incondicional, `relacion_id` desincronizado, guardado parcial al renombrar código de vidrio, wipe de relaciones a hojas bloqueadas).
**Solución**: Helper `_guardar_formulas_vidrio_hoja` (usa `update_or_create` → crea la fila si falta; cubre `relacion_id` viejo). Marcadores de sección (`formulas_present`/`accesorios_present`/`relaciones_hojas_enviadas`, emitidos por JS recién cuando la sección cargó, para no borrar por una carrera de fetch) que permiten persistir un vaciado. `marco_form.html` renumera la tabla de accesorios en el submit. Mensaje de éxito condicional (`hubo_error`). `vidrio_edit` valida el código nuevo **antes** de `form.save()`; `_reemplazar_relaciones_vidrio_hoja(scope_hoja_ids=...)` preserva relaciones a hojas bloqueadas. Guard de submit en `hoja_form` (gateado por `cascadeReady` para no dar falso positivo durante el cascade). **Fuera de alcance (a pedido)**: el editor estructurado de fórmulas de Marco (regex que pisa fórmulas complejas con "Alto - 0") y la deprecación de la FK legacy `Vidrio.hoja_id`. Revisado por 2 agentes adversariales (se detectó y corrigió una regresión: el guard de marco daba falso positivo durante el cascade). Sin migración.
**Archivos modificados**: `akuna_calc/pricing/config_views.py`, `pricing/templates/pricing/config/{hoja_form,marco_form,vidrio_form}.html`, `pricing/tests.py`
**Pendiente**: la base de producción tiene 61 relaciones vidrio-hoja con rebaje NULL (datos ya perdidos antes del fix); el fix evita nuevas pérdidas pero no recupera las viejas.

### FIX-015 — Error 403 CSRF al guardar formularios que quedaron abiertos un rato
**Fecha**: 2026-07-06
**Reportado por**: Matias
**Severidad**: Media (bloquea el guardado y confunde al usuario, sin pérdida de datos del sistema)
**Feature afectada**: Transversal — sesiones/CSRF (`settings.py`); reportado en `/agenda/41/editar/`

**Síntoma**: Al guardar un formulario aparecía "Prohibido (403) — La verificación CSRF ha fallado. Solicitud abortada." En logs: `Forbidden (CSRF token from POST incorrect.)`.
**Causa raíz**: `SESSION_COOKIE_AGE = 3600` con expiración fija: la sesión vencía 1 hora después del login aunque el usuario siguiera activo. Al expirar (o al reloguear en otra pestaña, que rota el token CSRF), cualquier formulario ya abierto quedaba con token viejo y el POST fallaba con 403.
**Solución**: `SESSION_SAVE_EVERY_REQUEST = True` (la sesión se renueva con cada request, expira solo tras inactividad real) y `SESSION_COOKIE_AGE` de 1 h → 8 h (jornada laboral).
**Archivos modificados**: `akuna_calc/akuna_calc/settings.py`

### FIX-014 — No se puede cargar un producto: el select de Línea queda bloqueado/vacío para cualquier extrusora
**Fecha**: 2026-06-29
**Reportado por**: Romina (vía Matu)
**Severidad**: Alta (bloquea el alta de productos en producción)
**Feature afectada**: Módulo `pricing` — alta/edición de productos (`/pricing/config/productos/nuevo/`)

**Síntoma**: Al crear un producto, después de elegir la extrusora el desplegable de **Línea** quedaba bloqueado/vacío y no dejaba seleccionar — con **cualquier** extrusora (no solo "terciarizado"). Antes funcionaba.
**Causa raíz (real)**: Desde FEAT-011 (commit `e1dbb44`, 2026-05-17) `base.html` aplica **Select2** a todos los `<select>`. Select2 dispara el evento `change` mediante **jQuery `.trigger('change')`**, que **NO ejecuta los listeners registrados con `addEventListener('change')` nativo**. Los forms de config (`producto_form`, `marco_form`, `hoja_form`) bindeaban la cascada extrusora→línea(→producto→marco) justamente con `addEventListener('change')`, así que al elegir la extrusora **nunca corría `cargarLineas`** y la Línea quedaba vacía. Por eso "antes funcionaba" (antes de FEAT-011 la extrusora era un `<select>` nativo y el change nativo sí disparaba). Secundariamente, tras rellenar la Línea por JS había que **refrescar el widget de Select2** o no mostraba las opciones.
**Solución**: (1) Se bindean los `change` de la cascada con **jQuery (`$(el).on('change', ...)`)**, que capta tanto el change nativo como el de Select2; (2) se refresca Select2 tras rellenar cada select dependiente (`reinitAkunSelect2`/`refreshAkunSelect2`). Cambio solo de template/JS, sin tocar modelos ni vistas. Se aplicó a los tres forms de config porque compartían el mismo bug latente. El cotizador no está afectado (usa componentes React, no Select2).
**Archivos modificados**: `akuna_calc/pricing/templates/pricing/config/producto_form.html`, `marco_form.html`, `hoja_form.html`
**Nota**: Para productos **terciarizados**, la extrusora "terciarizado" debe tener al menos una **línea** para que aparezca en el select (y para que el producto se vea luego en el cotizador, que navega extrusora → línea → producto). Este fix desbloquea el alta con cualquier extrusora; si "terciarizado" no tiene línea, hay que crearle una (pendiente FEAT-016).

### FIX-013 — Lista de presupuestos: quitar orden por columnas, fijar orden por más nuevo y agregar columna de creación
**Fecha**: 2026-06-29
**Reportado por**: Usuario
**Severidad**: Baja (mejora de UX)
**Feature afectada**: Módulo `presupuestos` — listado `/presupuestos/`

**Síntoma**: Al tocar los títulos de las columnas la tabla se reordenaba (`?sort=...&dir=...`). El usuario quería un orden fijo (el presupuesto más nuevo arriba) y ver la fecha de creación de cada presupuesto.
**Causa raíz**: La vista `lista` implementaba ordenamiento dinámico por columna y el template renderizaba los headers como links con íconos de orden. No existía columna de fecha de creación.
**Solución**: Se quitó la lógica de `sort_fields`/`sort`/`dir` de la vista; ahora el queryset siempre ordena por `-created_at` (más nuevo arriba). Los headers pasaron a texto plano (sin links ni íconos). Se agregó la columna "Creacion" con `created_at|date:"d/m/Y"` entre Estado y Vencimiento (`colspan` del estado vacío 7 → 8). Tests: reemplazo de los tests de orden por columna por uno de orden por defecto + uno que verifica que parámetros de orden se ignoran sin romper.
**Archivos modificados**: `akuna_calc/presupuestos/views.py`, `akuna_calc/presupuestos/templates/presupuestos/lista.html`, `akuna_calc/presupuestos/tests.py`

### FIX-012 — Permitir editar el código (nombre) de un vidrio — RF-018
**Fecha**: 2026-06-27
**Reportado por**: Usuario (RF-018)
**Severidad**: Baja (mejora operativa)
**Feature afectada**: Módulo pricing / configuración de vidrios

**Síntoma**: No se podía cambiar el código con el que fue cargado un vidrio (el identificador que figura en la lista y la URL, ej. "dvh 1"); para estandarizar nombres había que eliminar el vidrio y volver a crearlo. La descripción y el precio ya eran editables; el código no.
**Causa raíz**: El código es la PK del modelo `Vidrio` (tabla legacy `managed=False`) y `VidrioEditForm` lo excluía a propósito. Renombrar una PK no se puede hacer con `obj.save()` (Django insertaría una fila nueva) y, además, las tablas que la referencian (`vidrio_hojas.vidrio_codigo` y `despiece_perfiles_vidrios.Idvidrio`) usan FK sin constraint en base, por lo que la base no cascadea el cambio.
**Solución**: Se agregó el helper `_renombrar_codigo_vidrio()` que, dentro de una transacción, actualiza por SQL crudo parametrizado las tres tablas (`vidrios`, `vidrio_hojas`, `despiece_perfiles_vidrios`). `vidrio_edit` ahora lee `codigo_nuevo` del POST, valida que el nuevo código no exista ya y ejecuta el rename. El template de edición incluye un input "Código" con aviso de que el cambio actualiza también las relaciones. Test que verifica el repunte de las tres tablas con los parámetros correctos.
**Archivos modificados**: `akuna_calc/pricing/config_views.py`, `akuna_calc/pricing/templates/pricing/config/vidrio_form.html`, `akuna_calc/pricing/tests.py`

### FIX-011 — Detalle de reporte de proveedores: quitar línea de fecha repetitiva — RF-016
**Fecha**: 2026-06-27
**Reportado por**: Usuario (RF-016)
**Severidad**: Baja (mejora UX)
**Feature afectada**: Módulo comercial / detalle del reporte de proveedores

**Síntoma**: En el detalle del reporte de proveedores, el listado de movimientos mostraba una fila separadora "Fecha: dd-mm-aaaa" antes de cada grupo de fecha, información redundante porque cada fila ya muestra la fecha en su propia columna (más las columnas Año y Mes).
**Causa raíz**: El template usaba un bloque `{% ifchanged movimiento.fecha %}` que insertaba una fila a todo el ancho con la fecha, duplicando el dato de la columna "Fecha".
**Solución**: Se eliminó el bloque separador `{% ifchanged %}` y se ajustó el subtítulo del asiento ("Cada fecha agrupa sus registros" ya no aplica). La fecha sigue visible en la columna de cada movimiento. Test que verifica la ausencia de la fila "Fecha:" y la presencia de la fecha por fila.
**Archivos modificados**: `akuna_calc/comercial/templates/comercial/reportes/reporte_proveedor_detalle.html`, `akuna_calc/comercial/tests.py`

### FIX-010 — Filtro por dirección del cliente en el listado de ventas — RF-013
**Fecha**: 2026-06-27
**Reportado por**: Usuario (RF-013)
**Severidad**: Baja (mejora operativa, no bug)
**Feature afectada**: Módulo comercial / listado de ventas

**Síntoma**: No se podía filtrar/buscar ventas por la dirección del cliente; el buscador general (`q`) solo cubría pedido, cliente y factura.
**Causa raíz**: `ventas_list` no contemplaba un filtro por `cliente.direccion` (sí tenía uno análogo para `razon_social`).
**Solución**: Se agregó el parámetro `direccion` a `ventas_list` con `filter(cliente__direccion__icontains=...)` y se sumó al contexto. En el template se agregó el input "Dirección" al panel de filtros, se incluyó en las condiciones de panel abierto/badge y se propagó a los 7 links de paginación y ordenamiento para que el filtro persista. Se mantienen intactos todos los filtros existentes.
**Archivos modificados**: `akuna_calc/comercial/views.py`, `akuna_calc/comercial/templates/comercial/ventas/list.html`, `akuna_calc/comercial/tests.py`

### FIX-009 — Reporte de proveedores oculta proveedores desactivados (sus pagos "no impactan") — RF-006
**Fecha**: 2026-06-27
**Reportado por**: Usuario (RF-006)
**Severidad**: Alta
**Feature afectada**: Módulo comercial / reporte de proveedores

**Síntoma**: Pagos/gastos cargados a un proveedor "no impactaban" en el reporte de proveedores: el proveedor y todos sus movimientos desaparecían del listado, y su detalle devolvía 404. Continuación del síntoma de [FIX-002], pero por una causa distinta.
**Causa raíz**: El cálculo de la cuenta corriente (`construir_cuenta_corriente_proveedor`) era correcto — verificado con tests existentes y un nuevo test de reproducción end-to-end (compra + seña + pago en pesos + pago en USD). El problema estaba en la **visibilidad**: `reportes_proveedores`, `reporte_proveedor_detalle`, `exportar_reporte_proveedores_excel` y el dropdown de `ReporteProveedorForm` filtraban por `activo=True`. Al desactivar un proveedor (que conserva sus compras/pagos), quedaba totalmente fuera del reporte aunque tuviera saldo.
**Solución**: Las cuatro consultas ahora incluyen proveedores inactivos **que conserven movimientos** (`annotate(Exists(Compra no eliminada)) + filter(Q(activo=True) | Q(tiene_movimientos=True))`), sin listar los inactivos vacíos. El detalle y la exportación dejan de exigir `activo=True` (siguen excluyendo `deleted_at`). El label "Cuenta activa" del detalle pasó a ser dinámico ("Cuenta inactiva" cuando corresponde). Se agregaron 4 tests de regresión.
**Archivos modificados**: `akuna_calc/comercial/views.py`, `akuna_calc/comercial/forms.py`, `akuna_calc/comercial/templates/comercial/reportes/reporte_proveedor_detalle.html`, `akuna_calc/comercial/tests.py`

### FIX-006 — Fórmulas de perfiles de hojas/marcos se corrompen o no persisten con autoguardado concurrente
**Fecha**: 2026-06-12
**Reportado por**: Usuario + Romina
**Severidad**: Alta
**Feature afectada**: Módulo pricing / configuración de hojas y marcos

**Síntoma**: En `/pricing/config/hojas/53/editar/` las fórmulas de perfiles aparecían "cambiadas todas y varias veces" (filas duplicadas/alteradas) y, en otros casos, un guardado parecía no persistir: el usuario editaba una fórmula, salía y al volver la veía igual que antes.
**Causa raíz**: El guardado de fórmulas/accesorios hacía borrar-todo + recrear fila por fila **sin transacción**, asignando el `id` a mano con `max_id + 1` por cada fila (tablas legacy `managed=False` sin PK autoincremental). Combinado con el autoguardado que dispara un POST en cada tecla (debounce 900ms) y con más de un usuario/pestaña editando, dos guardados solapados calculaban el mismo `max_id` y colisionaban en la PK: el que perdía la carrera fallaba a mitad de camino (delete ya ejecutado, creates incompletos) dejando filas perdidas, duplicadas o a medias. El mismo patrón existía en 8 lugares (hojas y marcos: fórmulas y accesorios, vía AJAX y submit normal).
**Solución**: Se creó el helper `_reemplazar_filas_despiece()` que ejecuta el borrar+recrear dentro de `transaction.atomic()`, serializa guardados concurrentes sobre la misma entidad con `select_for_update()` sobre el padre, calcula el `max_id` una sola vez usando `bulk_create`, y reintenta hasta 3 veces ante colisión de id con guardados de otras entidades. Se migraron los 8 puntos de guardado a este helper. En el frontend (`hoja_form.html` y `marco_form.html`) se agregó `ejecutarGuardadoSerializado()` para que nunca haya dos autosaves en vuelo a la vez (si llega uno mientras otro corre, se encola y se ejecuta al terminar).

**Extensión a todo el sistema** (mismo día): se aplicó el mismo patrón en todos los puntos restantes con guardados delete+recrear o ids manuales:
- `vidrio_edit` (relaciones vidrio↔hojas): atomic + lock sobre el vidrio + `bulk_create`.
- `plantillas/views_opcionales.py` (fórmulas, accesorios y relaciones de opcionales): atomic + `select_for_update()` sobre el opcional + `bulk_create` (accesorios y relaciones no tenían transacción).
- Altas de entidades legacy con id manual (`Extrusora`, `Linea`, `Producto`, `Marco`, `Hoja`, `Interior`, `Tratamiento`): nuevo helper `_guardar_nuevo_con_id()` con atomic + reintento ante colisión de id.
- Guard anti-solape `ejecutarGuardadoSerializado()` también en `vidrio_form.html` y `opcional_form.html`.

**Endurecimiento contra pérdida silenciosa de filas** (2026-06-12, tras reporte de fórmulas que "se pierden al día siguiente"): el guardado descartaba sin avisar las filas incompletas, lo que borraba fórmulas en dos escenarios reales: (a) el usuario borra temporalmente el contenido de un campo y el autosave dispara a los 900ms; (b) la fórmula referencia un perfil que quedó fuera del catálogo filtrado (bloqueado o de otro tipo) y el select renderiza vacío. Cambios:
- Backend (hojas y marcos, AJAX y POST normal): una fila *a medio completar* ahora **aborta el guardado completo sin tocar la base** y devuelve error indicando la fila (`Fila N incompleta... No se guardó nada`). Las filas totalmente vacías (recién agregadas) se ignoran como antes. `marco_formulas_guardar` además no validaba nada y creaba filas basura — ahora valida igual.
- Frontend (`hoja_form.html`, `marco_form.html`): si una fórmula referencia un perfil fuera del catálogo, el select lo conserva como opción "(fuera de catálogo)" en vez de quedar vacío — cubre también el caso en que el fetch del catálogo de perfiles falla en marcos.
- `opcional_form.html` ya estaba protegido: su backend rechaza filas incompletas con error 400 sin tocar datos.

**Archivos modificados**: `akuna_calc/pricing/config_views.py`, `akuna_calc/plantillas/views_opcionales.py`, `akuna_calc/pricing/templates/pricing/config/hoja_form.html`, `akuna_calc/pricing/templates/pricing/config/marco_form.html`, `akuna_calc/pricing/templates/pricing/config/vidrio_form.html`, `akuna_calc/plantillas/templates/plantillas/opcional_form.html`

### FIX-005 — Opcional mosquitero multiplica su precio al agregarse al presupuesto
**Fecha**: 2026-06-08
**Reportado por**: Usuario
**Severidad**: Alta
**Feature afectada**: FEAT-005 (presupuestos) / módulo pricing

**Síntoma**: Al calcular un ítem en vivo ("Calcular precio"), el opcional tipo mosquitero se calculaba bien (1 sola fórmula, ej. `1 x 0.9m2 x $41.999,99/m2 = $37.799,99`). Pero al **agregar el ítem al presupuesto**, el mismo mosquitero aparecía con muchas líneas repetidas (una por producto del catálogo) y el precio quedaba multiplicado (ej. $680.399,84 en vez de $37.799,99). Ocurría con cualquier tipo de mosquitero.
**Causa raíz**: El cálculo del mosquitero filtra las `FormulaOpcional` por el producto seleccionado (`formulas.filter(perfil=str(producto_id))` en `calculator.py`), pero solo si recibe `ProductoId` en las variables. El formulario de guardado (`detalle.html`) no incluía un input oculto `producto_id`, por lo que `agregar_item` armaba el `config` sin ese dato. Sin `producto_id`, el filtro se salteaba y se sumaban **todas** las fórmulas del opcional (una por cada producto). El cálculo en vivo no tenía el bug porque su endpoint API sí envía `producto_id`.
**Solución**: Se agregó el input oculto `producto_id` al formulario de guardado, se vuelca `config.producto_id` al enviarlo, y `agregar_item` ahora lo lee dentro del `config` que pasa a `calcular_precio`. Los ítems ya guardados con el cálculo erróneo deben borrarse y volver a agregarse para recalcularse.
**Archivos modificados**: `akuna_calc/presupuestos/templates/presupuestos/detalle.html`, `akuna_calc/presupuestos/views.py`

### FIX-004 — Deploy web desacoplado de migraciones para evitar caídas por healthcheck
**Fecha**: 2026-05-20
**Reportado por**: Usuario
**Severidad**: Alta
**Feature afectada**: Deploy Railway / módulo core

**Síntoma**: El servicio `web` podía quedar fuera de línea en Railway cuando el arranque ejecutaba migraciones o creación de superusuario antes de exponer Gunicorn, o cuando esperaba MySQL indefinidamente, lo que hacía fallar el healthcheck y dejaba el dominio público en fallback.
**Causa raíz**: El contenedor ataba el ciclo de vida del proceso web a tareas administrativas dependientes de MySQL y además bloqueaba el arranque con un wait loop sin límite. Si la base demoraba en responder o las migraciones tardaban demasiado, Railway mataba el deploy por healthcheck aunque la app en sí estuviera correcta.
**Solución**: Se hizo opcional la ejecución de migraciones y la creación de superusuario al arranque mediante variables de entorno, y se agregó un timeout configurable para la espera de MySQL. En producción Railway el servicio puede iniciar rápido y las tareas administrativas pasan a correrse de forma controlada, sin tocar la base de datos ni bloquear el healthcheck.
**Archivos modificados**: `entrypoint.sh`, `.env.example`

### FIX-003 — Reporte de cobranzas: total USD faltante en resumen
**Fecha**: 2026-05-17
**Reportado por**: Usuario
**Severidad**: Media
**Feature afectada**: Módulo comercial / reporte de cobranzas

**Síntoma**: Al filtrar el reporte de cobranzas por moneda USD, el listado mostraba correctamente los movimientos en dólares y el total convertido en pesos, pero el resumen superior no mostraba el total agregado en USD.
**Causa raíz**: La vista `reportes_cobranzas` contaba movimientos con `monto_usd` y los listaba en el detalle, pero no agregaba un `total_usd` en `reporte_data['cobranzas']`. El template solo disponía del total en ARS.
**Solución**: Se agregó la suma de `monto_usd` en la vista, se mostró el total USD en los bloques “Total Cobranza (ARS)” y “Total en pesos”, y se ampliaron los tests del reporte para cubrir el agregado general y el filtro solo USD.
**Archivos modificados**: `akuna_calc/comercial/views.py`, `akuna_calc/comercial/templates/comercial/reportes/reportes_cobranzas.html`, `akuna_calc/comercial/tests.py`

### FIX-002 — Reporte de proveedores desincronizado con pagos cargados
**Fecha**: 2026-05-16
**Reportado por**: Usuario
**Severidad**: Alta
**Feature afectada**: Módulo comercial / reporte de proveedores

**Síntoma**: Había pagos de compras cargados que no impactaban correctamente en el reporte de proveedores, generando saldos, totales y movimientos inconsistentes entre la compra y la cuenta corriente mostrada.
**Causa raíz**: El saldo de `Compra` se recalculaba usando la relación `pagos_compra` sobre instancias que podían venir cacheadas por `prefetch_related`, y el reporte de proveedores reconstruía los pagos apoyándose en esa misma relación. Eso abría una ventana de desincronización cuando cambiaban los pagos asociados.
**Solución**: Se cambió el recálculo de saldo para consultar el total de pagos con `aggregate(Sum('monto'))` directamente en base de datos y se actualizó la cuenta corriente del proveedor para obtener los pagos con una consulta dedicada a `PagoCompra`. Además, se agregaron regresiones para edición, eliminación de pagos y recálculo con cache prefetched.
**Archivos modificados**: `akuna_calc/comercial/models.py`, `akuna_calc/comercial/views.py`, `akuna_calc/comercial/tests.py`

### FIX-001 — Formulario de usuarios: ocultar permisos para Admin y reducir scroll con solapas
**Fecha**: 2026-05-09
**Reportado por**: Usuario
**Severidad**: Media
**Feature afectada**: FEAT-009

**Síntoma**: Al elegir un rol con acceso total como `Admin`, la pantalla seguía mostrando el bloque "Permisos por módulo" aunque no aplicara. Además, la lista completa de módulos y opciones hacía el formulario demasiado largo y obligaba a scrollear de más.
**Causa raíz**: El template no conocía si el rol seleccionado tenía `acceso_total`, por lo que siempre renderizaba la sección de permisos. También todos los grupos se apilaban en una sola vista sin paginación ni navegación por secciones.
**Solución**: Se agregó al formulario un estado explícito para detectar roles con acceso total y se usó en la UI para ocultar la configuración manual cuando corresponde. La grilla de permisos se reorganizó en solapas por módulo para mostrar un solo grupo a la vez y reducir la altura total de la página.
**Archivos modificados**: `akuna_calc/usuarios/forms.py`, `akuna_calc/usuarios/templates/usuarios/user_form.html`, `akuna_calc/usuarios/tests.py`

---

### FIX-008 — Eliminar autosave en pricing/config (reemplazar por guardado manual)
**Fecha**: 2026-06-16
**Severidad**: Alta
**Feature afectada**: Módulo pricing/config

**Síntoma**: Las fórmulas de vidrio (rebaje_alto / rebaje_ancho) en `/pricing/config/hojas/` aparecían con valores NULL en la BD aunque en el frontend se mostraban datos. El autosave se disparaba ante cualquier `input`/`change` con debounce 900ms, causando que campos no terminados de tipear (o no confirmados) sobreescribieran la BD.
**Causa raíz**: El autosave AJAX en `hoja_form.html`, `marco_form.html` y `vidrio_form.html` se activaba por eventos del DOM incluyendo el simple foco en un campo. Los campos vacíos (placeholder) eran enviados como strings vacíos, pisando valores existentes con NULL.
**Solución**: Se eliminó completamente el autosave (timers, event listeners, funciones AJAX guardar*) de los 3 templates. El botón "Guardar" existente ya procesaba fórmulas y accesorios. Se agregó procesamiento de fórmulas de vidrio al POST normal de `hoja_edit`, accesorios al POST normal de `marco_edit`, y relaciones de hojas al POST normal de `vidrio_edit`. La sección de hojas en `vidrio_form.html` se movió dentro del `<form>` principal.
**Archivos modificados**:
- `akuna_calc/pricing/templates/pricing/config/hoja_form.html`
- `akuna_calc/pricing/templates/pricing/config/marco_form.html`
- `akuna_calc/pricing/templates/pricing/config/vidrio_form.html`
- `akuna_calc/pricing/config_views.py`
