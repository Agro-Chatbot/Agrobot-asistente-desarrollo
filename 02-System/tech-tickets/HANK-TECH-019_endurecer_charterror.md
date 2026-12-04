---
domain: tech
type: tech-ticket
discovered_from: sanity-2026-09-03
---

# HANK-TECH-019 — Endurecer `charts.py`/`data.py`: convertir errores de runtime a `ChartError`

## Objetivo

Que los errores previsibles de graficado y resumen de datos se manifiesten como `ChartError`
(recuperables vía el retry del agente) en vez de escapar como excepciones genéricas que
llegan a la UI como error inesperado.

## Contexto

El loop de `answer()` solo reintenta ante `ChartError`. Cuatro casos previsibles hoy escapan
como `ValueError`, `TypeError` o producen `NaN` silencioso, rompiendo la recuperación.

**Caso 1 — `pie_chart` con valores negativos (`charts.py` línea 105):**
`grouped.plot.pie(autopct=...)` lanza `ValueError` cuando los valores suman negativo o hay
negativos. Matplotlib no gestiona pesos negativos en pie. Hoy ese `ValueError` escapa de
`pie_chart` sin convertirse a `ChartError`.

**Caso 2 — `scatter_plot` correlación NaN (`charts.py` línea 86):**
`df[[x, y]].corr().iloc[0, 1]` produce `NaN` cuando una columna tiene varianza cero (todos
los valores iguales) o muy pocos datos. El summary manda `"nan"` a Claude. Hay que chequearlo
con `pd.notna` antes de formatearlo.

**Caso 3 — `run_tool` con params inesperados (`charts.py` línea 197):**
`TOOLS[name]["fn"](df, **params)` lanza `TypeError` si `params` tiene una clave que la
función no acepta (input inesperado de Claude). Ese `TypeError` escapa de `run_tool` sin
convertirse en `ChartError` recuperable.

**Caso 4 — `schema_summary` con columna toda-NaN (`data.py` líneas 19-22):**
Cuando una columna numérica tiene todos los valores `NaN`, `df[col].min()`, `.max()` y
`.mean()` retornan `NaN`. El formato `f"min={...:.2f}"` produce `"min=nan"` en el system
prompt de Claude.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- Ninguna.

## Alcance

Únicamente `src/chatbot/charts.py` y `src/chatbot/data.py`. Sin cambios en `agent.py`,
`app.py`, ni en la definición de los schemas de tools.

## Tareas

- [ ] **Caso 1 — `pie_chart`:** después de `_aggregate(...)`, verificar que todos los
      valores en `grouped` son no-negativos; si hay negativos, lanzar:
      `ChartError("El gráfico de torta requiere valores no negativos. La agregación actual produce valores negativos.")`.
      Hacerlo antes de llamar a `grouped.plot.pie(...)`.

- [ ] **Caso 2 — `scatter_plot`:** calcular `corr = df[[x, y]].corr().iloc[0, 1]` y luego
      formatear condicionalmente:

  ```python
  corr_str = f"{corr:.3f}" if pd.notna(corr) else "N/A (varianza cero)"
  return fig, f"n={len(df)}, correlación({x}, {y})={corr_str}"
  ```

- [ ] **Caso 3 — `run_tool`:** envolver la llamada en un `try/except TypeError`:

  ```python
  try:
      return TOOLS[name]["fn"](df, **params)
  except TypeError as e:
      raise ChartError(f"Parámetros inválidos para '{name}': {e}") from e
  ```

- [ ] **Caso 4 — `schema_summary`:** en el bloque numérico de `schema_summary`, chequear
      si la columna tiene todos los valores NaN antes de formatear min/max/media:

  ```python
  if df[col].isna().all():
      desc = "numérica (sin datos válidos)"
  else:
      desc = f"numérica (min={df[col].min():.2f}, max={df[col].max():.2f}, media={df[col].mean():.2f})"
  ```

- [ ] Correr `pytest -q` para confirmar que no hay regresiones.

## Criterios de aceptación

- Un `pie_chart` sobre datos que producen valores negativos tras la agregación lanza
  `ChartError`, no un `ValueError` genérico.
- Un `scatter_plot` con una columna de varianza cero no produce `"nan"` en el summary
  devuelto al agente.
- `run_tool` con una clave inesperada en `params` lanza `ChartError`, no `TypeError`.
- `schema_summary` sobre un DataFrame con una columna toda-NaN no produce
  `min=nan`, `max=nan` ni `media=nan` en el string de salida.
- `pytest -q` pasa sin nuevas fallas.

## Validación esperada

```python
# Caso 1
import pandas as pd
from chatbot.charts import pie_chart, ChartError
df = pd.DataFrame({"cat": ["A", "B"], "val": [-10, -5]})
try:
    pie_chart(df, category="cat", value="val", agg="sum")
    assert False, "debería haber lanzado ChartError"
except ChartError:
    pass

# Caso 3
from chatbot.charts import run_tool, ChartError
df = pd.DataFrame({"x": [1, 2], "y": [3, 4]})
try:
    run_tool("scatter_plot", df, {"x": "x", "y": "y", "param_inexistente": True})
    assert False
except ChartError:
    pass
```

## Fuera de alcance

- Cómo se muestran los `ChartError` en la UI (ver HANK-TECH-020).
- Cierre de figuras en el path de error de `_explain` (ver HANK-TECH-018).
- Tests exhaustivos de `agent.py` con mocks del SDK (ver HANK-TECH-011).
