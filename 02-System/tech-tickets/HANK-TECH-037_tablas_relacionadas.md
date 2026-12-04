---
domain: tech
type: tech-ticket
---

# HANK-TECH-037 — Soporte de tablas relacionadas / integración multi-tabla

## Objetivo

Permitir que el sistema relacione el dataset principal con tablas auxiliares del dominio para
responder preguntas que hoy requieren cruzar información.

## Contexto

Según `docs/00-primeras_aproximaciones.md`, responder preguntas como "cuántos animales soporta un
lote/campaña" o "impacto de la sequía" requiere cruzar varias tablas: demanda de pasto por animal,
tabla de equivalencias ganaderas avaladas internacionalmente (consumo por tipo/estado animal:
vaca preñada, ternero, etc.), y precipitaciones por fecha. El MVP actual opera sobre un único CSV,
así que esto excede el alcance actual y es trabajo de feature futura.

## Prioridad

`P3 — Mejora futura`

## Dependencias

- HANK-TECH-036 (fuente de datos real) — conviene tener las fuentes identificadas antes de cruzarlas.

## Tareas

- [ ] Modelar las tablas auxiliares (demanda de pasto por animal, equivalencias ganaderas,
  precipitaciones por fecha) y sus claves de cruce.
- [ ] Diseñar cómo se cargan y relacionan (múltiples DataFrames) sin romper el flujo de graficado
  actual.
- [ ] Exponer los cruces a las tools/al agente de forma validada.

## Criterios de aceptación

- El sistema puede responder al menos una pregunta que requiera cruzar el dataset principal con una
  tabla auxiliar (ej. raciones animales que soporta un lote).

## Fuera de alcance

- Variables financieras y planificación forrajera a 12 meses (fuera del alcance del proyecto).

## Tickets relacionados

- Deriva de `docs/00-primeras_aproximaciones.md`.
- Depende de HANK-TECH-036. Relacionado: HANK-TECH-038 (cálculos), HANK-TECH-032 (propuesta).
