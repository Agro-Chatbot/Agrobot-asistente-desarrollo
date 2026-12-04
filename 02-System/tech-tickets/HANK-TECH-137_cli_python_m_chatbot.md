---
domain: tech
type: tech-ticket
discovered_from: 20260914-V01_workflow_auditoria_y_chatbot_template
---

# HANK-TECH-137 — CLI `python -m chatbot` (`ask` / `schema` / `tools`) + `examples/cli/` en el template

## Objetivo

Segundo consumidor del core sin dependencia de UI; base para los scripts de auditoría del template
(HANK-TECH-141).

## Contexto

Decisión: **HANK-ADR-028** (CLI dentro del paquete). Usa `run()` / `AgentResult` de HANK-TECH-135,
`load_domain()` de HANK-TECH-134 y `data/sample_forrajero.csv` de HANK-TECH-136.

- **Origen:** sesión `20260914-V01_workflow_auditoria_y_chatbot_template` (plan aprobado 2026-09-14).
- **Esfuerzo estimado:** M.
- **`writes`:** `../chatbot_template/src/chatbot/cli.py`, `../chatbot_template/src/chatbot/__main__.py`, `../chatbot_template/examples/cli/README.md`, `../chatbot_template/examples/cli/preguntar.sh`, `../chatbot_template/tests/test_cli.py`, `../chatbot_template/CHANGELOG.md`, `CHANGELOG.md`.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- HANK-TECH-135 — **funcional** (`run()`).
- HANK-TECH-136 — **funcional** (dataset de ejemplo para los tests).

## Tareas

1. `src/chatbot/cli.py` con `argparse` y subcomandos:
   - `ask "<pregunta>" [--csv PATH] [--domain SPEC] [--out PATH.png] [--json]`: `domain = load_domain(spec)`,
     `df = load_csv(csv or config.CSV_PATH, enrich=domain.enrich)`, `schema_summary`, `run(...)`;
     guarda el PNG en `--out` o en `config.OUTPUT_DIR / "ultimo_grafico.png"`; imprime la explicación
     (o, con `--json`, el dict de `answer_trace` más `"png": <path>`); exit 0 si `ok`/`ok_sin_texto`,
     2 si `no_tool`/`failed`, 1 ante excepción (mensaje a stderr).
   - `schema [--csv] [--domain]`: imprime `schema_summary` (sin API).
   - `tools [--domain]`: nombre + `description` de cada tool de `build_tools(domain)` (sin API).
2. `src/chatbot/__main__.py` → `from chatbot.cli import main; main()`.
3. `examples/cli/preguntar.sh`: loop sobre un `.txt` de preguntas (una por línea) llamando
   `python -m chatbot ask --json`; `examples/cli/README.md` con uso.
4. `tests/test_cli.py`: `schema` y `tools` reales sobre `data/sample_forrajero.csv --domain forrajero`
   (la salida contiene `soporte_animal` y `Estacion`); `ask` con
   `monkeypatch.setattr("chatbot.cli.run", fake)` → PNG creado en `tmp_path` y JSON válido; exit codes
   2 y 1.
5. Verificación + entradas en ambos `CHANGELOG.md`.

## Criterios de aceptación

- `cd "$TEMPLATE_ROOT" && .venv/bin/python -m chatbot tools --domain forrajero | grep -c soporte_animal` = 1.
- `cd "$TEMPLATE_ROOT" && .venv/bin/python -m chatbot tools --domain generic | grep -c soporte_animal` = 0.
- `cd "$TEMPLATE_ROOT" && .venv/bin/python -m chatbot schema --csv data/sample_forrajero.csv --domain forrajero | grep -c Estacion` = 1.
- `cd "$TEMPLATE_ROOT" && .venv/bin/python -m pytest -q` verde; entradas en ambos `CHANGELOG.md` con `HANK-TECH-137`.

## Fuera de alcance

- Modo interactivo/REPL, streaming, telemetría.

## Tickets relacionados

- Depende de: HANK-TECH-135, HANK-TECH-136. Bloquea: HANK-TECH-141, HANK-TECH-142.
- Relacionado: HANK-ADR-028.

## Precisiones de la revisión (2026-09-14)

Estas precisiones tienen precedencia sobre el texto anterior del ticket.

- `--json` se construye desde el único `AgentResult` de `run()` (no llamar `answer_trace` aparte:
  sería una segunda llamada a la API), con claves `{query, calls, summary, explanation, status, png}`.
- `cli.py` hace `from chatbot.agent import run` a nivel de módulo y llama `run(...)` por nombre,
  para que `monkeypatch.setattr("chatbot.cli.run", fake)` funcione.
- `ask` hace `out.parent.mkdir(parents=True, exist_ok=True)` antes de guardar el PNG.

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

