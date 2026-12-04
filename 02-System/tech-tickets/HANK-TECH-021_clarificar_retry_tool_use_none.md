---
domain: tech
type: tech-ticket
discovered_from: sanity-2026-09-03
---

# HANK-TECH-021 — Clarificar el error cuando `tool_use is None` en `answer()`

## Objetivo

Distinguir en `answer()` el caso "Claude respondió texto sin elegir ninguna tool" del caso
"params inválidos tras varios intentos", emitiendo mensajes de error diferentes para cada
uno en lugar de colapsar ambos en el `RuntimeError` genérico final.

## Contexto

`src/chatbot/agent.py:38-39`:

```python
tool_use = next((b for b in resp.content if b.type == "tool_use"), None)
if tool_use is None:
    continue
```

En el intento 0 (con `tool_choice={"type": "any"}`) esto no debería ocurrir. En el intento 1
(con `tool_choice={"type": "auto"}`) Claude puede responder solo texto si el retry no fuerza
tool use. El `continue` silencioso agota el loop y termina en el `RuntimeError` genérico
`"No se pudo generar un gráfico válido tras varios intentos."`, que mezcla dos causas distintas:
parámetros inválidos rechazados vía `ChartError` y el modelo respondiendo directamente con texto.

La corrección aprobada: detectar el caso `tool_use is None` explícitamente e interrumpir con un
mensaje específico, en vez de hacer `continue` silencioso.

## Prioridad

`P3 — Mejora futura`

## Dependencias

- Ninguna.

## Alcance

Únicamente `src/chatbot/agent.py`, en el bloque `if tool_use is None` dentro del loop de
`answer()` (línea 38-39).

## Tareas

- [ ] Reemplazar el `continue` silencioso del caso `tool_use is None` por una lógica que
      distinga el intento:

  ```python
  if tool_use is None:
      raise RuntimeError(
          "El modelo respondió con texto en vez de elegir una tool de graficado. "
          "Intentá reformular la pregunta de forma más específica."
      )
  ```

  Dado que en el intento 0 `tool_choice={"type": "any"}` hace que este caso sea teóricamente
  imposible, y en el intento 1 `tool_choice={"type": "auto"}` puede producirlo, la solución
  más simple es lanzar inmediatamente con ese mensaje específico en vez de continuar el loop.

- [ ] Correr `pytest -q` para confirmar que no hay regresiones.

## Criterios de aceptación

- Cuando Claude responde con texto puro (sin `tool_use`), el error resultante identifica
  ese caso con un mensaje específico (no el genérico `"No se pudo generar un gráfico válido"`).
- El mensaje genérico `"No se pudo generar un gráfico válido tras varios intentos."` queda
  reservado solo para el agotamiento por `ChartError` reiterado.
- `pytest -q` pasa sin nuevas fallas.

## Validación esperada

```python
# En un test con mock del SDK que retorna solo texto (sin tool_use):
with pytest.raises(RuntimeError, match="respondió con texto"):
    answer(query, df, schema)
```

## Fuera de alcance

- Cambiar la política de `tool_choice` entre intentos (se mantiene `any` en intento 0,
  `auto` en intento 1).
- Tests completos de `agent.py` con mocks del SDK (ver HANK-TECH-011).
