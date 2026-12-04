---
domain: tech
type: tech-ticket
---

# HANK-TECH-051 — Filtros por rango de fecha y por valor de categoría

## Objetivo

Agregar cuatro parámetros opcionales de filtrado (`filter_col`, `filter_val`, `date_from`,
`date_to`) a las tools de graficado, con validación y `ChartError` legible, para que el
agente pueda responder preguntas sobre subconjuntos del dataset.

## Contexto

Descubierto durante HANK-TECH-049. Las tools de `src/chatbot/charts.py` operan siempre sobre el
DataFrame completo. Esto impide preguntas como "¿cómo impactó la sequía de 2022/2023 en el
campo natural?" (requiere filtrar por Recurso y por rango de fechas) o "tasa del lote X en
la campaña 2023" (filtro por Lote + Anio). Son la base de la categoría C (10–13) de
`docs/preguntas_ejemplo.md` y refinan la B (6–9).

**Decisión resuelta:**
- HANK-ADR-009: los filtros se implementan como parámetros opcionales en las tools (no como
  pre-filtrado en el agente). La lógica de filtrado se centraliza en una función helper
  privada `_apply_filters(df, filter_col, filter_val, date_from, date_to)` en `charts.py`.
  Los errores de filtro (columna o valor inexistente) levantan `ChartError`, entrando al
  ciclo de reintento existente del agente.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- HANK-TECH-050 (las columnas `Anio` y `Estacion` son filtrables con esta interfaz; conviene que
  estén disponibles para testear el filtrado temporal).

## Tareas

- [ ] En `src/chatbot/charts.py`, implementar la función privada `_apply_filters`:
  ```python
  def _apply_filters(df, filter_col=None, filter_val=None, date_from=None, date_to=None):
  ```
  - Si `filter_col` se especifica: validar que la columna existe (`_require_column`), validar
    que `filter_val` también se especificó y que el valor existe en la columna
    (`ChartError` si no); filtrar `df[df[filter_col] == filter_val]`.
  - Si `date_from` y/o `date_to` se especifican: convertir a `pd.Timestamp`, validar que
    `Fecha` existe y es convertible; filtrar `df[(df['Fecha'] >= date_from) & ...]`.
  - Si después del filtro el DataFrame queda vacío: `ChartError("El filtro aplicado no
    devuelve datos. Verificá los valores de filter_col/filter_val o el rango de fechas.")`.
  - Devolver el DataFrame filtrado.

- [ ] Agregar los cuatro parámetros opcionales a los schemas JSON de `bar_chart`, `line_chart`
  y `pie_chart` (los más relevantes para preguntas de subconjunto). `scatter_plot` e
  `histogram` también los reciben por consistencia.

- [ ] Al inicio de cada función de charting, llamar a `_apply_filters` antes de `_aggregate`:
  ```python
  def bar_chart(df, x, y=None, agg="sum", filter_col=None, filter_val=None,
                date_from=None, date_to=None):
      df = _apply_filters(df, filter_col, filter_val, date_from, date_to)
      _require_column(df, x)
      ...
  ```

- [ ] Actualizar el system prompt en `agent.py` con la descripción de los cuatro parámetros:
  columnas filtrables (Campo, Lote, Recurso, Anio, Estacion), formato de fechas (ISO 8601,
  ej. "2023-01-01"), y ejemplo de uso.

- [ ] Agregar tests unitarios:
  - Filtrado por `filter_col`/`filter_val` existente: DataFrame reducido correcto.
  - `filter_col` inexistente → `ChartError`.
  - `filter_val` inexistente en la columna → `ChartError`.
  - Filtrado por `date_from`/`date_to`: solo filas en rango.
  - DataFrame vacío tras filtro → `ChartError`.
  - Sin parámetros de filtro: comportamiento idéntico al actual.

- [ ] Verificar manualmente con el agente al menos una pregunta C del doc: "¿cómo impactó la
  sequía de 2022/2023 en el crecimiento del campo natural?"

## Criterios de aceptación

- `bar_chart(df, x="Anio", y="Kg MS ha/día", agg="mean", filter_col="Recurso", filter_val="Campo natural")`
  devuelve un gráfico con solo las filas donde `Recurso == "Campo natural"`.
- `bar_chart(df, ..., date_from="2022-01-01", date_to="2023-12-31")` devuelve solo filas
  en ese rango de fechas.
- Valor inexistente en `filter_val` lanza `ChartError` con mensaje legible.
- DataFrame vacío tras filtro lanza `ChartError` con mensaje legible.
- Los tests de filtrado pasan (`pytest tests/`).
- El agente responde a la pregunta 11 ("¿Cómo impactó la sequía de 2022/2023 en el crecimiento
  del campo natural?") con un gráfico filtrando por Recurso y rango de fecha.
- Las preguntas C (10–13) de `docs/preguntas_ejemplo.md` son respondibles con gráfico.

## Validación esperada

```bash
pytest tests/ -v -k "filter or filtro"

# Prueba de integración manual:
# Ejecutar streamlit run app.py y preguntar:
# "Mostrá la tasa de crecimiento del campo natural entre 2022 y 2023"
```

## Fuera de alcance

- Filtros por múltiples valores simultáneos (ej. `filter_val` como lista) — no requerido por MVP.
- Filtros combinados sobre dos columnas categóricas distintas en una sola tool call.
- Binning temporal (HANK-TECH-050), que es un prerrequisito recomendado pero no bloqueante.
- Cálculo de soporte animal / demanda (HANK-TECH-052).

## Tickets relacionados

- Descubierto en: HANK-TECH-049.
- Decisión: HANK-ADR-009.
- Dependencia recomendada: HANK-TECH-050 (columnas `Anio`/`Estacion` filtrables).
- Habilitado por: HANK-TECH-052 (usa `filter_col`/`filter_val` para acotar lotes).
