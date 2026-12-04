---
domain: tech
type: tech-ticket
discovered_from: 20260914-V01_workflow_auditoria_y_chatbot_template
---

# HANK-TECH-141 — Workflow de auditoría de preguntas en `evaluacion/` del template con frontera genérico/dominio

## Objetivo

Copiar el workflow de testeo de preguntas (golden set + agente auditor + scripts + `run-auditoria.sh`)
al template separando lo reusable (formato, parser, runner, boleta, orquestación) de lo forrajero
(contenido del golden set, criterios de juicio), para que cualquier chatbot instanciado desde el
template lo tenga desde el día uno.

## Contexto

Decisión: **HANK-ADR-030**. Insumo: la sección `## Exportables (chatbot_template)` de
`$PROJECT_ROOT/docs/preguntas/auditoria/README.md` (HANK-TECH-131) clasifica cada archivo del workflow como
GENÉRICO / GENÉRICO con bloque de dominio / DOMINIO, y cada archivo con bloque de dominio lleva
marcadores `# --- DOMINIO: … ---` / `# --- FIN DOMINIO ---` o un heading `(reemplazar por proyecto)`.

## Inventario de origen

(Completar por Main antes de `ready`, con los paths reales que dejó HANK-TECH-124..131.)

| Artefacto | Path en `2026Q3_Chatbot` | Clasificación |
|---|---|---|
| Golden set (script) | `scripts/preguntas_modelo.py` | GENÉRICO con bloque de dominio (`build`) |
| Golden set (datos) | `docs/preguntas/modelo/preguntas_modelo.json`, `PREGUNTAS_MODELO.md` | DOMINIO (ejemplo) |
| Registro de auditoría | `scripts/auditoria_preguntas.py` | GENÉRICO |
| Runner batch | `scripts/run_modelo.py` | GENÉRICO con bloque de dominio (`responder`) |
| Orquestador | `run-auditoria.sh` | GENÉRICO |
| Agente auditor | `.claude/agents/auditor-respuestas.md` | GENÉRICO con bloque de dominio (heading) |
| Skill | `.claude/skills/generar-preguntas-modelo/SKILL.md` | GENÉRICO con bloque de dominio |
| Tests | `tests/test_preguntas_modelo.py`, `test_auditoria_preguntas.py`, `test_run_modelo.py`, `test_run_auditoria.py`, `test_auditor_respuestas_agente.py` | GENÉRICO |
| README | `docs/preguntas/auditoria/README.md` | GENÉRICO con bloque de dominio |

- **Origen:** sesión `20260914-V01_workflow_auditoria_y_chatbot_template` (plan aprobado 2026-09-14).
- **Esfuerzo estimado:** L.
- **`writes`:** `../chatbot_template/evaluacion/README.md`, `../chatbot_template/evaluacion/golden/_TEMPLATE.md`, `../chatbot_template/evaluacion/golden/ejemplos/forrajero.md`, `../chatbot_template/evaluacion/scripts/`, `../chatbot_template/evaluacion/run-auditoria.sh`, `../chatbot_template/evaluacion/DOMINIO.md`, `../chatbot_template/.claude/agents/auditor.md`, `../chatbot_template/.claude/skills/`, `../chatbot_template/scripts/init.py`, `../chatbot_template/.gitignore`, `../chatbot_template/tests/test_evaluacion.py`, `../chatbot_template/CHANGELOG.md`, `CHANGELOG.md`.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- HANK-TECH-137 — **funcional** (CLI / `run()` del template como adaptador del runner).
- HANK-TECH-140 — **funcional** y **serialización de escritura** (`scripts/init.py`).
- HANK-TECH-131 — **funcional** (inventario de exportables del proyecto origen).

## Tareas

1. Layout en el template: `evaluacion/README.md`, `evaluacion/golden/_TEMPLATE.md` (formato del
   golden set con 3 filas de ejemplo comentadas), `evaluacion/golden/ejemplos/forrajero.json` (copia
   del golden set del proyecto, con `respuesta_esperada` tal como esté), `evaluacion/scripts/`
   (`preguntas_modelo.py`, `auditoria_preguntas.py`, `run_modelo.py` adaptados),
   `evaluacion/run-auditoria.sh`, `evaluacion/DOMINIO.md` (generado), `.claude/agents/auditor.md`.
2. Frontera: en `preguntas_modelo.py`, el bloque `DOMINIO` de `build` se reemplaza por una lectura
   genérica de `evaluacion/golden/preguntas.md` (formato `- **Pxx** — texto` bajo `## Categoría`,
   parser copiado de `scripts/preguntas_io.py`); en `run_modelo.py`, `responder()` usa
   `chatbot.agent.run(...)` / `answer_trace` del template con `load_domain()`, dataset y dominio desde
   `.env` (`CSV_PATH`, `CHATBOT_DOMAIN`), sin literales; `auditoria_preguntas.py` con
   `mapeo_tickets: {}` inicial; `run-auditoria.sh` con paths relativos a `evaluacion/`;
   `auditor.md`: mismo contrato de boleta, y el heading "Contexto de dominio" reemplazado por
   "Leé `evaluacion/DOMINIO.md` antes de juzgar".
3. Extender `scripts/init.py::apply_domain_hooks` para escribir `evaluacion/DOMINIO.md` desde
   `domain.audit_context` y copiar `evaluacion/golden/ejemplos/<dominio>.json` a
   `evaluacion/golden/preguntas_modelo.json` si existe y no hay uno (generic → registro vacío).
4. `.gitignore` del template: agregar `evaluacion/_fragmentos/` y `history/`.
5. `evaluacion/README.md`: cómo llenar el golden set, `run-auditoria.sh --dry-run`, leer el reporte,
   costo estimado, cómo agregar preguntas.
