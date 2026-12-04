---
domain: tech
type: decision
---

# HANK-PLAN-003 — Ronda 03 de preguntas (`03-preguntas`): las 40 de la ronda 02 sobre los dos datasets

Sesión: `20261103-V01_agregar_csv_precipitaciones` · S-180 · `/construir 1-5`. Es la validación
de HANK-PLAN-002.

## Contexto

HANK-PLAN-002 (HANK-TECH-192..195, todos `done`) sumó el dataset de precipitaciones como segundo
dataset, con el parámetro `dataset` en las tools (HANK-ADR-044). El usuario no tiene crédito de API.
Por eso pidió validarlo con una corrida **simulada** (`scripts/simular_pregunta.py`, `claude -p`,
HANK-ADR-043), armada como una ronda nueva, `03-preguntas`, con el mismo flujo que `02-preguntas`.

Decisiones del usuario:
- La ronda tiene **las mismas 40 preguntas P01..P40 de la ronda 02**, con texto idéntico.
- Se encara como un `/construir` nuevo.

Lo que ya existe y se reusa sin cambios (`docs/preguntas/FLUJO.md`):
- `run_pregunta.py`, `simular_pregunta.py`, `build_respuestas.py`, `graficos_respuestas.py` e
  `importar_fragmentos_ronda.py` toman `--ronda` de `preguntas_io.ROUNDS`.
- `graficos_respuestas.py` ya re-ejecuta la tool call sobre el dict de datasets (HANK-TECH-195).
- **Golden set:** como el texto es idéntico, `preguntas_modelo.py build` no agrega M nuevos.
  `importar_fragmentos_ronda.py --ronda 03` resuelve cada P al mismo M de la ronda 02 (por
  `hash_texto`, prefiriendo la variante literal). La auditoría va en una **corrida nueva**, así
  que se compara directo contra la corrida de la ronda 02 (`20261029-100710`). Esa corrida también
  fue simulada, así que la comparación es equivalente.

## Gap

1. `preguntas_io.ROUNDS` no tiene `"03"`.
2. El encabezado de `build_respuestas.py` tiene fijo "tercera ronda" (línea 170).
3. `graficos_respuestas.py` usa `default="02"`.
4. No existen `03-preguntas/` ni su pre-registro.
5. No hay forma de comparar dos rondas pregunta por pregunta. Lo que importa ver es si cambió
   `status`, la tool o el `dataset`.

## Tickets

| ID | Título | P | depends_on | writes | Criterio de aceptación |
|---|---|---|---|---|---|
| HANK-TECH-198 | Ronda `03` en `preguntas_io.ROUNDS` + `03-preguntas.md` + título por ronda en `build_respuestas.py` | P1 | — | `scripts/preguntas_io.py`, `scripts/build_respuestas.py`, `tests/test_preguntas_io.py`, `docs/preguntas/03-preguntas/03-preguntas.md` | `ROUNDS["03"]` (solo `literal`) con una clave `titulo` usada en el encabezado, y la 01/02 sin cambios. `03-preguntas.md` trae los 40 P con texto idéntico byte a byte a `02-preguntas.md` y una Procedencia nueva (re-corrida sobre 2 datasets, HANK-ADR-045). `run_pregunta.py --ronda 03 --id P01 --dry-run` y `build_respuestas.py --ronda 03` andan. pytest verde |
| HANK-TECH-199 | Pre-registro de la ronda 03 (`03-preregistro.md`) | P1 | — | `docs/preguntas/03-preguntas/03-preregistro.md` | Hay una expectativa por cada P01..P40, escrita antes de correr. Las preguntas de lluvia o sequía esperan tool call con `dataset="precipitaciones"` y `agg="sum"`, o dos gráficos si hay cruce, siempre sin atribución causal. Las de temperatura esperan `no_tool`. Las de tasas esperan lo mismo que en la ronda 02. Cada una dice si espera un cambio contra la 02 |
| HANK-TECH-200 | `scripts/comparar_rondas.py --base 02 --nueva 03` + sección en `FLUJO.md` | P2 | — | `scripts/comparar_rondas.py`, `tests/test_comparar_rondas.py`, `docs/preguntas/FLUJO.md` | Lee los `_fragmentos/literal/Pxx.json` de las dos rondas y escribe `03-preguntas/03-comparacion_vs_02.md`: por P muestra el `status`, la tool y el `dataset` de cada ronda, y marca si cambió. Cierra con un resumen por categoría. No usa la API. FLUJO.md suma la ronda 03, el modo simulado y el paso de comparación. pytest verde |
| HANK-TECH-201 | Corrida de la ronda 03: 40 respuestas simuladas, docx, auditoría y comparación | P1 | 198, 199, 200 | `docs/preguntas/03-preguntas/**`, `docs/preguntas/modelo/_fragmentos/<corrida>/`, `docs/preguntas/auditoria/*` | Hay 40 fragmentos (un `simular_pregunta.py` por pregunta), `03-respuestas.md` y `03-respuestas.docx` con gráficos, y 40 auditorías nuevas en `auditoria.json`. `AUDITORIA.md` y `FALTANTES.md` están regenerados, el `03-comparacion_vs_02.md` generado y los hallazgos anexados al pre-registro |

Cada ticket termina con su entrada en `CHANGELOG.md`, en `[Sin publicar]`.

**HANK-TECH-201 lo ejecuta Main** (`--main-ids` en el refine). Son unas 40 corridas de
`claude -p` de simulación y unas 40 del auditor, todas sobre la suscripción. Llevan horas y
conviene supervisarlas, así que no es trabajo de coder. Se respetan las limitaciones de
HANK-ADR-043:
- Nada de `--bare` ni `--fork-session`.
- Los fragmentos se marcan con `modo: simulado_claude_p`.

## Olas

- Ola 1: 198, 199 y 200, en paralelo; sus `writes` no se cruzan.
- Main: 201, con confirmación, después del paso 3.

## ADR

**HANK-ADR-045 — La ronda 03 es una re-corrida simulada de las 40 preguntas de la ronda 02 sobre los dos datasets.**
- Mantiene el texto idéntico para reusar los M por hash y comparar contra la ronda 02.
- Va en modo simulado, sin crédito de API.
- La comparación es de corrida contra corrida, y las dos son simuladas.
- Opciones descartadas: solo las preguntas de clima (no prueba regresión en las de tasas) y
  preguntas nuevas (no queda línea de base).

## Backlog

- HANK-TECH-197, el de curar las expectativas `no_tool` de lluvia del golden set, ya está
  capturado. Los hallazgos de 201 lo alimentan.
- Los faltantes que salgan de la auditoría van con `./run-auditoria.sh --capturar`, solo si el
  usuario lo pide.

## Verificación

- `.venv/bin/python -m pytest -q`: los 3 fallos de `test_auditoria_preguntas.py` vienen de antes
  (HANK-TECH-189).
- `scripts/run_pregunta.py --ronda 03 --id P01 --variant literal --dry-run`, y después
  `build_respuestas.py --ronda 03`.
- Después de 201:
  - 40 fragmentos con `modo: simulado_claude_p`.
  - `03-respuestas.docx` abre con sus gráficos.
  - Las preguntas de lluvia (por ejemplo P41-equivalentes de "Interacción con el Clima") muestran
    `dataset=precipitaciones`.
  - `03-comparacion_vs_02.md` deja ver los cambios.
- Validación del usuario: leer `03-respuestas.docx` y `03-comparacion_vs_02.md`. Con eso se
  cierra también la validación de HANK-PLAN-002.
- Paso 5: tablero, botonera y trazabilidad, una sola vez para los dos planes.
