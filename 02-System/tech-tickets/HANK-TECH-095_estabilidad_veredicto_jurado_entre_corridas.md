---
domain: tech
type: tech-ticket
discovered_from: HANK-TECH-080
---

# HANK-TECH-095 — Evaluar la estabilidad del veredicto del jurado entre corridas repetidas

## Objetivo

Evaluar si el veredicto del jurado (HANK-ADR-017) es reproducible al revotar las mismas respuestas
sin cambios, y decidir si la variabilidad observada requiere un ajuste (temperatura, prompt,
número de repeticiones) o si es un límite aceptado del mecanismo.

## Contexto

Comparando el estado de `validacion.json` previo a la corrida de HANK-TECH-080 (ya commiteado en
HEAD, 9 preguntas con voto) contra el resultado final de esa misma corrida, dos preguntas
cambiaron de categoría de veredicto solo por re-ejecutarse: `00-preguntas_ejemplo:11` pasó de
`sin_consenso` a `aprueba_con_reservas`, y `:15` de `sin_consenso` a `aprueba_con_reservas`.

Evidencia verificada en los artefactos crudos de `history/jurado/`: existen boletas con
`session_id` y costos distintos para las mismas preguntas en timestamps distintos del mismo día
(`20260910-150813`, `20260910-151249`, `20260910-153521`), confirmando que hubo múltiples
corridas independientes sobre las mismas respuestas, no una sola ejecución idempotente.

HANK-ADR-017 anticipa este modo de falla (jurados convergiendo o con criterio inestable) como algo a
vigilar en la primera corrida real; esta es la evidencia concreta de que el veredicto no es
estable entre corridas, lo cual afecta la confiabilidad de la línea de base como referencia fija
para comparar futuros fixes (HANK-TECH-074, HANK-TECH-085).

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- HANK-TECH-080 (la corrida donde se observó la variabilidad).

## Tareas

- [ ] Confirmar el alcance real de la variabilidad: revotar un subconjunto de preguntas ya
      votadas (sin cambios en respuestas ni prompts) N veces y medir cuántas cambian de
      categoría de veredicto.
- [ ] Distinguir si la variabilidad viene de un solo jurado (p. ej. el de mayor tasa de error,
      ver HANK-TECH-093) o está distribuida entre los tres.
- [ ] Evaluar palancas concretas: fijar/bajar la temperatura del modelo en la invocación de cada
      jurado, ajustar el prompt para reducir ambigüedad, o definir un criterio de desempate/
      repetición (p. ej. votar cada jurado más de una vez y tomar la moda) si la variabilidad es
      alta.
- [ ] Documentar el hallazgo y la decisión tomada (ajuste aplicado, o aceptación explícita del
      nivel de variabilidad como límite conocido del mecanismo) — como ADR si cambia el diseño
      del jurado.

## Criterios de aceptación

- Reportada la tasa de cambio de veredicto entre corridas repetidas sobre un subconjunto de
  preguntas sin cambios de insumo.
- Se documenta una decisión explícita: ajuste aplicado, o aceptación razonada de la
  variabilidad observada.

## Fuera de alcance

- Revotar la línea de base completa de HANK-TECH-080.
- Cambiar el criterio de evaluación de fondo de los tres jurados (solo su estabilidad/
  determinismo).

## Tickets relacionados

- discovered_from: HANK-TECH-080 (hallazgo de code review sobre la corrida de línea de base; no
  bloqueante para HANK-TECH-080 en sí, pero afecta la confiabilidad de la referencia que usarán
  HANK-TECH-074 y HANK-TECH-085).
- Relacionado: HANK-TECH-093 (tasa de error de boleta de `code-reviewer`, posible factor de la
  variabilidad), HANK-TECH-079 (orquestador), HANK-TECH-085 (jurado sobre la ronda 2, se beneficia de un
  veredicto más estable).
- Decisiones: HANK-ADR-017 (anticipa este modo de falla).
