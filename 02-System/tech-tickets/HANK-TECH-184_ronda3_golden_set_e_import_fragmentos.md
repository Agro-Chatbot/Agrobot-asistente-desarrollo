---
domain: tech
type: tech-ticket
---

# HANK-TECH-184 — Ronda 3 en el golden set + import de fragmentos a una corrida de auditoría

## Objetivo

Que la auditoría de completitud (`run-auditoria.sh --auditar/--reporte`) audite exactamente las
respuestas de la ronda 3 generadas por `run_pregunta.py`, sin volver a llamar a la API.

## Contexto

La auditoría (HANK-ADR-023/025) lee el golden set `docs/preguntas/modelo/preguntas_modelo.json` y
fragmentos `docs/preguntas/modelo/_fragmentos/<corrida>/<Mxxx>.json` (formato de
`scripts/run_modelo.py::_build_fragment`: `id` M, `grupo`, `variante`, `corrida`, ...).
`scripts/preguntas_modelo.py build` hoy consolida ronda 1 (`_fuente_ronda1`) y ronda 2
(`_fuente_ronda2`) con dedup por `hash_texto` (`sincronizar_fuente`). La ronda 3 se agrega como
fuente `_fuente_ronda3` sobre `02-preguntas/02-preguntas.md` (`origen.tipo = "ronda3"`,
`id_origen = "02-preguntas:NN:literal"`, `variante = "literal"`, `grupo = Pxx`). P01..P24 tienen el
mismo texto que ronda 2 literal: definir y documentar qué pasa con el dedup (recomendado: reusar el
M existente — misma pregunta, corrida nueva — para que la comparación entre corridas sea directa);
P25..P40 reciben M nuevos (siguiente número libre). Correr `build` y `render` como parte del ticket.
El import (`scripts/importar_fragmentos_ronda.py --ronda 02 --corrida <stamp>`) mapea cada
`02-preguntas/_fragmentos/literal/Pxx.json` a `modelo/_fragmentos/<stamp>/<M>.json` con el mismo
esquema que `run_modelo.py` (reusar `_build_fragment`/campos, no reinventar), resolviendo P→M por
`origen.id_origen` o `hash_texto`; atómico; falla si algún P no tiene M.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- HANK-TECH-183 (rutas de la ronda 02)

## Tareas

- [ ] `_fuente_ronda3` + inclusión en `build`; correr `build` y `render` (`PREGUNTAS_MODELO.md`).
- [ ] Decidir/documentar el dedup P01..P24 (docstring + ADR-042 ya lo prevé).
- [ ] `scripts/importar_fragmentos_ronda.py` (+ `--dry-run` que lista el mapeo P→M).
- [ ] Verificar que `auditoria_preguntas.py listar-auditables --corrida <stamp>` lista los M importados (con fragmentos sintéticos de `run_pregunta.py --dry-run` en un dir temporal / corrida `dryrun-*` que se borra al final).
- [ ] Tests en `tests/test_preguntas_modelo.py` (fuente ronda 3, dedup) y del import (mapeo y esquema).
- [ ] Entrada en CHANGELOG.md → [Sin publicar] → ### Added

## Criterios de aceptación

- `preguntas_modelo.json` contiene las 40 preguntas de ronda 3 (24 reusadas + 16 nuevas, o lo que documente la decisión) sin duplicados.
- El import produce fragmentos que `listar-auditables` acepta.
- `python3 -m pytest -q` verde. Ninguna llamada a la API ni a `claude`.

## Fuera de alcance

Auditar (eso es HANK-TECH-187); tocar `run-auditoria.sh`/`auditoria_preguntas.py` salvo un bug bloqueante (capturarlo aparte).

## Tickets relacionados

- Plan: `02-System/plans/HANK-PLAN-001_ronda3_preguntas_tasas_crecimiento.md` (origen: sesion:20261027-V01_ronda3_preguntas_tasas_crecimiento)
- ADR: HANK-ADR-041, HANK-ADR-042
- Depende de: HANK-TECH-183. Bloquea: HANK-TECH-186, HANK-TECH-187

## Precisiones de la revisión

Refinado 2026-10-27 (fork de `20261027-V01_ronda3_preguntas_tasas_crecimiento`), verificado contra el código:

