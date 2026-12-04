---
domain: tech
type: tech-ticket
discovered_from: 20260914-V01_workflow_auditoria_y_chatbot_template
---

# HANK-TECH-138 — Ejemplo Streamlit en `examples/streamlit/` del template (app + ui_theme + config.toml) con smoke test `AppTest`

## Objetivo

Streamlit como ejemplo, no como core: la app actual adaptada a `Domain`, con su CSS y su
`config.toml` al lado, y un smoke test con `streamlit.testing.v1.AppTest`.

## Contexto

Decisión: **HANK-ADR-028**. Origen (solo lectura): `$PROJECT_ROOT/app.py`,
`$PROJECT_ROOT/src/chatbot/ui_theme.py`, `$PROJECT_ROOT/.streamlit/config.toml` (HANK-ADR-021/022 se
copian tal cual, sin cambios visuales). `streamlit` está en el extra `dev` del template (HANK-TECH-133).

- **Origen:** sesión `20260914-V01_workflow_auditoria_y_chatbot_template` (plan aprobado 2026-09-14).
- **Esfuerzo estimado:** M.
- **`writes`:** `../chatbot_template/examples/streamlit/app.py`, `../chatbot_template/examples/streamlit/ui_theme.py`, `../chatbot_template/examples/streamlit/.streamlit/config.toml`, `../chatbot_template/examples/streamlit/README.md`, `../chatbot_template/tests/test_example_streamlit.py`, `../chatbot_template/CHANGELOG.md`, `CHANGELOG.md`.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- HANK-TECH-135 — **funcional** (`answer(query, df, schema, domain)`).
- HANK-TECH-136 — **funcional** (dataset de ejemplo).

## Tareas

1. Copiar `app.py` → `examples/streamlit/app.py`, `ui_theme.py` → `examples/streamlit/ui_theme.py`,
   `config.toml` → `examples/streamlit/.streamlit/config.toml`.
2. Adaptar `app.py`: `from ui_theme import THEME_CSS` (mismo directorio); `domain = load_domain()`;
   `st.set_page_config(page_icon=domain.icon, ...)`; `_load()` con `load_csv(config.CSV_PATH,
   enrich=domain.enrich)`; expander de ejemplos desde `domain.example_questions` (oculto si vacío);
   `answer(query, df, schema, domain)`; título genérico ("Chatbot de datos" o `domain.description`).
   Sin literales forrajeros.
3. `examples/streamlit/README.md`: `pip install -e ".[streamlit]"`, `cd examples/streamlit &&
   streamlit run app.py` (el `config.toml` se lee del cwd), variables de `.env` (`CSV_PATH`,
   `CHATBOT_DOMAIN`).
4. `tests/test_example_streamlit.py`: `at = AppTest.from_file("examples/streamlit/app.py"); at.run();
   assert not at.exception; assert at.title` (con `CSV_PATH` apuntando a `data/sample_forrajero.csv` y
   `CHATBOT_DOMAIN=forrajero` vía `monkeypatch.setenv` antes de importar). Segundo test:
   `monkeypatch.setattr("chatbot.agent.answer", fake)` + `at.chat_input[0].set_value("q").run()` →
   `len(at.image) == 1`; si `chat_input` no está soportado por `AppTest` en la versión instalada,
   documentarlo en el test y dejar solo el primero.
5. Verificación + entradas en ambos `CHANGELOG.md`.

## Criterios de aceptación

- `test ! -f "$TEMPLATE_ROOT/app.py"`; `grep -rn "streamlit" "$TEMPLATE_ROOT/src/chatbot/"` = 0.
- `grep -c "forraj\|Lote\|recurso\|pastura" "$TEMPLATE_ROOT/examples/streamlit/app.py"` = 0.
- `cd "$TEMPLATE_ROOT" && .venv/bin/python -m pytest -q` verde; entradas en ambos `CHANGELOG.md` con `HANK-TECH-138`.

## Fuera de alcance

- Cambios visuales; auth; deploy.

## Tickets relacionados

- Depende de: HANK-TECH-135, HANK-TECH-136. Bloquea: HANK-TECH-142.
- Relacionado: HANK-ADR-003, HANK-ADR-021, HANK-ADR-022, HANK-ADR-028.

## Precisiones de la revisión (2026-09-14)

Estas precisiones tienen precedencia sobre el texto anterior del ticket.

- `chatbot.config` lee `.env` en import: en los tests usar
  `monkeypatch.setattr("chatbot.config.CSV_PATH", Path(...)/"data/sample_forrajero.csv")` y
  `monkeypatch.setattr("chatbot.config.CHATBOT_DOMAIN", "forrajero")` (no `setenv`), y `load_domain()`
  lee `config.CHATBOT_DOMAIN` en tiempo de llamada (HANK-TECH-134).
- Streamlit instalado: 1.63.0; `AppTest` soporta `chat_input[0].set_value(...)`, `at.image`,
  `at.title`. El parche de `chatbot.agent.answer` se aplica **antes** de `at.run()` (el script
  re-ejecuta `from chatbot.agent import answer` en cada run).
- `st.set_page_config` sigue siendo el primer comando de Streamlit; `load_domain()` antes es solo
  Python.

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

