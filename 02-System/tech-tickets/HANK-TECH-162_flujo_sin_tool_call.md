---
domain: tech
type: tech-ticket
discovered_from: 20260914-V01_workflow_auditoria_y_chatbot_template
---

# HANK-TECH-162 — Flujo sin tool call: `tool_choice=auto`, `answer()` devuelve `(None, texto)` y `app.py` lo renderiza

## Objetivo

Permitir que el agente responda **sin generar un gráfico** cuando corresponde (pedir una aclaración,
declarar que el dato no existe), en lugar de fallar con `RuntimeError` y mostrar "Ocurrió un error".

## Contexto

Decisión: **HANK-ADR-037** (`02-System/decisions/HANK-ADR-037_respuestas_sin_tool_call.md`).

Estado actual (`src/chatbot/agent.py`):
- `answer` (L45-96): `tool_choice={"type": "any"}` en el intento 0 y `{"type": "auto"}` en el retry;
  si no hay bloque `tool_use` lanza `RuntimeError(f"Claude respondió con texto en lugar de generar
  un gráfico: {text}")` (L65). **No** pasa `disable_parallel_tool_use`.
- `answer_trace` (L99-189): mismo loop pero con `disable_parallel_tool_use: True` y devolviendo
  `status: "no_tool"` en vez de lanzar.
- `app.py` (L71-80): `except RuntimeError` → mensaje acotado; el usuario ve un error.

Es decir, hoy el sistema hace **imposible** abstenerse o pedir una aclaración: HANK-TECH-149 (placeholders
tipo "lote X") y HANK-TECH-150 (HANK-ADR-033, preguntas climáticas) dependen de este ticket.

**Importante:** `scripts/run_modelo.py` corre el golden set vía `answer_trace`. Si el cambio se hace
solo en `answer()`, la corrida de verificación (HANK-TECH-164) **no mide** el comportamiento nuevo. Por
eso el ticket toca las dos funciones.

- **Origen:** refinamiento de las capacidades faltantes de la auditoría `20260914-185756`
  (sesión `20260914-V01_workflow_auditoria_y_chatbot_template`, 2026-09-15).
- **Esfuerzo estimado:** M.
- **`writes`:** `src/chatbot/agent.py`, `app.py`, `tests/test_agent.py`, `CHANGELOG.md`.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- HANK-TECH-159 — **serialización de escritura** (ambos tocan `src/chatbot/agent.py`).

## Tareas

1. `answer`: `tool_choice={"type": "auto", "disable_parallel_tool_use": True}` en **ambos** intentos.
   Si la respuesta no trae `tool_use` pero sí texto, devolver `(None, texto)`. Si no trae ni
   `tool_use` ni texto, seguir lanzando `RuntimeError` (ese sí es un fallo real); mantener el
   mensaje actual de "No se pudo generar un gráfico válido tras varios intentos" para el caso de
   `ChartError` agotado.
2. `answer_trace`: agregar `disable_parallel_tool_use: True` también al intento 0 (hoy ya lo tiene) y
   verificar que el camino `status: "no_tool"` siga devolviendo el texto en `explanation`.
3. `app.py`: cuando `fig is None`, renderizar solo el texto (sin `st.image`), guardar
   `img_bytes=None` en `st.session_state.history` y tolerar `None` al re-renderizar el historial. No
   escribir `output/ultimo_grafico.png` en ese caso.
4. `tests/test_agent.py`: reemplazar `test_answer_no_tool_use_raises` por
   `test_answer_no_tool_use_devuelve_texto_sin_figura` (devuelve `(None, "…")`) y
   `test_answer_no_tool_use_sin_texto_raises` (sin texto → `RuntimeError`). Agregar un test que
   verifique que `messages.create` se llamó con `tool_choice` `auto` y `disable_parallel_tool_use`
   en la **primera** llamada (`call_args_list[0].kwargs`; la segunda llamada, `_explain`, no lleva
   `tool_choice`).
5. `.venv/bin/pytest -q`; entrada en `CHANGELOG.md`.

## Criterios de aceptación

- `.venv/bin/python -c "src=open('src/chatbot/agent.py').read(); assert '\"type\": \"any\"' not in src, 'quedó tool_choice any'; assert src.count('disable_parallel_tool_use') >= 2; print('ok')"`.
- `grep -c "fig is None\|if fig:" app.py` ≥ 1 (rama de render sin figura).
- `.venv/bin/pytest -q tests/test_agent.py` verde, con los dos tests nuevos y sin
  `test_answer_no_tool_use_raises`.
- `.venv/bin/pytest -q` verde completo; entrada en `CHANGELOG.md` con `HANK-TECH-162`.

## Fuera de alcance

- Escribir las reglas de prompt que deciden *cuándo* abstenerse (HANK-TECH-149, HANK-TECH-150).
- Cambiar `_explain`, `charts` o `data`.
- Implementar memoria conversacional o multi-turno.

## Tickets relacionados

- Depende de: HANK-TECH-159. Bloquea: HANK-TECH-149, HANK-TECH-150.
- Relacionado: HANK-ADR-037, HANK-ADR-033, HANK-TECH-057, HANK-TECH-058.

## Reglas comunes

- Agregar la entrada de este ticket en `CHANGELOG.md` bajo `## [Sin publicar]` (categoría que
  corresponda), en una línea, con el id del ticket. Otros tickets corren en paralelo y también
  escriben `CHANGELOG.md`: editar con `Edit` insertando la línea, sin reescribir el archivo entero.
- No modificar archivos fuera de la lista `writes` registrada para este ticket en
  `02-System/tickets.json`.
- `TEST_CMD=.venv/bin/pytest -q`; `BUILD_CMD=python -m compileall src`. Ambos deben salir 0 al
  terminar.
- **No invocar `claude` ni la API de Anthropic durante la implementación**: los tests corren sin
  red. La verificación contra las preguntas `M0xx` del golden set se concentra en HANK-TECH-164.

