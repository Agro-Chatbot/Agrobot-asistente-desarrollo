---
domain: tech
type: tech-ticket
discovered_from: 20260914-V01_workflow_auditoria_y_chatbot_template
---

# HANK-TECH-142 — README, CLAUDE.md del template y verificación de portabilidad end-to-end

## Objetivo

Documentar el template para un tercero (clonar → bootstrap → instanciar → correr ejemplos → correr
auditoría) y verificar que un clon limpio funciona de punta a punta.

## Contexto

HANK-ADR-028, HANK-ADR-029, HANK-ADR-030. Patrón de README: `~/Asistente/04-Proyectos/cyclops-template/README.md`
(secciones Requisitos / Clonar y arrancar / tabla "Verificación de portabilidad"). `CLAUDE.md`:
zona de dominio con placeholders + zona toolkit copiada de `cyclops-template/CLAUDE.md` desde
`# Routing de agentes` en adelante, ajustando `TEST_CMD` y quitando agentes que no existen en el
template.

- **Origen:** sesión `20260914-V01_workflow_auditoria_y_chatbot_template` (plan aprobado 2026-09-14).
- **Esfuerzo estimado:** M.
- **`writes`:** `../chatbot_template/README.md`, `../chatbot_template/CLAUDE.md`, `../chatbot_template/docs/portability.md`, `../chatbot_template/CHANGELOG.md`, `CHANGELOG.md`.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- HANK-TECH-137, HANK-TECH-138, HANK-TECH-140, HANK-TECH-141 — **funcionales** (documenta el estado final).

## Tareas

1. `README.md` con `{{PROJECT_NAME}}` / `{{PROJECT_DESCRIPTION}}`: qué es; requisitos (Python ≥ 3.10,
   `claude` CLI opcional para la auditoría); **clonar → `python3 scripts/bootstrap.py` →
   `python3 scripts/init.py …` → `pip install -e ".[dev]"` → ejemplo Streamlit y CLI → `evaluacion/`**;
   "Crear un dominio propio" (campos de `Domain`, `CHATBOT_DOMAIN=mi_pkg.mi_dominio:DOMAIN`, cómo
   agregar una tool de dominio usando `apply_filters` / `require_numeric` / `new_figure`); estructura
   del repo; tests; nota de que `sample_forrajero.csv` es sintético (HANK-ADR-031); tabla de portabilidad.
2. `CLAUDE.md` del template: zona de dominio con placeholders + zona toolkit.
3. Verificación de portabilidad y volcado fechado en `docs/portability.md`:
   `rsync -a --exclude .git --exclude .venv "$TEMPLATE_ROOT/" /tmp/ct_check/ && cd /tmp/ct_check &&
   python3 scripts/bootstrap.py && python3 scripts/init.py --project-name demo --domain forrajero
   --csv-path data/sample_forrajero.csv && "$TEMPLATE_ROOT/.venv/bin/python" -m pytest -q &&
   "$TEMPLATE_ROOT/.venv/bin/python" -m chatbot tools --domain forrajero`.
4. Verificación + entradas en ambos `CHANGELOG.md`.

## Criterios de aceptación

- El comando de portabilidad sale 0; `docs/portability.md` contiene la fecha y el resumen de pytest.
- `grep -c "{{PROJECT_NAME}}" "$TEMPLATE_ROOT/README.md"` ≥ 1 y `grep -c "{{PROJECT_NAME}}" /tmp/ct_check/README.md` = 0.
- `cd "$TEMPLATE_ROOT" && grep -rn "/Users/" . --exclude-dir=.venv --exclude-dir=.git --exclude-dir=output --exclude-dir=history --exclude-dir=.locks --exclude=portability.md --exclude=settings.json --exclude=toolkit-manifest.json --exclude=.env` = 0 líneas.
- `cd "$TEMPLATE_ROOT" && .venv/bin/python -m pytest -q` verde; entradas en ambos `CHANGELOG.md` con `HANK-TECH-142`.

## Fuera de alcance

- Publicar en GitHub (`GITHUB_ENABLED=false` por defecto).

## Tickets relacionados

- Depende de: HANK-TECH-137, HANK-TECH-138, HANK-TECH-140, HANK-TECH-141.
- Relacionado: HANK-ADR-028, HANK-ADR-029, HANK-ADR-030, HANK-ADR-031.

## Precisiones de la revisión (2026-09-14)

Estas precisiones tienen precedencia sobre el texto anterior del ticket.

- Verificación de portabilidad: `rm -rf /tmp/ct_check` antes del `rsync`; `init.py` corre con
  `python3` del sistema (HANK-TECH-140 garantiza que no importa pandas).
- Del `CLAUDE.md` de cyclops (desde `# Routing de agentes`) quitar las filas/subsecciones de
  agentes que HANK-TECH-139 no copió (`sanity-auditor`, `run-sanity.sh`, `system_map`, `run-docs.sh`,
  `run-jurado.sh`, telemetría) y la sección "Arranque de instancia" de cyclops; agregar la fila
  `Auditoría de completitud | Main → auditor | ./evaluacion/run-auditoria.sh`.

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

