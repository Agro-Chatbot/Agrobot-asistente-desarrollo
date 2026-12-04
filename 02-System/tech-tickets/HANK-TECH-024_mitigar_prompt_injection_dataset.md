---
domain: tech
type: tech-ticket
discovered_from: sanity-2026-09-03
---

# HANK-TECH-024 — Mitigar prompt injection vía valores del dataset

## Objetivo

Reducir el riesgo de que valores de celda del CSV inyecten instrucciones en el system prompt,
delimitándolos explícitamente y documentando el supuesto de fuente confiable.

## Contexto

> **Fuera de scope MVP actual; relevante solo ante despliegue en servidor / multi-usuario.**
> El MVP excluye despliegue, multi-usuario y autenticación. Aplica solo a un futuro despliegue;
> no debe leerse como trabajo inmediato.

`data.py` (`schema_summary`) interpola valores de celda directamente en el system prompt. Un
CSV malicioso podría incluir texto que Claude interprete como instrucciones (prompt injection).

Descubierto por el sanity-auditor el 2026-09-03.

## Prioridad

`P3 — Mejora futura`

## Dependencias

- Ninguna.

## Tareas

- [ ] Delimitar los valores del dataset en el prompt con marcadores explícitos (data vs.
      instrucciones).
- [ ] Documentar que el CSV debe provenir de una fuente confiable.

## Criterios de aceptación

- Los valores del dataset se insertan en el prompt claramente delimitados como datos, no como
  instrucciones.

## Fuera de alcance

- Sanitización profunda / defensa completa contra prompt injection.

## Tickets relacionados

- discovered_from: sanity-2026-09-03
- Relacionado: HANK-TECH-023 (restricción de `CSV_PATH`).
