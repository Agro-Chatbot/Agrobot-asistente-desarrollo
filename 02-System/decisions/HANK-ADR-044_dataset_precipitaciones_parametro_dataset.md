---
domain: tech
type: decision
---

# HANK-ADR-044 — Precipitaciones como segundo dataset, con parámetro `dataset` en las tools genéricas

## Estado

`Aceptada` (el estado vive en `02-System/decisions.json`).

## Fecha

2026-11-03

## Contexto

El usuario dejó `data/Campo_precipitaciones_2018-2026.csv`: 19.968 filas, 32 campos (los mismos
nombres que `tasas_crecimiento_tapalqueii.csv`) × 624 péntadas, 2018-01-01..2026-08-26, mm
acumulados por péntada. El header viene en latin-1 y los datos en UTF-8. El agente hoy opera sobre
un único DataFrame (`answer(query, df, schema)`, `run_tool(name, df, params)`) y HANK-ADR-033 le
ordena declarar que no hay datos de lluvia. Las granularidades no coinciden: tasas es por
lote/recurso y fecha; lluvia es por campo y péntada.

## Opciones consideradas

### Opción A — Segundo dataset + parámetro `dataset` en las tools genéricas

- Pros: bar/line/scatter/histogram/pie sirven para lluvia sin tools nuevas; un solo punto de cambio
  (`registry`); firmas de `answer`/`answer_trace` intactas (el `df` pasa a ser un dict).
- Contras: tocar los callers (app y scripts de corrida); el agente tiene que elegir bien el dataset.

### Opción B — Tool dedicada `precipitaciones`

- Pros: sin cambios de firma ni callers.
- Contras: la lluvia solo se grafica como esa tool lo prevea; duplica lógica de agregación/filtros.

### Opción C — Join de la lluvia en el DataFrame de tasas

- Pros: cero cambios de firma.
- Contras: los mm se repiten por cada lote/recurso del campo; un `sum` por campo multiplica la
  lluvia. Descartada.

## Decisión

Opción A (elegida por el usuario): `data.load_datasets()` carga ambos y arma un schema con
encabezado por dataset; `registry.tool_schemas()` inyecta `dataset` (enum `tasas|precipitaciones`,
default `tasas`) en las cinco tools genéricas; `soporte_animal` queda solo para tasas. El CSV se lee
en su forma original (sin derivado), tolerando el encoding mixto.

## Consecuencias

- Positivas: el caso de uso "impacto de sequía/clima" pasa a tener datos; "año seco" es
  determinable por mm totales.
- **Supersede HANK-ADR-033**: la lluvia deja de ser variable ausente; la temperatura sigue ausente
  y se mantiene la prohibición de atribución causal lluvia→tasa.
- Matiza el alcance "un solo CSV" del MVP: hasta dos datasets fijos por config.
- Deuda: no hay tool de cruce lluvia vs tasa (HANK-TECH-196); el golden set tiene expectativas
  `no_tool` para preguntas de lluvia (HANK-TECH-197).

## Relacionadas

- Supersede: HANK-ADR-033. Relacionada: HANK-ADR-041, HANK-ADR-002.
- HANK-PLAN-002, HANK-TECH-192..197, sesion:20261103-V01_agregar_csv_precipitaciones
