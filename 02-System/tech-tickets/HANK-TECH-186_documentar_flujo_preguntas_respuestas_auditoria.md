---
domain: tech
type: tech-ticket
---

# HANK-TECH-186 — Documentar el flujo preguntas → respuestas → auditoría

## Objetivo

Un único documento que explique, con comandos reales, cómo una ronda de preguntas pasa de la fuente
cruda a respuestas, documento con gráficos y auditoría.

## Contexto

Hoy el flujo está repartido entre docstrings (`run_pregunta.py`, `build_respuestas.py`,
`preguntas_modelo.py`, `run-auditoria.sh`) y `docs/preguntas/auditoria/README.md`. La ronda 3 suma
`--ronda`, el import a corrida de auditoría y el `.docx`.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- HANK-TECH-183, HANK-TECH-184, HANK-TECH-185 (nombres y flags finales)

## Tareas

- [ ] `docs/preguntas/FLUJO.md` (frontmatter `domain: tech`, `type: tech-ticket` como el resto de docs/preguntas): etapas fuente (docx→txt→md) → pre-registro → `run_pregunta.py` por pregunta (proceso aislado) → `build_respuestas.py` → `graficos_respuestas.py` (.docx) → `preguntas_modelo.py build` → `importar_fragmentos_ronda.py` → `run-auditoria.sh --auditar/--reporte --corrida` → `AUDITORIA.md`/`FALTANTES.md` → hallazgos al pre-registro; qué es fuente de verdad y qué es derivado; costo esperado por etapa.
- [ ] `docs/diagrams/flujo_preguntas.mmd` (Mermaid) y render con `scripts/render_mmd.py` si está disponible.
- [ ] Link desde `docs/preguntas/auditoria/README.md` (una línea).
- [ ] Entrada en CHANGELOG.md → [Sin publicar] → ### Added

## Precisiones de la revisión

Refinado 2026-10-27 (fork de `20261027-V01_ronda3_preguntas_tasas_crecimiento`), verificado contra el código:

- Existentes hoy: `run-auditoria.sh` `--auditar` (l.84), `--reporte` (l.88), `--corrida <STAMP>` (l.102), `--dry-run`; `scripts/preguntas_modelo.py` subcomandos `build` (l.580) y `render` (l.583); `scripts/auditoria_preguntas.py listar-auditables --corrida`; `scripts/run_pregunta.py` `--id`/`--variant`/`--out-dir`/`--dry-run`; `scripts/build_respuestas.py` `--only`/`--output`.
- A crear por las dependencias (citar los flags **finales** que dejen, verificando con `--help` al ejecutar): `--ronda` (+ `--fragmentos-dir`) en `run_pregunta.py`/`build_respuestas.py` (HANK-TECH-183), `scripts/importar_fragmentos_ronda.py --ronda 02 --corrida <stamp> [--dry-run]` (HANK-TECH-184), `scripts/graficos_respuestas.py --ronda 02 [--solo-png] [--csv] [--out-dir]` (HANK-TECH-185).
- Documentar las reglas de HANK-TECH-184: P01..P24 de ronda 3 se representan con el M de ronda 2 literal (dedup por `hash_texto`), P25..P40 entran como M nuevos con `origen.tipo="ronda3"`; el import resuelve P→M por hash prefiriendo `variante == "literal"`.
- El PNG no sale del agente: `graficos_respuestas.py` re-ejecuta la última call sin `error` del fragmento con `run_tool` (`src/chatbot/charts/registry.py`); el `.docx` lo arma `pandoc` (HANK-ADR-042).
- Render del diagrama: `python3 scripts/render_mmd.py docs/diagrams/flujo_preguntas.mmd` (npx mermaid-cli, best-effort) deja `flujo_preguntas.svg`/`.png` junto al `.mmd` → sumados a `writes`. Si no hay `npx`, queda solo el `.mmd` y se avisa.
- `docs/preguntas/auditoria/README.md` no tiene frontmatter: agregar solo la línea de link (sección "Flujo end-to-end"), sin tocar el resto. `FLUJO.md` lleva el frontmatter `domain: tech` / `type: tech-ticket` como `01-preguntas/*.md`.

## Criterios de aceptación

- Cada comando del documento existe y su `--help` coincide con los flags citados.
- Diagrama `.mmd` válido.

## Fuera de alcance

Cambiar scripts.

## Tickets relacionados

- Plan: `02-System/plans/HANK-PLAN-001_ronda3_preguntas_tasas_crecimiento.md` (origen: sesion:20261027-V01_ronda3_preguntas_tasas_crecimiento)
- ADR: HANK-ADR-041, HANK-ADR-042
