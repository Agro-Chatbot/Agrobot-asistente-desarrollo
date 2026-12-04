---
domain: tech
type: tech-ticket
---

# HANK-TECH-054 — Conseguir preguntas reales de usuarios del dominio

## Objetivo

Recopilar un conjunto de preguntas reales, formuladas por usuarios del dominio
(productor/asesor rural), sobre los datos forrajeros de Tapalque II. Sirven de insumo para la
v2 de las preguntas de ejemplo (HANK-TECH-055) y para la evaluación de calidad (HANK-TECH-056).

## Contexto

Las 20 preguntas actuales (`docs/preguntas/00-preguntas_ejemplo.md`, HANK-TECH-049) fueron **curadas
por el equipo**, no provienen de usuarios reales. Para validar que el chatbot responde lo que la
gente realmente pregunta —y para la evaluación del TP— se necesita un corpus de preguntas reales
en lenguaje natural, con su origen.

**Bloqueado:** es una tarea de relevamiento humano, no de código. Depende de que el usuario
(Lisandro) consiga las preguntas de usuarios reales del dominio. No puede ejecutarse en el loop
de agentes hasta contar con ese insumo.

**Satisfecho por:** `docs/preguntas/01-preguntas/01-preguntas.md` (HANK-TECH-081), con las preguntas
reales recopiladas y su procedencia.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- Ninguna técnica. Bloqueado por un insumo externo (recopilación humana).

## Tareas

- [ ] Definir el canal de recopilación (entrevista, formulario, conversación con el
  productor/asesor).
- [ ] Recopilar un conjunto de preguntas reales en lenguaje natural (objetivo orientativo:
  ≥15), tal como las formularían los usuarios.
- [ ] Registrarlas en un archivo del repo (p. ej. `docs/preguntas_reales.md`) con su origen
  (quién/rol) y, si es posible, la intención detrás de cada una.

## Criterios de aceptación

- Existe un archivo versionado con las preguntas reales recopiladas y su procedencia.
- El conjunto es suficiente para alimentar HANK-TECH-055 (v2) y HANK-TECH-056 (evaluación).

## Fuera de alcance

- Generar `docs/preguntas_ejemplo_v2.md` (HANK-TECH-055).
- Evaluar las respuestas del chatbot (HANK-TECH-056).

## Tickets relacionados

- Bloquea: HANK-TECH-055 (v2 de preguntas), HANK-TECH-056 (evaluación).
- Relacionado: HANK-TECH-049 (preguntas curadas v1).
