---
domain: tech
type: tech-ticket
---

# HANK-TECH-040 — Evaluación: batería de preguntas + juez (experto o LLM)

## Objetivo

Definir y aplicar un esquema de evaluación del sistema: correr una batería de preguntas objetivo
contra la solución y evaluar la calidad de las respuestas con un juez (experto del rubro o agente
LLM), contra un baseline simple.

## Contexto

`docs/00-primeras_aproximaciones.md` (punto 3) propone: "una vez construida la solución, agarrar
las preguntas y tirárselas; evaluar las respuestas con una persona que tenga criterio del rubro, o
crear un agente que evalúe". Esto materializa la **hipótesis medible** que exige el TP: una métrica
cuantitativa sobre un conjunto de evaluación con partición fija, comparada contra una alternativa
más simple (baseline).

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- HANK-TECH-039 (batería de preguntas / FAQ como insumo de evaluación).

## Tareas

- [ ] Definir la batería de preguntas de evaluación (partición dev/test fija) a partir de las FAQ.
- [ ] Definir la métrica y el baseline contra el que se compara (ej. prompt zero-shot o proceso
  manual).
- [ ] Implementar el juez: rúbrica para un evaluador humano y/o un agente LLM-juez calibrado.
- [ ] Reportar resultados sobre test de forma reproducible.

## Criterios de aceptación

- Existe una batería de preguntas con partición fija y una métrica definida.
- Se puede correr la evaluación y obtener un resultado comparable contra el baseline.

## Fuera de alcance

- Optimización sistemática de prompts contra la métrica (sería otro ticket/área de profundización).

## Tickets relacionados

- Deriva de `docs/00-primeras_aproximaciones.md` y del requisito de hipótesis medible del TP.
- Depende de HANK-TECH-039. Relacionado: HANK-TECH-032 (propuesta).
