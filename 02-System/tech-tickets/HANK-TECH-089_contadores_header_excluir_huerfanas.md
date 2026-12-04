---
domain: tech
type: tech-ticket
discovered_from: HANK-TECH-076
---

# HANK-TECH-089 — Contadores del header de VALIDACION.md deben excluir huérfanas (o mostrarlas aparte)

## Objetivo

Que los contadores del encabezado de `docs/preguntas/validacion/VALIDACION.md`
(`compute_counters`) sean consistentes con las filas visibles en la tabla de detalle que sigue.

## Contexto

Hallazgo del code-reviewer durante el ciclo de HANK-TECH-076 (no bloqueante). `render_markdown` calcula
los contadores del header sobre TODAS las entradas del registro (incluidas las `huerfana: true`),
pero la tabla de detalle debajo excluye explícitamente las huérfanas. Con el tiempo, a medida que
se acumulen preguntas huérfanas (comportamiento esperado según HANK-ADR-018), el "Total" del header
quedará por encima de las filas visibles en la tabla, lo cual es confuso como artefacto de
auditoría.

## Prioridad

`P3 — Mejora futura`

## Dependencias

- HANK-TECH-076 (el script y el registro tienen que existir; ya está `done`).

## Tareas

- [ ] En `scripts/validacion_preguntas.py`, ajustar `compute_counters` para que calcule los
      contadores solo sobre entradas no huérfanas, **o** agregar un contador explícito
      "Huérfanas: N" junto al resto, de modo que los números del header se expliquen solos frente
      a la tabla.
- [ ] Actualizar/agregar el test correspondiente en `tests/test_validacion_preguntas.py` que
      cubra un registro con al menos una entrada huérfana y verifique la consistencia elegida.

## Criterios de aceptación

- El "Total" (u otros contadores) del header de `VALIDACION.md` no contradice visualmente la
  cantidad de filas de la tabla de detalle, para cualquier combinación de entradas huérfanas y no
  huérfanas.
- `pytest tests/test_validacion_preguntas.py` sigue pasando.

## Fuera de alcance

- Cambiar el criterio de qué entradas se marcan `huerfana: true` en `sync`.

## Tickets relacionados

- discovered_from: HANK-TECH-076 (hallazgo de code review, no bloqueante).
