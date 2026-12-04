---
domain: tech
type: tech-ticket
---

# HANK-TECH-199 — Pre-registro de la ronda 03 (`03-preregistro.md`)

## Objetivo

Escribir, antes de correr, la expectativa de cada P01..P40 de la ronda 03 sobre el sistema con dos datasets, para contrastarla después con las respuestas.

## Contexto

HANK-ADR-045. Mismo formato que `docs/preguntas/02-preguntas/02-preregistro.md` (append-only; los hallazgos se agregan al final en `## Hallazgos posteriores al pre-registro`). Las preguntas son las de `02-preguntas.md`. Cambio de sistema: dataset `precipitaciones` (`Precipitación mm` por campo y péntada, 2018-01-01..2026-08-26), parámetro `dataset` en las tools genéricas, `prompt/clima.py` reescrito (lluvia → `agg="sum"`; "año seco" por mm totales; sin causalidad lluvia→tasa ni cruce en una tool call; temperatura ausente → `no_tool`). Fecha de referencia del dataset: 2026-08-21 tasas / 2026-08-26 lluvias. Ronda 02 (corrida simulada `20261029-100710`): 27 `ok`, 13 `no_tool`.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

Ninguna (no depende de que exista `03-preguntas.md`: las preguntas se toman de `02-preguntas.md`).

## Tareas

- [ ] `docs/preguntas/03-preguntas/03-preregistro.md` con frontmatter igual al de la ronda 02: encabezado (fecha 2026-11-03, sistema evaluado, qué cambió respecto de la ronda 02) y una entrada por P01..P40: tool esperada (y `dataset`), forma de la respuesta, salvedades, y **cambio esperado vs ronda 02** (`sí`/`no` + por qué), leyendo la respuesta de ronda 02 en `02-preguntas/02-respuestas.md`.
- [ ] Tabla resumen al final: cuántas se espera que cambien y en qué sentido (`no_tool→ok`, igual, etc.).
- [ ] Sección vacía `## Hallazgos posteriores al pre-registro`.
- [ ] Entrada en CHANGELOG.md → [Sin publicar] → ### Added

## Criterios de aceptación

- 40 entradas P01..P40, cada una con tool/dataset esperado y cambio esperado vs ronda 02.
- Preguntas de lluvia/sequía: tool con `dataset="precipitaciones"` (o dos gráficos ofrecidos si cruzan lluvia y tasa, sin causalidad); temperatura: `no_tool`; tasas: igual que ronda 02.

## Fuera de alcance

Correr preguntas; editar `02-preregistro.md` o el golden set.

## Tickets relacionados

- Plan: `02-System/plans/HANK-PLAN-003_ronda03_preguntas_dos_datasets.md` (origen: sesion:20261103-V01_agregar_csv_precipitaciones)
- ADR: HANK-ADR-045, HANK-ADR-044, HANK-ADR-043, HANK-ADR-042
- Bloquea: HANK-TECH-201

## Precisiones de la revisión

- Verificado: `docs/preguntas/02-preguntas/02-preregistro.md` (333 líneas) tiene frontmatter `domain: tech` / `type: tech-ticket`, encabezado con **Fecha de registro**, **Estado**, **Append-only**, **Fecha de referencia del dataset** y **Fuentes leídas**, luego `## Hipótesis pre-registradas` (4 hipótesis), `## Expectativa por pregunta` (`### Pxx — <resumen>` con "Tool probable: ..." y clase), `## Resumen de expectativas` (tabla Respondible / Parcial / No respondible) y `## Hallazgos posteriores al pre-registro`. Replicar esa estructura; la tabla resumen agrega una columna/fila de **cambio esperado vs ronda 02**.
- Verificado: la corrida de base es `20261029-100710` (simulada, los 40 fragmentos de `02-preguntas/_fragmentos/literal/` tienen `modo: simulado_claude_p`): 27 `ok`, 13 `no_tool` (Counter sobre los fragmentos); auditoría 1 aprueba / 30 con reservas / 9 rechaza (`AUDITORIA.md:84`). Las respuestas de base se leen en `02-preguntas/02-respuestas.md` (2.353 líneas) o en los fragmentos.
- Foco del cambio: las de núcleo climático en ronda 02 son P04, P09, P13, P16, P17, P18, P20, P22, P31, P37, P38, P39, P40 (Hipótesis 1 de `02-preregistro.md`). Con `prompt/clima.py` nuevo: lluvia → tool con `dataset="precipitaciones"`; P20 ("años fríos") sigue `no_tool` (temperatura ausente); las que cruzan lluvia y tasa (P04, P13, P17, P18, P22, P37, P39) esperan dos gráficos ofrecidos o uno de lluvia + salvedad, nunca una relación causal; P40 (pronóstico) sigue no respondible en su núcleo.
- Fecha de referencia doble (verificada en `src/chatbot/prompt/clima.py:7-16`): `tasas` hasta 2026-08-21, `precipitaciones` 2026-01-01..2026-08-26 (2026 parcial); "este mes/esta semana" se resuelven contra el dataset elegido. Registrarlo en el encabezado.
- `Fuentes leídas` del pre-registro nuevo deben citar además `src/chatbot/charts/registry.py` (`dataset` inyectado en `bar_chart`, `line_chart`, `scatter_plot`, `histogram`, `pie_chart`; `soporte_animal` solo tasas), `src/chatbot/prompt/base.py`, `src/chatbot/prompt/clima.py` y `src/chatbot/data.py` (`load_datasets`, `Precipitación mm`).
- `docs/preguntas/03-preguntas/` todavía no existe: este ticket crea la carpeta al escribir el archivo; HANK-TECH-198 escribe `03-preguntas.md` en la misma carpeta (archivos distintos, sin conflicto de `writes`).
