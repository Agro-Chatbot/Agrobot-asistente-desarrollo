---
domain: tech
type: tech-ticket
---

# HANK-TECH-187 — Corrida ronda 3: 40 respuestas, docx y auditoría

## Objetivo

Ejecutar la ronda 3 de punta a punta y actualizar los registros de auditoría.

## Contexto

Ejecutado por **Main** (`PENDING_MAIN`): ~40 llamadas al agente (una por pregunta, cada una un
proceso `run_pregunta.py` aislado = loop agéntico propio, simulando la solución AgroBot-Hank) +
~40 `claude -p` del agente `auditor-respuestas`. Requiere HANK-TECH-181..186.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- HANK-TECH-181, 182, 183, 184, 185, 186

## Tareas

- [ ] `for id in P01..P40: .venv/bin/python scripts/simular_pregunta.py --ronda 02 --id $id --variant literal` (secuencial, un proceso por pregunta).
- [ ] `build_respuestas.py --ronda 02` → `02-respuestas.md`; `graficos_respuestas.py --ronda 02` → PNG + `02-respuestas.docx`.
- [ ] `importar_fragmentos_ronda.py --ronda 02 --corrida <stamp>`; `./run-auditoria.sh --dry-run --auditar --corrida <stamp>`, luego `--auditar` y `--reporte`.
- [ ] Anexar al final de `02-preregistro.md` la sección de hallazgos (expectativa vs resultado), con fecha.
- [ ] Entrada en CHANGELOG.md → [Sin publicar] → ### Added

## Criterios de aceptación

- 40 fragmentos en `02-preguntas/_fragmentos/literal/`, `02-respuestas.md` y `.docx` con gráficos.
- `auditoria.json` con la corrida nueva (40 auditorías) y `AUDITORIA.md`/`FALTANTES.md` regenerados.

## Fuera de alcance

`--capturar` (opt-in, se ofrece al usuario al final).

## Tickets relacionados

- Plan: `02-System/plans/HANK-PLAN-001_ronda3_preguntas_tasas_crecimiento.md` (origen: sesion:20261027-V01_ronda3_preguntas_tasas_crecimiento)
- ADR: HANK-ADR-041, HANK-ADR-042

## Precisiones de la revisión

- Refine 2026-10-27: ticket en `--main-ids` (COORD-ADR-025) → queda `pending` hasta que Main lo ejecute con confirmación de costo.
- Verificado en `run-auditoria.sh`: existen `--auditar` (l. 84), `--reporte` (l. 88), `--corrida` (l. 102) y `--dry-run` (l. 142).
- `run_pregunta.py` hoy solo acepta `--id`, `--variant`, `--out-dir`, `--dry-run`: `--ronda 02` lo agrega HANK-TECH-183; `importar_fragmentos_ronda.py` (HANK-TECH-184) y `graficos_respuestas.py` (HANK-TECH-185) aún no existen. Antes de correr, confirmar sus flags finales con `--help`.
- Orden de ejecución: tras `run_pregunta.py` P01..P40, chequear que existan 40 fragmentos y contar `status` antes de gastar en el auditor; el `<stamp>` de la corrida debe tener el formato `YYYYMMDD-HHMMSS` que usan `docs/preguntas/modelo/_fragmentos/*`.
- `depends_on` (181..186) y `writes` verificados contra el plan; sin cambios.
