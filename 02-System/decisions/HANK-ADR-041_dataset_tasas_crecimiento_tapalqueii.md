---
domain: tech
type: decision
---

# HANK-ADR-041 — `tasas_crecimiento_tapalqueii` reemplaza a `tapalqueii.csv` como dataset del agente

## Estado

`Aceptada` (el estado vive en `02-System/decisions.json`).

## Fecha

2026-10-27

## Contexto

El usuario dejó `data/tasas_crecimiento_tapalqueii.xlsx` y movió el dataset anterior a
`data/deprecated/`. Mismas 176.121 filas y mismo rango (2019-01-05..2026-08-21), pero los 32 campos
están renombrados a los nombres que usan los productores en las preguntas (Il Garda, Banchero,
Bunge...) y ya no está la columna `CREA`. El venv no tiene `openpyxl` y `load_csv` espera CSV.

## Opciones consideradas

### Opción A — Convertir a CSV con stdlib (`zipfile` + `iterparse`)

- Pros: sin dependencias nuevas; el agente sigue leyendo CSV (`CSV_PATH`); conversión reproducible por script.
- Contras: parser propio mínimo (strings compartidos, celdas vacías).

### Opción B — Agregar `openpyxl` y leer el xlsx directo

- Pros: menos código propio.
- Contras: dependencia nueva para una conversión puntual; `load_csv` y el MVP ("un solo CSV") cambian.

## Decisión

Opción A: `scripts/xlsx_a_csv.py` genera `data/tasas_crecimiento_tapalqueii.csv` (mismo nombre que la
fuente) y `CSV_PATH` apunta a él.

## Consecuencias

- Positivas: las preguntas literales apuntan a entidades que existen; se puede dejar de normalizar campos.
- Deuda: las entradas normalizadas de ronda 2 del golden set nombran campos que ya no existen.
- Las corridas anteriores (ronda 1/2) quedan como históricas sobre el dataset viejo.

## Relacionadas

- HANK-PLAN-001, HANK-TECH-181, HANK-ADR-042, HANK-ADR-019
