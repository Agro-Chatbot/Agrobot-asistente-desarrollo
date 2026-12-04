---
domain: tech
type: tech-ticket
discovered_from: auditoria:20260914-185756
---

# HANK-TECH-149 — Transparencia sobre límites de las tools en la explicación (filtro no aplicado, sustitución, promesas no ejecutables)

## Objetivo

Que la explicación nunca presente un resultado parcial o sustituto como si respondiera la
pregunta tal como se hizo: cuando una restricción, agrupación, período, ranking o comparación
pedida no pudo aplicarse con las tools actuales, el agente lo declara explícitamente, no
promete pasos que no va a ejecutar, y —si la pregunta tiene parámetros sin resolver— pide la
aclaración antes de graficar.

## Contexto

La auditoría de completitud sobre el golden set (corrida `20260914-185756`) agrupa bajo
distintas claves un mismo comportamiento: el agente ejecuta una tool con un filtro parcial o
sustituto y la explicación (cuando existe) lo titula o recomienda como si cubriera lo pedido.
Claves y preguntas afectadas:

- `aclarar-filtro-no-aplicado` (M024, M025, M038, M047, M057, M059, M060, M068) y
  `declarar-filtro-no-aplicado` (M028, M053): ranking/recomendación sobre un resultado no
  filtrado por el campo pedido; primavera/campo/lote omitidos sin aviso; "promedio histórico
  de octubre" cuando el filtro no aísla un mes.
- `aclaracion-filtro-parcial` (M022), `aclarar-filtro-parcial-aplicado` (M050),
  `aclarar-alcance-filtro-aplicado` (M065), `aclarar-periodo-omitido` (M052): el gráfico es
  más amplio o más angosto que lo consultado y no se dice.
- `aclarar-agrupacion-no-pedida` (M016), `aclarar-sustitucion-de-pregunta` (M041),
  `aclarar-sustitucion-no-soportada` (M040): se agrupa por `Lote` y se titula "por Campo"; se
  entregan brechas individuales como si fueran la brecha agregada pedida.
- `no-prometer-capacidad-inexistente` (M035, M067), `aclarar-limite-antes-de-prometer`
  (M039), `declarar-limite-sin-prometer` (M042), `declarar-inexpresabilidad-explicita` (M036),
  `declarar-limitacion-filtro-compuesto` (M058): la explicación cierra con "una vez que
  confirmes el campo, analizo…" para un análisis que las tools no pueden ejecutar.
- `aclarar-ranking-interpretado` (M030): el top-N fue lectura del agente sobre el agregado,
  no operación de la tool.
- `aclarar-supuesto-filtro` (M013), `aclarar-dimensiones-no-cubiertas` (M027): supuestos
  (año seco = 2022) o dimensiones ignoradas (lluvia, último mes) no enunciados.
- `rango-fecha-no-es-mes` (M048): `date_from`/`date_to` usados como si filtraran un mes
  recurrente entre años, y la explicación lo afirma.
- `placeholder-antes-de-tool-call` (M014), `aclarar-placeholders-antes-tool` (M018): tool
  ejecutada con `filter_val='X'` o sobre todo el dataset cuando la pregunta tenía
  "lote X", "N animales", "este recurso" sin resolver.

Evidencia: `docs/preguntas/auditoria/FALTANTES.md` y
`docs/preguntas/modelo/_fragmentos/20260914-185756/M###.json` de los ids listados.

Nota de deslinde: varias de estas preguntas también llegaron **sin texto** (`ok_sin_texto`);
eso es HANK-TECH-058. Este ticket define qué debe decir la explicación cuando existe.

## Decisión resuelta (refinamiento 2026-09-15)

> **Precedencia:** esta sección tiene prioridad sobre `## Objetivo`, `## Tareas`,
> `## Criterios de aceptación` y `## Fuera de alcance` de abajo, que reflejan el estado del ticket
> antes del refinamiento. Ante contradicción, vale lo de acá.

- **Decisión:** el bloqueo técnico que tenía este ticket queda resuelto por **HANK-TECH-162 / HANK-ADR-037**:
  con `tool_choice=auto` desde el intento 0 y `answer()` devolviendo `(None, texto)`, el agente ya
  **puede** pedir una aclaración o declarar un límite sin generar un gráfico. Por eso `depends_on`
  incluye HANK-TECH-162.
