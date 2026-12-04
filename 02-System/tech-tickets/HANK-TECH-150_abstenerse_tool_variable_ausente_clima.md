---
domain: tech
type: tech-ticket
discovered_from: auditoria:20260914-185756
---

# HANK-TECH-150 — Abstenerse de graficar cuando la variable central de la pregunta no está en el dataset (clima/lluvia/temperatura)

## Objetivo

Que ante una pregunta cuyo núcleo depende de una variable ausente del schema (lluvia,
temperatura, "años secos/fríos", umbral en mm), el agente responda **sin tool call**
declarando que el dataset no tiene esa variable, en lugar de ejecutar un gráfico sustituto
que parece responder; y que cuando atribuya causas climáticas lo presente como hipótesis no
verificable con el CSV.

## Contexto

`enrich_temporal` solo deriva `Anio` y `Estacion`; el dataset no tiene columnas climáticas
(HANK-TECH-120 cubre conseguirlas o documentar que no se puede). Mientras tanto, la auditoría de
completitud (corrida `20260914-185756`) muestra que el agente igual grafica:

- `abstenerse-tool-pregunta-irreducible` (M056): umbral en mm sin columna de lluvia →
  gráfico de estacionalidad no pedido, `status ok`.
- `sin-tool-si-dato-ausente` (M055): scatter de una columna contra sí misma como relleno.
- `declarar-dato-ausente` (M046), `declinar-tool-pregunta-inexpresable` (M064): promedio de
  crecimiento presentado como respuesta a "impacto de la lluvia", con inferencia especulativa
  ("mayor tasa media suele correlacionar con respuesta más rápida ante lluvias").
- `declarar-limite-dato-ausente` (M037), `declarar-limite-sin-lluvia` (M045): se pide al
  usuario que indique años secos o corrija nombres sin decirle que la limitación es
  estructural.
- `salvedad-sin-dato-climatico` (M010), `salvedad-atribucion-sin-clima` (M019): la
  explicación afirma que la sequía "queda claramente reflejada en los datos" o atribuye la
  caída del verano a estrés hídrico como si fuera dato observado.

Evidencia: `docs/preguntas/auditoria/FALTANTES.md` y
`docs/preguntas/modelo/_fragmentos/20260914-185756/M###.json` de los ids listados.

## Decisión resuelta (refinamiento 2026-09-15)

> **Precedencia:** esta sección tiene prioridad sobre `## Objetivo`, `## Tareas`,
> `## Criterios de aceptación` y `## Fuera de alcance` de abajo, que reflejan el estado del ticket
> antes del refinamiento. Ante contradicción, vale lo de acá.

- **Decisión:** este ticket pasa a ser la **implementación de HANK-ADR-033**
  (`02-System/decisions/HANK-ADR-033_sin_datos_climaticos_mvp.md`, decisión del usuario): el MVP **no
  tiene** variables climáticas, **no las infiere** y **no atribuye causas climáticas**. Sin proxy:
  no se deduce "año seco" de la caída de la tasa.
- **Habilitado por:** HANK-TECH-162 / HANK-ADR-037 (responder sin tool call ya es posible).
- **Reglas a escribir en `src/chatbot/prompt/clima.py`:**
  1. el dataset **no tiene** lluvia, precipitación, mm ni temperatura: nombrarlas explícitamente
     como ausentes;
  2. ante una pregunta cuyo núcleo es una de esas variables, responder **sin tool call**,
     declarando la ausencia y ofreciendo la consulta expresable equivalente (ej. "puedo mostrarte la
     evolución de la tasa en ese período, pero no puedo relacionarla con las lluvias");
  3. **nunca** graficar un sustituto no pedido como relleno (caso M055);
  4. "año seco"/"año frío" son **no determinables** con este dataset: decirlo, no estimarlos;
  5. las atribuciones climáticas de terceros ("la sequía de 2022/2023") se pueden citar como
     contexto del usuario, nunca afirmarlas como hallazgo de los datos.
- **Tarea eliminada:** "verificar que las respuestas sin tool rendericen en `app.py`" — es HANK-TECH-162.
- **`writes` (autoritativo):** `src/chatbot/prompt/clima.py`, `tests/test_prompt.py`, `CHANGELOG.md`.
- **Criterios de aceptación (reemplazan a los de abajo):** assert de que el prompt nombra
  `lluvia`, `precipitación`, `temperatura` y `mm` como ausentes y ordena responder sin tool;
  assert de la regla de no-sustituto; `.venv/bin/pytest -q` verde. La verificación contra
  M046/M055/M056/M064 (que deberían pasar a `status no_tool`) se concentra en HANK-TECH-164.

## Prioridad

`P2 — Importante pero postergable`

Afecta a 8 preguntas del caso de uso "impacto de sequía/clima". Se mantiene la sugerencia P2
porque el fix de fondo (datos de clima) es HANK-TECH-120; esto evita respuestas engañosas mientras
tanto.

## Dependencias

- Ninguna bloqueante. Relacionado: HANK-TECH-120 (si se agregan columnas de clima, la regla se
  restringe a las variables que sigan ausentes), HANK-TECH-154 (criterio de campaña seca/fría y
  proxy declarado), HANK-TECH-149 (transparencia de límites), HANK-TECH-024 (prompt injection; ambos
  tocan `_system_prompt`).

## Tareas

- [ ] `_system_prompt`: regla "si la pregunta depende de una variable que no figura en el
  esquema (lluvia, precipitación, temperatura, mm), no ejecutes tool: respondé en texto que
  el dataset no la contiene y ofrecé, como pregunta de seguimiento separada, la consulta sí
  expresable (p. ej. crecimiento del período vs. otros años)".
- [ ] `_system_prompt`: regla "nunca grafiques `x=y` ni un sustituto no pedido como relleno".
- [ ] `_system_prompt`: al mencionar sequía/lluvia/temperatura como causa, aclarar que el
  dataset no incluye variables climáticas y que la atribución es una hipótesis a confirmar
  con registros del campo; no inferir comportamientos dinámicos (velocidad de respuesta) a
  partir de promedios estáticos.
- [ ] Verificar que las respuestas sin tool sigan renderizando correctamente en `app.py` y en
  `answer_trace` (`status no_tool`).
- [ ] Verificación manual contra M046, M055, M056 y M064.

## Criterios de aceptación

- Ante "¿a partir de cuántos mm veo un salto de crecimiento?", la respuesta no tiene gráfico y
  declara la ausencia de dato de lluvia (`status no_tool` en la traza).
- Ante "impacto de la sequía en X", la explicación declara la falta de variable climática
  antes de cualquier comparación de crecimiento.
- `pytest` pasa completo.

## Fuera de alcance

- Incorporar columnas de clima (HANK-TECH-120).
- Definir el criterio de campaña seca/fría o el proxy de sequía (HANK-TECH-154).

## Tickets relacionados

- Descubierto en: auditoría `20260914-185756` (HANK-TECH-132).
- Relacionado: HANK-TECH-120, HANK-TECH-149, HANK-TECH-154.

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
