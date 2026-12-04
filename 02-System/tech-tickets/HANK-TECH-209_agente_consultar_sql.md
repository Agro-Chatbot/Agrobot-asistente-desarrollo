---
domain: tech
type: tech-ticket
---

# HANK-TECH-209 — `consultar_sql` en `answer()`/`answer_trace()` como complemento de las tools, y `app.py`

## Objetivo

Que el agente pueda, además de elegir una tool de gráfico, consultar los datos con `consultar_sql`
(HANK-ADR-047) y responder en texto o graficar el resultado.

## Contexto

HANK-PLAN-005. Referencia: `src/chatbot/sql_agent.py` y `tests/test_sql_agent.py` del fork
`danielkolod/AgroBot-Hank` (leer con `gh api 'repos/danielkolod/AgroBot-Hank/contents/<ruta>?ref=e5f5240' --jq .content | base64 -d`). En el fork es un agente separado; acá se integra en
`src/chatbot/agent.py` (un solo agente), manteniendo:

- la firma `answer(query, df, schema, history=None) -> (fig, text, tool_call)` y el multi-turno de
  HANK-ADR-046 (`_history_messages`, `MAX_HISTORY_TURNS`);
- el comportamiento actual cuando el modelo llama una tool de gráfico sin SQL previo (sobre los datasets,
  con `dataset`/`filters`, HANK-ADR-044/034).

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- HANK-TECH-059 (`Warehouse`, `SqlError`).
- HANK-TECH-208 (sección del prompt).

## Tareas

- [ ] `agent.py`: schema de la tool `consultar_sql` (`{"sql": string}`) agregado a `tool_schemas()`.
  `answer` y `answer_trace` reciben el almacén (parámetro opcional `warehouse=None`; sin almacén no
  se ofrece la tool, así los llamadores existentes siguen andando).
- [ ] Loop multi-paso (como máximo `MAX_STEPS = 8` llamadas al modelo): `consultar_sql` → `tool_result` con
  el resultado en CSV (hasta 60 filas, numéricos redondeados) o el error; guarda el último resultado. En el
  último paso, `tool_choice={"type": "none"}` más un aviso de "respondé ahora en texto". Se mantiene
  `disable_parallel_tool_use`.
- [ ] Tool de gráfico **después** de un SQL exitoso: corre sobre el resultado (descartar `filter_col`,
  `filter_val`, `filters`, `date_from`, `date_to` y `dataset`), ver cómo `run_tool` recibe los datos
  (`charts/registry.py`). Sin SQL previo: como hoy. `ChartError` → `tool_result` de error y se sigue en
  el loop.
- [ ] Barrera: SQL que matchee `SUM("Kg MS ha/día")` (regex del fork) se rechaza con el mensaje explicativo.
- [ ] `_explain` igual que hoy. Respuesta solo texto → `(None, text, tool_call)`, con `tool_call` del
  último SQL, para que el historial lo refleje.
- [ ] `answer_trace`: con almacén, registrar también las llamadas `consultar_sql` en `calls`
  (`{"name": "consultar_sql", "input": {"sql": ...}}` más `error` si falló). Sin almacén, idéntico a hoy.
  Los consumidores (`scripts/run_pregunta.py`, `scripts/run_modelo.py`, `scripts/demo_preguntas.py`,
  `scripts/simular_pregunta.py`) **no se modifican** en este ticket: siguen llamando sin almacén.
- [ ] `app.py`: cachear `Warehouse.from_datasets(dfs)` con `@st.cache_resource` y pasarlo a `answer`.
- [ ] `tests/test_agent_sql.py` con un cliente falso (patrón de `tests/test_agent.py`): SQL → texto;
  SQL → gráfico sobre el resultado; gráfico sin SQL (como hoy); SQL con error y corrección; barrera de
  SUM; último paso fuerza texto; el historial se sigue enviando.
- [ ] Entrada en `CHANGELOG.md` → `[Sin publicar]` → `### Added`.

## Precisiones de la revisión

- **Dos caminos según `warehouse`.** Con `warehouse=None` el loop actual queda intacto (`MAX_RETRIES = 1`,
  2 llamadas, `RuntimeError("No se pudo generar un gráfico válido...")`); lo exigen
  `tests/test_agent.py::test_answer_chart_error_both_attempts` y los mocks con `side_effect` de largo fijo
  en `tests/test_agent*.py`. El loop multi-paso (`MAX_STEPS = 8`) corre solo con almacén.
- **`run_tool` sobre el resultado.** `charts/registry.py:48` acepta un DataFrame suelto (rama no-dict) si
  `dataset` no viene o es `"tasas"`: quitar `dataset` y los filtros de `params` y llamar
  `run_tool(name, resultado, params)`. `soporte_animal` sobre un resultado sin columnas de tasas levanta
  `ChartError`, que vuelve al loop.
- **`_explain` (agent.py:190) no declara `tools`.** En el camino SQL el historial contiene bloques
  `tool_use` de `consultar_sql`, y la API exige declarar las tools: pasar `tools=` y
  `tool_choice={"type": "none"}` en ese camino (como el `_explain` del fork). El camino sin almacén no cambia.
  `_explain` lanza `RuntimeError` si llega vacío: eso queda en HANK-TECH-058 (no se toca acá).
- **`app.py`.** `load_datasets` está bajo `@st.cache_data` (app.py:18); el almacén va en una función
  aparte con `@st.cache_resource` (una conexión DuckDB no es serializable), construida con
  `Warehouse.from_datasets(dfs)`.
- **Fork verificado:** `src/chatbot/sql_agent.py` y `tests/test_sql_agent.py` existen en `e5f5240`
  (se leen con el comando `gh api` del Contexto).
- Consumidores de `answer_trace` (scripts) fuera de alcance: pasar el almacén en las corridas de
  preguntas/auditoría es trabajo aparte.

## Criterios de aceptación

- Con almacén: una pregunta de cruce lluvia/tasa se resuelve con `consultar_sql` y termina en texto o
  gráfico.
- Sin almacén o sin SQL: el comportamiento y los tests actuales no cambian.
- `.venv/bin/python -m pytest -q` sin fallas nuevas (hay 3 previas conocidas en
  `test_auditoria_preguntas.py`, HANK-TECH-189).

## Fuera de alcance

- Proveedores LLM alternativos, `service.py`, observabilidad y UI del fork (descartados en HANK-PLAN-005).
- Actualizar `CLAUDE.md` (lo hace Main).
- Pasar el almacén en `scripts/run_pregunta.py`, `run_modelo.py`, `demo_preguntas.py` y `simular_pregunta.py`.
- Arreglar la explicación vacía de `_explain` (HANK-TECH-058).

## Tickets relacionados

- Depende de: HANK-TECH-059, HANK-TECH-208. Decisión: HANK-ADR-047. Plan: HANK-PLAN-005.
- Relacionado: HANK-TECH-207 (validación manual del multi-turno).