- **Dedup P01..P24: el código actual NO reusa el M solo.** `sincronizar_fuente`
  (`scripts/preguntas_modelo.py:133`) consume por `hash_texto` en FIFO: si los items de ronda 3 se
  agregan después de los de ronda 2 (`build`, línea ~553: `_fuente_ronda1() + _fuente_ronda2()`), el
  item ronda 2 literal se queda con `M021`… y el de ronda 3 con mismo hash recibe un **M nuevo**
  (texto duplicado). Para cumplir HANK-ADR-042: `_fuente_ronda3` (o `build`) debe **omitir** los items
  de ronda 3 cuyo `hash_texto` ya está entre los items producidos por ronda 1/2 (la pregunta queda
  representada por el M existente, con su `origen` ronda 2). Solo P25..P40 (y cualquier P01..P24 cuyo
  texto difiera en hash) entran como entradas nuevas: `origen.tipo="ronda3"`,
  `archivo="docs/preguntas/02-preguntas/02-preguntas.md"`, `id_origen="02-preguntas:NN:literal"`,
  `variante="literal"`, `grupo=Pxx` (ronda 2 solo usa P01..P24: sin choque), `tool_esperada=None`,
  `expectativa_preregistrada=None`, `estado_curacion_inicial="sin_curar"` (no hay
  `PREREGISTRO_RONDA3` en `validacion_preguntas.py`; no crearlo). Parsear con `pio.parse`.
  Reportar en la salida de `build` cuántas se reusaron por hash.
- **Resolución P→M del import:** por `hash_texto(texto de Pxx)` contra el golden set, prefiriendo
  `variante == "literal"` (ronda 2 tiene literal y normalizada con hashes distintos en P01..P24; si
  dos coinciden, tomar la literal). No depende de `id_origen` (P01..P24 reusados tienen `id_origen`
  de ronda 2). Error y exit != 0 si algún P no resuelve.
- **Esquema del fragmento importado:** `run_modelo._build_fragment` (`scripts/run_modelo.py:164`)
  llama a la API (`responder`), así que **no** se puede reutilizar tal cual. Construir el dict con las
  mismas claves de cabecera (`schema_version=1`, `id`=M, `grupo`, `variante`, `corrida`, `categoria`
  — tomados de la entrada del golden set —, `timestamp`, `duration_s`, `dry_run`, `query`) y copiar del
  fragmento P el trace (`calls`, `summary`, `explanation`, `status`, `model`, `csv_rows`, y
  `traceback`/`error_fatal` si están). Agregar `importado_de: "<ruta rel del fragmento P>"` como
  trazabilidad. Escritura atómica como `run_modelo._write_fragment` (importable sin costo: el módulo
  solo importa `chatbot` dentro de `responder`; verificarlo, si no, replicar las 15 líneas).
- **Formato de corrida:** `auditoria_preguntas.py` exige `^\d{8}-\d{6}$` (`CORRIDA_RE`, línea 62)
  para detectar la última corrida. El import valida ese formato en `--corrida` y por default usa
  `datetime.now().strftime("%Y%m%d-%H%M%S")`.
- **`listar-auditables` lee el registro, no los fragmentos:** hace falta `auditoria_preguntas.py
  sync --corrida <stamp>` antes (`run-auditoria.sh --auditar` ya lo corre, línea ~290). La
  verificación del criterio de aceptación se hace **aislada** con `sync --registro <tmp>
  --modelo <tmp> --fragmentos <tmp>` y `listar-auditables --registro <tmp> --corrida <stamp>` sobre
  fragmentos de `run_pregunta.py --ronda 02 --dry-run --out-dir <tmp>` — nunca escribir corridas
  `dryrun-*` en `docs/preguntas/modelo/_fragmentos/` ni tocar `auditoria.json` real (la tarea
  original que decía "corrida `dryrun-*` que se borra al final" queda reemplazada por esto).
- **`build`/`render` reales:** se corren al final del ticket solo si `02-preguntas/02-preguntas.md`
  ya existe (lo crea HANK-TECH-182, que puede correr en la misma ola). Si no existe, `_fuente_ronda3`
  devuelve `[]` sin error y el `build` real queda para HANK-TECH-187 (agregarlo como primer paso
  allí lo hace Main). Agregar `HANK-TECH-182` a `depends_on` sería más simple pero serializa la ola;
  se prefiere el fallback `[]`. Tests nuevos en `tests/test_preguntas_modelo.py` (13 tests hoy) y
  `tests/test_importar_fragmentos_ronda.py`, con paths temporales.
