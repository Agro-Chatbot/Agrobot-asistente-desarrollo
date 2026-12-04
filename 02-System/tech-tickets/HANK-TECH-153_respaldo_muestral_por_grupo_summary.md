---
domain: tech
type: tech-ticket
discovered_from: auditoria:20260914-185756
---

# HANK-TECH-153 — Respaldo muestral por grupo (`n`) en el summary y salvedades de composición en la explicación

## Objetivo

Que el summary agregado de `bar_chart`/`line_chart`/`pie_chart` con `agg=mean` incluya el
conteo de registros (y de valores no nulos) por grupo, y que el system prompt instruya a la
explicación a señalar promedios con poco respaldo, desbalance entre categorías, huecos en la
serie, categorías sin datos en el período y mezcla de lotes/estaciones al comparar campañas.

## Contexto

Hoy el summary devuelve solo el agregado por grupo. La auditoría de completitud (corrida
`20260914-185756`) muestra que sin `n` el agente no puede advertir nada de esto:

- `tipo=tool`: `n-registros-por-categoria` (M001), `conteo-muestras-por-grupo` (M006),
  `n-registros-por-grupo` (M009): silo de maíz o verdeos puntuales con pocos registros
  promedian junto a campo natural; 2019 (7.5) no se sabe si descansa en 2 lotes o en 100.
- `tipo=prompt`: `salvedad-n-observaciones-lote` (M002: 'quinta' 111.8, '13a' 95.3 pueden ser
  medias de muy pocas mediciones), `salvedad-desbalance-observaciones-campo` (M005),
  `salvedad-huecos-serie-temporal` (M003: fechas con NaN y un 0.0 aislado no mencionados),
  `aclarar-categorias-sin-datos` (M066: 'Silo de maiz' con NaN eliminado de la tabla sin
  aviso).
- `tipo=conocimiento_dominio`: `salvedad-panel-lotes-variable` (M009: cada campaña promedia
  un conjunto distinto de lotes, cobertura 2019→2026 creciente; se lee "+346%" como tendencia),
  `estacionalidad-promedio-anual` (M008: una campaña con más mediciones de primavera/verano
  promedia más alto sin haber rendido mejor), `salvedad-periodo-corto-estacion` (M030:
  ranking sobre ventana de 21 días de invierno sin decir cuántas mediciones por lote).

Evidencia: `docs/preguntas/auditoria/FALTANTES.md` y
`docs/preguntas/modelo/_fragmentos/20260914-185756/M###.json` de los ids listados.

Complementa HANK-TECH-073 (cobertura de nulos **global** por columna en `schema_summary`): este
ticket es la cobertura **por grupo** dentro de cada respuesta.

## Decisión resuelta (refinamiento 2026-09-15)

> **Precedencia:** esta sección tiene prioridad sobre `## Objetivo`, `## Tareas`,
> `## Criterios de aceptación` y `## Fuera de alcance` de abajo, que reflejan el estado del ticket
> antes del refinamiento. Ante contradicción, vale lo de acá.

- **Decisión:** este ticket es el **dueño único del formato del summary**. No se abre ADR: el
  `summary` es un string interno consumido por `_explain` y `answer_trace`, no un contrato
  publicado. `_aggregate` pasa a devolver un frame con `valor`, `n` (filas del grupo) y `n_no_nulo`,
  y un helper **`_format_summary(frame)`** en `src/chatbot/charts/aggregate.py` produce el texto.
  HANK-TECH-119 y HANK-TECH-122 reutilizan ese helper.
- **Decisión (2):** los grupos que quedan sin datos en el subconjunto filtrado se **listan con
  `n=0`** en vez de desaparecer (caso M066, donde la explicación borró silenciosamente una
  categoría).
- **Dependencia relajada:** la dependencia a HANK-TECH-070 / HANK-TECH-072 deja de ser bloqueo (siguen
  `pending` y su ADR de semántica de agregación no existe): pasa a "serializar con", y el alcance se
  acota a `agg="mean"`, que es lo que la auditoría reclama. La guarda contra `sum` sobre tasas sigue
  siendo HANK-TECH-072.
- **`writes` (autoritativo):** `src/chatbot/charts/aggregate.py`, `src/chatbot/charts/basic.py`,
  `src/chatbot/prompt/graficos.py`, `tests/test_charts.py`, `CHANGELOG.md`.
- **Criterios de aceptación (reemplazan a los de abajo):**
  - `bar_chart(x="Recurso", y="Kg MS ha/día", agg="mean")` → el summary tiene una columna `n` por
    recurso y una `n_no_nulo` (el 33 % de nulos de la tasa es visible);
  - una categoría presente en el dataset pero sin datos en el subconjunto aparece con `n=0`;
  - `agg="count"` y `agg="sum"` no cambian de formato respecto de lo esperado por sus tests;
  - test de contrato `test_summary_incluye_n_por_grupo`;
  - la regla de prompt correspondiente (advertir `n` bajo, desbalance y huecos) está en
    `prompt/graficos.py`;
  - `.venv/bin/pytest -q` verde.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- HANK-TECH-070 / HANK-TECH-072 (modifican `_aggregate` y el summary en `charts.py`; serializar).
- Relacionado (no bloqueante): HANK-TECH-073, HANK-TECH-148 (campañas parciales).

## Tareas

- [ ] `charts.py`: cuando `agg=mean` (y `median` si existe), agregar al summary por grupo el
  `n` de filas y el `n` de valores no nulos de `y`; incluir explícitamente los grupos que
  quedan sin datos en el subconjunto filtrado (NaN) en lugar de omitirlos.
- [ ] Definir el formato del summary de modo que no rompa a los consumidores actuales
  (`answer_trace`, tests, `docs/preguntas`).
- [ ] `_system_prompt`: al rankear o comparar promedios por categoría, mencionar el `n` de los
  extremos y advertir cuando sea bajo; al comparar campañas, aclarar que la media anual mezcla
  lotes y estaciones con cobertura distinta por año y sugerir contrastar por `Estacion`; en
  series temporales, mencionar fechas sin medición o ceros aislados como salvedad breve;
  listar las categorías "sin datos en el período" en vez de omitirlas.
- [ ] Tests del summary (`n` por grupo, grupos NaN presentes) y verificación manual contra
  M001, M002, M009 y M066.

## Criterios de aceptación

- El summary de `bar_chart(x=Recurso, agg=mean)` incluye `n` por recurso.
- Ante un ranking por lote, la explicación indica cuántas mediciones sostienen los extremos.
- Una categoría sin datos en el período aparece nombrada en la explicación.
- `pytest` pasa completo.

## Fuera de alcance

- Cobertura global de nulos en el system prompt (HANK-TECH-073).
- Marcar campañas incompletas por rango de fechas (HANK-TECH-148).
- Ranking nativo top/bottom-N (HANK-TECH-119).

## Tickets relacionados

- Descubierto en: auditoría `20260914-185756` (HANK-TECH-132).
- Serializar con: HANK-TECH-070, HANK-TECH-072.
- Relacionado: HANK-TECH-073, HANK-TECH-119, HANK-TECH-148.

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
