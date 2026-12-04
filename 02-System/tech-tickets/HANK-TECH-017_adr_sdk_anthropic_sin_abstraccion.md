---
domain: tech
type: tech-ticket
discovered_from: sanity-2026-09-03
---

# HANK-TECH-017 — Documentar como ADR: acoplamiento directo al SDK de Anthropic sin abstracción de LLM

## Objetivo

Registrar como ADR la decisión de acoplarse directamente al SDK de Anthropic sin una capa de
abstracción de LLM, con sus trade-offs.

## Contexto

El código llama directamente al SDK de Anthropic sin una abstracción de proveedor de LLM. Es
una decisión válida para el MVP pero conviene dejar asentado el trade-off (simplicidad ahora
vs costo de cambiar de proveedor después).

Descubierto por el sanity-auditor el 2026-09-03.

## Prioridad

`P3 — Mejora futura`

## Dependencias

- Ninguna.

## Tareas

- [ ] Crear `02-System/decisions/HANK-ADR-004_sdk_anthropic_sin_abstraccion.md` a partir de
      `_TEMPLATE.md`, documentando el trade-off de acoplarse al SDK sin abstracción.
- [ ] Agregar la entrada `HANK-ADR-004` en `02-System/decisions.json`.

## Criterios de aceptación

- `02-System/decisions.json` contiene `HANK-ADR-004`.
- El ADR documenta el trade-off (simplicidad vs portabilidad de proveedor de LLM).

## Fuera de alcance

- Implementar una capa de abstracción de LLM.

## Tickets relacionados

- discovered_from: sanity-2026-09-03
- Relacionado: HANK-TECH-015, HANK-TECH-016 (otras ADR pendientes).
