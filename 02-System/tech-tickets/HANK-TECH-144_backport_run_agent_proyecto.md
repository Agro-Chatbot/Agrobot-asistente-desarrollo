---
domain: tech
type: tech-ticket
discovered_from: 20260914-V01_workflow_auditoria_y_chatbot_template
---

# HANK-TECH-144 — Backport de `run()` / `AgentResult` del template a `2026Q3_Chatbot` (opcional)

## Objetivo

Unificar `answer` / `answer_trace` de `src/chatbot/agent.py` de este proyecto con el `run()` del
template (HANK-TECH-135), eliminando el loop duplicado y aplicando `disable_parallel_tool_use` en ambos
caminos.

## Contexto

HANK-ADR-026 dejó la unificación solo en el template porque el chatbot entregable está en evaluación
activa y `agent.py` es sensible para el golden set. Este ticket se ejecuta **después** de que cierren
ambos planes (HANK-TECH-132 con la línea de base registrada), para poder comparar la auditoría antes y
después del backport.

## Decisión pendiente (bloquea el pase a `ready`)

- Si se backportea también la capa `Domain` (HANK-ADR-027) al proyecto o solo `run()` /
  `AgentResult` manteniendo el system prompt forrajero hardcodeado. Recomendación: solo `run()`.

- **Origen:** sesión `20260914-V01_workflow_auditoria_y_chatbot_template` (plan aprobado 2026-09-14).
- **Esfuerzo estimado:** M.
- **`writes`:** `src/chatbot/agent.py`, `tests/test_agent.py`, `tests/test_agent_explain_leak.py`, `CHANGELOG.md`.

## Prioridad

`P3 — Mejora futura`

## Dependencias

- HANK-TECH-135 — **funcional**.
- HANK-TECH-132 — **funcional** (línea de base de auditoría para comparar).

## Tareas

1. Portar `AgentResult` y `run()` a `src/chatbot/agent.py` local, con `answer` / `answer_trace`
   como wrappers; sin `Domain` (salvo decisión contraria).
2. Adaptar `tests/test_agent.py` y `tests/test_agent_explain_leak.py`.
3. Re-correr `./run-auditoria.sh --todo` en una corrida nueva y comparar veredictos con la línea de base.
4. `CHANGELOG.md`.

## Criterios de aceptación

- `grep -c "messages.create" src/chatbot/agent.py` = 2; `.venv/bin/pytest -q` verde.
- La corrida nueva tiene ≥ el mismo número de `aprueba` + `aprueba_con_reservas` que la corrida de HANK-TECH-132 (tabla comparativa en `## Notas de la corrida` de este ticket).

## Fuera de alcance

- Cambios de comportamiento del chatbot más allá de la unificación.

## Tickets relacionados

- Depende de: HANK-TECH-135, HANK-TECH-132.
- Relacionado: HANK-ADR-026, HANK-TECH-057, HANK-TECH-143.

## Reglas comunes

- `PROJECT_ROOT` es la raíz de este repo (`2026Q3_Chatbot`);
  `TEMPLATE_ROOT="$(dirname "$PROJECT_ROOT")/chatbot-hank_template"`
  (= `/Users/lreinoso/Asistente/04-Proyectos/chatbot-hank_template`). Todo path de `writes` con prefijo
  `../chatbot-hank_template/` es relativo a `PROJECT_ROOT` (HANK-ADR-029).
- **NO tocar** `src/`, `app.py`, `tests/`, `scripts/` ni `.claude/` de `2026Q3_Chatbot` (solo lectura
  para copiar). Único archivo local escribible: `CHANGELOG.md` (una línea bajo `## [Sin publicar]`,
  insertada con `Edit`, con el id del ticket; otros tickets lo editan en paralelo).
- También agregar la entrada del ticket en `$TEMPLATE_ROOT/CHANGELOG.md` (`## [Sin publicar]`).
- Verificación obligatoria al terminar (ambos con exit 0):
  `cd "$TEMPLATE_ROOT" && .venv/bin/python -m pytest -q` y
  `cd "$TEMPLATE_ROOT" && .venv/bin/python -m compileall -q src`.
  Fallback si `$TEMPLATE_ROOT/.venv` no existe o está roto:
  `cd "$TEMPLATE_ROOT" && "$PROJECT_ROOT/.venv/bin/python" -m pytest -q` (el `pythonpath=["src"]`
  de pytest tiene precedencia sobre el editable de este repo).
- **NO correr `git add` / `git commit` dentro de `$TEMPLATE_ROOT`** (lo hace Main al cierre de cada
  ola, HANK-ADR-029). Excepción única: HANK-TECH-133 hace `git init` + commit inicial.
- `TEST_CMD=.venv/bin/pytest -q` de este repo sigue corriendo y debe seguir en verde (no cambia
  nada acá). El code-reviewer debe revisar los archivos bajo `$TEMPLATE_ROOT`, no el árbol local.
- HANK-ADR-004 vigente en el template: sin capa de abstracción del LLM; SDK `anthropic` directo.
- No invocar la API de Anthropic durante la implementación; los tests corren sin red.

