---
domain: tech
type: tech-ticket
---

# HANK-TECH-201 — Corrida de la ronda 03: 40 respuestas simuladas, docx, auditoría y comparación

## Objetivo

Responder P01..P40 de la ronda 03 con el sistema de dos datasets (modo simulado), generar respuestas + docx con gráficos, auditar la corrida y compararla con la ronda 02.

## Contexto

HANK-ADR-045. Sin crédito de API: cada pregunta con `scripts/simular_pregunta.py --ronda 03 --id Pxx --variant literal` (un proceso por pregunta, `claude -p` sobre la suscripción, HANK-ADR-043: sin `--bare` ni `--fork-session`; fragmento con `modo: simulado_claude_p`). Lo ejecuta **Main** (ADR-025 del Coordinador): ~40 + ~40 invocaciones de `claude -p`, horas de duración, supervisado. Comandos por etapa en `docs/preguntas/FLUJO.md`.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- HANK-TECH-198 (ronda `03`)
- HANK-TECH-199 (pre-registro escrito antes de correr)
- HANK-TECH-200 (comparación)

## Tareas

- [ ] Probar `simular_pregunta.py --ronda 03 --id P01 --variant literal` y mirar `status`/`modo` antes de lanzar el resto.
- [ ] Correr P02..P40 (secuencial, un proceso por pregunta), reintentar las que fallen por infraestructura.
- [ ] `build_respuestas.py --ronda 03` → `03-respuestas.md`; `graficos_respuestas.py --ronda 03` → `_graficos/*.png` + `03-respuestas.docx`.
- [ ] `importar_fragmentos_ronda.py --ronda 03 --corrida <STAMP> --dry-run` y luego real; `./run-auditoria.sh --auditar --corrida <STAMP>` y `--reporte --corrida <STAMP>`.
- [ ] `comparar_rondas.py --base 02 --nueva 03` → `03-comparacion_vs_02.md`.
- [ ] Anexar hallazgos (contra el pre-registro) en `03-preregistro.md` → `## Hallazgos posteriores al pre-registro`.
- [ ] Entrada en CHANGELOG.md → [Sin publicar] → ### Added

## Criterios de aceptación

- 40 fragmentos en `03-preguntas/_fragmentos/literal/` con `modo: simulado_claude_p`.
- `03-respuestas.md` y `03-respuestas.docx` (con gráficos); 40 auditorías nuevas en `auditoria.json` bajo la corrida nueva; `AUDITORIA.md`/`FALTANTES.md` regenerados.
- `03-comparacion_vs_02.md` generado; hallazgos anexados.

## Fuera de alcance

Capturar faltantes al backlog (`--capturar`, solo si el usuario lo pide); curar el golden set (HANK-TECH-197); cambiar código.

## Tickets relacionados

- Plan: `02-System/plans/HANK-PLAN-003_ronda03_preguntas_dos_datasets.md` (origen: sesion:20261103-V01_agregar_csv_precipitaciones)
- ADR: HANK-ADR-045, HANK-ADR-044, HANK-ADR-043, HANK-ADR-042

## Precisiones de la revisión

- Verificado: `scripts/simular_pregunta.py` delega en `run_pregunta.main` (mismos flags: `--ronda`, `--id`, `--variant`, `--out-dir`); `--ronda 03` queda disponible recién cuando HANK-TECH-198 agregue `ROUNDS["03"]` (hoy `choices` = `01`, `02`).
- Verificado: `importar_fragmentos_ronda.py` acepta `--ronda` (requerido), `--corrida YYYYMMDD-HHMMSS` y `--dry-run`; `run-auditoria.sh` acepta `--auditar`, `--reporte` y `--corrida <STAMP>` (sin `--corrida` usa la última: pasarla siempre explícita).
- Verificado: `graficos_respuestas.py` tiene `default="02"` en `--ronda`: pasar `--ronda 03` explícito. `pandoc` disponible (`/opt/anaconda3/bin/pandoc`).
- `scripts/comparar_rondas.py` y `docs/preguntas/03-preguntas/` todavía no existen: los crean HANK-TECH-200 y HANK-TECH-198/199 (hoy `ready`); `depends_on` correcto.
- Usar `.venv/bin/python` en todos los comandos (el `python3` del sistema es 3.7 y falla al importar, ver FLUJO.md).
- Lo ejecuta Main con confirmación (`--main-ids`, COORD-ADR-025): queda `pending`.
