---
domain: tech
type: tech-ticket
discovered_from: 20260914-V01_workflow_auditoria_y_chatbot_template
---

# HANK-TECH-161 — Paquete `src/chatbot/charts/`: separar filtros, agregación, tools básicas y soporte

## Objetivo

Partir `src/chatbot/charts.py` (415 líneas) en un paquete con zonas disjuntas, **sin cambiar el
comportamiento ni los imports externos**, para que los tickets de tools puedan correr en paralelo.

## Contexto

Seis tickets del refinamiento tocan `charts.py` en tres zonas que hoy conviven en un archivo:
filtros (HANK-TECH-118), agregación y summary (HANK-TECH-153, HANK-TECH-119, HANK-TECH-122) y soporte animal
(HANK-TECH-121). Además `tests/test_charts.py` define los fixtures `filterable_df` (L119) y `soporte_df`
(L249) **dentro del archivo de tests**, así que dos tickets de la misma ola colisionan aunque toquen
módulos distintos.

Es un **refactor mecánico**: `git mv` conceptual, sin tocar lógica. `src/chatbot/charts/__init__.py`
re-exporta todo lo público, de modo que `agent.py`, `app.py`, los tests y `scripts/` siguen haciendo
`from chatbot.charts import ChartError, run_tool, tool_schemas, TOOLS` sin cambios.

- **Origen:** refinamiento de las capacidades faltantes de la auditoría `20260914-185756`
  (sesión `20260914-V01_workflow_auditoria_y_chatbot_template`, 2026-09-15).
- **Esfuerzo estimado:** M.
- **`writes`:** `src/chatbot/charts/__init__.py`, `src/chatbot/charts/style.py`, `src/chatbot/charts/errors.py`, `src/chatbot/charts/filters.py`, `src/chatbot/charts/aggregate.py`, `src/chatbot/charts/basic.py`, `src/chatbot/charts/soporte.py`, `src/chatbot/charts/registry.py`, `tests/test_charts.py`, `tests/test_charts_filtros.py`, `tests/test_charts_soporte.py`, `tests/conftest.py`, `CHANGELOG.md`.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

Ninguna.

## Tareas

1. Crear el paquete con esta distribución (mover el código tal cual, sin reescribirlo):
   - `errors.py` — `ChartError`.
   - `style.py` — `CHART_PALETTE`, `AGG_LABELS`, `TITLE_FONTSIZE`, `TITLE_FONTWEIGHT`, `_new_figure`,
     `_titulo`, el `matplotlib.use("Agg")`.
   - `filters.py` — `_require_column`, `_apply_filters`, `_FILTER_PROPERTIES`.
   - `aggregate.py` — `_require_numeric`, `_aggregate`, `AGGS`.
   - `basic.py` — `bar_chart`, `line_chart`, `scatter_plot`, `histogram`, `pie_chart` y sus schemas.
   - `soporte.py` — `soporte_animal` y su schema.
   - `registry.py` — el dict `TOOLS`, `tool_schemas()`, `run_tool()`.
   - `__init__.py` — re-exporta `ChartError`, `TOOLS`, `tool_schemas`, `run_tool`, las seis
     funciones de tool y los helpers que hoy usan los tests (`_apply_filters`, `_aggregate`,
     `_require_column`, `_require_numeric`, `CHART_PALETTE`).
2. Saneamiento incluido (habilita las olas siguientes): el schema de `soporte_animal` deja de
   redefinir inline sus cuatro propiedades de filtro (L376-391 del archivo actual) y pasa a usar
   `**_FILTER_PROPERTIES`, igual que las otras cinco tools. El texto de las descripciones queda el
   de `_FILTER_PROPERTIES`.
3. Partir `tests/test_charts.py` en tres: `test_charts.py` (tools básicas, paleta, títulos,
   `tool_schemas`), `test_charts_filtros.py` (los tests de filtros, HANK-TECH-051) y
   `test_charts_soporte.py` (los de `soporte_animal`, HANK-TECH-052). **Mover los fixtures
   `filterable_df` y `soporte_df` a `tests/conftest.py`** para que los tres archivos los compartan.
4. No cambiar ninguna assertion: los tests deben pasar tal como están (salvo los imports y el
   movimiento de fixtures). `test_tool_schemas_estructura` debe seguir viendo 6 schemas.
5. `.venv/bin/pytest -q` y `python -m compileall src`; entrada en `CHANGELOG.md`.

## Criterios de aceptación

- `test ! -f src/chatbot/charts.py` y `ls src/chatbot/charts/*.py | wc -l` = 8.
- `.venv/bin/python -c "from chatbot.charts import ChartError, TOOLS, tool_schemas, run_tool, bar_chart, soporte_animal; assert len(TOOLS)==6 and len(tool_schemas())==6; print('ok')"`.
- `.venv/bin/python -c "from chatbot.charts import tool_schemas; s=[x for x in tool_schemas() if x['name']=='soporte_animal'][0]; p=s['input_schema']['properties']; assert all(k in p for k in ('filter_col','filter_val','date_from','date_to')); print('ok')"`.
- `grep -rn "from chatbot.charts import\|from chatbot import charts" src/ app.py scripts/ tests/ | grep -v "chatbot/charts/"` muestra los mismos imports que antes del ticket (ninguno roto).
- `.venv/bin/pytest -q` verde sin editar assertions; `python -m compileall src` en 0; entrada en `CHANGELOG.md` con `HANK-TECH-161`.

## Fuera de alcance

- Cambiar el comportamiento de cualquier tool, sus parámetros o sus mensajes de error.
- Agregar `filters`, `top_n`, `group_by` o cualquier capacidad nueva (HANK-TECH-118/119/121/122/153).
- Tocar `agent.py`, `data.py` o `app.py`.

## Tickets relacionados

- Bloquea: HANK-TECH-118 (y transitivamente HANK-TECH-121, HANK-TECH-153, HANK-TECH-119, HANK-TECH-122).
- Relacionado: HANK-ADR-009, HANK-TECH-051, HANK-TECH-052.

## Reglas comunes

- Agregar la entrada de este ticket en `CHANGELOG.md` bajo `## [Sin publicar]` (categoría que
  corresponda), en una línea, con el id del ticket. Otros tickets corren en paralelo y también
  escriben `CHANGELOG.md`: editar con `Edit` insertando la línea, sin reescribir el archivo entero.
- No modificar archivos fuera de la lista `writes` registrada para este ticket en
  `02-System/tickets.json`.
- `TEST_CMD=.venv/bin/pytest -q`; `BUILD_CMD=python -m compileall src`. Ambos deben salir 0 al
  terminar.
- **No invocar `claude` ni la API de Anthropic durante la implementación**: los tests corren sin
  red. La verificación contra las preguntas `M0xx` del golden set se concentra en HANK-TECH-164.

