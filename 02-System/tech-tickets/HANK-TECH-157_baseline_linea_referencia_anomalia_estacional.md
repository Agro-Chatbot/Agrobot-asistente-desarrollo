---
domain: tech
type: tech-ticket
discovered_from: auditoria:20260914-185756
---

# HANK-TECH-157 — Comparación contra baseline: línea de referencia en `bar_chart` y desvío contra la media estacional en `line_chart`

## Objetivo

Dar a las tools una forma de comparar cada valor contra una referencia en una sola tool call:
(a) `bar_chart` con línea de referencia (promedio del subconjunto) y marca de qué categorías
quedan por debajo; (b) `line_chart` con resampleo temporal (mes/estación) y modo de anomalía
que reste la media histórica de la misma estación, devolviendo en el summary los períodos con
desvío negativo por encima de un umbral.

## Contexto

La auditoría de completitud (corrida `20260914-185756`):

- `linea-referencia-promedio` (M067, `tipo=tool`): "¿qué lotes crecen por debajo del promedio
  del campo?" necesita el promedio general junto al desglose por lote; hoy no se obtiene en
  una tool call.
- `anomalia-estacional-vs-baseline` (M010, `tipo=tool`): detectar una "caída marcada" exige
  comparar contra lo esperable para la estación (la baja de jun–ago es normal); ninguna tool
  calcula desvío respecto de la media de la misma `Estacion` en otros años ni resamplea la
  serie; el agente lo estimó a ojo sobre ~560 puntos y clasificó mínimos invernales normales
  como sequía.

Evidencia: `docs/preguntas/auditoria/FALTANTES.md` y
`docs/preguntas/modelo/_fragmentos/20260914-185756/M010.json`, `M067.json`.

Es una capacidad nueva, no un bug. El planner debe decidir si son dos tickets (referencia en
barras es chico; anomalía estacional es más grande y puede depender de la definición de
umbral de HANK-TECH-154) o uno solo.

## Decisión resuelta (refinamiento 2026-09-15)

> **Precedencia:** esta sección tiene prioridad sobre `## Objetivo`, `## Tareas`,
> `## Criterios de aceptación` y `## Fuera de alcance` de abajo, que reflejan el estado del ticket
> antes del refinamiento. Ante contradicción, vale lo de acá.

- **Decisión: este ticket queda `cancelled`**, partido en dos destinos (la decisión de split que el
  ticket dejaba al planner):
  - **(a) línea de referencia** (`reference_line='mean'` en `bar_chart` + categorías bajo/sobre el
    promedio en el summary) → **HANK-TECH-119**;
  - **(b) anomalía estacional** → **HANK-TECH-122**, cubierta visualmente con `group_by` (**HANK-ADR-036**:
    `x='Estacion'`, `group_by='Anio'`).
- El **umbral** de "caída marcada" queda **no determinable** por **HANK-ADR-033** (sin datos climáticos
  no hay criterio de año seco de referencia): se declara como límite, no se inventa.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- Relacionado (no bloqueante): HANK-TECH-154 (umbral de "caída marcada"), HANK-TECH-119 (ranking),
  HANK-TECH-070/HANK-TECH-072 (`_aggregate`; serializar si se toca), HANK-ADR-007, HANK-ADR-008.

## Tareas

- [ ] `bar_chart`: parámetro opcional `reference_line: 'mean'` que dibuje el promedio del
  subconjunto filtrado y agregue al summary el valor de referencia y las categorías por
  debajo/encima.
- [ ] `line_chart`: parámetro de resampleo temporal (`period='M'|'Estacion'`) y/o
  `anomaly=true` que reste la media histórica de la misma estación/mes; summary con los
  períodos cuyo desvío supera el umbral (default a definir, p. ej. −30 %).
- [ ] Schemas JSON y bloque del system prompt describiendo cuándo usarlos.
- [ ] Tests y verificación manual contra M010 y M067.

## Criterios de aceptación

- "¿Qué lotes de SAN JOSÉ están por debajo del promedio?" se responde en una tool call con la
  línea de referencia y la lista de lotes por debajo en el summary.
- "¿Cuándo hubo caídas marcadas?" devuelve períodos con desvío estacional negativo, no mínimos
  invernales normales.
- `pytest` pasa completo.

## Fuera de alcance

- Definir el criterio agronómico de campaña seca (HANK-TECH-154).
- Ranking top/bottom-N (HANK-TECH-119).

## Tickets relacionados

- Descubierto en: auditoría `20260914-185756` (HANK-TECH-132).
- Relacionado: HANK-TECH-119, HANK-TECH-154, HANK-TECH-070, HANK-TECH-072, HANK-ADR-007, HANK-ADR-008.
