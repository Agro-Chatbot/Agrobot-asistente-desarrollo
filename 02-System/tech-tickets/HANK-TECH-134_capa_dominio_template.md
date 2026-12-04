---
domain: tech
type: tech-ticket
discovered_from: 20260914-V01_workflow_auditoria_y_chatbot_template
---

# HANK-TECH-134 — Capa de dominio `chatbot.domain` y desacople de `data.py` / `charts.py` en el template

## Objetivo

Que todo el conocimiento forrajero (columnas literales `Fecha` / `Lote` / `Kg MS ha/día` /
`Superficie ha`, `enrich_temporal`, `soporte_animal`, ejemplos en descripciones de schema) salga del
core del template y quede en un plugin `Domain` registrable, con `generic` por defecto y `forrajero`
como ejemplo.

## Contexto

Decisión: **HANK-ADR-027** (`02-System/decisions/HANK-ADR-027_plugin_dominio_dataclass.md`). Trabaja
exclusivamente sobre `$TEMPLATE_ROOT/src/chatbot/` (copia verbatim de HANK-TECH-133). Leer primero
`$TEMPLATE_ROOT/src/chatbot/{data,charts,agent}.py` para ubicar `enrich_temporal`,
`_MONTH_TO_ESTACION`, `_apply_filters`, `_require_column`, `_require_numeric`, `_new_figure`,
`soporte_animal`, `_FILTER_PROPERTIES`, `TOOLS`, `tool_schemas`, `run_tool`. El `prompt_extra`
forrajero se extrae de `_system_prompt` en `agent.py` (bloques "Columnas derivadas" y
"Tool soporte_animal") **sin modificar `agent.py`** (eso es HANK-TECH-135). El `audit_context` se
sintetiza del heading "Contexto de dominio" de `$PROJECT_ROOT/.claude/agents/evaluador-dominio.md`
(campaña = año calendario HANK-ADR-006, estaciones hemisferio sur HANK-ADR-007, EV = 8 kg MS/día HANK-ADR-010,
estimación potencial sin pérdidas).

- **Origen:** sesión `20260914-V01_workflow_auditoria_y_chatbot_template` (plan aprobado 2026-09-14).
- **Esfuerzo estimado:** L.
- **`writes`:** `../chatbot_template/src/chatbot/domain/__init__.py`, `../chatbot_template/src/chatbot/domain/base.py`, `../chatbot_template/src/chatbot/domain/generic.py`, `../chatbot_template/src/chatbot/domain/forrajero.py`, `../chatbot_template/src/chatbot/data.py`, `../chatbot_template/src/chatbot/charts.py`, `../chatbot_template/src/chatbot/config.py`, `../chatbot_template/tests/test_data.py`, `../chatbot_template/tests/test_charts.py`, `../chatbot_template/tests/test_domain.py`, `../chatbot_template/tests/test_domain_forrajero.py`, `../chatbot_template/tests/fake_domain.py`, `../chatbot_template/tests/test_agent.py` (solo `xfail`), `../chatbot_template/CHANGELOG.md`, `CHANGELOG.md`.

## Prioridad

`P0 — Bloqueante`

## Dependencias

- HANK-TECH-133 — **funcional** (existe el esqueleto con el core copiado).

## Tareas

1. `src/chatbot/domain/base.py`: `@dataclass(frozen=True) class Domain` con `name: str`,
   `description: str = ""`, `icon: str = "📊"`, `date_column: str | None = None`,
   `enrich: Callable[[pd.DataFrame], pd.DataFrame] | None = None`, `tools: dict = field(default_factory=dict)`
   (mismo formato `{"fn", "schema"}` que `charts.BASE_TOOLS`), `prompt_extra: str = ""`,
   `example_questions: tuple[str, ...] = ()`, `audit_context: str = ""`.
2. `src/chatbot/domain/__init__.py`: `BUILTIN = {"generic", "forrajero"}`;
   `load_domain(spec: str | None = None) -> Domain`: `None` → `config.CHATBOT_DOMAIN`; builtin →
   `importlib.import_module(f"chatbot.domain.{spec}").DOMAIN`; `"paquete.modulo:ATTR"` → importlib +
   `getattr`; `ValueError` legible si no existe o el objeto no es `Domain`.
