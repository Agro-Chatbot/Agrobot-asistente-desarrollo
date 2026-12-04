---
domain: tech
type: tech-ticket
discovered_from: auditoria:20260914-185756
---

# HANK-TECH-148 — Fecha de referencia del dataset y resolución de expresiones temporales relativas

## Objetivo

Que el agente conozca el rango de fechas real del dataset (min/max de `Fecha`) y tenga una
regla explícita para resolver expresiones temporales relativas ("hoy", "este mes", "este año",
"último trimestre", "últimos 3 años", "esta primavera") contra la **última fecha con datos**,
declarando siempre en la explicación el período efectivamente usado y qué campañas están
incompletas.

## Contexto

`schema_summary` (`src/chatbot/data.py`) trata `Fecha` como categórica y solo inyecta los 5
valores más frecuentes: el system prompt (`_system_prompt` en `src/chatbot/agent.py`) no dice
desde cuándo ni hasta cuándo hay datos. La auditoría de completitud sobre el golden set
(corrida `20260914-185756`) lo señala como el faltante más frecuente: **21 preguntas** con
`tipo=prompt` (M001, M004, M006, M007, M008, M015, M019, M020, M021, M023, M027, M029, M031,
M033, M043, M045, M049, M050, M051, M062, M065) y **3** con `tipo=conocimiento_dominio` (M014,
M041, M057), todas bajo la clave `fecha-referencia-dataset`.

Patrones observados:
- Consultas sin filtro temporal: la explicación presenta promedios "históricos" sin decir qué
  período/campañas ni cuántos lotes abarcan (M001, M004, M015, M019, M020).
- Comparaciones entre campañas (año calendario, HANK-ADR-006): el agente no puede afirmar cuáles
  están incompletas (2026 llega hasta 2026-08-21; 2019 empieza en mayo) y las compara como si
  fueran cerradas (M006, M007, M008).
- Expresiones relativas: "este mes" se resolvió a mayo o julio 2025 sin anclaje (M029, M031,
  M043, M049), "hoy"/"ahora" se respondió con todo el histórico presentado como estado actual
  (M021, M027, M041), "últimos 3 años" pidió desde 2023 cuando el summary arranca en 2025-01-03
  (M045), "esta primavera" cayó en `Estacion=Primavera` de todos los años (M065), un rango
  pedido futuro respecto del dataset quedó reducido a una fecha sin aviso (M062).

Evidencia: `docs/preguntas/auditoria/FALTANTES.md` (clave `fecha-referencia-dataset`) y los
fragmentos `docs/preguntas/modelo/_fragmentos/20260914-185756/M###.json` de los ids listados.

## Decisión resuelta (refinamiento 2026-09-15)

> **Precedencia:** esta sección tiene prioridad sobre `## Objetivo`, `## Tareas`,
> `## Criterios de aceptación` y `## Fuera de alcance` de abajo, que reflejan el estado del ticket
> antes del refinamiento. Ante contradicción, vale lo de acá.

- **Decisión:** el ticket se **parte**. La tarea 1 (exponer min/max de `Fecha` y campañas parciales
  en `schema_summary`) **sale** de acá: la implementa **HANK-TECH-160**. Este ticket queda con las reglas
  de prompt que consumen ese esquema.
- **Alcance ampliado:** incorpora de HANK-TECH-154 (`cancelled`) la definición **"salida del invierno" =
  1-ago a 30-sep** vía `date_from`/`date_to` (HANK-ADR-033), explicitando que **no** es
  `Estacion=Primavera` (que por HANK-ADR-007 es sep–nov).
- **Reglas a escribir en `src/chatbot/prompt/temporal.py`:**
  1. "hoy"/"este mes"/"este año"/"esta primavera" se resuelven contra la **última fecha con datos**
     del esquema, nunca contra la fecha del sistema;
  2. declarar en la explicación el período concreto que se usó (`date_from`/`date_to` efectivos);
  3. una campaña parcial se nombra como parcial (el esquema dice desde/hasta cuándo);
  4. "últimos N años" se traduce a un rango explícito terminado en la última fecha con datos;
  5. "salida del invierno" = 1-ago a 30-sep.
