---
domain: tech
type: tech-ticket
discovered_from: docs/diseno/consolidado.md
cambio: CAMBIO-04
---

# HANK-TECH-111 — Anillo de foco visible en el input del chat

## Objetivo

Agregar una regla CSS para `[data-testid="stChatInputTextArea"]:focus-visible` con un anillo de `2px` en el tono primario del tema y una transición breve, reemplazando la dependencia total del foco default del navegador.

## Contexto

Decisiones de arquitectura: **HANK-ADR-021** (`02-System/decisions/HANK-ADR-021_superficie_visual_streamlit.md`,
superficie de personalización visual permitida: (1) `.streamlit/config.toml` `[theme]`; (2) un único
bloque CSS inyectado desde `src/chatbot/ui_theme.py` con las 56 custom properties del contrato de Sue
más reglas acotadas sobre selectores estables; (3) layout/widgets de `app.py`; (4) parámetros visuales
de matplotlib en `src/chatbot/charts.py` sin cambiar firmas, validaciones ni `summary` de las tools) y
**HANK-ADR-022** (`02-System/decisions/HANK-ADR-022_adopcion_estilo_minimalista_ui.md`: estilo base único
`minimalista`, sin overrides de otro estilo; tipo de página de referencia `app-interactiva`).

Fuente del cambio: bloque **CAMBIO-04** de `## Lista final de cambios` en `docs/diseno/consolidado.md`
(HANK-TECH-106). Los valores concretos (6 claves de `[theme]` y las 56 custom properties con sus valores
para `minimalista`) están en `## Anexo: config.toml y bloque CSS propuestos` del mismo documento;
usarlos tal cual, sin inventar tonos nuevos. Hoy el input del chat depende enteramente del foco default del navegador. Usar los tokens ya declarados en el bloque `:root` de `ui_theme.py` (`--color-focus`, `--transition-fast`) en vez de valores sueltos.

Selectores `data-testid` de Streamlit **1.63.0** verificados en `docs/diseno/00-estado-actual.md`; al
tocar uno, anotar en un comentario del CSS que puede cambiar entre versiones de Streamlit (HANK-ADR-021).

- **Origen:** REC-minimalista-03 (grupo G-02: REC-tecnologico-05, REC-empresarial-06, REC-editorial-06, REC-creativo-07, REC-brutalista-03).
- **Esfuerzo estimado:** S.
- **`writes`:** `src/chatbot/ui_theme.py`, `CHANGELOG.md`.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- HANK-TECH-109 — **funcional** (CAMBIO-02: el bloque CSS y las variables `--color-focus` / `--transition-fast` deben existir).

## Tareas

1. Agregar en el `<style>` de `src/chatbot/ui_theme.py`, después del bloque `:root`, una regla `[data-testid="stChatInputTextArea"]:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; transition: outline-color var(--transition-fast); }` (o equivalente con `box-shadow`), con un comentario que indique que el `data-testid` está verificado para Streamlit 1.63.0 y puede cambiar entre versiones.
2. No alterar el conteo de 56 custom properties del bloque `:root` (criterio de HANK-TECH-109).
3. Si es posible, verificar con `streamlit run app.py` que el anillo aparece al tabular al input y no al hacer click con mouse (`:focus-visible`).
4. Correr `.venv/bin/pytest -q`; agregar la entrada en `CHANGELOG.md`.

## Reglas comunes

- Agregar la entrada de este ticket en `CHANGELOG.md` bajo `## [Sin publicar]` (categoría que
  corresponda), en una línea, con el id del ticket. Otros tickets corren en paralelo y también
  escriben `CHANGELOG.md`: editar con `Edit` insertando la línea, sin reescribir el archivo entero.
- No modificar archivos fuera de la lista `writes` registrada para este ticket en
  `02-System/tickets.json`.
- `TEST_CMD=.venv/bin/pytest -q`; `BUILD_CMD=python -m compileall src`. Ambos deben salir 0 al
  terminar.

## Criterios de aceptación

Copiados literalmente del bloque `CAMBIO-04` de `docs/diseno/consolidado.md`:

- `grep -c "stChatInputTextArea" src/chatbot/ui_theme.py` ≥ 1; `grep -c "focus-visible" src/chatbot/ui_theme.py` ≥ 1; `.venv/bin/pytest -q` sigue en verde.

Además:

- Entrada en `CHANGELOG.md` con `HANK-TECH-111`.

## Fuera de alcance

- Estilar otros widgets (botones, expander) o cambiar radios/sombras (descartado, grupo G-08).
- Tocar `src/chatbot/agent.py`, `src/chatbot/llm.py` o `src/chatbot/data.py`.
- Cambiar firmas, validaciones o `summary` de las tools de graficado.
- Reemplazar Streamlit o agregar dependencias nuevas.

## Tickets relacionados

- Descubierto desde: HANK-TECH-107 (paso 2; `discovered_from: docs/diseno/consolidado.md`, bloque `CAMBIO-04`).
- Depende de: HANK-TECH-109.
- Relacionado: HANK-ADR-021, HANK-ADR-022; HANK-TECH-106 (`consolidado.md`).
