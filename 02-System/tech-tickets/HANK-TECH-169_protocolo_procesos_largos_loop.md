---
domain: tech
type: tech-ticket
discovered_from: 20260914-V01_workflow_auditoria_y_chatbot_template
---

# HANK-TECH-169 — Protocolo de procesos largos en `workflow_orchestrator.md` / `coder.md`

## Objetivo

Definir qué hace el loop coordinator → coder cuando una tarea del ticket supera los ~10 minutos
(etapas de `run-auditoria.sh`, `run-sanity.sh`, `run-jurado.sh`), en lugar del comportamiento actual:
lanzar en background y cerrar el turno dejando el ticket en un estado ambiguo.

## Contexto

Evidencia directa: HANK-TECH-132 tuvo que relanzarse **dos veces** desde Main. En ambos casos el coder
hizo `nohup ... &` y el coordinator cerró el turno informando "quedo a la espera de la notificación",
que nunca llega porque el turno ya terminó. El ticket quedó `ready` con el trabajo a medias y Main
tuvo que agregarle una nota de estado y relanzarlo. HANK-TECH-164 se diseñó `blocked` justamente para
esquivar el problema, no para resolverlo.

## Decisión pendiente (bloquea el pase a `ready`)

1. **Handoff explícito:** el coder detecta la tarea larga, la deja documentada en el ticket y
   termina con `BLOCKED: requiere ejecución por Main`; o
2. **Espera acotada:** el coder corre el proceso en primer plano con un timeout alto y el
   coordinator tolera turnos largos; o
3. **Wrapper de espera:** un script del toolkit (`scripts/wait_for.sh`) que el coder invoca y que
   bloquea hasta que el proceso termina, con heartbeat.

La opción elegida se registra como ADR antes de marcar el ticket `ready`.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

Ninguna, pero **no ejecutar mientras haya un batch en curso** (modifica los agentes que ese batch usa).

## Tareas

1. Decidir el protocolo y registrarlo como ADR.
2. Aplicarlo en `.claude/agents/workflow_orchestrator.md` y, si corresponde, `.claude/agents/coder.md`.
3. Propagar el cambio al molde (`00-Molde_Maestro/template/.claude/agents/`) para que no se pise con
   `--update-agents`.

## Criterios de aceptación

- ADR registrada en `02-System/decisions.json`.
- El playbook dice explícitamente qué hacer ante una tarea > 10 min.

## Fuera de alcance

- Cambiar `run-ticket.sh` o `run-parallel.sh`.

## Tickets relacionados

- Evidencia: HANK-TECH-132, HANK-TECH-164. Relacionado: `.claude/agents/workflow_orchestrator.md`.
