# HANK-PLAN-004 — Contexto conversacional multi-turno en el chat

Sesión: `20261121-V01_contexto_conversacional_chat` · S-196 · `/construir`

## Contexto

Hoy cada consulta del chat llega sola al LLM: `agent.answer` arma `messages = [{"role": "user", "content": query}]` (`src/chatbot/agent.py:23`). El historial existe solo para mostrarse en pantalla (`st.session_state.history`, `app.py:37`), así que un seguimiento como "¿y en 2023?" o "ahora por lote" no tiene a qué referirse. El usuario quiere que, dentro de una misma sesión del navegador, el agente reciba los turnos previos.

Decisiones tomadas con el usuario:
- **Alcance:** solo multi-turno dentro de la sesión del navegador. Sin persistencia en disco ni entre recargas.
- **Contenido de cada turno previo:** la pregunta, la explicación y una línea con la tool y los parámetros usados.
- **Ventana:** los últimos 5 turnos.

## Gap

1. `answer()` no acepta historial y no expone qué tool usó.
2. El system prompt no le explica al agente cómo interpretar los seguimientos.
3. `app.py` no le pasa el historial a `answer()`.
4. `CLAUDE.md` declara "memoria conversacional avanzada" fuera de alcance. Hace falta una ADR que habilite el multi-turno básico.

## Estrategia

- **Mensajes previos como texto plano.** El historial se convierte en pares `user`/`assistant`, sin reenviar bloques `tool_use`/`tool_result`. Eso evita IDs huérfanos y mantiene bajo el costo.
  - El turno assistant lleva la explicación más una línea `[Gráfico generado: bar_chart · x=Lote, y=tasa, agg=mean]`, o nada si no hubo tool.
- **Cambio de firma de `answer`.** Pasa a ser `answer(query, df, schema, history=None)` y devuelve `(fig, text, tool_call)`, donde `tool_call` es `{"name", "input"}` o `None`.
  - Se trunca a los últimos `MAX_HISTORY_TURNS = 5` en `agent.py`.
  - El reintento por `ChartError` y `_explain` siguen igual: operan sobre la lista ya prefijada con el historial.
- **`answer_trace` no cambia.** Las corridas batch son de una sola pregunta.
- **Nueva sección `prompt/conversacion.py`.** Indica cómo usar los turnos previos:
  - resolver referencias ("eso", "y en 2023", "ahora por lote") heredando los filtros y columnas del último gráfico salvo que el usuario los cambie;
  - si la referencia es ambigua, preguntar.
- **`app.py`.** Guarda `tool_call` en cada item del historial y pasa `st.session_state.history` a `answer()`. Los turnos fallidos no se guardan, como hoy, así que los pares quedan alternados.

## Tickets

| ID | Título | Prio | depends_on | writes | Criterio de aceptación |
|---|---|---|---|---|---|
| HANK-TECH-204 | `answer()` acepta historial multi-turno y devuelve la tool usada | P1 | — | `src/chatbot/agent.py`, `tests/test_agent.py`, `tests/test_agent_explain_leak.py`, `tests/test_agent_historial.py` | Con `history` de 7 turnos, los `messages` del primer `create` traen los últimos 5 pares más la consulta, y el assistant incluye la línea de tool; sin `history` el comportamiento es idéntico; la suite pasa |
| HANK-TECH-205 | Sección de prompt para interpretar seguimientos | P1 | — | `src/chatbot/prompt/conversacion.py`, `src/chatbot/prompt/__init__.py`, `tests/test_prompt.py` | `system_prompt()` incluye la sección de seguimientos; test que lo verifica |
| HANK-TECH-206 | El chat Streamlit pasa el historial al agente; actualizar alcance en CLAUDE.md | P1 | HANK-TECH-204 | `app.py`, `CLAUDE.md` | Una segunda pregunta "¿y en 2023?" recibe el turno previo; los items del historial guardan `tool_call`; CLAUDE.md refleja el nuevo alcance citando la ADR |

ADR: **HANK-ADR-046**, "Multi-turno básico en el chat: historial de sesión como texto + tool usada, ventana de 5 turnos". Amplía el alcance del MVP; no supersede ninguna ADR.

## Olas esperadas

- Ola 1: HANK-TECH-204 y HANK-TECH-205 (writes disjuntos).
- Ola 2: HANK-TECH-206.

`CHANGELOG.md` se comparte vía `SHARED_FILES`.

## Fuera de alcance

- Persistir el historial entre recargas (HANK-TECH-026/025 siguen aparte).
- Botón "nueva conversación".
- Multi-turno en `answer_trace` y en las corridas de preguntas.

## Verificación

- `python -m pytest -q`: la suite completa pasa, incluidos los tests nuevos de historial y prompt.
- Manual: `.venv/bin/streamlit run app.py`.
  1. Preguntar "¿Cuál es la tasa de crecimiento promedio por lote?".
  2. Después preguntar "¿y solo para la campaña 2023?". El gráfico nuevo debería mantener el agrupamiento por lote y filtrar 2023.
  3. Recargar la página. El historial se reinicia, como se espera.
