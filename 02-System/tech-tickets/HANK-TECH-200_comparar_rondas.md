---
domain: tech
type: tech-ticket
---

# HANK-TECH-200 — `scripts/comparar_rondas.py` + sección en `FLUJO.md`

## Objetivo

Comparar pregunta por pregunta dos rondas con los mismos IDs (status, tool, dataset) en un Markdown, para ver qué cambió con el dataset de precipitaciones.

## Contexto

HANK-ADR-045. Fragmentos en `docs/preguntas/<NN>-preguntas/_fragmentos/literal/Pxx.json` con claves `id, categoria, calls[{name,input,error?}], status, modo, ...` (ver `scripts/run_pregunta.py`). La última call sin `error` es la que se graficó (criterio de `graficos_respuestas.py`). `dataset` ausente en el input = `tasas`. Rondas en `scripts/preguntas_io.ROUNDS`.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

Ninguna (los tests usan fragmentos sintéticos; la ronda 03 real la corre HANK-TECH-201).

## Tareas

- [ ] `scripts/comparar_rondas.py --base 02 --nueva 03 [--output FILE]`: default de salida `ROUNDS[nueva]["dir"]/"<nueva>-comparacion_vs_<base>.md"`; tabla por P (categoría, status base/nueva, tool base/nueva, dataset base/nueva, `cambió`), resumen por categoría y totales (`no_tool→ok`, `ok→no_tool`, cambio de tool, cambio de dataset); P presentes en una sola ronda se listan aparte; escritura atómica; sin API. Leer IDs con `preguntas_io`.
- [ ] `tests/test_comparar_rondas.py`: fragmentos sintéticos en `tmp_path` (incluye `dataset` ausente → `tasas`, call con `error` ignorada, P faltante).
- [ ] `docs/preguntas/FLUJO.md`: ronda `03` (re-corrida sobre dos datasets), uso de `simular_pregunta.py` como alternativa sin crédito (HANK-ADR-043) y el paso de comparación; actualizar la tabla de costos.
- [ ] Entrada en CHANGELOG.md → [Sin publicar] → ### Added

## Criterios de aceptación

- El script genera el Markdown esperado sobre los fragmentos sintéticos; `.venv/bin/python scripts/comparar_rondas.py --base 01 --nueva 02 --output /tmp/x.md` no rompe con datos reales (IDs parcialmente comunes).
- `.venv/bin/python -m pytest -q` sin fallos nuevos.

## Fuera de alcance

Comparar explicaciones textuales o auditorías; correr la ronda 03.

## Tickets relacionados

- Plan: `02-System/plans/HANK-PLAN-003_ronda03_preguntas_dos_datasets.md` (origen: sesion:20261103-V01_agregar_csv_precipitaciones)
- ADR: HANK-ADR-045, HANK-ADR-044, HANK-ADR-043, HANK-ADR-042
- Bloquea: HANK-TECH-201

## Precisiones de la revisión

- Verificado: `scripts/preguntas_io.py:29` define `ROUNDS` (hoy solo `"01"` y `"02"`; `"03"` lo agrega HANK-TECH-198). El script toma `--base`/`--nueva` con `choices=tuple(preguntas_io.ROUNDS)` (mismo patrón que `build_respuestas.py`), así `--nueva 03` funciona apenas aterrice 198 sin depender de él. Los tests **no** usan `ROUNDS["03"]`: monkeypatchean `preguntas_io.ROUNDS` (o el dict importado por el script) con `dir` en `tmp_path`.
- Verificado: los fragmentos tienen `id, categoria, calls, status, modo, ...` (ej. `02-preguntas/_fragmentos/literal/P01.json`: `status=ok`, `modo=simulado_claude_p`, call `bar_chart` sin `dataset` → `tasas`). Se compara solo la variante `literal` (`01-preguntas` también tiene `normalizada`, se ignora). Categoría y orden: de la `categoria` del fragmento y el número de `Pxx` (`preguntas_io._ID_NUM_RE`, línea 52); no hace falta parsear el `.md`.
- Criterio de la call graficada: el de `graficos_respuestas.last_ok_call` (línea 37: última call sin `error`), pero **sin** el corte por `status`: para `no_tool`/`failed` sin call válida la tool se muestra como `—`. Se reimplementa en 3 líneas en vez de importar `graficos_respuestas` (que arrastra matplotlib/`chatbot.charts`).
- Verificado con datos reales: `01-preguntas/_fragmentos/literal` tiene 24 P y `02-preguntas/_fragmentos/literal` 40 → el smoke `--base 01 --nueva 02` ejercita "P presentes en una sola ronda" (P25..P40).
- Verificado: `FLUJO.md` no menciona `simular_pregunta.py` ni la ronda 03; la tabla a actualizar es `## Costo esperado por etapa` (línea 79). Agregar la fila de `simular_pregunta.py` (suscripción, sin crédito de API) y la del paso de comparación (sin API).
- Patrón de import en tests: `sys.path.insert(0, .../scripts)` + `import comparar_rondas` (como `tests/test_graficos_respuestas.py:10`). `writes` y `depends_on` del registro quedan como están.
