---
domain: tech
type: tech-ticket
---

# HANK-TECH-196 — Tool de cruce lluvia vs tasa de crecimiento

## Objetivo

Responder "¿cómo impactó la lluvia/sequía en el crecimiento del pasto?" con un gráfico que ponga mm de lluvia y tasa de crecimiento del mismo campo y período en un mismo eje temporal.

## Contexto

Detectado en HANK-PLAN-002 (sesion:20261103-V01_agregar_csv_precipitaciones): con HANK-ADR-044 los dos datasets conviven pero ninguna tool los cruza, y una tool call opera sobre un solo dataset. Es el caso de uso "impacto de sequía/clima" de `CLAUDE.md`. Requiere decidir granularidad (péntada/mes), agregación de tasa (media por campo) y lluvia (suma), y cómo presentar sin atribuir causalidad.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- HANK-TECH-195

## Tareas

- [ ] Definir con el usuario granularidad, agregaciones y forma del gráfico (doble eje vs dos paneles).
- [ ] Entrada en CHANGELOG.md → [Sin publicar] → ### Added

## Criterios de aceptación

A definir en el refinamiento.

## Fuera de alcance

Modelos causales o de correlación avanzada.

## Tickets relacionados

- Plan: `02-System/plans/HANK-PLAN-002_dataset_precipitaciones.md` (origen: sesion:20261103-V01_agregar_csv_precipitaciones)
- ADR: HANK-ADR-044 (supersede HANK-ADR-033)
- discovered_from: HANK-PLAN-002
