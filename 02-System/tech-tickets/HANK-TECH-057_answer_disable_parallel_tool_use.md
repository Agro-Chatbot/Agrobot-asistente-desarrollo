---
domain: tech
type: tech-ticket
discovered_from: demo-loop-agentico
---

# HANK-TECH-057 — `answer()` rompe con HTTP 400 ante `tool_use` en paralelo

## Objetivo

Evitar que `answer()` en `src/chatbot/agent.py` falle con `invalid_request_error` cuando el
modelo emite varios `tool_use` en un mismo turno, agregando
`disable_parallel_tool_use: True` al `tool_choice` en ambos intentos.

## Contexto

El loop de `answer()` (y `_explain`) asume UN solo bloque `tool_use` por respuesta: toma
`next((b for b in resp.content if b.type == "tool_use"), None)` (línea ~61) y arma un único
`tool_result`. Cuando el modelo Sonnet devuelve DOS `tool_use` en el mismo turno, el turno
siguiente incluye solo un `tool_result` y la API rechaza la request con:

```
invalid_request_error: tool_use ids were found without tool_result blocks immediately after
```

Observado real con preguntas de soporte animal (ej. "¿cuánta materia seca produce por día el
campo natural?"), donde el modelo emitió `bar_chart` + `soporte_animal` en paralelo.

`answer_trace` ya resolvió esto: su `tool_choice` incluye `disable_parallel_tool_use: True`
en ambas ramas (`src/chatbot/agent.py` líneas ~121–124, con el comentario que lo explica).
`answer()` (línea 57) todavía usa `{"type": "any"} / {"type": "auto"}` sin ese flag. El fix
es replicar el mismo patrón en producción.

Descubierto durante el trabajo de demo del loop agéntico
(`scripts/demo_preguntas.py` / `docs/preguntas/00-preguntas_respondidas.md`). No bloquea ese trabajo:
ya está mitigado en `answer_trace`.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- Ninguna (fix autocontenido en `src/chatbot/agent.py`).

## Tareas

- [ ] En `answer()` (`src/chatbot/agent.py`, línea ~57), agregar `disable_parallel_tool_use: True`
      al `tool_choice` en ambos intentos, replicando el patrón de `answer_trace`:
  ```python
  tool_choice=(
      {"type": "any", "disable_parallel_tool_use": True} if attempt == 0
      else {"type": "auto", "disable_parallel_tool_use": True}
  ),
  ```
- [ ] Agregar/ajustar un test en `tests/test_agent.py` con mock del SDK que verifique que
      `answer()` pasa `disable_parallel_tool_use: True` en el `tool_choice`.
- [ ] Correr `pytest -q` para confirmar que no hay regresiones.

## Criterios de aceptación

- `answer()` pasa `disable_parallel_tool_use: True` en el `tool_choice` de ambos intentos.
- El comportamiento del happy path (un solo `tool_use`) no cambia.
- `pytest -q` pasa sin nuevas fallas.

## Fuera de alcance

- Rediseñar `answer()`/`_explain()` para manejar múltiples `tool_use` (el diseño del MVP es
  un gráfico por respuesta; se fuerza serial, no se soporta paralelo).
- Cambios en `answer_trace` (ya tiene el flag).
- La resiliencia de `_explain` ante texto vacío (ver HANK-TECH-058).

## Tickets relacionados

- Descubierto durante: trabajo de demo del loop agéntico.
- Relacionado: HANK-TECH-006 (`tool_choice=any` en `answer`), HANK-TECH-021 (`tool_use is None`).
