---
domain: tech
type: tech-ticket
---

# HANK-TECH-087 — Actualizar las referencias a los docs de preguntas movidos

## Objetivo

Reparar los enlaces que quedaron colgados al mover los documentos de preguntas a
`docs/preguntas/`, para que la documentación viva apunte a archivos que existen.

## Contexto

`docs/preguntas_ejemplo.md` y `docs/preguntas_respondidas.md` pasaron a
`docs/preguntas/00-preguntas_ejemplo.md` y `docs/preguntas/00-preguntas_respondidas.md`. Las
rutas viejas siguen citadas en 17 archivos.

El único enlace que además **rompe funcionalmente** es el default de `--output` de
el script de demo (que regeneraría el archivo en la ruta vieja); ese lo corrige
HANK-TECH-083 al refactorizar el script. Acá queda la prosa.

Se actualiza solo la **documentación viva** (README, EDA, el propio doc de preguntas y los
tickets todavía abiertos). El histórico —`CHANGELOG.md`, `02-System/tickets.json` y los tickets
ya `done`— no se toca: describen lo que pasó cuando el archivo se llamaba así, y reescribirlos
falsearía el registro.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- Ninguna.

## Tareas

- [ ] `README.md:59` — actualizar el enlace a `docs/preguntas/00-preguntas_ejemplo.md`.
- [ ] `docs/eda/eda_tapalqueii.md` — las 11 referencias a ambas rutas.
- [ ] `docs/preguntas/00-preguntas_ejemplo.md:10` — la referencia cruzada al doc de respuestas.
- [ ] Los tickets abiertos que las citan: HANK-TECH-054, HANK-TECH-055, HANK-TECH-057, HANK-TECH-058, HANK-TECH-064,
      HANK-TECH-069. En HANK-TECH-054, agregar además el puntero al archivo que lo satisface
      (`docs/preguntas/01-preguntas/01-preguntas.md`): HANK-TECH-081 lo cierra en el registro pero
      deliberadamente no toca su cuerpo, para no pisarse con este ticket en la misma ola.
- [ ] Delimitar el alcance de HANK-TECH-056: la corrida de las preguntas la hace HANK-TECH-084, así que
      HANK-TECH-056 consume `01-respuestas.md` en vez de volver a correrlas.
- [ ] Entrada en `CHANGELOG.md` bajo `## [Sin publicar]`.

## Criterios de aceptación

- `grep -rn "docs/preguntas_ejemplo.md\|docs/preguntas_respondidas.md"` no devuelve resultados
  en `README.md`, `docs/eda/`, `docs/preguntas/` ni en los seis tickets abiertos listados.
- CHANGELOG, `tickets.json` y los tickets `done` quedan sin modificar.
- Todo enlace actualizado apunta a un archivo que existe.

## Validación esperada

```bash
grep -rn "docs/preguntas_ejemplo.md\|docs/preguntas_respondidas.md" README.md docs/eda docs/preguntas \
  02-System/tech-tickets/HANK-TECH-05{4,5,7,8}*.md 02-System/tech-tickets/HANK-TECH-06{4,9}*.md
```

## Fuera de alcance

- El default de `--output` del script de demo, que apunta a la ruta vieja (lo corrige HANK-TECH-083, que es quien toca ese archivo).
- Reescribir el histórico (CHANGELOG, tickets `done`, registro de tickets).

## Tickets relacionados

- Relacionado: HANK-TECH-083, HANK-TECH-056.
