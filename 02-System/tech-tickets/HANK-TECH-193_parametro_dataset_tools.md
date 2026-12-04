---
domain: tech
type: tech-ticket
---

# HANK-TECH-193 — Parámetro `dataset` en las tools genéricas

## Objetivo

Que las tools genéricas de graficado puedan operar sobre el dataset de tasas o el de precipitaciones según un parámetro `dataset`, sin duplicar tools.

## Contexto

HANK-ADR-044. Hoy `registry.run_tool(name, df, params)` pasa un único df a la tool. El agente (`agent.py`) llama `run_tool(tool_use.name, df, ...)` con el `df` que recibe `answer`/`answer_trace`; HANK-TECH-195 hará que ese `df` sea un dict `{"tasas": ..., "precipitaciones": ...}`. Este ticket solo hace que `registry` acepte ambas formas, así los tests existentes (que pasan un DataFrame suelto) siguen verdes. No se tocan los `*_SCHEMA` de `basic.py`: la propiedad se inyecta en `tool_schemas()`.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

Ninguna

## Tareas

- [ ] `registry.py`: constante `DATASETS = ("tasas", "precipitaciones")` y conjunto de tools con dataset: `bar_chart, line_chart, scatter_plot, histogram, pie_chart` (no `soporte_animal`).
- [ ] `tool_schemas()`: devuelve copias (no mutar los SCHEMA originales) con `input_schema.properties.dataset = {"type": "string", "enum": [...], "description": "Dataset sobre el que opera: 'tasas' (tasas de crecimiento, default) o 'precipitaciones' (lluvia en mm por campo y péntada)."}`; no se agrega a `required`.
- [ ] `run_tool(name, df, params)`: saca `dataset` de `params` (default `"tasas"`); si `df` es dict, elige `df[dataset]` (`ChartError` legible si no está cargado o no es válido, listando los disponibles); si `df` es DataFrame y `dataset != "tasas"`, `ChartError`. Si la tool no admite dataset y viene `dataset` distinto de `tasas`, `ChartError` ("soporte_animal solo opera sobre tasas").
- [ ] `tests/test_registry_dataset.py`: schema inyectado en las 5 tools y ausente en `soporte_animal`; los SCHEMA originales no se mutan; `bar_chart` con `dataset="precipitaciones"` sobre un dict sintético usa ese df (summary con `Precipitación mm`); default tasas; DataFrame suelto sigue funcionando; dataset inválido/no cargado → `ChartError`.
- [ ] Entrada en CHANGELOG.md → [Sin publicar] → ### Added

## Criterios de aceptación

- `run_tool("bar_chart", {"tasas": dt, "precipitaciones": dp}, {"dataset": "precipitaciones", "x": "Anio", "y": "Precipitación mm", "agg": "sum"})` grafica sobre `dp`.
- Sin `dataset` → tasas. DataFrame suelto → comportamiento actual.
- `.venv/bin/python -m pytest -q` verde (incluida la suite existente).

## Fuera de alcance

Cambiar `basic.py`/`soporte.py`, `agent.py`, el prompt o los callers. Tool de cruce lluvia vs tasa (HANK-TECH-196).

## Tickets relacionados

- Plan: `02-System/plans/HANK-PLAN-002_dataset_precipitaciones.md` (origen: sesion:20261103-V01_agregar_csv_precipitaciones)
- ADR: HANK-ADR-044 (supersede HANK-ADR-033)
- Bloquea: HANK-TECH-195

## Precisiones de la revisión

- Verificado `src/chatbot/charts/registry.py` (36 líneas): `TOOLS` (líneas 16-23), `tool_schemas()` (línea 26) devuelve los dicts originales por referencia, y `run_tool` (línea 30) hace `TOOLS[name]["fn"](df, **params)` y traduce `TypeError` a `ChartError`. **`dataset` hay que sacarlo de `params` antes de llamar a la función**, también cuando vale `"tasas"` y también en `soporte_animal`. Ninguna función de `basic.py`/`soporte.py` acepta ese kwarg: si se pasa, cae como "Parámetros inválidos".
- Las copias de `tool_schemas()` se hacen con `copy.deepcopy`: `properties` comparte `_FILTER_PROPERTIES` y `_TOP_N_PROPERTIES` entre schemas (`basic.py:282-369`), y una copia superficial filtraría `dataset` a `soporte_animal`. Test: después de `tool_schemas()`, `"dataset" not in BAR_CHART_SCHEMA["input_schema"]["properties"]`.
- Tests existentes que no deben romperse:
  - `tests/test_charts.py:81` exige 6 schemas, cada uno con `name`/`input_schema`.
  - `tests/test_charts_filtros.py:112,123` exigen las props de filtro y `filters` en todos.
  - `tests/test_charts_soporte.py:66` pide `soporte_animal` con `group_by` enum `["Lote","Campo","Recurso"]`.

  Inyectar la propiedad sin quitar nada mantiene los tres.
- Los tests de `tests/test_agent.py` mockean `chatbot.agent.run_tool` con la firma `(name, df, params)`. La firma no cambia.
- Callers de `run_tool`:
  - `agent.py:47` y `agent.py:117`.
  - `scripts/graficos_respuestas.py:48`: re-ejecuta calls guardadas con un DataFrame suelto. Una call con `dataset="precipitaciones"` daría `ChartError` hasta que HANK-TECH-195 le pase el dict, y eso está en el alcance de 195.
- `tests/test_registry_dataset.py` todavía no existe (archivo nuevo, ya en `writes`). En `tickets.json`, `writes` y `depends_on: []` quedan sin cambios.
