---
domain: tech
type: tech-ticket
discovered_from: HANK-TECH-084
---

# HANK-TECH-096 — `bar_chart` lanza excepción no capturada en lugar de `ChartError` ante rango de fechas datetime sin período

## Objetivo

Que `bar_chart` (`src/chatbot/charts.py`) convierta el `ValueError: Must supply freq for
datetime value` que hoy escapa sin control en un `ChartError` legible, recuperable por el
retry del agente, cuando el agrupamiento (`x`) resulta en un índice `datetime` sin `freq`
asociado.

## Contexto

Descubierto durante la corrida real de HANK-TECH-084 (ronda 2, 24 preguntas contra el agente,
subagente por pregunta). Reproducción exacta:

```
.venv/bin/python scripts/run_pregunta.py --id P19 --variant normalizada
```

Query real que lo dispara: "Comparame la producción del Lote 20b del campo Shaw entre
diciembre de 2025-febrero de 2026 y diciembre de 2024-febrero de 2025." (P19, variante
normalizada, `docs/preguntas/01-preguntas/01-preguntas_normalizadas.md`).

Reintentado una vez de forma idéntica — mismo error, es determinístico, no un fallo
transitorio de la API.

**Traceback (resumen):** `scripts/run_pregunta.py:131` (`_run_variant`) →
`src/chatbot/agent.py` (`answer_trace`) → `src/chatbot/charts.py:372` (`run_tool`) → tool
`bar_chart` → `src/chatbot/charts.py:105` (`grouped.plot.bar(ax=ax)`) → pandas
`converter.py` / `_get_datevalue` → `ValueError: Must supply freq for datetime value`.

Se dispara con consultas que agrupan/comparan por un rango de fechas discontinuo entre dos
períodos (agrupamiento resultante en un índice `datetime` sin `freq` explícito, vs. un
`PeriodIndex` que sí lo tiene).

**Evidencia persistida:**
- Fragmento con el error completo (incluye `traceback`):
  `docs/preguntas/01-preguntas/_fragmentos/normalizada/P19.json` (`status: "error"`).
- Hallazgo narrado: `docs/preguntas/01-preguntas/01-preregistro.md`, sección "## Hallazgos
  posteriores al pre-registro", entrada "P19/normalizada: excepción no capturada en lugar
  de ChartError" (2026-09-10).

Precedente directo: HANK-TECH-019 ("Endurecer `charts.py`/`data.py`: convertir errores de
runtime a `ChartError`", `done`) cubrió 4 casos previsibles de excepciones no capturadas
(pie_chart valores negativos, scatter_plot correlación NaN, run_tool params inesperados,
schema_summary columna toda-NaN) — ninguno cubre este caso de `bar_chart` con datetime/freq.
Este ticket es un quinto caso, descubierto después de que HANK-TECH-019 se cerrara.

**Evidencia adicional (auditoría `20260914-185756`):** M058 (clave
`excepcion-no-capturada-answer-trace`) reproduce el mismo `ValueError: Must supply freq for
datetime value` con `status: error` y `calls` vacío — es decir, la excepción escapa de
`answer_trace` antes de registrar la tool call. Al refinar, verificar si el origen es el
mismo `grouped.plot.bar` o una conversión Fecha→Period previa (runner /
`enrich_temporal` / `schema_summary`), y agregar M058 como test de regresión junto a P19.
Evidencia: docs/preguntas/auditoria/FALTANTES.md; fragmentos en `docs/preguntas/modelo/_fragmentos/20260914-185756/` (`M058.json`).

## Prioridad

`P1 — Necesario para MVP` — el patrón de consulta que lo dispara (comparar un rango de
fechas discontinuo entre dos períodos/campañas) es un caso de uso real y esperable de un
productor (ver casos de uso del proyecto: "Comparación entre campañas"). Hoy rompe con un
traceback interno en vez de un mensaje manejado, a diferencia de los demás errores de
`bar_chart` (columna/valor inexistente, filtro vacío) que sí devuelven `ChartError` con
mensaje orientativo.

## Dependencias

- Ninguna.

## Tareas

- [ ] Reproducir el error localmente con el repro exacto de arriba, o con un caso mínimo
      que agrupe por una columna datetime cuyo `.groupby(x)` produzca un índice datetime sin
      `freq` (confirmar la causa raíz exacta: probablemente el `x` post-filtrado no es un
      `PeriodIndex`/`DatetimeIndex` con frecuencia inferible tras el filtro de rango de
      fechas de `_apply_filters`).
- [ ] Decidir el tratamiento: ¿convertir el índice a string/categoría antes de
      `grouped.plot.bar(ax=ax)` (evita que matplotlib/pandas intente inferir `Period`), o
      envolver la llamada de ploteo en `try/except ValueError` y relanzar como `ChartError`?
      Preferir la primera opción si es consistente con el resto de `bar_chart` (no cambia
      semántica de agregación, solo el tipo del índice al graficar).
- [ ] Aplicar el fix en `bar_chart` (`src/chatbot/charts.py` línea ~100-110). Evaluar si
      `line_chart` (misma estructura, línea ~113-123) es susceptible al mismo problema y
      aplicar el mismo tratamiento si corresponde.
- [ ] Si se opta por `try/except`, seguir el patrón ya establecido en `run_tool`
      (HANK-TECH-019, caso 3): `except ValueError as e: raise ChartError(...) from e` con mensaje
      legible en español.
- [ ] Test de regresión que reproduzca el caso (agrupar por columna datetime con rango
      discontinuo) y confirme `ChartError` en vez de `ValueError` no capturado.
- [ ] Correr `pytest -q` para confirmar que no hay regresiones.

## Criterios de aceptación

- El repro exacto (`P19`, variante normalizada, o un caso mínimo equivalente) ya no lanza
  `ValueError: Must supply freq for datetime value` sin capturar.
- El caso produce o bien un gráfico válido, o bien un `ChartError` con mensaje legible que
  el agente puede usar para reintentar/explicar.
- `pytest -q` pasa sin nuevas fallas.

## Fuera de alcance

- Rediseñar el binning temporal general (ver HANK-TECH-050, ya `done`) o los filtros de fecha
  (ver HANK-TECH-051, ya `done`).
- Revotar o regenerar las respuestas de la ronda 2 (eso es seguimiento de HANK-TECH-084/HANK-TECH-085,
  no de este ticket).
- Cambios en `agent.py`, `app.py`, o en los schemas JSON de las tools.

## Tickets relacionados

- `discovered_from: HANK-TECH-084` (corrida real ronda 2 que lo disparó).
- Relacionado: HANK-TECH-019 (precedente directo, mismo patrón de "endurecer `ChartError`" pero
  cerrado antes de que este caso se descubriera).
- Relacionado: HANK-TECH-050, HANK-TECH-051 (binning temporal y filtros de fecha, código adyacente).
