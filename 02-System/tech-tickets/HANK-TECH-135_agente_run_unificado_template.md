---
domain: tech
type: tech-ticket
discovered_from: 20260914-V01_workflow_auditoria_y_chatbot_template
---

# HANK-TECH-135 — Agente unificado `run()` consumidor de `Domain` en el template (system prompt sin dominio)

## Objetivo

Un solo loop agéntico (`run`) en `$TEMPLATE_ROOT/src/chatbot/agent.py`, con `answer` /
`answer_trace` como wrappers finos, system prompt genérico + `domain.prompt_extra`, y tools vía
`build_tools(domain)`.

## Contexto

HANK-ADR-026 (la unificación se hace solo en el template; backport opcional HANK-TECH-144), HANK-ADR-027
(`Domain`). Hoy `answer()` y `answer_trace()` duplican el loop y solo `answer_trace` usa
`disable_parallel_tool_use` (ver comentario en el origen, HANK-TECH-057). Los mensajes de `RuntimeError`
que `tests/test_agent.py` verifica deben preservarse en `answer()`.

- **Origen:** sesión `20260914-V01_workflow_auditoria_y_chatbot_template` (plan aprobado 2026-09-14).
- **Esfuerzo estimado:** M.
- **`writes`:** `../chatbot_template/src/chatbot/agent.py`, `../chatbot_template/tests/test_agent.py`, `../chatbot_template/CHANGELOG.md`, `CHANGELOG.md`.

## Prioridad

`P0 — Bloqueante`

## Dependencias

- HANK-TECH-134 — **funcional** (`Domain`, `build_tools`, nuevas firmas de `tool_schemas` / `run_tool`).

## Tareas

1. `build_system_prompt(schema, domain) -> str`: base actual **sin** líneas de dominio; sección de
   filtros genérica (si `domain.date_column` → "date_from/date_to filtran por la columna `<col>`", si
   no → "este dataset no tiene filtros por fecha"); anexa `domain.description` y `domain.prompt_extra`
   si no están vacíos.
2. `@dataclass class AgentResult`: `query`, `fig: Figure | None`, `explanation: str`,
   `calls: list[dict]`, `summary: str | None`, `status: "ok" | "ok_sin_texto" | "no_tool" | "failed"`.
3. `run(query, df, schema, domain=None, *, keep_fig=True) -> AgentResult`:
   `domain = domain or load_domain()`; `tools = build_tools(domain)`; loop con `MAX_RETRIES`,
   `tool_choice` `any` (primer intento) / `auto` (retry) **siempre** con
   `disable_parallel_tool_use: True`; registra `calls` (`name`, `input`, `error`); `_explain` igual
   que hoy; si `keep_fig=False` cierra la figura; nunca lanza por `no_tool` / `failed`.
4. `answer(query, df, schema, domain=None) -> (fig, str)`: llama `run`; `no_tool` →
   `RuntimeError` con el mensaje actual; `failed` → `RuntimeError` con el mensaje actual;
   `ok_sin_texto` → cierra la fig y relanza `RuntimeError` con el mensaje actual de explicación vacía.
5. `answer_trace(query, df, schema, domain=None) -> dict`: `run(..., keep_fig=False)` → `asdict`
   sin `fig` (mismas claves que hoy: `query, calls, summary, explanation, status`).
6. `tests/test_agent.py`: adaptar mocks (`monkeypatch.setattr("chatbot.agent.get_client", ...)`,
   `monkeypatch.setattr("chatbot.agent.run_tool", ...)` con la nueva firma), quitar los `xfail` de
   HANK-TECH-134, agregar: `build_system_prompt` con generic no contiene "soporte_animal" ni "Estacion";
   con forrajero sí; aserción de `disable_parallel_tool_use` en `messages.create.call_args`;
   `answer_trace` no deja figuras abiertas (`plt.get_fignums() == []`).
7. Verificación + entradas en ambos `CHANGELOG.md`.

## Criterios de aceptación

- `grep -cE "forraj|soporte_animal|Estacion|Anio|INTA|\bEV\b" "$TEMPLATE_ROOT/src/chatbot/agent.py"` = 0.
- `grep -c "messages.create" "$TEMPLATE_ROOT/src/chatbot/agent.py"` = 2 (loop + explain).
- `grep -c xfail "$TEMPLATE_ROOT/tests/test_agent.py"` = 0.
- `cd "$TEMPLATE_ROOT" && .venv/bin/python -m pytest -q` verde; entradas en ambos `CHANGELOG.md` con `HANK-TECH-135`.

## Fuera de alcance

- Múltiples tool calls por consulta (HANK-TECH-122); backport a `2026Q3_Chatbot` (HANK-TECH-144); CLI (HANK-TECH-137).

## Tickets relacionados

- Depende de: HANK-TECH-134. Bloquea: HANK-TECH-137, HANK-TECH-138, HANK-TECH-143.
- Relacionado: HANK-ADR-004, HANK-ADR-026, HANK-ADR-027, HANK-TECH-057.

## Precisiones de la revisión (2026-09-14)

Estas precisiones tienen precedencia sobre el texto anterior del ticket.

- Los tests actuales exigen que `answer()` relance el **mensaje original** de la excepción de
  `_explain` (`match="fallo simulado en _explain"` en el test fusionado de `explain_leak`, y
  `match="Claude no devolvió texto en la explicación"`). Por eso `AgentResult` agrega
  `explain_error: Exception | None = None`; `run()` ante excepción en `_explain` setea
  `status="ok_sin_texto"`, `explanation` con la nota actual y `explain_error=e`; `answer()` hace
  `if r.status == "ok_sin_texto": plt.close(r.fig); raise r.explain_error`.
- Los tests parchean `chatbot.agent._explain`, `chatbot.agent.run_tool` y `chatbot.agent.get_client`
  como globals del módulo: `run()` debe llamar `_explain(...)`, `run_tool(tools, name, df, params)`
  y `get_client()` por nombre de módulo (no `charts.run_tool`).
- `answer_trace` construye el dict a mano con exactamente `{query, calls, summary, explanation,
  status}` (contrato que consumen `run_modelo.py` y HANK-TECH-141), sin `dataclasses.asdict`.
- Test de `disable_parallel_tool_use`: mirar `messages.create.call_args_list[0].kwargs["tool_choice"]`
  (la segunda llamada, `_explain`, no lleva `tool_choice`).

## Reglas comunes

- `PROJECT_ROOT` es la raíz de este repo (`2026Q3_Chatbot`);
  `TEMPLATE_ROOT="$(dirname "$PROJECT_ROOT")/chatbot_template"`
  (= `/Users/lreinoso/Asistente/04-Proyectos/chatbot_template`). Todo path de `writes` con prefijo
  `../chatbot_template/` es relativo a `PROJECT_ROOT` (HANK-ADR-029).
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

