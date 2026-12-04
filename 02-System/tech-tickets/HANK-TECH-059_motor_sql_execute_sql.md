---
domain: tech
type: tech-ticket
---

# HANK-TECH-059 — `warehouse.py`: DuckDB en memoria con `tasas` y `precipitaciones`, solo SELECT

## Objetivo

Crear `src/chatbot/warehouse.py`: un almacén DuckDB en memoria, cargado desde los DataFrames que ya
produce `data.load_datasets()`, que ejecute un único `SELECT` por llamada con el sandbox de
HANK-ADR-047.

## Contexto

Reescrito en la sesión `20261121-V08_analisis_fork_agrobot_sql` (HANK-PLAN-005). La ADR pendiente que
bloqueaba este ticket quedó resuelta con **HANK-ADR-047**, que supersede a HANK-ADR-002. Se porta la
implementación del fork `danielkolod/AgroBot-Hank` (`src/chatbot/warehouse.py` y
`tests/test_warehouse.py`, leer con `gh api 'repos/danielkolod/AgroBot-Hank/contents/<ruta>?ref=e5f5240' --jq .content | base64 -d`), adaptándola:

- Las tablas **no** se buscan con globs en `data/`: se construyen desde el dict de DataFrames de
  `data.load_datasets()` (claves `tasas` y `precipitaciones`; ver `src/chatbot/data.py`). No hay tabla
  `campos`.
- Las columnas derivadas (`Anio`, `Estacion`, `Mes`) ya vienen de `enrich_temporal`; agregar `MesNum`
  (mes 1-12) a cada tabla con `Fecha` para facilitar cruces por período, sin modificar los DataFrames
  originales (copiar).
- No se porta `read_csv_robust`/`read_table_file` ni el resto del fork.

El agente todavía no usa el almacén (eso es HANK-TECH-209).

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

Ninguna.

## Tareas

- [ ] Agregar `duckdb` a `dependencies` de `pyproject.toml` e instalarlo en `.venv` (`.venv/bin/pip install -e .`). `requirements.txt` es solo `-e .` + `pytest`: no se toca.
- [ ] `src/chatbot/warehouse.py`: `SqlError(ValueError)`, `Warehouse(tables: dict[str, DataFrame])`
  (carga + bloqueo `enable_external_access=false`, `lock_configuration=true`), `Warehouse.from_datasets(dfs)`,
  `schema_text()` (por tabla, reutilizando `data.schema_summary`), `tables`/`caption()` y
  `query(sql) -> DataFrame`: una sola sentencia vía `extract_statements`, solo tipo SELECT, timeout
  de 15 s con `threading.Timer` + `cursor.interrupt`, máximo 20.000 filas y un cursor por consulta.
- [ ] `tests/test_warehouse.py` (con DataFrames chicos sintéticos, sin leer `data/`): SELECT válido,
  WITH ... SELECT, rechazo de INSERT/DROP/CREATE/UPDATE/COPY/ATTACH/PRAGMA, varias sentencias,
  `read_csv('...')` bloqueado por el acceso externo, `SET` bloqueado, más de 20.000 filas, SQL vacío,
  SQL inválido y que `MesNum` exista.
- [ ] Entrada en `CHANGELOG.md` → `[Sin publicar]` → `### Added`.

## Criterios de aceptación

- `Warehouse.from_datasets(load_datasets()[0])` crea las tablas `tasas` y `precipitaciones`.
- Todo lo que no sea un único SELECT se rechaza con `SqlError` y un mensaje legible.
- No se puede leer ni escribir archivos desde el SQL.
- `.venv/bin/python -m pytest -q tests/test_warehouse.py` pasa y el resto de la suite no se rompe.

## Fuera de alcance

- Tool `consultar_sql` y la integración en el agente o la UI (HANK-TECH-209).
- Prompt (HANK-TECH-208).
- Barrera de `SUM` de la tasa (va en el agente, HANK-TECH-209).

## Precisiones de la revisión

- Verificado: `data.load_datasets()` (`src/chatbot/data.py:56`) devuelve `(dfs, schema)`; `dfs` tiene `tasas` siempre y `precipitaciones` solo si existe `config.PRECIP_CSV_PATH` (`data/Campo_precipitaciones_2018-2026.csv`). `Warehouse.from_datasets` debe aceptar el dict con una sola tabla.
- Columnas reales de `precipitaciones` (`data.load_precipitaciones`): `Fecha`, `Campo`, `Precipitación mm` + `Anio`/`Estacion`/`Mes`. **No** existe `Milimetros` (nombre del fork): no renombrar; los tests y el docstring usan `"Precipitación mm"` (identificador con tilde, entre comillas dobles en SQL).
- `enrich_temporal` (`data.py:27`) agrega `Anio` (texto), `Estacion` y `Mes` (nombre); `MesNum` no existe y se agrega en el almacén. No portar `prepare()`, `find_source()`, `from_dir()` ni `DEFAULT_SOURCES` del fork: los datos ya llegan normalizados.
- `duckdb` no está instalado en `.venv` (verificado). `requirements.txt` = `-e .` y `pytest`, por eso sale de `writes`.
- Referencias del fork verificadas con `gh api` (`warehouse.py` 160 líneas, `tests/test_warehouse.py` 145 líneas en `e5f5240`); sus tests usan `from_dir`/`Milimetros` y hay que adaptarlos a DataFrames sintéticos.
- Fuera de este ticket: `scripts/export_agrobot.py` lista los tests a exportar uno por uno, así que `tests/test_warehouse.py` no se publicará hasta sumarlo al `MANIFEST` (`src/chatbot/` entra entero). Main lo resuelve al exportar.

## Tickets relacionados

- Bloquea: HANK-TECH-209. Decisión: HANK-ADR-047. Plan: HANK-PLAN-005.
- Relacionado: HANK-TECH-037 (multi-tabla), HANK-TECH-038.
