---
domain: tech
type: tech-ticket
discovered_from: 20260914-V01_workflow_auditoria_y_chatbot_template
---

# HANK-TECH-136 — Dataset sintético forrajero versionado + script generador determinista en el template

## Objetivo

Que el ejemplo forrajero y sus tests del template corran sin `tapalqueii.csv`, con un CSV chico,
versionado y regenerable byte a byte.

## Contexto

Decisión: **HANK-ADR-031**. Esquema real de `data/tapalqueii.csv` (no versionado, no publicable):
`Fecha, CREA, Campo, Lote, Recurso, Kg MS ha/día, Superficie ha` (ver `docs/eda/eda_tapalqueii.md`
para rangos plausibles: tasa 0-80 kg MS/ha/día, superficie 5-200 ha, 16 recursos). `numpy` ya viene
con `pandas`.

- **Origen:** sesión `20260914-V01_workflow_auditoria_y_chatbot_template` (plan aprobado 2026-09-14).
- **Esfuerzo estimado:** S.
- **`writes`:** `../chatbot_template/scripts/make_sample_data.py`, `../chatbot_template/data/sample_forrajero.csv`, `../chatbot_template/tests/test_sample_data.py`, `../chatbot_template/CHANGELOG.md`, `CHANGELOG.md`.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- HANK-TECH-133 — **funcional** (esqueleto y venv del template).

## Tareas

1. `$TEMPLATE_ROOT/scripts/make_sample_data.py` con `argparse` (`--out`, `--seed` default 42),
   `numpy.random.default_rng(seed)`; columnas exactas `Fecha, CREA, Campo, Lote, Recurso, Kg MS ha/día,
   Superficie ha`; `CREA` constante; 2 campos × 4 lotes; recurso fijo por lote entre `Campo natural |
   Pastura implantada | Verdeo de invierno`; superficie fija por lote (20-80 ha); fechas mensuales
   2021-01-01 → 2023-12-01 (36 × 8 = 288 filas); tasa = base por recurso × factor estacional
   (primavera alto / invierno bajo, hemisferio sur) × ruido lognormal, `round(2)`, ~2 % de NaN en la
   tasa; `to_csv(index=False, float_format="%.2f")`; `Fecha` como `YYYY-MM-DD`.
2. Generar `$TEMPLATE_ROOT/data/sample_forrajero.csv`.
3. `tests/test_sample_data.py`: existe; 288 filas; columnas exactas; tasa numérica con NaN; `Fecha`
   parsea con `pd.to_datetime`; regenerar a `tmp_path` es byte-idéntico (`filecmp.cmp(shallow=False)`).
4. Verificación + entradas en ambos `CHANGELOG.md`.

## Criterios de aceptación

- `cd "$TEMPLATE_ROOT" && .venv/bin/python scripts/make_sample_data.py --out /tmp/x.csv && cmp /tmp/x.csv data/sample_forrajero.csv` exit 0.
- `wc -l < "$TEMPLATE_ROOT/data/sample_forrajero.csv"` = 289; `du -k "$TEMPLATE_ROOT/data/sample_forrajero.csv"` < 40.
- `cd "$TEMPLATE_ROOT" && .venv/bin/python -m pytest -q` verde; entradas en ambos `CHANGELOG.md` con `HANK-TECH-136`.

## Fuera de alcance

- Columnas de clima (HANK-TECH-120); datos reales; documentación del README (HANK-TECH-142).

## Tickets relacionados

- Depende de: HANK-TECH-133. Bloquea: HANK-TECH-137, HANK-TECH-138, HANK-TECH-143.
- Relacionado: HANK-ADR-031.

## Precisiones de la revisión (2026-09-14)

Estas precisiones tienen precedencia sobre el texto anterior del ticket.

- `float_format="%.2f"` aplica también a `Superficie ha` (queda `40.00`); es esperado.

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

