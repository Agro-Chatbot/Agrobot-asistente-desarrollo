---
domain: tech
type: tech-ticket
discovered_from: sanity-2026-09-03
---

# HANK-TECH-012 — Desacoplar tests de `data/sample.csv` usando DataFrames en memoria como fixtures

## Objetivo

Que la suite de tests no dependa de las columnas concretas de `data/sample.csv`, usando
fixtures de DataFrames en memoria.

## Contexto

`tests/test_charts.py` y `tests/test_data.py` dependen de columnas hardcodeadas de
`sample.csv`; si el CSV cambia de columnas, la suite se rompe.

Descubierto por el sanity-auditor el 2026-09-03.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- HANK-TECH-003, HANK-TECH-004 (entorno y pytest funcionando).

## Tareas

- [ ] Crear un fixture `sample_df` en `tests/conftest.py`.
- [ ] Reescribir `test_charts.py` y `test_data.py` para usar el fixture en vez de leer el CSV.
- [ ] Cerrar las figuras matplotlib en los tests (`plt.close(fig)`, idealmente vía un fixture
      con `yield`/teardown en `conftest.py`). Hoy `tests/test_charts.py` no cierra las figuras
      que crea, acumula figuras abiertas y dispara warnings de matplotlib
      (`RuntimeWarning: More than 20 figures...`). Descubierto por el sanity-auditor
      el 2026-09-03.

## Criterios de aceptación

- La suite pasa aun con un `CSV_PATH` cuyo CSV tenga columnas distintas a `sample.csv`.
- Correr la suite no emite warnings de matplotlib por figuras sin cerrar.

## Fuera de alcance

- Nuevos tests de `agent.py` (ver HANK-TECH-011).

## Tickets relacionados

- discovered_from: sanity-2026-09-03
- Depende de: HANK-TECH-003, HANK-TECH-004.
- Relacionado: HANK-TECH-011 (tests de agent.py).
