---
domain: tech
type: tech-ticket
discovered_from: 20260914-V01_workflow_auditoria_y_chatbot_template
---

# HANK-TECH-166 — Correr el sanity check (vencido desde 2026-09-03)

## Objetivo

Correr `./run-sanity.sh` (última corrida 2026-09-03, vencido) y reconciliar las mejoras propuestas
contra el backlog actual.

## Contexto

`SANITY.md` sigue reportando hallazgos ya resueltos (HANK-TECH-011, HANK-TECH-012, ambos `done`) y otros
posiblemente vigentes (`plt.close` en el `finally` de `app.py`, cliente singleton de `llm.py` no
thread-safe, sin rate limiting). Desde entonces el proyecto sumó ~45 tickets `done`, dos paquetes
nuevos (`prompt/`, `charts/`), un agente y una skill.

El sanity-auditor orquesta architect + security-reviewer + code-reviewer y consolida
`monitoring/sanity/sanity.json` + `SANITY.md`; **no crea tickets**: las mejoras propuestas requieren
confirmación para persistirse al backlog.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

Ninguna formal. Correr **después** del batch de refinamiento (HANK-TECH-159..164).

## Tareas

1. `./run-sanity.sh` (o `claude --agent sanity-auditor` en primer plano, por el mismo motivo que HANK-TECH-164).
2. Contrastar los hallazgos con los tickets `done` desde 2026-09-03 y descartar los obsoletos.
3. Capturar las mejoras reales al backlog vía `backlog-manager`, con confirmación.

## Criterios de aceptación

- `python3 scripts/sanity_report.py check-stale --days 7` no reporta vencimiento.
- `SANITY.md` con fecha de hoy y sin hallazgos ya resueltos.

## Fuera de alcance

- Implementar las correcciones que surjan (se capturan como tickets).

## Tickets relacionados

- Relacionado: HANK-TECH-011, HANK-TECH-012 (hallazgos viejos), HANK-TECH-164.
