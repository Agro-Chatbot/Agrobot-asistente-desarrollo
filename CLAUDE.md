# CLAUDE.md — chatbot

## Objetivo del proyecto

MVP de un chatbot de análisis de datos forrajeros/ganaderos orientado a un usuario rural
no técnico. Recibe consultas en lenguaje natural sobre un dataset CSV de tasas de
crecimiento de pasturas y responde con un gráfico + texto que lo explica.

Casos de uso principales:
- Tasas de crecimiento de pasturas por lote/campaña/período.
- Soporte animal (cantidad de animales que soporta un lote o campaña en un período).
- Comparación entre campañas (rendimiento relativo de lotes o períodos).
- Impacto de sequía/clima en el crecimiento del recurso forrajero.
- Demanda animal y raciones (cuánto pasto necesita un conjunto de animales).

Alcance (MVP):
- Un solo archivo CSV (ruta en `CSV_PATH`).
- Interfaz web con Streamlit.
- Gráficos generados por **tools predefinidas** (Claude elige vía tool use, con parámetros
  validados). El único código generado que se ejecuta es un SELECT sobre un DuckDB aislado
  (tool `consultar_sql`, HANK-ADR-047).
- Matplotlib (PNG estáticos).
- Multi-turno dentro de la sesión del navegador (últimos 5 turnos, HANK-ADR-046).

Fuera de alcance por ahora: múltiples datasets, persistencia del historial entre sesiones / memoria conversacional avanzada,
autenticación, despliegue.

Contexto académico: Trabajo Práctico Integrador de IA Agéntica, Maestría en Explotación
de Datos, UBA; entregable evaluado. Ver `docs/presentaciones/` (consignas y propuesta) y
`docs/00-primeras_aproximaciones.md` (contexto de dominio y anteproyecto).

## Entidades principales

- **Dataset** (`src/chatbot/data.py`): un CSV cargado en un `DataFrame`; `schema_summary`
  produce el resumen de columnas/tipos que va al system prompt.
- **Tools de graficado** (paquete `src/chatbot/charts/`, dict `TOOLS` en `registry.py`):
  `bar_chart`, `line_chart`, `scatter_plot`, `histogram`, `pie_chart` y `soporte_animal`. Cada una
  valida columnas/tipos y levanta `ChartError` legible que Claude puede corregir.
- **System prompt** (`src/chatbot/prompt/`): un módulo por sección (clima, ganadería, soporte,
  sql, conversación, límites, etc.), armado por `system_prompt(schema, sql=...)`.
- **Almacén SQL** (`src/chatbot/warehouse.py`): DuckDB en memoria con `tasas` y `precipitaciones`;
  el agente lo consulta con la tool `consultar_sql` (un SELECT, sin archivos, 20k filas, 15 s).
  Arquitectura: `docs/arquitectura_modo_sql.md` (HANK-ADR-047).
- **Agente** (`src/chatbot/agent.py`, `answer`): orquesta consulta → tool_use → render →
  explicación (1 reintento ante params inválidos); con almacén, loop de hasta 8 pasos
  (`_sql_loop`).
- **Servicio** (`src/chatbot/service.py`, HANK-ADR-050): frontera UI/lógica; `load_dataset()` y
  `ask()` devuelven un `Reply(kind, text, image_png)`.
- **UI** (`app.py`, `ui_theme.py`): chat Streamlit "AgroBot" (portada, accesos rápidos, FAQ); solo
  dibuja lo que devuelve `service`.

## Stack

- Python 3.10+ (entorno en `.venv`), paquete instalable (`pyproject.toml`, `src/chatbot`).
- `anthropic` (SDK), `pandas`, `matplotlib`, `streamlit`, `python-dotenv`, `duckdb`, `openpyxl`.
  Extras: `observabilidad` (MLflow, trazas con `MLFLOW_TRACKING_URI`, HANK-ADR-048) y `proveedores`.
- Modelo por defecto: `claude-sonnet-4-6` (configurable en `.env` vía `LLM_MODEL`).
- Proveedor configurable con `LLM_PROVIDER` (`anthropic` por defecto; `gemini`, `groq`, `openrouter`,
  `openai_compat` vía `llm_openai.py`, extra `proveedores`), HANK-ADR-049.
- Comandos: `pip install -r requirements.txt && pip install -e .`, `streamlit run app.py`,
  `pytest -q`.

## Restricciones y decisiones específicas

