---
domain: tech
type: decision
---

# HANK-ADR-031 — Dataset de ejemplo forrajero sintético, determinista y versionado

## Estado

`Aceptada`

(El estado vive en `02-System/decisions.json`; acá se refleja para lectura.)

## Fecha

2026-09-14

## Contexto

`data/sample.csv` tiene esquema de ventas (columna `fecha` en minúscula) y no ejercita
`enrich_temporal` ni `soporte_animal`; `data/tapalqueii.csv` (176k filas) no es publicable y está
ignorado por git. El ejemplo y los tests del dominio forrajero del template necesitan datos con el
esquema real.

## Opciones consideradas

### Opción A — Muestrear `tapalqueii.csv`

- Pros: valores reales.
- Contras: datos de terceros, no publicables.

### Opción B — Script generador con seed fija + CSV versionado (~288 filas)

- Pros: corre desde un clon limpio sin ejecutar nada; test de byte-identidad detecta drift entre script
  y CSV; esquema idéntico al real (`Fecha, CREA, Campo, Lote, Recurso, Kg MS ha/día, Superficie ha`).
- Contras: valores no realistas agronómicamente.

### Opción C — Solo el script, CSV generado en bootstrap

- Pros: sin binarios en el repo.
- Contras: tests dependen de un paso previo; `numpy` en bootstrap.

## Decisión

Opción B. `scripts/make_sample_data.py --seed 42` → `data/sample_forrajero.csv`, < 40 KB, con ~2 % de
nulos en la tasa para ejercitar el manejo de NaN.

## Consecuencias

- Positivas: ejemplo Streamlit y CLI funcionan out-of-the-box con `--domain forrajero`.
- Deuda / costo asumido: documentar en el README que los valores son sintéticos.
- Habilita: HANK-TECH-143 (paridad) sin acceso a datos reales.

## Relacionadas

- Relacionada con: HANK-ADR-027, HANK-ADR-028; HANK-TECH-136, HANK-TECH-137, HANK-TECH-138, HANK-TECH-143.
