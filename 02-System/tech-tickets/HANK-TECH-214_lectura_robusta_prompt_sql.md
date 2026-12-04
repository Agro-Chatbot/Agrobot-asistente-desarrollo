---
domain: tech
type: tech-ticket
---

# HANK-TECH-214 — Lectura robusta de CSV/XLSX y ajustes del prompt SQL del fork

## Objetivo

Leer CSV con codificación mixta (UTF-8/cp1252 por línea) y archivos Excel sin parches ad hoc, y sumar
al prompt SQL las reglas del fork que nos faltan.

## Contexto

Commits del fork `aa9e5bd` (`decode_robust`, `read_csv_robust`, `read_table_file` en `data.py`;
`tests/test_data_robust.py`) y `19c0a7f`/`42c4cf2`/`5b2ac67` (prompt SQL), referencia en `/private/tmp/claude-501/-Users-mac-Asistente-04-Proyectos-Chatbot-Hank-agro/ee6f2568-232e-4e41-82f0-236a0b38faaf/scratchpad/fork/repo` (si no está: `gh repo clone danielkolod/AgroBot-Hank` en un directorio temporal).
Hoy `load_precipitaciones` lee con `encoding_errors="replace"` y descarta columnas por posición porque
el header viene en latin-1. Plan HANK-PLAN-006.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

Ninguna

## Tareas

- [ ] `data.py`: `decode_robust`, `read_csv_robust`, `read_table_file` (`.xlsx/.xlsm/.xls`, hoja `datos`
      o la primera con contenido); `load_csv` y `load_precipitaciones` los usan. `load_precipitaciones`
      conserva su salida (`Fecha`, `Campo`, `Precipitación mm` + temporales); `CSV_PATH` puede ser .xlsx.
- [ ] `prompt/sql.py`: sumar a `SECCION` solo las reglas del fork que faltan (ver Precisiones), adaptadas
      a nuestras tablas (`tasas`, `precipitaciones`, sin tabla `campos`): (a) antes de decir que un campo,
      lote o recurso no existe, verificarlo con `SELECT DISTINCT ... WHERE ... ILIKE '%texto%'`; si no
      existe, decirlo y sugerir hasta 3 nombres parecidos que sí existan, sin responder con el parecido por
      cuenta propia; (b) al listar recursos/lotes/campos, listarlos tal cual figuran, sin agruparlos en
      categorías salvo que se pida; (c) los nombres de lote se repiten entre campos y recursos: filtrar
      siempre por `Campo` y, si hay más de un `Recurso`, mostrarlos todos o preguntar.
- [ ] `pyproject.toml`: `openpyxl>=3.1` en `dependencies` (hoy no está declarado ni instalado en `.venv`).
- [ ] `tests/test_prompt.py`: assert de las reglas nuevas en `system_prompt(..., sql=True)`; `tests/test_data_robust.py`
      (cp1252, mixto, BOM, xlsx con hoja `datos` y sin ella; el xlsx se arma en `tmp_path`, se saltea si falta openpyxl).
- [ ] Entrada en CHANGELOG.md → [Sin publicar] → ### Changed

## Criterios de aceptación

- `load_datasets()` devuelve los mismos DataFrames (columnas y filas) que antes para los CSV actuales.
- `pytest -q tests/test_data_robust.py tests/test_data.py tests/test_data_precipitaciones.py tests/test_prompt.py` pasa; la suite no suma fallos a los 3 previos.
- `system_prompt(schema, sql=True)` contiene las reglas (a)-(c); con `sql=False` no.
- `load_precipitaciones` ya no usa `encoding_errors="replace"` y el comentario que lo justificaba se borra.

## Fuera de alcance

- Tabla `campos` (lat/lon): no tenemos el archivo. Autodescubrimiento de tablas en `DATA_DIR` del fork.

## Tickets relacionados

- Relacionado: HANK-TECH-208 (sección SQL del prompt), HANK-ADR-047.

## Precisiones de la revisión

- Verificado: `src/chatbot/data.py` tiene `load_csv` (l. 41, `pd.read_csv` directo) y `load_precipitaciones`
  (l. 46-53, `encoding="utf-8", encoding_errors="replace"`). Selecciona columnas por nombre (`fecha`, `CAMPO`,
  `milimetros`), no por posición: lo que se pierde es el header `año` (byte `0xF1` en latin-1), que no se usa.
  Con `decode_robust` el header sale `año` y la salida no cambia.
- Ya cubierto, se saca del alcance: las expresiones relativas contra la última fecha con datos, "salida del
  invierno" y la mención de períodos parciales están en `prompt/temporal.py` (HANK-TECH-148) y `prompt/clima.py`,
  que se incluyen también con `sql=True` (la sección SQL suma, no reemplaza). "Verificar con `SELECT DISTINCT`
  antes de afirmar" ya existe en `prompt/sql.py:33-34`; se amplía con `ILIKE` y la sugerencia de parecidos.
- Del fork (`prompt/sql.py` l. 98-110) faltaban: sugerir parecidos sin asumir, listar valores tal cual y lotes
  repetidos entre campos. La regla de seguimiento no se porta porque la cubre `prompt/conversacion.py` (HANK-ADR-046).
- `openpyxl` no está en `pyproject.toml` ni en `.venv`: sin eso `read_table_file` no lee .xlsx. Se suma
  `pyproject.toml` a `writes`. HANK-TECH-213 también lo escribe (extra `proveedores`): lanzar la ola con
  `SHARED_FILES="CHANGELOG.md pyproject.toml"` para el reconcile post-ola de `run-parallel.sh`.
- Tests existentes que tocan este scope: `tests/test_data.py`, `tests/test_data_precipitaciones.py`,
  `tests/test_prompt.py` (l. 288-301, sección SQL). La referencia del fork `tests/test_data_robust.py` existe en el clon.

