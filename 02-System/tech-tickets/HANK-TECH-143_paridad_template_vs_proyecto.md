---
domain: tech
type: tech-ticket
discovered_from: 20260914-V01_workflow_auditoria_y_chatbot_template
---

# HANK-TECH-143 — Pruebas cruzadas: paridad de comportamiento template vs proyecto actual sobre `sample_forrajero.csv`

## Objetivo

Garantía de que el desacople no cambió resultados: los `summary` que producen las tools del template
sobre `data/sample_forrajero.csv` son idénticos a los que produce el core de `2026Q3_Chatbot` sobre el
mismo CSV.

## Contexto

HANK-ADR-026 (paridad numérica como red de seguridad del desacople). Sin API: solo tools y `enrich`.
El core viejo se importa por `sys.path` desde `"$PROJECT_ROOT/src"` (path derivado de
`Path(__file__).resolve().parents[2] / "2026Q3_Chatbot" / "src"`); si no existe, `pytest.skip`.
Cuidado con el doble import del paquete `chatbot`: cargar el viejo con `importlib.util` bajo otro
nombre de módulo (`chatbot_legacy`) o en un subproceso que imprime el `summary` en JSON.

- **Origen:** sesión `20260914-V01_workflow_auditoria_y_chatbot_template` (plan aprobado 2026-09-14).
- **Esfuerzo estimado:** S.
- **`writes`:** `../chatbot_template/tests/test_paridad_forrajero.py`, `../chatbot_template/CHANGELOG.md`, `CHANGELOG.md`.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- HANK-TECH-135 — **funcional** (core del template estable).
- HANK-TECH-136 — **funcional** (dataset).

## Tareas

1. `tests/test_paridad_forrajero.py` con tres casos: `bar_chart(x="Recurso", y="Kg MS ha/día",
   agg="mean")`, `soporte_animal(filter_col="Campo", filter_val=<primer campo>)`, y `enrich_temporal`
   (columnas `Anio` / `Estacion` iguales fila a fila). Comparar `summary` string a string (template:
   `build_tools(forrajero.DOMAIN)`; legacy: `TOOLS`).
2. `skip` limpio si `../2026Q3_Chatbot/src` no existe.
3. Verificación + entradas en ambos `CHANGELOG.md`.

## Criterios de aceptación

- `cd "$TEMPLATE_ROOT" && .venv/bin/python -m pytest -q tests/test_paridad_forrajero.py -v` muestra 3 `PASSED`.
- `LEGACY_SRC` es una constante de módulo; los tres tests llevan `@pytest.mark.skipif(not LEGACY_SRC.exists(), reason=...)`, y un cuarto test parchea `LEGACY_SRC` a un path inexistente y verifica que la función de comparación hace `pytest.skip`.
- Entradas en ambos `CHANGELOG.md` con `HANK-TECH-143`.

## Fuera de alcance

- Paridad del texto del LLM; tests con API.

## Tickets relacionados

- Depende de: HANK-TECH-135, HANK-TECH-136.
- Relacionado: HANK-ADR-026, HANK-TECH-144.

## Precisiones de la revisión (2026-09-14)

Estas precisiones tienen precedencia sobre el texto anterior del ticket.

- Implementación recomendada del doble import: subproceso
  `subprocess.run([sys.executable, "-c", "<script que imprime los summaries en JSON>"],
  env={**os.environ, "PYTHONPATH": str(LEGACY_SRC)})` — `PYTHONPATH` precede al editable del
  template, así el subproceso importa el core legacy sin alias de módulos.
- Firmas legacy: `TOOLS[name]["fn"](df, **params)`; `soporte_animal(df, filter_col, filter_val,
  date_from, date_to, racion_kg_dia=8.0)`; `enrich_temporal(df)`. Template:
  `build_tools(forrajero.DOMAIN)[name]["fn"](df, **params)` (ya lleva `date_column` por `partial`).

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

