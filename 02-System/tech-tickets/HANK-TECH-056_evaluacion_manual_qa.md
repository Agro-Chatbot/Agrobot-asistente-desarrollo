---
domain: tech
type: tech-ticket
---

# HANK-TECH-056 — Evaluación manual de las preguntas/respuestas corridas

## Objetivo

Definir una rúbrica y aplicar una **evaluación manual** de los pares pregunta →
(gráfico + explicación) que produce el chatbot, para medir la calidad de las respuestas
ejecutadas.

## Contexto

Hoy no hay ninguna medición de la calidad de las respuestas del chatbot: sabemos que las tools
no fallan (tests), pero no si Claude **elige la tool correcta**, con **parámetros correctos** y
da una **explicación fiel** a los datos. Se quiere una evaluación manual de los pares Q&A que se
corrieron.

**No refinable todavía:** falta definir la rúbrica y el conjunto a evaluar. Se refina a `ready`
cuando estén definidos esos criterios (idealmente después de tener preguntas reales, HANK-TECH-054,
y/o la v2, HANK-TECH-055, aunque también puede evaluar las corridas actuales).

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- Blanda: se beneficia de HANK-TECH-054 (preguntas reales) y HANK-TECH-055 (v2), pero puede evaluar
  también las corridas actuales del set curado. Sin dependencia dura.
- HANK-TECH-084 ya corre las 24 preguntas reales y deja el resultado en
  `docs/preguntas/01-preguntas/01-respuestas.md`: este ticket consume ese archivo en vez de
  volver a correrlas.

## Tareas

- [ ] Definir la rúbrica de evaluación manual. Dimensiones sugeridas: (a) elección de tool
  adecuada, (b) parámetros correctos (columnas/agg/filtros), (c) correctitud del gráfico
  respecto a la pregunta, (d) fidelidad y utilidad de la explicación para un usuario no técnico.
- [ ] Definir la escala (p. ej. correcto / parcial / incorrecto por dimensión) y el conjunto a
  evaluar (qué preguntas y con qué dataset).
- [ ] Tomar las respuestas ya corridas en `docs/preguntas/01-preguntas/01-respuestas.md`
  (HANK-TECH-084) en vez de volver a correr las preguntas contra el chatbot.
- [ ] Completar la evaluación manual y consolidar resultados en un doc (p. ej.
  `docs/evaluacion_qa.md`) con hallazgos y preguntas fallidas.

## Criterios de aceptación

- Existe una rúbrica documentada y una evaluación manual aplicada a un conjunto definido de
  pares Q&A.
- El resultado identifica qué preguntas responde bien y cuáles no, con evidencia.

## Fuera de alcance

- Evaluación automática / LLM-as-judge (sería un ticket propio si se decide).
- Recopilar preguntas reales (HANK-TECH-054) o generar la v2 (HANK-TECH-055).
- Implementar correcciones a los fallos que surjan (se capturan como tickets nuevos).

## Tickets relacionados

- Relacionado: HANK-TECH-049 (preguntas), HANK-TECH-054 (reales), HANK-TECH-055 (v2).
- Alimentado por: HANK-TECH-084 (corrida de la ronda 2, insumo `01-respuestas.md`).
