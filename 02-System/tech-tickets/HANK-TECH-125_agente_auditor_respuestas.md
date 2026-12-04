---
domain: tech
type: tech-ticket
discovered_from: 20260914-V01_workflow_auditoria_y_chatbot_template
---

# HANK-TECH-125 — Agente `auditor-respuestas` (project-level, read-only) con boleta de completitud y `faltantes`

## Objetivo

Definir el agente que, dado pregunta + respuesta del chatbot + entrada del golden set, emite una
boleta JSON de **completitud** con propuestas concretas de qué falta (dato, conocimiento de dominio,
tool, prompt) para que la respuesta sea completa.

## Contexto

Decisión: **HANK-ADR-025** (`02-System/decisions/HANK-ADR-025_frontera_jurado_auditor.md`): un solo agente,
sin mayoría, dimensión `completitud`, taxonomía cerrada de faltantes; no participa del jurado
(HANK-ADR-017). Golden set: HANK-ADR-024.

Espejo estructural de `.claude/agents/evaluador-dominio.md` (leerlo primero): frontmatter
`name` / `description` / `model: inherit` / `tools: Read, Grep, Glob` / `maxTurns: 20` /
`domain: agents` / `type: agent`; secciones Rol, Contexto de dominio, Criterios, Qué NO evaluás,
Formato de salida obligatorio, Método, Completion criteria.

Se invoca headless desde `run-auditoria.sh` (HANK-TECH-128) con
`claude --agent auditor-respuestas --output-format json -p "<prompt>"`; el orquestador extrae el
primer `{...}` del campo `result` (mismo mecanismo que `extraer_boleta` de `run-jurado.sh`), por lo que
**la respuesta debe ser únicamente el JSON**, sin prosa antes ni después.

- **Origen:** sesión `20260914-V01_workflow_auditoria_y_chatbot_template` (plan aprobado 2026-09-14).
- **Esfuerzo estimado:** M.
- **`writes`:** `.claude/agents/auditor-respuestas.md`, `tests/test_auditor_respuestas_agente.py`, `CHANGELOG.md`.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

Ninguna (HANK-ADR-025 ya aceptada).

## Tareas

1. Escribir `.claude/agents/auditor-respuestas.md`. Entrada esperada en el mensaje: un bloque
   `## Pregunta modelo` (id, categoría, pregunta, `tool_esperada`, `expectativa_preregistrada`,
   `respuesta_esperada`, `estado_curacion`) y un bloque `## Respuesta del chatbot` (tool calls con
   errores/reintentos, `summary` agregado, `explanation`, `status`). Si falta un bloque, pedirlo en
   una línea (no inventar).
2. Contrato de boleta, fijado literal en el agente:
   ```json
   {"veredicto": "aprueba | aprueba_con_reservas | rechaza", "score": 1, "dimension": "completitud",
    "motivo": "una línea", "coincide_tool_esperada": true,
    "faltantes": [{"tipo": "dato | conocimiento_dominio | tool | prompt", "clave": "slug-kebab-max-5-palabras",
                   "descripcion": "qué falta, concreto", "propuesta": "qué agregar (columna, regla, parámetro, instrucción)"}],
    "propuesta_respuesta_esperada": {"resumen": "…", "debe_incluir": [], "no_debe": [], "salvedades": []}}
   ```
   `faltantes: []` cuando `aprueba`. `coincide_tool_esperada: null` si `tool_esperada` es `null`.
   `propuesta_respuesta_esperada` solo cuando `estado_curacion` es `sin_curar` o `migrada`; `null` si
   ya está `curada` o `propuesta`.
3. Criterios: (1) ¿la respuesta cubre lo que la pregunta pide, según `respuesta_esperada` si existe o
   según la rúbrica de dominio si no? (2) ¿la tool elegida coincide con `tool_esperada`? (3) cada gap
   se clasifica: `dato` = columna/dataset ausente (`src/chatbot/data.py` solo deriva `Anio`/`Estacion`
   a partir de `Fecha`); `tool` = capacidad de filtrado/agrupación/cálculo ausente en el dict `TOOLS`
   de `src/chatbot/charts.py`; `conocimiento_dominio` = regla/umbral/salvedad agronómica que el sistema
   no conoce; `prompt` = instrucción de `_system_prompt` en `src/chatbot/agent.py` o formato de la
   explicación. (4) `clave` estable y reutilizable entre preguntas — incluir estos ejemplos literales:
   `filtro-compuesto-campo-lote`, `columna-lluvia`, `columna-temperatura`, `ranking-top-n`,
   `mes-calendario-multianio`, `soporte-animal-por-campo`, `multiples-tool-calls`,
   `bucketing-pasturas-implantadas`, `salvedad-capacidad-maxima`, `fecha-referencia-dataset`.
   Instrucción explícita: reusar una clave existente de la lista antes de inventar una nueva.
4. Qué NO hace: no vota correctitud estadística ni validez de schema (eso es el jurado, HANK-ADR-017);
   no corrige la respuesta; no escribe archivos; no crea tickets.