- **Alcance:** solo las reglas de prompt, en `src/chatbot/prompt/limites.py`. Las 20 claves de
  `FALTANTES.md` que respaldan el ticket se agrupan en estas 7 reglas:
  1. nunca presentar un resultado parcial o un sustituto como si respondiera lo pedido;
  2. si un filtro pedido no se aplicó (o se aplicó solo en parte), **decirlo explícitamente** antes
     de interpretar el gráfico;
  3. no prometer análisis que las tools no pueden ejecutar ("apliquemos ese filtro", "si querés lo
     comparo") — o se hace en esta respuesta o se declara que no es posible;
  4. ante un **placeholder** sin valor concreto ("lote X", "N animales"), **pedir el dato antes de
     graficar** (respuesta sin tool call);
  5. `date_from`/`date_to` definen **un único intervalo continuo**, nunca un mes recurrente ni dos
     ventanas discontinuas: si la pregunta lo requiere, declararlo como límite;
  6. declarar las dimensiones de la pregunta que **no** se pudieron cubrir, no solo la que sí;
  7. no afirmar ni negar la existencia de valores del dataset sin evidencia (ver HANK-TECH-151).
- **`writes` (autoritativo):** `src/chatbot/prompt/limites.py`, `tests/test_prompt.py`, `CHANGELOG.md`.
- **Criterios de aceptación (reemplazan a los de abajo):** `tests/test_prompt.py::test_seccion_limites_cubre_reglas`
  con un assert por cada una de las 7 reglas (substring estable); `system_prompt` contiene
  "no prometas" y la regla del intervalo continuo; `.venv/bin/pytest -q` verde. La verificación
  contra las preguntas del golden set se concentra en HANK-TECH-164.

## Prioridad

`P1 — Necesario para MVP`

Sumando claves, afecta a más de 25 preguntas del golden set y produce recomendaciones
operativas ("LOT 16 sería el candidato ideal") sobre datos que no corresponden a lo pedido.

## Dependencias

- Ninguna bloqueante. Se coordina con HANK-TECH-058 (texto obligatorio) y HANK-TECH-148 (período
  asumido), que tocan `_system_prompt` en `agent.py`; serializar si corren en paralelo.

## Tareas

- [ ] Sección nueva en `_system_prompt` ("Qué decir cuando no podés responder exactamente lo
  pedido") con reglas concretas:
  - si una restricción/agrupación/período no es expresable, decirlo al inicio de la
    explicación y no titular la salida como si lo cubriera;
  - enumerar qué se filtró realmente (columnas, valores, rango de fechas) y qué quedó afuera;
  - no emitir recomendaciones operativas sobre resultados parciales;
  - no prometer análisis o pasos posteriores que las tools no pueden ejecutar; ofrecer en su
    lugar la consulta alternativa expresable;
  - `date_from`/`date_to` definen un único intervalo continuo, nunca un mes recurrente;
  - un top-N leído del agregado se declara como lectura del agente, no como resultado de la
    tool;
  - todo supuesto (qué año se tomó como seco, qué mes como "este mes") se enuncia.
- [ ] Regla de placeholders: si la consulta contiene marcadores sin valor ("lote X", "N
  animales", "este recurso") o parámetros no resueltos, pedir el dato antes de ejecutar la
  tool, listando ejemplos disponibles del `schema_summary`.
- [ ] Verificación manual contra al menos M024, M041, M048, M067 y M014 (re-correr con
  `scripts/run_pregunta.py` o el runner de la auditoría) y registrar el resultado.

## Criterios de aceptación

- Ante una pregunta que combina filtro compuesto no soportado, la explicación empieza
  declarando el límite y qué filtro se aplicó realmente.
- Ninguna explicación termina con una promesa de análisis que dependa de una operación no
  soportada.
- Ante "lote X" sin valor, el agente pide el lote antes de graficar (sin `ChartError` previo).
- `pytest` pasa completo (tests existentes del prompt, si los hay, actualizados).

## Fuera de alcance

- Hacer expresables esas consultas (HANK-TECH-118 filtro compuesto, HANK-TECH-119 ranking, HANK-TECH-121
  agrupación por Campo, HANK-TECH-122 dos series, HANK-TECH-123 bucketing).
- Garantizar que siempre haya texto (HANK-TECH-058).
- Abstenerse de tool cuando la variable central no existe en el dataset (HANK-TECH-150).

## Tickets relacionados

- Descubierto en: auditoría `20260914-185756` (HANK-TECH-132).
- Relacionado: HANK-TECH-058, HANK-TECH-148, HANK-TECH-150, HANK-TECH-118, HANK-TECH-119, HANK-TECH-121, HANK-TECH-122, HANK-TECH-123.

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
