---
domain: tech
type: tech-ticket
discovered_from: docs/diseno/consolidado.md
cambio: CAMBIO-09
---

# HANK-TECH-116 — Tipografía monoespaciada acotada al caption del dataset

## Objetivo

Aplicar `--font-mono` únicamente al `st.caption` del dataset (metadatos tipo "archivo — filas, columnas"), sin extenderlo al cuerpo del chat ni a la explicación, para no arriesgar la lectura de "técnico de confianza" con un registro de consola.

## Contexto

Decisiones de arquitectura: **HANK-ADR-021** (`02-System/decisions/HANK-ADR-021_superficie_visual_streamlit.md`,
superficie de personalización visual permitida: (1) `.streamlit/config.toml` `[theme]`; (2) un único
bloque CSS inyectado desde `src/chatbot/ui_theme.py` con las 56 custom properties del contrato de Sue
más reglas acotadas sobre selectores estables; (3) layout/widgets de `app.py`; (4) parámetros visuales
de matplotlib en `src/chatbot/charts.py` sin cambiar firmas, validaciones ni `summary` de las tools) y
**HANK-ADR-022** (`02-System/decisions/HANK-ADR-022_adopcion_estilo_minimalista_ui.md`: estilo base único
`minimalista`, sin overrides de otro estilo; tipo de página de referencia `app-interactiva`).

Fuente del cambio: bloque **CAMBIO-09** de `## Lista final de cambios` en `docs/diseno/consolidado.md`
(HANK-TECH-106). Los valores concretos (6 claves de `[theme]` y las 56 custom properties con sus valores
para `minimalista`) están en `## Anexo: config.toml y bloque CSS propuestos` del mismo documento;
usarlos tal cual, sin inventar tonos nuevos. El caption del dataset se renderiza en `app.py` con `st.caption(f"Dataset: ... — N filas, M columnas")`; su contenedor en Streamlit 1.63.0 es `[data-testid="stCaptionContainer"]`. El token `--font-mono` ya está declarado en el `:root` de `ui_theme.py` (HANK-TECH-109).

Selectores `data-testid` de Streamlit **1.63.0** verificados en `docs/diseno/00-estado-actual.md`; al
tocar uno, anotar en un comentario del CSS que puede cambiar entre versiones de Streamlit (HANK-ADR-021).

- **Origen:** REC-tecnologico-04 (grupo G-13: REC-brutalista-05).
- **Esfuerzo estimado:** S.
- **`writes`:** `src/chatbot/ui_theme.py`, `CHANGELOG.md`.

## Prioridad

`P3 — Mejora futura`

## Dependencias

- HANK-TECH-109 — **funcional** (CAMBIO-02: el bloque CSS y el token `--font-mono` deben existir).
- HANK-TECH-113 — **serialización de escritura** (CAMBIO-06: ambos escriben `src/chatbot/ui_theme.py`; se serializa para que no coincidan en la misma ola (cierra la cadena HANK-TECH-109 → 111 → 112 → 113 → 116)).

## Tareas

1. Agregar en `src/chatbot/ui_theme.py` una regla cuyo selector sea exclusivamente `[data-testid="stCaptionContainer"]` (sin combinarlo con `stMarkdownContainer` ni `stChatMessage`) con `font-family: var(--font-mono);` y, opcionalmente, `font-size: var(--font-size-sm);`, con comentario sobre el riesgo de cambio del `data-testid` entre versiones.
2. Verificar con `grep -n "font-family" src/chatbot/ui_theme.py` que la única regla `font-family` monoespaciada apunta a `stCaptionContainer`.
3. No alterar el conteo de 56 custom properties ni las reglas de HANK-TECH-111/112/113.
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

Copiados literalmente del bloque `CAMBIO-09` de `docs/diseno/consolidado.md`:

- `grep -c "stCaptionContainer" src/chatbot/ui_theme.py` ≥ 1; ninguna regla de `font-family` monoespaciada se aplica a `stMarkdownContainer` ni a `stChatMessage` (verificar con `grep` que el selector de la regla monoespaciada es exclusivamente `stCaptionContainer`); `.venv/bin/pytest -q` sigue en verde.

Además:

- Entrada en `CHANGELOG.md` con `HANK-TECH-116`.

## Fuera de alcance

- Aplicar `--font-mono` al cuerpo del chat, la explicación o el título.
- Cargar una fuente monoespaciada web (descartado, grupo G-09): usar solo el fallback de sistema del token.
- Tocar `src/chatbot/agent.py`, `src/chatbot/llm.py` o `src/chatbot/data.py`.
- Cambiar firmas, validaciones o `summary` de las tools de graficado.
- Reemplazar Streamlit o agregar dependencias nuevas.

## Tickets relacionados

- Descubierto desde: HANK-TECH-107 (paso 2; `discovered_from: docs/diseno/consolidado.md`, bloque `CAMBIO-09`).
- Depende de: HANK-TECH-109, HANK-TECH-113.
- Relacionado: HANK-ADR-021, HANK-ADR-022; HANK-TECH-106 (`consolidado.md`).
