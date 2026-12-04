---
domain: tech
type: tech-ticket
---

# HANK-TECH-195 — Cablear `load_datasets()` en la app y los scripts de corrida

## Objetivo

Que la app Streamlit y los scripts de corrida pasen al agente ambos datasets y el schema combinado, para que las preguntas de lluvia funcionen de punta a punta.

## Contexto

HANK-ADR-044. Depende de `data.load_datasets()` (HANK-TECH-192) y de que `registry.run_tool` acepte un dict de dfs (HANK-TECH-193). `answer(query, df, schema)` / `answer_trace` no cambian de firma: el `df` pasa a ser el dict. Callers hoy: `app.py:20` (`load_csv(config.CSV_PATH)` + `schema_summary`), `scripts/run_pregunta.py:208`, `scripts/run_modelo.py:113`, `scripts/demo_preguntas.py:70`, `scripts/graficos_respuestas.py:124` (`args.csv or config.CSV_PATH`), `scripts/simular_pregunta.py` (verificar cómo carga el df y si arma el catálogo de tools desde `tool_schemas()`).

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- HANK-TECH-192 (`load_datasets`)
- HANK-TECH-193 (`run_tool` con dict)

## Tareas

- [ ] `app.py`: `_load()` usa `load_datasets()`; caption con filas por dataset (ej. "Datasets: tasas_crecimiento_tapalqueii.csv — N filas · Campo_precipitaciones_2018-2026.csv — M filas"); el manejo de `FileNotFoundError` sigue para el de tasas.
- [ ] `scripts/run_pregunta.py` (líneas 207-209), `scripts/run_modelo.py` (`responder`, líneas 113-114) y `scripts/demo_preguntas.py` (líneas 69-71): reemplazar `load_csv`+`schema_summary` por `load_datasets()` y ajustar los imports.
- [ ] `csv_rows` y conteos de filas: `run_pregunta.py:127` (`int(len(df))`), `run_modelo.py` (`trace["csv_rows"] = int(len(df))`) y `demo_preguntas.py:102` (`({len(df)} filas)`) pasan a usar `len(dfs["tasas"])` — con un dict, `len()` daría 2. En `demo_preguntas.py:102` nombrar también el CSV de precipitaciones si está cargado.
- [ ] `scripts/graficos_respuestas.py:124`: `df = load_csv(args.csv or config.CSV_PATH)` → `dfs, _ = load_datasets(tasas_path=args.csv)` (o el default); `render_png` (línea 48) ya llama `run_tool(call["name"], df, ...)`, que con HANK-TECH-193 acepta el dict, así las calls con `dataset="precipitaciones"` rinden. `--csv` sigue reemplazando solo el de tasas.
- [ ] Verificar que los tests existentes de esos scripts (`tests/test_run_modelo.py`, `tests/test_simular_pregunta.py`, etc.) siguen verdes; ajustarlos solo si mockean `load_csv` por nombre.
- [ ] Test: `answer_trace` con cliente fake que devuelve `bar_chart` con `dataset="precipitaciones"` sobre un dict sintético → `status == "ok"` y summary con `Precipitación mm`.
- [ ] Entrada en CHANGELOG.md → [Sin publicar] → ### Changed

## Criterios de aceptación

- `streamlit run app.py` muestra el caption con los dos datasets.
- `.venv/bin/python scripts/run_pregunta.py --ronda 02 --id P01 --variant literal --dry-run` no rompe (el dry-run no carga datasets: `df=None`, línea 204).
- `csv_rows` de los fragmentos sigue siendo la cantidad de filas de tasas (no `2`).
- `.venv/bin/python -m pytest -q` verde.

## Fuera de alcance

Cambios en `src/chatbot/charts/**`, `data.py` y `prompt/**`. `scripts/simular_pregunta.py` no se toca: delega en `run_pregunta.main` (línea 142) y no carga datasets propios.

## Tickets relacionados

- Plan: `02-System/plans/HANK-PLAN-002_dataset_precipitaciones.md` (origen: sesion:20261103-V01_agregar_csv_precipitaciones)
- ADR: HANK-ADR-044 (supersede HANK-ADR-033)

## Precisiones de la revisión

- Verificado: `app.py:20-21` (`_load`), `:27` (mensaje `FileNotFoundError` con `config.CSV_PATH`), `:35` (caption) y `:72` (`answer(query, df, schema)`).
- `scripts/simular_pregunta.py` no carga el dataset: parchea `agent.get_client` y delega en `run_pregunta.main` (línea 142); su catálogo de tools sale de las `tools` que recibe el cliente (= `tool_schemas()`, ya con `dataset` por HANK-TECH-193). Se saca de `writes`.
- Agregado: `len(df)` sobre el dict rompe `csv_rows` (`run_pregunta.py:127`, `run_modelo.py` en `responder`) y el header de `demo_preguntas.py:102`; ahora es tarea explícita.
- Corregido: `run_pregunta.py --dry-run` no carga datasets (`df=None`, línea 204), así que el criterio "el dry-run carga ambos" no era verificable; se reemplaza.
- `tests/test_graficos_respuestas.py` pasa `--csv` con un CSV sintético (`region,ventas`): con `load_datasets(tasas_path=...)` el de tasas es ese y el de precipitaciones el real (o ausente con aviso); el test sigue siendo válido. `tests/test_run_modelo.py` mockea `rm.responder`, no `load_csv`.
- `tests/test_agent_dataset.py` (nuevo) aloja el test de `answer_trace` con `dataset="precipitaciones"`; ya figura en `writes`.

