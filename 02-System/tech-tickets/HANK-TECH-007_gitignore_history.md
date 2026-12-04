---
domain: tech
type: tech-ticket
discovered_from: sanity-2026-09-03
---

# HANK-TECH-007 — Eliminar `history/` del tracking de git y agregarlo al `.gitignore`

## Objetivo

Dejar de versionar `history/` para no exponer datos sensibles de sesión y evitar que se
sigan commiteando.

## Contexto

`history/*.json` y `*.log` están trackeados desde el commit inicial y contienen `session_id`,
UUIDs, costos y `permission_denials` con comandos de shell y rutas absolutas. Es información
sensible que no debería estar en el repo.

Descubierto por el sanity-auditor el 2026-09-03.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- Ninguna.

## Tareas

- [ ] Agregar `history/` al `.gitignore`.
- [ ] Sacar `history/` del tracking: `git rm -r --cached history/`.
- [ ] Evaluar `git filter-repo` para purgar el historial si el repo puede volverse público
      (decisión, no necesariamente ejecución en este ticket).

## Criterios de aceptación

- `git ls-files history/` no devuelve resultados.
- `history/` figura en `.gitignore`.

## Fuera de alcance

- Reescritura del historial de git (se decide aparte según si el repo será público).

## Tickets relacionados

- discovered_from: sanity-2026-09-03
- Relacionado: HANK-TECH-012 (`.gitignore` de datasets), HANK-TECH-013 (consolidación de deps).
