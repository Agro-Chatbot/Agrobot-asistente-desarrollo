---
domain: tech
type: tech-ticket
discovered_from: HANK-TECH-080
---

# HANK-TECH-093 — Investigar y reducir la tasa de error de boleta del jurado `code-reviewer`

## Objetivo

Investigar por qué el agente `code-reviewer`, actuando como jurado (HANK-ADR-017), devuelve una
boleta JSON no parseable con mucha más frecuencia que los otros dos jurados, y endurecer el
prompt o el parseo para reducir esa tasa de error.

## Contexto

En la votación de línea de base de HANK-TECH-080, sobre 14 invocaciones registradas del jurado
`code-reviewer`, 5 (≈36%) devolvieron un voto `error` (boleta no parseable), frente a 1/14 en
`data-analyst` (pregunta `:06`) y 0/14 en `evaluador-dominio` (verificado contra
`docs/preguntas/validacion/validacion.json`, campo `votos`) — `code-reviewer` concentra la
mayoría de los errores de boleta, pero no es el único jurado que falló.

`run-jurado.sh` ya contempla el caso ("Un jurado que devuelve una boleta ilegible queda
registrado como voto `error` y la corrida sigue", HANK-TECH-079) — el mecanismo no se rompe, pero una
tasa de error tan asimétrica entre los tres criterios reduce la confiabilidad del voto de
`code-reviewer` en el esquema de mayoría 2-de-3 (HANK-ADR-017), y hace que varios `sin_consenso` de la
línea de base reflejen en realidad una boleta faltante, no un desacuerdo real entre las tres
dimensiones evaluadas.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

Ninguna (puede arrancar revisando el prompt actual del agente `code-reviewer` como jurado y los
artefactos crudos en `history/jurado/`).

## Tareas

- [ ] Listar las invocaciones concretas que fallaron (preguntas y `session_id`/timestamp en
      `history/jurado/`) y leer la salida cruda de cada una para identificar el patrón de fallo
      (formato inesperado, texto antes/después del JSON, campos faltantes, etc.).
- [ ] Comparar el prompt/instrucciones que recibe `code-reviewer` como jurado (HANK-ADR-017,
      `run-jurado.sh`) contra los de `data-analyst` y `evaluador-dominio`, para identificar qué
      hace distinto al formato de salida esperado.
- [ ] Proponer y aplicar un ajuste — al prompt, al formato de salida solicitado, o al parseo en
      `run-jurado.sh`/`scripts/validacion_preguntas.py` — que reduzca la tasa de error sin
      cambiar el criterio de evaluación del jurado.
- [ ] Revotar una muestra (o el total) para verificar que la tasa de error bajó.

## Criterios de aceptación

- Documentado el patrón de fallo encontrado en las boletas no parseables de `code-reviewer`.
- Aplicado un ajuste concreto (prompt o parseo).
- La tasa de error de `code-reviewer` en una revotación de verificación es sensiblemente menor
  que el 36% observado en la línea de base.

## Fuera de alcance

- Cambiar el criterio de evaluación (la dimensión que juzga `code-reviewer` como jurado, ver
  HANK-ADR-017).
- Revotar la línea de base completa de HANK-TECH-080 (alcance de HANK-TECH-074/HANK-TECH-085 si corresponde).

## Tickets relacionados

- discovered_from: HANK-TECH-080 (hallazgo de code review sobre la corrida de línea de base; no
  bloqueante para HANK-TECH-080 en sí).
- Relacionado: HANK-TECH-078 (agente `evaluador-dominio` + registro de los tres jurados), HANK-TECH-079
  (orquestador `run-jurado.sh`, ya maneja el voto `error` como caso previsto pero no investiga su
  causa), HANK-TECH-085 (jurado sobre la ronda 2 — se beneficia de una tasa de error menor).
- Decisiones: HANK-ADR-017.
