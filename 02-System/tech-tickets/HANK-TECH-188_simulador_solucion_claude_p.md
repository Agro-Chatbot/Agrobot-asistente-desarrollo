---
domain: tech
type: tech-ticket
---

# HANK-TECH-188 — Simular la solución con `claude -p` (suscripción) reusando `answer_trace`

## Objetivo

Correr las preguntas de una ronda contra el loop real del agente (`answer_trace`) sin crédito de API:
las llamadas al modelo las atiende un `claude -p` aislado que corre con la suscripción (HANK-ADR-043).

## Contexto

HANK-TECH-187 quedó frenado por falta de crédito de API (`400 credit balance is too low`). El
agente (`src/chatbot/agent.py`) usa solo `client.messages.create(model, max_tokens, system, tools,
tool_choice, messages)` y lee `resp.content` (bloques `text` / `tool_use` con `id`, `name`, `input`).
Si se reemplaza `chatbot.agent.get_client` por un cliente compatible respaldado por `claude -p`,
el loop real (una tool por turno, 1 reintento ante `ChartError`, `_explain`) se ejecuta **sin
cambios** y `run_tool` corre sobre el CSV real.

Aislamiento verificado el 2026-10-29 (sonnet 4.6, ~594 tokens de entrada) con:
`claude -p --model claude-sonnet-4-6 --system-prompt <prompt> --tools "" --strict-mcp-config
--setting-sources local --no-session-persistence --exclude-dynamic-system-prompt-sections
--output-format json`, cwd en un directorio vacío fuera del repo y `CLAUDE_HEADLESS_TICKET` definido.
El modelo recibió: el prefijo fijo del harness ("You are a Claude agent, built on Anthropic's Claude
Agent SDK.") + nuestro prompt, y un recordatorio de entorno (cwd, plataforma, modelo, **fecha del
día**, email de la cuenta). Sin CLAUDE.md, sin mensajes previos, sin tools. **No usar `--bare`**:
fuerza auth por `ANTHROPIC_API_KEY` (gasta crédito). **No usar `--fork-session`**: hereda la
conversación de la sesión y contamina el contexto.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

Ninguna (usa `run_pregunta.py --ronda 02` de HANK-TECH-183, ya `done`).

## Tareas

- [ ] `scripts/simular_pregunta.py` (mismos flags que `run_pregunta.py`: `--ronda`, `--id`,
      `--variant`, `--out-dir`, `--dry-run`) que antes de llamar al flujo de `run_pregunta`
      reemplaza `chatbot.agent.get_client` por `ClaudeCLIClient` (reusar funciones de
      `run_pregunta.py`; no duplicar armado/escritura del fragmento).
- [ ] `ClaudeCLIClient.messages.create(...)`:
      - `system` → `--system-prompt`; si hay `tools`, se anexa al system prompt el catálogo
        (`tool_schemas()` en JSON) y la instrucción de elegir a lo sumo una tool.
      - `messages` (incluye turnos `assistant` con `tool_use` y `user` con `tool_result`/`is_error`)
        → serializados en un único prompt de texto, en orden y legibles.
      - Con `tools`: `--json-schema` `{tipo: "tool_use"|"text", name, input, text}`; sin `tools`
        (paso `_explain`): respuesta de texto.
      - Devuelve un objeto con `.content` = bloques `SimpleNamespace(type="text", text=...)` o
        `SimpleNamespace(type="tool_use", id=<uuid>, name, input)`, compatible con `answer_trace`.
      - Subproceso con los flags verificados arriba, `cwd` en un tempdir vacío, timeout, y
        `--model` = `config.LLM_MODEL`. Error del CLI (exit != 0, `is_error`) → excepción (el
        fragmento queda `status: error`, como en `run_pregunta.py`).
- [ ] El fragmento agrega `"modo": "simulado_claude_p"` (y `model` se mantiene) para que nunca se
      confunda con una corrida real; `build_respuestas.py` y `importar_fragmentos_ronda.py` lo
      propagan (`importar_fragmentos_ronda.py` agrega `modo` a `TRACE_KEYS`) y `02-respuestas.md` y el `.docx` lo indican en el header si algún fragmento lo trae.
