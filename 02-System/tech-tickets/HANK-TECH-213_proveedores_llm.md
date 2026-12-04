---
domain: tech
type: tech-ticket
---

# HANK-TECH-213 — Proveedores de LLM intercambiables (Gemini, Groq, OpenRouter, OpenAI-compatible)

## Objetivo

Elegir el proveedor con `LLM_PROVIDER` en `.env` (`anthropic` por defecto; `gemini`, `groq`,
`openrouter`, `openai_compat`) sin tocar `agent.py`: un adaptador imita `client.messages.create`
de Anthropic, incluido tool use.

## Contexto

Commit del fork `46abb3e` (`src/chatbot/llm_openai.py`, `config.PROVIDERS`, `llm.get_client`,
`tests/test_llm_openai.py`), referencia en `/private/tmp/claude-501/-Users-mac-Asistente-04-Proyectos-Chatbot-Hank-agro/ee6f2568-232e-4e41-82f0-236a0b38faaf/scratchpad/fork/repo` (si no está: `gh repo clone danielkolod/AgroBot-Hank` en un directorio temporal). Decisión en HANK-ADR-049, que supersede a
HANK-ADR-004. Nuestro `llm.py` tiene además el autolog de MLflow (HANK-ADR-048, HANK-TECH-210), que
hay que conservar. El `add_observer`/`create_message` del fork **no** se porta (lo cubre MLflow).
`agent.py` llama a `client.messages.create` en 4 lugares y lee `resp.content` (bloques `text`/`tool_use`),
`resp.stop_reason` y `resp.usage`: el adaptador tiene que devolver objetos con esa forma.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

Ninguna

## Tareas

- [ ] `config.py`: `LLM_PROVIDER`, `PROVIDERS` (key_env, base_url, modelo sugerido), `LLM_MODEL` con
      default por proveedor (anthropic sigue en `claude-sonnet-4-6`), `LLM_BASE_URL` para `openai_compat`.
- [ ] `llm_openai.py`: `OpenAICompatClient` con `.messages.create(**kwargs)` que traduce system, mensajes
      (incluidos `tool_use`/`tool_result`), `tools` y `tool_choice` al formato OpenAI y la respuesta de vuelta.
- [ ] `llm.py`: `get_client()` por proveedor con errores claros (proveedor desconocido, falta key,
      falta base_url); MLflow autolog sin cambios (solo traza Anthropic: documentarlo).
- [ ] `pyproject.toml`: `openai>=1.0` como extra opcional `proveedores` (import diferido en `get_client`).
- [ ] `.env.example`: variables nuevas comentadas.
- [ ] `tests/test_llm_openai.py`: traducción ida y vuelta de mensajes, tools y tool_use con un cliente
      OpenAI falso; `get_client` con proveedor desconocido y sin key.
- [ ] Entrada en CHANGELOG.md → [Sin publicar] → ### Added

## Criterios de aceptación

- Sin `LLM_PROVIDER` en `.env`, el comportamiento es idéntico al actual (mismo cliente Anthropic, MLflow igual).
- `pytest -q tests/test_llm_openai.py` pasa sin red ni el paquete `openai` real (fake o skip si no está instalado).
- La suite completa no suma fallos a los 3 previos (HANK-TECH-189).

## Precisiones de la revisión

- **El agente no lee `resp.stop_reason` ni `resp.usage`** (verificado con grep en `src/` y en
  `scripts/run_pregunta.py`/`run_modelo.py`). Solo usa `resp.content` con bloques `type`,
  `text`, `id`, `name` e `input`. Igual conviene devolverlos, como hace el fork, por si se usan
  después; no es un criterio de aceptación.
- **El agente reenvía `resp.content` tal cual** en el siguiente turno
  (`messages.append({"role": "assistant", "content": resp.content})`, `agent.py:120/200/330`).
  `convert_messages` tiene que aceptar los bloques `SimpleNamespace` que devuelve el propio
  adaptador, además de los dicts: el `_get` del fork ya cubre los dos casos. Los `tool_result`
  los arma `_tool_result_msg` (`agent.py:289`) con `content: str` y a veces `is_error: True`.
  En OpenAI no hay `is_error`, así que se puede anteponer "ERROR: " al contenido.
- **`tool_choice` en uso:** `{"type":"auto","disable_parallel_tool_use":True}` y `{"type":"none"}`
  (`agent.py:102/178/265/316`). Se traduce a `"auto"`/`"none"`. `disable_parallel_tool_use` se
  ignora, porque el adaptador conserva solo la primera tool call, igual que el fork.
- **No existe `sql_agent.py` en este repo.** Los tests del fork que importan
  `chatbot.sql_agent.sql_tool_schemas` y `test_agente_sql_completo_sobre_el_adaptador` se adaptan:
  `chatbot.charts.tool_schemas()` (`charts/registry.py:40`) más
  `chatbot.agent.CONSULTAR_SQL_SCHEMA`, y el test end-to-end usa `agent.answer(...,
  warehouse=Warehouse.from_datasets(...))` con el cliente falso.
- **`openai` no está instalado en `.venv`** (`ModuleNotFoundError`). `OpenAICompatClient(client=fake)`
  no lo importa, así que los tests corren sin el paquete y sin red. El import queda diferido
  dentro de `__init__` cuando `client is None`.
- **`LLM_MODEL` y el proveedor:** el `.env` local fija `LLM_MODEL`. Si alguien pone
  `LLM_PROVIDER=gemini` y deja `LLM_MODEL=claude-sonnet-4-6`, falla. `.env.example` tiene que
  avisar que `LLM_MODEL` se cambia o se borra al cambiar de proveedor. Sin `LLM_MODEL`, el default
  es el del proveedor; con `anthropic` sigue siendo `claude-sonnet-4-6`.
- **Compatibilidad a conservar:** `agent.py` sigue haciendo `from .llm import get_client`, porque
  los tests (`monkeypatch.setattr("chatbot.agent.get_client", ...)`) y `scripts/simular_pregunta.py`
  parchean ese nombre. `agent.py` no entra en `writes`.
- **Referencia del fork:** el clon en el scratchpad de la sesión puede desaparecer. Si falta, usar
  `gh repo clone danielkolod/AgroBot-Hank <dir temporal>`. Los archivos son
  `src/chatbot/llm_openai.py`, `src/chatbot/llm.py`, `src/chatbot/config.py` y
  `tests/test_llm_openai.py`.

## Fuera de alcance

- Probar contra proveedores reales (manual, solo si el usuario tiene key). Trazas MLflow para otros proveedores.

## Tickets relacionados

- Relacionado: HANK-ADR-049 (supersede HANK-ADR-004), HANK-ADR-048, HANK-TECH-210.
