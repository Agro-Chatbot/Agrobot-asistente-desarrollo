---
domain: tech
type: tech-ticket
---

# HANK-TECH-074 — Regenerar respuestas y revotar el jurado

## Objetivo

Regenerar `docs/preguntas/00-preguntas_respondidas.md` con los fixes aplicados, volver a correr el
jurado y comparar los veredictos contra la línea de base de HANK-TECH-080.

## Contexto

Las respuestas publicadas se generaron con el código que tenía los bugs. Después de HANK-TECH-070..073
hay que volver a producirlas — y sobre todo, volver a votarlas: el antes/después de los veredictos
es la evidencia de que los fixes sirvieron, no la afirmación de que deberían servir.

**Estado `pending` a propósito**: ver HANK-TECH-070.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- HANK-TECH-070, HANK-TECH-071, HANK-TECH-072, HANK-TECH-073 (los cuatro fixes).
- HANK-TECH-080 (la línea de base contra la que comparar).

## Tareas

- [ ] Correr `.venv/bin/python scripts/demo_preguntas.py` y regenerar
      `docs/preguntas/00-preguntas_respondidas.md`. Consume API real.
- [ ] Verificar los tres números que el EDA dejó como contraste: la pregunta 20 debería reportar
      ~47,5% para Campo natural en lugar de 72,5%; la 7 debería devolver un promedio o un error
      legible en lugar de una suma sin sentido.
- [ ] Correr `python3 scripts/validacion_preguntas.py sync` — la prueba real de que los campos
      curados sobreviven a una regeneración completa de respuestas.
- [ ] Correr `./run-jurado.sh --todas` y comparar los veredictos contra la línea de base.
- [ ] Reportar el antes/después: qué preguntas pasaron de `rechaza` a `aprueba`, cuáles no
      cambiaron y por qué.
- [ ] Si alguna pregunta de `00-preguntas_ejemplo.md` sigue sin sostenerse, capturarla como
      ticket; no reescribir el archivo de preguntas acá.

## Criterios de aceptación

- `00-preguntas_respondidas.md` regenerado, con la pregunta 20 en ~47,5%.
- El registro conserva los votos de la línea de base además de los nuevos (o los archiva de forma
  que la comparación sea posible).
- El informe de antes/después nombra preguntas concretas, no porcentajes agregados.

## Fuera de alcance

- Implementar los fixes (HANK-TECH-070..073).
- Cambiar los prompts de los jurados: si cambian, la comparación deja de ser válida.

## Tickets relacionados

- Depende de: HANK-TECH-070, HANK-TECH-071, HANK-TECH-072, HANK-TECH-073, HANK-TECH-080. Padre: HANK-TECH-069.
