---
domain: tech
type: tech-ticket
---

# HANK-TECH-070 — `dedup_by` y guarda de suma sobre atributos de entidad (gráficos)

## Objetivo

Impedir que `agg="sum"` sobre `Superficie ha` produzca un número sin sentido físico en las tools de
gráfico, y darle al modelo la forma correcta de pedir superficie total: un parámetro `dedup_by`.

## Contexto

El dataset es una tabla larga de mediciones: `Superficie ha` es un atributo del lote que se repite
~283 veces por lote; sumarlo fila a fila infla 322x (8.772.736,92 ha, `docs/eda/eda_tapalqueii.md`
sección 5). La respuesta publicada P20 (`docs/preguntas/00-preguntas_respondidas.md`) reporta 72,5%
de Campo natural. Auditoría `20260914-185756`, M020: `pie_chart` sobre `Superficie ha` por
`Recurso` reporta 74,5% sin advertir que es superficie acumulada por observación.

Semántica decidida en **HANK-ADR-052** (plan HANK-PLAN-007). Cifras verificadas sobre
`data/deprecated/tapalqueii_20261027.csv`:

- Superficie física, MAX por (`Campo`, `Lote`): **30.271,32 ha**. (La cifra 27.217,16 del EDA
  deduplicaba solo por `Lote` y fusionaba 61 lotes homónimos de campos distintos.)
- Desglose por `Recurso`, MAX por (`Campo`, `Lote`, `Recurso`): 32.064,97 ha, Campo natural
  48,3%. Supera la superficie física porque los lotes rotan de recurso.

Código actual (el ticket original apuntaba a un `charts.py` que ya es paquete):
`src/chatbot/charts/aggregate.py` (`_aggregate` y `_aggregate_group_by`),
`src/chatbot/charts/basic.py` (`bar_chart`, `line_chart`, `pie_chart`, `BAR_CHART_SCHEMA`,
`PIE_CHART_SCHEMA`, propiedades compartidas `_TOP_N_PROPERTIES` / `_GROUP_BY_PROPERTY`), y el
texto del prompt en `src/chatbot/prompt/graficos.py` (`_system_prompt` en `agent.py` ya solo
delega). La guarda equivalente en el loop SQL es HANK-TECH-216.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- HANK-TECH-080 (línea de base del jurado antes de corregir) — done.

## Tareas

- [ ] Parámetro opcional `dedup_by` (string o lista de columnas) en `bar_chart`, `line_chart` y
      `pie_chart`, y en sus schemas JSON (una propiedad compartida, como `_GROUP_BY_PROPERTY`,
      con `anyOf` string | array de strings). Columnas inexistentes → `ChartError` legible.
- [ ] Colapso previo a agregar, en las dos rutas (`_aggregate` y `_aggregate_group_by`): con
      `dedup_by`, reducir a una fila por (`dedup_by` + clave de grupo [+ `group_by`]) tomando el
      `max` de `y`, y recién ahí aplicar `agg`.
- [ ] Guarda: `agg="sum"` con `y`/`value` == `"Superficie ha"`, sin `dedup_by`, y el df con filas
      repetidas por (`Campo`, `Lote`) — o por `Lote` si no hay `Campo` — levanta `ChartError`
      sugiriendo `dedup_by=["Campo","Lote"]`. Un df sin repeticiones (p.ej. resultado SQL ya
      deduplicado) no dispara la guarda.
- [ ] Aviso de rotación: si tras deduplicar un mismo lote (clave `dedup_by`) cae en más de un
      grupo, el summary agrega "N lotes aparecen en más de un grupo (rotación): el total supera
      la superficie física".
- [ ] `src/chatbot/prompt/graficos.py`: documentar `dedup_by` y corregir el ejemplo de
      "el lote con mayor superficie" (hoy no dice qué `agg` usar).
- [ ] Tests en `tests/test_charts.py` (estilo existente, bloque `# --- Tests HANK-TECH-070 ---`):
      suma con y sin `dedup_by` sobre un df con mediciones repetidas por lote y un lote homónimo
      en dos campos; `ChartError` legible; df ya deduplicado no dispara la guarda; aviso de
      rotación; ruta `group_by`. Ajustar `test_tool_schemas_estructura` si hace falta.
- [ ] Entrada en `CHANGELOG.md` → `[Sin publicar]` → `### Fixed`.

## Criterios de aceptación

- Sobre `load_csv("data/deprecated/tapalqueii_20261027.csv")`,
  `pie_chart(category="Recurso", value="Superficie ha", agg="sum", dedup_by=["Campo","Lote"])`
  da 32.064,97 ha totales, Campo natural ≈ 48,3%, y el summary advierte la rotación.
