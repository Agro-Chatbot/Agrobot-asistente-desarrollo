---
domain: tech
type: tech-ticket
---

# HANK-TECH-073 — `schema_summary` expone cobertura de datos (nulos)

## Objetivo

Que el agente sepa cuántos datos faltan en cada columna, para que pueda aclarar la cobertura real
al responder en vez de presentar un promedio como si estuviera calculado sobre todo el dataset.

## Contexto

`Kg MS ha/día` tiene **33,14% de nulos** (58.368 de 176.121 filas), estable entre años (28,98%–
42,62%) y entre recursos (19,28%–45,95%) — medido en `docs/eda/eda_tapalqueii.md` sección 2. Los
promedios que reporta el chatbot son correctos sobre el 66,86% de filas con dato válido, pero
ninguna respuesta se lo aclara al usuario, porque `schema_summary` (`src/chatbot/data.py`) no le
pasa esa información al system prompt: hoy solo lista min, max, media y valores frecuentes.

**Estado `pending` a propósito**: ver HANK-TECH-070.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- HANK-TECH-080 (línea de base del jurado antes de corregir).

## Tareas

- [ ] `schema_summary` agrega `nulos=N (X,X%)` a la descripción de cada columna que tenga nulos,
      tanto numéricas como categóricas. Columnas sin nulos no cambian su descripción.
- [ ] `_system_prompt` (`src/chatbot/agent.py`) instruye a mencionar la cobertura real cuando la
      columna usada tiene una proporción de nulos relevante.
- [ ] Tests en `tests/test_data.py`: columna con nulos muestra el conteo y el porcentaje; columna
      sin nulos no agrega ruido; columna totalmente nula sigue describiéndose como "sin datos
      válidos" (comportamiento actual, no regresionar).

## Criterios de aceptación

- `schema_summary(load_csv("data/tapalqueii.csv"))` incluye `nulos=58368 (33,1%)` en la línea de
  `Kg MS ha/día`.
- Ningún estadístico cambia: `mean` sigue con `skipna`.
- `pytest` pasa completo.

## Fuera de alcance

- Imputar nulos o cambiar cómo se calculan los estadísticos.
- Las guardas de agregación (HANK-TECH-070, HANK-TECH-072).

## Tickets relacionados

- Depende de: HANK-TECH-080. Bloquea: HANK-TECH-071, HANK-TECH-074. Padre: HANK-TECH-069.
- Origen: HANK-TECH-068, hallazgo 5.
