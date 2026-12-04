---
domain: tech
type: tech-ticket
discovered_from: 20260914-V01_workflow_auditoria_y_chatbot_template
---

# HANK-TECH-139 — Capa toolkit del template (agentes, hooks, reglas, registros, bootstrap, runners) desde `cyclops-template`

## Objetivo

Que el template traiga el núcleo de ejecución del toolkit agéntico (agentes, reglas, hooks,
registros, `bootstrap.py`, `run-ticket.sh` / `run-parallel.sh`) saneado y sin rutas absolutas, para
que un chatbot nuevo pueda ejecutar tickets y, en HANK-TECH-141, la auditoría.

## Contexto

Decisión: **HANK-ADR-030** (opción C: núcleo de ejecución + un auditor; sin sanity/system_map/telemetría/
jurado). Fuente saneada: `~/Asistente/04-Proyectos/cyclops-template/` (`scripts/bootstrap.py`
idempotente que inyecta `PROJECT_ROOT` en `.claude/settings.json` y `.claude/toolkit-manifest.json`;
leer su README). Los agentes se copian desde **este** proyecto (`$PROJECT_ROOT/.claude/agents/`) porque
son la versión más reciente, excluyendo `evaluador-dominio.md` (específico del TP) y `*.bak`.

- **Origen:** sesión `20260914-V01_workflow_auditoria_y_chatbot_template` (plan aprobado 2026-09-14).
- **Esfuerzo estimado:** M.
- **`writes`:** `../chatbot_template/.claude/settings.json`, `../chatbot_template/.claude/toolkit-manifest.json`, `../chatbot_template/.claude/hooks/close_session.py`, `../chatbot_template/.claude/hooks/extract_usage.py`, `../chatbot_template/.claude/rules/`, `../chatbot_template/.claude/agents/`, `../chatbot_template/scripts/bootstrap.py`, `../chatbot_template/scripts/register_ticket.py`, `../chatbot_template/scripts/update_ticket_status.py`, `../chatbot_template/scripts/list_sessions.py`, `../chatbot_template/run-ticket.sh`, `../chatbot_template/run-parallel.sh`, `../chatbot_template/02-System/tickets.json`, `../chatbot_template/02-System/decisions.json`, `../chatbot_template/02-System/tech-tickets/_TEMPLATE.md`, `../chatbot_template/02-System/decisions/_TEMPLATE.md`, `../chatbot_template/01-Stories/_TEMPLATE.md`, `../chatbot_template/docs/sessions/_TEMPLATE.md`, `../chatbot_template/docs/sessions.md`, `../chatbot_template/.locks/.gitkeep`, `../chatbot_template/tests/test_toolkit_bootstrap.py`, `../chatbot_template/CHANGELOG.md`, `CHANGELOG.md`.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- HANK-TECH-133 — **funcional** (esqueleto del template).

## Tareas

1. Copiar de `cyclops-template`: `scripts/{bootstrap,register_ticket,update_ticket_status,list_sessions}.py`,
   `run-ticket.sh`, `run-parallel.sh`, `.claude/hooks/*.py` (sin `.bak`), `.claude/rules/*.md` (sin
   `.bak`), `01-Stories/_TEMPLATE.md`, `02-System/tech-tickets/_TEMPLATE.md`,
   `02-System/decisions/_TEMPLATE.md`, `docs/sessions/_TEMPLATE.md`, `docs/sessions.md` (índice vacío).
2. Copiar agentes desde `$PROJECT_ROOT/.claude/agents/*.md` excluyendo `evaluador-dominio.md` y
   `*.bak`. (El agente `auditor.md` lo agrega HANK-TECH-141.)
