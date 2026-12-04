---
domain: tech
type: decision
---

# HANK-ADR-042 — Ronda 3: solo literal, una corrida reutilizada por la auditoría, gráficos re-renderizados

## Estado

`Aceptada` (el estado vive en `02-System/decisions.json`).

## Fecha

2026-10-27

## Contexto

La ronda 3 (`docs/preguntas/02-preguntas/`, 40 preguntas) debe responderse con el agente real, una
corrida aislada por pregunta, guardarse como en `01-preguntas/`, entregarse además en un `.docx` con
gráficos y auditarse con `auditor-respuestas`. Hasta ahora las respuestas de ronda 2
(`run_pregunta.py`) y las de la auditoría (`run_modelo.py`) eran corridas separadas.

## Opciones consideradas

### Opción A — Una corrida (`run_pregunta.py --ronda 02`) + import al formato del golden set

- Pros: la auditoría juzga exactamente las respuestas publicadas; la mitad de llamadas a la API.
- Contras: un script de import nuevo.

### Opción B — Dos corridas (ronda + `run-auditoria.sh --correr`)

- Pros: sin código nuevo.
- Contras: doble costo; el auditor mira respuestas distintas a las de `02-respuestas.md`.

## Decisión

Opción A, solo variante `literal` (el dataset nuevo ya tiene los campos reales, HANK-ADR-041,
supera la razón de HANK-ADR-019 para esta ronda). Los PNG se obtienen re-ejecutando la tool call
registrada (`run_tool`, determinista) en vez de modificar `answer_trace`. El `.docx` se arma con
`pandoc`. P01..P24 reusan en el golden set el `M` de ronda 2 literal (mismo texto) para comparar
corridas.

## Consecuencias

- Positivas: costo acotado (~40 respuestas + ~40 auditorías); trazabilidad respuesta↔auditoría 1:1.
- Deuda: sin variante normalizada no se separa "fecha ambigua" de "capacidad" en esta ronda.
- Re-renderizar asume tools deterministas sobre el mismo CSV.

## Relacionadas

- Relacionada con: HANK-ADR-019, HANK-ADR-020, HANK-ADR-023, HANK-ADR-024, HANK-ADR-025, HANK-ADR-041
- HANK-PLAN-001, HANK-TECH-183..187