- [ ] Tests con el subproceso mockeado: tool_use OK, reintento por `ChartError` (dos llamadas,
      la segunda ve el error serializado), `no_tool`, error del CLI → `status: error`.
- [ ] Prueba real con `--ronda 02 --id P01` (una sola pregunta) y mostrar el fragmento.
- [ ] Entrada en CHANGELOG.md → [Sin publicar] → ### Added

## Criterios de aceptación

- `answer_trace` y `src/chatbot/**` sin modificar.
- `python3 -m pytest -q` sin fallos nuevos (los 3 preexistentes de `test_auditoria_preguntas.py` no cuentan).
- P01 real produce un fragmento válido con `modo: simulado_claude_p` sin consumir crédito de API.

## Precisiones de la revisión

- Verificado: `chatbot.agent` importa `get_client` por nombre (`from .llm import get_client`,
  `src/chatbot/agent.py:7`) → el reemplazo va sobre `chatbot.agent.get_client` (no sobre
  `chatbot.llm`). `tool_schemas()` vive en `src/chatbot/charts/registry.py:26`; `config.LLM_MODEL`
  default `claude-sonnet-4-6` (`src/chatbot/config.py:11`).
- Reuso de `run_pregunta.py`: `main(argv)` (línea ~176), `_run_variant` (línea 117, ya captura
  excepciones → `status: "error"`) y `_write_fragment` (línea 157). El simulador puede ser un
  wrapper que parchea `get_client` y llama `run_pregunta.main(argv)`; para agregar `"modo"` sin
  duplicar, envolver `run_pregunta._write_fragment` (o `_run_variant`) con monkeypatch que setee
  `fragment["modo"] = "simulado_claude_p"` antes de escribir.
- **Crítico — auth de suscripción:** `src/chatbot/config.py:8` hace `load_dotenv(.env)`, que deja
  `ANTHROPIC_API_KEY` en `os.environ`. El subproceso `claude -p` debe correr con un `env` **sin**
  `ANTHROPIC_API_KEY` ni `ANTHROPIC_AUTH_TOKEN` (y con `CLAUDE_HEADLESS_TICKET` definido); si no,
  el CLI puede autenticarse con la key de API y gastar crédito (o fallar con `credit balance too low`).
  Agregar un test que verifique que el `env` pasado a `subprocess.run` no contiene esas variables.
- **Importador:** `scripts/importar_fragmentos_ronda.py:34` copia solo `TRACE_KEYS`
  (`calls, summary, explanation, status, model, csv_rows, traceback, error_fatal`): `modo` se
  perdería en la corrida de auditoría. Agregar `"modo"` a `TRACE_KEYS` (se suma a `writes`).
- `build_respuestas.py` valida `REQUIRED_KEYS` (línea 30) por subconjunto: un campo extra no rompe.
  Header de ronda 02 en líneas ~157-172: agregar una línea "Respuestas simuladas con `claude -p`
  (HANK-ADR-043)" cuando algún fragmento trae `modo`. Mismo aviso en el título/intro del `.docx`
  (`scripts/graficos_respuestas.py`, `build_markdown`, línea 78) — se suma a `writes`.
- `--json-schema` con `--output-format json`: verificar en la prueba real en qué campo del JSON de
  salida llega la respuesta estructurada (`structured_output` vs `result`) y parsear ese; flags de
  aislamiento verificados el 2026-10-29 con `claude` 2.1.292.

## Fuera de alcance

Correr la ronda completa (HANK-TECH-187); paridad exacta con la API (ver limitaciones en HANK-ADR-043).

## Tickets relacionados

- Plan: HANK-PLAN-001 (origen: sesion:20261027-V01_ronda3_preguntas_tasas_crecimiento, ticket:HANK-TECH-187)
- ADR: HANK-ADR-043
- Bloquea: HANK-TECH-187