- `bar_chart(x="Campo", y="Superficie ha", agg="sum", dedup_by=["Campo","Lote"])` totaliza
  30.271,32 ha.
- Sin `dedup_by`, la misma llamada levanta `ChartError` con un mensaje que dice qué usar.
- Un df con una fila por lote no dispara la guarda.
- `pytest -q` pasa completo.

## Precisiones de la revisión

Refine 2026-11-30 (fork de `20261130-V01_dedup_suma_superficie`), verificado contra el código:

- Símbolos y líneas actuales: `src/chatbot/charts/aggregate.py` — `AGGS` (l.7, es un dict),
  `_aggregate` (l.54), `_aggregate_group_by` (l.71), `_apply_top_n` (l.138);
  `src/chatbot/charts/basic.py` — `bar_chart` (l.139), `line_chart` (l.174), `pie_chart` (l.241;
  no tiene `group_by`), `_TOP_N_PROPERTIES` (l.301), `_GROUP_BY_PROPERTY` (l.324),
  `BAR_CHART_SCHEMA` (l.343), `LINE_CHART_SCHEMA` (l.371), `PIE_CHART_SCHEMA` (l.416). El ejemplo a
  corregir está en `src/chatbot/prompt/graficos.py` l.42-43.
- Orden dentro de cada tool: `_apply_filters` → (guarda + colapso `dedup_by`) → `_aggregate` /
  `_aggregate_group_by` → `_apply_top_n`. El colapso va **después** de los filtros (así un filtro
  por fecha/recurso respeta el universo) y **antes** del `top_n`. En `bar_chart`/`line_chart`
  con `group_by`, la clave del colapso es `dedup_by + [x, group_by]`.
- Clave del colapso = `dedup_by` ∪ columnas de grupo, sin duplicar si `x` ya está en `dedup_by`
  (p.ej. `x="Campo"` con `dedup_by=["Campo","Lote"]`). Con `agg="count"` o `y` ausente, `dedup_by`
  cuenta lotes únicos (una fila por clave) — comportamiento aceptable, documentarlo en el schema.
- Guarda: si el df no tiene `Lote` (p.ej. resultado SQL con otras columnas o `precipitaciones`),
  no hay forma de detectar repeticiones → no salta. Con `Campo` ausente, usar solo `Lote`.
- `test_tool_schemas_estructura` (`tests/test_charts.py` l.82) solo verifica `len == 6` y
  `name`/`input_schema`: agregar una propiedad no lo rompe; no hace falta tocarlo.
- Cifras re-verificadas con `load_csv("data/deprecated/tapalqueii_20261027.csv")` (no filtra filas,
  solo agrega columnas temporales): 32.064,97 ha / Campo natural 48,3% por (Campo, Lote, Recurso);
  30.271,32 ha por (Campo, Lote). Para el test de aceptación sobre el CSV real basta pandas.
- **Entorno:** este clon (Windows) no tiene `.venv` y el `python3` global no tiene `matplotlib`
  ni `python-dotenv`, así que `pytest -q` no corre tal cual. Paso previo del coder: `python3 -m
  venv .venv && .venv/Scripts/python -m pip install -r requirements.txt` (instala `-e .` con sus
  dependencias) y correr `.venv/Scripts/python -m pytest -q`. `.venv` no se versiona.

## Fuera de alcance

- La guarda en el loop SQL (HANK-TECH-216).
- La guarda sobre tasas diarias (HANK-TECH-072).
- La columna `Lote_id` (HANK-TECH-071).
- Regenerar las respuestas (HANK-TECH-074).

## Tickets relacionados

- Depende de: HANK-TECH-080. Bloquea: HANK-TECH-072, HANK-TECH-074. Padre: HANK-TECH-069.
- Relacionado: HANK-TECH-216 (misma ADR, en paralelo), HANK-ADR-052, HANK-PLAN-007.
- Origen: HANK-TECH-068, hallazgo 1.
- Entorno (Main, 2026-11-30): `.venv` creado con `requirements.txt`; correr `.venv/Scripts/python -m pytest -q`. Línea de base: 411 passed, 8 failed preexistentes y ajenos (`test_auditoria_preguntas.py` x3, `test_prompt.py::test_esquema_real_incluye_todos_los_valores_de_recurso_y_campo`, `test_run_auditoria.py` x4): el criterio "pytest en verde" = sin fallas nuevas.
