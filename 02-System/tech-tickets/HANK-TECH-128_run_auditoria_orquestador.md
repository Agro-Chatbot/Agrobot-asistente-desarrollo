---
domain: tech
type: tech-ticket
discovered_from: 20260914-V01_workflow_auditoria_y_chatbot_template
---

# HANK-TECH-128 — Orquestador `run-auditoria.sh`: correr → auditar → reportar

## Objetivo

Un solo script bash, espejo de `run-jurado.sh`, que encadena las etapas del workflow end-to-end
sobre el golden set (correr preguntas → auditar cada respuesta con `auditor-respuestas` → sincronizar,
agregar faltantes y renderizar) y deja logs crudos por corrida.

## Contexto

HANK-ADR-023 (registro), HANK-ADR-025 (auditor único). Copiar de `run-jurado.sh` (leerlo entero primero):
`set -euo pipefail`, `REPO_ROOT`, parseo de flags, `read_ids` portable (sin `mapfile`, bash 3.2 de
macOS), chequeo `command -v claude` solo cuando se va a invocar, `mktemp` + copia a `history/`,
invocación `claude --agent auditor-respuestas --name "auditoria:${id}:${STAMP}" --output-format json
-p "$PROMPT" > "$RAW" 2>&1 || true`.

**Diferencias** con `run-jurado.sh`: la extracción de boleta y el payload se delegan a
`python3 scripts/auditoria_preguntas.py extraer-boleta` y `registrar` (no hay heredoc Python en el
bash); el contexto se arma con `python3 scripts/auditoria_preguntas.py contexto <id> --corrida C` y se
vuelca en el prompt como dos bloques `## Pregunta modelo` / `## Respuesta del chatbot` (contrato de
entrada del agente, HANK-TECH-125). Leer los flags reales de `scripts/run_modelo.py` (HANK-TECH-127) y los
subcomandos de `scripts/auditoria_preguntas.py` (HANK-TECH-126) antes de escribir.

- **Origen:** sesión `20260914-V01_workflow_auditoria_y_chatbot_template` (plan aprobado 2026-09-14).
- **Esfuerzo estimado:** M.
- **`writes`:** `run-auditoria.sh`, `tests/test_run_auditoria.py`, `history/auditoria/`, `CHANGELOG.md`.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- HANK-TECH-125 — **funcional** (agente `auditor-respuestas`).
- HANK-TECH-126 — **funcional** (subcomandos `contexto`, `listar-auditables`, `extraer-boleta`, `registrar`, `sync`, `faltantes`, `render`).
- HANK-TECH-127 — **funcional** (`scripts/run_modelo.py`).

## Tareas

1. Flags: `--correr` (etapa 1: invoca `run_modelo.py`; acepta `--todas | --pendientes | --pregunta M007`
   (repetible) | `--variante V` | `--categoria X`), `--auditar` (etapa 2), `--reporte` (etapa 3:
   `sync` + `faltantes` + `render`), `--todo` (= 1+2+3), `--corrida STAMP` (default: última; `--correr`
   sin `--corrida` crea una nueva y la propaga a las etapas siguientes), `--dry-run` (lista qué
   correría/auditaría, no invoca nada, no requiere `claude`), `-h|--help`. Combinaciones inválidas
   (`--pregunta` + `--todas`; ninguna etapa) → exit 1 con mensaje.
2. Etapa 2 por pregunta (`listar-auditables --corrida C`): `contexto` → prompt → `claude` → copia
   cruda a `history/auditoria/<corrida>/<id>_auditor-respuestas_<STAMP>.json` → `extraer-boleta` →
   `registrar`. Los errores por pregunta se cuentan y la corrida sigue (criterio HANK-TECH-053/079).
3. Resumen final: `Auditoría: N auditadas, K omitidas, corrida=<STAMP>; ver
   docs/preguntas/auditoria/AUDITORIA.md y FALTANTES.md`.
4. `tests/test_run_auditoria.py` (misma técnica que `tests/test_run_jurado_extraer_boleta.py`):
   `bash run-auditoria.sh --help` exit 0; `--dry-run --auditar` con `PATH` sin `claude` exit 0 y no
   escribe en `history/auditoria/`; `--pregunta M001 --todas` → exit 1; el texto del script invoca
   `auditoria_preguntas.py extraer-boleta` y `registrar` (grep).
5. `chmod +x run-auditoria.sh`; `.venv/bin/pytest -q`; entrada en `CHANGELOG.md`.

## Criterios de aceptación

- `bash -n run-auditoria.sh` y `./run-auditoria.sh --help` salen 0.
- `./run-auditoria.sh --dry-run --todo` imprime la lista de ids del golden set (vía `preguntas_modelo.py listar`), la línea `(sin corrida)` para la etapa de auditoría si no existe ninguna, y `(dry-run: no se invocó ningún agente ni se escribió nada)`, sin requerir `claude` y sin invocar `run_modelo.py`.
- `grep -c "auditoria_preguntas.py" run-auditoria.sh` ≥ 4; `grep -c "python3 - " run-auditoria.sh` = 0.
- `.venv/bin/pytest -q` verde; entrada en `CHANGELOG.md` con `HANK-TECH-128`.

## Fuera de alcance

- `--capturar` (HANK-TECH-130); modificar `run-jurado.sh`; correr contra la API (HANK-TECH-132).

## Clasificación de archivos

- `run-auditoria.sh` — GENÉRICO (no conoce el dominio; solo nombres de scripts y del agente).
- `tests/test_run_auditoria.py` — GENÉRICO.
- `history/auditoria/` — DOMINIO (salida; ya ignorado por `.gitignore` vía `history/`).

## Tickets relacionados

- Depende de: HANK-TECH-125, HANK-TECH-126, HANK-TECH-127. Bloquea: HANK-TECH-130.
- Relacionado: HANK-ADR-017, HANK-ADR-023, HANK-ADR-025, HANK-TECH-079.

## Precisiones de la revisión (2026-09-14)

Estas precisiones tienen precedencia sobre el texto anterior del ticket.

- `--dry-run` **no** invoca `run_modelo.py` (su `--dry-run` sí escribe fragmentos): la etapa
  `--correr` en dry-run lista los ids con `python3 scripts/preguntas_modelo.py listar
  [--variante V] [--categoria X]`; la etapa `--auditar` lista `listar-auditables --corrida C` si
  existe una corrida, si no imprime `(sin corrida)` y sigue con exit 0. Sumar ese caso al test.
- Mapeo de flags a `run_modelo.py`: `--pregunta M007` → `--id M007` (repetible); `--todas`,
  `--pendientes`, `--variante`, `--categoria` se pasan tal cual; `--corrida` se pasa siempre.
- "Última corrida" = mayor nombre de directorio de `docs/preguntas/modelo/_fragmentos/` que
  matchee `^[0-9]{8}-[0-9]{6}$` (mismo criterio que `sync` en HANK-TECH-126).
- `STAMP` (timestamp de invocación, para nombres en `history/`) y `CORRIDA` (id de corrida) son
  variables distintas; el resumen final imprime `corrida=$CORRIDA`.
- El criterio `grep -c "python3 - " = 0` prohíbe heredocs; un `python3 -c` de una línea para
  convertir el JSON de `contexto` a los dos bloques del prompt está permitido (o agregar un
  subcomando `prompt <id> --corrida C` a `auditoria_preguntas.py` si resulta más simple — en ese
  caso agregarlo a `writes` no hace falta porque HANK-TECH-126 ya cerró; usar `python3 -c`).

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

