---
domain: tech
type: tech-ticket
discovered_from: HANK-TECH-130
---

# HANK-TECH-146 — `run-auditoria.sh --capturar` debe persistir el brief aunque falte `claude`

## Objetivo

Mover la persistencia de `brief_<STAMP>.md` antes del chequeo `command -v claude` en la etapa 4
(`--capturar`) de `run-auditoria.sh`, para que el brief ya calculado no se pierda si la CLI no está
disponible.

## Contexto

Hallazgo del code review de HANK-TECH-130 (no bloqueante, APPROVE). En `run-auditoria.sh` (etapa 4,
bloque `--capturar`, aprox. líneas 376-384), el chequeo `command -v claude` ocurre **antes** del
`mkdir -p "$HISTORY_DIR/$CORRIDA_CAPTURA"` + `printf ... > brief_${STAMP}.md` que persiste el
brief. Si `claude` no está en el `PATH` y se invoca `--capturar` sin `--dry-run`, el script sale 1
sin haber guardado el brief ya calculado por `brief-backlog`.

Impacto bajo: un rerun tras instalar `claude` regenera el mismo brief, y `--dry-run --capturar` ya
permite inspeccionarlo sin la CLI.

## Prioridad

`P3 — Mejora futura`

## Dependencias

Ninguna.

## Tareas

1. En `run-auditoria.sh`, reordenar el bloque de la etapa 4 para que `mkdir -p
   "$HISTORY_DIR/$CORRIDA_CAPTURA"` y `printf '%s\n' "$BRIEF" > ".../brief_${STAMP}.md"` ocurran
   antes del chequeo `command -v claude`, de modo que el brief quede persistido incluso si el
   script sale 1 por falta de la CLI.
2. Test (`tests/test_run_auditoria.py`): con `claude` ausente del `PATH` simulado, `--capturar`
   (sin `--dry-run`) sale 1 **y** el archivo `brief_<STAMP>.md` existe en
   `history/auditoria/<corrida>/`.
3. `.venv/bin/pytest -q`.
4. Entrada en `CHANGELOG.md`.

## Criterios de aceptación

- Con `claude` no disponible en `PATH`, `./run-auditoria.sh --capturar` sale 1 pero deja escrito
  `history/auditoria/<corrida>/brief_<STAMP>.md`.
- `.venv/bin/pytest -q` verde.
- Entrada en `CHANGELOG.md` con `HANK-TECH-146`.

## Fuera de alcance

- Cambiar el comportamiento de `--dry-run --capturar` (ya funciona sin `claude`).
- Cualquier otro reordenamiento de la etapa 4 no relacionado con este bug.

## Tickets relacionados

- `discovered_from`: HANK-TECH-130 (hallazgo de code review, no bloqueante).

## Clasificación de archivos

- `run-auditoria.sh`, `tests/test_run_auditoria.py` — GENÉRICO.
