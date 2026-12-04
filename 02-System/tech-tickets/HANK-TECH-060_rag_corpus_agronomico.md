---
domain: tech
type: tech-ticket
---

# HANK-TECH-060 — RAG sobre corpus agronómico propio (épico)

> **Ticket paraguas.** No es una unidad ejecutable: agrupa el objetivo y sostiene los insumos que
> aporta el usuario. El trabajo se ejecuta en HANK-TECH-061..064. Por eso queda en `pending` y no entra
> a las olas de `run-parallel.sh`.

## Objetivo

Que el agente pueda **interpretar y fundamentar** los números del CSV —no solo graficarlos—
recuperando y citando fragmentos de un corpus agronómico propio, con el retrieval evaluado por
separado de la generación.

## Contexto

Hoy el agente responde únicamente con las 7 columnas del CSV. Puede decir que un lote promedió
20,6 kg MS/ha/día, pero no si eso es alto o bajo para ese recurso en esa estación, ni por qué.
Casos de uso declarados en `CLAUDE.md` (impacto de sequía, demanda animal) no tienen respaldo en
los datos, y la tool `soporte_animal` declara "capacidad potencial máxima" sin poder explicar por
qué el número real es menor.

Decisiones que enmarcan el épico:

- **HANK-ADR-011** — se incorpora el RAG al alcance del MVP, condicionado a que la evaluación del
  retrieval se haga (HANK-TECH-064). Sin medición, el RAG no cumple el objetivo.
- **HANK-ADR-012** — motor híbrido BM25 + embeddings locales, fusión RRF.
- **HANK-ADR-013** — frontera estructurado/corpus: **se calcula con la tabla, se cita con el RAG.**

Contexto académico: cubre el área 1 de las consignas del TP ("Recuperación de información y
context engineering sobre un corpus propio, con el retrieval evaluado por separado de la
generación"). Ver `docs/presentaciones/00-consignas_del_trabajo.md`.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

Ninguna. Los hijos tienen sus propias dependencias encadenadas.

## Insumos a aportar por el usuario — tablas de equivalencias

Conocimiento **estructurado** (HANK-ADR-013): **NO se indexa**. Se persiste como CSV validado bajo
`data/equivalencias/` y se consume como parámetro de tool. Indexar estos valores volvería
probabilístico un dato que entra a una fórmula: si el retrieval fallara, el cálculo saldría mal en
silencio.

Completar las filas. La columna `Fuente` es obligatoria — es lo que después permite que el corpus
cite el fundamento del valor.

### `categorias_animales.csv`

| Categoría | EV | Ración (kg MS/día) | Fuente |
|---|---|---|---|
|  |  |  |  |
|  |  |  |  |
|  |  |  |  |
|  |  |  |  |

### `recursos_forrajeros.csv` — rangos esperados de producción

Un renglón por valor de la columna `Recurso` del dataset.

| Recurso | kg MS/ha/día mín | típico | máx | Estación de mayor producción | Fuente |
|---|---|---|---|---|---|
|  |  |  |  |  |  |
|  |  |  |  |  |  |
|  |  |  |  |  |  |
|  |  |  |  |  |  |

### `eficiencia_pastoreo.csv`

| Sistema de pastoreo | Eficiencia de cosecha (%) | Pérdidas por pisoteo (%) | Fuente |
|---|---|---|---|
|  |  |  |  |
|  |  |  |  |
|  |  |  |  |

### `requerimientos_fisiologicos.csv`

| Estado fisiológico | % PV/día | kg MS/día (vaca 400 kg) | Fuente |
|---|---|---|---|
|  |  |  |  |
|  |  |  |  |
|  |  |  |  |

Nota: los valores de `categorias_animales.csv` son los que HANK-ADR-010 descartó en su Opción C por
complejidad de MVP. Entran ahora como **dato aportado**, no como lógica nueva: el modelo de cálculo
de `soporte_animal` no cambia, solo pasa a poder tomar la ración de una tabla en vez de un default.

## Tareas

El trabajo concreto vive en los hijos:

- [ ] HANK-TECH-061 — Corpus agronómico y pipeline de ingesta.
- [ ] HANK-TECH-062 — Índice híbrido BM25 + denso y función de retrieval.
- [ ] HANK-TECH-063 — Integrar el contexto recuperado al agente con citations.
- [ ] HANK-TECH-064 — Evaluación del retrieval separada de la generación.
- [ ] Usuario: completar las cuatro tablas de equivalencias de arriba.

## Criterios de aceptación

- HANK-TECH-061..064 en `done`.
- Las cuatro tablas de equivalencias existen como CSV validados en `data/equivalencias/`.
- El agente responde una pregunta de interpretación (ej. "¿es buena la tasa del lote 14 CN en
  invierno?") citando al menos una fuente del corpus.
- `docs/eval/retrieval_resultados.md` reporta recall@k, MRR y nDCG para las tres configuraciones
  de retriever, con fecha de corrida.

## Fuera de alcance

- Múltiples datasets o multi-tabla (HANK-TECH-037).
- Motor SQL / codegen (HANK-TECH-059, `not_ready` por su propia ADR pendiente). Frente independiente.
- Memoria conversacional avanzada.
- Preguntas sin gráfico: hoy `agent.answer()` lanza si Claude no elige tool. Es una limitación
  preexistente que el RAG hace más visible; se aborda aparte si el usuario lo pide.

## Tickets relacionados

- Hijos: HANK-TECH-061, HANK-TECH-062, HANK-TECH-063, HANK-TECH-064.
- Decisiones: HANK-ADR-011, HANK-ADR-012, HANK-ADR-013 (y HANK-ADR-010, HANK-ADR-002 como marco previo).
- Relacionados: HANK-TECH-052 (soporte animal, que el corpus fundamenta), HANK-TECH-056 (evaluación manual
  QA, base del juez LLM), HANK-TECH-054 (preguntas reales, semilla del golden set).
