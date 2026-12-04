---
domain: tech
type: tech-ticket
discovered_from: 20260914-V01_workflow_auditoria_y_chatbot_template
---

# HANK-TECH-167 — Regenerar el mapa del sistema

## Objetivo

Actualizar `scripts/system_map.py` para que conozca las piezas nuevas y regenerar
`docs/diagrams/system_map.{mmd,json,svg,png,html}`.

## Contexto

El mapa se generó por última vez el 2026-09-10. Desde entonces hay: agente `auditor-respuestas`,
skill `generar-preguntas-modelo` (primera de `.claude/skills/`), `run-auditoria.sh`, y los scripts
`preguntas_modelo.py`, `auditoria_preguntas.py`, `run_modelo.py`. El dict `AGENT_CATEGORY` de
`scripts/system_map.py` no los contempla (y tampoco a `evaluador-dominio`).

`/project-status` reporta el mapa como **DESACTUALIZADO** cuando cambian agentes o scripts desde la
última generación.

## Prioridad

`P3 — Mejora futura`

## Dependencias

Ninguna. Correr después del batch de refinamiento.

## Tareas

1. Agregar `auditor-respuestas` y `evaluador-dominio` a la clasificación; contemplar
   `.claude/skills/**` y `run-auditoria.sh`.
2. `python3 scripts/system_map.py` y verificar el HTML autocontenido.

## Criterios de aceptación

- `docs/diagrams/system_map.json` con fecha de hoy y los agentes/scripts nuevos.
- `/project-status chatbot` reporta el mapa "al día".

## Fuera de alcance

- Rediseñar el layout del diagrama.

## Tickets relacionados

- Relacionado: HANK-TECH-125 (agente auditor), HANK-TECH-128 (`run-auditoria.sh`), HANK-TECH-129 (skill).
