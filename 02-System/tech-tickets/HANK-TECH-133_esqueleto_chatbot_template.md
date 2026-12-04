---
domain: tech
type: tech-ticket
discovered_from: 20260914-V01_workflow_auditoria_y_chatbot_template
---

# HANK-TECH-133 — Esqueleto del repo `chatbot_template` con el core copiado verbatim (baseline verde)

## Objetivo

Crear `~/Asistente/04-Proyectos/chatbot_template/` como repo git propio con packaging, venv y el
core actual copiado sin cambios, de modo que `pytest` esté verde desde la primera ola y los tickets
siguientes solo desacoplen.

## Contexto

Decisiones: **HANK-ADR-026** (copia + desacople en repo hermano), **HANK-ADR-028** (layout: core sin UI,
`streamlit` como extra opcional), **HANK-ADR-029** (tickets que escriben fuera del repo). Precedente de
repo-template: `~/Asistente/04-Proyectos/cyclops-template/` (`LICENSE`, README con "clonar →
bootstrap → instanciar").

Origen a copiar (solo lectura): `src/chatbot/{__init__,config,llm,data,charts,agent}.py`
(**no** `ui_theme.py`, es CSS de Streamlit), `tests/{conftest,test_data,test_charts,test_agent}.py`,
`tests/test_agent_explain_leak.py` (fusionar su único test dentro de `test_agent.py`),
`data/sample.csv`, `.env.example`, `.gitignore`, `pyproject.toml` (como referencia de metadatos).

- **Origen:** sesión `20260914-V01_workflow_auditoria_y_chatbot_template` (plan aprobado 2026-09-14).
- **Esfuerzo estimado:** M.
- **`writes`:** `../chatbot_template/pyproject.toml`, `../chatbot_template/.gitignore`, `../chatbot_template/.env.example`, `../chatbot_template/LICENSE`, `../chatbot_template/CHANGELOG.md`, `../chatbot_template/README.md`, `../chatbot_template/src/chatbot/__init__.py`, `../chatbot_template/src/chatbot/config.py`, `../chatbot_template/src/chatbot/llm.py`, `../chatbot_template/src/chatbot/data.py`, `../chatbot_template/src/chatbot/charts.py`, `../chatbot_template/src/chatbot/agent.py`, `../chatbot_template/tests/conftest.py`, `../chatbot_template/tests/test_data.py`, `../chatbot_template/tests/test_charts.py`, `../chatbot_template/tests/test_agent.py`, `../chatbot_template/data/sample.csv`, `../chatbot_template/output/.gitkeep`, `CHANGELOG.md`.

## Prioridad

`P0 — Bloqueante`

## Dependencias

Ninguna.

## Tareas

1. `mkdir -p "$TEMPLATE_ROOT"`; abortar con mensaje si ya existe y no está vacío.
2. Copiar los archivos de origen listados arriba. En `.env.example` agregar la línea
   `CHATBOT_DOMAIN=generic` (con comentario: `generic | forrajero | pkg.mod:ATTR`).
3. `pyproject.toml` nuevo: `name = "chatbot"`, `version = "0.1.0"`, `requires-python = ">=3.10"`,
   `dependencies = ["python-dotenv>=1.0.1", "anthropic>=0.40", "pandas>=2.0", "matplotlib>=3.7"]`
   (**sin** streamlit); `[project.optional-dependencies] streamlit = ["streamlit>=1.30"]`,
   `dev = ["pytest>=7.0", "streamlit>=1.30"]`; `[tool.setuptools.packages.find] where = ["src"]`;
   `[tool.pytest.ini_options] pythonpath = ["src"]`, `testpaths = ["tests"]`.
4. `.gitignore` a partir del actual: `data/*.csv` con excepciones `!data/sample.csv` y
   `!data/sample_forrajero.csv`; `data/*.xlsx`; `output/`; `history/`; `.env`; `.env.*` (excepto
   `.env.example`); `.venv/`; `.locks/`; `__pycache__/`; `*.egg-info/`; `.DS_Store`.
5. `LICENSE` MIT (copiar de `cyclops-template/LICENSE`), `CHANGELOG.md` con cabecera Keep-a-Changelog
   y `## [Sin publicar]` / `### Added` con la entrada de este ticket, `README.md` stub de ~5 líneas con
   `{{PROJECT_NAME}}` y `{{PROJECT_DESCRIPTION}}` (el README final es HANK-TECH-142), `output/.gitkeep`.
6. `cd "$TEMPLATE_ROOT" && python3 -m venv .venv && .venv/bin/pip install -e ".[dev]"`. Si falla por
   red, documentar en el README stub el fallback con el venv de `2026Q3_Chatbot`; los tests igual
   deben pasar con el fallback.
7. `git init -b main && git add -A && git commit -m "HANK-TECH-133: esqueleto chatbot_template (core copiado verbatim)"`.
8. Entrada en `CHANGELOG.md` local.

## Criterios de aceptación

- `cd "$TEMPLATE_ROOT" && .venv/bin/python -m pytest -q` → verde (mismos tests que el origen).
- `git -C "$TEMPLATE_ROOT" log --oneline | wc -l` = 1; `git -C "$TEMPLATE_ROOT" status --porcelain` vacío.
- `cd "$TEMPLATE_ROOT" && python3 -c "import tomllib;d=tomllib.load(open('pyproject.toml','rb'));assert not any('streamlit' in x for x in d['project']['dependencies']);assert any('streamlit' in x for x in d['project']['optional-dependencies']['streamlit']);print('ok')"` imprime `ok`.
- `git -C "$TEMPLATE_ROOT" ls-files | grep -c "^.venv/"` = 0.
- `test ! -f "$TEMPLATE_ROOT/src/chatbot/ui_theme.py"` y `test ! -f "$TEMPLATE_ROOT/app.py"`.
- `grep -rn "2026Q3_Chatbot" "$TEMPLATE_ROOT" --exclude-dir=.venv --exclude-dir=.git` = 0 líneas.
- `git -C "$PROJECT_ROOT" status --porcelain -- src tests app.py scripts` vacío.
- Entrada en `CHANGELOG.md` local con `HANK-TECH-133`.

## Fuera de alcance

- Desacoplar dominio (HANK-TECH-134), CLI (HANK-TECH-137), examples (HANK-TECH-138), toolkit (HANK-TECH-139), README final (HANK-TECH-142).

## Tickets relacionados

- Bloquea: HANK-TECH-134, HANK-TECH-136, HANK-TECH-139.
- Relacionado: HANK-ADR-026, HANK-ADR-028, HANK-ADR-029.

## Precisiones de la revisión (2026-09-14)

Estas precisiones tienen precedencia sobre el texto anterior del ticket.

- `tests/test_agent_explain_leak.py` define helpers propios (`_make_tool_use_block`,
  `_make_sdk_response`) además de `test_no_figure_leak_on_explain_error`: mover el test a
  `test_agent.py` reutilizando los helpers que ya existan ahí; si no existen, mover también los
  helpers. No dejar dos copias.
- Orden: crear `.gitignore` **antes** de `python3 -m venv .venv`, para que el commit inicial no
  arrastre `.venv/`.
- `.gitignore`: usar `output/*` + `!output/.gitkeep` (no `output/` a secas, que ignoraría el
  `.gitkeep`); agregar también `.claude/settings.local.json` (lo necesita HANK-TECH-139).
- `.env.example`: `CHATBOT_DOMAIN=generic` va bajo la sección `# Datos`.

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