3. `config.py`: agregar `CHATBOT_DOMAIN = os.getenv("CHATBOT_DOMAIN", "generic")`.
4. `data.py`: eliminar `enrich_temporal` y `_MONTH_TO_ESTACION`; `load_csv(path, enrich=None)` aplica
   `enrich(df)` si no es `None`. `schema_summary` / `is_numeric` sin cambios.
5. `charts.py`: (a) renombrar a públicos `apply_filters`, `require_column`, `require_numeric`,
   `new_figure` (API para tools de dominio); (b) `apply_filters(..., date_column=None)`: si hay
   `date_from`/`date_to` y `date_column is None` → `ChartError("Este dataset no tiene configurada una
   columna de fecha; no se pueden aplicar date_from/date_to.")`; (c) las 5 tools base aceptan
   `date_column=None` y lo pasan; (d) `_FILTER_PROPERTIES` sin ejemplos de dominio ("Filtra por la
   columna de fecha configurada por el dominio"); (e) eliminar `soporte_animal`; `TOOLS` → `BASE_TOOLS`;
   (f) `build_tools(domain) -> dict` = base con `functools.partial(fn, date_column=domain.date_column)`
   ∪ `domain.tools` (colisión de nombre → `ValueError`); (g) `tool_schemas(tools)` y
   `run_tool(tools, name, df, params)` reciben el dict.
6. `domain/generic.py`: `DOMAIN = Domain(name="generic", description="Dataset tabular genérico")`.
7. `domain/forrajero.py`: mover `enrich_temporal` (+ mapa de estaciones), `soporte_animal`
   (importando los helpers públicos de `charts`) y su schema; `date_column="Fecha"`, `icon="🌾"`,
   `prompt_extra` (bloques del system prompt actual), `example_questions` (las 4 preguntas del expander
   de `$PROJECT_ROOT/app.py`), `audit_context` (síntesis del contexto de dominio).
8. Tests: mover `test_enrich_temporal_*` de `test_data.py` y `test_soporte_animal_*` /
   `test_soporte_animal_en_tools` de `test_charts.py` a `tests/test_domain_forrajero.py` (usar
   `build_tools(forrajero.DOMAIN)`); actualizar `test_charts.py` a `BASE_TOOLS` / `build_tools` /
   `run_tool(tools, ...)` y `filterable_df` pasando `date_column="Fecha"`; nuevo `tests/test_domain.py`:
   `load_domain()` default generic; `load_domain("forrajero").name`; `load_domain("no_existe")` →
   `ValueError`; dotted path `"fake_domain:DOMAIN"` (crear `tests/fake_domain.py` con un `Domain`
   mínimo; `tests/` está en `sys.path` bajo pytest); `len(build_tools(generic)) == 5`,
   `len(build_tools(forrajero)) == 6`; date filter con generic → `ChartError`; colisión de nombre de
   tool → `ValueError`.
9. `agent.py` **no se toca** en este ticket. Si algún test de `test_agent.py` falla por el cambio de
   firma de `tool_schemas` / `run_tool`, marcarlo `@pytest.mark.xfail(reason="HANK-TECH-135")` (máximo 2).
10. Verificación + entradas en ambos `CHANGELOG.md`.

## Criterios de aceptación

- `grep -n "Fecha\|Lote\|Kg MS\|Superficie\|Recurso\|Campo natural\|Estacion\|Anio" "$TEMPLATE_ROOT/src/chatbot/charts.py" "$TEMPLATE_ROOT/src/chatbot/data.py"` = 0 líneas.
- `grep -c "def soporte_animal\|def enrich_temporal" "$TEMPLATE_ROOT/src/chatbot/domain/forrajero.py"` = 2.
- `cd "$TEMPLATE_ROOT" && .venv/bin/python -c "from chatbot.domain import load_domain; from chatbot.charts import build_tools; print(len(build_tools(load_domain('generic'))), len(build_tools(load_domain('forrajero'))))"` → `5 6`.
- `cd "$TEMPLATE_ROOT" && .venv/bin/python -m pytest -q` verde (xfails permitidos solo en `test_agent.py`, ≤ 2).
- Entradas en ambos `CHANGELOG.md` con `HANK-TECH-134`.

## Fuera de alcance

- `agent.py` (HANK-TECH-135), CLI (HANK-TECH-137), Streamlit (HANK-TECH-138), README (HANK-TECH-142), backport al proyecto actual (HANK-TECH-144).

## Tickets relacionados

- Depende de: HANK-TECH-133. Bloquea: HANK-TECH-135, HANK-TECH-140.
- Relacionado: HANK-ADR-002, HANK-ADR-006, HANK-ADR-007, HANK-ADR-010, HANK-ADR-027.

## Precisiones de la revisión (2026-09-14)

Estas precisiones tienen precedencia sobre el texto anterior del ticket.

- Tests a mover (nombres reales del origen): de `test_data.py`: `test_enrich_temporal_estacion`,
  `test_enrich_temporal_anio`, `test_enrich_temporal_fecha_como_string`, `test_enrich_temporal_con_nat`
  y `test_schema_summary_con_temporal` (usa `enrich_temporal`; mover o adaptar); de
  `test_charts.py`: fixture `soporte_df`, `test_soporte_animal_calculo_basico`,
  `_racion_customizada`, `_columna_faltante`, `_columna_superficie_faltante`, `_filtro_vacio`,
  `_racion_cero_lanza_chart_error`, `_racion_negativa_lanza_chart_error`, `test_soporte_animal_en_tools`.
- `test_tool_schemas_estructura` y `test_filter_schemas_tienen_cuatro_propiedades_filtro` llaman
  `tool_schemas()` sin args → adaptar a `tool_schemas(BASE_TOOLS)`.
- `_aggregate` y `_titulo` quedan privados.
- `run_tool` sigue capturando `TypeError` → `ChartError` (funciona con `functools.partial`).
- `load_domain(None)` lee `config.CHATBOT_DOMAIN` **en tiempo de llamada** (no en import), para que
  los tests puedan parchear `chatbot.config.CHATBOT_DOMAIN`.

## Reglas comunes

- `PROJECT_ROOT` es la raíz de este repo (`2026Q3_Chatbot`);
  `TEMPLATE_ROOT="$(dirname "$PROJECT_ROOT")/chatbot_template"`
  (= `/Users/lreinoso/Asistente/04-Proyectos/chatbot_template`). Todo path de `writes` con prefijo
  `../chatbot_template/` es relativo a `PROJECT_ROOT` (HANK-ADR-029).
- **NO tocar** `src/`, `app.py`, `tests/`, `scripts/` ni `.claude/` de `2026Q3_Chatbot` (solo lectura
  para copiar). Único archivo local escribible: `CHANGELOG.md` (una línea bajo `## [Sin publicar]`,
  insertada con `Edit`, con el id del ticket; otros tickets lo editan en paralelo).
- También agregar la entrada del ticket en `$TEMPLATE_ROOT/CHANGELOG.md` (`## [Sin publicar]`).
- Verificación obligatoria al terminar (ambos con exit 0):
  `cd "$TEMPLATE_ROOT" && .venv/bin/python -m pytest -q` y
  `cd "$TEMPLATE_ROOT" && .venv/bin/python -m compileall -q src`.
  Fallback si `$TEMPLATE_ROOT/.venv` no existe o está roto:
  `cd "$TEMPLATE_ROOT" && "$PROJECT_ROOT/.venv/bin/python" -m pytest -q` (el `pythonpath=["src"]`
  de pytest tiene precedencia sobre el editable de este repo).
- **NO correr `git add` / `git commit` dentro de `$TEMPLATE_ROOT`** (lo hace Main al cierre de cada
  ola, HANK-ADR-029). Excepción única: HANK-TECH-133 hace `git init` + commit inicial.
- `TEST_CMD=.venv/bin/pytest -q` de este repo sigue corriendo y debe seguir en verde (no cambia
  nada acá). El code-reviewer debe revisar los archivos bajo `$TEMPLATE_ROOT`, no el árbol local.
- HANK-ADR-004 vigente en el template: sin capa de abstracción del LLM; SDK `anthropic` directo.
- No invocar la API de Anthropic durante la implementación; los tests corren sin red.

