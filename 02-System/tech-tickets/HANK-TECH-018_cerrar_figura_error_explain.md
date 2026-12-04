---
domain: tech
type: tech-ticket
discovered_from: sanity-2026-09-03
---

# HANK-TECH-018 — Cerrar la figura matplotlib cuando `_explain` lanza

## Objetivo

Garantizar que la figura creada por `run_tool` se cierre siempre, incluso cuando la
generación de la explicación falla, evitando una fuga de figuras en el camino de error.

## Contexto

En `src/chatbot/agent.py`, `run_tool` crea `fig` (línea 42) y a continuación `answer()`
llama a `_explain(...)` (línea 61). Si `_explain` lanza —por ejemplo
`RuntimeError("Claude no devolvió texto en la explicación.")` u otra excepción del SDK—,
`answer()` propaga la excepción sin cerrar `fig`.

En `app.py` el `plt.close(fig)` está en el bloque `finally` del `else` (línea 81), que
solo corre si `answer()` retornó con éxito. Si `answer()` lanza, ese bloque nunca ejecuta
y `fig` queda abierta, acumulando handles de matplotlib entre requests.

HANK-TECH-008 (done) resolvió la fuga en el happy path. Este ticket cubre el path de error de
`_explain`.

La corrección aprobada: envolver la llamada a `_explain` dentro de `answer()` con
`try/finally` que llame a `plt.close(fig)` si `_explain` lanza.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- Ninguna.

## Alcance

Modificar únicamente `src/chatbot/agent.py`, en el bloque que llama a `_explain` dentro
del loop de `answer()` (líneas 61-62).

## Tareas

- [ ] En `answer()`, envolver la llamada a `_explain` en un `try/finally`:

  ```python
  try:
      explanation = _explain(client, system, messages, resp.content, tool_use, summary)
  except Exception:
      plt.close(fig)
      raise
  return fig, explanation
  ```

- [ ] Verificar que `matplotlib.pyplot as plt` ya está importado en `agent.py` (si no,
      agregarlo).
- [ ] Agregar un test en `tests/` que mockee `_explain` para que lance, luego verifique
      que `plt.get_fignums()` está vacío tras la excepción.

## Criterios de aceptación

- Cuando `_explain` lanza, la figura creada por `run_tool` se cierra antes de que la
  excepción se propague.
- `plt.get_fignums()` está vacío inmediatamente después de que `answer()` lanza por fallo
  en `_explain`.
- El happy path no cambia: `answer()` sigue retornando `(fig, explanation)` normalmente
  cuando `_explain` tiene éxito.
- `pytest -q` pasa, incluyendo el test nuevo de fuga.

## Validación esperada

El test nuevo debe estructurarse aproximadamente así:

```python
def test_no_figure_leak_on_explain_error(monkeypatch):
    import matplotlib.pyplot as plt
    # mockear run_tool para que devuelva una figura real
    # mockear _explain para que lance RuntimeError
    with pytest.raises(RuntimeError):
        answer(...)
    assert plt.get_fignums() == []
```

## Fuera de alcance

- El happy path de cierre de figuras (ya cubierto por HANK-TECH-008).
- Endurecer los errores de `charts.py` (ver HANK-TECH-019).
- Tests completos de `agent.py` con mocks del SDK (ver HANK-TECH-011).
