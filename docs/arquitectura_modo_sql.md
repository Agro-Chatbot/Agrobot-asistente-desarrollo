# Arquitectura del modo SQL

Documento escrito a mano (no lo genera `run-docs.sh`). Describe cómo el agente consulta los datos
con SQL desde HANK-PLAN-005 (2026-11-21). Decisión: HANK-ADR-047, que supersede HANK-ADR-002.

**Resumen:** el LLM no se conecta a la base. Escribe el texto de una consulta como argumento de la
tool `consultar_sql`; nuestro código Python la valida, la ejecuta sobre un DuckDB en memoria y le
devuelve el resultado como texto. Es el mismo mecanismo de tool use que el de los gráficos.

## Flujo de una pregunta

```
Usuario ──► app.py ──► agent.answer(query, df, schema, history, warehouse)
                              │
                              ▼
                 Claude (API de Anthropic): system prompt con el esquema
                 de las tablas (columnas, tipos, valores), sin datos
                              │
                 responde con un tool_use:
                 ┌────────────┴─────────────┐
                 ▼                          ▼
   consultar_sql {"sql": "SELECT ..."}   bar_chart / line_chart / ...
                 │                          │
   agent.py (Python, en nuestro proceso):   sobre el resultado del último SQL
   1. barrera: rechaza SUM de la tasa       (o sobre los DataFrames si no hubo SQL)
   2. warehouse.query(sql)                  │
                 │                          ▼
   DuckDB en memoria                     PNG + resumen → Claude explica
   → DataFrame                              │
                 │                          ▼
   las primeras 60 filas en CSV          (fig, texto) a la UI
   vuelven a Claude como tool_result
                 │
   Claude decide: otro SQL, un gráfico o responder en texto
```

## Piezas

### `src/chatbot/warehouse.py` — el almacén

- DuckDB **en memoria**, dentro del proceso de Streamlit (no es un servidor).
- `Warehouse.from_datasets(dfs)` lo carga desde los mismos DataFrames de `data.load_datasets()`:
  tablas `tasas` y `precipitaciones` (si falta el CSV de precipitaciones, solo `tasas`), con la
  columna `MesNum` agregada para cruzar por período. `app.py` lo cachea con `@st.cache_resource`.
- Después de cargar se bloquea: `enable_external_access = false` (sin archivos),
  `lock_configuration = true` (no se puede revertir) y `memory_limit = 1GB`.
- `query(sql)`: exactamente una sentencia y de tipo `SELECT`/`WITH ... SELECT` (vía
  `extract_statements`); timeout de 15 s (`cursor.interrupt`); más de 20.000 filas se rechaza.
  Cualquier error es un `SqlError` con un mensaje apto para que el modelo corrija.

### `src/chatbot/agent.py` — el loop

- Con `warehouse`, `answer()` y `answer_trace()` usan `_sql_loop`; sin él, el flujo de siempre
  (una tool de gráfico + explicación, con un reintento).
- `_sql_loop`: hasta `MAX_STEPS = 8` llamadas al modelo por pregunta, con
  `disable_parallel_tool_use`. En la última se fuerza `tool_choice=none`, así que el modelo tiene
  que responder en texto con lo que tenga.
- Barrera de dominio en código (`_SUM_TASA`): un SQL que suma `"Kg MS ha/día"` se rechaza antes de
  ejecutarse, con la explicación de cómo calcularlo bien.
- El resultado vuelve al modelo como CSV (`_format_result`): hasta 60 filas, con los números
  redondeados a 4 decimales.
- Tools de gráfico (las únicas que dibujan):
  - Si antes hubo un SQL exitoso, grafican **su resultado**, sin `filter_col`, `filter_val`,
    `filters`, `date_from`, `date_to` ni `dataset`, porque el filtrado ya se hizo en el SQL.
  - Si no hubo SQL, funcionan igual que antes, sobre los DataFrames.
- Multi-turno (HANK-ADR-046): en el historial, el turno previo se etiqueta "Consulta SQL" o
  "Gráfico generado"; una respuesta solo en texto devuelve como `tool_call` el último SQL.

### `src/chatbot/prompt/sql.py` — la guía para el modelo

Sección del system prompt, activa con `system_prompt(schema, sql=True)`:

- Cuándo usar SQL (cruces lluvia/tasa, rankings, CV entre años, producción y raciones acumuladas,
  respuestas numéricas) y cuándo un gráfico directo.
- Cómo cruzar: agregar cada tabla antes de unir, por `Campo` + `Anio` + `MesNum`.
- Reglas de cálculo: no sumar la tasa; lluvia = `SUM` del período; superficie de cada lote una sola
  vez; raciones = kg MS / 8; `COUNT` para advertir cuando hay pocos datos.
- Con el productor no se nombran tablas, SQL ni "registros".

## Qué ve y qué no ve el LLM

| Ve | No ve / no tiene |
|---|---|
| El esquema de cada tabla (columnas, tipos, valores categóricos, cobertura temporal) | Las filas crudas (unas 176 mil en `tasas`) |
| Hasta 60 filas del resultado de cada consulta | Conexión, credenciales o acceso a archivos |
| Los mensajes de error de sus consultas | Posibilidad de escribir, crear tablas o cambiar la configuración |

## Límites y riesgos

- **Seguridad:** acotada por el sandbox de arriba, cubierto por `tests/test_warehouse.py`.
  Ampliarla (escritura, otro lenguaje, archivos) requiere una ADR nueva.
- **Calidad:** el riesgo que queda es un `SELECT` válido pero mal pensado (un join que duplica filas,
  un promedio mal ponderado). Se mitiga con el prompt, la barrera `_SUM_TASA` y la auditoría contra
  el golden set (`./run-auditoria.sh`).
- **Costo:** una pregunta puede usar varias llamadas al modelo (como máximo 8).
- **Origen:** portado del fork `danielkolod/AgroBot-Hank` (commit `e5f5240`) y adaptado a los dos
  datasets, al paquete de prompt y al multi-turno.

## Tests

- `tests/test_warehouse.py`: sandbox (DDL/DML, varias sentencias, archivos, `SET`, filas, timeout).
- `tests/test_agent_sql.py`: SQL a texto, SQL a gráfico, gráfico sin SQL, corrección de errores,
  barrera de la suma, último paso en texto, historial.

## Relacionadas

- HANK-ADR-047 (decisión), HANK-ADR-002 (superseded), HANK-ADR-044 (dos datasets),
  HANK-ADR-046 (multi-turno), HANK-ADR-032 (prompt por secciones).
- HANK-PLAN-005; HANK-TECH-059, HANK-TECH-208, HANK-TECH-209; HANK-TECH-207 (validación manual).
