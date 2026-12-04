---
domain: tech
type: tech-ticket
---

# HANK-TECH-046 — Chequeo de frescura de los docs autogenerados

## Objetivo

Registrar la frescura de los documentos autogenerados y reportar cuándo quedaron
desactualizados respecto de sus fuentes, análogo al freshness check de `system_map.json`.

## Contexto

`run-docs.sh` (HANK-TECH-044) genera documentación de prosa que no se regenera automáticamente
(frescura manual, según HANK-ADR-005). Se necesita un mecanismo que detecte cuándo las fuentes
cambiaron desde la última generación, siguiendo el patrón ya usado por `system_map.json` y su
reporte en `/project-status`.

## Prioridad

`P3 — Mejora futura`

## Dependencias

- HANK-TECH-044 (`run-docs.sh` debe escribir el estado de frescura).

## Tareas

- [ ] `run-docs.sh` escribe `docs/docs.json` con `last_update` + `inputs_fingerprint` (mtimes
  de `src/chatbot/*.py`, `app.py`, `.claude/agents/*.md`, `run-*.sh`), análogo a
  `system_map.json`.
- [ ] Reportar la frescura en `/project-status` (helper
  `~/.claude/scripts/projects_status.py`), o marcar **DESACTUALIZADO** cuando las fuentes
  cambiaron desde la última generación.

## Criterios de aceptación

- Tras correr `./run-docs.sh` existe `docs/docs.json` con `last_update` e
  `inputs_fingerprint`.
- El estado del proyecto reporta la frescura de los docs y marca DESACTUALIZADO cuando las
  fuentes cambian respecto del fingerprint registrado.

## Fuera de alcance

- La generación de los MD en sí (HANK-TECH-044).
- Routing / inventario en `system_map.py` (HANK-TECH-045).

## Tickets relacionados

- Depende de: HANK-TECH-044.
- Relacionado: HANK-TECH-043 (HANK-ADR-005), HANK-TECH-045.
