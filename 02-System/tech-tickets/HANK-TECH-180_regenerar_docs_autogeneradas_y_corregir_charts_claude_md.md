---
domain: tech
type: tech-ticket
discovered_from: sesion:molde-personal:20261001-V05_sanity_proyectos_renombrados
---

# HANK-TECH-180 — Regenerar las docs autogeneradas y corregir las citas a `charts.py` en CLAUDE.md

## Objetivo

Que la documentación autogenerada y `CLAUDE.md` describan la estructura actual de `src/chatbot/`
(paquetes `charts/` y `prompt/`, `group_by`, `ui_theme`), en lugar de la del 2026-09-08.

## Contexto

El sanity check del 2026-10-01 (sesión `20261001-V05_sanity_proyectos_renombrados` de
molde-personal; checks `architecture` y `changelog_docs`, ambos `fail`, P1) detectó:

- `docs/arquitectura_sistema.md`, `docs/api_src_chatbot.md` y `docs/flujo_producto.md` (+
  `docs/diagrams/product_flow.*`) son del 2026-09-08: anteriores a HANK-TECH-159 (`prompt/`),
  HANK-TECH-161 (`charts/` como paquete), `ui_theme.py` (HANK-TECH-109) y `group_by`.
- `CLAUDE.md` cita `src/chatbot/charts.py`, que ya no existe (hoy es el paquete
  `src/chatbot/charts/`, dict `TOOLS` en `registry.py`), en la línea ~38 (descripción de tools de
  graficado) y ~114 (ejemplo de consulta). La línea ~241 también menciona "schema de `charts.py`";
  revisarla en el mismo pase.

`run-docs.sh` (HANK-TECH-044/HANK-TECH-047) genera los docs vía architect headless: consume API.

Evidencia: `monitoring/sanity/sanity.json` y `history/sanity/sanity_20261001-183450.json`.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

Ninguna. Nota de scope: HANK-TECH-172 (`ready`) también declara `CLAUDE.md` en `writes`; no
correrlos en la misma ola.

## Tareas

- [x] Corregir en `CLAUDE.md` las referencias a `src/chatbot/charts.py` (líneas ~38, ~114 y
  ~241) por el paquete `src/chatbot/charts/` / `registry.py` según corresponda. Hecho el
  2026-11-27 en el perfilado de `CLAUDE.md` (`sesion:molde-personal:20261127-V04_perfilar_claude_md_proyectos`):
  la 38 se corrigió (suma `soporte_animal`); la 114 y la 241 salieron con el bloque genérico
  migrado a `.claude/rules/toolkit-rule.md`. `CLAUDE.md` ya no está en `writes`.
- [ ] Correr `./run-docs.sh` para regenerar los tres docs y `docs/diagrams/product_flow.*`.
- [ ] Verificar que los docs regenerados mencionan `charts/`, `prompt/`, `group_by` y `ui_theme`.
- [ ] Entrada en `CHANGELOG.md`.

## Criterios de aceptación

- `grep -n "charts\.py" CLAUDE.md` no devuelve referencias a un archivo inexistente.
- Los tres docs autogenerados tienen fecha posterior al 2026-10-01 y reflejan `charts/`,
  `prompt/`, `group_by` y `ui_theme`.
- El chequeo de frescura de docs (HANK-TECH-046) no los marca como desactualizados.

## Fuera de alcance

- Validar el flujo end-to-end con la API real (HANK-TECH-001).
- Regenerar el mapa del sistema (HANK-TECH-167).
- Cambiar `run-docs.sh`.

## Precisiones de la revisión

Verificado contra los archivos reales el 2026-10-01:

- `CLAUDE.md`: las tres citas existen exactamente en las líneas 38, 114 y 241.
  - **38** — descripción de las tools: pasa a `src/chatbot/charts/` (dict `TOOLS` en
    `charts/registry.py`). Además, la lista de tools está incompleta: `TOOLS` hoy tiene también
    `soporte_animal` (bar_chart, line_chart, scatter_plot, histogram, pie_chart, soporte_animal).
    Agregarla en el mismo pase.
  - **114** — ejemplo de consulta en el routing ("¿Qué hace `src/chatbot/charts.py`?"): pasa a
    `src/chatbot/charts/registry.py`.
  - **241** — frontera del evaluador-dominio ("schema de `charts.py`"): pasa a "schema de
    `charts/registry.py`" (los schemas viven ahí).
- Docs: `docs/arquitectura_sistema.md`, `docs/api_src_chatbot.md`, `docs/flujo_producto.md` y
  `docs/diagrams/product_flow.{mmd,svg,png}` tienen fecha 2026-09-08 04:23-04:25; ninguno menciona
  `charts/`, `prompt/`, `group_by` ni `ui_theme`. Existen `src/chatbot/charts/` (8 módulos),
  `src/chatbot/prompt/` (10 secciones) y `src/chatbot/ui_theme.py`; `group_by` está en
  `charts/aggregate.py`, `basic.py`, `soporte.py` y `prompt/graficos.py`, `prompt/soporte.py`.
- `./run-docs.sh` además reescribe `docs/docs.json` (inventario de outputs que lee
  `get_docs_freshness`, HANK-TECH-046): agregado a `writes`.
- El chequeo de frescura de HANK-TECH-046 vive en `~/.claude/scripts/projects_status.py`
  (`get_docs_freshness`) y se ve con `/project-status`: es el criterio de aceptación 3.
- Evidencia confirmada: `history/sanity/sanity_20261001-183450.json` existe.
- Sin decisiones del usuario pendientes. HANK-TECH-172 (`ready`) escribe `CLAUDE.md` y `CHANGELOG.md`:
  no correrlos en la misma ola (no se declara `depends_on`; ninguno necesita al otro).

## Tickets relacionados

- Descubierto durante: sanity check 2026-10-01 (`sesion:molde-personal:20261001-V05_sanity_proyectos_renombrados`).
- Relacionado: HANK-TECH-044, HANK-TECH-046, HANK-TECH-047, HANK-TECH-159, HANK-TECH-161, HANK-TECH-041 (corrección anterior de CLAUDE.md), HANK-TECH-172.
