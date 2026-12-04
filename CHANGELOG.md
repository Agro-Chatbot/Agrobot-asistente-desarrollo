# Changelog — chatbot

Registro legible de cambios significativos del proyecto. Sigue el estilo
[Keep a Changelog](https://keepachangelog.com), agrupado por fecha (sin versionado
semántico). Ver `.claude/rules/changelog-rule.md` para la convención de mantenimiento.

## [Sin publicar]

### Changed
- `requirements.txt` instala el paquete con los extras `proveedores` y `observabilidad` (`-e .[proveedores,observabilidad]`), que el `.env.example` ya usa (Gemini + MLflow); el Setup del README queda en un solo `pip install -r requirements.txt` y pasa antes de Cómo empezar.

### Changed
- Datasets reales **anonimizados** (nombres de campo ficticios) incluidos en el repo: `data/tasas_crecimiento_tapalqueii.csv` y `data/Campo_precipitaciones_2018-2026.csv`; `.gitignore` ya no excluye `data/*.csv`/`*.xlsx`, `.env.example` apunta `CSV_PATH`/`PRECIP_CSV_PATH` a esos archivos con rutas relativas y la sección Datos del README los documenta.

### Changed
- `.env.example` viene con `LLM_PROVIDER=gemini`, `CSV_PATH`/`PRECIP_CSV_PATH` vacíos y `MLFLOW_TRACKING_URI=http://localhost:5001`. `config.py`: si `CSV_PATH` o `PRECIP_CSV_PATH` están presentes pero vacíos, se usa el default (`data/sample.csv`, `data/Campo_precipitaciones_2018-2026.csv`); antes la ruta resolvía a la raíz del proyecto y la carga fallaba (`tests/test_config.py`).
- README de la solución reescrito con la estructura del fork `danielkolod/AgroBot-Hank`: secciones Cómo empezar, Elegir el LLM (tabla de proveedores), Precipitaciones y Observabilidad con MLflow (`mlflow ui --port 5001`); estructura del código con `service.py` y `llm_openai.py`; se quitó la referencia a `docs/arquitectura_sistema.md`, que no existe en la publicación (S-242).

### Added
- Tickets HANK-TECH-219 a 222 surgidos de comparar la solución con el fork `danielkolod/AgroBot-Hank` (S-242): benchmark con referencia SQL y veredictos (219), tabla `campos` en el warehouse (220, bloqueado por falta del archivo), barreras del agente en modo SQL (221) y mensajes propios para errores del proveedor LLM (222).
- `docs/presentacion_final/AgroBot - presentacion final.pptx`: deck de 12 slides para 10 minutos (con notas del orador y slide final de preguntas), con el formato y la paleta de la presentación del grupo; se regenera con `build_pptx_final.js` (pptxgenjs).
- `docs/presentacion_final/AgroBot - presentacion final.md`: documento de presentación final en 7 secciones (problema y datos, sistema agéntico, diseño, desarrollo, observabilidad y economía, evaluación con agrónomo sobre `comparacion.xlsx`, límites y próximos pasos), basado en `AgroBot - doc presentacion final.docx`.
- Evaluación integral de AgroBot-Hank al 30-nov (`docs/evaluacion-agrobot-hank/`), S-238. Incluye un deck de 17 slides (`evaluacion-agrobot-hank.pptx`, se regenera con `build_pptx.py` + `charts.py`), un guion slide por slide (`presentacion.md`) y un desarrollo extendido (`evaluacion-extendida.md`). Cubre problema, diseño, evolución, progreso, observabilidad, costo por ticket, límites y contraste con IAA. La tabla `costos_por_ticket.csv` tiene 218 filas y suma USD 253,48 y 463 M tokens tomados de `modelUsage`.
- Observabilidad con proveedores no Anthropic: con `MLFLOW_TRACKING_URI` y `LLM_PROVIDER` distinto de `anthropic` (Gemini, Groq, OpenRouter, `openai_compat`), `llm.py` activa `mlflow.openai.autolog()` y las llamadas quedan trazadas en MLflow; con Anthropic sigue `mlflow.anthropic.autolog()` (HANK-ADR-048, HANK-ADR-049). Aplicado también a mano en el clon `AgroBot-Hank_solution`, sin export.

### Changed
- `CLAUDE.md` migrado y perfilado (506 → 129 líneas): el bloque genérico (routing, sesiones, tickets, ADR) pasa a `.claude/rules/toolkit-rule.md` (`init.py --update-agents --migrate-claude-md`, COORD-ADR-045); `## Overrides del toolkit` conserva el routing propio (jurado, auditoría, `run-docs.sh`, EDA) y marca los agentes que no aplican; se corrigen entidades (`charts/` con `soporte_animal`, `prompt/`), stack (duckdb, openpyxl, extras, comandos) y publicación (sin `.git` propio, remote `org` no configurado en Windows); se suman Estado actual y Referencias. `README.md` apunta el routing a `toolkit-rule.md`; HANK-TECH-180 queda solo con las docs autogeneradas.

### Added
- Backlog: HANK-TECH-218 (P2) captura los hallazgos no bloqueantes de la revisión de HANK-TECH-070: un `dedup_by` que no identifica al lote elude la guarda de suma de superficie, y el aviso de rotación puede ser falso (lotes homónimos, `top_n`).
- Backlog: HANK-TECH-217 (P3) captura los hallazgos no bloqueantes de la revisión de HANK-TECH-216: las guardas SQL no detectan columnas calificadas y el regex del denominador tiene backtracking exponencial.
- Plan `HANK-PLAN-007` para la semántica de agregación de superficie (`/construir`): HANK-TECH-070 reescrito (`dedup_by` como lista, paths del paquete `charts/`, criterio corregido a 30.271,32 ha por `Campo`+`Lote`) y nuevo HANK-TECH-216 (guarda SQL contra `SUM("Superficie ha")`); HANK-ADR-052 Semántica de agregación de atributos de entidad.
- Proveedores de LLM intercambiables: `LLM_PROVIDER` en `.env` (`anthropic` por defecto; `gemini`, `groq`, `openrouter`, `openai_compat`) con un adaptador `OpenAICompatClient` (`src/chatbot/llm_openai.py`) que imita `client.messages.create` incluido tool use; extra `proveedores` (`openai`) en `pyproject.toml`; sin `LLM_PROVIDER` no cambia nada y MLflow solo traza Anthropic — HANK-TECH-213, HANK-ADR-049.
- Plan `HANK-PLAN-006` y tickets `HANK-TECH-211..215` para incorporar los aportes restantes del fork `danielkolod/AgroBot-Hank` (`service.py`, estilo de gráficos, proveedores LLM, lectura robusta CSV/XLSX + prompt SQL, UI nueva) (`/construir`); HANK-ADR-049 Proveedores de LLM intercambiables (supersede HANK-ADR-004); HANK-ADR-050 Capa `service.py` entre la UI y la lógica de IA.
- Observabilidad opcional con MLflow: con `MLFLOW_TRACKING_URI` en `.env` (y `mlflow ui` corriendo) cada llamada al LLM queda trazada (prompt, tools, respuesta, tokens, latencia) en el experimento `Trace_AgroBot` vía `mlflow.anthropic.autolog()`; sin la variable no cambia nada. Extra `observabilidad` en `pyproject.toml` — HANK-TECH-210, HANK-ADR-048.
- `docs/arquitectura_modo_sql.md`: arquitectura del modo SQL escrita a mano (flujo, piezas, qué ve el LLM, límites); `CLAUDE.md` suma la entidad Almacén SQL y apunta a ese doc.
- Backlog: HANK-TECH-207 suma la validación manual del modo SQL (HANK-TECH-059/208/209), diferida por el usuario al cerrar el paso 4 de `/construir`.
- El agente usa `consultar_sql` como complemento de las tools de gráfico cuando recibe un almacén (`answer(..., warehouse=)`, `answer_trace(..., warehouse=)`): loop de hasta 8 pasos, resultado CSV al modelo, gráficos sobre el resultado del SQL, barrera contra sumar `Kg MS ha/día` y último paso forzado a texto; `app.py` cachea el `Warehouse`. Sin almacén el comportamiento no cambia — HANK-TECH-209.
- Sección `## Consultas SQL (consultar_sql)` en el system prompt (`src/chatbot/prompt/sql.py`), activa con `system_prompt(schema, sql=True)`: cuándo usar SQL vs tool directa, tablas `tasas`/`precipitaciones`, reglas de cálculo (no sumar la tasa, lluvia con `SUM`, raciones kg MS/8, cruce por `Campo`+`Anio`+`MesNum`); `clima.py` ajusta el párrafo de cruce lluvia/tasa para ambos modos — HANK-TECH-208.
- `src/chatbot/warehouse.py`: almacén DuckDB en memoria con `tasas` y `precipitaciones` (más `MesNum`), que ejecuta un único `SELECT` con acceso externo bloqueado, timeout de 15 s y tope de 20.000 filas; nueva dependencia `duckdb`. Aún no lo usa el agente — HANK-TECH-059.
- Plan `HANK-PLAN-005` y tickets `HANK-TECH-059` (reescrito), `HANK-TECH-208` y `HANK-TECH-209` para el modo SQL solo SELECT, portado del fork `danielkolod/AgroBot-Hank` como complemento de las tools (`/construir`); HANK-ADR-047: el LLM puede escribir SQL, solo SELECT, sobre un DuckDB aislado (supersede HANK-ADR-002).
- Backlog: HANK-TECH-207 (validación manual del multi-turno en el chat, P1), pendiente al cerrar `/construir` de S-196.
- El chat Streamlit (`app.py`) pasa el historial de la sesión al agente y guarda la tool usada en cada turno, así las preguntas de seguimiento tienen contexto; `CLAUDE.md` actualiza el alcance (multi-turno en sesión, sin persistencia entre sesiones) — HANK-TECH-206.
- Sección `## Preguntas de seguimiento` en el system prompt (`src/chatbot/prompt/conversacion.py`): el agente usa los turnos previos y la línea `[Gráfico generado: ...]` para resolver referencias ("y en 2023", "ahora por lote"), sin arrastrar filtros en preguntas nuevas, pidiendo aclaración si es ambigua y obteniendo los datos siempre de una tool call nueva — HANK-TECH-205.
- Plan `HANK-PLAN-004` y tickets `HANK-TECH-204..206` para que el chat mantenga el contexto de los turnos previos de la sesión (multi-turno, `/construir`, S-196); HANK-ADR-046 Multi-turno básico en el chat: historial de sesión como texto + tool usada, ventana de 5 turnos.
- Guion de 1 hora para exponer cómo se usa y cómo funciona AgroBot-Hank (`docs/presentacion-agrobot-hank/explicacion-uso-chatbot.md`): agenda cronometrada, demo en vivo con checklist de datos, recorrido de una pregunta, resultados de auditoría, límites, preguntas probables y plan de ensayo — S-96.

### Fixed
- Los gráficos ya no inflan la superficie (HANK-TECH-070, HANK-ADR-052): `bar_chart`, `line_chart` y `pie_chart` aceptan `dedup_by` (una fila por lote antes de agregar), rechazan `agg="sum"` sobre `Superficie ha` sin `dedup_by` cuando hay filas repetidas por lote y advierten cuando la rotación de recursos hace que el total supere la superficie física.
- El modo SQL rechaza `SUM("Superficie ha")` fila a fila (también con `DISTINCT`), que inflaba la superficie al repetirla por medición, y le indica al modelo cómo contar cada lote una sola vez; se permite como denominador de la media ponderada (tras `/`, también envuelto en paréntesis, `NULLIF`, `ROUND` o `COALESCE`), y el mensaje aclara que ese denominador no se reemplaza por la superficie deduplicada. La regla del prompt pasa a `MAX` por `Campo`+`Lote` y advierte la rotación al desglosar por `Recurso` — HANK-TECH-216, HANK-ADR-052.
- `scripts/export_agrobot.py` borraba del clon publicado los archivos con tildes o ñ (p.ej. la ADR-006): comparaba los nombres del manifest (NFC) contra los que devuelve macOS (NFD); ahora normaliza a NFC antes de decidir qué borrar.

### Changed
- UI nueva "AgroBot" del fork: portada con marca y foto con degradé (`static/fondo.*` opcional, ver `static/LEEME.md`), caja de preguntas blanca, accesos rápidos 2x2, preguntas frecuentes en popover, avatares, cabecera compacta, caja fija durante la conversación y expander "Sobre los datos" con el aviso de IA; tema oscuro verde en `.streamlit/config.toml` (`enableStaticServing`); reemplaza el estilo minimalista de HANK-ADR-022 — HANK-TECH-215.
- Estilo de los gráficos del fork: paleta de verdes con maíz para destacar (línea de referencia), fondo crema, valores sobre las barras, `pie_chart` como dona, ejes suaves, leyendas largas debajo, marcas X legibles en líneas, ortografía al mostrar (Anio -> Año, Estacion -> Estación, Maiz -> Maíz) y ejes "Promedio de X" en vez de `mean(X)`; los `summary` no cambian — HANK-TECH-212, HANK-ADR-051 (supersede parcialmente HANK-ADR-022).
- Lectura robusta de datos: `data.py` suma `decode_robust`, `read_csv_robust` y `read_table_file` (CSV con codificación mixta UTF-8/cp1252, BOM, y Excel `.xlsx/.xlsm/.xls` con hoja `datos` o la primera con contenido; `CSV_PATH` puede ser Excel); `openpyxl>=3.1` en dependencias. El prompt SQL suma tres reglas del fork: verificar con `ILIKE` y sugerir hasta 3 parecidos, listar valores tal cual y filtrar siempre por `Campo` ante lotes repetidos — HANK-TECH-214.
- Nueva capa `src/chatbot/service.py` (`load_dataset()`, `ask()` -> `Reply(kind, text, image_png)`): `app.py` ya no importa `agent`, `charts` ni `matplotlib`, solo dibuja; el `Dataset` (con su almacén) se cachea con `st.cache_resource`. El historial que recibe `answer` no cambia — HANK-TECH-211, HANK-ADR-050.
- Export de AgroBot-Hank: el `MANIFEST` de `scripts/export_agrobot.py` suma `tests/test_agent_sql.py`, `tests/test_warehouse.py` y HANK-ADR-047, y el README del overlay describe `consultar_sql` (solo SELECT). Modo SQL publicado en `cfe89c2` (`origin` y `org`).
- `agent.answer` acepta `history` (últimos 5 turnos como texto, con la línea `[Gráfico generado: ...]`) y devuelve `(fig, text, tool_call)`; `app.py` se adapta en HANK-TECH-206 (HANK-TECH-204).
- Export de AgroBot-Hank (`scripts/export_agrobot.py`): el `MANIFEST` suma `tests/test_agent_dataset.py`, `tests/test_data_precipitaciones.py` y `tests/test_registry_dataset.py`; el overlay `export/AgroBot-Hank/.gitignore` incorpora las exclusiones de estado local (`history/`, `.locks/`, `*.egg-info/`, backups) que el export pisaba. Publicado el sync en `LichiReinoso/AgroBot-Hank` y en el nuevo `Agro-Chatbot/AgroBot-Hank` (privado, remote `org` del clon) — S-181.
- `run_pregunta.py` informa por stderr los datasets cargados con sus filas (antes nombraba solo el CSV de tasas); `FLUJO.md` aclara que cada pregunta carga ambos datasets al inicio de su proceso.

