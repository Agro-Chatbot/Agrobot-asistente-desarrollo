---
domain: tech
type: tech-ticket
discovered_from: 20260914-V01_workflow_auditoria_y_chatbot_template
---

# HANK-TECH-140 — `scripts/init.py` del template: instanciación (nombre, dominio, CSV) idempotente

## Objetivo

Un comando que convierta el template clonado en un proyecto concreto: nombre/descripción, dominio
(`generic` | `forrajero` | `pkg.mod:ATTR`) y ruta del CSV, sin pisar la API key ni romper la idempotencia.

## Contexto

Decisión: **HANK-ADR-028** (`init.py` sustituye placeholders sin renombrar el paquete). Patrón:
`~/Asistente/04-Proyectos/cyclops-template/scripts/init.py` (modo interactivo + flags + `--config`
JSON + `--dry-run`; leerlo). `load_domain` de HANK-TECH-134 valida el dominio (importar `src/` vía
`sys.path`). `bootstrap.py` y `settings.json` vienen de HANK-TECH-139.

- **Origen:** sesión `20260914-V01_workflow_auditoria_y_chatbot_template` (plan aprobado 2026-09-14).
- **Esfuerzo estimado:** M.
- **`writes`:** `../chatbot_template/scripts/init.py`, `../chatbot_template/tests/test_init.py`, `../chatbot_template/CHANGELOG.md`, `CHANGELOG.md`.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- HANK-TECH-134 — **funcional** (`load_domain`).
- HANK-TECH-139 — **funcional** (`bootstrap.py`, `.claude/settings.json`).

## Tareas

1. `$TEMPLATE_ROOT/scripts/init.py`: flags `--project-name`, `--description`, `--domain`, `--csv-path`,
   `--config PATH.json`, `-i` (interactivo), `--dry-run`. Validar `--domain` con `load_domain` (error
   legible y exit ≠ 0 si no existe).
2. Efectos (idempotentes; segunda corrida imprime `sin cambios`): (1) reemplaza `{{PROJECT_NAME}}` /
   `{{PROJECT_DESCRIPTION}}` en `README.md` y `CLAUDE.md` si existen (si ya no hay placeholders,
   no-op); (2) crea `.env` desde `.env.example` si no existe y setea `CHATBOT_DOMAIN` / `CSV_PATH`
   sin pisar `ANTHROPIC_API_KEY`; (3) escribe `PROJECT_SLUG` en `.claude/settings.json`; (4) hook de
   extensión `apply_domain_hooks(domain, root, dry_run)` vacío con docstring "HANK-TECH-141 agrega la
   generación de `evaluacion/DOMINIO.md`".
3. `tests/test_init.py` sobre una copia en `tmp_path` (fixture que copia `README.md` stub,
   `.env.example`, `.claude/settings.json`, `src/`): sustituye placeholders; crea `.env` con los
   valores; no pisa una key existente; idempotencia; `--domain no_existe` falla; `--dry-run` no escribe.
4. Verificación + entradas en ambos `CHANGELOG.md`.

## Criterios de aceptación

- `cd "$TEMPLATE_ROOT" && python3 scripts/init.py --dry-run --project-name demo --domain forrajero --csv-path data/sample_forrajero.csv` exit 0 y lista los cambios (con el `python3` del sistema: `init.py` no importa pandas ni dotenv).
- `cd "$TEMPLATE_ROOT" && python3 scripts/init.py --domain no_existe --project-name x --dry-run` exit ≠ 0 con mensaje.
- `cd "$TEMPLATE_ROOT" && python3 scripts/init.py --domain pkg.inexistente:DOMAIN --project-name x --dry-run` exit ≠ 0 con mensaje.
- `git -C "$TEMPLATE_ROOT" status --porcelain README.md` vacío tras el `--dry-run` (`.env` está ignorado).
- `cd "$TEMPLATE_ROOT" && .venv/bin/python -m pytest -q` verde; entradas en ambos `CHANGELOG.md` con `HANK-TECH-140`.

## Fuera de alcance

- Renombrar el paquete `chatbot`; generar el README (HANK-TECH-142); `evaluacion/DOMINIO.md` (HANK-TECH-141).

## Tickets relacionados

- Depende de: HANK-TECH-134, HANK-TECH-139. Bloquea: HANK-TECH-141, HANK-TECH-142.
- Relacionado: HANK-ADR-028, HANK-ADR-030.

## Precisiones de la revisión (2026-09-14)

Estas precisiones tienen precedencia sobre el texto anterior del ticket.

- `init.py` debe correr con el `python3` del sistema (sin `pandas` / `dotenv`): validar `--domain`
  **sin importar `chatbot.domain`**: builtin por nombre contra `{"generic", "forrajero"}`
  (verificando que exista `src/chatbot/domain/<nombre>.py`) y dotted path con
  `importlib.util.find_spec` del módulo; `apply_domain_hooks(spec, root, dry_run)` recibe el
  string y resuelve el `Domain` solo cuando pueda importarlo (HANK-TECH-141 lo usa con el venv).
- `cyclops-template/scripts/init.py` real solo tiene `--config`, `--business-description`,
  `--csv-data-path`, `--github-repo`, `--capabilities`: de ahí se copia el patrón de placeholders
  `{{NAME}}` y la idempotencia; `-i` y `--dry-run` son nuevos.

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

