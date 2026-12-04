---
domain: tech
type: tech-ticket
discovered_from: HANK-TECH-132
---

# HANK-TECH-158 — Convergencia de claves de `faltantes` en `auditor-respuestas`

## Objetivo

Ajustar la definición del agente `auditor-respuestas` (`.claude/agents/auditor-respuestas.md`)
para que reutilice un conjunto acotado de `clave` en `faltantes[]` entre preguntas del golden
set, en vez de acuñar una clave ad-hoc casi por pregunta.

## Contexto

Hallazgo de la primera corrida real de auditoría (HANK-TECH-132, corrida `20260914-185756`, 68/68
boletas): el agente generó **102 claves distintas** de `faltantes` sobre 68 preguntas, muy por
encima del objetivo `≤ 25` fijado en la tarea 4 de HANK-TECH-132. El propio ticket HANK-TECH-132 anticipó
este escenario ("si explotan, el auditor no reutiliza claves → ticket aparte para ajustar los
ejemplos del agente") y dejó el hallazgo registrado en su sección "Notas de la corrida" /
"Hallazgos sobre el auditor" en vez de corregirlo (estaba fuera de su alcance).

El agente ya define un catálogo de claves reutilizables en la sección "Claves reutilizables
para `faltantes[].clave`" (`.claude/agents/auditor-respuestas.md`, con 10 ejemplos:
`filtro-compuesto-campo-lote`, `columna-lluvia`, `columna-temperatura`, `ranking-top-n`,
`mes-calendario-multianio`, `soporte-animal-por-campo`, `multiples-tool-calls`,
`bucketing-pasturas-implantadas`, `salvedad-capacidad-maxima`, `fecha-referencia-dataset`) e
instruye reusar antes de inventar. En la práctica, con solo esos 10 ejemplos sembrados el
agente terminó acuñando 102 claves — el catálogo actual no alcanza para guiar la convergencia
en un golden set de este tamaño.

No es HANK-TECH-093 (esa investigación es sobre la tasa de error de boleta del jurado
`code-reviewer`, un agente distinto).

Este ticket ajusta la **definición del agente** (sus ejemplos/instrucciones), no reprocesa la
corrida `20260914-185756` ya capturada ni reabre los tickets HANK-TECH-148..157 generados por ella.

## Decisión resuelta (refinamiento 2026-09-15)

> **Precedencia:** esta sección tiene prioridad sobre `## Objetivo`, `## Tareas`,
> `## Criterios de aceptación` y `## Fuera de alcance` de abajo, que reflejan el estado del ticket
> antes del refinamiento. Ante contradicción, vale lo de acá.

- **Decisión de orden:** este ticket queda `ready` pero **fuera de la corrida de esta sesión**:
  `depends_on: ["HANK-TECH-164"]`. El auditor es el **instrumento de medición**; cambiarle el vocabulario
  de claves antes de la corrida de verificación rompe la comparabilidad con la línea de base
  `20260914-185756` (las claves de `FALTANTES.md` dejarían de ser el mismo vocabulario).
- **Decisión de mecanismo** (el punto que el ticket dejaba abierto): **catálogo versionado +
  instrucción de consulta**.
  1. Generar `docs/preguntas/auditoria/CLAVES.md` reagrupando las 102 claves observadas en ~22-25
     canónicas. El agrupamiento está casi hecho en los datos: `FALTANTES.md` tiene 17 claves con
     `n ≥ 2` y 85 con `n = 1`, y las de `n = 1` caen en seis familias (`aclarar-*`, `declarar-*`,
     `salvedad-*`, `umbral-*`, `definicion-*`, `verificar-*`).
  2. `.claude/agents/auditor-respuestas.md` pasa a **listar el catálogo completo** e instruir: "usá
     una clave del catálogo; acuñá una nueva solo si ninguna aplica, y explicá por qué en el
     `motivo`".
  3. Validación **sin re-correr las 68** (~USD 28): tabla de mapeo 102 → ≤ 25 en el propio ticket,
     más un test que verifique que el catálogo del agente y `CLAVES.md` no divergen.
- **`writes` (autoritativo):** `.claude/agents/auditor-respuestas.md`,
  `docs/preguntas/auditoria/CLAVES.md`, `tests/test_auditor_respuestas_agente.py`, `CHANGELOG.md`.
- **Criterios de aceptación (reemplazan a los de abajo):** `CLAVES.md` tiene entre 20 y 25 claves
  canónicas, cada una con las claves observadas que absorbe; el `.md` del agente las lista todas;
  el test de divergencia pasa; `.venv/bin/pytest -q` verde.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- Ninguna formal. Referencia útil: HANK-TECH-132 (evidencia y umbral `≤ 25` claves / 68 preguntas),
  HANK-ADR-025 (definición de `clave` como slug de agregación).

## Tareas

Requiere refinamiento del planner antes de ejecutarse — abajo, puntos a resolver, no una
receta cerrada:

- Analizar `docs/preguntas/auditoria/auditoria.json` (corrida `20260914-185756`) para agrupar
  las 102 claves observadas por similitud semántica y detectar cuáles deberían haber colapsado
  en una clave común del catálogo existente (o en una nueva clave de catálogo).
- Decidir el mecanismo de convergencia: ¿ampliar la lista estática de ejemplos en el agente con
  las claves reales más frecuentes de esta corrida?, ¿instruir al agente a leer el catálogo de
  claves ya usadas en corridas previas (p. ej. desde `auditoria.json`) antes de acuñar una
  nueva?, ¿otra estrategia? Cada opción tiene trade-offs de mantenimiento vs. generalización que
  el planner debe resolver.
- Definir cómo se valida la mejora sin correr de nuevo el golden set completo (costo ~USD 28 por
  corrida, ver HANK-TECH-132): ¿subset de preguntas?, ¿revisión manual de las 102 claves reagrupadas
  contra el catálogo propuesto?
- Actualizar `.claude/agents/auditor-respuestas.md` según lo decidido.
- Entrada en `CHANGELOG.md`.

## Criterios de aceptación

A definir por el planner junto con el mecanismo elegido. Como mínimo debe incluir una forma
verificable (sin necesariamente re-correr las 68 preguntas) de mostrar que el catálogo/
instrucción ampliada habría producido convergencia hacia `≤ 25` claves distintas sobre las 102
observadas en la corrida `20260914-185756`.

## Fuera de alcance

- Reprocesar la corrida `20260914-185756` ya capturada en `docs/preguntas/auditoria/`.
- Reabrir o modificar el scope de HANK-TECH-148 a HANK-TECH-157 (los tickets ya generados por esa
  corrida).
- Cambiar la taxonomía cerrada de `tipo` (`dato`/`conocimiento_dominio`/`tool`/`prompt`) —
  este ticket es solo sobre la convergencia de `clave` dentro de esa taxonomía.

## Tickets relacionados

- `discovered_from`: HANK-TECH-132.
- Relacionado: HANK-TECH-125 (creación del agente `auditor-respuestas`), HANK-ADR-025 (frontera
  jurado/auditor), HANK-TECH-093 (no aplica — trata sobre el jurado `code-reviewer`, agente
  distinto).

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