### Added
- Backlog: HANK-TECH-202 (lluvia agregada con `mean` presentada como total anual, P2) y HANK-TECH-203 (explicación que afirma datos sin tool call, P2), detectados en la ronda 03 (HANK-TECH-201).
- HANK-TECH-201: ronda 03 respondida (corrida simulada `20261103-204736`, 40 preguntas: 34 `ok`, 6 `no_tool`, contra 27/13 en la ronda 02): `03-preguntas/03-respuestas.md`, `03-respuestas.docx` con 34 gráficos, `03-comparacion_vs_02.md` y 40 auditorías nuevas en `auditoria.json` (1 aprueba, 29 con reservas, 9 rechaza, 1 error); hallazgos anexados a `03-preregistro.md`.
- HANK-TECH-199: pre-registro de la ronda 03 `docs/preguntas/03-preguntas/03-preregistro.md` (append-only, escrito antes de correr): expectativa de P01..P40 sobre el sistema con dos datasets (tool/`dataset`, salvedades y cambio esperado vs ronda 02: 9 `no_tool`→`ok` por lluvia, 27 `ok` iguales, 4 `no_tool` que siguen) y tabla resumen.
- HANK-TECH-198: ronda `03` en `preguntas_io.ROUNDS` (solo `literal`, `docs/preguntas/03-preguntas/03-preguntas.md` con las 40 preguntas de la ronda 02 sin alterar el texto) aceptada por `run_pregunta`, `build_respuestas`, `graficos_respuestas` e `importar_fragmentos_ronda`; cada ronda lleva `titulo` y `build_respuestas.py` lo usa en el header y parametriza el comando "Regenerar" con `--ronda` (salida de 01 y 02 sin cambios).
- HANK-TECH-200: `scripts/comparar_rondas.py --base 02 --nueva 03` compara dos rondas pregunta por pregunta (status, tool, dataset, totales por categoría, P en una sola ronda) en un Markdown, sin API; `FLUJO.md` documenta la ronda 03, `simular_pregunta.py` como alternativa sin crédito y el paso de comparación.
- Plan `HANK-PLAN-003` y tickets `HANK-TECH-198..201` para la ronda 03 de preguntas (`03-preguntas`, las 40 de la ronda 02 sobre tasas + precipitaciones, modo simulado) (`/construir`); HANK-ADR-045 ronda 03 como re-corrida simulada comparable con la ronda 02.
- HANK-TECH-193: las tools de graficado (`bar_chart`, `line_chart`, `scatter_plot`, `histogram`, `pie_chart`) aceptan el parámetro `dataset` (`tasas` por defecto o `precipitaciones`); `run_tool` acepta un dict de datasets y `soporte_animal` solo opera sobre tasas.
- HANK-TECH-192: `data.load_precipitaciones` y `data.load_datasets` cargan `data/Campo_precipitaciones_2018-2026.csv` (env `PRECIP_CSV_PATH`) como segundo dataset normalizado (`Fecha, Campo, Precipitación mm, Anio, Estacion, Mes`) con schema combinado; sin el CSV se usa solo `tasas` con aviso por stderr.
- Plan `HANK-PLAN-002` y tickets `HANK-TECH-192..197` para agregar el dataset de precipitaciones `Campo_precipitaciones_2018-2026.csv` (`/construir`); HANK-ADR-044 precipitaciones como segundo dataset con parámetro `dataset` en las tools (supersede HANK-ADR-033).
- Backlog: HANK-TECH-189 (tests de auditoría con IDs sin prefijo, P2), HANK-TECH-190 (normalizadas de ronda 2 obsoletas en el golden set, P3) y HANK-TECH-191 (corrida espuria `{S}` en auditoria.json, P3), detectados en HANK-TECH-187.
- HANK-TECH-187: ronda 3 respondida (corrida simulada `20261029-100710`, 40 preguntas: 27 `ok`, 13 `no_tool`) — `02-preguntas/02-respuestas.md`, `02-respuestas.docx` con 27 gráficos, golden set con 84 preguntas (M069-M084 nuevas) y 40 auditorías nuevas en `auditoria.json` (1 aprueba, 30 con reservas, 9 rechaza); `AUDITORIA.md`/`FALTANTES.md` regenerados y hallazgos anexados a `02-preregistro.md`.
- `scripts/simular_pregunta.py` (mismos flags que `run_pregunta.py`): corre una pregunta contra el loop real de `answer_trace` con las llamadas al modelo atendidas por un `claude -p` aislado (suscripción, sin crédito de API; `ClaudeCLIClient`, HANK-ADR-043). El fragmento lleva `modo: simulado_claude_p`; `importar_fragmentos_ronda.py` lo propaga y `02-respuestas.md` / `.docx` lo avisan en el header (HANK-TECH-188)
- HANK-TECH-188 (`pending`) y HANK-ADR-043: camino alternativo para responder preguntas sin crédito de API, simulando la solución con `claude -p` (suscripción) inyectado en `answer_trace`; registra las limitaciones (prefijo del harness, fecha del día en el contexto, tools por texto). HANK-TECH-187 pasa a depender de HANK-TECH-188.
- `docs/preguntas/FLUJO.md` y `docs/diagrams/flujo_preguntas.mmd`: documentan el flujo preguntas → respuestas → gráficos/.docx → auditoría (comandos, fuente de verdad vs derivado, costo por etapa, dedup P→M) (HANK-TECH-186)
- Estructura `docs/preguntas/02-preguntas/` para la ronda 3 (solo variante literal): `02-preguntas_fuente.txt` (texto crudo del docx), `02-preguntas.md` (40 preguntas P01..P40 en 9 categorías, P01..P24 idénticas a `01-preguntas`, tabla de correspondencia con el docx y cobertura contra `data/tasas_crecimiento_tapalqueii.csv`) y `02-preregistro.md` (expectativa por pregunta escrita antes de correr, append-only, fecha de referencia 2026-08-21) (HANK-TECH-182)
- Ronda 3 en el golden set: `preguntas_modelo.py` suma la fuente `02-preguntas/02-preguntas.md` (omite las preguntas con `hash_texto` ya presente en ronda 1/2, que reusan su M; reporta cuántas) y el nuevo `scripts/importar_fragmentos_ronda.py --ronda 02 --corrida <stamp> [--dry-run]` importa los fragmentos Pxx a `modelo/_fragmentos/<corrida>/<Mxxx>.json` sin llamar a la API, listos para la auditoría (HANK-TECH-184)

### Changed
- HANK-TECH-195: `app.py` y los scripts de corrida (`run_pregunta.py`, `run_modelo.py`, `demo_preguntas.py`, `graficos_respuestas.py`) cargan ambos datasets con `load_datasets()`; el caption de la app lista las filas por dataset y `csv_rows` sigue siendo la cantidad de filas de tasas.
- System prompt para dos datasets: `base.py` describe `tasas` y `precipitaciones` y el parámetro `dataset`; `clima.py` reemplaza la regla "no hay lluvia" (HANK-ADR-033) por la lluvia en `precipitaciones` (`agg="sum"` para mm, 2026 parcial hasta 2026-08-26, sin causalidad lluvia→tasa), manteniendo temperatura ausente sin tool call ni proxy (HANK-TECH-194, HANK-ADR-044)
- Dataset: `data/tasas_crecimiento_tapalqueii.xlsx` (hoja `datos`, 176.121 filas, 6 columnas, sin `CREA`) se convierte a `data/tasas_crecimiento_tapalqueii.csv` con el nuevo `scripts/xlsx_a_csv.py` (stdlib, sin openpyxl); `CSV_PATH`, el test de filtros y el EDA ad hoc apuntan al CSV nuevo (HANK-TECH-181)
- `run_pregunta.py` y `build_respuestas.py`: nuevo `--ronda {01,02}` (default `01`, salidas sin cambios) con tabla de rondas en `preguntas_io.ROUNDS`; la ronda 02 usa solo la variante `literal` (HANK-ADR-042) y genera `02-respuestas.md` con header de tercera ronda; `build_respuestas.py` suma `--fragmentos-dir` (HANK-TECH-183)
- Versionado: el proyecto pasa al monorepo `~/Asistente` (lista blanca del `.gitignore` raíz) y deja su `.git` propio (backup en `~/Asistente-backups/`); `GITHUB_ENABLED=false` en `.claude/settings.json` y `toolkit-manifest.json`, así `run-ticket.sh` ya no crea ramas `ticket/*` ni commitea. Export de la solución sin cambios (HANK-ADR-040).
- `export_agrobot.py`: el default de `--dest` pasa a `../AgroBot-Hank_solution` (clon renombrado desde `../AgroBot-Hank`, HANK-TECH-103); `CLAUDE.md` y los tickets abiertos HANK-TECH-178/179 apuntan a la nueva carpeta. El overlay `export/AgroBot-Hank/` y el repo GitHub no cambian.- HANK-TECH-099: la carpeta del proyecto pasó de `2026Q3_Chatbot` a `Chatbot-Hank_agro` (`PROJECT_ROOT` en `.claude/settings.json` y `toolkit-manifest.json`, `CLAUDE.md`, agente `architect`, README); `.venv` recreada con Python 3.11 y worktree de agente reparado con `git worktree repair`.

### Added
- `scripts/graficos_respuestas.py --ronda 02 [--solo-png] [--csv] [--out-dir]`: regenera los gráficos (`_graficos/Pxx.png`) re-ejecutando la última tool call exitosa de cada fragmento con `run_tool` (sin API) y arma `02-respuestas.docx` por categoría vía markdown intermedio + pandoc; sin pandoc deja el md y sale con exit 2 (HANK-TECH-185)
- Plan `HANK-PLAN-001` y tickets `HANK-TECH-181..187` para la ronda 3 de preguntas sobre `tasas_crecimiento_tapalqueii` (respuestas, docx con gráficos y auditoría) (`/construir`); HANK-ADR-041 dataset `tasas_crecimiento_tapalqueii` reemplaza a `tapalqueii.csv`; HANK-ADR-042 ronda 3 literal con corrida única auditada.
- S-40: material de presentación del sistema en `docs/presentacion-agrobot-hank/` —
  `construccion-agrobot-hank.md` (narrativa paso a paso de cómo se construyó AgroBot-Hank, con la
  distinción asistente/solución, evidencia de CLAUDE.md/ADRs/sistema de tickets, y la tabla de los
  180 tickets agrupados por fase) y `agrobot-hank.pptx` (15 slides, generada con
  `build_pptx.py` vía python-pptx). Incluye un EDA de costo sobre los tickets en
  `docs/eda/tickets_agrobot_hank/` (`build_dataset.py` une `tickets.json` + `history/TECH-*.json`;
  `eda_tickets.py` + `EDA.md` + 5 charts PNG): costo total USD 233.89 en 130 runs, con
  Evaluación/Golden set concentrando el 40,7%.
- Backlog: HANK-TECH-168 actualizado (P2 → P1; suma fusionar categorías duplicadas; sigue `blocked`, no ejecutar hasta orden del usuario por la branch `ticket/HANK-TECH-177` con cambios sin commitear) por el re-sanity post-KIT-045 del 2026-10-01 (sesión molde-personal:20261001-V05_sanity_proyectos_renombrados).
- Backlog: alta de HANK-TECH-180 (regenerar docs autogeneradas y corregir citas a `charts.py` en `CLAUDE.md`), P1, `pending` (sanity check 2026-10-01, sesión molde-personal:20261001-V05_sanity_proyectos_renombrados).
- HANK-TECH-178 y HANK-TECH-179 (`not_ready`): capturados desde hallazgos P2 del `code-reviewer` en
  HANK-TECH-177, fuera de su scope. HANK-TECH-178 — el README publicado de `export/AgroBot-Hank/`
  menciona `docs/arquitectura_sistema.md`, que no está en el `MANIFEST` de
  `scripts/export_agrobot.py` (link roto). HANK-TECH-179 — HANK-ADR-021/HANK-ADR-022 (ADR de producto
  publicadas) contienen una ruta absoluta del filesystem local del usuario y referencias
  colgantes a archivos/tickets de un proyecto interno ajeno ("Sue") inexistentes en el repo
  publicado.
