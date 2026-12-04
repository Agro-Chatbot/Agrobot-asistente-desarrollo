---
domain: tech
type: tech-ticket
---

# HANK-TECH-217 — Guardas SQL de dominio en `_sql_loop`: columnas calificadas y backtracking

## Objetivo

Que las barreras de dominio del loop SQL también detecten la columna calificada con tabla o alias,
y que el regex del denominador permitido no tenga backtracking exponencial.

## Contexto

Hallazgos no bloqueantes de la revisión de HANK-TECH-216 (semántica en HANK-ADR-052), ambos en
`src/chatbot/agent.py`:

1. `_SUM_SUPERFICIE` no detecta `SUM(t."Superficie ha")` ni `SUM(tasas."Superficie ha")`: la suma
   directa fila a fila pasa la guarda y es plausible en consultas con JOIN. `_SUM_TASA` tiene la
   misma limitación.
2. `_SUM_SUPERFICIE_DENOMINADOR` hace backtracking exponencial ante muchos paréntesis separados
   por espacios sin el `SUM`: `'a / ' + '( '*20 + 'x'` tarda 0,38 s (medición de la revisión) y el
   tiempo se duplica por cada paréntesis. El timeout de 15 s del warehouse no lo cubre porque el
   regex corre antes de `warehouse.query`.

## Prioridad

`P3 — Mejora futura`

## Dependencias

- HANK-TECH-216 (introduce `_SUM_SUPERFICIE` y `_SUM_SUPERFICIE_DENOMINADOR`).

## Tareas

- [ ] Admitir un prefijo opcional de calificación antes de la columna en `_SUM_SUPERFICIE` y
      `_SUM_TASA`. Sugerido: `(?:(?:\w+|"[^"]+")\s*\.\s*)?`.
- [ ] Admitir el mismo prefijo en `_SUM_SUPERFICIE_DENOMINADOR`, para no bloquear el denominador
      legítimo de la media ponderada cuando va calificado.
- [ ] Eliminar la ambigüedad de espacios del grupo repetido. Sugerido:
      `(?:(?:(?:NULLIF|ROUND|COALESCE)\s*)?\(\s*)*`.
- [ ] Tests en `tests/test_agent_sql.py` para ambos casos.
- [ ] Entrada en `CHANGELOG.md`.

## Criterios de aceptación

- `SUM(t."Superficie ha")`, `SUM(tasas."Superficie ha")` y la variante con identificador entre
  comillas son rechazadas; lo mismo para la tasa calificada con `_SUM_TASA`.
- `/ SUM(t."Superficie ha")` (denominador de la media ponderada, también envuelto en
  paréntesis/`NULLIF`/`ROUND`/`COALESCE`) no es bloqueado.
- `'a / ' + '( '*N + 'x'` con N grande (p. ej. 40) se evalúa sin demora apreciable.
- `pytest -q` sin fallas nuevas.

## Fuera de alcance

- Parsear SQL en general o detectar sumas indirectas (alias de columna, CTE), igual que en
  HANK-TECH-216.

## Tickets relacionados

- discovered_from: HANK-TECH-216.
- Relacionado: HANK-ADR-052. No bloquea ningún ticket.
