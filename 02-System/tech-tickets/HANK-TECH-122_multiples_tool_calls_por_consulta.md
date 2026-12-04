---
domain: tech
type: tech-ticket
discovered_from: HANK-TECH-085
---

# HANK-TECH-122 — Soporte para consultas que requieren dos o más series/tool calls

## Objetivo

Definir y, si corresponde, implementar una forma de responder consultas que piden comparar
dos series (ej. dos campañas, dos lotes, dos recursos) cuando eso requiere agrupación doble o
más de una tool call, sin romper el diseño actual de "una tool call válida por consulta".

## Contexto

`answer()` en `src/chatbot/agent.py` ejecuta como máximo una tool call válida por consulta. La
ronda 2 del jurado (HANK-TECH-085) confirmó que varias preguntas reales piden comparaciones que
requerirían 2+ tool calls o una tool que devuelva ambas series en un mismo gráfico (evidencia:
`docs/preguntas/validacion/validacion.json`,
`docs/preguntas/01-preguntas/01-preregistro.md` sección "Hallazgos posteriores al
pre-registro" 2026-09-12).

Nota de deslinde: HANK-TECH-057 (pendiente) fuerza `disable_parallel_tool_use: True` para evitar
que `answer()` **crashee** con HTTP 400 si el modelo emite `tool_use` en paralelo sin que el
loop lo soporte — es una corrección de estabilidad, no una habilitación de la funcionalidad.
Este ticket es sobre diseñar deliberadamente el soporte a comparaciones de 2+ series (ya sea
con múltiples tool calls secuenciales dentro de la misma respuesta, o con una tool nueva que
acepte dos conjuntos de filtros y devuelva ambas series), no sobre prevenir el crash.

**Evidencia adicional (auditoría `20260914-185756`):** M057 (clave
`rangos-fecha-discontinuos`, `tipo=tool`) — "este verano vs. verano del año pasado" requiere
dos ventanas dic–feb separadas; `date_from`/`date_to` solo admite un rango continuo y el
chatbot trajo una sola. El auditor propone, como alternativa a dos tool calls, agrupar por
`Estacion` + `Anio` (p. ej. `x='Estacion'` con `group='Anio'`) para comparar el mismo período
entre campañas en una sola llamada. Evidencia: docs/preguntas/auditoria/FALTANTES.md; fragmentos en `docs/preguntas/modelo/_fragmentos/20260914-185756/`.

## Decisión resuelta (refinamiento 2026-09-15)

> **Precedencia:** esta sección tiene prioridad sobre `## Objetivo`, `## Tareas`,
> `## Criterios de aceptación` y `## Fuera de alcance` de abajo, que reflejan el estado del ticket
> antes del refinamiento. Ante contradicción, vale lo de acá.

- **Decisión:** **HANK-ADR-036** (`02-System/decisions/HANK-ADR-036_comparacion_series_group_by.md`) cierra la
  decisión abierta: opción (c), parámetro `group_by` opcional en `bar_chart` y `line_chart`
  (`df.groupby([x, group_by])[y].agg(...)` + `unstack()` → barras agrupadas o múltiples líneas).
  **No** se implementan dos tool calls secuenciales: el loop de `answer()` no cambia y no se reabre
  el crash que HANK-TECH-057 mitiga.
- **Alcance ampliado:** absorbe la parte (b) de HANK-TECH-157 (`cancelled`): la anomalía estacional se
  cubre visualmente con `x='Estacion'` + `group_by='Anio'`. El **umbral** de "caída marcada" queda
  **no determinable** por HANK-ADR-033 (sin datos climáticos no hay criterio de año seco) y se declara
  así en la regla de prompt, no se inventa.
- **Límite declarado:** no se soportan dos ventanas de fecha arbitrarias y discontinuas; ese límite
  lo declara el agente (regla de HANK-TECH-149), no se resuelve en silencio.
- **`writes` (autoritativo):** `src/chatbot/charts/basic.py`, `src/chatbot/charts/aggregate.py`,
  `src/chatbot/prompt/graficos.py`, `tests/test_charts.py`, `CHANGELOG.md`.
- **Criterios de aceptación (reemplazan a los de abajo):**
  - `group_by` produce N series (assert sobre `len(ax.lines)` o el número de contenedores de barras);
  - el summary lista las series y el `n` de cada una (formato de HANK-TECH-153);
  - sin `group_by` el comportamiento es idéntico al anterior;
  - `group_by` igual a `x` → `ChartError` legible;
  - no se emite más de un bloque `tool_use` por consulta (el loop de `answer()` no se toca);
  - `.venv/bin/pytest -q` verde.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- Ninguna conocida. Relacionado (no bloqueante): HANK-TECH-057.

## Tareas

- [ ] Decidir el enfoque (requiere ADR antes de pasar a `ready`, ver `decisiones-rule.md`):
  (a) permitir que `answer()` ejecute 2 tool calls secuenciales dentro de la misma consulta y
  combine los resultados en un solo gráfico/explicación, o (b) agregar tools de comparación
  específicas (ej. `bar_chart` con dos series superpuestas mediante un segundo conjunto de
  filtros).
- [ ] Implementar el enfoque elegido en `charts.py`/`agent.py`.
- [ ] Actualizar el system prompt con ejemplos de cuándo usar comparación de dos series.
- [ ] Tests para el nuevo flujo de comparación.
- [ ] Verificar manualmente con al menos una pregunta real de comparación entre campañas de la
  ronda 2.

## Criterios de aceptación

- Existe una ADR documentando la opción elegida y su justificación.
- Al menos un caso real de comparación de dos series de la ronda 2 es respondible con un solo
  gráfico.
- `pytest` pasa completo.
- El diseño no reintroduce el crash que HANK-TECH-057 corrige (parallel `tool_use` sin
  `tool_result` correspondiente).

## Fuera de alcance

- Soporte genérico para N series arbitrarias (más allá de comparar dos) sin evidencia de
  necesidad real.
- La corrección de estabilidad de HANK-TECH-057 (ya es un ticket separado).

## Tickets relacionados

- Descubierto en: HANK-TECH-085.
- Relacionado: HANK-TECH-057 (deslinde explícito arriba).

## Reglas comunes

- Agregar la entrada de este ticket en `CHANGELOG.md` bajo `## [Sin publicar]` (categoría que
  corresponda), en una línea, con el id del ticket. Otros tickets corren en paralelo y también
  escriben `CHANGELOG.md`: editar con `Edit` insertando la línea, sin reescribir el archivo entero.
- No modificar archivos fuera de la lista `writes` registrada para este ticket en
  `02-System/tickets.json`.
- `TEST_CMD=.venv/bin/pytest -q`; `BUILD_CMD=python -m compileall src`. Ambos deben salir 0.
- **No invocar `claude` ni la API de Anthropic durante la implementación**: los tests corren sin red.
  La verificación contra las preguntas `M0xx` del golden set **no se hace en este ticket**: se
  concentra en HANK-TECH-164.