- HANK-TECH-177: publicado el repo privado [`LichiReinoso/AgroBot-Hank`](https://github.com/LichiReinoso/AgroBot-Hank) con el export de la solución (commit inicial `721d9af6cb65f90b9f46906f9da9820b01bad46e`, rama `main`); un clon limpio (`gh repo clone`, venv nuevo, `pip install -r requirements.txt`, `.env` desde `.env.example`) instala y pasa los 146 tests (1 skip) siguiendo solo el README, sin fugas de secretos ni archivos internos del toolkit (`.claude/`, `02-System/`, `docs/sessions/`, `history/`). El toolkit (`2026Q3_Chatbot`) sigue sin remote, tal como establece HANK-ADR-039.
- HANK-TECH-174: `GITHUB_REPO` reapuntado a `LichiReinoso/AgroBot-Hank` en `.claude/settings.json` y `.claude/toolkit-manifest.json`; `CLAUDE.md` y `VARIABLES.md` documentan el flujo de export (HANK-ADR-039) — el repo del toolkit sigue sin remote a propósito.
- HANK-TECH-175: `scripts/export_agrobot.py` exporta la solución del chatbot a un clon hermano por lista blanca (`MANIFEST`, incluye las 18 ADR de producto como `docs/decisiones/`) más el overlay `export/AgroBot-Hank/` (HANK-TECH-176), con sync por diff (`nuevo`/`actualizado`/`sin cambios`/`borrado` bajo raíces gestionadas) e idempotente; guardas contra fuentes inexistentes, paths prohibidos (`.env`, `data/`, `history/`, `.claude/`, `docs/sessions/`, tickets/tech-tickets) y `--dest` inexistente fuera de `--dry-run`. CLI: `python3 scripts/export_agrobot.py [--dest PATH] [--dry-run]`.
- HANK-TECH-176: overlay `export/AgroBot-Hank/` (README para el lector externo, `.gitignore`, `LICENSE` MIT y `data/sample.csv`) listo para que HANK-TECH-175 lo copie sobre el export; el dataset sintético lo genera `scripts/make_agrobot_sample.py` (determinista, semilla 42) con el esquema real (`Fecha,CREA,Campo,Lote,Recurso,Kg MS ha/día,Superficie ha`, 2021-01 → 2024-06 con campaña 2024 parcial) y `Recurso` restringido al vocabulario literal de `src/chatbot/prompt/recursos.py` (cubre los 7 valores citados, a diferencia del generador de `chatbot_template` que usa `Pastura implantada`, inexistente en ese vocabulario).
- HANK-ADR-039 (2026-09-15): se publica **solo la solución** del chatbot en el repo privado `LichiReinoso/AgroBot-Hank` vía export por lista blanca a un clon hermano (`../AgroBot-Hank/`), supersediendo HANK-ADR-016 (publicar todo el repo como `chatbot-agro`). Tickets HANK-TECH-174 (config + docs), HANK-TECH-175 (`scripts/export_agrobot.py`), HANK-TECH-176 (overlay README/.gitignore/LICENSE/dataset sintético) y HANK-TECH-177 (crear repo, exportar, publicar, verificar); HANK-TECH-035 cancelado por superseded.
- Investigación de facturación (2026-09-15): el consumo pay-per-token proviene del chatbot (`src/chatbot/llm.py` con `ANTHROPIC_API_KEY`, HANK-ADR-004), no de Claude Code, que usa la suscripción; el `total_cost_usd` de `history/*.json` es costo nocional (`costBasis: "list"`). Tickets HANK-TECH-171 (instrumentar el costo real del chatbot, `not_ready`), HANK-TECH-172 (documentar los dos canales de facturación, `ready`) y HANK-TECH-173 (fail-fast ante error de crédito, `done`).
- HANK-TECH-164 (etapa 1): corrida de verificación `20260915-124948` con las 68 preguntas del golden set contra el chatbot refinado — `ok` 29, `no_tool` 35, `error` 4 (vs. base `20260914-185756`: 36/14/1 más 17 `ok_sin_texto`). La etapa de auditoría quedó bloqueada por crédito de API agotado.
- HANK-TECH-163: `docs/preguntas/auditoria/COMPARATIVA_20260915.md` deja registrada, antes de medir, la
  línea de base leída de `auditoria.json` (veredictos, `tool = esperada` vs `≠` y el top-10 de
  claves de `FALTANTES.md`), la tabla comparativa vacía y las hipótesis falsables (incluida la
  contra-hipótesis de `tool_choice=auto`, HANK-ADR-037) que HANK-TECH-164 completará tras la corrida real.
- HANK-TECH-122: `bar_chart` y `line_chart` ganan `group_by` (columna categórica opcional) para
  comparar dos o más series en una sola tool call (HANK-ADR-036), sin tocar el loop de `answer()`
  ni reabrir el riesgo de `tool_use` paralelo que HANK-TECH-057 mitiga: agrupa por `[x, group_by]`
  (`df.groupby([x, group_by])[y].agg(agg).unstack()` en `_aggregate_group_by`,
  `src/chatbot/charts/aggregate.py`) y grafica barras agrupadas (`bar_chart`) o una línea por
  serie (`line_chart`). El summary lista cada serie con su `n`/`n_no_nulo` por categoría
  (`_format_summary_group_by`, extendiendo el formato de HANK-TECH-153 a cualquier `agg`, no solo
  `mean`). Una combinación `x`/`group_by` sin ninguna fila en los datos filtrados (ej. una
  categoría de `x` presente en una serie pero ausente en otra) se lista igual, con
  `valor="sin datos"`/`n=0`/`n_no_nulo=0`, en vez de desaparecer del summary en silencio
  (`_aggregate_group_by` reindexa contra el producto cartesiano de valores de `x`/`group_by`
  observados). `group_by` no es combinable con `top_n`/`order`/`reference_line` (`ChartError`
  explícito) ni puede coincidir con `x` (`ChartError`); sin `group_by` el comportamiento de
  ambas tools es idéntico al previo. `src/chatbot/prompt/graficos.py` documenta cuándo usarlo
  (comparar campañas/lotes/recursos, o comparación estacional vía `x='Estacion'`,
  `group_by='Anio'`) y declara el límite: no soporta dos ventanas de fecha arbitrarias y
  discontinuas.
- HANK-TECH-119: `bar_chart`, `line_chart` y `pie_chart` ganan `top_n` (entero) + `order`
  (`"asc"`/`"desc"`, default `"desc"`) para recortar el resultado agregado a las N categorías
  de mayor/menor valor sin que el agente tenga que post-procesar el DataFrame completo
  (`_apply_top_n` en `src/chatbot/charts/aggregate.py`, aplicado después de `_aggregate` y
  antes de graficar; reusa `_format_summary`/`n` por grupo de HANK-TECH-153). Sin `top_n` el
  comportamiento es idéntico al previo; un `top_n` mayor a la cantidad de categorías
  disponibles devuelve todas sin error. `bar_chart` además gana `reference_line="mean"`: línea
  horizontal con el promedio del subconjunto graficado (ya filtrado y recortado por `top_n` si
  se usó), reflejada en el `Axes` y en el summary junto con las categorías por encima/por
  debajo. `src/chatbot/prompt/graficos.py` documenta cuándo usar `top_n`/`order` y
  `reference_line` para preguntas de ranking (ej. "los 3 lotes con menor tasa de crecimiento").
- HANK-TECH-153: el summary de `bar_chart`/`line_chart`/`pie_chart` con `agg='mean'` ahora trae,
  por grupo, `n` (filas del grupo) y `n_no_nulo` (valores no nulos) además del promedio —
  `_aggregate_mean_frame`/`_format_summary` en `src/chatbot/charts/aggregate.py`. Una
  categoría presente en el dataset pero sin filas en el subconjunto filtrado (ej. fuera del
  rango de fechas pedido) se lista con `n=0` en vez de desaparecer del summary; en
  `pie_chart` esas categorías quedan fuera del gráfico pero siguen en el texto. El formato de
  summary de `agg='count'`/`agg='sum'` no cambia. `src/chatbot/prompt/graficos.py` agrega la
  regla de explicación correspondiente: advertir `n` bajo al rankear/comparar, aclarar mezcla
  de lotes/estaciones al comparar campañas, mencionar huecos temporales y listar
  explícitamente las categorías sin datos en el período. `_universo_categorias`
  (`src/chatbot/charts/basic.py`) aplica todos los filtros categóricos al calcular el
  universo de categorías a rellenar con `n=0`, incluidos los que apuntan a la misma columna
  usada como `x`/`category` (así un filtro/comparación explícito del usuario, ej. "L1 vs
  L2", no se anula reintroduciendo el resto de las categorías excluidas); cuando `x`/`category`
  es la propia columna `Fecha` no se calcula universo, para no bypasear `date_from`/`date_to`
  para su propia columna.
- HANK-TECH-121: `soporte_animal` (`src/chatbot/charts/soporte.py`) gana el parámetro `group_by`
  (`"Lote"` default, `"Campo"`, `"Recurso"`) para agrupar la capacidad de carga por campo o
  recurso en vez de por lote. La agregación es en dos pasos — primero por la combinación
  `(Lote, group_by)` (media de tasa, `max` de `Superficie ha`, evitando duplicar hectáreas de
  los lotes con más de un registro de superficie) y después suma por el `group_by` pedido —
  para no fundir en una sola fila lotes con el mismo nombre repetido en campos/recursos
  distintos (61 nombres de lote repetidos entre campos, 91 entre recursos, en el dataset del
  proyecto). El resumen ahora expone `tasa_media`, `superficie` y `ms_disponible` por grupo y
  para el conjunto total, y el nuevo parámetro opcional `n_ev` agrega
  `ha_requeridas = n_ev × racion_kg_dia / tasa_media` al resumen (el gráfico no cambia, sigue
  mostrando EV soportados). `src/chatbot/prompt/soporte.py` documenta `group_by`/`n_ev` y la
  regla de ruteo "producción total de MS por lote → usar `soporte_animal`, cuyo summary ya
  trae `ms_disponible`".
- HANK-TECH-118: `_apply_filters` (`src/chatbot/charts/filters.py`) admite `filters` — lista de
  entradas `{col, vals}` combinadas con AND entre columnas y OR (`isin`) dentro de cada
  columna — para filtrar por dos o más categorías simultáneas (ej. `Campo`+`Lote`) sin mezclar
  en silencio datos de un `Lote` homónimo de otro `Campo`. `filter_col`/`filter_val` (legacy) se
  normalizan a `filters` y siguen funcionando igual; las seis tool schemas exponen `filters`
  junto a los parámetros existentes. El `ChartError` por valor inexistente nombra cada valor no
  encontrado y trunca a 30 la lista de valores válidos sugeridos (`… y N más`). Reemplaza el
  alcance de HANK-TECH-152 (`cancelled`).
- HANK-TECH-148: `src/chatbot/prompt/temporal.py` gana cinco reglas de resolución de expresiones
  temporales relativas en el system prompt — "hoy"/"este mes"/"este año"/"esta primavera" se
  resuelven contra la última fecha con datos del dataset (nunca contra la fecha real del
  sistema), declarar en la explicación el `date_from`/`date_to` efectivamente usado, nombrar
  como parcial una campaña parcial (leyendo la línea "Cobertura: ..." del esquema), traducir
  "últimos N años" a un rango explícito terminado en la última fecha con datos, y definir
  "salida del invierno" como el rango `<año>-08-01` a `<año>-09-30` (distinto de
  `Estacion=Primavera`, que es septiembre–noviembre).
- HANK-TECH-151: `src/chatbot/prompt/valores.py` gana cuatro reglas de resolución de valores
  categóricos (Campo, Recurso, Lote, etc.) en el system prompt — no negar la existencia de un
  valor sin haberlo intentado (el `ChartError` de la tool es la única evidencia válida), mapear
  coloquialismos al valor real ("alfalfa" → "Pastura base alfalfa") y listar los candidatos
  cuando hay más de uno ("festuca" → "Pastura de festuca" / "Pastura de agropiro y festuca"),
  sugerir hasta 3 valores similares ante un valor inexistente, y no tratar una muestra "no
  exhaustiva" del esquema como la lista completa de valores.
- HANK-TECH-155: `src/chatbot/prompt/ganaderia.py` con la guía de dominio ganadero en el system
  prompt — tabla de equivalencias EV por categoría animal (HANK-ADR-038: vaca de cría 1,0,
  vaquillona 0,7, novillo 0,8, ternero/a 0,5, toro 1,3 EV, con la salvedad de ajustar por peso
  vivo real), la regla de raciones acumuladas (EV soportados × N días, sin volver a dividir por
  la ración diaria) y las salvedades de `soporte_animal` como capacidad potencial máxima, de que
  la tasa de crecimiento sola no decide descanso/reserva, de no atribuir causa a un valor extremo
  aislado en un histograma, y de que perennes y verdeos anuales no son comparables sin aclarar el
  ciclo.
- HANK-TECH-149: `src/chatbot/prompt/limites.py` gana siete reglas de transparencia sobre los
  límites de las tools en el system prompt — nunca presentar un resultado parcial o sustituto
  como si respondiera lo pedido, declarar explícitamente un filtro no aplicado (o aplicado solo
  en parte) antes de interpretar el gráfico, no prometer análisis que las tools no pueden
  ejecutar, pedir el dato ante un placeholder sin valor concreto antes de graficar (sin tool
  call, habilitado por HANK-TECH-162), tratar `date_from`/`date_to` como un único intervalo continuo
  (nunca un mes recurrente ni dos ventanas discontinuas), declarar las dimensiones de la
  pregunta que no se pudieron cubrir, y no afirmar ni negar la existencia de valores del
  dataset sin evidencia (relacionado con HANK-TECH-151).
- HANK-TECH-150: `src/chatbot/prompt/clima.py` gana la sección de variables climáticas ausentes en
  el system prompt (implementación de HANK-ADR-033) — nombra explícitamente que el dataset no tiene
  lluvia, precipitación, mm ni temperatura, ordena responder sin tool call ante una pregunta
  cuyo núcleo dependa de ellas ofreciendo la consulta expresable equivalente, prohíbe graficar
  un sustituto no pedido como relleno, declara "año seco"/"año frío" como no determinables con
  este dataset (sin proxy), y permite citar atribuciones climáticas de terceros como contexto
  del usuario sin presentarlas como hallazgo de los datos.
- Refinamiento 2026-09-15: seis tickets `blocked` capturados para otra sesión — HANK-TECH-165 (curar `respuesta_esperada` del golden set), HANK-TECH-166 (sanity check vencido), HANK-TECH-167 (mapa del sistema desactualizado), HANK-TECH-168 (consolidar `## [Sin publicar]` del CHANGELOG), HANK-TECH-169 (protocolo de procesos largos en el loop) y HANK-TECH-170 (lock para `tickets.json` en los helpers del registro).
- Refinamiento 2026-09-15 de las capacidades faltantes de la auditoría `20260914-185756`: HANK-ADR-032..038 (paquete de prompt por secciones; sin datos climáticos en el MVP con limitación declarada y sin proxy; filtros `filters` compuestos y multivalor; buckets de `Recurso` por mapeo en el prompt; comparación de series vía `group_by`; respuestas sin tool call con `tool_choice=auto`; tabla de equivalencias EV que extiende HANK-ADR-010).
- Refinamiento 2026-09-15: tickets nuevos HANK-TECH-159..164 (paquete `src/chatbot/prompt/`, `schema_summary` con cobertura temporal y valores completos + columna `Mes`, paquete `src/chatbot/charts/`, flujo sin tool call, preparación y corrida de verificación del golden set) registrados con `depends_on` y `writes`.
- HANK-TECH-158 (`discovered_from: HANK-TECH-132`, `not_ready`, `P2`): ticket para ajustar la definición
  del agente `auditor-respuestas` (catálogo de `clave` reutilizables en `faltantes[]`) — la
  primera corrida real (20260914-185756) produjo 102 claves distintas sobre 68 preguntas,
  muy por encima del objetivo `≤ 25` de HANK-TECH-132.
- Backlog manager, `discovered_from: auditoria:20260914-185756` (captura de faltantes del golden
  set, HANK-TECH-130/HANK-TECH-132): diez tickets nuevos (`not_ready`) que consolidan 85 faltantes en 68
  preguntas — HANK-TECH-148 (fecha de referencia del dataset y expresiones temporales relativas,
  `P1`: faltante más frecuente, 24 preguntas), HANK-TECH-149 (transparencia sobre límites de las
  tools en la explicación: filtro no aplicado, sustitución, promesas no ejecutables, `P1`),
  HANK-TECH-150 (abstenerse de graficar sin variable climática, `P2`), HANK-TECH-151 (resolución de
  valores categóricos, valores completos en `schema_summary`, no negar existencia sin
  `ChartError`, `P2`), HANK-TECH-152 (`filter_val` multivalor, `P2`), HANK-TECH-153 (`n` por grupo en el
  summary y salvedades de composición, `P2`), HANK-TECH-154 (reglas de dominio climáticas: campaña
  seca/fría, salida del invierno, proxy sin lluvia, `P2`), HANK-TECH-155 (guía de dominio ganadero
  en el system prompt: salvedades, equivalencias EV/raciones, ruteo de tools, `P2`), HANK-TECH-156
  (`soporte_animal` expone `tasa_media`/`superficie`/`ms_disponible` y modo inverso `n_ev`,
  `P2`), HANK-TECH-157 (línea de referencia en `bar_chart` y anomalía estacional en `line_chart`,
  `P2`). Se agregó evidencia de la auditoría, sin cambio de alcance ni estado, a HANK-TECH-058
  (16 respuestas `ok_sin_texto`; sugerencia de elevar a `P1`), HANK-TECH-070, HANK-TECH-071, HANK-TECH-072,
  HANK-TECH-075, HANK-TECH-096, HANK-TECH-118, HANK-TECH-121 (evidencia para agrupar por `Recurso`), HANK-TECH-122 y
  HANK-TECH-123.
- HANK-TECH-142: en `chatbot_template`, `README.md`/`CLAUDE.md` completos para un tercero (clonar →
  bootstrap → instanciar → correr ejemplos → correr auditoría) y verificación de portabilidad
  end-to-end fechada en `chatbot_template/docs/portability.md`; ver el detalle completo en
  `chatbot_template/CHANGELOG.md`.
- HANK-TECH-141: en `chatbot_template`, workflow de auditoría de completitud portado a
  `evaluacion/` (golden set + agente `auditor` + scripts + `run-auditoria.sh`), separando lo
  reusable (parser/runner/boleta/orquestador) de lo específico de dominio
  (`evaluacion/DOMINIO.md`, `evaluacion/golden/preguntas.md`, sembrados por `scripts/init.py
  --domain <dominio>` vía `apply_domain_hooks`, HANK-ADR-030); ver el detalle completo en
  `chatbot_template/CHANGELOG.md`.
- HANK-TECH-131: `docs/preguntas/auditoria/README.md` — documentación única del workflow de
  auditoría de completitud (comandos, artefactos fuente vs. derivados, ciclo de curación de
  `respuesta_esperada`, cómo agregar preguntas, cómo leer `FALTANTES.md`, relación con el
  jurado y `validacion.json`, costo de referencia) más la tabla `## Exportables
  (chatbot_template)` que consolida y verifica la clasificación GENÉRICO/GENÉRICO con bloque
  de dominio/DOMINIO de HANK-TECH-124..130 (HANK-ADR-030). `CLAUDE.md` suma la fila de routing y la
  subsección "Auditoría de completitud (Main → Auditor de respuestas)".
- HANK-TECH-130: captura de faltantes al backlog (HANK-ADR-025) — `scripts/auditoria_preguntas.py
  brief-backlog [--corrida C] [--solo-sin-ticket]` genera el brief Markdown (por faltante
  agregado sin `ticket`: clave, tipo, `n_preguntas`, ids, descripción/propuesta consolidadas,
  `discovered_from`, evidencia, prioridad sugerida y los tickets vigentes de
  `02-System/tickets.json` para dedup) pedido para el agente `backlog-manager`, que debe
  devolver `{"mapeo": [...]}` como último bloque de su respuesta; `extraer-mapeo <raw.json>`
  (generaliza `extraer_boleta` a `extraer_json(raw_path, ...)` reutilizable) y `aplicar-mapeo`
  (stdin) persisten ese mapeo en `mapeo_tickets` sin pisar entradas de fuente `manual` o
  `seed …`. `run-auditoria.sh --capturar [--corrida C]` encadena
  brief → `claude --agent backlog-manager` → `extraer-mapeo` → `aplicar-mapeo` →
  `faltantes`/`render`, guardando el brief y el crudo en
  `history/auditoria/<corrida>/`; es opt-in y nunca se activa dentro de `--todo`.
  `--dry-run --capturar` imprime el brief sin invocar nada y no requiere `claude` en PATH.
- HANK-TECH-145: ticket (`discovered_from: HANK-TECH-130`) para reforzar
  `test_extraer_mapeo_toma_el_ultimo_bloque_json` con un caso real de dos bloques
  `{"mapeo": [...]}` distintos, hallazgo no bloqueante del code review de HANK-TECH-130.
- HANK-TECH-146: ticket (`discovered_from: HANK-TECH-130`) para persistir `brief_<STAMP>.md` en
  `run-auditoria.sh --capturar` antes del chequeo `command -v claude`, hallazgo no
  bloqueante del code review de HANK-TECH-130.
- HANK-TECH-137: en `chatbot_template`, CLI `python -m chatbot` (`src/chatbot/cli.py` +
  `src/chatbot/__main__.py`, HANK-ADR-028) como segundo consumidor del core sin UI, base para los
  scripts de auditoría de HANK-TECH-141: subcomandos `ask`, `schema` y `tools`, más
  `examples/cli/` (`preguntar.sh` + `README.md`) y `tests/test_cli.py`.
- HANK-TECH-138: en `chatbot_template`, `examples/streamlit/` — la app Streamlit de este proyecto
  copiada y adaptada a `Domain` (HANK-ADR-028): `app.py` consume `load_domain()`,
  `load_csv(..., enrich=domain.enrich)`, `answer(query, df, schema, domain)` y
  `domain.example_questions`/`domain.icon`/`domain.description`, sin literales forrajeros;
  `ui_theme.py` y `.streamlit/config.toml` se copiaron sin cambios visuales (HANK-ADR-021/022).
  Smoke test `tests/test_example_streamlit.py` con `streamlit.testing.v1.AppTest` (carga sin
  excepción y un turno de chat con `answer` parcheado).
- HANK-TECH-143: en `chatbot_template`, `tests/test_paridad_forrajero.py` — pruebas cruzadas de
  paridad numérica (HANK-ADR-026) entre las tools del template y el core legacy de este proyecto
  sobre `data/sample_forrajero.csv`: `bar_chart` (Recurso × Kg MS ha/día, `agg=mean`),
  `soporte_animal` filtrado por el primer valor de `Campo` y `enrich_temporal`
  (columnas `Anio`/`Estacion` fila a fila). El core legacy (este repo, solo lectura) se
  invoca desde el template vía subproceso con `PYTHONPATH` apuntando a `src/`, para evitar
  el conflicto de nombre del paquete `chatbot` entre ambos repos.
- HANK-TECH-123: `src/chatbot/prompt/recursos.py` mapea en el system prompt las categorías
  agregadas de `Recurso` que el usuario nombra en lenguaje natural pero no existen como valor
  de columna (HANK-ADR-035, mecanismo `filters` multivalor de HANK-ADR-034): "pasturas implantadas" (5
  valores `Pastura *`), "verdeos" (los 7 `Verdeo de *`) y "promociones de raigrás" (`Promocion
  de raigras` + `Promocion intensiva de raigras`, categoría propia y separada de "verdeos");
  `Silo de maiz` y `Campo natural` quedan cada uno aparte. El agente debe traducir el bucket a
  `filters` con la lista completa de valores y enumerarlos en la explicación textual.
  `src/chatbot/prompt/filtros.py` suma la regla de comparación multivalor (absorbe el alcance
  de HANK-TECH-152, `cancelled`): al comparar dos o más valores de una misma columna, usar esa
  columna como `x`/agrupador con `filters` incluyendo todos los valores comparados, nunca
  filtrando por uno solo.

### Fixed
- HANK-TECH-173: `scripts/run_modelo.py` aborta la corrida ante un fallo de cuenta (crédito agotado, credenciales inválidas, permiso denegado) en lugar de marcar como `error` las preguntas restantes; el fragmento de la pregunta que falló se sigue escribiendo (HANK-ADR-020) y el mensaje indica cómo retomar con `--pendientes`.
- HANK-TECH-147: `from __future__ import annotations` en `scripts/preguntas_io.py` y `scripts/run_modelo.py` (y sus copias en `chatbot_template/evaluacion/scripts/`), para que importen bajo un `python3` de sistema < 3.10; destrababa la verificación de portabilidad de HANK-TECH-142. Hotfix de Main.
- `run-auditoria.sh`: usa `.venv/bin/python` (o `$PYTHON`) en lugar del `python3` del sistema (3.8 en esta máquina), que rompía `preguntas_modelo.py listar` (`str | Path`) y `run_modelo.py` (sin `pandas`/`anthropic`). Hotfix de Main tras HANK-TECH-128/130.

### Changed
- HANK-TECH-162: `answer()` (`src/chatbot/agent.py`) ya no lanza `RuntimeError` cuando Claude
  responde sin elegir una tool (p.ej. para pedir una aclaración o indicar que el dato no
  existe) — devuelve `(None, texto)`, y `app.py` renderiza ese texto solo, sin `st.image` ni
  escribir `output/ultimo_grafico.png`; `tool_choice` pasa a `{"type": "auto",
  "disable_parallel_tool_use": True}` en ambos intentos. Sigue lanzando `RuntimeError` cuando
  la respuesta no trae ni tool ni texto (fallo real).
- HANK-TECH-161: `src/chatbot/charts.py` se parte en el paquete `src/chatbot/charts/` (`errors`,
  `style`, `filters`, `aggregate`, `basic`, `soporte`, `registry` + `__init__.py` que reexporta
  `ChartError`, `TOOLS`, `tool_schemas`, `run_tool`, las seis tools y los helpers usados por los
  tests), sin cambiar comportamiento ni imports externos; el schema de `soporte_animal` deja de
  redefinir inline sus cuatro propiedades de filtro y usa `_FILTER_PROPERTIES` como las otras
  tools. `tests/test_charts.py` se divide en `test_charts.py` (tools básicas, paleta, títulos,
  `tool_schemas`), `test_charts_filtros.py` y `test_charts_soporte.py`, con los fixtures
  `filterable_df`/`soporte_df` movidos a `tests/conftest.py` — habilita que HANK-TECH-118/119/121/122/153
  editen zonas disjuntas en paralelo.
- HANK-TECH-159: `_system_prompt` en `agent.py` pasa a delegar en el paquete nuevo
  `src/chatbot/prompt/` (once módulos: `base`, `temporal`, `valores`, `filtros`, `recursos`,
  `graficos`, `soporte`, `ganaderia`, `clima`, `limites` + `__init__.py`), uno por sección del
  prompt, sin cambiar el texto resultante — habilita que los tickets de refinamiento del prompt
  (HANK-TECH-148/149/150/151/153/155/123, etc.) editen secciones distintas en paralelo sin pisarse.
- Refinamiento 2026-09-15: HANK-TECH-118/119/121/122/123/148/149/150/151/153/155 pasan a `ready` con decisiones resueltas y `writes` declarados; HANK-TECH-151 sube a P1; HANK-TECH-158 queda `ready` con `depends_on: HANK-TECH-164`; HANK-TECH-120/152/154/156/157 pasan a `cancelled` con su contenido redistribuido sin pérdida.
- HANK-TECH-160: `schema_summary` ahora reporta el rango real de fechas (`temporal (rango: <min> → <max>; N fechas distintas)`) más una línea de cobertura por campaña que marca las campañas parciales en los bordes, en vez de tratar `Fecha` como categórica; las columnas categóricas con ≤ 40 valores distintos (p.ej. `Recurso`, `Campo`) listan todos sus valores, y las de mayor cardinalidad (`Lote`) se marcan `muestra no exhaustiva de N valores`; se agrega la columna derivada `Mes` (nombre del mes en español) en `enrich_temporal`.
- HANK-TECH-090: sumada cuarta ocurrencia confirmada del problema de commits mezclados en ejecución
  paralela — el commit `cdcbba6` (HANK-TECH-129) incluyó también archivos de HANK-TECH-126 y HANK-TECH-127,
  detectado por el code-reviewer durante HANK-TECH-127. Refuerza la causa raíz y la corrección
  sugerida (acotar el `git add` de cierre al campo `writes` del ticket).

### Added
- HANK-TECH-128: orquestador `run-auditoria.sh` (espejo de `run-jurado.sh`) — encadena correr
  (`--correr`, vía `scripts/run_modelo.py`), auditar (`--auditar`, invoca al agente
  `auditor-respuestas` por pregunta y persiste la boleta vía `auditoria_preguntas.py
  extraer-boleta`/`registrar`) y reportar (`--reporte`, `sync` + `faltantes` + `render`); `--todo`
  encadena las tres etapas y `--dry-run` lista qué se correría/auditaría sin invocar `claude` ni
  `run_modelo.py`. Logs crudos por corrida en `history/auditoria/<corrida>/`.
  `tests/test_run_auditoria.py` cubre `--help`, `--dry-run` sin la CLI `claude` en PATH,
  combinaciones inválidas de flags y sintaxis bash.
- HANK-TECH-140: en `chatbot_template`, `scripts/init.py` — instanciación idempotente del template
  (nombre/descripción, dominio `generic`/`forrajero`/`pkg.mod:ATTR`, ruta del CSV). Corre con
  el `python3` del sistema sin importar `chatbot.domain` (sin requerir `pandas`/`dotenv`):
  valida `--domain` chequeando el archivo builtin o resolviendo el módulo externo vía
  `importlib.util.find_spec` sin importarlo. Sustituye `{{PROJECT_NAME}}`/
  `{{PROJECT_DESCRIPTION}}` en `README.md`/`CLAUDE.md`, crea/actualiza `.env` sin pisar
  `ANTHROPIC_API_KEY`, y escribe `PROJECT_SLUG` en `.claude/settings.json`. Soporta `-i`,
  `--config` y `--dry-run`; deja `apply_domain_hooks()` como no-op para HANK-TECH-141.
- HANK-TECH-135: en `chatbot_template`, loop agéntico único `run()` en `agent.py` (HANK-ADR-026/
  HANK-ADR-027) que consume un `Domain` vía `build_tools(domain)`/`build_system_prompt(schema,
  domain)` — el system prompt base queda sin vocabulario de dominio (soporte_animal/
  Estacion/Anio/INTA); `answer()`/`answer_trace()` pasan a ser wrappers finos sobre `run()`,
  preservando los mensajes de `RuntimeError` existentes. Resuelve el mismatch de firma
  `run_tool(tools, name, df, params)` documentado por HANK-TECH-134 y cierra el test `xfail` que
  lo cubría en `tests/test_agent.py` del template.
- HANK-TECH-139: en `chatbot_template`, capa toolkit del template (agentes, hooks, reglas,
  registros, `bootstrap.py`, `run-ticket.sh`/`run-parallel.sh`) saneada desde
  `cyclops-template` y desde los agentes de este proyecto.
- HANK-TECH-134: en `chatbot_template`, capa de dominio `chatbot.domain` (plugin `Domain`,
  HANK-ADR-027) que desacopla `data.py`/`charts.py` del vocabulario forrajero (`Fecha`, `Lote`,
  `Kg MS ha/día`, `soporte_animal`, `enrich_temporal`); `load_domain()` resuelve `generic`
  (5 tools), `forrajero` (6 tools) o un path `paquete:ATTR`; `build_tools(domain)` reemplaza el
  `TOOLS` fijo y `tool_schemas`/`run_tool` ahora reciben el dict de tools como parámetro.
  **Estado intermedio esperado:** en el template, `agent.py` (y la app Streamlit) queda no
  funcional hasta HANK-TECH-135, ya que sigue llamando a `run_tool` con la firma posicional vieja de
  3 argumentos; `agent.py` está fuera de alcance de HANK-TECH-134 a propósito. Fix de review
  (iteración 1): agregado un test de integración sin mocks en `tests/test_agent.py` del
  template (`test_run_tool_matches_agent_call_signature`, `xfail(reason="HANK-TECH-135")`) que
  ejercita el contrato real `agent.py` ↔ `charts.run_tool` para que el mismatch de firma quede
  documentado como test rojo/xfail visible en vez de oculto por el mock total del resto de la
  suite.
- HANK-TECH-126: registro de auditoría `docs/preguntas/auditoria/auditoria.json` (hermano de
  `validacion.json`, HANK-ADR-023) con `scripts/auditoria_preguntas.py` (subcomandos `sync`,
  `contexto`, `listar-auditables`, `extraer-boleta`, `registrar`, `faltantes`, `render`,
  `mapear-ticket`); `mapeo_tickets` sembrado con las 8 claves de HANK-TECH-118..123; `AUDITORIA.md`
  y `FALTANTES.md` derivados.
- HANK-TECH-127: runner batch `scripts/run_modelo.py` — corre preguntas del golden set
  (`docs/preguntas/modelo/preguntas_modelo.json`) contra `answer_trace` y escribe un
  fragmento JSON atómico por pregunta en
  `docs/preguntas/modelo/_fragmentos/<corrida>/<id>.json` (HANK-ADR-020); selección por
  `--id`/`--todas`/`--pendientes` con filtros combinables (`--variante`, `--categoria`,
  `--grupo`) y `--corrida ultima` para reusar la última corrida; `--dry-run` sin API con
  payload adversario para probar el wiring a costo cero.
- HANK-TECH-129: skill de proyecto `.claude/skills/generar-preguntas-modelo/SKILL.md` — a partir de
  preguntas concretas del usuario, genera variantes (`literal`/`normalizada`/`simplificada`,
  HANK-ADR-019) por categoría y las suma al golden set vía `scripts/preguntas_modelo.py agregar`
  (dedup por hash, HANK-ADR-024), con confirmación previa del usuario y reporte de `N nuevas, K
  duplicadas`.
- HANK-TECH-136: en `chatbot_template`, dataset sintético forrajero versionado (`data/sample_forrajero.csv`,
  288 filas) y script generador determinista (`scripts/make_sample_data.py`) que reemplaza a
  `tapalqueii.csv` como fixture de ejemplo/tests del template.
- HANK-TECH-133: creado el repo hermano `~/Asistente/04-Proyectos/chatbot_template/` (git propio,
  commit inicial) con el esqueleto del template — core (`config`, `llm`, `data`, `charts`,
  `agent`) y la suite de tests copiados verbatim desde este proyecto, packaging propio
  (`pyproject.toml` sin `streamlit` como dependencia core) y baseline de `pytest` en verde
  (HANK-ADR-026, HANK-ADR-028, HANK-ADR-029).
- HANK-TECH-124: `scripts/preguntas_modelo.py` consolida el golden set de preguntas modelo en
  `docs/preguntas/modelo/preguntas_modelo.json` (68 entradas: 20 de ronda 1 + 24×2 variantes de
  ronda 2, HANK-ADR-024) con subcomandos `build`/`render`/`agregar`/`listar`/`mostrar`; `agregar` permite
  sumar preguntas nuevas con dedup por hash sin editar el JSON a mano.
- HANK-TECH-125: agente project-level `auditor-respuestas` (`.claude/agents/auditor-respuestas.md`,
  read-only, dimensión `completitud`, HANK-ADR-025) que contrasta una respuesta del chatbot contra
  su entrada del golden set y emite `faltantes[]` clasificados (`dato`, `conocimiento_dominio`,
  `tool`, `prompt`) con `clave` agregable entre preguntas — no vota en el jurado de HANK-ADR-017.
- Sesión `20260914-V01_workflow_auditoria_y_chatbot_template`: HANK-ADR-023..025 (registro de auditoría hermano de `validacion.json`, formato del golden set, frontera jurado/auditor) y HANK-ADR-026..031 (extracción del `chatbot_template` por copia + desacople, plugin `Domain`, layout con `examples/{streamlit,cli}`, `writes` con prefijo `../chatbot_template/`, alcance del toolkit exportado, dataset forrajero sintético).
- Sesión `20260914-V01_workflow_auditoria_y_chatbot_template`: tickets HANK-TECH-124..132 (workflow de auditoría de preguntas: golden set `preguntas_modelo.json`, agente `auditor-respuestas`, registro `auditoria.json`, runner `run_modelo.py`, orquestador `run-auditoria.sh`, skill `generar-preguntas-modelo`, captura de faltantes al backlog, README + inventario de exportables, primera corrida) y HANK-TECH-133..144 (`chatbot_template` como repo hermano: esqueleto, capa de dominio, `run()` unificado, sample sintético, CLI, ejemplo Streamlit, toolkit, `init.py`, `evaluacion/`, README + portabilidad, paridad, backport opcional), registrados en `02-System/tickets.json` con `depends_on` y `writes`.
- HANK-TECH-107: tema visual `minimalista` aplicado al chatbot — HANK-ADR-022 (adopción de estilo y tipo `app-interactiva`), 9 cambios ejecutados como HANK-TECH-108..116 (tema `config.toml`, `ui_theme.py` con los 56 tokens, paleta accesible y título jerarquizado en los gráficos, foco visible, turnos separados, alertas AA, gráfico responsive + `page_icon`, mono en el caption) y trazabilidad en `docs/diseno/captura.md`.
- Backlog manager, `discovered_from: HANK-TECH-085`: seis tickets nuevos (`not_ready`, decisiones
  pendientes antes de `ready`) por capacidades faltantes confirmadas en la ronda 2 del jurado —
  HANK-TECH-118 (filtro compuesto de dos columnas categóricas, `P1`: causa contaminación de datos
  silenciosa, no solo una limitación de UX), HANK-TECH-119 (ranking top/bottom-N nativo, `P2`),
  HANK-TECH-120 (columnas de clima/temperatura y mes calendario multi-año ausentes, `P1`: bloquea
  estructuralmente uno de los cinco casos de uso principales del proyecto), HANK-TECH-121
  (`soporte_animal` agrupable por `Campo`, `P2`), HANK-TECH-122 (soporte para consultas que
  requieren 2+ tool calls/series, `P2`), HANK-TECH-123 (bucketing de categorías agregadas no
  nativas como "pasturas implantadas", `P2`). Se agregó además evidencia de la ronda 2 a
  HANK-TECH-071 (ya existente, `P1`, sin cambio de alcance).
- HANK-TECH-085: el jurado heterogéneo (HANK-ADR-017) votó las 48 respuestas de la ronda 2 (24
  preguntas × 2 variantes literal/normalizada, `01-preguntas:*` en `validacion.json`; incluye
  `P19/normalizada`, que pese al bug ya capturado en HANK-TECH-096 sí recibió los tres votos,
  unánimemente `rechaza`). `VALIDACION.md`
  suma una sección "Ronda 2" con la comparación literal vs. normalizada por pregunta, incluyendo el
  contraste contra la `tool_esperada` pre-registrada. El contraste jurado-vs-pre-registro (28
  coincide, 4 discrepa, 16 sin consenso del propio jurado) y la conclusión sobre las dos hipótesis de
  HANK-TECH-084 quedaron documentados en `docs/preguntas/01-preguntas/01-preregistro.md` ("Hallazgos
  posteriores al pre-registro", 2026-09-12): Hipótesis 1 (filtro compuesto no expresable) se
  confirma con un riesgo más severo que el anticipado — el agente a veces evita el filtro
  problemático en silencio filtrando solo por `Lote`/`Recurso`, lo que en `P03/literal` mezcla datos
  de un campo no pedido sin ninguna advertencia; Hipótesis 2 (el `ChartError` como "hoja de
  respuestas") no se confirma como patrón dominante — en los 13 casos con `ChartError` inspeccionados
  el agente respondió honestamente que el campo no existe, sin adivinar un sustituto.
- HANK-TECH-117: ticket (`not_ready`, `P2`) para que el hook `Stop`/`SessionEnd` (`.claude/hooks/close_session.py`) no registre sesiones espurias en `docs/sessions/` por invocaciones headless (`run-ticket.sh`, `run-jurado.sh`) ni por `/login`, con decisión pendiente del mecanismo de detección y un paso de limpieza de las ya generadas; descubierto en la sesión `20260912-V01_refinar_y_ejecutar_backlog`.
- HANK-TECH-107: captura de los 9 cambios visuales `CAMBIO-01`..`CAMBIO-09` de `docs/diseno/consolidado.md` como tickets HANK-TECH-108..HANK-TECH-116 (un ticket por cambio, `discovered_from: docs/diseno/consolidado.md`, `depends_on` funcionales más serialización de escritura sobre `app.py`/`ui_theme.py`/`charts.py`, `writes` acotado a los archivos del bloque), registrados en `02-System/tickets.json` como `pending`.
- HANK-TECH-106: consolidado de las 71 recomendaciones de los 8 informes de diseño (7 estilos +
  tipos de página) en `docs/diseno/consolidado.md`: matriz completa, 13 grupos de
  deduplicación (`G-01`..`G-13`), selección del estilo `minimalista` como base (sin overrides
  de otro estilo), confirmación de `app-interactiva` como tipo de referencia, y una lista final
  de 9 `CAMBIO-NN` listos para convertirse en tickets, todos dentro de la superficie de
  HANK-ADR-021.
- HANK-TECH-100: comparación del estilo `empresarial` de Sue con la UI actual del chatbot en
  `docs/diseno/estilo-empresarial.md` (tabla de 56 tokens, seis dimensiones de diferencias y 9
  recomendaciones `REC-empresarial-NN` dentro de la superficie de HANK-ADR-021). Aptitud 3/5: buen
  encaje con el evaluador (contraste alto, foco obligatorio, sin dependencias nuevas), pero
  aplicado a fondo (sidebar, navbar, tablas densas) se aleja del tono conversacional cercano que
  espera el productor rural.
- HANK-TECH-101: comparación del estilo `editorial` de Sue con la UI actual del chatbot en
  `docs/diseno/estilo-editorial.md` (tabla de 56 tokens, seis dimensiones de diferencias y 10
  recomendaciones `REC-editorial-NN` dentro de la superficie de HANK-ADR-021). Aptitud 2/5: la propia
  guía del estilo se autolimita ("no para paneles de datos ni apps con mucha interacción"), pero
  varios tokens sueltos (contraste de alertas, paleta de gráfico, serif de cuerpo moderada) sí
  aportan valor si se aplican de forma selectiva.
- HANK-TECH-097: relevamiento del estado visual actual del chatbot en `docs/diseno/00-estado-actual.md`
  (tokens de facto del tema claro de Streamlit 1.63.0 y de matplotlib mapeados al contrato de 56
  variables de Sue, inventario de 11 componentes de la UI con `data-testid` verificados contra el
  paquete instalado, contraste WCAG medido, deuda visual y restricciones de HANK-ADR-021) y el template
  fijo `docs/diseno/_TEMPLATE_comparacion.md` que usarán HANK-TECH-098..105.
- HANK-TECH-098: comparación del estilo `minimalista` de Sue contra la UI actual del chatbot en
  `docs/diseno/estilo-minimalista.md` (tabla de las 56 variables del contrato, diferencias por
  dimensión y 8 recomendaciones `REC-minimalista-NN` dentro de la superficie de HANK-ADR-021, con foco
  en que el tema claro de Streamlit ya es cercano al estilo y el valor real está en la paleta de
  gráficos, el foco visible del chat y la corrección de contraste del aviso); puntaje de aptitud
  3/5.
- HANK-TECH-099: comparación del estilo `tecnologico` de Sue contra la UI actual del chatbot en
  `docs/diseno/estilo-tecnologico.md` (tabla de las 56 variables del contrato, diferencias por
  dimensión y 10 recomendaciones `REC-tecnologico-NN` dentro de la superficie de HANK-ADR-021, con
  foco en el choque del PNG blanco de matplotlib sobre fondo oscuro y en `--font-mono` para el
  caption del dataset); puntaje de aptitud 2/5.
- HANK-TECH-102: comparación del estilo `elegante` de Sue contra la UI actual del chatbot en
  `docs/diseno/estilo-elegante.md` (tabla de las 56 variables del contrato, diferencias por
  dimensión y 10 recomendaciones `REC-elegante-NN` dentro de la superficie de HANK-ADR-021, con foco
  en el costo de red de cargar Cormorant Garamond/Playfair Display vía `@import` y en la tensión
  entre el whitespace generoso del estilo y la densidad del hilo de chat en celular); puntaje de
  aptitud 3/5.
- HANK-TECH-103: comparación del estilo `creativo` de Sue contra la UI actual del chatbot en
  `docs/diseno/estilo-creativo.md` (tabla de las 56 variables del contrato, diferencias por
  dimensión y 9 recomendaciones `REC-creativo-NN` dentro de la superficie de HANK-ADR-021, con foco en
  el uso del acento ámbar acotado a resaltar el elemento más relevante del gráfico y en la
  tensión entre la saturación/whitespace expresivo del estilo y la lectura de "técnico de
  confianza" que busca el productor); puntaje de aptitud 2/5.
- HANK-TECH-104: comparación del estilo `brutalista` de Sue contra la UI actual del chatbot en
  `docs/diseno/estilo-brutalista.md` (tabla de las 56 variables del contrato, diferencias por
  dimensión y 7 recomendaciones `REC-brutalista-NN` dentro de la superficie de HANK-ADR-021, con foco
  en el choque entre bordes gruesos/radio cero y los widgets nativos de Streamlit, y en el riesgo
  de la tipografía monoespaciada de cuerpo completo para un productor no técnico); puntaje de
  aptitud 2/5.
- HANK-TECH-105: evaluación de los 7 tipos de página de Sue contra el chatbot en
  `docs/diseno/tipos-pagina.md` (matriz de aptitud de los 7 tipos, elección de `app-interactiva`
  como tipo de referencia —por su modelo de "responde en tiempo real sin recarga", equivalente al
  rerun de Streamlit, no por sus formularios/auth/CRUD— y 8 recomendaciones `REC-tipo-NN` dentro
  de la superficie de HANK-ADR-021, incluyendo una sidebar con ficha del dataset y cards persistentes
  para los ejemplos de preguntas). Deja constancia de que el catálogo de Sue no tiene un tipo
  `chat`/`asistente` propio, sin crear nada en la KB de Sue.
- Plan de mejora visual de la UI Streamlit con la KB de Sue: HANK-ADR-021 (superficie de personalización
  permitida: tema `.streamlit/config.toml` + un único bloque CSS inyectado desde `src/chatbot/ui_theme.py`
  + layout de `app.py` + parámetros visuales de matplotlib; sin reescribir la UI ni sumar dependencias) y
  once tickets nuevos registrados como `pending` en `02-System/tickets.json` con `depends_on`/`writes`:
  HANK-TECH-097 (relevamiento del estado visual actual + template de comparación en `docs/diseno/`),
  HANK-TECH-098..HANK-TECH-104 (una comparación por estilo de Sue: minimalista, tecnologico, empresarial,
  editorial, elegante, creativo, brutalista), HANK-TECH-105 (evaluación de los 7 tipos de página y tipo de
  referencia), HANK-TECH-106 (consolidado con la lista final de `CAMBIO-NN`) y HANK-TECH-107 (captura y ejecución
  de los cambios, a cargo de Main). Los informes se escribirán en `docs/diseno/` leyendo
  `sue_generadora_de_paginas_web/knowledge/` por ruta absoluta, solo lectura.

### Changed
- HANK-TECH-040 pasa a `cancelled`: supersedido por el workflow de auditoría (HANK-TECH-124..132, HANK-ADR-023/024/025).
- HANK-TECH-116: el caption del dataset (`archivo — N filas, M columnas`) ahora se muestra en
  tipografía monoespaciada (`--font-mono`), acotada a `[data-testid="stCaptionContainer"]` sin
  extenderse al cuerpo del chat ni a la explicación.
- HANK-TECH-114: el título de los gráficos (`bar_chart`, `line_chart`, `scatter_plot`, `histogram`,
  `pie_chart`) ahora se muestra con capitalización legible en español (ej. "Suma de ventas por
  categoría" en vez de "sum de ventas por categoria") y con mayor tamaño y peso que las
  etiquetas de los ejes, para que se distinga de un vistazo cuál es el título del gráfico.
- `VALIDACION.md`: la columna `errores` ya no muestra solo el conteo sino su desglose por etiqueta del EDA (`2 (1 invalida, 1 matiza)`), y se suma una columna `corrige` con el ticket que arregla cada error. El conteo solo no distinguía una pregunta cuyo resultado queda invalidado de otra apenas matizada, que es la diferencia que importa al leer la tabla; el dato ya estaba en `validacion.json` (`errores_detectados[].etiqueta` / `.ticket`) pero no llegaba al render.
- Integración GitHub habilitada (`GITHUB_ENABLED=true`, `GITHUB_REPO=LichiReinoso/chatbot-agro`)
  en `.claude/settings.json` y `.claude/toolkit-manifest.json`, para publicar la solución
  chatbot-agro en GitHub (HANK-TECH-035). `.gitignore` amplía la exclusión de datasets reales con
  `data/*.xlsx`, y el README suma una sección que señala el toolkit de agentes (`.claude/`)
  incluido en el repo para replicabilidad del flujo de trabajo.
- Arranque de sesión unificado: `CLAUDE.md` suma la referencia a `.claude/rules/session-rule.md`
  (propagada desde el molde maestro) en la lista de reglas de conducta activas.
- Propagado el mecanismo `docs/MEMORY.md` desde el molde maestro (COORD-TECH-044): `--update-agents`
  sembró `docs/MEMORY.md` (esqueleto vacío, sin entradas) y refrescó `.claude/rules/session-rule.md`
  con el paso condicional de cierre de sesión (memoria semántica persistente, ver `CLAUDE.md` de
  `01-Molde_Personal`). Divergencias detectadas por el dry-run: la versión previa de
  `session-rule.md` (sin el paso de `MEMORY.md`) y de `scripts/system_map.py` (sin el fallback
  `ART_OTHER`) — ambas descartadas por estar simplemente desactualizadas respecto al molde; el
  `.bak` de cada archivo quedó junto al original.
- HANK-TECH-108: agregado `.streamlit/config.toml` con el tema minimalista (`CAMBIO-01` de
  `docs/diseno/consolidado.md`, `HANK-ADR-022`): base clara, primario/texto en negro casi puro
  (`#111111`), fondo blanco y fondo secundario gris muy claro (`#F7F7F7`), tipografía
  `sans-serif`. Solo configuración de tema de Streamlit; no cambia código de la app.
- HANK-TECH-109: nuevo `src/chatbot/ui_theme.py` con las 56 custom properties del contrato de
  Sue (`CAMBIO-02` de `docs/diseno/consolidado.md`, `HANK-ADR-022`) declaradas en un único bloque
  `:root`, con los valores del estilo `minimalista`; `app.py` lo inyecta una sola vez con
  `st.markdown(..., unsafe_allow_html=True)` inmediatamente después de `st.set_page_config`.
  Deja la superficie lista para las reglas CSS acotadas de los cambios siguientes
  (`CAMBIO-04`..`CAMBIO-09`), sin agregarlas todavía.
- HANK-TECH-110: los gráficos de `charts.py` (`bar_chart`, `line_chart`, `scatter_plot`, `histogram`,
  `pie_chart`, `soporte_animal`) ya no usan el ciclo de color default `tab10` de matplotlib
  (`CAMBIO-03` de `docs/diseno/consolidado.md`, `HANK-ADR-022`): usan una paleta propia de 6 colores
  tomados de los tokens del estilo `minimalista` (`#111111`, `#b42318`, `#1a7f37`, `#9a6700`,
  `#555555`, `#8a8a8a`), todos con ratio ≥3:1 contra fondo blanco (los 4 colores de `tab10` que
  fallaban ese mínimo quedan eliminados). El fondo de figura y ejes queda fijado a blanco
  explícito. No cambia firmas, validaciones ni `summary` de ninguna tool.
- HANK-TECH-115: `app.py` — los gráficos ahora se muestran con `st.image(..., use_container_width=True)` para adaptarse al ancho real del contenedor (notebook y celular), y `st.set_page_config` suma `page_icon="🌾"` en vez del ícono genérico de Streamlit.
- HANK-TECH-111: `src/chatbot/ui_theme.py` agrega una regla CSS para `[data-testid="stChatInputTextArea"]:focus-visible` (`CAMBIO-04` de `docs/diseno/consolidado.md`, `HANK-ADR-022`) con un anillo de foco de 2px en `--color-focus` y transición vía `--transition-fast`, en vez de depender solo del foco default del navegador. El `data-testid` está verificado para Streamlit 1.63.0 y puede cambiar entre versiones. No toca el bloque `:root` (sigue con las 56 custom properties existentes).
- HANK-TECH-112: `src/chatbot/ui_theme.py` agrega una regla CSS para `[data-testid="stChatMessage"]` con `margin-bottom: var(--space-3)`, para separar cada turno del historial de chat con espacio en vez de depender solo del avatar default de `st.chat_message`. Se eligió `--space-3` (1rem) sobre `--space-4` para que en pantallas de celular sigan viéndose al menos dos turnos sin necesidad de scroll. El `data-testid` está verificado para Streamlit 1.63.0 y puede cambiar entre versiones. No toca el bloque `:root` (sigue con las 56 custom properties existentes) ni la regla de foco de HANK-TECH-111.
- HANK-TECH-113: `src/chatbot/ui_theme.py` agrega reglas CSS para `st.warning`/`st.error` (`CAMBIO-06` de `docs/diseno/consolidado.md`) que fijan explícitamente el color de texto y de fondo usando los tokens `--color-warning`/`--color-warning-bg` y `--color-error`/`--color-error-bg` ya existentes, corrigiendo el ratio insuficiente del aviso de facto (`#E2660C`/`#FFF6E9`, 3.19:1). Ratios verificados por fórmula WCAG: warning 4.58:1, error 5.76:1 (ambos cumplen AA ≥4.5:1). Selectores `[data-testid="stAlertContainer"]:has([data-testid="stAlertContentWarning"/"stAlertContentError"])` para el fondo y `[data-testid="stAlertContentWarning"/"stAlertContentError"]` para el texto, verificados para Streamlit 1.63.0. No toca `st.success`/`st.info` ni el bloque `:root`.

### Fixed
- HANK-TECH-085: renombrada la columna resumen de la sección "Ronda 2" de `VALIDACION.md` de
  "Coincide con pre-registro | Discrepa" a "Tool ejecutada = esperada | Tool ejecutada ≠
  esperada" (`_contar_match_preregistro` → `_contar_tool_igual_esperada` en
  `scripts/validacion_preguntas.py`). Ese nombre coincidía textualmente con el usado en
  `01-preregistro.md`/`CHANGELOG.md` para el veredicto del jurado contra `tool_esperada`
  (28/4/16), pero medía otra cosa (tool ejecutada vs. esperada, 19/29), dando números
  aparentemente contradictorios entre ambos documentos sin que hubiera un error real de
  cálculo en ninguno.
- `run-ticket.sh`: exporta `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0` antes de invocar `claude -p`. Con Claude Code 2.1.269 el coordinator lanza al coder como subagente en background y el harness lo mataba a los 600 s, dejando el loop sin `**Status:**` (registro sin tocar, `run-parallel.sh --auto` cortaba sin ningún `done`).
- Registrado el hook `SessionEnd` en `.claude/settings.json` (solo `Stop` estaba registrado): el cierre automático de sesión (`estado` → `cerrada`, HANK-TECH-023) estaba roto en este proyecto. Corregida también la sección "Automatización" de `CLAUDE.md`, que aún describía el hook `Stop` cerrando la sesión (HANK-TECH-017).
- Cerrada a mano la sesión `20260909-V01_construccion_de_rag`, que había quedado
  `estado: activa` sin fecha de cierre: el hook `close_session.py` nunca llegó a dispararse en
  este proyecto por el bug corregido en `01-Molde_Personal` (HANK-TECH-013) — comparaba el slug
  "bonito" contra el path del transcript en vez del `cwd` real. `fecha_fin` inferida del
  contenido de la bitácora (dated 2026-09-09); no se dispuso del transcript para una hora exacta.
- README: la sección "Uso" aclara que los ejemplos de consulta sobre `data/tapalqueii.csv`
  corresponden a un dataset propio no incluido en el repo (`data/sample.csv` tiene un esquema
  distinto), y la sección "Toolkit de desarrollo agéntico" ya no menciona `.claude/skills/`
  (inexistente en este repo); `CLAUDE.md` refleja que `GITHUB_ENABLED=true` quedó habilitado
  tras completarse HANK-TECH-035 (hallazgos de review de HANK-TECH-035).

### Added
- Corrida real de las 24 preguntas de la ronda 2 (HANK-TECH-084) en sus dos variantes (literal /
  normalizada), un subagente por pregunta: `docs/preguntas/01-preguntas/01-respuestas.md` y los
  48 fragmentos en `_fragmentos/` quedan con datos reales de la API (antes eran dry-run). Un
  fragmento (`normalizada/P19`) quedó con `status: "error"` por un bug reproducible en
  `bar_chart` (ver hallazgo en `01-preregistro.md` y backlog).
- `run-jurado.sh` (HANK-TECH-079): orquesta el jurado heterogéneo de HANK-ADR-017 sobre las preguntas ya
  respondidas — invoca `data-analyst`, `code-reviewer` y `evaluador-dominio` en modo no
  interactivo, arma el contexto común (enunciado, tool call, bloque de respuesta), parsea la
  boleta JSON de cada uno y calcula `veredicto_final` por mayoría simple sobre los votos reales
  (`aprueba`/`aprueba_con_reservas`/`rechaza`), excluyendo los votos `error` del cómputo:
  `sin_consenso` en empate a tres, tres veredictos distintos, o cuando los votos `error`
  igualan o superan al veredicto real más votado (jurado incompleto, nunca gana la mayoría).
  Interfaz: sin argumentos vota las respondidas sin voto,
  `--pregunta <id>` vota una sola, `--todas` revota todo, `--dry-run` solo lista. Persiste vía
  `scripts/validacion_preguntas.py` (nunca escribe el JSON a mano) y revotar una pregunta
  reemplaza sus tres votos en vez de acumularlos; un jurado que falla o devuelve una boleta
  ilegible queda como voto `error` con el motivo, sin abortar la corrida (mismo criterio que
  `answer_trace`, HANK-TECH-053). Guarda el resultado crudo de cada agente por corrida en
  `history/jurado/` y regenera `VALIDACION.md` al terminar. Registrado como activador en la
  tabla de routing y en "Reglas por tipo" de `CLAUDE.md`. `tests/test_run_jurado_extraer_boleta.py`
  ejercita el path de boleta ilegible/inválida (archivo vacío, no-JSON, `is_error: true`, boleta
  sin `veredicto`, `score` inválido, sin `dimension`/`motivo`, boleta no embebida) invocando la
  función `extraer_boleta` real extraída del script contra fixtures, sin duplicar su lógica.
- Primera votación completa del jurado sobre las preguntas de validación (HANK-TECH-080): de las 20
  preguntas de `docs/preguntas/00-preguntas_ejemplo.md`, 14 tienen los tres votos y
  `veredicto_final` — 7 `aprueba_con_reservas`, 3 `rechaza`, 4 `sin_consenso`; las 6 restantes
  quedan sin votar por gaps de datos preexistentes (respuesta faltante o ausente), ver
  HANK-TECH-092. Las preguntas 7 y 20, con errores sembrados a propósito por HANK-TECH-077, dieron
  `rechaza` como se esperaba, confirmando que el jurado detecta los errores conocidos del EDA.
  Detalle de la corrida (distribución final, análisis de convergencia/divergencia, y la nota de
  no-determinismo entre corridas repetidas) en la sección "Notas de la corrida" al final de
  `02-System/tech-tickets/HANK-TECH-080_primera_votacion_jurado.md`.
- `docs/preguntas/01-preguntas/01-preguntas.md` (HANK-TECH-081): las 24 preguntas reales de la
  segunda ronda quedan estructuradas en markdown parseable, agrupadas en sus 5 categorías
  originales y con IDs estables `P01`…`P24` para cruzar la variante normalizada (HANK-TECH-082),
  las corridas (HANK-TECH-083) y el veredicto del jurado (HANK-TECH-085). Suma procedencia (rol de quien
  las formuló, fecha, canal), la intención de manejo detrás de cada categoría, y una nota de
  cobertura contra `data/tapalqueii.csv` (los 16 campos mencionados no existen en el dataset,
  los lotes/recursos sí son del mismo tipo, y no hay columna de lluvia). El texto crudo original
  queda preservado sin cambios en `docs/preguntas/01-preguntas/01-preguntas_fuente.txt`. Cierra
  el bloqueo de HANK-TECH-054 (el insumo externo que esperaba).
- `docs/preguntas/01-preguntas/01-preguntas_normalizadas.md` (HANK-TECH-082): variante normalizada
  de las 24 preguntas de HANK-TECH-081 contra `data/tapalqueii.csv`, siguiendo HANK-ADR-019. Los 16
  campos ficticios se sustituyen por su campo real: tres se anclan por los lotes que
  mencionan (Il Garda→Montenegro, La Armonia→Capandeguy, Mis Hijos→Shaw, verificados por
  volumen de filas contra el campo real que comparte el mismo lote), los 13 restantes se
  resuelven por volumen total de filas sin reutilizar ningún campo ya asignado. "festuca" y
  "agropiro" (P07) se desambiguan contra las tres variantes reales de `Recurso` también por
  volumen (`Pastura de festuca` gana a `Pastura de agropiro y festuca`, que a su vez gana a
  `Pastura de agropiro`). Toda referencia temporal relativa ("hoy", "este mes", "esta
  primavera", "último trimestre", "un año seco como el 2022/2023", …) se resuelve contra la
  fecha de referencia fija 2026-08-21 (último dato del CSV), congelada en el documento junto
  con el mapeo de campos, para que las corridas sean comparables entre sí. P17 y P18 quedan
  marcadas `[IRREDUCIBLE: sin-columna-de-lluvia]` (el dataset no tiene columna de
  lluvia/precipitación) y se mantienen en el set igual.
- Backlog de la segunda ronda de preguntas (HANK-TECH-081..087): 24 preguntas reales aportadas por un productor/asesor del dominio (`docs/preguntas/01-preguntas/01-preguntas.md`) que se estructuran como markdown parseable con IDs estables, se corren contra el agente en dos variantes —literal y normalizada al dataset— con un subagente por pregunta, y se evalúan con el jurado de HANK-ADR-017. Cierra el bloqueo de HANK-TECH-054 (el insumo externo que esperaba). Del cruce contra `data/tapalqueii.csv` surge que ninguno de los 16 campos nombrados en las preguntas existe en el dataset (los lotes y recursos sí), que no hay columna de lluvia, y que "hoy"/"este mes" cae fuera del último dato (2026-08-21).
- Decisiones registradas: HANK-ADR-019 (correr las preguntas en dos variantes, con el mapeo de campos anclado en los lotes que sí existen y congelado en el repo, y fecha de referencia fija para las expresiones temporales) y HANK-ADR-020 (corrida con un subagente por pregunta y fragmentos JSON con ensamblado determinista, en vez de un script con concurrencia interna: aísla por proceso los dos problemas conocidos —`pyplot` no thread-safe y el singleton sin lock de `llm.py`— y separa lo caro, las llamadas a la API, de lo barato, el render).
- Agente `evaluador-dominio` (`.claude/agents/evaluador-dominio.md`, HANK-TECH-078): tercer jurado de HANK-ADR-017, evalúa si una respuesta ya generada por el chatbot le sirve a un productor rural de la Cuenca del Salado (unidades del productor, accionabilidad, salvedades de manejo ausentes, sobreafirmación) — no si la tool call es válida según el schema (`code-reviewer`) ni si el número se sostiene en los datos (`data-analyst`). Read-only: devuelve una boleta JSON (`veredicto`/`score`/`dimension`/`motivo`) en su respuesta de texto, no escribe archivos. Registrado en la tabla de routing y en "Reglas por tipo" de `CLAUDE.md`, y en `docs/diagrams/system_map.json` tras regenerar el mapa.
- Registro de validación de preguntas: `docs/preguntas/validacion/` con un JSON por pregunta (procedencia, errores detectados por el EDA, validación manual y los votos que emitieron los agentes al validarla) más una tabla resumen que se regenera al cambiar las preguntas o las respuestas. Backlog HANK-TECH-076..080; los votos los produce un jurado de tres agentes (`data-analyst`, `code-reviewer` y el nuevo `evaluador-dominio`) orquestado por `run-jurado.sh`.
- `scripts/validacion_preguntas.py` (HANK-TECH-076): implementa el registro de validación de HANK-ADR-018. `sync` parsea `docs/preguntas/00-preguntas_ejemplo.md` (categoría/número/pregunta/emoji ✅⏳) y `docs/preguntas/00-preguntas_respondidas.md` (tool call ejecutada por pregunta), crea `docs/preguntas/validacion/validacion.json` con una entrada por pregunta y separa explícitamente sus campos derivados (se pisan en cada corrida) de los curados (`validacion_manual`, `errores_detectados`, `votos`, `veredicto_final`: se preservan siempre); las preguntas que desaparecen del `.md` quedan `huerfana: true` sin perder su historial. `render` regenera `docs/preguntas/validacion/VALIDACION.md` (contadores + una fila por pregunta no huérfana) leyendo únicamente el JSON. Escritura atómica (temp file + `os.replace`) en ambos artefactos.
- Línea de base de `errores_detectados` sembrada en `validacion.json` (HANK-TECH-077) con el mapeo de la sección 8 del EDA (`docs/eda/eda_tapalqueii.md`, HANK-TECH-068) a las 20 preguntas de `docs/preguntas/00-preguntas_ejemplo.md`: 14 preguntas quedan con al menos un hallazgo registrado (etiqueta `invalida` o `matiza`, referencia al ticket que lo corrige) antes de correr los fixes HANK-TECH-070..074, para poder comparar el estado antes/después. Confirmado que un `sync` posterior preserva las entradas (campo curado).
- Backlog de corrección de los bugs que encontró el EDA (HANK-TECH-070..074, más HANK-TECH-075 como capacidad nueva): suma de `Superficie ha` inflada 322,3x, `groupby("Lote")` que mezcla lotes homónimos de campos distintos, suma de una tasa diaria presentada como producción acumulada, y `schema_summary` sin cobertura de nulos. Quedan en `pending` a propósito: se ejecutan después de la primera votación del jurado, para conservar la línea de base de qué estaba mal.
- Decisiones registradas: HANK-ADR-017 (jurado heterogéneo de agentes en vez de N corridas de un mismo juez, que mediría consistencia y no correctitud) y HANK-ADR-018 (registro de validación con JSON como fuente de verdad, tabla derivada, y separación explícita entre campos derivados y curados).
- Capacidad de análisis exploratorio (EDA) del toolkit: una skill `/eda` genérica y reutilizable desde cualquier proyecto, respaldada por un perfilador determinista (`eda_profile.py`) y por un agente `data-analyst` con mandato técnico y escritura acotada a artefactos de análisis. Queda registrado el backlog HANK-TECH-065..068 y HANK-TECH-069 (consolidación de hallazgos, `not_ready` hasta tener el informe).
- Skill `/eda <ruta-dataset> [--out <dir>]` (user-level, `~/.claude/commands/eda.md`, HANK-TECH-066): orquesta `eda_profile.py` (mide) + una lectura interpretativa del JSON resultante (interpreta), y escribe `<dir>/eda_<slug>.md` con ocho secciones fijas (ficha, calidad de datos, cardinalidad/jerarquía, cobertura temporal, consistencia interna, distribuciones/outliers, hallazgos clasificados invalida/matiza/anecdótico, implicancias). Sin argumento, explica el uso y lista los datasets de `data/` sin correr nada; nunca sobrescribe un informe existente sin avisar.
- Agente `data-analyst` (user-level, `~/.claude/agents/data-analyst.md`, HANK-TECH-067): especialista en EDA con pandas/matplotlib, escritura acotada a `docs/eda/**` y scripts `eda*.py`; nunca toca código de producto, tests, tickets ni ADRs. Registrado en la tabla de routing y en "Reglas por tipo" de `CLAUDE.md`, con la frontera vs `coder` (implementa producto) y vs `architect` (read-only, analiza código) explicitada.
- `scripts/system_map.py`: `discover()` ahora también incluye los agentes **user-level** (`~/.claude/agents/*.md`) referenciados explícitamente en la columna "Agente" de la tabla de routing de `CLAUDE.md` (p. ej. `cost-monitor`, `data-analyst`), sin arrastrar agentes user-level ajenos al proyecto (p. ej. `web-structure-researcher`). `system_map.json` suma los campos `agents` (lista completa) y `user_level_agents` (subconjunto user-level incluido), y el fingerprint de frescura ahora también depende de `CLAUDE.md`.
- Decisiones registradas: HANK-ADR-014 (EDA híbrido — el script mide, el modelo interpreta; skill genérica user-level) y HANK-ADR-015 (agente `data-analyst` con escritura acotada: escribe `docs/eda/**` y los scripts de análisis, nunca `src/chatbot/**` ni `app.py`).
- Alcance del proyecto: se incorpora un RAG sobre un corpus agronómico propio (~30-38 documentos de dominio forrajero/ganadero) para que el agente pueda interpretar y fundamentar los valores del CSV, citando fuentes, en vez de solo graficarlos. Queda registrado el backlog HANK-TECH-060 (épico) y HANK-TECH-061..064 (corpus e ingesta, índice híbrido y retrieval, integración al agente con citations, evaluación del retrieval).
- Decisiones registradas: HANK-ADR-011 (incorporar el RAG, condicionada a que la evaluación del retrieval se haga), HANK-ADR-012 (motor de retrieval híbrido BM25 + embeddings locales con fusión RRF) y HANK-ADR-013 (frontera entre conocimiento estructurado y corpus indexado: se calcula con la tabla, se cita con el RAG).
- EDA del dataset Tapalqué II completo (`docs/eda/eda_tapalqueii.md`, `tapalqueii_profile.json`, figuras y `scripts/eda_tapalqueii_adhoc.py`, HANK-TECH-068), con 3 hallazgos que invalidan análisis existentes del chatbot: (1) `pie_chart(agg="sum")` de `Superficie ha` agregada por `Recurso` sobreestima Campo natural en +22.8/+25 puntos (70.3%/72.5% medido vs 47.5% real), afectando la respuesta #20 de `docs/preguntas_respondidas.md`; (2) `groupby("Lote")` mezcla lotes físicamente distintos, ya que el 9.81% de los lotes están asociados a más de un `Campo`; (3) `agg="sum"` sobre `Kg MS ha/día` (tasa diaria) subestima ~5x la producción acumulada real, porque cada registro representa ~5 días de crecimiento y no 1.
- `scripts/run_pregunta.py` y `scripts/build_respuestas.py` (HANK-TECH-083): separan correr de
  ensamblar para la segunda ronda de preguntas (HANK-ADR-020). `run_pregunta.py --id P07 --variant
  literal|normalizada|both` corre `answer_trace` una vez por variante y escribe un fragmento
  JSON atómico (`.tmp` + `os.replace`) en `docs/preguntas/01-preguntas/_fragmentos/<variante>/
  <id>.json` con `schema_version`, metadata de corrida (`model`, `csv_rows`, `timestamp`,
  `duration_s`) y la traza completa de `answer_trace`; una excepción de la API (el primer
  `client.messages.create` no está protegido) se captura y el fragmento se escribe igual con
  `status: "error"`, para que la ausencia del archivo signifique siempre "el proceso murió",
  nunca "la API falló". `--dry-run` escribe un fragmento sintético con una `explanation`
  adversaria (heading, separador `---` suelto, bloque de backticks) sin llamar a la API.
  `build_respuestas.py` lee los fragmentos, valida cada uno (JSON parseable, claves requeridas,
  `status` dentro del enum `ok`/`ok_sin_texto`/`no_tool`/`failed`/`error`) y ensambla
  `docs/preguntas/01-preguntas/01-respuestas.md` con las dos variantes bajo cada pregunta
  (`#### Pxx — literal` / `#### Pxx — normalizada`); un fragmento faltante o corrupto hace
  fallar el ensamblado nombrando el ID y la variante, sin dejarlo pasar (`--only Pxx` para
  probar con pocos). `scripts/preguntas_io.py` centraliza el parser de los `.md` de preguntas
  (falla ante IDs duplicados o huecos en la numeración) y los renderers —extraídos de
  `demo_preguntas.py`, que ahora los importa— con sanitizado del texto libre del modelo:
  headings y separadores `---` sueltos se degradan a texto literal antes de insertarse en el
  documento ensamblado, y los bloques con backticks propios de la explicación quedan intactos.

### Fixed
- `demo_preguntas.py` (HANK-TECH-083, delegado por HANK-TECH-087): el default de `--output` apuntaba a
  `docs/preguntas_respondidas.md`, ruta que ya no existe; ahora apunta a la ruta vigente
  `docs/preguntas/00-preguntas_respondidas.md`.
- `agent.answer_trace`: cuando `_explain` lanza una excepción (p. ej. el LLM no devuelve texto en esa corrida), la función ya no la propaga ni descarta el resultado; cierra la figura matplotlib y conserva la tool call y los datos agregados con `status="ok_sin_texto"` y una nota, para no abortar un batch por el paso de prosa.
- `run-docs.sh`: se acepta `terminal_reason: "completed"` como estado terminal de éxito de la corrida headless del architect; antes abortaba con "terminal_reason inesperado" pese a `is_error=false` y `result` válido, impidiendo generar los docs.
- `run-docs.sh`: escritura del archivo de destino ahora es atómica (temp file + `os.replace`); un error durante la escritura ya no trunca el archivo previo, y el temporal se elimina si ocurre cualquier excepción.
- `CLAUDE.md`: corregida la ruta de recuperación de sesión (`Asistente/2026Q3_Chatbot` → `Asistente/04-Proyectos/2026Q3_Chatbot`) y actualizada la sección de Automatización para reflejar que el hook Stop ejecuta tanto `close_session.py` como `extract_usage.py`.
- `charts.pie_chart`: valores negativos tras la agregación ahora lanzan `ChartError` ("requiere valores no negativos") en lugar de propagar un `ValueError` de matplotlib no capturado.
- `charts.scatter_plot`: correlación con varianza cero ya no produce "nan" en el summary; se formatea como "N/A (varianza cero)".
- `charts.run_tool`: parámetros inesperados ahora lanzan `ChartError` en lugar de dejar escapar un `TypeError` al agente.
- `data.schema_summary`: columnas numéricas completamente NaN ya no producen "min=nan", "max=nan" ni "media=nan"; se describen como "numérica (sin datos válidos)".
- `agent.answer()`: la figura matplotlib creada por `run_tool` ahora se cierra con `plt.close(fig)` si `_explain` lanza, eliminando la fuga de memoria en el path de error.
- `agent.answer()`: cuando Claude responde con texto sin elegir una tool, se lanza un error
  específico ("respondió con texto en lugar de generar un gráfico") en vez del genérico de
  params inválidos, facilitando el diagnóstico.
- `agent.answer`: se agrega `tool_choice={"type": "any"}` en la llamada principal al LLM,
  garantizando que Claude siempre seleccione una tool y eliminando el `RuntimeError` que
  ocurría cuando el modelo tendía a responder solo con texto.
- `charts._aggregate`: cuando `agg != "count"` e `y` no se provee, ahora lanza `ChartError`
  con un mensaje orientativo en lugar de propagar un `KeyError` no capturado.
- `app.py`: los errores de `ChartError` y `RuntimeError` en el handler de consultas ahora
  muestran mensajes genéricos al usuario; el traceback completo se imprime solo en `stderr`,
  sin exponer detalles del schema ni rutas/credenciales internas.
- `app.py`: los errores internos ya no exponen rutas del servidor ni trazas de pila en la UI.
  `FileNotFoundError` en carga del CSV muestra mensaje genérico y detiene la app.
- `app.py`: las figuras matplotlib se serializan a PNG en un `BytesIO` y se cierran con
  `plt.close(fig)` inmediatamente después de generarse, eliminando la fuga de memoria y el
  `RuntimeWarning` que aparecía tras ~20 consultas en una misma sesión.
- `.venv` recreado con Python 3.11.13 (pyenv) tras el movimiento del proyecto a `04-Proyectos/`;
  los shebangs de `.venv/bin/` apuntan ahora a la ruta correcta y `pytest` vuelve a ejecutarse.
- Enlaces colgados a `docs/preguntas_ejemplo.md`/`docs/preguntas_respondidas.md` (movidos a
  `docs/preguntas/00-preguntas_ejemplo.md`/`docs/preguntas/00-preguntas_respondidas.md`)
  actualizados en `README.md`, `docs/eda/eda_tapalqueii.md`, la referencia cruzada del propio
  doc de preguntas, y los tickets abiertos que los citaban (HANK-TECH-054, HANK-TECH-055, HANK-TECH-057,
  HANK-TECH-058, HANK-TECH-064, HANK-TECH-069); HANK-TECH-054 suma además el puntero al archivo que lo satisface
  (`docs/preguntas/01-preguntas/01-preguntas.md`), y HANK-TECH-056 queda acotado a consumir
  `01-respuestas.md` (HANK-TECH-084) en lugar de volver a correr las preguntas (HANK-TECH-087). El
  histórico (`CHANGELOG.md`, `02-System/tickets.json`, tickets `done`) no se toca.

### Added
- `docs/preguntas_respondidas.md` + `scripts/demo_preguntas.py`: documento autogenerado que recorre las preguntas respondibles hoy, ejecuta el loop agéntico real (tool use contra la API) y muestra —en lugar del gráfico— las llamadas (tool calls) que hace el agente y su texto de respuesta. Regenerable con `.venv/bin/python scripts/demo_preguntas.py` (acepta `--limit N` para pruebas baratas).
- `agent.answer_trace(query, df, schema)`: variante del loop de `answer` que captura las tool calls (name + input, incluidos reintentos) y la explicación sin renderizar el gráfico; devuelve `{query, calls, summary, explanation, status}`. Fuerza una sola tool por turno con `disable_parallel_tool_use` para evitar que el agente emita varios `tool_use` en paralelo.
- `charts._apply_filters`: nueva función privada que aplica filtrado por categoría (`filter_col`/`filter_val`) y por rango de fechas (`date_from`/`date_to`) al DataFrame antes de graficar. Lanza `ChartError` legible si la columna no existe, si el valor no está en la columna, o si el resultado queda vacío.
- Cuatro parámetros opcionales de filtrado (`filter_col`, `filter_val`, `date_from`, `date_to`) agregados a las firmas de `bar_chart`, `line_chart`, `scatter_plot`, `histogram` y `pie_chart`.
- Los schemas JSON de `TOOLS` incluyen los cuatro parámetros de filtrado en cada tool, para que Claude los use vía tool use.
- System prompt del agente ampliado con sección "Parámetros de filtrado disponibles en todas las tools" con ejemplos de uso.
- 11 tests nuevos de filtrado en `tests/test_charts.py` (HANK-TECH-051).
- `data.enrich_temporal`: nueva función que agrega columnas derivadas `Anio` (str) y
  `Estacion` (str: Verano/Otoño/Invierno/Primavera, hemisferio sur) al DataFrame a partir
  de la columna `Fecha`; se invoca automáticamente en `load_csv`.
- `agent._system_prompt`: nota sobre columnas derivadas `Anio` y `Estacion` añadida al
  system prompt, para que el agente las use en consultas por campaña o estación.
- Tests de `enrich_temporal` en `tests/test_data.py`: cobertura de estaciones por mes,
  año correcto, y conversión desde string a datetime.
- Curado de 20 preguntas de ejemplo forrajeras en `docs/preguntas_ejemplo.md`, organizadas
  en 6 categorías (tasas de crecimiento, campañas, sequía, soporte animal, demanda, estacionalidad)
  con leyenda ✅/⏳ que indica feasibility con las tools actuales.
- Ejemplos del `README.md` actualizados al dominio ganadero/forrajero con enlace a
  `docs/preguntas_ejemplo.md` (reemplaza los ejemplos genéricos de ventas/margen/unidades).
- Sugerencias de preguntas de ejemplo en la UI Streamlit: expander colapsable visible
  cuando el historial está vacío, con 4 preguntas respondibles hoy.
- `CLAUDE.md`: tabla de routing y regla "Documentación autogenerada" actualizadas para
  reflejar que `run-docs.sh` también genera `docs/flujo_producto.md` (narrativa + diagrama
  Mermaid del flujo end-to-end) y `docs/diagrams/product_flow.*`.
- `run-docs.sh`: prompts del architect (`PROMPT_ARQ`, `PROMPT_API`) actualizados para emitir
  un cross-reference a `docs/flujo_producto.md` en los docs autogenerados; el enlace
  sobrevive a cada regeneración al estar en el prompt, no en el archivo de destino.
- `CLAUDE.md`: nuevo activador de documentación autogenerada ("generá la documentación", `./run-docs.sh`) en la tabla de routing y sección de reglas por tipo, siguiendo la protección contra ejecución implícita.
- `scripts/system_map.py`: `run-docs.sh` registrado en el inventario de scripts (`discover()`, `run_ids`, aristas del diagrama).
- `run-docs.sh`: script headless que invoca al architect para generar `docs/arquitectura_sistema.md` y `docs/api_src_chatbot.md`; parsea el JSON de salida y falla limpio (sin sobrescribir archivos previos) ante error de infraestructura; el architect permanece read-only.
- HANK-ADR-005: documentada la decisión de proceso separado de documentación autogenerada por el architect (wrapper bash headless, architect permanece read-only; patrón tomado de `run-sanity.sh`).
- `VARIABLES.md`: creado en la raíz del proyecto; documenta todas las variables de configuración del toolkit (settings.json, toolkit-manifest.json) con descripción y criterio de edición.
- Routing de CLAUDE.md: nuevas filas en la tabla para `diagram-designer`, `scripts/system_map.py` y ejecución en batch paralelo (`run-parallel.sh`); sección descriptiva "Mapa del sistema"; reglas `execution-rule.md` y `decisiones-rule.md` en "Reglas de conducta activas".
- `tests/test_agent.py`: suite de 5 tests para `chatbot.agent.answer` con mocks del SDK de Anthropic, cubriendo camino feliz, reintento tras `ChartError`, reintentos agotados, respuesta sin tool_use y texto vacío en `_explain`.
- HANK-ADR-004 formalizada: documenta la decisión de acoplar directamente al SDK de Anthropic
  sin capa de abstracción de LLM, con análisis de trade-offs entre simplicidad (opción elegida)
  y portabilidad de proveedor (LangChain/LiteLLM/interfaz propia).
- HANK-ADR-003 formalizada: documenta la elección de Streamlit como interfaz web del chatbot, con análisis de trade-offs frente a Flask+frontend, FastAPI+React y Gradio.
- HANK-ADR-002 formalizada: documenta la decisión de usar tools predefinidas de graficado
  (tool use del SDK) en lugar de ejecutar código Python generado por el LLM, con análisis
  de tres opciones (tools predefinidas, codegen/exec, templates parametrizados) y sus
  trade-offs de seguridad, predecibilidad y extensibilidad.
- `app.py`: validación de input del usuario antes de llamar a la API; inputs vacíos o de
  más de 2000 caracteres muestran una advertencia (`st.warning`) y no invocan al agente.
- MVP del chatbot: carga de un CSV, tools de graficado predefinidas (`bar_chart`,
  `line_chart`, `scatter_plot`, `histogram`, `pie_chart`) elegidas por Claude vía tool use,
  render con Matplotlib y explicación en texto, expuesto en una UI Streamlit (`app.py`).
- Suite de tests de `data.py` y `charts.py` (12 tests, sin dependencia de API key).
- Infraestructura del toolkit (agentes, sistema de tickets, sesiones, sanity, changelog)
  scaffoldeada con `init.py`; backlog inicial con HANK-TECH-001 (validación end-to-end) y
  HANK-TECH-002 (entorno Python).

### Changed
- `docs/preguntas_ejemplo.md`: leyenda corregida — 14 de 20 preguntas ya son respondibles hoy (antes 6). Se re-marcan ✅ las que habilitaron HANK-TECH-050 (campaña/estación), HANK-TECH-051 (filtros) y HANK-TECH-052 (`soporte_animal`); la nota al pie ahora aclara cuáles siguen ⏳ (detección de anomalías, carga por campo, demanda inversa) y enlaza `docs/preguntas_respondidas.md`.
- `CLAUDE.md`: blockquote inicial actualizado para reflejar que la zona de dominio fue reencuadrada al dominio forrajero/ganadero (HANK-TECH-031); se aclara que `GITHUB_ENABLED` permanece en `false` hasta completar HANK-TECH-035; sección "Agregar un ticket nuevo al registro" menciona `scripts/register_ticket.py` como helper de alta.
- `CLAUDE.md`: reencuadre de la zona de dominio al dominio real forrajero/ganadero y usuario rural no técnico; se documenta que el proyecto se versiona por GitHub (requisito del TP).
- `tests/test_charts.py` y `tests/test_data.py` desacoplados de `data/sample.csv`: los tests usan un fixture `sample_df` en memoria definido en `tests/conftest.py`, eliminando la dependencia del CSV en disco. `conftest.py` incluye también un fixture `autouse` que cierra todas las figuras matplotlib al finalizar cada test, eliminando los warnings de figuras sin cerrar.
- `agent._explain()`: ya no envía `tools=` en la llamada de explicación; con la generación de
  la explicación no se usan tools, así que enviarlas solo inflaba el conteo de tokens del turno.
- `pyproject.toml`: se agrega sección `[tool.pytest.ini_options]` con `pythonpath = ["src"]`
  para que pytest resuelva imports del paquete `chatbot` sin necesidad de instalación previa
  (`pip install -e .` u otro mecanismo de editable install).
- `requirements.txt` reducido a `-e .` + `pytest>=7.0`; las dependencias de producción
  se delegan a `pyproject.toml` como fuente de verdad, eliminando la duplicación.
- Entorno Python migrado de conda a `.venv` standalone con Python 3.11.13 (pyenv).
  El intérprete ya no depende de conda; `pyvenv.cfg` apunta a `~/.pyenv/versions/3.11.13`.
- `.gitignore`: agrega `data/*.csv` (excluye datasets reales) con excepción explícita
  `!data/sample.csv` para que el CSV de ejemplo siga siendo versionable.