5. Sección `## Contexto de dominio (reemplazar por proyecto)`: punteros a `CLAUDE.md` (Objetivo del
   proyecto), `02-System/decisions/HANK-ADR-006_*`, `HANK-ADR-007_*`, `HANK-ADR-010_*`, `src/chatbot/charts.py`,
   `src/chatbot/data.py`, `docs/preguntas/01-preguntas/01-preregistro.md` (regla de expresabilidad).
6. `tests/test_auditor_respuestas_agente.py`: parsea el frontmatter (split por `---`; parser mínimo
   `clave: valor`, sin depender de PyYAML) y verifica `name == "auditor-respuestas"`, `tools` ⊆
   `{Read, Grep, Glob}`, `domain: agents`, `type: agent`; el cuerpo contiene los literales
   `"dimension": "completitud"`, los cuatro `tipo`, la palabra `faltantes` y el heading
   `(reemplazar por proyecto)`.
7. `.venv/bin/pytest -q`; entrada en `CHANGELOG.md`.

## Criterios de aceptación

- `grep -c '"dimension": "completitud"' .claude/agents/auditor-respuestas.md` ≥ 1.
- `grep -cE "dato \| conocimiento_dominio \| tool \| prompt" .claude/agents/auditor-respuestas.md` ≥ 1.
- `grep -E "^tools: Read, Grep, Glob$" .claude/agents/auditor-respuestas.md` imprime la línea (y está dentro del frontmatter).
- `grep -n "Contexto de dominio (reemplazar por proyecto)" .claude/agents/auditor-respuestas.md` ≥ 1.
- `grep -c "filtro-compuesto-campo-lote" .claude/agents/auditor-respuestas.md` ≥ 1.
- `.venv/bin/pytest -q tests/test_auditor_respuestas_agente.py` verde; entrada en `CHANGELOG.md` con `HANK-TECH-125`.
- Verificación manual opcional, no bloqueante (costo API): `claude --agent auditor-respuestas --output-format json -p "<prompt con P07 normalizada>"` devuelve `result` parseable como JSON.

## Fuera de alcance

- El orquestador (HANK-TECH-128), la persistencia (HANK-TECH-126), la captura al backlog (HANK-TECH-130).
- Agregar el auditor al jurado o tocar `evaluador-dominio.md` / `run-jurado.sh`.

## Clasificación de archivos

- `.claude/agents/auditor-respuestas.md` — GENÉRICO con bloque de dominio (heading
  `## Contexto de dominio (reemplazar por proyecto)` y la lista de ejemplos de `clave`).
- `tests/test_auditor_respuestas_agente.py` — GENÉRICO.

## Tickets relacionados

- Bloquea: HANK-TECH-128.
- Relacionado: HANK-ADR-017, HANK-ADR-025, HANK-TECH-078 (evaluador-dominio), HANK-TECH-093, HANK-TECH-095.

## Precisiones de la revisión (2026-09-14)

Estas precisiones tienen precedencia sobre el texto anterior del ticket.

- `tool_esperada` puede valer `"ninguna"` (18 de 24 preguntas de ronda 2, pre-registro): en ese
  caso `coincide_tool_esperada = true` si el chatbot **no** ejecutó una tool válida (`status`
  `no_tool` / `failed`) y `false` si sí la ejecutó. `null` solo cuando `tool_esperada` es `null`
  (ronda 1 y generadas sin hipótesis).
- Nivel de heading: usar el mismo que `evaluador-dominio.md` (H1) o H2, indistinto; el criterio
  busca el texto `Contexto de dominio (reemplazar por proyecto)`, no el nivel.
- `description` del frontmatter en **una sola línea**.
- Test: parsear `tools: Read, Grep, Glob` como `set(v.split(", "))` para el `⊆`; para los tipos,
  `for t in ("dato", "conocimiento_dominio", "tool", "prompt"): assert t in body`.

## Reglas comunes

- Agregar la entrada de este ticket en `CHANGELOG.md` bajo `## [Sin publicar]` (categoría que
  corresponda), en una línea, con el id del ticket. Otros tickets corren en paralelo y también
  escriben `CHANGELOG.md`: editar con `Edit` insertando la línea, sin reescribir el archivo entero.
- No modificar archivos fuera de la lista `writes` registrada para este ticket en
  `02-System/tickets.json`.
- `TEST_CMD=.venv/bin/pytest -q`; `BUILD_CMD=python -m compileall src`. Ambos deben salir 0 al
  terminar.
- No invocar `claude` ni la API de Anthropic durante la implementación salvo que el ticket lo pida
  explícitamente (los tests deben correr sin red).

## Frontera genérico / dominio

Este workflow se exporta al `chatbot_template` (HANK-ADR-030). Cada archivo escrito se clasifica en el
ticket como:

- `GENÉRICO`: copiable tal cual a otro proyecto de chatbot.
- `GENÉRICO con bloque de dominio`: el conocimiento del proyecto vive en una sección delimitada por
  comentarios `# --- DOMINIO: <qué> ---` / `# --- FIN DOMINIO ---` (código) o bajo un heading que
  termina en `(reemplazar por proyecto)` (Markdown).
- `DOMINIO`: datos del proyecto, no se copia.

