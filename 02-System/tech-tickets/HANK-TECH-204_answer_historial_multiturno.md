---
domain: tech
type: tech-ticket
---

# HANK-TECH-204 — `answer()` acepta historial multi-turno y devuelve la tool usada

## Objetivo

Que `agent.answer` reciba los turnos previos de la conversación y los mande al LLM como contexto, y que exponga qué tool y parámetros usó para que el llamador pueda guardarlos en el historial.

## Contexto

Hoy `answer()` arma `messages = [{"role": "user", "content": query}]` (`src/chatbot/agent.py`), así que un seguimiento ("¿y en 2023?") no tiene referencia. Decisión en HANK-ADR-046: historial como texto plano (pregunta + explicación + línea de tool), ventana de 5 turnos. Plan: HANK-PLAN-004.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- Ninguna.

## Tareas

- [ ] Constante `MAX_HISTORY_TURNS = 5` en `agent.py`.
- [ ] Firma `answer(query, df, schema, history=None)`. `history` es una lista de dicts `{"query": str, "text": str, "tool_call": {"name", "input"} | None}` (los items de `st.session_state.history`; ignorar claves extra como `img_bytes`).
- [ ] Helper `_history_messages(history)`: toma los últimos `MAX_HISTORY_TURNS` items y devuelve pares `{"role": "user", "content": query}` / `{"role": "assistant", "content": text + línea}`, donde la línea es `\n\n[Gráfico generado: <name> · k=v, k=v]` si hubo `tool_call` (nada si no). Saltear items sin `query` o sin `text`.
- [ ] `messages = _history_messages(history) + [{"role": "user", "content": query}]`; el reintento por `ChartError` y `_explain` siguen igual.
- [ ] `answer` devuelve `(fig, text, tool_call)`: `tool_call = {"name": tool_use.name, "input": dict(tool_use.input)}` de la llamada exitosa; `None` cuando responde sin tool.
- [ ] Actualizar `tests/test_agent.py` al nuevo retorno de 3 elementos (desempaquetados `fig, text = answer(...)` en las líneas 85, 124, 179 y 231).
- [ ] `tests/test_agent_historial.py`: (a) sin history los `messages` del primer `create` son solo la consulta; (b) con 7 turnos se mandan los últimos 5 pares + consulta, alternados; (c) la línea de tool aparece en el assistant con los parámetros; (d) turno sin tool no agrega línea; (e) retorno incluye `tool_call`.
- [ ] Entrada en CHANGELOG.md → [Sin publicar] → ### Changed

## Criterios de aceptación

- Con `history` de 7 turnos, los `messages` del primer `client.messages.create` contienen los últimos 5 pares user/assistant más la consulta actual, y el texto assistant incluye la línea de tool cuando corresponde.
- Sin `history` el comportamiento es idéntico al actual (salvo el tercer elemento del retorno).
- `python -m pytest -q` pasa completo.

## Precisiones de la revisión

- Verificado: `answer` está en `src/chatbot/agent.py:17` y arma `messages` en la línea 23; `MAX_TOKENS`/`MAX_RETRIES` en las líneas 9-10 (sumar `MAX_HISTORY_TURNS` ahí). `answer_trace` (línea 76) no se toca.
- Llamadores reales de `answer()`: `app.py:72` (lo adapta HANK-TECH-206) y `tests/test_agent.py` (líneas 85, 124, 179, 231 desempaquetan 2 valores; 157, 203, 267 están dentro de `pytest.raises` y no desempaquetan). Ningún script de `scripts/` llama a `answer()`.
- `tests/test_agent_explain_leak.py:69` llama a `answer()` dentro de `pytest.raises` sin desempaquetar: no requiere cambios; se quitó de la tarea y de `writes`.
- Formato de la línea de tool: valores `str` tal cual, el resto (listas, dicts como `filters`) con `json.dumps(v, ensure_ascii=False)`; mismo literal `[Gráfico generado: ...]` que usa la sección de prompt de HANK-TECH-205.
- Test de historial: leer los `messages` del primer `create` desde `mock_client.messages.create.call_args_list[0].kwargs["messages"]` (patrón de `tests/test_agent.py:234`). En el camino feliz la lista no se muta después del primer `create`; en un test con reintento por `ChartError` sí se muta (se le hace append), así que copiar o asertar solo sobre el prefijo.
- Ventana de rotura: entre que cierra este ticket y cierra HANK-TECH-206, `app.py:72` (`fig, text = answer(...)`) falla con `ValueError` por el tercer valor. La ola 2 lo resuelve; si HANK-TECH-206 queda `blocked`, el chat no funciona hasta destrabarlo.

## Fuera de alcance

- `answer_trace` (no cambia).
- `app.py` (HANK-TECH-206).
- Persistencia del historial.

## Tickets relacionados

- Bloquea: HANK-TECH-206
- Relacionado: HANK-TECH-205, HANK-ADR-046, HANK-PLAN-004