3. `.claude/settings.json` con hooks `Stop`/`SessionEnd` como en cyclops y bloque `env`:
   `PROJECT_SLUG="chatbot-template"`, `PROJECT_ROOT=""`, `SESSIONS_DIR="docs/sessions"`,
   `SESSIONS_INDEX="docs/sessions.md"`, `TZ_OFFSET_HOURS="-3"`, `TZ_LABEL="ART"`,
   `GITHUB_ENABLED="false"`, `GITHUB_REPO=""`, `GIT_DEFAULT_BRANCH="main"`.
   `.claude/toolkit-manifest.json` con `TEST_CMD=".venv/bin/python -m pytest -q"`,
   `BUILD_CMD="python -m compileall src"`, `PROJECT_ROOT=""` y el resto de claves que use `bootstrap.py`.
4. Registros vacíos: `02-System/tickets.json` `{"version": "1.0", "updated_at": "...", "tickets": []}`,
   `02-System/decisions.json` `{"version": "1.0", "updated_at": "...", "decisions": []}`;
   `.locks/.gitkeep`.
5. Correr `cd "$TEMPLATE_ROOT" && python3 scripts/bootstrap.py` una vez.
6. `tests/test_toolkit_bootstrap.py`: sobre una copia en `tmp_path` de `.claude/` + `scripts/bootstrap.py`,
   correrlo deja `PROJECT_ROOT` = la ruta de la copia y una segunda corrida no cambia los archivos.
7. Verificación + entradas en ambos `CHANGELOG.md`.

## Criterios de aceptación

- `cd "$TEMPLATE_ROOT" && python3 scripts/bootstrap.py` exit 0; `bash run-parallel.sh --dry-run --wave` exit 0 con registro vacío.
- `cd "$TEMPLATE_ROOT" && grep -rlnE "cyclops|BUSINESS_DESCRIPTION|2026Q3_Chatbot|forraj" .claude scripts run-*.sh docs/sessions.md` = 0 archivos.
- `ls "$TEMPLATE_ROOT/.claude/agents" | grep -c evaluador` = 0; `ls "$TEMPLATE_ROOT/.claude/agents" | wc -l` ≥ 10.
- `cd "$TEMPLATE_ROOT" && .venv/bin/python -m pytest -q` verde; entradas en ambos `CHANGELOG.md` con `HANK-TECH-139`.

## Fuera de alcance

- `run-sanity.sh`, `scripts/system_map.py`, `scripts/kb_search.py`, telemetría, `run-docs.sh`,
  `run-jurado.sh` (reemplazado por la auditoría en HANK-TECH-141); `scripts/init.py` (HANK-TECH-140).

## Tickets relacionados

- Depende de: HANK-TECH-133. Bloquea: HANK-TECH-140.
- Relacionado: HANK-ADR-029, HANK-ADR-030.

## Precisiones de la revisión (2026-09-14)

Estas precisiones tienen precedencia sobre el texto anterior del ticket.

- `$PROJECT_ROOT/.claude/agents/architect.md` contiene la ruta absoluta de `2026Q3_Chatbot`
  (líneas ~19 y ~54): al copiarlo, reemplazar por "la raíz del proyecto (`PROJECT_ROOT` del
  manifiesto)". Revisar el resto de agentes con `grep -n "2026Q3\|/Users/"` antes de dar por bueno.
- `cyclops-template/run-ticket.sh` tiene `"project": "cyclops-template"` en un comentario:
  reemplazar por `"project": "<slug>"`.
- `docs/sessions.md`: reescribir con solo la cabecera y las tablas vacías (el de cyclops trae filas
  reales).
- `toolkit-manifest.json`: las 18 claves de cyclops (`BUILD_CMD, COORDINATOR_AGENT_NAME,
  DECISIONS_REGISTRY, GITHUB_ENABLED, GITHUB_REPO, GIT_DEFAULT_BRANCH, HISTORY_DIR,
  MAX_REVIEW_ITERATIONS, PROJECT_ROOT, PROJECT_SLUG, REGISTRY, SESSIONS_DIR, SESSIONS_INDEX,
  STORY_DIRS, TECH_DIRS, TEST_CMD, TZ_OFFSET_HOURS, TZ_LABEL`) con valores del template;
  `bootstrap.py` solo escribe `PROJECT_ROOT` y reporta placeholders `""` del `env`.
- No copiar la clave `CSV_DATA_PATH` del `settings.json` de cyclops.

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

