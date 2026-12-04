---
domain: tech
type: tech-ticket
discovered_from: HANK-TECH-080
---

# HANK-TECH-094 — Precisar `errores_detectados` contra el `tool_call` real de cada pregunta

## Objetivo

Evaluar si el sembrado de `errores_detectados` hecho en HANK-TECH-077 debería filtrarse/precisarse
contra el `tool_call` real de cada pregunta, en lugar de adjuntarse a nivel de
categoría/hallazgo.

## Contexto

HANK-TECH-077 transcribe el mapeo de la sección 8 del informe del EDA (hallazgo → preguntas
afectadas) directamente al registro, por diseño ("transcribe ese mapeo al registro, sin
reinterpretarlo"). Eso es correcto para su alcance, pero produce entradas que no siempre aplican
literalmente a la respuesta puntual: por ejemplo, las preguntas `:06`, `:08`, `:09`, `:11` cargan
la etiqueta `invalida` del hallazgo 3 ("sum sobre tasa diaria no es acumulado"), pero sus
`tool_call` reales usan `agg="mean"`, no `sum` — el bug del hallazgo 3 no aplica literalmente a
esas respuestas puntuales aunque la pregunta pertenezca a la categoría afectada.

Esto genera comparaciones ambiguas entre `errores_detectados` (a nivel categoría) y los
veredictos reales del jurado (a nivel de respuesta concreta), detectado durante la revisión de
HANK-TECH-080.

## Prioridad

`P3 — Mejora futura`

## Dependencias

- HANK-TECH-077 (el sembrado que este ticket revisaría).
- HANK-TECH-080 (la corrida cuyos veredictos evidenciaron la ambigüedad).

## Tareas

- [ ] Revisar, pregunta por pregunta, si el `tool_call` real sostiene la etiqueta de
      `errores_detectados` heredada de HANK-TECH-077 (empezando por `:06`, `:08`, `:09`, `:11` contra
      el hallazgo 3).
- [ ] Decidir el criterio: mantener el mapeo a nivel categoría (documentando la limitación) o
      precisarlo a nivel de `tool_call` (agregando o quitando entradas según corresponda).
- [ ] Si se decide precisar, aplicar el ajuste vía `scripts/validacion_preguntas.py` y verificar
      que sobrevive a un `sync` posterior.
- [ ] Documentar la decisión (y por qué) en el propio registro o en un ADR si cambia el criterio
      de sembrado para corridas futuras.

## Criterios de aceptación

- Cada entrada de `errores_detectados` para las preguntas revisadas está justificada contra el
  `tool_call` real, o el registro documenta explícitamente que el campo opera a nivel de
  categoría y no de instancia.
- Un `sync` posterior no revierte el ajuste.

## Fuera de alcance

- Corregir los bugs del EDA en sí (HANK-TECH-070..074).
- Rehacer el mapeo completo de HANK-TECH-077 desde cero.

## Tickets relacionados

- discovered_from: HANK-TECH-080 (hallazgo menor de code review; no bloqueante).
- Relacionado: HANK-TECH-077 (origen del sembrado), HANK-TECH-068 (informe del EDA, fuente del mapeo).
