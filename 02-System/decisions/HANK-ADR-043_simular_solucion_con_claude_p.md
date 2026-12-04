---
domain: tech
type: decision
---

# HANK-ADR-043 — Simular la solución con `claude -p` (suscripción) cuando no hay crédito de API

## Estado

`Aceptada` (el estado vive en `02-System/decisions.json`).

## Fecha

2026-10-29

## Contexto

Las respuestas del chatbot salen de la API pay-per-token (`ANTHROPIC_API_KEY`, HANK-ADR-004); los
evaluadores (jurado, `auditor-respuestas`) ya corren con `claude -p` sobre la suscripción. La ronda 3
(HANK-TECH-187) se frenó por crédito agotado y el usuario pidió responderla sin crédito, simulando
la solución.

## Opciones consideradas

### Opción A — Recargar crédito y usar el agente real

- Pros: es la solución tal cual; comparable 1:1 con rondas previas.
- Contras: requiere crédito (~USD 2 por 40 preguntas).

### Opción B — Cliente compatible respaldado por `claude -p`, inyectado en `answer_trace`

- Pros: sin crédito; el loop real (una tool por turno, reintento, `_explain`) y `run_tool` sobre el CSV real corren sin cambios.
- Contras: aproximación (ver limitaciones).

### Opción C — Que un agente de Claude Code "actúe" de chatbot con su propio criterio

- Contras: no ejecuta el código de la solución; descartada.

## Decisión

Opción B (`scripts/simular_pregunta.py`, HANK-TECH-188) como camino alternativo cuando no hay
crédito; la Opción A sigue siendo la referencia para mediciones formales.

## Consecuencias / limitaciones

- **Prompt agregado por el harness (no eliminable con flags):** un prefijo fijo ("You are a Claude
  agent, built on Anthropic's Claude Agent SDK.") antes de nuestro `--system-prompt`, y un
  recordatorio de entorno con cwd, plataforma, modelo, **fecha del día** y email de la cuenta. La fecha
  puede sesgar preguntas con "hoy"/"este mes" (el agente real no la recibe).
- Lo que sí se elimina: system prompt por defecto de Claude Code (`--system-prompt` lo reemplaza),
  CLAUDE.md (cwd vacío + `--setting-sources local`), tools (`--tools ""`), MCP
  (`--strict-mcp-config`), persistencia (`--no-session-persistence`).
- **Tools:** no hay `tools=` nativo: el catálogo va como texto en el system prompt y la elección
  sale por `--json-schema`; no hay validación de schema del lado de la API ni
  `disable_parallel_tool_use` (lo garantiza el schema de salida, una sola call).
- **Multi-turno:** el reintento y la explicación serializan el historial (`tool_use`/`tool_result`)
  en un único prompt de texto, no en mensajes estructurados.
- `max_tokens`, temperatura y demás parámetros del SDK no se trasladan igual.
- No usar `--bare` (fuerza `ANTHROPIC_API_KEY`) ni `--fork-session` (hereda la conversación y contamina).
- Los fragmentos llevan `modo: simulado_claude_p`; una corrida simulada no se compara como si fuera
  real sin decirlo.

## Relacionadas

- HANK-ADR-004, HANK-ADR-020, HANK-ADR-042; HANK-TECH-187, HANK-TECH-188
