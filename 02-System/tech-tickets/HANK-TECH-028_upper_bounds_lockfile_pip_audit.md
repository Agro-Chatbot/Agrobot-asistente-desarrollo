---
domain: tech
type: tech-ticket
discovered_from: sanity-2026-09-03
---

# HANK-TECH-028 — Upper-bounds en dependencias + lockfile / `pip-audit`

## Objetivo

Fijar límites superiores de versión en las dependencias y generar un lockfile (y/o incorporar
`pip-audit`) para builds reproducibles y detección de vulnerabilidades.

## Contexto

> **Fuera de scope MVP actual; relevante solo ante despliegue en servidor / multi-usuario.**
> El MVP excluye despliegue. Aplica sobre todo a un futuro despliegue; no debe leerse como
> trabajo inmediato.

`pyproject.toml` solo declara lower bounds (`anthropic>=...`, etc.). Sin upper-bounds ni
lockfile, un `pip install` puede traer versiones mayores incompatibles. Complementa HANK-TECH-014
(consolidación de dependencias).

Descubierto por el sanity-auditor el 2026-09-03.

## Prioridad

`P3 — Mejora futura`

## Dependencias

- Ninguna.

## Tareas

- [ ] Agregar upper-bounds razonables (ej. `anthropic>=...,<2.0`).
- [ ] Generar un lockfile para builds reproducibles.
- [ ] Considerar incorporar `pip-audit` al flujo.

## Criterios de aceptación

- Las dependencias tienen upper-bounds y existe un lockfile reproducible.

## Fuera de alcance

- CI/CD para correr `pip-audit` automáticamente.

## Tickets relacionados

- discovered_from: sanity-2026-09-03
- Complementa: HANK-TECH-014 (consolidar dependencias).
