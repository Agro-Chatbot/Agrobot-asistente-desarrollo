---
domain: tech
type: tech-ticket
---

# HANK-TECH-191 — Corrida espuria `{S}` en auditoria.json y history/auditoria

## Objetivo

Eliminar la corrida `{S}` del registro de auditoría y prevenir su reaparición.

## Contexto

`docs/preguntas/auditoria/auditoria.json` lista `corridas: ['20260914-185756', '{S}', '20261029-100710']` y existe `history/auditoria/{S}/` (2026-09-15 13:07): un placeholder de shell sin expandir quedó como nombre de corrida durante HANK-TECH-164. No afecta las auditorías nuevas pero ensucia AUDITORIA.md y el default "última corrida".

Origen: discovered_from: HANK-TECH-187 (sesion:20261027-V01_ronda3_preguntas_tasas_crecimiento).

## Prioridad

`P3 — Mejora futura`

## Dependencias

Ninguna

## Tareas

- [ ] Encontrar dónde se generó (`run-auditoria.sh` / `auditoria_preguntas.py`), validar el formato de `--corrida` (`YYYYMMDD-HHMMSS` o `dryrun-*`).
- [ ] Limpiar la entrada del registro vía `auditoria_preguntas.py` (no a mano) y archivar el directorio.
- [ ] Entrada en CHANGELOG.md → [Sin publicar] → ### Fixed

## Criterios de aceptación

- `corridas` sin `{S}`; `--corrida '{S}'` rechazado con mensaje claro.

## Fuera de alcance

Re-correr auditorías o preguntas.
