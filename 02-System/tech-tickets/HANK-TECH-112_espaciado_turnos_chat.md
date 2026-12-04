---
domain: tech
type: tech-ticket
discovered_from: docs/diseno/consolidado.md
cambio: CAMBIO-05
---

# HANK-TECH-112 — Diferenciación visual entre turnos del historial de chat

## Objetivo

Aumentar el margen vertical de `[data-testid="stChatMessage"]` para separar cada turno del historial con espacio, en vez de depender solo del avatar default de `st.chat_message`.

## Contexto

Decisiones de arquitectura: **HANK-ADR-021** (`02-System/decisions/HANK-ADR-021_superficie_visual_streamlit.md`,
superficie de personalización visual permitida: (1) `.streamlit/config.toml` `[theme]`; (2) un único
bloque CSS inyectado desde `src/chatbot/ui_theme.py` con las 56 custom properties del contrato de Sue
más reglas acotadas sobre selectores estables; (3) layout/widgets de `app.py`; (4) parámetros visuales
de matplotlib en `src/chatbot/charts.py` sin cambiar firmas, validaciones ni `summary` de las tools) y
**HANK-ADR-022** (`02-System/decisions/HANK-ADR-022_adopcion_estilo_minimalista_ui.md`: estilo base único
`minimalista`, sin overrides de otro estilo; tipo de página de referencia `app-interactiva`).

Fuente del cambio: bloque **CAMBIO-05** de `## Lista final de cambios` en `docs/diseno/consolidado.md`
(HANK-TECH-106). Los valores concretos (6 claves de `[theme]` y las 56 custom properties con sus valores
para `minimalista`) están en `## Anexo: config.toml y bloque CSS propuestos` del mismo documento;
usarlos tal cual, sin inventar tonos nuevos. `consolidado.md` eligió la vía de espaciado (no fondo alterno ni bordes gruesos) para el grupo G-03. Usar los tokens `--space-*` ya declarados en `ui_theme.py`.

Selectores `data-testid` de Streamlit **1.63.0** verificados en `docs/diseno/00-estado-actual.md`; al
tocar uno, anotar en un comentario del CSS que puede cambiar entre versiones de Streamlit (HANK-ADR-021).

- **Origen:** REC-minimalista-04 (grupo G-03: REC-empresarial-07, REC-elegante-08, REC-tipo-07, REC-tecnologico-07, REC-brutalista-02, REC-creativo-06).
- **Esfuerzo estimado:** S.
- **`writes`:** `src/chatbot/ui_theme.py`, `CHANGELOG.md`.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- HANK-TECH-109 — **funcional** (CAMBIO-02: el bloque CSS y los tokens `--space-*` deben existir).
- HANK-TECH-111 — **serialización de escritura** (CAMBIO-04: ambos escriben `src/chatbot/ui_theme.py`; se serializa para que no coincidan en la misma ola).

## Tareas

1. Agregar en el `<style>` de `src/chatbot/ui_theme.py` una regla `[data-testid="stChatMessage"] { margin-bottom: var(--space-4); }` (o `margin-block` equivalente; elegir entre `--space-3`/`--space-4` de modo que en celular sigan viéndose al menos dos turnos sin scroll), con comentario sobre el riesgo de cambio del `data-testid` entre versiones.
2. No alterar el conteo de 56 custom properties del bloque `:root` ni la regla de foco de HANK-TECH-111.
3. Si es posible, verificar con `streamlit run app.py` que los turnos usuario/asistente se distinguen como unidades separadas.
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

Copiados literalmente del bloque `CAMBIO-05` de `docs/diseno/consolidado.md`:

- `grep -c "stChatMessage" src/chatbot/ui_theme.py` ≥ 1; `.venv/bin/pytest -q` sigue en verde.

Además:

- Entrada en `CHANGELOG.md` con `HANK-TECH-112`.

## Fuera de alcance

- Fondo alterno o bordes por turno (vía `brutalista`, descartada en `consolidado.md`).
- Aplicar tipografía monoespaciada a `stChatMessage` (prohibido por HANK-TECH-116).
- Tocar `src/chatbot/agent.py`, `src/chatbot/llm.py` o `src/chatbot/data.py`.
- Cambiar firmas, validaciones o `summary` de las tools de graficado.
- Reemplazar Streamlit o agregar dependencias nuevas.

## Tickets relacionados

- Descubierto desde: HANK-TECH-107 (paso 2; `discovered_from: docs/diseno/consolidado.md`, bloque `CAMBIO-05`).
- Depende de: HANK-TECH-109, HANK-TECH-111.
- Relacionado: HANK-ADR-021, HANK-ADR-022; HANK-TECH-106 (`consolidado.md`).
