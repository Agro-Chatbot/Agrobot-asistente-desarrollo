---
domain: tech
type: tech-ticket
---

# HANK-TECH-047 — run-docs.sh: generar diagrama de flujo + doc narrativa del producto

## Objetivo

Extender `run-docs.sh` con un tercer artefacto de documentación: una doc narrativa del flujo
end-to-end del producto (`docs/flujo_producto.md`) con un diagrama de flujo Mermaid embebido,
derivado del código por el `architect`, más el `.mmd` standalone renderizado best-effort.

## Contexto

El único diagrama existente (`docs/diagrams/system_map.*`) describe el sistema/toolkit de
agentes, no el producto: hoy no hay diagrama del flujo de una consulta en `src/chatbot`. Esta
es una ampliación menor del proceso ya registrado en HANK-ADR-005 (docs autogeneradas por el
`architect` headless vía `run-docs.sh`, HANK-TECH-044); **no** se crea una ADR nueva.

El architect permanece read-only y **deriva** el flujo leyendo el código (siempre exacto); el
wrapper persiste el Markdown, extrae el bloque Mermaid y renderiza. Flujo a diagramar (ya
trazado): usuario → `app.py` (`st.chat_input`, validación ≤2000 chars) → `agent.answer(query,
df, schema)` → `_system_prompt` + `client.messages.create(tools, tool_choice=any)` → el LLM
elige una tool (`tool_use`) → `charts.run_tool` (render matplotlib) → si `ChartError`: 1
reintento con `tool_result is_error` → `(fig, summary)` → `_explain` (2da llamada al LLM, sin
tools) → texto → `app.py` `savefig`/`st.image` + `st.write` + `st.session_state.history`.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- Ninguna. (Reutiliza `run-docs.sh` de HANK-TECH-044, ya `done`.)

## Tareas

- [ ] Agregar a `run-docs.sh` una tercera invocación `claude --agent architect --name
  "docs:<stamp>" --output-format json -p "<prompt>"`, con el mismo patrón headless que los dos
  docs actuales (parseo del JSON, extracción de `result`, detección de `is_error` /
  `terminal_reason`).
- [ ] El prompt del architect debe exigir **solo Markdown** que produzca `docs/flujo_producto.md`:
  narrativa paso a paso del flujo end-to-end descrito arriba (incluyendo el reintento ante
  `ChartError`) **más** un bloque ```mermaid``` con el flowchart de ese flujo. El architect
  deriva el flujo del código (`app.py`, `src/chatbot/agent.py`, `src/chatbot/charts.py`), no de
  un texto fijo.
- [ ] El wrapper extrae el bloque ```mermaid``` embebido a `docs/diagrams/product_flow.mmd`.
- [ ] Renderizar `product_flow.mmd` best-effort a `product_flow.svg` / `product_flow.png`
  reutilizando la lógica de render de `scripts/system_map.py:try_render`. Idealmente extraerla a
  un helper reutilizable `scripts/render_mmd.py`; si se extrae, refactorizar `system_map.py`
  para usarlo **sin cambiar su comportamiento observable**.
- [ ] Manejo de errores idéntico al actual: ante fallo no sobrescribir los archivos previos,
  salir con código ≠ 0 informando (`is_error` / `terminal_reason`). Si `npx`/mermaid-cli no
  está disponible, emitir el `.mmd` y avisar sin fallar el proceso completo.
- [ ] Actualizar `docs/docs.json` para incluir los nuevos artefactos (`docs/flujo_producto.md`,
  `docs/diagrams/product_flow.*`) en el fingerprint de frescura (HANK-TECH-046).

## Criterios de aceptación

- `./run-docs.sh` genera `docs/flujo_producto.md` con narrativa + bloque Mermaid embebido que
  renderiza en GitHub/editores.
- Se produce `docs/diagrams/product_flow.mmd` y, si `npx` está disponible, `product_flow.svg` /
  `product_flow.png`.
- El architect sigue siendo read-only (no se le agrega `Write`).
- Ante fallo de infraestructura el script falla limpio (código ≠ 0) sin corromper ni truncar
  los archivos previos.
- Si se extrae `scripts/render_mmd.py`, `system_map.py` conserva su comportamiento observable.

## Fuera de alcance

- Routing en `CLAUDE.md`, cross-reference desde otros docs y changelog (HANK-TECH-048).
- Cambios en la UI (Streamlit ya existe, HANK-ADR-003).
- Nueva ADR (es ampliación de HANK-ADR-005).

## Tickets relacionados

- Relacionado: HANK-TECH-044 (`run-docs.sh`), HANK-TECH-046 (frescura / `docs.json`), HANK-ADR-005.
- Bloquea / precede a: HANK-TECH-048.
