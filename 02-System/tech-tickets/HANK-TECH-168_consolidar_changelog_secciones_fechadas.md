---
domain: tech
type: tech-ticket
discovered_from: 20260914-V01_workflow_auditoria_y_chatbot_template
---

# HANK-TECH-168 — Consolidar `## [Sin publicar]` del CHANGELOG en secciones fechadas

> Actualizado 2026-10-01 (re-sanity post-KIT-045, sesión `molde-personal:20261001-V05_sanity_proyectos_renombrados`): sube a P1 y suma fusionar categorías duplicadas. Ver "Actualización 2026-10-01" al final.

## Objetivo

Agrupar las ~145 entradas acumuladas bajo `## [Sin publicar]` en secciones fechadas
(`## YYYY-MM-DD`) siguiendo `.claude/rules/changelog-rule.md`, sin perder ninguna línea ni sus ids
de ticket.

## Contexto

`changelog-rule.md`: "Accumulate ongoing work under `## [Sin publicar]`; when a set of changes is
consolidated, promote it to a dated heading `## YYYY-MM-DD`". La sección creció sin promoverse nunca
y hoy mezcla trabajo de varias semanas (visual, jurado, workflow de auditoría, template,
refinamiento).

## Prioridad

`P1 — Necesario para MVP` (antes P2; elevado por el re-sanity del 2026-10-01, ver abajo)

## Dependencias

Ninguna formal. Correr **después** de la última ola del batch.

## Tareas

1. Agrupar las entradas por hito/fecha usando el id de ticket y el registro `02-System/tickets.json`
   (que tiene la fecha de cada cambio de estado en el historial de git).
2. Promover a secciones `## YYYY-MM-DD` conservando las categorías `Added`/`Changed`/`Fixed`.
3. Dejar `## [Sin publicar]` vacío o con lo que quede realmente sin consolidar.
4. Fusionar las categorías duplicadas: un solo `### Added` / `### Changed` / `### Fixed` por sección (hoy `[Sin publicar]` repite cada una varias veces).

## Criterios de aceptación

- El número total de viñetas antes y después es el mismo (`grep -c "^- " CHANGELOG.md`).
- Ningún id de ticket presente antes desaparece (diff de los ids extraídos con `grep -o "TECH-[0-9]*"`).
- Ninguna sección tiene dos encabezados `###` de la misma categoría.

## Fuera de alcance

- Reescribir el texto de las entradas.

## Tickets relacionados

- Relacionado: `.claude/rules/changelog-rule.md`.
- `discovered_from` (actualización): sesión `molde-personal:20261001-V05_sanity_proyectos_renombrados`.

## Actualización 2026-10-01

Re-sanity post-KIT-045 del 2026-10-01 20:53 (`monitoring/sanity/sanity.json`,
`history/sanity/sanity_20261001-205201.json`), check `changelog_docs`, propuesta P1: "Promover
CHANGELOG de septiembre a secciones fechadas y fusionar categorías duplicadas — toda la historia vive
en un único `[Sin publicar]` de ~700 líneas con Added/Changed/Fixed repetidos" (al capturar: 11
encabezados `###` dentro de `[Sin publicar]`, ninguna sección fechada). Se integró acá en vez de
crear un ticket duplicado.

Desde KIT-045 (`COORD-TECH-138`) las entradas recientes en `[Sin publicar]` no son drift:
promover solo lo de septiembre ya consolidado; lo del día puede quedar en `[Sin publicar]`.

**No ejecutar hasta que el usuario lo ordene** (igual que HANK-TECH-180): el proyecto tiene
`GITHUB_ENABLED=true` y la branch actual es `ticket/HANK-TECH-177`, con cambios sin commitear. Reestructurar
`CHANGELOG.md` ahí mezclaría el diff con ese trabajo pendiente.
