---
domain: tech
type: tech-ticket
discovered_from: HANK-TECH-076
---

# HANK-TECH-090 — Acotar el alcance del commit de cada ticket en ejecución paralela

## Objetivo

Investigar la causa raíz y corregir el flujo de ejecución de tickets (`run-ticket.sh` /
`run-parallel.sh` / `github-sync`) para que el commit generado al cerrar cada ticket incluya
únicamente los archivos que ese ticket tocó, en lugar de barrer todo el working tree.

## Contexto

Durante la ejecución de HANK-TECH-076, un commit externo no relacionado (hash `7a48345`, mensaje
"HANK-TECH-078: HANK-TECH-078 — Agente evaluador-dominio + registro en el routing", de otra ejecución
concurrente) barrió TODO el working tree y lo commiteó en un solo commit: ~50 archivos de decenas
de tickets distintos (ADRs, tech-tickets, EDA, `system_map`, `app.py`, `CLAUDE.md`, `README.md`, y
también los archivos recién creados de HANK-TECH-076) quedaron mezclados bajo un mensaje de commit que
solo referencia HANK-TECH-078.

Esto es consecuencia de ejecutar tickets en paralelo (ver `execution-rule.md`, `run-parallel.sh`,
que es el modo de ejecución **por defecto** del proyecto) mientras `GITHUB_ENABLED=true` y algún
flujo (probablemente `github-sync` o un `git add -A` de alcance demasiado amplio en uno de los
scripts de ejecución) commitea sin acotar por archivos del ticket en curso.

Efecto: imposibilita revertir o auditar el trabajo de un ticket de forma aislada, y contamina la
trazabilidad commit↔ticket — compromete la integridad del historial de git justo en el modo de
ejecución por defecto del proyecto.

### Evidencia adicional (sesión HANK-TECH-079, 2026-09-10)

Ejecutando HANK-TECH-079 vía coordinator → coder → code-reviewer, con branch activa
`ticket/HANK-TECH-081`, se observó:

1. Antes de empezar HANK-TECH-079, el commit `f1e73ca` ("HANK-TECH-081: ...") ya contenía en el working
   tree `run-jurado.sh` y cambios de `scripts/validacion_preguntas.py` que pertenecen a HANK-TECH-079
   — un `git add -A` de una sesión previa barrió cambios de un ticket distinto al que commiteaba.
2. Al cerrar el loop de review de HANK-TECH-079 en esta sesión, apareció un commit nuevo `230de78`
   ("HANK-TECH-079: ...") con los cambios de ese ticket, **sin que el coordinator lo generara** (el
   coordinator tiene prohibido crear commits, ver `.claude/agents/workflow_orchestrator.md:46`).
   Todo indica que lo generó el sub-agente `coder` durante una de sus invocaciones — lo cual
   también viola su propia regla explícita (`.claude/agents/coder.md:106`, que prohíbe `git
   commit`).
3. La branch activa cambió sola de `ticket/HANK-TECH-081` a `ticket/HANK-TECH-082` durante la sesión, sin
   intervención del coordinator — indica procesos concurrentes (otras corridas de
   `run-ticket.sh`) operando sobre el mismo working tree/branch al mismo tiempo.

Esto amplía la hipótesis de causa raíz original (alcance de `git add -A` en `run-ticket.sh` /
`github-sync`) con una segunda hipótesis independiente: un sub-agente (`coder`) podría estar
ejecutando `git commit` por su cuenta pese a tenerlo prohibido en sus instrucciones — a
confirmar si es una violación de instrucciones o un artefacto de otra sesión concurrente
escribiendo en el mismo working tree.

### Evidencia adicional (sesión HANK-TECH-083, 2026-09-10) — pérdida total de entregables no commiteados

