---
domain: tech
type: tech-ticket
---

# HANK-TECH-216 — Guarda SQL contra `SUM("Superficie ha")` en `_sql_loop`

## Objetivo

Que el loop SQL rechace sumar `Superficie ha` fila a fila, con un error que enseñe el patrón
correcto, igual que hoy hace `_SUM_TASA` con las tasas.

## Contexto

La UI siempre responde por `_sql_loop` (`src/chatbot/agent.py`, HANK-ADR-047). La única barrera de
dominio ahí es `_SUM_TASA` (regex sobre `SUM("Kg MS ha/día")` → `SqlError`). `SUM("Superficie ha")`
pasa, e infla 322x la superficie (atributo del lote repetido por medición). La regla existe solo
como texto en `src/chatbot/prompt/sql.py`, y dice deduplicar por `Campo`+`Lote`+`Recurso`, lo que
cuenta varias veces los lotes que rotaron de recurso.

Semántica en **HANK-ADR-052**: la superficie física se mide por `Campo`+`Lote` (30.271,32 ha sobre
`data/deprecated/tapalqueii_20261027.csv`); el desglose por `Recurso` cuenta las rotaciones y debe
advertirlo. Plan HANK-PLAN-007; la guarda equivalente en gráficos es HANK-TECH-070.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

Ninguna (corre en paralelo con HANK-TECH-070: archivos disjuntos).

## Tareas

- [ ] `_SUM_SUPERFICIE` + `_SUM_SUPERFICIE_ERROR` en `agent.py`, junto a `_SUM_TASA`, aplicado en
      el mismo punto de `_sql_loop`: bloquea `SUM("Superficie ha")` directo (con variantes de
      espacios/mayúsculas). El mensaje muestra el patrón
      `SUM(sup) FROM (SELECT MAX("Superficie ha") AS sup FROM tasas ... GROUP BY "Campo", "Lote")`.
- [ ] `src/chatbot/prompt/sql.py`: la regla de superficie pasa a `MAX` por `Campo`+`Lote` para la
      superficie física; si se desglosa por `Recurso`, advertir que los lotes que rotaron cuentan
      en más de un recurso.
- [ ] Tests en `tests/test_agent_sql.py` (estilo existente): el SQL directo devuelve error con el
      patrón; la subconsulta con `MAX` pasa la guarda. Si `tests/test_prompt.py` fija el texto
      viejo de la regla, ajustarlo.
- [ ] Entrada en `CHANGELOG.md` → `[Sin publicar]` → `### Fixed`.

## Criterios de aceptación

- `SELECT SUM("Superficie ha") FROM tasas` en `_sql_loop` devuelve `tool_result` de error con el
  patrón de subconsulta, sin llegar a `warehouse.query`.
- `SELECT SUM(sup) FROM (SELECT MAX("Superficie ha") AS sup FROM tasas GROUP BY "Campo","Lote")`
  no es bloqueada (y sobre el CSV real da 30.271,32).
- `prompt/sql.py` dice `Campo`+`Lote` y menciona la rotación.
- `pytest -q` pasa completo.

## Fuera de alcance

- Guardas en las tools de gráfico (HANK-TECH-070).
- Parsear SQL en general o detectar sumas indirectas (alias, CTE): la barrera es un regex como
  `_SUM_TASA`.

## Tickets relacionados

- Relacionado: HANK-TECH-070, HANK-ADR-052, HANK-PLAN-007.
- Origen: sesión `20261130-V01_dedup_suma_superficie`, ticket HANK-TECH-070.

## Precisiones de la revisión

Refine 2026-11-30 (fork de `20261130-V01_dedup_suma_superficie`), verificado contra el código:

- Paths y puntos de inserción: `_SUM_TASA` / `_SUM_TASA_ERROR` en `src/chatbot/agent.py:47-52`;
  `_sql_loop` en `agent.py:296`; la barrera se evalúa en `agent.py:339-340`, antes de
  `warehouse.query` (341). `_SUM_SUPERFICIE` va en ese mismo `try`, después de `_SUM_TASA`.
- **Falso positivo a evitar:** `_SUM_TASA_ERROR` recomienda la media ponderada
  `SUM(tasa * sup) / SUM(sup)`, cuyo denominador es `SUM("Superficie ha")` fila a fila (legítimo:
  son pesos, no un total). La barrera **no** debe bloquear `SUM("Superficie ha")` precedido por
  `/` (con o sin espacios). Bloquear también `SUM(DISTINCT "Superficie ha")` (deduplica valores,
  no lotes).
- Regla del prompt: `src/chatbot/prompt/sql.py:29-30` dice hoy `Campo`+`Lote`+`Recurso`. `tests/test_prompt.py`
  no fija ese texto (verificado con grep), así que no hace falta tocarlo.
- Tests en `tests/test_agent_sql.py` siguiendo `test_sum_tasa_barrier` (línea 99): `_sql(...)` +
  `_run([...], df, wh)` y aserción sobre `call_args_list[1]...["content"][0]` (`is_error` + texto
  del mensaje). Casos: directo bloqueado; `SUM(DISTINCT ...)` bloqueado; subconsulta con `MAX` y
  `SUM(sup)` no bloqueada; denominador ponderado `/ SUM("Superficie ha")` no bloqueado. El fixture
  `wh` tiene columnas `cat`/`val`: para los casos "no bloqueado" basta con verificar que el error,
  si lo hay, no es el de superficie (o agregar al fixture local una columna `Superficie ha`).
- El criterio "da 30.271,32 sobre el CSV real" es verificación manual (paso 4 de `/construir`, con
  `Warehouse` sobre `data/deprecated/tapalqueii_20261027.csv`); no va a pytest para no depender de
  un CSV en `deprecated/`.
- `writes` y `depends_on` del registro confirmados: `agent.py`, `prompt/sql.py`,
  `tests/test_agent_sql.py`; sin dependencias. Disjunto de HANK-TECH-070 (salvo `CHANGELOG.md`).
- Entorno (Main, 2026-11-30): `.venv` creado con `requirements.txt`; correr `.venv/Scripts/python -m pytest -q`. Línea de base: 411 passed, 8 failed preexistentes y ajenos (`test_auditoria_preguntas.py` x3, `test_prompt.py::test_esquema_real_incluye_todos_los_valores_de_recurso_y_campo`, `test_run_auditoria.py` x4): el criterio "pytest en verde" = sin fallas nuevas.
