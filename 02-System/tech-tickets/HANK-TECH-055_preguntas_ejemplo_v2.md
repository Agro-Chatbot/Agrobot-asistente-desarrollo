---
domain: tech
type: tech-ticket
---

# HANK-TECH-055 — Generar `docs/preguntas_ejemplo_v2.md` a partir de preguntas reales

## Objetivo

Producir una segunda versión del doc de preguntas de ejemplo (`docs/preguntas_ejemplo_v2.md`)
basada en las **preguntas reales** recopiladas en HANK-TECH-054, mapeando cada una a las capacidades
actuales del chatbot y marcando su feasibility.

## Contexto

`docs/preguntas/00-preguntas_ejemplo.md` (v1, HANK-TECH-049) contiene preguntas curadas por el equipo, con
feasibility marcada ✅/⏳. Tras HANK-TECH-050/051/052, varias ⏳ ya son respondibles. La v2 parte de
preguntas **reales** (HANK-TECH-054) en lugar de curadas, para reflejar el uso real del producto.

**No refinable todavía:** el contenido concreto (qué preguntas, cómo se agrupan, cuáles son
respondibles) depende de conocer las preguntas reales. Este ticket se refina y pasa a `ready`
cuando HANK-TECH-054 esté `done`.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- HANK-TECH-054 (las preguntas reales son el insumo; sin ellas no hay v2).

## Tareas

- [ ] Tomar el corpus de preguntas reales de HANK-TECH-054.
- [ ] Categorizar y mapear cada pregunta a la tool/flujo que la responde (bar/line/scatter/
  histogram/pie/soporte_animal + filtros/binning), marcando ✅ respondible / ⏳ no respondible.
- [ ] Escribir `docs/preguntas_ejemplo_v2.md` con la misma convención de frontmatter y leyenda
  que v1, más una nota de qué cambió respecto de v1 (curadas → reales).
- [ ] Revisar si conviene actualizar los ejemplos del README / sugerencias de la UI con
  preguntas reales (capturar como tarea o ticket aparte si aplica).

## Criterios de aceptación

- Existe `docs/preguntas_ejemplo_v2.md` derivado de las preguntas reales, con feasibility
  marcada por pregunta.
- Cada pregunta indica con qué tool/flujo se responde (o por qué no se puede aún).

## Fuera de alcance

- Recopilar las preguntas reales (HANK-TECH-054).
- Evaluación de calidad de las respuestas (HANK-TECH-056).
- Implementar nuevas capacidades del chatbot (serían tickets propios).

## Tickets relacionados

- Depende de: HANK-TECH-054.
- Relacionado: HANK-TECH-049 (v1), HANK-TECH-056 (evaluación).
