---
domain: tech
type: tech-ticket
discovered_from: sanity-2026-09-03
---

# HANK-TECH-016 — Documentar como ADR: Streamlit como UI del chatbot

## Objetivo

Registrar como ADR la elección de Streamlit como interfaz del chatbot, con las alternativas
evaluadas.

## Contexto

La UI del MVP usa Streamlit (ver `CLAUDE.md`), pero la elección no está registrada como ADR
con sus alternativas y trade-offs.

Descubierto por el sanity-auditor el 2026-09-03.

## Prioridad

`P3 — Mejora futura`

## Dependencias

- Ninguna.

## Tareas

- [ ] Crear `02-System/decisions/HANK-ADR-003_streamlit_ui.md` a partir de `_TEMPLATE.md`,
      con alternativas: Flask + frontend, FastAPI + React, Gradio.
- [ ] Agregar la entrada `HANK-ADR-003` en `02-System/decisions.json`.

## Criterios de aceptación

- `02-System/decisions.json` contiene `HANK-ADR-003`.
- El ADR documenta las alternativas Flask+frontend, FastAPI+React y Gradio con trade-offs.

## Fuera de alcance

- Cambios en `app.py`.

## Tickets relacionados

- discovered_from: sanity-2026-09-03
- Relacionado: HANK-TECH-015, HANK-TECH-017 (otras ADR pendientes).