- **`writes` (autoritativo):** `src/chatbot/prompt/temporal.py`, `tests/test_prompt.py`, `CHANGELOG.md`.
- **Criterios de aceptación (reemplazan a los de abajo):**
  - assert de presencia de las cinco reglas en `system_prompt` (substrings estables);
  - el prompt **no** contiene ninguna fecha hardcodeada del sistema (`grep -E "20[0-9]{2}-[0-9]{2}-[0-9]{2}"`
    sobre `prompt/temporal.py` solo puede matchear ejemplos explicados como tales);
  - `.venv/bin/pytest -q` verde.
  La verificación contra M021/M029/M045/M065 se concentra en HANK-TECH-164.

## Prioridad

`P1 — Necesario para MVP`

Es el faltante con mayor recurrencia de la auditoría (24 de 68 preguntas) y produce respuestas
que el productor lee como "estado actual" cuando son promedios de todo el histórico.

## Dependencias

- HANK-TECH-073 (también modifica `schema_summary` en `data.py`; serializar para no pisarse).
- Relacionado (no bloqueante): HANK-TECH-120 (mes calendario multi-año), HANK-TECH-122 (comparar dos
  ventanas discontinuas — fuera de este ticket).

## Tareas

- [ ] `schema_summary`: detectar la columna de fecha (`Fecha`) y exponer `min`/`max` reales
  (y, derivado, la campaña en curso y las campañas con cobertura parcial).
- [ ] `_system_prompt`: regla de resolución de expresiones relativas — "hoy"/"ahora"/"este
  mes"/"este año"/"último trimestre"/"esta primavera" se resuelven contra la última fecha con
  datos (no contra la fecha del sistema), acotando con `date_from`/`date_to` al último período
  disponible (estación según HANK-ADR-007, campaña según HANK-ADR-006).
- [ ] `_system_prompt`: cuando la tool corre sin filtro temporal, la explicación debe declarar
  el rango de fechas/campañas cubierto y la cantidad de lotes agregados.
- [ ] `_system_prompt`: al comparar campañas, señalar explícitamente cuáles están incompletas
  (primera y última) y que su promedio no es comparable con campañas cerradas.
- [ ] `_system_prompt`: cuando el rango pedido excede la cobertura del dataset (antes del
  mínimo o después del máximo), decirlo explícitamente en vez de responder en silencio con el
  subconjunto disponible.
- [ ] Tests de `schema_summary` (min/max de fecha presentes; columna toda-NaN no rompe) y
  verificación manual con al menos M021, M029, M045 y M065.

## Criterios de aceptación

- El system prompt contiene el rango de fechas real del dataset cargado.
- Ante "¿cuánto crece el campo natural este mes?", la tool call acota `date_from`/`date_to` al
  último mes con datos y la explicación nombra ese mes y la fecha máxima del dataset.
- Ante una comparación por `Anio`, la explicación marca las campañas parciales.
- Ante un rango pedido fuera de la cobertura, la explicación lo declara.
- `pytest` pasa completo.

## Fuera de alcance

- Comparar dos ventanas discontinuas en una tool call (HANK-TECH-122) o filtrar un mes calendario a
  través de varios años (HANK-TECH-120).
- Cobertura de nulos por columna en `schema_summary` (HANK-TECH-073).

## Tickets relacionados

- Descubierto en: auditoría `20260914-185756` (HANK-TECH-132).
- Serializar con: HANK-TECH-073.
- Relacionado: HANK-TECH-120, HANK-TECH-122, HANK-TECH-149 (transparencia de límites), HANK-ADR-006, HANK-ADR-007.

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
