---
domain: tech
type: tech-ticket
discovered_from: HANK-TECH-085
---

# HANK-TECH-118 — Filtro compuesto de dos columnas categóricas simultáneas

## Objetivo

Permitir que `_apply_filters` (`src/chatbot/charts.py`) filtre por más de una columna
categórica a la vez, para que el agente no tenga que elegir una sola columna cuando la
consulta real requiere dos (ej. `Campo` + `Lote`, `Campo` + `Recurso`).

## Contexto

`_apply_filters` (HANK-TECH-051) solo admite un `filter_col`/`filter_val` por tool call. Eso está
declarado explícitamente como fuera de alcance en HANK-TECH-051: "Filtros combinados sobre dos
columnas categóricas distintas en una sola tool call."

La ronda 2 del jurado (HANK-TECH-085, evidencia en `docs/preguntas/validacion/validacion.json` y
`docs/preguntas/01-preguntas/01-preregistro.md` sección "Hallazgos posteriores al
pre-registro" 2026-09-12) confirmó la Hipótesis 1 de HANK-TECH-084: ante esta limitación, el
agente a veces evita el `ChartError` filtrando solo por una de las dos columnas necesarias
(ej. solo `Lote`, omitiendo `Campo`). En el caso `P03/literal` esto **mezcla silenciosamente
datos de un campo no pedido** — verificado empíricamente contra `data/tapalqueii.csv` — en
vez de fallar de forma visible. No es solo una limitación de UX: es contaminación de datos
silenciosa en la respuesta que llega al usuario. El mismo patrón de riesgo aplica a otras
combinaciones reales de la ronda 2 (`Campo`+`Recurso`, `Campo`+`Estacion`), no solo
`Campo`+`Lote`.

Relacionado con HANK-TECH-071 (identidad física del lote vía `Lote_id`): HANK-TECH-071 resuelve la
ambigüedad de agrupar por `Lote` sin `Campo`; este ticket resuelve la ambigüedad análoga del
lado del *filtrado* (no del agrupamiento). Son complementarios, no duplicados.

**Evidencia adicional (auditoría `20260914-185756`):** M015 (clave
`filtro-compuesto-recurso-estacion`) — la propia respuesta sugiere como seguimiento
"¿cuántos animales soporta el campo natural solo en verano?", que requiere `Recurso` +
`Estacion` a la vez y hoy no es ejecutable. También se origina acá M026 (el agente "explicó"
la falta de filtro compuesto inventando que el campo no existe — capturado en HANK-TECH-151) y
M058 (HANK-TECH-149). Evidencia: docs/preguntas/auditoria/FALTANTES.md; fragmentos en `docs/preguntas/modelo/_fragmentos/20260914-185756/`.

## Decisión resuelta (refinamiento 2026-09-15)

> **Precedencia:** esta sección tiene prioridad sobre `## Objetivo`, `## Tareas`,
> `## Criterios de aceptación` y `## Fuera de alcance` de abajo, que reflejan el estado del ticket
> antes del refinamiento. Ante contradicción, vale lo de acá.

- **Decisión:** implementar los filtros según **HANK-ADR-034** (`02-System/decisions/HANK-ADR-034_filtros_compuestos_multivalor.md`):
  parámetro `filters: [{"col": str, "vals": string | array}]`, **AND entre entradas** e `isin`
  dentro de cada entrada. `filter_col`/`filter_val` se conservan como alias y se **normalizan a
  `filters`** al entrar a `_apply_filters`, para que los schemas sigan teniendo las cuatro
  propiedades de filtro que asserta `test_filter_schemas_tienen_cuatro_propiedades_filtro`.
- **Alcance ampliado:** absorbe la **implementación** de HANK-TECH-152 (multivalor por columna; ese
  ticket queda `cancelled`). Su regla de prompt va a HANK-TECH-123.
- **Alcance ampliado (2):** `ChartError` valida cada valor de cada entrada, **nombra los
  inexistentes** y **trunca la lista de válidos a 30** (`… y N más`). Hoy vuelca los 622 lotes al
  modelo dentro del `tool_result`.
- **Base de código:** después de HANK-TECH-161 el archivo es `src/chatbot/charts/filters.py`
  (`_apply_filters`, `_FILTER_PROPERTIES`); los schemas de las tools viven en `charts/basic.py` y
  `charts/soporte.py`.
- **`writes` (autoritativo):** `src/chatbot/charts/filters.py`, `src/chatbot/charts/basic.py`,
  `src/chatbot/charts/soporte.py`, `tests/test_charts_filtros.py`, `CHANGELOG.md`.
- **Fuera de alcance quitado:** el bullet "Filtros por múltiples *valores* de una misma columna"
  ahora está **dentro** del ticket.
- **Criterios de aceptación (reemplazan a los de abajo):**
  - dos entradas en `filters` → intersección exacta (test sobre `filterable_df`);
  - una entrada con lista de 2 valores → exactamente esas categorías;
  - un valor inexistente en cualquier entrada → `ChartError` que **lo nombra**;
  - `filter_col`/`filter_val` solos → resultado idéntico al actual (retrocompatible);
  - `.venv/bin/python -c "from chatbot.charts import tool_schemas; assert all('filters' in s['input_schema']['properties'] for s in tool_schemas()); print('ok')"`;
  - el mensaje de `ChartError` con una columna de más de 30 valores contiene `y ` + `más`;
  - **verificación anti-P03 offline** sobre `data/tapalqueii.csv`: un `Lote` cuyo nombre se repite
    en más de un `Campo`, filtrado con `Campo`+`Lote`, devuelve solo las filas de ese campo;
  - `.venv/bin/pytest -q` verde.

## Prioridad

`P1 — Necesario para MVP`

Se eleva de la sugerencia base P2 porque el efecto observado no es una limitación de
funcionalidad sino una respuesta incorrecta entregada sin aviso — compromete la confiabilidad
del entregable central del proyecto (responder preguntas de datos correctamente).

## Dependencias

- HANK-TECH-051 (extiende `_apply_filters`; se serializan para no pisarse si corren en paralelo).
- Relacionado (no bloqueante): HANK-TECH-071.

## Tareas

- [ ] Extender `_apply_filters` para aceptar filtros compuestos (ej. listas paralelas
  `filter_cols`/`filter_vals`, o pares columna=valor) sin romper la firma actual de un solo
  filtro (retrocompatibilidad con las tools existentes).
- [ ] Actualizar los schemas JSON de las tools en `charts.py` (`bar_chart`, `line_chart`,
  `pie_chart`, y por consistencia `scatter_plot`/`histogram`) para exponer el filtro
  compuesto.
- [ ] Actualizar el system prompt en `agent.py` explicando cuándo usar filtro simple vs.
  compuesto (ej. "si el lote se repite entre campos, filtrá por Campo y Lote a la vez").
- [ ] Tests: dos columnas categóricas filtradas simultáneamente devuelven el subconjunto
  correcto; un valor inexistente en cualquiera de las dos columnas levanta `ChartError`;
  el caso de un solo filtro sigue funcionando igual que antes.
- [ ] Verificar manualmente contra el caso real que motivó el hallazgo (pregunta equivalente a
  P03 de la ronda 2, filtrando por `Campo`+`Lote` sobre `data/tapalqueii.csv`) que ya no
  mezcla datos de otro campo.

## Criterios de aceptación

- Una tool call con dos filtros categóricos simultáneos (ej. `Campo`="X", `Lote`="5") devuelve
  únicamente las filas que cumplen ambas condiciones.
- El caso P03 de la ronda 2 (o su equivalente) deja de mezclar datos de un campo no pedido.
- El uso de un solo filtro sigue funcionando sin cambios de comportamiento.
- `pytest` pasa completo.

## Fuera de alcance

- Filtros por múltiples *valores* de una misma columna (listas de valores) — no es lo que
  reportó el jurado.
- La ambigüedad de `groupby("Lote")` sin `Campo` en `soporte_animal` (eso es HANK-TECH-071).

## Tickets relacionados

- Descubierto en: HANK-TECH-085 (evidencia también en HANK-TECH-084, Hipótesis 1).
- Extiende: HANK-TECH-051 (que dejó esto explícitamente fuera de alcance).
- Relacionado: HANK-TECH-071 (ambigüedad análoga en agrupamiento, no en filtrado).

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
