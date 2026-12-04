---
domain: tech
type: tech-ticket
discovered_from: sanity-2026-09-03
---

# HANK-TECH-015 — Documentar como ADR: tools de graficado predefinidas vs ejecución de código generado por LLM

## Objetivo

Registrar formalmente como ADR la decisión de seguridad de generar gráficos mediante tools
predefinidas en lugar de ejecutar código generado por el LLM.

## Contexto

Es una decisión de seguridad/predecibilidad clave del MVP (mencionada en `CLAUDE.md`) pero
sin ADR formal que deje asentado el contexto, las alternativas y las consecuencias.

Descubierto por el sanity-auditor el 2026-09-03.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- Ninguna.

## Tareas

- [ ] Crear `02-System/decisions/HANK-ADR-002_tools_predefinidas_vs_codegen.md` a partir de
      `_TEMPLATE.md` (contexto, opciones con pros/cons, decisión, consecuencias).
- [ ] Agregar la entrada `HANK-ADR-002` en `02-System/decisions.json` con `status` `Aceptada`.

## Criterios de aceptación

- `02-System/decisions.json` contiene `HANK-ADR-002` con estado `Aceptada`.
- El ADR documenta al menos dos opciones (tools predefinidas vs codegen) con sus trade-offs.

## Fuera de alcance

- Cambios en el código de `charts.py`/`agent.py`.

## Tickets relacionados

- discovered_from: sanity-2026-09-03
