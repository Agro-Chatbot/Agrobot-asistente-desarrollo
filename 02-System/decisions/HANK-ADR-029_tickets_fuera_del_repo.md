---
domain: tech
type: decision
---

# HANK-ADR-029 — Tickets que escriben fuera del repo: `writes` con prefijo `../chatbot_template/`, verificación con venv propio, commits del template por ola

## Estado

`Aceptada`

(El estado vive en `02-System/decisions.json`; acá se refleja para lectura.)

## Fecha

2026-09-14

## Contexto

Los tickets HANK-TECH-133..143 escriben en `~/Asistente/04-Proyectos/chatbot_template/`, fuera del árbol de
2026Q3_Chatbot, pero se ejecutan con `run-parallel.sh` / `run-ticket.sh` de este repo. `run-parallel.sh`
compara `writes` por igualdad de strings (cualquier prefijo sirve) pero su heurística por regex solo
reconoce `src|data|tests|scripts/`; `run-ticket.sh` no hace `cd` y commitea con `git -C "$REPO_ROOT"`.
El `.venv` de este repo instala `chatbot` editable vía `.pth` (apendea `src` al final de `sys.path`)
mientras `pytest pythonpath=["src"]` inserta al inicio.

## Opciones consideradas

### Opción A — Paths absolutos en `writes`

- Pros: inequívocos.
- Contras: no sobreviven a mover la carpeta.

### Opción B — Prefijo relativo `../chatbot_template/` respecto de `PROJECT_ROOT`

- Pros: `writes` declarado es obligatorio (la heurística no los detecta) y portable; el `git add -A` de
  `run-ticket.sh` no captura nada del template (fuera del árbol).
- Contras: convención nueva a documentar en cada ticket.

### Opción C — Worktree / submódulo

- Pros: integración git nativa.
- Contras: complejidad innecesaria para un repo que nace vacío.

## Decisión

Opción B. El template tiene su propio `git init` (HANK-TECH-133) y **ningún ticket commitea ahí**; Main hace
un commit por ola (`"Ola N: TECH-…"`) para evitar `add -A` concurrentes. Cada ticket verifica con
`cd $TEMPLATE_ROOT && .venv/bin/python -m pytest -q` (fallback: el venv de este repo, cuyo editable
queda detrás del `pythonpath=["src"]` de pytest).

## Consecuencias

- Positivas: aislamiento entre repos; scope check de `run-parallel.sh` sigue funcionando.
- Deuda / costo asumido: commits del template manuales por ola.
- Habilita: ejecutar los dos planes en el mismo batch.

## Relacionadas

- Relacionada con: HANK-ADR-026, HANK-ADR-028; HANK-TECH-090, HANK-TECH-133..143; `execution-rule.md`.
