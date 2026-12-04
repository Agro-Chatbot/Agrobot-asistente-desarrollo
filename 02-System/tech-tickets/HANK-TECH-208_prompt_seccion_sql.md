---
domain: tech
type: tech-ticket
---

# HANK-TECH-208 — Sección `prompt/sql.py` adaptada al dominio y cableada al system prompt

## Objetivo

Agregar al system prompt una sección que enseñe a usar la tool `consultar_sql` (HANK-ADR-047) sobre las
tablas `tasas` y `precipitaciones`, con las reglas de dominio que el fork afinó.

## Contexto

HANK-PLAN-005. El fork `danielkolod/AgroBot-Hank` tiene `src/chatbot/prompt/sql.py` (leer con
`gh api 'repos/danielkolod/AgroBot-Hank/contents/<ruta>?ref=e5f5240' --jq .content | base64 -d`). Allí el prompt SQL **reemplaza** al prompt base; acá se **suma** como una sección más del paquete
(HANK-ADR-032), porque el SQL complementa las tools. Hay que adaptarlo:

- Solo existen `tasas` y `precipitaciones` (sin `campos`, `lat`/`lon`).
- Verificar los nombres reales de las columnas de precipitaciones en `data.load_precipitaciones` y en
  `prompt/clima.py`, y no contradecir `clima`, `limites`, `valores`, `temporal` ni `conversacion`
  (la regla de seguimientos ya está en `conversacion.py`: no duplicarla).
- Cuándo usar SQL y cuándo una tool directa: tool directa si alcanza con un gráfico simple de un dataset;
  SQL para cruces lluvia/tasa, rankings, CV, producción o raciones acumuladas, o cuando la respuesta es un
  número o una lista.
- Las tools de gráfico llamadas después de un SQL grafican **el resultado** (usar los alias de columnas
  del SELECT, sin filtros).
- Conservar: no sumar `"Kg MS ha/día"`; lluvia = `SUM` del período; superficie por lote una sola vez;
  raciones = kg MS / 8; cruzar por `Campo` + `Anio` + `MesNum`, agregando antes de unir; `COUNT` para
  advertir pocos datos; no nombrar tablas, SQL ni "registros" ante el usuario; `Anio` es texto.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

Ninguna (se escribe en paralelo con HANK-TECH-059; los nombres de tablas y `MesNum` están definidos en
ese ticket).

## Tareas

- [ ] `src/chatbot/prompt/sql.py` con una constante `SECCION` (texto en español, conciso), título
  `## Consultas SQL (consultar_sql)`.
- [ ] `src/chatbot/prompt/__init__.py`: importar `sql`, agregar `"sql"` a `SECCIONES` entre `"clima"` y
  `"conversacion"`, y cambiar la firma a `system_prompt(schema: str, sql: bool = False)`; la sección se
  incluye solo con `sql=True` (sin almacén la tool no existe, ver HANK-TECH-209). Con el default, el texto
  queda idéntico al actual.
- [ ] `src/chatbot/prompt/clima.py`: reescribir solo el párrafo "No atribuyas causalidad ... dejá que el
  usuario los compare" para que siga valiendo en los dos modos: sin causalidad; con una tool de gráfico
  no se cruzan los dos datasets (ofrecer dos gráficos por separado); si está disponible `consultar_sql`, el
  cruce por período se hace ahí. Conservar los literales "No atribuyas causalidad" y "dos gráficos".
- [ ] `tests/test_prompt.py`: con `sql=True` la sección aparece, menciona `consultar_sql`, `tasas`,
  `precipitaciones` y `Precipitación mm`, y prohíbe sumar la tasa; con el default no aparece;
  `test_orden_de_secciones_no_vacias_coincide_con_secciones` pasa a usar `sql=True` con marcador
  `"sql": "## Consultas SQL"`; el resto de los tests existentes siguen pasando.
- [ ] Entrada en `CHANGELOG.md` → `[Sin publicar]` → `### Added`.

## Criterios de aceptación

- `prompt.system_prompt(schema, sql=True)` incluye la sección SQL; `prompt.system_prompt(schema)` es idéntico al actual.
- No hay contradicciones con las secciones existentes (revisión manual del prompt completo).
- `.venv/bin/python -m pytest -q tests/test_prompt.py` pasa.

## Fuera de alcance

- La tool `consultar_sql` y el loop (HANK-TECH-209). El almacén (HANK-TECH-059).

## Precisiones de la revisión

- La columna de lluvia es **`Precipitación mm`** (`data.load_precipitaciones` renombra `milimetros`), no
  `Milimetros` como en el fork; las columnas de `precipitaciones` son `Fecha`, `Campo`, `Precipitación mm`
  más `Anio`/`Estacion`/`Mes` de `enrich_temporal`. `MesNum` lo agrega el almacén (HANK-TECH-059) en ambas
  tablas. La regla de lluvia queda: `SUM("Precipitación mm")` del período.
- Contradicción real detectada: `prompt/clima.py` dice "no hay tool de cruce... Ofrecé dos gráficos por
  separado", y el test `test_clima_prohibe_atribucion_causal_y_cruce_en_una_tool_call` lo fija. Como el plan
  aprobado busca justamente el cruce lluvia/tasa vía SQL, se suma `src/chatbot/prompt/clima.py` a `writes`
  para ajustar ese párrafo, preservando los literales que exige el test.
- Toggle `sql=False` por defecto: `agent._system_prompt` (único llamador, `src/chatbot/agent.py`) no cambia en
  este ticket; HANK-TECH-209 debe llamar `prompt.system_prompt(schema, sql=warehouse is not None)`.
  `test_agent_system_prompt_delega_en_prompt_package` sigue pasando con el default.
- Verificado: `SECCIONES` y el orden en `prompt/__init__.py`; `conversacion.py` ya tiene la regla de
  seguimientos (no duplicar); `temporal.py` define `Anio` como texto.

## Tickets relacionados

- Bloquea: HANK-TECH-209. Decisión: HANK-ADR-047, HANK-ADR-032. Plan: HANK-PLAN-005.
