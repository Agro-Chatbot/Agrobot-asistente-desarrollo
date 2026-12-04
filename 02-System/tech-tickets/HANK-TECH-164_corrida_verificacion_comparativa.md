---
domain: tech
type: tech-ticket
discovered_from: 20260914-V01_workflow_auditoria_y_chatbot_template
---

# HANK-TECH-164 — Corrida de verificación del golden set y comparación contra la línea de base `20260914-185756`

## Objetivo

Medir el efecto real del refinamiento: correr las 68 preguntas del golden set contra el chatbot
actualizado, auditarlas y contrastar el resultado con la línea de base `20260914-185756`.

## Contexto

**Este ticket lo ejecuta Main en primer plano, no el coordinator headless.** HANK-TECH-132 dejó
registrado que el coordinator lanza los procesos largos en background y cierra el turno, dejando el
ticket en un estado ambiguo; las etapas 1 y 2 tardan 30-60 minutos combinadas.

Duraciones y costos por etapa:

| Etapa | Qué hace | Duración | Requiere |
|---|---|---|---|
| `--correr --todas` | 68 × `answer_trace` (2 llamadas API c/u), secuencial | ~20-35 min | solo el venv |
| `--auditar` | 68 × `claude --agent auditor-respuestas`, secuencial | ~25-40 min, ~USD 28 | `claude` en PATH |
| `--reporte` | `sync` + `faltantes` + `render` | segundos | solo el venv |

Las tres etapas son reanudables: los fragmentos y las boletas se escriben por pregunta de forma
atómica, así que `--correr --pendientes --corrida <stamp>` y `--auditar --corrida <stamp>` retoman
sin reprocesar lo hecho.

- **Origen:** refinamiento de las capacidades faltantes de la auditoría `20260914-185756`
  (sesión `20260914-V01_workflow_auditoria_y_chatbot_template`, 2026-09-15).
- **Esfuerzo estimado:** L (consume API, ~USD 30).
- **`writes`:** `docs/preguntas/modelo/_fragmentos/`, `docs/preguntas/auditoria/auditoria.json`, `docs/preguntas/auditoria/AUDITORIA.md`, `docs/preguntas/auditoria/FALTANTES.md`, `docs/preguntas/auditoria/COMPARATIVA_20260915.md`, `history/auditoria/`, `CHANGELOG.md`.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- HANK-TECH-163 — **funcional** (documento de comparación y validación del pipeline).

## Tareas

Una etapa por turno (ningún turno supera ~35 min y cada etapa deja estado persistido):

1. `./run-auditoria.sh --correr --todas --corrida <STAMP>` — anotar el `<STAMP>`.
2. `./run-auditoria.sh --auditar --corrida <STAMP>`.
3. `./run-auditoria.sh --reporte --corrida <STAMP>`.
4. Completar `docs/preguntas/auditoria/COMPARATIVA_20260915.md`: tabla línea de base | corrida nueva
   | delta, contraste de cada hipótesis de HANK-TECH-163 (cumplida / no cumplida / se transformó), claves
   de `FALTANTES.md` que desaparecieron y las que aparecieron nuevas, y evaluación de la
   contra-hipótesis (`no_tool` fuera de clima/placeholders).
5. Chequeos de calidad del auditor, como en HANK-TECH-132: tasa de boletas `error` < 15 %, distribución
   de veredictos, convergencia de claves.
6. Si la contra-hipótesis se confirma (regresión por `tool_choice=auto`), capturar el hallazgo como
   ticket nuevo vía `backlog-manager`; **no** revertir HANK-ADR-037 dentro de este ticket.
7. Entrada en `CHANGELOG.md` con el resultado en una línea.

**No usar `--capturar` en esta corrida**: generaría tickets nuevos en medio de la comparación. La
decisión de capturar se toma después, a la vista del resultado.

## Criterios de aceptación

- `python3 -c "import json;d=json.load(open('docs/preguntas/auditoria/auditoria.json'));c=[a for a in d['auditorias'] if a['corrida']=='<STAMP>' and a.get('boleta')];print(len(c))"` ≥ 58 (85 % de 68).
- `COMPARATIVA_20260915.md` tiene la tabla completa y cada hipótesis marcada como cumplida, no
  cumplida o transformada, con el número que la respalda.
