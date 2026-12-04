---
domain: tech
type: tech-ticket
discovered_from: HANK-TECH-085
---

# HANK-TECH-119 — Ranking top/bottom-N nativo en las tools de graficado

## Objetivo

Agregar soporte de ranking (ej. "los 3 lotes con menor tasa de crecimiento", "el campo con
mayor soporte animal") a las tools de `src/chatbot/charts.py`, sin requerir que el agente
post-procese manualmente el DataFrame completo.

## Contexto

Ninguna tool actual soporta ordenar y recortar a los N primeros/últimos valores de una
agregación. La ronda 2 del jurado (HANK-TECH-085) confirmó que las preguntas P05 y P17 —de forma
real, no hipotética— piden explícitamente un ranking top/bottom-N y hoy no tienen una forma
directa de responderse con las tools existentes (evidencia:
`docs/preguntas/validacion/validacion.json`,
`docs/preguntas/01-preguntas/01-preregistro.md` sección "Hallazgos posteriores al
pre-registro" 2026-09-12).

## Decisión resuelta (refinamiento 2026-09-15)

> **Precedencia:** esta sección tiene prioridad sobre `## Objetivo`, `## Tareas`,
> `## Criterios de aceptación` y `## Fuera de alcance` de abajo, que reflejan el estado del ticket
> antes del refinamiento. Ante contradicción, vale lo de acá.

- **Decisión:** implementar `top_n` (int) + `order` (`asc`/`desc`) aplicados **después** de
  `_aggregate` y antes de graficar, reutilizando el `_format_summary` del que HANK-TECH-153 es dueño.
- **Alcance ampliado:** absorbe la parte (a) de HANK-TECH-157 (`cancelled`): `reference_line='mean'` en
  `bar_chart` — promedio del subconjunto ya filtrado, dibujado sobre el eje y con el valor más las
  categorías por debajo/encima en el summary.
- **Base de código:** `src/chatbot/charts/basic.py` y `charts/aggregate.py` (tras HANK-TECH-161); la
  regla de prompt correspondiente va en `src/chatbot/prompt/graficos.py` (tras HANK-TECH-159).
- **`writes` (autoritativo):** `src/chatbot/charts/basic.py`, `src/chatbot/charts/aggregate.py`,
  `src/chatbot/prompt/graficos.py`, `tests/test_charts.py`, `CHANGELOG.md`.
- **Criterios de aceptación (reemplazan a los de abajo):**
  - `top_n=3, order="asc"` devuelve exactamente las 3 menores, ordenadas;
  - `top_n` mayor que el número de categorías no rompe;
  - sin `top_n` el resultado es idéntico al anterior (retrocompatible);
  - `reference_line="mean"` agrega la referencia al summary y una línea al `Axes`
    (assert sobre `ax.lines`);
  - el summary de los extremos incluye el `n` por grupo (formato de HANK-TECH-153);
  - `.venv/bin/pytest -q` verde.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- Ninguna conocida (extiende las tools existentes en `charts.py`; conviene coordinar con
  HANK-TECH-118 si tocan las mismas funciones al mismo tiempo).

## Tareas

- [ ] Definir la interfaz: parámetros opcionales `top_n` (entero) y `order` (`asc`/`desc`) en
  las tools de agregación relevantes (`bar_chart` como mínimo; evaluar `soporte_animal`).
- [ ] Implementar el recorte top/bottom-N después de `_aggregate`/`_apply_filters`, antes de
  graficar.
- [ ] Actualizar los schemas JSON y el system prompt en `agent.py` con ejemplos ("los 3 lotes
  con menor tasa de crecimiento").
- [ ] Tests: `top_n=3, order=asc` devuelve exactamente los 3 valores más bajos; `top_n` mayor
  al número de categorías no rompe; sin `top_n` el comportamiento es idéntico al actual.
- [ ] Verificar manualmente con preguntas equivalentes a P05 y P17 de la ronda 2.

## Criterios de aceptación

- Una tool call con `top_n=3, order=asc` sobre una agregación por categoría devuelve
  únicamente las 3 categorías de menor valor, ordenadas.
- Sin `top_n`, el comportamiento es idéntico al actual (retrocompatible).
- `pytest` pasa completo.
- Las preguntas P05 y P17 de la ronda 2 (o su equivalente) son respondibles con gráfico.

## Fuera de alcance

- Ranking sobre métricas derivadas de múltiples tool calls combinadas (ver HANK-TECH-122).

## Tickets relacionados

- Descubierto en: HANK-TECH-085.
- Relacionado: HANK-TECH-118 (misma zona de código, `charts.py`).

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