Ejecutando HANK-TECH-082 vía coordinator mientras HANK-TECH-083 corría en paralelo sobre el mismo working
directory (mismo checkout git, sin worktree aislado), los tres entregables recién escritos por el
coder de HANK-TECH-082 (`docs/preguntas/01-preguntas/01-preguntas_normalizadas.md` nuevo, una línea
modificada en `docs/preguntas/01-preguntas/01-preguntas.md`, y un párrafo nuevo en
`CHANGELOG.md`) desaparecieron del disco a mitad de la revisión del `code-reviewer`: el archivo
nuevo dejó de existir (ni tracked ni untracked) y los otros dos cambios quedaron revertidos a su
estado previo. El `code-reviewer` lo detectó como hallazgo P0 ("Deliverables missing from working
tree") y el coordinator tuvo que hacer una segunda pasada (FIXING iteración 1) para recrear el
contenido — ya verificado como correcto por el reviewer antes de desaparecer.

Esta evidencia es distinta en naturaleza a la de HANK-TECH-079: no se trata de un commit que mezcla
archivos de tickets distintos, sino de una **pérdida completa de trabajo no comprometido**
(uncommitted) — refuerza específicamente la hipótesis de "condición de carrera entre ejecuciones
concurrentes que comparten el mismo working tree/checkout" ya listada en las Tareas de este
ticket, y apunta directamente a la necesidad de aislar el working tree por ejecución (p. ej. `git
worktree add` por ticket en `run-parallel.sh`) como corrección, más allá de acotar el `git add`
del commit de cierre. No bloqueó HANK-TECH-082 (cerró DONE tras la segunda pasada); el riesgo es
estructural para todo el modo de ejecución paralela por defecto (`execution-rule.md`).

### Evidencia adicional (sesión HANK-TECH-127, 2026-09-14) — cuarta ocurrencia confirmada

El `code-reviewer` detectó, durante la ejecución de HANK-TECH-127 (`workflow_orchestrator`,
coordinator), otra mezcla de commits al correr tickets en paralelo con `run-parallel.sh` y
`GITHUB_ENABLED=true`. El commit `cdcbba6` (mensaje "HANK-TECH-129: HANK-TECH-129 — Skill
`generar-preguntas-modelo`: de preguntas del usuario a entradas del golden set") incluye, además
de los archivos propios de HANK-TECH-129, `scripts/auditoria_preguntas.py` (HANK-TECH-126) y
`scripts/run_modelo.py` + `tests/test_run_modelo.py` (HANK-TECH-127) — tres tickets distintos
mezclados bajo el mensaje de uno solo. Verificado con `git show --stat cdcbba6`.

Esta ocurrencia confirma, con un cuarto caso independiente (además de HANK-TECH-078, HANK-TECH-079,
HANK-TECH-082), que el problema sigue vigente y no es un evento aislado: refuerza la hipótesis
original de `git add -A` (o equivalente sin acotar paths) en el commit de cierre de
`run-ticket.sh`, con la corrección sugerida de acotar el staging al conjunto de archivos
declarados en el campo `writes` del ticket que se está cerrando (`02-System/tickets.json`,
ver `execution-rule.md`) cuando esté disponible.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

Ninguna (investigación puede arrancar de inmediato; requiere revisar `run-ticket.sh`,
`run-parallel.sh` y el agente `github-sync`).

## Tareas

- [ ] Reproducir/confirmar la causa raíz: qué proceso ejecutó el commit `7a48345` y con qué
      alcance de `git add` (revisar `run-ticket.sh`, `run-parallel.sh`, y la lógica de commit del
      agente `github-sync`).
- [ ] Determinar si el problema es un `git add -A` (o equivalente sin acotar) en alguno de esos
      scripts/agentes, o una condición de carrera entre ejecuciones concurrentes que comparten el
      mismo working tree/checkout.
- [ ] Confirmar si el sub-agente `coder` ejecutó `git commit` por su cuenta durante HANK-TECH-079
      (commit `230de78`), pese a tenerlo prohibido explícitamente
      (`.claude/agents/coder.md:106`) — revisar transcript/logs de esa sesión si están
      disponibles. Si se confirma, reforzar la instrucción o agregar un guardrail (hook /
      verificación post-ejecución) que impida o detecte que un sub-agente distinto de
      `run-ticket.sh` commitee.
- [ ] Investigar el cambio de branch no solicitado observado en HANK-TECH-079 (de `ticket/HANK-TECH-081` a
      `ticket/HANK-TECH-082` a mitad de sesión) como evidencia de ejecuciones concurrentes de
      `run-ticket.sh` compartiendo el mismo working tree/checkout.
- [ ] Ajustar el/los script(s) o el agente `github-sync` para que el commit de cierre de un ticket
      se acote explícitamente a los archivos que ese ticket tocó (p. ej. `git add` con paths
      explícitos derivados del diff del ticket, o aislar el working tree por ejecución si la causa
      es concurrencia).
- [ ] Evaluar concretamente el aislamiento de working tree por ticket en `run-parallel.sh` (p. ej.
      `git worktree add` por ejecución) como mecanismo para prevenir tanto la mezcla de commits
      como la pérdida de trabajo no comprometido observada en HANK-TECH-082 (ver evidencia adicional
      más arriba), o alternativas equivalentes (serializar escrituras a archivos compartidos como
      `CHANGELOG.md`, lockfile).
- [ ] Documentar la causa raíz encontrada y la corrección aplicada (changelog + referencia desde
      este ticket).

## Criterios de aceptación

- Una corrida de `run-parallel.sh` con dos o más tickets concurrentes produce un commit por
  ticket, cada uno conteniendo solo los archivos de ese ticket.
- El mensaje de cada commit referencia únicamente el ticket que lo originó.
- Se documenta la causa raíz identificada (qué proceso y qué alcance de `git add` produjo el
  commit mezclado de HANK-TECH-078).

## Fuera de alcance

- Reescribir el historial de git ya existente (el commit `7a48345` mezclado permanece salvo
  decisión explícita del usuario; ver HANK-TECH-029 para precedente de reescritura de historia).
- Cambios al esquema de `errores_detectados`/`validacion.json` de HANK-TECH-076/HANK-TECH-077.

## Tickets relacionados

- discovered_from: HANK-TECH-076 (hallazgo de code review, no bloqueante para HANK-TECH-076 en sí, pero
  compromete la ejecución paralela como modo por defecto — ver `execution-rule.md`).
- Relacionado: HANK-TECH-078 (commit donde se observó el síntoma), HANK-TECH-035 (habilitó `GITHUB_ENABLED`),
  HANK-TECH-079 (segunda ocurrencia observada, con evidencia adicional de un posible commit no
  autorizado del sub-agente `coder` y cambio de branch no solicitado), HANK-TECH-081 (branch activa
  cuyos cambios quedaron mezclados con HANK-TECH-079 en el commit `f1e73ca`), HANK-TECH-082 (tercera
  ocurrencia: pérdida total de entregables no comprometidos por ejecución concurrente con
  HANK-TECH-083 sobre el mismo working tree, sin worktree aislado), HANK-TECH-126, HANK-TECH-127, HANK-TECH-129
  (cuarta ocurrencia: commit `cdcbba6` mezcló archivos de los tres tickets bajo el mensaje de
  HANK-TECH-129; hallazgo de code review durante HANK-TECH-127, no bloqueante para HANK-TECH-127 en sí).
