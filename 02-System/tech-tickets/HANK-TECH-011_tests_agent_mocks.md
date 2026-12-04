---
domain: tech
type: tech-ticket
discovered_from: sanity-2026-09-03
---

# HANK-TECH-011 — Agregar tests para `agent.py` con mocks del SDK de Anthropic

## Objetivo

Cubrir `agent.answer` y `_explain` con tests que mockeen el SDK, ejercitando el loop de
reintento y los caminos de borde.

## Contexto

`agent.answer` y `_explain` no tienen tests: el loop de reintento, el caso sin tool use y el
fallback tras `MAX_RETRIES` quedan sin cobertura. Se pueden testear con `patch` sobre
`chatbot.llm.get_client()`.

Descubierto por el sanity-auditor el 2026-09-03.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- HANK-TECH-003, HANK-TECH-004 (entorno y pytest funcionando para poder correr los tests).

## Tareas

- [ ] Crear `tests/test_agent.py` con `patch` sobre `chatbot.llm.get_client()`.
- [ ] Cubrir: camino feliz; `ChartError` + reintento OK; `ChartError` + reintento fallido;
      respuesta sin tool use; `_explain` con texto vacío.

## Criterios de aceptación

- Al menos 5 tests que cubran los escenarios anteriores y pasen con `pytest -q`.

## Fuera de alcance

- Fixtures compartidas de DataFrames (ver HANK-TECH-012).
- Correcciones de producto en `agent.py` (ver HANK-TECH-005, HANK-TECH-006) si un test las revelara,
  se capturan/atienden en sus tickets.

## Tickets relacionados

- discovered_from: sanity-2026-09-03
- Depende de: HANK-TECH-003, HANK-TECH-004.
- Relacionado: HANK-TECH-005, HANK-TECH-006 (bugs de agente que estos tests ayudan a fijar).
