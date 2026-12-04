---
domain: tech
type: tech-ticket
---

# HANK-TECH-202 — Lluvia agregada con `mean` presentada como total anual (P17)

## Objetivo

Que el agente no use `agg="mean"` sobre `Precipitación mm` cuando la pregunta pide un acumulado (anual, mensual, del período), o que si lo usa no lo presente como total.

## Contexto

En la ronda 03 (corrida simulada `20261103-204736`), P17 ("En un año con más de 800 mm acumulados...") llamó `bar_chart(dataset="precipitaciones", x="Anio", y="Precipitación mm", agg="mean")`, que da el promedio por péntada (~13 mm), y el texto afirmó "~802 mm por campo" por año. `prompt/clima.py` ya pide `agg="sum"` para "cuánto llovió". Hay que definir si alcanza con reforzar el prompt o si conviene una guarda en `registry.run_tool` (p.ej. avisar en el summary que `mean` sobre `precipitaciones` es por péntada).

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

Ninguna

## Tareas

- [ ] Decidir prompt vs guarda en el summary de la tool.
- [ ] Implementar y testear.
- [ ] Re-simular P17 de la ronda 03.
- [ ] Entrada en CHANGELOG.md → [Sin publicar] → ### Fixed

## Criterios de aceptación

A definir en el refinamiento.

## Fuera de alcance

Tool de cruce (HANK-TECH-196).

## Tickets relacionados

- discovered_from: HANK-TECH-201 (sesion:20261103-V01_agregar_csv_precipitaciones)
- Evidencia: `docs/preguntas/03-preguntas/03-preregistro.md` → hallazgos 2026-11-03; `03-comparacion_vs_02.md`
- ADR: HANK-ADR-044, HANK-ADR-043
