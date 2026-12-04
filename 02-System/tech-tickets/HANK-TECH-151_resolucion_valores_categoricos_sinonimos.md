---
domain: tech
type: tech-ticket
discovered_from: auditoria:20260914-185756
---

# HANK-TECH-151 — Resolución de valores categóricos: valores completos en `schema_summary`, sinónimos y no negar existencia sin `ChartError`

## Objetivo

Que el agente resuelva correctamente los nombres que el usuario menciona (campos, lotes,
recursos): mapee términos coloquiales al valor real, desambigüe cuando hay más de un
candidato, sugiera similares cuando el valor no existe, y **nunca afirme que un valor no
está en el dataset** sin que una tool lo haya confirmado.

## Contexto

`schema_summary` (`src/chatbot/data.py`, `top_n=5`) inyecta solo los 5 valores más frecuentes
de cada columna categórica; `Recurso` tiene ~12 valores y `Campo` ~32. La auditoría de
completitud (corrida `20260914-185756`) muestra las consecuencias:

- `verificar-valor-antes-negar` (M024), `verificar-existencia-valor-filtro` (M026),
  `valores-frecuentes-no-exhaustivos` (M023): el agente afirmó que "Quinigua", "Capandeguy" y
  "Pastura base alfalfa" no existen en el dataset — **los tres existen**. En M026 inventó
  además una causa ("nombre mal escrito") en vez de declarar el límite real (no puede
  combinar dos filtros).
- `campo-inexistente-aclarar` (M055), `validar-campo-inexistente` (M025): el usuario nombró
  un campo inexistente ("Mis Hijos", "La Armonia") y el agente lo repitió como válido o
  graficó ignorándolo.
- `sinonimo-recurso-alfalfa` (M054): "alfalfa" → intento con "Pastura de alfalfa", `ChartError`,
  y la explicación lo presenta como "segunda restricción" del dataset.
- `desambiguar-nombre-recurso` (M033): "festuca" matchea "Pastura de festuca" y "Pastura de
  agropiro y festuca"; se eligió una sin mencionar la otra.
- `sugerir-campo-similar` (M039), `filtro-valor-inexistente-sin-filtrar` (M043): ante un
  valor inexistente se vuelca la lista completa de 32 campos, o se termina sin gráfico ni
  números cuando el ranking completo por `Campo` serviría de contexto.

Evidencia: `docs/preguntas/auditoria/FALTANTES.md` y
`docs/preguntas/modelo/_fragmentos/20260914-185756/M###.json` de los ids listados.

## Decisión resuelta (refinamiento 2026-09-15)

> **Precedencia:** esta sección tiene prioridad sobre `## Objetivo`, `## Tareas`,
> `## Criterios de aceptación` y `## Fuera de alcance` de abajo, que reflejan el estado del ticket
> antes del refinamiento. Ante contradicción, vale lo de acá.

- **Decisión:** el ticket se **parte**. La parte de datos (listar todos los valores de las
  categóricas de baja cardinalidad en `schema_summary`) la implementa **HANK-TECH-160** con **umbral de
  cardinalidad 40**. Acá quedan las reglas de prompt.
- **Decisión (2):** se **descarta la tool de lookup de valores** que el ticket dejaba a criterio del
  planner. Con `Recurso` (16) y `Campo` (32) completos en el esquema (HANK-TECH-160) y el `ChartError`
  truncado a 30 valores (HANK-TECH-118), una séptima tool no aporta y ensucia la métrica
  `tool_esperada` de la auditoría.
- **Prioridad elevada a `P1`** (el propio ticket lo sugería): M023/M024/M026 son afirmaciones
  **falsas** sobre el contenido del dataset entregadas al productor.