6. `tests/test_evaluacion.py`: parser del golden sobre `_TEMPLATE.md` y el ejemplo forrajero;
   `bash evaluacion/run-auditoria.sh --dry-run` exit 0 sin `claude`; `init.py --domain forrajero` en
   `tmp_path` genera `DOMINIO.md` no vacío que contiene "campaña"; tests genéricos de
   `auditoria_preguntas.py` copiados y adaptados a los paths de `evaluacion/`.
7. Verificación + entradas en ambos `CHANGELOG.md`.

## Criterios de aceptación

- `cd "$TEMPLATE_ROOT" && grep -rln "forraj\|Tapalqu\|Cuenca del Salado\|tapalqueii" evaluacion/scripts evaluacion/run-auditoria.sh .claude/agents/auditor.md` = 0 archivos.
- `cd "$TEMPLATE_ROOT" && bash evaluacion/run-auditoria.sh --dry-run` exit 0.
- `cd "$TEMPLATE_ROOT" && python3 scripts/init.py --project-name demo --domain forrajero --csv-path data/sample_forrajero.csv --dry-run` menciona `evaluacion/DOMINIO.md`.
- `cd "$TEMPLATE_ROOT" && .venv/bin/python -m pytest -q` verde; entradas en ambos `CHANGELOG.md` con `HANK-TECH-141`.

## Fuera de alcance

- Jurado de 3 agentes (`run-jurado.sh`, HANK-ADR-017); correr la auditoría real (API); la skill de
  generación de preguntas (se copia tal cual a `.claude/skills/` si HANK-TECH-129 está `done`, sin adaptar).

## Tickets relacionados

- Depende de: HANK-TECH-137, HANK-TECH-140, HANK-TECH-131. Bloquea: HANK-TECH-142.
- Relacionado: HANK-ADR-023, HANK-ADR-024, HANK-ADR-025, HANK-ADR-030.

## Precisiones de la revisión (2026-09-14)

Estas precisiones tienen precedencia sobre el texto anterior del ticket.

- **Un solo contrato para el golden set del template:** `evaluacion/golden/preguntas.md` es la
  fuente editable (formato `- **Pxx** — texto` bajo `## Categoría`, parser copiado de
  `$PROJECT_ROOT/scripts/preguntas_io.py`) y `evaluacion/golden/preguntas_modelo.json` es el
  generado por `build`. El ejemplo forrajero es `evaluacion/golden/ejemplos/forrajero.md` (derivado
  de `docs/preguntas/01-preguntas/01-preguntas.md` + `01-preguntas_normalizadas.md`); `init.py
  --domain forrajero` lo copia a `golden/preguntas.md` si no existe y corre `build`. Con `generic`,
  `golden/preguntas.md` se crea desde `_TEMPLATE.md`. (Corrige las tareas 1-3 y `writes`.)
- Origen (solo lectura) a copiar: los paths de la tabla `## Inventario de origen` en
  `$PROJECT_ROOT` (`scripts/preguntas_modelo.py`, `scripts/auditoria_preguntas.py`,
  `scripts/run_modelo.py`, `run-auditoria.sh`, `.claude/agents/auditor-respuestas.md`,
  `.claude/skills/generar-preguntas-modelo/SKILL.md`, los 5 tests) y
  `$PROJECT_ROOT/docs/preguntas/auditoria/README.md` (sección Exportables).
- HANK-TECH-129 está `done` por transitividad (HANK-TECH-131 depende de él): la skill se copia tal cual.
- `.gitignore`: agregar solo `evaluacion/_fragmentos/` (`history/` ya lo puso HANK-TECH-133).

## Reglas comunes

- `PROJECT_ROOT` es la raíz de este repo (`2026Q3_Chatbot`);
  `TEMPLATE_ROOT="$(dirname "$PROJECT_ROOT")/chatbot_template"`
  (= `/Users/lreinoso/Asistente/04-Proyectos/chatbot_template`). Todo path de `writes` con prefijo
  `../chatbot_template/` es relativo a `PROJECT_ROOT` (HANK-ADR-029).
- **NO tocar** `src/`, `app.py`, `tests/`, `scripts/` ni `.claude/` de `2026Q3_Chatbot` (solo lectura
  para copiar). Único archivo local escribible: `CHANGELOG.md` (una línea bajo `## [Sin publicar]`,
  insertada con `Edit`, con el id del ticket; otros tickets lo editan en paralelo).
- También agregar la entrada del ticket en `$TEMPLATE_ROOT/CHANGELOG.md` (`## [Sin publicar]`).
- Verificación obligatoria al terminar (ambos con exit 0):
  `cd "$TEMPLATE_ROOT" && .venv/bin/python -m pytest -q` y
  `cd "$TEMPLATE_ROOT" && .venv/bin/python -m compileall -q src`.
  Fallback si `$TEMPLATE_ROOT/.venv` no existe o está roto:
  `cd "$TEMPLATE_ROOT" && "$PROJECT_ROOT/.venv/bin/python" -m pytest -q` (el `pythonpath=["src"]`
  de pytest tiene precedencia sobre el editable de este repo).
- **NO correr `git add` / `git commit` dentro de `$TEMPLATE_ROOT`** (lo hace Main al cierre de cada
  ola, HANK-ADR-029). Excepción única: HANK-TECH-133 hace `git init` + commit inicial.
- `TEST_CMD=.venv/bin/pytest -q` de este repo sigue corriendo y debe seguir en verde (no cambia
  nada acá). El code-reviewer debe revisar los archivos bajo `$TEMPLATE_ROOT`, no el árbol local.
- HANK-ADR-004 vigente en el template: sin capa de abstracción del LLM; SDK `anthropic` directo.
- No invocar la API de Anthropic durante la implementación; los tests corren sin red.

