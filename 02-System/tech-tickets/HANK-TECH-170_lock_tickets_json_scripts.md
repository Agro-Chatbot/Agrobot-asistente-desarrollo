---
domain: tech
type: tech-ticket
discovered_from: 20260914-V01_workflow_auditoria_y_chatbot_template
---

# HANK-TECH-170 — `tickets.json` sin lock en `update_ticket_status.py` / `register_ticket.py`

## Objetivo

Que las escrituras concurrentes sobre `02-System/tickets.json` no se pisen: `register_ticket.py` y
`update_ticket_status.py` hacen read-modify-write atómico (mkstemp + `os.replace`) pero **sin tomar
`CONFIG_LOCK`**, así que dos procesos que leen a la vez producen un last-writer-wins silencioso.

## Contexto

`run-parallel.sh` exporta `CONFIG_LOCK=.locks/config.lock` y lo usa para la config compartida, pero
los helpers del registro no lo consultan. Con `MAX_PARALLEL=5`, cinco tickets que terminan casi
simultáneamente pueden perder una actualización de estado (un ticket queda `ready` habiendo
terminado `done`, o un ticket nuevo del backlog-manager desaparece).

Riesgo observado indirectamente: HANK-TECH-132 escribe `tickets.json` vía `backlog-manager` mientras
`run-ticket.sh` lo escribe por su cuenta; se mitigó serializando el ticket, no arreglando el script.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

Ninguna formal. **No ejecutar con un batch en curso.**

## Tareas

1. Tomar un lock de archivo (`fcntl.flock` sobre `CONFIG_LOCK`, o un `.lock` propio junto al
   registro) alrededor del read-modify-write en ambos scripts, con timeout y mensaje claro.
2. Hacer lo mismo en `scripts/validacion_preguntas.py` y `scripts/auditoria_preguntas.py` si escriben
   sus registros desde procesos concurrentes.
3. Test que lance N procesos concurrentes actualizando estados distintos y verifique que ninguno se pierde.

## Criterios de aceptación

- El test de concurrencia (20 actualizaciones en paralelo) deja las 20 aplicadas.
- `run-parallel.sh` sigue funcionando sin cambios.

## Fuera de alcance

- Migrar el registro a otro formato o base.

## Tickets relacionados

- Relacionado: HANK-TECH-090 (alcance del commit en ejecución paralela), `run-parallel.sh`.
