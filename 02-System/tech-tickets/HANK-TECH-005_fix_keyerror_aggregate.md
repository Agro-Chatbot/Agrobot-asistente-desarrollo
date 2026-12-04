---
domain: tech
type: tech-ticket
discovered_from: sanity-2026-09-03
---

# HANK-TECH-005 — Corregir bug `KeyError` en `_aggregate` cuando `y=None` y `agg!=count`

## Objetivo

Que `_aggregate` levante un `ChartError` legible (recuperable por el agente) en lugar de un
`KeyError` no capturado cuando falta `y` con una agregación distinta de `count`.

## Contexto

En `src/chatbot/charts.py`, `_aggregate` llama a `_require_numeric(df, None)` cuando Claude
omite `y` con `agg != count`, lo que hace `df[None]` y lanza un `KeyError`. `agent.py` solo
maneja `ChartError`, así que el `KeyError` escapa sin recuperación ni reintento.

Descubierto por el sanity-auditor el 2026-09-03.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- Ninguna.

## Tareas

- [ ] Al inicio de `_aggregate`, antes de `_require_numeric`, agregar:
      `if agg != "count" and y is None: raise ChartError(<mensaje legible>)`.
- [ ] Confirmar que el mensaje orienta a Claude a proveer `y` o usar `agg="count"`.

## Criterios de aceptación

- `run_tool("bar_chart", df, {"x": "categoria", "agg": "sum"})` lanza un `ChartError`
  legible (no `KeyError`).

## Fuera de alcance

- Otros caminos de validación de tools no relacionados con este caso.

## Tickets relacionados

- discovered_from: sanity-2026-09-03
- Relacionado: HANK-TECH-009 (los tests de agent.py deberían cubrir el reintento ante ChartError).
