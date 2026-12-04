---
domain: tech
type: tech-ticket
discovered_from: docs/diseno/consolidado.md
cambio: CAMBIO-08
---

# HANK-TECH-115 — Gráfico responsive (`use_container_width`) y `page_icon` del dominio

## Objetivo

Que `st.image` use `use_container_width=True` para que el gráfico responda al ancho real del contenedor centrado (se lea igual de bien en notebook y en celular), y definir un `page_icon` relacionado al dominio forrajero/ganadero en `st.set_page_config` en vez del ícono genérico de Streamlit.

## Contexto

Decisiones de arquitectura: **HANK-ADR-021** (`02-System/decisions/HANK-ADR-021_superficie_visual_streamlit.md`,
superficie de personalización visual permitida: (1) `.streamlit/config.toml` `[theme]`; (2) un único
bloque CSS inyectado desde `src/chatbot/ui_theme.py` con las 56 custom properties del contrato de Sue
más reglas acotadas sobre selectores estables; (3) layout/widgets de `app.py`; (4) parámetros visuales
de matplotlib en `src/chatbot/charts.py` sin cambiar firmas, validaciones ni `summary` de las tools) y
**HANK-ADR-022** (`02-System/decisions/HANK-ADR-022_adopcion_estilo_minimalista_ui.md`: estilo base único
`minimalista`, sin overrides de otro estilo; tipo de página de referencia `app-interactiva`).

Fuente del cambio: bloque **CAMBIO-08** de `## Lista final de cambios` en `docs/diseno/consolidado.md`
(HANK-TECH-106). Los valores concretos (6 claves de `[theme]` y las 56 custom properties con sus valores
para `minimalista`) están en `## Anexo: config.toml y bloque CSS propuestos` del mismo documento;
usarlos tal cual, sin inventar tonos nuevos. En `app.py` hay dos llamadas a `st.image` (una al re-renderizar el historial y otra al mostrar la respuesta nueva); ambas deben recibir `use_container_width=True`. `st.set_page_config(page_title="Chatbot de datos", layout="centered")` es la primera llamada a Streamlit y debe seguir siéndolo. Funcionalmente no depende de otro cambio, pero comparte `app.py` con HANK-TECH-109.

Selectores `data-testid` de Streamlit **1.63.0** verificados en `docs/diseno/00-estado-actual.md`; al
tocar uno, anotar en un comentario del CSS que puede cambiar entre versiones de Streamlit (HANK-ADR-021).

- **Origen:** REC-tipo-05 (grupo G-11: REC-empresarial-08), REC-tipo-08.
- **Esfuerzo estimado:** S.
- **`writes`:** `app.py`, `CHANGELOG.md`.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- HANK-TECH-109 — **serialización de escritura** (CAMBIO-02: ambos escriben `app.py`; se serializa para que no coincidan en la misma ola).

## Tareas

1. Agregar `use_container_width=True` a las dos llamadas `st.image(...)` de `app.py` (historial y respuesta nueva).
2. Agregar `page_icon=` a `st.set_page_config(...)` con un emoji del dominio forrajero/ganadero (p. ej. una vaca o una espiga; un solo `page_icon`, sin archivos de imagen nuevos), manteniendo `page_title` y `layout="centered"`.
3. Verificar que `st.set_page_config` sigue siendo la primera llamada a Streamlit y que la inyección de `ui_theme` (HANK-TECH-109) queda intacta.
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

Copiados literalmente del bloque `CAMBIO-08` de `docs/diseno/consolidado.md`:

- `grep -c "use_container_width" app.py` ≥ 1; `grep -c "page_icon" app.py` = 1; `.venv/bin/pytest -q` sigue en verde.

Además:

- Entrada en `CHANGELOG.md` con `HANK-TECH-115`.

## Fuera de alcance

- Sidebar, badge de estado, cards o estado vacío enriquecido para los ejemplos (descartados en `consolidado.md`).
- Cambiar `figsize` o el DPI del PNG en `charts.py`.
- Tocar `src/chatbot/agent.py`, `src/chatbot/llm.py` o `src/chatbot/data.py`.
- Cambiar firmas, validaciones o `summary` de las tools de graficado.
- Reemplazar Streamlit o agregar dependencias nuevas.

## Tickets relacionados

- Descubierto desde: HANK-TECH-107 (paso 2; `discovered_from: docs/diseno/consolidado.md`, bloque `CAMBIO-08`).
- Depende de: HANK-TECH-109.
- Relacionado: HANK-ADR-021, HANK-ADR-022; HANK-TECH-106 (`consolidado.md`).
