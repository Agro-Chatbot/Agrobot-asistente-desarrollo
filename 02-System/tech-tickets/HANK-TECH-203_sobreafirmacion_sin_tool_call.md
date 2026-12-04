---
domain: tech
type: tech-ticket
---

# HANK-TECH-203 — La explicación afirma datos que no salieron de ninguna tool call (P09, P39)

## Objetivo

Que la explicación del agente solo afirme cifras que estén en el summary de la tool call ejecutada, y declare lo que no pudo calcular.

## Contexto

En la ronda 03 (corrida simulada `20261103-204736`), P09 y P39 hicieron una sola tool call sobre `precipitaciones`, pero el texto afirmó resultados sobre `tasas` ("Pastura de agropiro más resiliente", "ambos gráficos") que no se graficaron; la auditoría las rechaza (M037, M083). Puede ser un artefacto de la simulación con `claude -p` (multi-turno serializado, HANK-ADR-043) o un comportamiento del agente real. `agent._explain` pide "explicá qué muestra el gráfico" con el summary.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

Ninguna

## Tareas

- [ ] Reproducir: revisar el fragmento crudo de P09/P39 y, si hay crédito, correr P09 con `run_pregunta.py --ronda 03` (API real) para distinguir simulación vs agente.
- [ ] Si es del agente: guarda en el prompt de `_explain` (solo cifras del summary; lo no calculado se declara).
- [ ] Entrada en CHANGELOG.md → [Sin publicar] → ### Fixed

## Criterios de aceptación

A definir en el refinamiento.

## Fuera de alcance

Tool de cruce (HANK-TECH-196).

## Tickets relacionados

- discovered_from: HANK-TECH-201 (sesion:20261103-V01_agregar_csv_precipitaciones)
- Evidencia: `docs/preguntas/03-preguntas/03-preregistro.md` → hallazgos 2026-11-03; `03-comparacion_vs_02.md`
- ADR: HANK-ADR-044, HANK-ADR-043
