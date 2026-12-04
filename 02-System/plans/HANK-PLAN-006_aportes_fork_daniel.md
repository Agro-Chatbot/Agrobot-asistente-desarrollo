# HANK-PLAN-006 — Incorporar los aportes restantes del fork de Daniel

Sesión: `20261121-V17_aportes_fork_daniel` · S-198 · `/construir`

## Contexto

En la sesión 20261121-V08 se adoptó solo el modo SQL del fork `danielkolod/AgroBot-Hank`
(25 commits sobre `627797d`), y el multi-turno ya estaba. La observabilidad quedó cubierta con
MLflow (HANK-ADR-048, sesión V16), así que el `add_observer` del fork no se porta. Ahora el usuario
quiere el resto: UI nueva + estilo de gráficos, `service.py`, proveedores LLM extra y lectura
robusta de CSV/XLSX. Quedan afuera `eval_preguntas.py` (lo cubren `run_pregunta.py` y la auditoría),
`iniciar.bat`/`.replit` (despliegue, fuera de alcance) y la tabla `campos` (lat/lon), porque no
tenemos `Tabla_campos_latlon.*` en `data/`.

Fuente de referencia: el fork clonado en
`/private/tmp/claude-501/-Users-mac-Asistente-04-Proyectos-Chatbot-Hank-agro/ee6f2568-232e-4e41-82f0-236a0b38faaf/scratchpad/fork/repo`
(si se borra, se vuelve a clonar con `gh repo clone danielkolod/AgroBot-Hank`). Se porta adaptando
el código a nuestro modelo: dos datasets `tasas`/`precipitaciones` + almacén siempre activo, prefijos
`HANK-` y `answer(query, df, schema, history, warehouse)`. No se copia tal cual.

## Paso 0 — Arranque (protocolo)

- `git -C ~/.claude pull --ff-only --autostash` y lo mismo en `~/Asistente`, más `/project-status Chatbot-Hank_agro`.
- Sesión nueva `20261121-V17_aportes_fork_daniel` (`docs/sessions/` + índice). Alta de una S-NN
  (P2, `proyecto=<slug de Chatbot-Hank>`, tipo feature) con `sesiones.py add` + `vincular`.

## Paso 1 — Plan, ADRs, tickets

- `02-System/plans/HANK-PLAN-006_aportes_fork_daniel.md`.
- **HANK-ADR-049**: proveedores LLM intercambiables vía `LLM_PROVIDER` (anthropic por defecto;
  gemini/groq/openrouter/openai_compat con el adaptador `llm_openai.py`). Supersede a HANK-ADR-004
  y se marca así en `decisions.json`. Consecuencia: el autolog de MLflow solo traza Anthropic.
- **HANK-ADR-050**: capa `service.py` entre la UI y la lógica de IA (`load_dataset()`, `ask()` y
  `Reply(kind, text, image_png)`).
- Tickets (`register_ticket.py` + `writes`/`depends_on`/`origen` en `tickets.json`):

| Ticket | Qué | writes principales | depends_on |
|---|---|---|---|
| HANK-TECH-211 | `service.py`: `Dataset`, `Reply`, `ask()` con validación de largo, manejo de errores y PNG; `app.py` pasa a usarlo sin importar agent/charts/matplotlib; `tests/test_service.py` | `src/chatbot/service.py`, `app.py` | — |
| HANK-TECH-212 | Estilo de gráficos: paleta verde/maíz, fondo crema, valores en barras, dona en pie, leyendas largas abajo, ticks X en líneas con pocos valores, `_bonito` ("Anio"→"Año") solo en lo que se dibuja (el summary no cambia) | `charts/style.py`, `charts/basic.py`, `charts/soporte.py` | — |
| HANK-TECH-213 | Proveedores LLM: `config.PROVIDERS`/`LLM_PROVIDER`, `llm_openai.py` (adaptador con la interfaz `messages.create`, incluido tool use), `get_client()` por proveedor, `.env.example`; MLflow autolog solo si el proveedor es anthropic; `tests/test_llm_openai.py` | `llm.py`, `llm_openai.py`, `config.py`, `.env.example`, `pyproject.toml` (dep `openai`) | — |
| HANK-TECH-214 | Lectura robusta: `decode_robust`, `read_csv_robust`, `read_table_file` (.xlsx, hoja `datos`); `load_precipitaciones` deja el parche `encoding_errors="replace"`; ajustes del prompt SQL que nos falten (fechas relativas contra la última fecha con datos, "salida del invierno" 1/8–30/9, total parcial si el período está incompleto) | `data.py`, `prompt/sql.py`, `tests/test_data_robust.py` | — |
| HANK-TECH-215 | UI nueva: portada "AgroBot" (marca, titular y foto con degradé), accesos rápidos 2x2, FAQ en `st.popover`, avatares, caja de preguntas fija tras la primera consulta, tablas anchas con scroll, expander "Sobre los datos" con aviso de IA | `app.py`, `ui_theme.py`, `.streamlit/config.toml`, `static/fondo.jpg` | 211 |

- CHANGELOG (Added/Changed por ticket y plan) y CLAUDE.md (stack: proveedores; entidades: `service.py`).

## Paso 2 — Refinamiento

`refine_loop.sh` sobre 211–215 hasta que estén READY. Revisar en el refinamiento la licencia y
origen de `static/fondo.jpg` (`static/LEEME.md` del fork); si no es reutilizable, el ticket 215
queda con fondo opcional (sin foto por defecto).

## Paso 3 — Ejecución

`./run-parallel.sh --dry-run --auto HANK-TECH-211 … 215` y después `--auto` con los mismos IDs.
Ola 1: 211, 212, 213 y 214. Ola 2: 215.

## Paso 4 — Verificación

- `.venv/bin/python -m pytest -q`: los 3 fallos previos (HANK-TECH-189) siguen siendo los únicos.
- Una pregunta real con `scripts/run_pregunta.py --id P01 --variant literal`. Antes, chequear la key
  con `count_tokens`, porque la sesión V15 quedó con 401.
- `streamlit run app.py`: portada, acceso rápido, gráfico con estilo nuevo, pregunta de seguimiento
  y una con SQL. Sumar estos casos a HANK-TECH-207 si la validación manual queda diferida.
- `LLM_PROVIDER=gemini` (o groq) solo si el usuario tiene key; si no, alcanza con el test del adaptador.

## Paso 5 — Export y cierre

- MANIFEST del overlay `export/AgroBot-Hank/` con los archivos nuevos (`service.py`, `llm_openai.py`,
  `static/`, `.streamlit/config.toml`, `.env.example`, ADR-049/050). Después `export_agrobot.py`,
  los tests del clon (`PYTHONPATH=src ../Chatbot-Hank_agro/.venv/bin/python -m pytest`) y
  commit + push a `origin` y `org` con el credential helper de gh (ruta absoluta), con confirmación
  del usuario antes del push.
- `/salir`: sesión, CHANGELOG y MEMORY.