- Se publica **la solución**, no el toolkit (HANK-ADR-039): el repo publicado es
  `LichiReinoso/AgroBot-Hank`, privado. El flujo es `python3 scripts/export_agrobot.py`, que
  copia la lista blanca del proyecto más el overlay `export/AgroBot-Hank/` al clon hermano
  `../AgroBot-Hank_solution/`; desde ese clon se hace `git add -A && git commit && git push` a mano.
  El toolkit no tiene `.git` propio: vive en el monorepo `~/Asistente` (`GITHUB_ENABLED=false`, sin
  ramas `ticket/*`). `GITHUB_REPO` nombra el repo publicado. Remote `org` →
  `Agro-Chatbot/AgroBot-Hank` (privado, misma historia): no está configurado en el clon de Windows
  (solo `origin`); si existe, cada push va a `origin` y a `org`.
- Español en documentación y lógica de negocio; inglés en nombres de módulos/funciones.
- Las claves viven en `.env` (nunca versionado).
- Los gráficos se generan por tools predefinidas; del código generado por el LLM solo se ejecuta
  SQL `SELECT` en un DuckDB aislado (HANK-ADR-047, supersede HANK-ADR-002)
  (decisión de seguridad/predecibilidad del MVP).

Detalle de cada decisión: ADR en `02-System/decisions/` (convención en `toolkit-rule.md`).

## Estado actual

Última sesión: 2026-11-21 (multi-turno, modo SQL y aportes del fork `danielkolod/AgroBot-Hank`,
HANK-PLAN-004..006). Tickets: 5 `ready` (RAG HANK-TECH-062/063, HANK-TECH-158, 172, 180) y 9
`blocked`: el mapeo real de campos espera un insumo del usuario (HANK-TECH-086); la corrida de
verificación del golden set quedó a medias por crédito de API agotado (HANK-TECH-164, etapa 2
~USD 28) y la curación de `respuesta_esperada` espera a esa corrida (HANK-TECH-165).

## Referencias

- Flujo y arquitectura: `docs/flujo_producto.md`, `docs/arquitectura_sistema.md`,
  `docs/arquitectura_modo_sql.md`, `docs/api_src_chatbot.md` (autogeneradas por `run-docs.sh`,
  salvo la del modo SQL).
- Preguntas modelo, jurado y auditoría: `docs/preguntas/` (`FLUJO.md`, `auditoria/README.md`).
- Presentación y guion de demo: `docs/presentacion-agrobot-hank/`. EDA: `docs/eda/`.
- Base de conocimiento: `knowledge/` (vacía; índice con `scripts/kb_search.py`).

---

# Infraestructura del toolkit

Routing de agentes, protección contra ejecución implícita, sesiones, tickets y ADR viven en
`.claude/rules/toolkit-rule.md` (se actualiza con `init.py --update-agents` / `/homologacion`; no
copiarlos acá). Lo propio de este proyecto va en `## Overrides del toolkit`.

## Overrides del toolkit

Routing propio (se suma a la tabla de la regla):

| Tipo de solicitud | Agente | Activadores explícitos |
|---|---|---|
| EDA del dataset | Main → `data-analyst` (user-level) | "hacé un EDA de", "analizá el dataset", "perfilá el CSV", `/eda` |
| Utilidad de dominio de una respuesta | Main → `evaluador-dominio` | "evaluá esta respuesta", "¿esto le sirve a un productor?", `./run-jurado.sh` |
| Completitud contra el golden set | Main → `auditor-respuestas` | "auditá las respuestas", `./run-auditoria.sh [--capturar]` |
| Documentación autogenerada | Main → `./run-docs.sh` (architect headless) | "generá la documentación", "documentá el sistema y el código" |

- `data-analyst` escribe solo `docs/eda/**` y `eda*.py`; nunca código de producto, tests, tickets
  ni ADR. Un hallazgo que exige código se reporta para el backlog.
- Jurado (HANK-ADR-017/018): `evaluador-dominio`, `data-analyst` y `code-reviewer`, mayoría 2-de-3,
  veredicto en `docs/preguntas/validacion/validacion.json`. Vota, no corrige.
- Auditoría (HANK-ADR-023/024/025): un voto por pregunta contra `respuesta_esperada`, `faltantes[]`
  con `tipo ∈ {dato, conocimiento_dominio, tool, prompt}`, en `docs/preguntas/auditoria/`. No vota
  en el jurado; la captura al backlog es opt-in (`--capturar` → `backlog-manager`).
- `run-docs.sh` regenera las 3 docs de `docs/` y `docs/diagrams/product_flow.*`; no toca código.
- No aplican: `diagram-designer`, `security-reviewer`, `test-writer` (sin uso) y `chart-builder`
  (los gráficos son código de producto en `src/chatbot/charts/`, los hace el `coder`).
- `github-sync`: sin uso con `GITHUB_ENABLED=false`; la publicación es `export_agrobot.py` + push
  manual desde `../AgroBot-Hank_solution/`.
- Hook `Stop`: además de `close_session.py` corre `extract_usage.py` (`.claude/settings.json`).
