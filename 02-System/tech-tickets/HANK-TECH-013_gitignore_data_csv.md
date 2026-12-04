---
domain: tech
type: tech-ticket
discovered_from: sanity-2026-09-03
---

# HANK-TECH-013 — Agregar `data/*.csv` al `.gitignore` para prevenir commitear datasets reales

## Objetivo

Evitar que datasets reales (posible PII) queden versionados, permitiendo únicamente el CSV
de ejemplo.

## Contexto

El `.gitignore` no excluye `data/*.csv`; un dataset real colocado en `data/` quedaría en la
historia de git. Se quiere ignorar todos los CSV de `data/` salvo `sample.csv`.

Descubierto por el sanity-auditor el 2026-09-03. El auditor lo listó como P3 pero lo ubicó
en la sección P2 (`P2/P3`); se prioriza `P2` por el riesgo de PII, alineado con HANK-TECH-007.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- Ninguna.

## Tareas

- [ ] Agregar a `.gitignore`: `data/*.csv` y una excepción `!data/sample.csv`.

## Criterios de aceptación

- `git status` no muestra un CSV nuevo colocado en `data/` como untracked.
- `data/sample.csv` sigue siendo trackeable.

## Fuera de alcance

- Purga de datasets ya presentes en la historia (fuera de este ticket).

## Tickets relacionados

- discovered_from: sanity-2026-09-03
- Relacionado: HANK-TECH-007 (`.gitignore` de `history/`).
