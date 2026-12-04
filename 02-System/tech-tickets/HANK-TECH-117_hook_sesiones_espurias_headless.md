---
domain: tech
type: tech-ticket
discovered_from: 20260912-V01_refinar_y_ejecutar_backlog
---

# HANK-TECH-117 — No registrar sesiones para invocaciones headless ni `/login`, y limpiar las espurias

## Objetivo

Que el registro automático de sesiones (`docs/sessions/*.md` + fila en `docs/sessions.md`) se
cree solo para sesiones interactivas reales, y no para cada `claude -p` que lanzan
`run-ticket.sh` / `run-jurado.sh` ni para el turno de `/login`; más un paso de limpieza de las
sesiones espurias ya generadas que preserve las reales.

## Contexto

Hoy 2026-09-12 hay 58 archivos `docs/sessions/20260912-V*.md` mientras corre HANK-TECH-085 (jurado
sobre 48 respuestas) y solo uno (`V01`) es una sesión real. Ejemplos de alias espurios:
`20260912-V47_ejecuta_este_ticket_siguiendo_el.md` (coordinator vía `run-ticket.sh`),
`20260912-V48..V53_sos_parte_del_jurado_heterogeneo.md` (un `claude -p` por jurado y pregunta
vía `run-jurado.sh`), `20260911-V01_local_command_caveat_caveat_the.md` (`/login`). El índice
`docs/sessions.md` queda inutilizable, `projects_status.py` los lista como "últimas sesiones"
y hoy se excluyen a mano de los commits.

**Diagnóstico verificado al capturar el ticket** (corrige la hipótesis inicial de que el
origen era `~/.claude/hooks/session_start.py`, HANK-ADR-002): el hook `SessionStart` user-level
solo inyecta `additionalContext` y no escribe archivos. Quien crea los archivos es el hook
`Stop`/`SessionEnd` del proyecto, `.claude/hooks/close_session.py`, en `auto_register()`:
si no encuentra un doc para el `session_id` y el transcript tiene `actividad >= UMBRAL` (3),
deriva el alias del primer mensaje de usuario (`derive_slug_and_origen`) y crea doc + fila.
La rama `origen: automatica` solo se activa si el primer mensaje matchea `^#\s*TICKET-\d+`,
cosa que nunca ocurre porque `run-ticket.sh` antepone un preámbulo al ticket, y `run-jurado.sh`
manda un prompt en prosa; ambos caen en `origen: interactiva`.

`.claude/hooks/close_session.py` es idéntico a su copia en el molde maestro
(`~/Asistente/01-Molde_Personal/.claude/hooks/close_session.py`, propagada por
`--update-agents`): el fix debe hacerse en el molde y propagarse a este proyecto (o hacerse acá
y replicarse al molde), no solo en la copia local. Si además se decide un cambio en
`~/.claude/hooks/session_start.py` (user-level, compartido), aplica la misma consideración.

Los `claude -p` headless invocan con `--agent <nombre>` y `--name "ticket:<ID>"` /
`--name "jurado:<id>:<jurado>:<stamp>"` (ver `run-ticket.sh:178` y `run-jurado.sh:269-273`).

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- Ninguna.

## Decisión pendiente (bloquea el pase a `ready`)

Elegir el mecanismo de detección de invocación headless/no interactiva en el hook. Opciones
relevadas, no excluyentes; el planner debe fijar una (o una combinación) y registrarla como ADR
si corresponde (`decisiones-rule.md`):

1. **Env var exportada por los scripts**: `run-ticket.sh`, `run-jurado.sh` (y `run-docs.sh`,
   `run-sanity.sh` si aplica) exportan p.ej. `CLAUDE_HEADLESS=1`; el hook sale temprano si está
   presente. Simple y explícito; depende de que cada script lanzador lo exporte (hay que
   verificar que el hook herede el entorno del proceso `claude`).
