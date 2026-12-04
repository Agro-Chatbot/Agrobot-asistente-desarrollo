---
domain: tech
type: tech-ticket
discovered_from: 20260914-V01_workflow_auditoria_y_chatbot_template
---

# HANK-TECH-172 — Documentar los dos canales de facturación del proyecto

## Objetivo

Dejar escrito en el repo que este proyecto tiene **dos canales de facturación distintos**, para que
no se confunda el costo nocional de Claude Code con el gasto real del chatbot.

## Contexto

Investigación del 2026-09-15. Los dos canales:

| Canal | Quién | Cómo autentica | Facturación |
|---|---|---|---|
| Claude Code | `run-ticket.sh`, `run-parallel.sh`, `run-auditoria.sh`, `run-jurado.sh`, `run-sanity.sh`, `run-docs.sh` (CLI `claude`) | login de suscripción | incluida en la suscripción |
| Chatbot (producto) | `app.py`, `src/chatbot/llm.py`, `scripts/run_modelo.py`, `run_pregunta.py`, `demo_preguntas.py` | `ANTHROPIC_API_KEY` del `.env` (HANK-ADR-004) | **pay per token** |

Dos puntos que se prestaron a confusión y conviene fijar por escrito:

- El campo `total_cost_usd` de los `history/*.json` trae `"costBasis": "list"`: es el costo
  **nocional** a precio de lista que `--output-format json` emite siempre, también bajo suscripción.
  No es un cargo. (Los ~USD 52 del 2026-09-14 y ~USD 29 del 2026-09-15 son de esa naturaleza.)
- La única vía real por la que la key podría filtrarse a la CLI es **manual**: hacer
  `set -a; source .env` (o `export ANTHROPIC_API_KEY=…`) en la terminal desde la que después se
  corre un `run-*.sh`. Ningún script del repo lo hace — se verificó `export`/`source` en los seis
  `run-*.sh`, en ambos `settings.json` y en los perfiles del shell.

## Prioridad

`P3 — Mejora futura`

## Dependencias

Ninguna.

## Tareas

1. Sección nueva en `CLAUDE.md` ("Facturación: dos canales") con la tabla de arriba, la aclaración
   sobre `costBasis: "list"` y la advertencia del `source .env`.
2. Nota en `VARIABLES.md` que apunte a esa sección desde donde hoy dice que las variables de la
   aplicación viven en `.env` y no se documentan ahí.
3. Entrada en `CHANGELOG.md`.

## Criterios de aceptación

- `grep -c "costBasis" CLAUDE.md` ≥ 1 y `grep -c "pay per token\|pay-per-token" CLAUDE.md` ≥ 1.
- La advertencia sobre `source .env` está presente y nombra los `run-*.sh`.
- `grep -c "CLAUDE.md" VARIABLES.md` ≥ 1 en el contexto de facturación.

## Fuera de alcance

- Instrumentar el costo (HANK-TECH-171).

## Tickets relacionados

- Relacionado: HANK-TECH-171, HANK-TECH-173, HANK-ADR-004.
