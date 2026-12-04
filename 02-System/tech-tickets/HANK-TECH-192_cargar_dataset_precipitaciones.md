---
domain: tech
type: tech-ticket
---

# HANK-TECH-192 — Cargar el CSV de precipitaciones como segundo dataset

## Objetivo

Que el proyecto cargue `data/Campo_precipitaciones_2018-2026.csv` como un DataFrame normalizado y exponga ambos datasets (tasas + precipitaciones) con un schema combinado para el prompt.

## Contexto

HANK-ADR-044. El CSV tiene 19.968 filas (32 campos × 624 péntadas, 2018-01-01..2026-08-26), columnas `CAMPO, lat, lon, Atributo, fecha (int YYYYMMDD), año, mes, dia, milimetros`. **Encoding mixto**: el header viene en latin-1 (`a\xf1o`) y los datos en UTF-8 (`Santa Fé`); leído como UTF-8 los 32 campos coinciden con los `Campo` de `tasas_crecimiento_tapalqueii.csv`. `milimetros` = acumulado de la péntada. Se lee el archivo original (sin derivado), así una re-exportación sigue funcionando. `data/*.csv` y `.env` no se versionan.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

Ninguna

## Tareas

- [ ] `config.py`: `PRECIP_CSV_PATH` (env `PRECIP_CSV_PATH`, default `data/Campo_precipitaciones_2018-2026.csv`, relativo a `PROJECT_ROOT` igual que `CSV_PATH`).
- [ ] `data.py`: `load_precipitaciones(path)` → `pd.read_csv(path, encoding="utf-8", encoding_errors="replace")`, renombra `CAMPO→Campo`, `fecha→Fecha` (`pd.to_datetime(..., format="%Y%m%d")`), `milimetros→Precipitación mm`; descarta `Atributo`, `lat`, `lon` y las columnas de año/mes/día (por posición o por prefijo, no por el nombre con encoding roto); aplica `enrich_temporal`. Orden de columnas: `Fecha, Campo, Precipitación mm, Anio, Estacion, Mes`.
- [ ] `data.py`: `load_datasets(tasas_path=None, precip_path=None)` → `(dfs, schema)`; `dfs = {"tasas": load_csv(...), "precipitaciones": load_precipitaciones(...)}`; `schema` = `"### Dataset `tasas`\n" + schema_summary(tasas) + "\n\n### Dataset `precipitaciones`\n" + schema_summary(precip)`. Si el CSV de precipitaciones no existe: `dfs` solo con `tasas`, schema solo de tasas (con su encabezado) y aviso por stderr. Defaults: `config.CSV_PATH` / `config.PRECIP_CSV_PATH`.
- [ ] `.env.example`: línea `PRECIP_CSV_PATH=data/Campo_precipitaciones_2018-2026.csv` con comentario de una línea.
- [ ] `tests/test_data_precipitaciones.py`: CSV sintético escrito en bytes (header latin-1 + filas UTF-8 con `Santa Fé`) → columnas esperadas, `Santa Fé` intacto, `Fecha` datetime, `Anio` str; `load_datasets` con y sin el CSV de precipitaciones (tmp_path); test sobre el CSV real con `pytest.skip` si no existe (19.968 filas, 32 campos = set de `Campo` de tasas).
- [ ] Entrada en CHANGELOG.md → [Sin publicar] → ### Added

## Criterios de aceptación

- `load_precipitaciones` sobre el CSV sintético devuelve `Fecha, Campo, Precipitación mm, Anio, Estacion, Mes` y `Santa Fé` bien decodificado.
- Sobre el CSV real: 19.968 filas, 32 campos idénticos a los de tasas.
- `load_datasets()` sin CSV de precipitaciones devuelve solo `tasas` sin error.
- `.venv/bin/python -m pytest -q` verde.

## Fuera de alcance

Tools, prompt, app y scripts (HANK-TECH-193/194/195). No modificar el CSV original ni generar uno derivado.

## Tickets relacionados

- Plan: `02-System/plans/HANK-PLAN-002_dataset_precipitaciones.md` (origen: sesion:20261103-V01_agregar_csv_precipitaciones)
- ADR: HANK-ADR-044 (supersede HANK-ADR-033)
- Bloquea: HANK-TECH-195

## Precisiones de la revisión

- Verificado (bytes): el header del CSV es `CAMPO,lat,lon,Atributo,fecha,a\xf1o,mes,dia,milimetros` en latin-1, con fin de línea CRLF. Con `encoding="utf-8", encoding_errors="replace"`, la columna del año se lee como `a�o` y el resto de los nombres sale intacto. Para descartarla, usar el nombre reemplazado o la posición, nunca `"año"`.
- Verificado: con esa lectura, `Santa Fé` se decodifica bien. El set de `CAMPO` (32) es idéntico al de `Campo` en `data/tasas_crecimiento_tapalqueii.csv`. El rango de `fecha` es 2018-01-01..2026-08-26.
- `fecha` se lee como `int64`. Para parsearla, usar `pd.to_datetime(df["fecha"].astype(str), format="%Y%m%d")`: un int sin `astype(str)` se interpretaría como nanosegundos.
- El entorno tiene pandas 3.0.6: `encoding_errors` está soportado y las columnas de texto salen con dtype `str`. `enrich_temporal` (`src/chatbot/data.py:24`) acepta `Fecha` ya en datetime.
- `.env.example` hoy contiene `CSV_PATH=data/sample.csv` (línea 6, bloque `# Datos`). La línea `PRECIP_CSV_PATH` va debajo. El `.env` local no necesita cambios porque rige el default. `data/*.csv` está en `.gitignore` (línea 35), así que el test sobre el CSV real hace `pytest.skip` si falta.
- `src/chatbot/data.py` hoy no importa `sys`: el aviso por stderr de `load_datasets` necesita agregar ese import. `config.py` (líneas 13-16) es el patrón a copiar para `PRECIP_CSV_PATH`.
