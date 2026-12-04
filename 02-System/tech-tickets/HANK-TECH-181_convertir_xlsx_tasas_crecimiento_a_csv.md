---
domain: tech
type: tech-ticket
---

# HANK-TECH-181 — Convertir el xlsx a `data/tasas_crecimiento_tapalqueii.csv` y repuntar referencias

## Objetivo

Dejar el dataset nuevo como CSV consumible por `load_csv` y apuntar el proyecto a él.

## Contexto

El usuario movió `data/tapalqueii.csv` a `data/deprecated/` (como `tapalqueii_20261027.csv`) y dejó
`data/tasas_crecimiento_tapalqueii.xlsx` (hoja `datos`, 176.121 filas + header, columnas
`Fecha, Campo, Lote, Recurso, Kg MS ha/día, Superficie ha`; `Fecha` viene como texto ISO; 58.368
celdas vacías en `Kg MS ha/día`; ya no trae `CREA`; campos renombrados a los nombres de las
preguntas). La hoja `Hoja1` está vacía. El venv **no** tiene `openpyxl`: la conversión se hace con
stdlib (`zipfile` + `xml.etree.ElementTree.iterparse` sobre `xl/sharedStrings.xml` y
`xl/worksheets/sheet1.xml`), sin dependencias nuevas (HANK-ADR-041). Celdas sin `<v>` = vacío.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

Ninguna

## Tareas

- [ ] `scripts/xlsx_a_csv.py <xlsx> [--hoja datos] [--out <csv>]`: default de salida = mismo nombre
      con `.csv` (`data/tasas_crecimiento_tapalqueii.csv`); escribe atómico (`.tmp` + `os.replace`);
      imprime filas/columnas.
- [ ] Generar el CSV y verificar con `load_csv` + `schema_summary` (rango 2019-01-05..2026-08-21, 32 campos).
- [ ] `.env` (local, no versionado): `CSV_PATH=data/tasas_crecimiento_tapalqueii.csv`.
- [ ] `tests/test_charts_filtros.py`: `_TAPALQUEII_PATH` al CSV nuevo (el test sigue haciendo skip si no está).
- [ ] `scripts/eda_tapalqueii_adhoc.py`: ruta al CSV nuevo (y no depender de `CREA` si lo usa).
- [ ] grep de `tapalqueii.csv` / `CREA` en `src/`, `app.py`, `scripts/`, `tests/` y corregir lo que rompa (los textos "INTA/CREA" del prompt no son la columna: no tocar).
- [ ] Test mínimo de `xlsx_a_csv.py` con un xlsx sintético chico armado en el test (zipfile), dentro de `tests/test_charts_filtros.py` o archivo propio `tests/test_xlsx_a_csv.py`.
- [ ] Entrada en CHANGELOG.md → [Sin publicar] → ### Changed

## Criterios de aceptación

- `data/tasas_crecimiento_tapalqueii.csv` existe con 176.121 filas y las 6 columnas, mismo orden que el xlsx.
- `python3 -m pytest -q` verde.
- `.venv/bin/python -c "from chatbot.data import load_csv, schema_summary; ..."` carga el CSV sin error.

## Fuera de alcance

Cambiar código de producto (`src/chatbot/**`); borrar o tocar `data/deprecated/`.

## Tickets relacionados

- Plan: `02-System/plans/HANK-PLAN-001_ronda3_preguntas_tasas_crecimiento.md` (origen: sesion:20261027-V01_ronda3_preguntas_tasas_crecimiento)
- ADR: HANK-ADR-041, HANK-ADR-042
- Bloquea: HANK-TECH-182, HANK-TECH-187

## Precisiones de la revisión

- Verificado: `tests/test_charts_filtros.py:223` define `_TAPALQUEII_PATH = ... / "data" / "tapalqueii.csv"`
  y el `pytest.skip` de la línea 229 cita esa ruta: actualizar ambos (ruta y mensaje). El test
  `test_anti_p03_...` (línea 233) no depende de nombres de campo: solo exige un `Lote` repetido entre
  `Campo`s, que el dataset nuevo debe seguir cumpliendo (verificarlo al correr pytest con el CSV generado).
- Verificado: `scripts/eda_tapalqueii_adhoc.py:15` lee `data/tapalqueii.csv` (y lo cita en el docstring, línea 1);
  no usa la columna `CREA`. Cambiar ambas referencias.
- `scripts/make_agrobot_sample.py:7` menciona `tapalqueii.csv` solo en el docstring: fuera de alcance (no rompe nada).
- `src/chatbot/` no referencia `tapalqueii.csv` ni la columna `CREA` (solo el texto "INTA/CREA" del prompt).
  `load_csv` (`src/chatbot/data.py:38`) = `pd.read_csv` + `enrich_temporal`; `schema_summary` en la línea 100.
- `data/*.csv` y `data/*.xlsx` están en `.gitignore`: el CSV generado y `.env` (`CSV_PATH`, hoy
  `data/tapalqueii.csv` en la línea 6) son locales; no se versionan. El test de `xlsx_a_csv.py` va en
  `tests/test_xlsx_a_csv.py` (archivo nuevo, ya declarado en `writes`).
