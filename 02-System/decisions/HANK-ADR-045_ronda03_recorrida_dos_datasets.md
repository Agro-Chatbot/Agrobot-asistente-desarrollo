---
domain: tech
type: decision
---

# HANK-ADR-045 — Ronda 03: re-corrida simulada de las 40 preguntas de la ronda 02 sobre los dos datasets

## Estado

`Aceptada` (el estado vive en `02-System/decisions.json`).

## Fecha

2026-11-03

## Contexto

HANK-PLAN-002 agregó el dataset de precipitaciones (HANK-ADR-044). Hay que validar de punta a punta
que el agente lo usa bien y que las preguntas de tasas no empeoraron. No hay crédito de API. La ronda
02 (corrida `20261029-100710`, simulada) respondió 13 de 40 con `no_tool`, varias por falta de lluvia.

## Opciones consideradas

### Opción A — Mismas 40 preguntas de la ronda 02 (texto idéntico)

- Pros: línea de base directa (misma corrida simulada contra simulada); los P resuelven a los mismos
  M por `hash_texto`, sin tocar el golden set; detecta regresiones en las preguntas de tasas.
- Contras: no agrega preguntas nuevas de lluvia.

### Opción B — Solo las preguntas de clima de la fuente

- Pros: más corta.
- Contras: no prueba regresión en tasas.

### Opción C — Preguntas nuevas

- Pros: amplía cobertura.
- Contras: sin línea de base; requiere fuente del usuario.

## Decisión

Opción A (elegida por el usuario), en carpeta `docs/preguntas/03-preguntas/` (`--ronda 03`), solo
variante literal, respondida con `scripts/simular_pregunta.py` (HANK-ADR-043), auditada en una
corrida nueva y comparada con la ronda 02 con `scripts/comparar_rondas.py`.

## Consecuencias

- Positivas: la ronda 03 es la validación de HANK-PLAN-002 con evidencia comparable.
- Deuda: los resultados son simulados (`modo: simulado_claude_p`), con las limitaciones de
  HANK-ADR-043; una corrida real con API queda pendiente si vuelve el crédito.

## Relacionadas

- HANK-ADR-042, HANK-ADR-043, HANK-ADR-044; HANK-PLAN-003, HANK-TECH-198..201
