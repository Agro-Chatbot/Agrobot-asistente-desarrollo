---
domain: tech
type: tech-ticket
discovered_from: docs/diseno/consolidado.md
cambio: CAMBIO-06
---

# HANK-TECH-113 — Colores de aviso/error alineados a AA en `stAlert`

## Objetivo

Sobrescribir el color de texto/fondo de `stAlert` para `st.warning`/`st.error` con tonos que cumplan AA (≥4.5:1), corrigiendo el ratio insuficiente del aviso actual (`#E2660C`/`#FFF6E9`, 3.19:1).

## Contexto

Decisiones de arquitectura: **HANK-ADR-021** (`02-System/decisions/HANK-ADR-021_superficie_visual_streamlit.md`,
superficie de personalización visual permitida: (1) `.streamlit/config.toml` `[theme]`; (2) un único
bloque CSS inyectado desde `src/chatbot/ui_theme.py` con las 56 custom properties del contrato de Sue
más reglas acotadas sobre selectores estables; (3) layout/widgets de `app.py`; (4) parámetros visuales
de matplotlib en `src/chatbot/charts.py` sin cambiar firmas, validaciones ni `summary` de las tools) y
**HANK-ADR-022** (`02-System/decisions/HANK-ADR-022_adopcion_estilo_minimalista_ui.md`: estilo base único
`minimalista`, sin overrides de otro estilo; tipo de página de referencia `app-interactiva`).

Fuente del cambio: bloque **CAMBIO-06** de `## Lista final de cambios` en `docs/diseno/consolidado.md`
(HANK-TECH-106). Los valores concretos (6 claves de `[theme]` y las 56 custom properties con sus valores
para `minimalista`) están en `## Anexo: config.toml y bloque CSS propuestos` del mismo documento;
usarlos tal cual, sin inventar tonos nuevos. Medición actual en `docs/diseno/00-estado-actual.md`: `st.warning` 3.19:1 (no cumple AA), `st.error` 4.58:1 (cumple por poco). Los tokens candidatos ya están en el Anexo: `--color-warning #9a6700` sobre `--color-warning-bg #fff8e1` y `--color-error #b42318` sobre `--color-error-bg #fdecec`; verificar el ratio de cada par antes de usarlo. `app.py` usa `st.warning` para los `ChartError` y `st.error` para fallos inesperados, ambos visibles para el productor.

Selectores `data-testid` de Streamlit **1.63.0** verificados en `docs/diseno/00-estado-actual.md`; al
tocar uno, anotar en un comentario del CSS que puede cambiar entre versiones de Streamlit (HANK-ADR-021).

- **Origen:** REC-minimalista-07 (grupo G-04: REC-tecnologico-03, REC-empresarial-03, REC-editorial-03, REC-elegante-04, REC-creativo-08, REC-brutalista-07).
- **Esfuerzo estimado:** M.
- **`writes`:** `src/chatbot/ui_theme.py`, `CHANGELOG.md`.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- HANK-TECH-109 — **funcional** (CAMBIO-02: el bloque CSS y los tokens `--color-warning*` / `--color-error*` deben existir).
- HANK-TECH-112 — **serialización de escritura** (CAMBIO-05: ambos escriben `src/chatbot/ui_theme.py`; se serializa para que no coincidan en la misma ola).

## Tareas

1. Calcular con la fórmula de luminancia relativa WCAG de `00-estado-actual.md` el ratio de los pares `--color-warning`/`--color-warning-bg` y `--color-error`/`--color-error-bg` del Anexo; si alguno queda por debajo de 4.5:1, oscurecer el color de texto (no cambiar el fondo) y dejar el ratio final anotado en un comentario del CSS.
2. Selector verificado en Streamlit 1.63.0 (inspección del paquete instalado, componente `Alert`):
   el contenedor es `[data-testid="stAlertContainer"]` (con `role="alert"` para warning/error) y el
   hijo lleva `data-testid="stAlertContent${Kind}"`, es decir `stAlertContentWarning` y
   `stAlertContentError`. El nombre se construye en runtime (`stAlertContent` + kind capitalizado),
   por eso no aparece literal en el JS minificado: el grep de verificación de `data-testid` de
   HANK-TECH-097 no lo encuentra — anotarlo en el comentario del CSS junto con la versión. Aplicar el
   fondo sobre `stAlertContainer:has([data-testid="stAlertContentWarning"])` (o equivalente) y el
   color de texto sobre el hijo; anotar el riesgo de cambio entre versiones.
3. Agregar en `src/chatbot/ui_theme.py` las reglas que fijan `color` y `background-color` de cada variante con los tokens (`var(--color-warning)`/`var(--color-warning-bg)` y `var(--color-error)`/`var(--color-error-bg)`), sin tocar `st.success`/`st.info`.
4. No alterar el conteo de 56 custom properties ni las reglas de HANK-TECH-111/HANK-TECH-112.
5. Correr `.venv/bin/pytest -q`; agregar la entrada en `CHANGELOG.md`.

## Reglas comunes

- Agregar la entrada de este ticket en `CHANGELOG.md` bajo `## [Sin publicar]` (categoría que
  corresponda), en una línea, con el id del ticket. Otros tickets corren en paralelo y también
  escriben `CHANGELOG.md`: editar con `Edit` insertando la línea, sin reescribir el archivo entero.
- No modificar archivos fuera de la lista `writes` registrada para este ticket en
  `02-System/tickets.json`.
- `TEST_CMD=.venv/bin/pytest -q`; `BUILD_CMD=python -m compileall src`. Ambos deben salir 0 al
  terminar.

## Criterios de aceptación

Copiados literalmente del bloque `CAMBIO-06` de `docs/diseno/consolidado.md`:

- `grep -c "stAlert" src/chatbot/ui_theme.py` ≥ 1; el par de colores usado cumple ≥4.5:1 (verificar con la misma fórmula de luminancia relativa WCAG de `00-estado-actual.md`); `.venv/bin/pytest -q` sigue en verde.

Además:

- Entrada en `CHANGELOG.md` con `HANK-TECH-113`.

## Fuera de alcance

- Cambiar el texto de los mensajes de error/aviso (vive en `app.py` y `charts.py`).
- Estilar `st.success`/`st.info` (no tienen problema de contraste medido).
- Tocar `src/chatbot/agent.py`, `src/chatbot/llm.py` o `src/chatbot/data.py`.
- Cambiar firmas, validaciones o `summary` de las tools de graficado.
- Reemplazar Streamlit o agregar dependencias nuevas.

## Tickets relacionados

- Descubierto desde: HANK-TECH-107 (paso 2; `discovered_from: docs/diseno/consolidado.md`, bloque `CAMBIO-06`).
- Depende de: HANK-TECH-109, HANK-TECH-112.
- Relacionado: HANK-ADR-021, HANK-ADR-022; HANK-TECH-106 (`consolidado.md`).
