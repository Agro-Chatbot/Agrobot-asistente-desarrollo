---
domain: tech
type: tech-ticket
discovered_from: docs/diseno/consolidado.md
cambio: CAMBIO-02
---

# HANK-TECH-109 — Crear `src/chatbot/ui_theme.py` con las 56 variables del contrato e inyectarlo desde `app.py`

## Objetivo

Declarar las 56 custom properties del contrato de Sue (`knowledge/estilos/README.md`) como bloque `:root` único, con los valores del estilo `minimalista`, e inyectar ese bloque CSS una sola vez desde `app.py` vía `st.markdown(..., unsafe_allow_html=True)`. Deja la superficie lista para las reglas acotadas de los cambios siguientes, sin agregarlas todavía.

## Contexto

Decisiones de arquitectura: **HANK-ADR-021** (`02-System/decisions/HANK-ADR-021_superficie_visual_streamlit.md`,
superficie de personalización visual permitida: (1) `.streamlit/config.toml` `[theme]`; (2) un único
bloque CSS inyectado desde `src/chatbot/ui_theme.py` con las 56 custom properties del contrato de Sue
más reglas acotadas sobre selectores estables; (3) layout/widgets de `app.py`; (4) parámetros visuales
de matplotlib en `src/chatbot/charts.py` sin cambiar firmas, validaciones ni `summary` de las tools) y
**HANK-ADR-022** (`02-System/decisions/HANK-ADR-022_adopcion_estilo_minimalista_ui.md`: estilo base único
`minimalista`, sin overrides de otro estilo; tipo de página de referencia `app-interactiva`).

Fuente del cambio: bloque **CAMBIO-02** de `## Lista final de cambios` en `docs/diseno/consolidado.md`
(HANK-TECH-106). Los valores concretos (6 claves de `[theme]` y las 56 custom properties con sus valores
para `minimalista`) están en `## Anexo: config.toml y bloque CSS propuestos` del mismo documento;
usarlos tal cual, sin inventar tonos nuevos. Es la infraestructura que HANK-ADR-021 exige para cualquier token fuera de las 6 claves de `[theme]`; los tickets HANK-TECH-111, HANK-TECH-112, HANK-TECH-113 y HANK-TECH-116 agregan reglas sobre este mismo bloque, por eso están serializados detrás de este ticket.

Selectores `data-testid` de Streamlit **1.63.0** verificados en `docs/diseno/00-estado-actual.md`; al
tocar uno, anotar en un comentario del CSS que puede cambiar entre versiones de Streamlit (HANK-ADR-021).

- **Origen:** REC-minimalista-01 (infraestructura requerida por HANK-ADR-021 para cualquier token fuera de las 6 claves de `[theme]`).
- **Esfuerzo estimado:** S.
- **`writes`:** `src/chatbot/ui_theme.py`, `app.py`, `CHANGELOG.md`.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- HANK-TECH-108 — **funcional** (CAMBIO-01: el tema `[theme]` debe existir antes de superponerle el bloque CSS).

## Tareas

1. Crear `src/chatbot/ui_theme.py` con una constante de módulo (p. ej. `THEME_CSS`) que contenga un único `<style>` con un bloque `:root { ... }` y las 56 custom properties del Anexo de `consolidado.md`, en ese orden, con esos valores, cada una en su propia línea indentada con dos espacios (`  --nombre: valor;`) para que el criterio `grep -c "^  --"` cuente exactamente 56. Incluir el comentario de cabecera del Anexo. No agregar reglas sobre selectores en este ticket.
2. En `app.py`, importar el módulo (p. ej. `from chatbot import ui_theme`) e inyectar el bloque **una sola vez**, inmediatamente después de `st.set_page_config(...)` (que debe seguir siendo la primera llamada a Streamlit), con `st.markdown(ui_theme.THEME_CSS, unsafe_allow_html=True)`.
3. Mantener `app.py` sin otros cambios de layout (el `use_container_width` y el `page_icon` son de HANK-TECH-115).
4. Correr `python -m compileall src` y `.venv/bin/pytest -q`; agregar la entrada en `CHANGELOG.md`.

## Reglas comunes

- Agregar la entrada de este ticket en `CHANGELOG.md` bajo `## [Sin publicar]` (categoría que
  corresponda), en una línea, con el id del ticket. Otros tickets corren en paralelo y también
  escriben `CHANGELOG.md`: editar con `Edit` insertando la línea, sin reescribir el archivo entero.
- No modificar archivos fuera de la lista `writes` registrada para este ticket en
  `02-System/tickets.json`.
- `TEST_CMD=.venv/bin/pytest -q`; `BUILD_CMD=python -m compileall src`. Ambos deben salir 0 al
  terminar.

## Criterios de aceptación

Copiados literalmente del bloque `CAMBIO-02` de `docs/diseno/consolidado.md`:

- `grep -c "^  --" src/chatbot/ui_theme.py` = 56; `grep -c "unsafe_allow_html=True" app.py` ≥ 1; `python -m compileall src` sin errores; `.venv/bin/pytest -q` sigue en verde.

Además:

- Entrada en `CHANGELOG.md` con `HANK-TECH-109`.

## Fuera de alcance

- Agregar reglas CSS sobre selectores de Streamlit (foco, `stChatMessage`, `stAlert`, `stCaptionContainer`): son HANK-TECH-111, HANK-TECH-112, HANK-TECH-113 y HANK-TECH-116.
- Cargar fuentes web vía `@import`/`<link>` (descartado en `consolidado.md`, grupo G-09).
- Tocar `src/chatbot/agent.py`, `src/chatbot/llm.py` o `src/chatbot/data.py`.
- Cambiar firmas, validaciones o `summary` de las tools de graficado.
- Reemplazar Streamlit o agregar dependencias nuevas.

## Tickets relacionados

- Descubierto desde: HANK-TECH-107 (paso 2; `discovered_from: docs/diseno/consolidado.md`, bloque `CAMBIO-02`).
- Depende de: HANK-TECH-108.
- Relacionado: HANK-ADR-021, HANK-ADR-022; HANK-TECH-106 (`consolidado.md`).
