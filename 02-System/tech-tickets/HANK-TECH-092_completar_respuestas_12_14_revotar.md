---
domain: tech
type: tech-ticket
discovered_from: HANK-TECH-080
---

# HANK-TECH-092 — Completar respuestas faltantes de las preguntas 12 y 14 y revotarlas

## Objetivo

Generar contenido real de respuesta para `00-preguntas_ejemplo:12` y `:14`, sincronizar el
registro y revotarlas con el jurado, para que queden dentro de la línea de base de HANK-TECH-080.

## Contexto

Durante HANK-TECH-080 se detectó que `00-preguntas_ejemplo:12` y `:14` están marcadas
`respondida: true` en `validacion.json` y `✅` ("respondible hoy") en
`docs/preguntas/00-preguntas_ejemplo.md`, pero `docs/preguntas/00-preguntas_respondidas.md` no
tiene contenido real de respuesta para ellas (`archivo_respuesta: null`, `tool_call: null` en el
registro, verificado). Por eso `run-jurado.sh` no pudo votarlas y quedaron fuera de la corrida de
línea de base (20 preguntas votadas de las 22 marcadas como respondibles/respondidas).

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- HANK-TECH-080 (la línea de base ya corrió sin estas dos preguntas; este ticket la completa).

## Tareas

- [ ] Confirmar por qué `00-preguntas_ejemplo:12` y `:14` quedaron sin `archivo_respuesta` /
      `tool_call` pese a estar marcadas `respondida: true` — revisar si es un problema puntual de
      esas dos preguntas o un caso general no cubierto por `scripts/demo_preguntas.py` /
      `build_respuestas.py`.
- [ ] Generar las respuestas reales para esas dos preguntas (con `scripts/demo_preguntas.py` u
      otro mecanismo existente del proyecto) y agregarlas a
      `docs/preguntas/00-preguntas_respondidas.md`.
- [ ] Correr `python3 scripts/validacion_preguntas.py sync` para que el registro tome
      `archivo_respuesta` / `tool_call` de las dos preguntas.
- [ ] Revotar con `./run-jurado.sh --pregunta 00-preguntas_ejemplo:12` y
      `./run-jurado.sh --pregunta 00-preguntas_ejemplo:14`.
- [ ] Regenerar `VALIDACION.md` y verificar que las 22 preguntas respondidas del set `00-` tengan
      veredicto.

## Criterios de aceptación

- `00-preguntas_ejemplo:12` y `:14` tienen `archivo_respuesta` y `tool_call` no nulos en
  `validacion.json`.
- Ambas tienen tres votos y `veredicto_final`.
- `VALIDACION.md` regenerado refleja la cobertura completa.

## Fuera de alcance

- Revisar el resto de las preguntas de la línea de base ya votadas en HANK-TECH-080.
- Cambiar los prompts de los jurados.

## Tickets relacionados

- discovered_from: HANK-TECH-080 (hallazgo de cobertura incompleta detectado al correr la primera
  votación; no bloqueante para HANK-TECH-080 en sí, completa su línea de base).
- Relacionado: HANK-TECH-077 (sembrado de errores del EDA sobre el mismo set), HANK-TECH-083 (runner de
  respuestas).
