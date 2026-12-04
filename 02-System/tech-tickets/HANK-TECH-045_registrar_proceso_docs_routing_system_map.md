---
domain: tech
type: tech-ticket
---

# HANK-TECH-045 — Registrar el proceso de docs en el sistema (routing + system_map)

## Objetivo

Hacer visible y activable el proceso de documentación autogenerada: routing en `CLAUDE.md`,
inventario en `system_map.py` y entrada en el changelog.

## Contexto

Una vez que `run-docs.sh` existe (HANK-TECH-044), el sistema debe reconocerlo: el usuario necesita
un activador explícito documentado y el mapa del sistema debe listar el nuevo script entre los
`run-*.sh`. Sigue la convención de routing y la "Protección contra ejecución implícita" de
`CLAUDE.md`, y la `changelog-rule.md`.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- HANK-TECH-044 (`run-docs.sh` debe existir para registrarlo).

## Tareas

- [ ] **Routing en `CLAUDE.md`:** agregar una fila a la tabla de routing y una regla por tipo
  "Documentación autogenerada (Main → run-docs.sh)" con activadores explícitos ("generá la
  documentación", "documentá el sistema y el código", `./run-docs.sh`), respetando la
  "Protección contra ejecución implícita".
- [ ] **Inventario en `system_map.py`:** la función `discover()` hardcodea la tupla
  `("run-ticket.sh", "run-parallel.sh", "run-sanity.sh")` (~línea 57) — agregar `run-docs.sh`.
- [ ] **Changelog:** agregar una entrada bajo `## [Sin publicar]` → `### Added` en
  `CHANGELOG.md`.

## Criterios de aceptación

- `CLAUDE.md` documenta el activador del proceso de docs (tabla de routing + regla por tipo).
- `scripts/system_map.py` lista `run-docs.sh` en el inventario de scripts.
- `CHANGELOG.md` tiene la entrada correspondiente bajo `## [Sin publicar]` → Added.

## Fuera de alcance

- Implementar `run-docs.sh` (HANK-TECH-044).
- Chequeo de frescura (HANK-TECH-046).

## Tickets relacionados

- Depende de: HANK-TECH-044.
- Relacionado: HANK-TECH-043 (HANK-ADR-005), HANK-TECH-046.
