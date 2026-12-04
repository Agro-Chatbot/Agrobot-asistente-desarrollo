---
domain: tech
type: tech-ticket
discovered_from: 20260914-V01_workflow_auditoria_y_chatbot_template
---

# HANK-TECH-127 — Runner batch `scripts/run_modelo.py`: corre preguntas del golden set con `answer_trace` y escribe fragmentos por corrida

## Objetivo

Generalizar `scripts/run_pregunta.py` al golden set: seleccionar preguntas por id/filtros, correr
`answer_trace` una vez por entrada y escribir fragmentos atómicos en
`docs/preguntas/modelo/_fragmentos/<corrida>/<id>.json`, con `--dry-run` sin API.

## Contexto

HANK-ADR-020 (un fragmento por pregunta, escritura atómica, `status: "error"` si `answer_trace` lanza),
HANK-ADR-024 (golden set). `scripts/run_pregunta.py` ya tiene todo lo reutilizable — **no modificarlo**
(sigue sirviendo a la ronda 2); copiar/adaptar: `sys.path.insert(0, PROJECT_ROOT/"src")`,
`load_csv(config.CSV_PATH)` + `schema_summary(df)` una sola vez por proceso,
`answer_trace(texto, df, schema)` (firma en `src/chatbot/agent.py`) con captura de excepción →
`status: "error"` + `traceback`, `_write_fragment` con `mkstemp` + `os.replace`, `_dry_run_trace` con
`ADVERSARIAL_EXPLANATION`.

**Contrato del fragmento** (lo consume `scripts/auditoria_preguntas.py`, HANK-TECH-126, en paralelo):
`{schema_version: 1, id, grupo, variante, corrida, categoria, model, csv_rows, timestamp, duration_s,
dry_run, query, calls: [{name, input, error?}], summary, explanation, status}` con
`status ∈ {ok, ok_sin_texto, no_tool, failed, error}`. `corrida` = `YYYYMMDD-HHMMSS`.

El import de `chatbot.agent.answer_trace`, `chatbot.data` y `chatbot.config` es el **único punto de
contacto con el chatbot**: concentrarlo en una función `responder(texto) -> dict` dentro de un bloque
`# --- DOMINIO: adaptador al chatbot ---` / `# --- FIN DOMINIO ---`.

- **Origen:** sesión `20260914-V01_workflow_auditoria_y_chatbot_template` (plan aprobado 2026-09-14).
- **Esfuerzo estimado:** M.
- **`writes`:** `scripts/run_modelo.py`, `tests/test_run_modelo.py`, `docs/preguntas/modelo/_fragmentos/`, `CHANGELOG.md`.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- HANK-TECH-124 — **funcional** (lee `docs/preguntas/modelo/preguntas_modelo.json`).

## Tareas

1. CLI (`argparse`): selección `--id M007` (repetible) | `--todas` | `--pendientes` (sin fragmento en
   la corrida); filtros combinables `--variante {unica,literal,normalizada,generada}`,
   `--categoria "<texto>"`, `--grupo P07`; `--corrida STAMP` (default: nuevo `YYYYMMDD-HHMMSS`;
   `--corrida ultima` reusa el último directorio); `--out-dir` (default
   `docs/preguntas/modelo/_fragmentos`); `--modelo PATH` (default el golden set); `--dry-run`;
   `--sleep S` entre llamadas (default 0).
2. Por cada entrada seleccionada: `responder(pregunta)` (o `_dry_run_trace`), armar el fragmento
   con el contrato, escribir atómico en `<out-dir>/<corrida>/<id>.json`. Imprimir por stderr
   `[M007] status=ok -> <path>`; al final `corrida=<STAMP> ok=N error=K`. Exit ≠ 0 solo si no se pudo
   escribir un fragmento o si un `--id` no existe.
3. `tests/test_run_modelo.py` (sin API): `--dry-run --todas --out-dir tmp --modelo <golden temporal
   de 3 entradas>` escribe 3 fragmentos con `dry_run: true`, `corrida` y `grupo`; `--id` inexistente
   → exit 1 y mensaje; `--pendientes --corrida ultima` omite las que ya tienen fragmento; el
   fragmento trae exactamente las claves del contrato (assert de conjunto de claves).
4. Verificación manual sin API: `.venv/bin/python scripts/run_modelo.py --dry-run --todas --corrida
   dryrun-test` y luego borrar `docs/preguntas/modelo/_fragmentos/dryrun-test/` (no commitear).
5. `.venv/bin/pytest -q`; entrada en `CHANGELOG.md`.

## Criterios de aceptación

- `.venv/bin/python scripts/run_modelo.py --dry-run --id M001 --id M021 --corrida dryrun-test` crea `docs/preguntas/modelo/_fragmentos/dryrun-test/M001.json` y `M021.json` con `"dry_run": true`.
- `.venv/bin/python scripts/run_modelo.py --dry-run --todas --corrida dryrun-test 2>&1 | tail -1` contiene `ok=68`.
- `grep -c "DOMINIO: adaptador al chatbot" scripts/run_modelo.py` = 1, y todas las líneas `from chatbot` / `import chatbot` están dentro de ese bloque (el bloque expone `responder(texto) -> dict` con `calls, summary, explanation, status` y además `model` y `csv_rows`, para que fuera del bloque no haga falta `chatbot.config`).
- `git status --porcelain scripts/run_pregunta.py` vacío (no se tocó).
- `.venv/bin/pytest -q` verde; entrada en `CHANGELOG.md` con `HANK-TECH-127`.

## Fuera de alcance

- Auditar (HANK-TECH-126/128); modificar `run_pregunta.py`, `build_respuestas.py` o `src/chatbot/agent.py`.
- Ensamblar un `.md` de respuestas (el reporte lo hace `auditoria_preguntas.py render`).

## Clasificación de archivos

- `scripts/run_modelo.py` — GENÉRICO con bloque de dominio (`responder()`).
- `tests/test_run_modelo.py` — GENÉRICO.
- `docs/preguntas/modelo/_fragmentos/` — DOMINIO (salida de corridas).

## Tickets relacionados

- Depende de: HANK-TECH-124. Bloquea: HANK-TECH-128.
- Relacionado: HANK-ADR-020, HANK-ADR-024, HANK-TECH-083, HANK-TECH-126 (contrato del fragmento).

## Precisiones de la revisión (2026-09-14)

Estas precisiones tienen precedencia sobre el texto anterior del ticket.

- La clave del fragmento es `variante` (no `variant` como en `run_pregunta.py`), y `_write_fragment`
  se adapta a `<out-dir>/<corrida>/<id>.json` (el original escribe `<out-dir>/<variant>/<id>.json`).
- `_dry_run_trace` devuelve `calls` sin `error` y `status: "ok"`; en `--dry-run` no se carga el CSV
  y `csv_rows = 0`. El test de claves del contrato tolera la ausencia de `error` / `traceback`.
- No importar `preguntas_io` (parser de ronda 2): el golden set ya está consolidado en JSON.
- `responder()` devuelve también `model` (`config.LLM_MODEL`) y `csv_rows`, así el único import de
  `chatbot.*` queda dentro del bloque DOMINIO.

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