- `AUDITORIA.md` regenerado con las dos corridas y contadores coherentes con el JSON.
- `.venv/bin/pytest -q` verde; entrada en `CHANGELOG.md` con `HANK-TECH-164`.

## Fuera de alcance

- Implementar los faltantes que queden abiertos.
- `--capturar` (se decide después).
- Cambiar el agente auditor (HANK-TECH-158, que depende de este ticket justamente para no alterar el
  instrumento de medición antes de medir).

## Tickets relacionados

- Depende de: HANK-TECH-163. Bloquea: HANK-TECH-158, HANK-TECH-165.
- Relacionado: HANK-TECH-132 (línea de base), HANK-ADR-033, HANK-ADR-037.

## Estado de la corrida (Main, 2026-09-15)

**Etapa 1 (`--correr --todas`) completada** en la corrida **`20260915-124948`**: 68 fragmentos en
`docs/preguntas/modelo/_fragmentos/20260915-124948/`. Distribución de `status`: {'ok': 29, 'no_tool': 35, 'error': 4}
(línea de base `20260914-185756`: `ok` 36, `ok_sin_texto` 17, `no_tool` 14, `error` 1).

**BLOQUEADO EN LA ETAPA 2 — crédito de la API agotado.** Las cuatro preguntas con `status: error`
(M065..M068) fallaron con `Error code: 400 … 'Your credit balance is too low'`; la etapa
`--auditar` (68 invocaciones del agente auditor, ~USD 28) no puede correr hasta recargar la cuenta.

Al retomar, en este orden:

1. `./run-auditoria.sh --correr --pendientes --corrida 20260915-124948` — re-corre solo M065..M068 (las otras 64
   ya tienen fragmento y no se reprocesan).
2. `./run-auditoria.sh --auditar --corrida 20260915-124948`.
3. `./run-auditoria.sh --reporte --corrida 20260915-124948` y completar `COMPARATIVA_20260915.md`.

**Lectura preliminar de la etapa 1** (sobre los fragmentos, sin auditar):

- `no_tool` pasó de 14 a 35. De esos 35, **21 son legítimos**: preguntas climáticas (HANK-ADR-033) o con
  placeholders tipo "lote X" / "N animales" (regla de HANK-TECH-149).
- De los 14 restantes, la mayoría también es comportamiento nuevo correcto: el agente **pide
  aclaración** cuando el campo nombrado no existe en el dataset (M029 "Barbados", M043, M049,
  M057 "Mis Hijos" — es HANK-TECH-151 funcionando) o cuando el valor es ambiguo (M033 "festuca" →
  `Pastura de festuca` vs `Pastura de agropiro y festuca`).
- **A revisar en la auditoría:** M015 y M033 venían con `status: ok` en la línea de base y ahora
  piden aclaración — son los candidatos reales de la contra-hipótesis de HANK-TECH-163 ("abstenerse de
  más"). M025, M057 y M061 venían `ok_sin_texto` (gráfico sin explicación) y ahora devuelven texto
  útil: probablemente mejora, no regresión.
- `ok_sin_texto` desapareció (17 → 0): efecto esperado de HANK-TECH-162, que dejó de tragar el fallo de
  `_explain`.


## Reglas comunes

- Agregar la entrada de este ticket en `CHANGELOG.md` bajo `## [Sin publicar]` (categoría que
  corresponda), en una línea, con el id del ticket. Otros tickets corren en paralelo y también
  escriben `CHANGELOG.md`: editar con `Edit` insertando la línea, sin reescribir el archivo entero.
- No modificar archivos fuera de la lista `writes` registrada para este ticket en
  `02-System/tickets.json`.
- `TEST_CMD=.venv/bin/pytest -q`; `BUILD_CMD=python -m compileall src`. Ambos deben salir 0 al
  terminar.
- **No invocar `claude` ni la API de Anthropic durante la implementación**: los tests corren sin
  red. La verificación contra las preguntas `M0xx` del golden set se concentra en HANK-TECH-164.

