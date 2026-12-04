---
domain: tech
type: tech-ticket
discovered_from: 20260914-V01_workflow_auditoria_y_chatbot_template
---

# HANK-TECH-130 — Captura de faltantes al backlog: `brief-backlog` + `run-auditoria.sh --capturar`

## Objetivo

Convertir el reporte agregado de faltantes en un brief para `backlog-manager`, invocarlo headless
como etapa opt-in de `run-auditoria.sh`, y registrar en `mapeo_tickets` los tickets que creó o vinculó,
con dedup contra los existentes.

## Contexto

HANK-ADR-025 (captura explícita y opt-in; dedup semántica delegada a `backlog-manager`; pre-dedup por
`mapeo_tickets`). `.claude/agents/backlog-manager.md` ya hace dedup y respeta convenciones
(`scripts/register_ticket.py`, `discovered_from`); solo hay que darle evidencia estructurada. Lista de
tickets vigentes para dedup: leer `02-System/tickets.json` y pasar id + título + status de los
`not_ready | pending | ready | blocked` (genérico; no hardcodear HANK-TECH-118..123).

- **Origen:** sesión `20260914-V01_workflow_auditoria_y_chatbot_template` (plan aprobado 2026-09-14).
- **Esfuerzo estimado:** M.
- **`writes`:** `scripts/auditoria_preguntas.py`, `run-auditoria.sh`, `tests/test_auditoria_preguntas.py`, `tests/test_run_auditoria.py`, `CHANGELOG.md`.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- HANK-TECH-128 — **funcional** y **serialización de escritura** (ambos escriben `run-auditoria.sh` y
  `tests/test_run_auditoria.py`; HANK-TECH-126 escribe `scripts/auditoria_preguntas.py` y
  `tests/test_auditoria_preguntas.py`, transitiva vía HANK-TECH-128).

## Tareas

1. Subcomando `brief-backlog [--corrida C] [--solo-sin-ticket]` en `scripts/auditoria_preguntas.py`:
   imprime Markdown con, por faltante agregado sin `ticket`: `clave`, `tipo`, `n_preguntas`, ids,
   descripción consolidada, propuesta, `discovered_from: auditoria:<corrida>`, evidencia
   (`docs/preguntas/auditoria/FALTANTES.md`, paths de fragmentos), prioridad sugerida (`P1` si
   `n_preguntas ≥ 5` o `tipo == dato`, si no `P2`), y la lista de tickets vigentes para dedup.
   Instrucción explícita al agente: crear los tickets nuevos en `not_ready`, vincular a existentes
   cuando corresponda, y al final devolver **únicamente** un JSON
   `{"mapeo": [{"clave": "...", "ticket": "TECH-NNN", "accion": "creado|vinculado|descartado"}]}`.
   Sobre un registro sin faltantes pendientes imprime `sin faltantes pendientes` y sale 0.
2. Subcomando `aplicar-mapeo` (JSON por stdin → `mapeo_tickets`, fuente `backlog-manager@<corrida>`;
   no pisa entradas con fuente `seed …` ni `manual`).
3. Generalizar `extraer_boleta` a `extraer_json(raw_path, validador)` reutilizable, manteniendo el
   subcomando `extraer-boleta` intacto, y agregar `extraer-mapeo <raw.json>` que valida el esquema
   `{"mapeo": [...]}`.
4. `run-auditoria.sh --capturar [--corrida C]`: `brief-backlog` → `claude --agent backlog-manager
   --name "auditoria:capturar:${STAMP}" --output-format json -p "$BRIEF"` → guardar crudo en
   `history/auditoria/<corrida>/capturar_<STAMP>.json` → `extraer-mapeo` → `aplicar-mapeo` →
   `faltantes` + `render`. `--capturar` **nunca** se ejecuta dentro de `--todo`; `--dry-run --capturar`
   imprime el brief y no invoca nada.
5. Tests: `brief-backlog` excluye claves ya mapeadas y menciona los tickets vigentes; `aplicar-mapeo`
   agrega sin pisar `seed`; `extraer-mapeo` con JSON inválido → `{"mapeo": []}` + exit 0; bash:
   `--capturar --dry-run` no requiere `claude` y sale 0.
6. `.venv/bin/pytest -q`; entrada en `CHANGELOG.md`.

## Criterios de aceptación

- `python3 scripts/auditoria_preguntas.py brief-backlog` sobre el registro actual (sin corridas) imprime `sin faltantes pendientes` y sale 0.
- `./run-auditoria.sh --dry-run --capturar` sale 0 sin `claude` en el `PATH`.
- `grep -c "backlog-manager" run-auditoria.sh` ≥ 1; el `case` de `--todo` no activa `capturar`.
- `.venv/bin/pytest -q` verde; entrada en `CHANGELOG.md` con `HANK-TECH-130`.

## Fuera de alcance

- Crear tickets en este ticket; cambiar `backlog-manager.md`; ejecutar la captura real (HANK-TECH-132).

## Clasificación de archivos

- `scripts/auditoria_preguntas.py`, `run-auditoria.sh`, tests — GENÉRICO.

## Tickets relacionados

- Depende de: HANK-TECH-128 (y HANK-TECH-126 transitiva). Bloquea: HANK-TECH-131.
- Relacionado: HANK-ADR-025, `backlog-rule.md`.

## Precisiones de la revisión (2026-09-14)

Estas precisiones tienen precedencia sobre el texto anterior del ticket.

- `backlog-manager` cierra siempre con el resumen `## Backlog` (`backlog-rule.md`), así que el
  `result` no será únicamente el JSON: el brief pide el JSON `{"mapeo": [...]}` como **último
  bloque** de la respuesta, y `extraer-mapeo` toma la **última** ocurrencia de un objeto con clave
  `"mapeo"` (p. ej. regex `\{[^{}]*"mapeo"\s*:\s*\[.*?\]\s*\}` con `DOTALL`, último match), no el
  primer `{` como `extraer_boleta`.
- Guardar el brief en `history/auditoria/<corrida>/brief_<STAMP>.md` además de pasarlo por `-p`.
- `aplicar-mapeo` persiste solo `accion ∈ {creado, vinculado}`; `descartado` no crea entrada.
- El brief recuerda al agente que el próximo id libre se lee de `02-System/tickets.json`.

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