2. **Detectar el `--name`**: si el payload del hook o el transcript exponen el nombre de sesión
   (`ticket:*`, `jurado:*`), filtrarlo por prefijo. Requiere confirmar que el nombre llega al
   hook (payload `Stop`/`SessionEnd`) o al JSONL.
3. **Detectar `--agent` / print mode (`-p`)**: inspeccionar el proceso padre (`ps`/cmdline) o
   algún campo del payload que indique modo no interactivo. Más frágil; documentar si Claude
   Code expone algo estable.
4. **Heurística sobre el primer mensaje**: extender `derive_slug_and_origen` para reconocer los
   preámbulos conocidos ("Ejecutá este ticket siguiendo el playbook...", "Sos parte del jurado
   heterogéneo...") y el caveat de `/login` (`<local-command-caveat>` / `<command-name>/login`).
   Cubre el caso de hoy sin tocar scripts, pero se rompe cuando cambia el texto del prompt.

Para `/login`: el primer mensaje del transcript es el caveat del comando local; definir si se
filtra por contenido (opción 4) o si basta con que la actividad quede bajo `UMBRAL`.

## Tareas

1. Fijar el mecanismo de detección (ver decisión pendiente) y, si corresponde, dejar ADR.
2. Implementar el filtro en `close_session.py` (`main()` / `auto_register()`): no crear doc ni
   fila para invocaciones headless ni para el turno de `/login`; no tocar el comportamiento
   para sesiones ya registradas (refresh de `fecha_fin` / `estado`).
3. Si el mecanismo elegido lo requiere, ajustar `run-ticket.sh` / `run-jurado.sh` (y los demás
   `run-*.sh` que llamen `claude -p`) para exportar la señal.
4. Aplicar el mismo cambio en el molde maestro (`01-Molde_Personal/.claude/hooks/close_session.py`
   y sus scripts equivalentes) para que `--update-agents` no lo pise.
5. Limpieza de lo ya generado: script (p.ej. `scripts/prune_sessions.py --dry-run`) o
   instrucción documentada que identifique sesiones espurias (alias derivado de preámbulos
   headless / `/login`, `origen: interactiva` sin sección de objetivo rellenada) y las borre de
   `docs/sessions/` y de `docs/sessions.md`, preservando las sesiones reales (p.ej.
   `20260912-V01_refinar_y_ejecutar_backlog`). Siempre con previsualización antes de borrar.
6. Entrada en `CHANGELOG.md`.

## Criterios de aceptación

- Correr `./run-ticket.sh <ticket>` y `./run-jurado.sh` (o un `claude -p` equivalente con
  `--agent`/`--name`) no crea archivos nuevos en `docs/sessions/` ni filas en `docs/sessions.md`.
- Ejecutar `/login` en una sesión interactiva no crea una sesión con alias derivado del caveat.
- Una sesión interactiva normal sigue registrándose igual que hoy (doc + fila, `estado: activa`
  en Stop, `cerrada` en SessionEnd).
- Tras la limpieza, `docs/sessions/` y `docs/sessions.md` conservan solo sesiones reales y
  `python3 scripts/list_sessions.py` no lista alias espurios.
- El cambio del hook está replicado en el molde maestro (o documentado por qué no).
- Entrada en `CHANGELOG.md` con `HANK-TECH-117`.

## Fuera de alcance

- Rediseñar el protocolo de arranque de sesión (`session-rule.md`) o el formato de alias.
- Cambiar `~/.claude/hooks/session_start.py` salvo que la opción elegida lo exija.
- Registrar sesiones "automáticas" con metadatos propios para los runs headless (posible
  mejora futura, no requerida acá).

## Tickets relacionados

- discovered_from: sesión `20260912-V01_refinar_y_ejecutar_backlog` (Main), evidencia durante
  la corrida de HANK-TECH-085.
- Relacionado: HANK-TECH-079 (`run-jurado.sh`), HANK-ADR-002 (arquitectura de sesiones en 3 capas),
  `.claude/rules/session-rule.md`.
