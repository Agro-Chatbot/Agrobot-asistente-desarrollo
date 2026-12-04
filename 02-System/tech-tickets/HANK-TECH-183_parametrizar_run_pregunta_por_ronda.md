---
domain: tech
type: tech-ticket
---

# HANK-TECH-183 — Parametrizar `run_pregunta.py` / `build_respuestas.py` por ronda

## Objetivo

Que el mismo pipeline de 01-preguntas (correr una pregunta → fragmento → ensamblar markdown) sirva
para `02-preguntas`, sin cambiar el comportamiento de la ronda 01.

## Contexto

`scripts/run_pregunta.py` (`SOURCE_PATHS`, `DEFAULT_OUT_DIR`) y `scripts/build_respuestas.py`
(`PREGUNTAS_PATH`, `FRAGMENTOS_DIR`, `OUTPUT_PATH`, `VARIANTS`) están cableados a
`docs/preguntas/01-preguntas/` y a dos variantes. La ronda 3 vive en `docs/preguntas/02-preguntas/`
con solo `literal` (HANK-ADR-042): fuente `02-preguntas.md`, fragmentos
`_fragmentos/literal/Pxx.json`, salida `02-respuestas.md`. Cada invocación de `run_pregunta.py` es
un proceso propio con un `answer_trace` fresco (sin historial): eso es el "loop agéntico propio por
pregunta" que pide el usuario. El header del markdown no debe afirmar dos variantes cuando la ronda
tiene una.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

Ninguna

## Tareas

- [ ] Tabla de rondas (dict simple) `{"01": {dir, fuente por variante, variantes}, "02": {...}}`,
      compartida o duplicada mínimamente entre ambos scripts (o en `preguntas_io.py`).
- [ ] `--ronda {01,02}` (default `01`) en ambos; `--variant both` en ronda 02 = solo `literal`.
- [ ] `build_respuestas.py --ronda 02` → `02-respuestas.md` con header acorde a una variante; agregar `--fragmentos-dir` (default el de la ronda) para poder testear sobre `tmp_path`.
- [ ] `run_pregunta.py --ronda 02 --id P01 --variant literal --dry-run` funciona (fragmento sintético) — usar `--out-dir` temporal en tests.
- [ ] Tests en `tests/test_preguntas_io.py`: default 01 intacto; ronda 02 resuelve rutas y variantes; dry-run + build de ronda 02 sobre un dir temporal.
- [ ] Entrada en CHANGELOG.md → [Sin publicar] → ### Changed

## Criterios de aceptación

- `python3 -m pytest -q` verde; los tests previos de ronda 01 pasan sin cambios.
- Sin `--ronda`, salidas byte a byte iguales a hoy (`build_respuestas.py` sobre 01 no cambia `01-respuestas.md`).

## Precisiones de la revisión

Verificado contra el código el 2026-10-27 (refine, sesión `20261027-V01_ronda3_preguntas_tasas_crecimiento`):

- `scripts/run_pregunta.py`: `VARIANTS` (l.43), `SOURCE_PATHS` (l.45-48), `DEFAULT_OUT_DIR` (l.50),
  `_load_pregunta` (l.78) lee `SOURCE_PATHS[variant]`; flags actuales `--id` (obligatorio),
  `--variant {literal,normalizada,both}` (default `both`), `--out-dir`, `--dry-run` (l.182-190).
  Hay que pasarle la ronda a `_load_pregunta`/`_run_variant` (hoy usan la constante de módulo).
- `scripts/build_respuestas.py`: `PREGUNTAS_PATH`/`FRAGMENTOS_DIR`/`OUTPUT_PATH` (l.26-28) y
  `VARIANTS` (l.30) son constantes de módulo usadas dentro de `_load_fragment` (l.41) y `build`
  (l.73, l.82, l.88); el header (l.128-139) afirma "dos variantes" y "segunda ronda". Flags actuales:
  `--only`, `--output`. **No tiene** `--fragmentos-dir`: para testear ronda 02 sobre un dir temporal
  agregar `--fragmentos-dir` (default = el de la ronda) o pasar los dirs como parámetros a
  `_load_fragment`/`build` y monkeypatchear en el test. Header de ronda 02 propio ("tercera ronda",
  una variante, comando de regeneración con `--ronda 02`).
- Línea de base: `build_respuestas.py --output <tmp>` hoy reproduce `01-respuestas.md` **byte a byte**
  (verificado con `cmp`); ese es el criterio de "default 01 sin cambios". `tests/test_preguntas_io.py`
  tiene 15 tests verdes y ninguno ejercita `run_pregunta.py`/`build_respuestas.py`: los tests nuevos
  van ahí (importar los scripts con `scripts/` en `sys.path`, como ya hace con `preguntas_io`).
- Orden de olas: `02-preguntas/02-preguntas.md` lo crea HANK-TECH-182 (ola 2), **después** de este
  ticket. Los tests no pueden depender de que exista: usar fuentes sintéticas en `tmp_path`, y el
  fallback de `--dry-run` de `_load_pregunta` (fuente ausente → texto de reemplazo) debe seguir
  funcionando para ronda 02.
- `--ronda 02 --variant normalizada` → error claro de argparse/validación (la ronda 02 solo tiene
  `literal`, HANK-ADR-042); `--variant both` en ronda 02 = `["literal"]`.
- Fuera de alcance confirmado: `scripts/validacion_preguntas.py` también cablea rutas de ronda 2
  (`FRAGMENTOS_RONDA2_DIR`, `RESPUESTAS_RONDA2_PATH`) pero no forma parte de este flujo; no tocarlo.
  Actualizar el docstring de `run_pregunta.py`/`build_respuestas.py` con el uso `--ronda 02`.

## Fuera de alcance

Correr la API; tocar `src/chatbot/**`; `run_modelo.py`.

## Tickets relacionados

- Plan: `02-System/plans/HANK-PLAN-001_ronda3_preguntas_tasas_crecimiento.md` (origen: sesion:20261027-V01_ronda3_preguntas_tasas_crecimiento)
- ADR: HANK-ADR-041, HANK-ADR-042
- Bloquea: HANK-TECH-184, HANK-TECH-185, HANK-TECH-186, HANK-TECH-187