- **Reglas a escribir en `src/chatbot/prompt/valores.py`:**
  1. no negar la existencia de un valor sin haberlo intentado: el `ChartError` de la tool es la
     única evidencia válida de que un valor no existe;
  2. mapear coloquialismos a valores reales ("alfalfa" → `Pastura base alfalfa`) y, cuando hay más
     de un candidato ("festuca" → `Pastura de festuca` y `Pastura de agropiro y festuca`),
     **listarlos y pedir cuál**;
  3. ante un valor inexistente, sugerir hasta 3 similares de la lista del error;
  4. los valores marcados como "muestra no exhaustiva" en el esquema **no** son la lista completa:
     no afirmar que algo no está basándose en esa muestra.
- **`writes` (autoritativo):** `src/chatbot/prompt/valores.py`, `tests/test_prompt.py`, `CHANGELOG.md`.
- **Criterios de aceptación (reemplazan a los de abajo):** assert de las 4 reglas en `system_prompt`;
  assert de que el prompt construido con el esquema real contiene los 16 `Recurso` y los 32 `Campo`
  (vienen del esquema, no del prompt); `.venv/bin/pytest -q` verde.

## Prioridad

`P2 — Importante pero postergable`

Nota para el planner: M023/M024/M026 son afirmaciones falsas sobre el contenido del dataset
entregadas al productor; evaluar elevar a `P1` junto con HANK-TECH-149.

## Dependencias

- HANK-TECH-073 y HANK-TECH-148 (también modifican `schema_summary` en `data.py`; serializar).
- Relacionado (no bloqueante): HANK-TECH-118 (el caso M026 se origina en la falta de filtro
  compuesto), HANK-TECH-024 (valores del dataset inyectados al prompt: coordinar la mitigación de
  prompt injection si se amplía la lista de valores).

## Tareas

- [ ] `schema_summary`: para columnas categóricas de baja cardinalidad (umbral configurable,
  p. ej. ≤ 40 valores) listar **todos** los valores; para las de alta cardinalidad (`Lote`)
  seguir con muestra y marcarla explícitamente como no exhaustiva.
- [ ] `_system_prompt`: "los valores listados como muestra no son exhaustivos: nunca afirmes
  que un valor no existe salvo que una tool haya devuelto `ChartError` con la lista de valores
  válidos; si no pudiste aplicar un filtro, decí 'no pude filtrar por campo', no 'el campo no
  existe'".
- [ ] `_system_prompt`: mapear términos coloquiales al valor real más cercano ("alfalfa" →
  "Pastura base alfalfa") antes de llamar la tool; si hay más de un candidato, listarlos e
  indicar cuál se tomó (o mostrar ambos).
- [ ] `_system_prompt`: cuando el valor no existe, proponer hasta 3 valores similares
  (coincidencia parcial) y listar el resto solo si no hay candidatos claros; al comparar 2–3
  valores de una columna, preferir agrupar por la columna completa y destacar los pedidos
  (ver HANK-TECH-152).
- [ ] Evaluar (decisión del planner) si conviene una tool liviana de lookup de valores en vez
  de ampliar el prompt.
- [ ] Tests de `schema_summary` (lista completa bajo el umbral, muestra marcada sobre el
  umbral) y verificación manual contra M023, M024, M026, M033, M054.

## Criterios de aceptación

- El system prompt contiene los valores completos de `Recurso` y `Campo` del dataset cargado.
- Ante "Quinigua"/"Capandeguy"/"alfalfa", el agente filtra por el valor real sin `ChartError`
  previo y sin afirmar inexistencia.
- Ante un campo inexistente, la explicación lo dice y sugiere candidatos.
- `pytest` pasa completo.

## Fuera de alcance

- Filtro compuesto (HANK-TECH-118) y multivalor (HANK-TECH-152).
- Taxonomías de dominio como "verdeos"/"pasturas implantadas" (HANK-TECH-123).

## Tickets relacionados

- Descubierto en: auditoría `20260914-185756` (HANK-TECH-132).
- Serializar con: HANK-TECH-073, HANK-TECH-148.
- Relacionado: HANK-TECH-024, HANK-TECH-118, HANK-TECH-123, HANK-TECH-152.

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
