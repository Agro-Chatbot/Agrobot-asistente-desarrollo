---
domain: tech
type: tech-ticket
discovered_from: docs/diseno/consolidado.md
cambio: CAMBIO-03
---

# HANK-TECH-110 — Paleta de gráficos accesible en `charts.py` (reemplazar `tab10`)

## Objetivo

Fijar en las funciones de graficado un ciclo de color propio verificado a ≥3:1 contra fondo blanco, evitando los 4 colores de `tab10` que hoy fallan ese mínimo (naranja, rosa, oliva, cian), y alinear `figure.facecolor`/`axes.facecolor` a blanco explícito.

## Contexto

Decisiones de arquitectura: **HANK-ADR-021** (`02-System/decisions/HANK-ADR-021_superficie_visual_streamlit.md`,
superficie de personalización visual permitida: (1) `.streamlit/config.toml` `[theme]`; (2) un único
bloque CSS inyectado desde `src/chatbot/ui_theme.py` con las 56 custom properties del contrato de Sue
más reglas acotadas sobre selectores estables; (3) layout/widgets de `app.py`; (4) parámetros visuales
de matplotlib en `src/chatbot/charts.py` sin cambiar firmas, validaciones ni `summary` de las tools) y
**HANK-ADR-022** (`02-System/decisions/HANK-ADR-022_adopcion_estilo_minimalista_ui.md`: estilo base único
`minimalista`, sin overrides de otro estilo; tipo de página de referencia `app-interactiva`).

Fuente del cambio: bloque **CAMBIO-03** de `## Lista final de cambios` en `docs/diseno/consolidado.md`
(HANK-TECH-106). Los valores concretos (6 claves de `[theme]` y las 56 custom properties con sus valores
para `minimalista`) están en `## Anexo: config.toml y bloque CSS propuestos` del mismo documento;
usarlos tal cual, sin inventar tonos nuevos. Hoy `charts.py` usa el color cycle default de matplotlib (`tab10`); las funciones de graficado son `bar_chart`, `line_chart`, `scatter_plot`, `histogram`, `pie_chart` y `soporte_animal`, todas crean la figura con `plt.subplots(figsize=(8, 5))`. Los ratios de contraste se verifican con la fórmula de luminancia relativa WCAG documentada en `docs/diseno/00-estado-actual.md`. HANK-TECH-114 (título del gráfico) también escribe `charts.py` y va serializado detrás de este ticket.

Selectores `data-testid` de Streamlit **1.63.0** verificados en `docs/diseno/00-estado-actual.md`; al
tocar uno, anotar en un comentario del CSS que puede cambiar entre versiones de Streamlit (HANK-ADR-021).

- **Origen:** REC-minimalista-02 (grupo G-01: REC-tecnologico-02, REC-empresarial-09, REC-editorial-07, REC-elegante-05, REC-creativo-02).
- **Esfuerzo estimado:** M.
- **`writes`:** `src/chatbot/charts.py`, `tests/test_charts.py`, `CHANGELOG.md`.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- Ninguna funcional ni de serialización: puede entrar en la primera ola.

## Tareas

1. Definir en `charts.py` una constante de módulo con la paleta propia (lista de hex), coherente con la base `minimalista` (tonos del Anexo como `--color-primary #111111`, `--color-success #1a7f37`, `--color-warning #9a6700`, `--color-error #b42318`, más los neutros/tonos adicionales que hagan falta para ≥6 series), anotando en un comentario el ratio de cada color contra `#FFFFFF` (todos ≥3:1, fórmula WCAG de `00-estado-actual.md`).
2. Aplicar el ciclo en cada función de graficado vía `ax.set_prop_cycle(color=PALETA)` (o el equivalente `plt.rc_context`) antes de dibujar; en `pie_chart` pasar `colors=` explícitamente porque el pie no usa el prop cycle.
3. Fijar el fondo en blanco explícito: `fig.patch.set_facecolor("white")` y `ax.set_facecolor("white")` (o `figsize`+`facecolor` en `plt.subplots`) en las mismas funciones.
4. Agregar en `tests/test_charts.py` al menos un test que verifique que un gráfico generado usa la paleta propia (p. ej. color del primer patch/línea ∈ PALETA) y que el facecolor de la figura es blanco.
5. No tocar firmas, validaciones (`_require_column`, `_apply_filters`, `_require_numeric`, `_aggregate`), mensajes de `ChartError` ni el texto de `summary` de ninguna tool.
6. Correr `.venv/bin/pytest -q tests/test_charts.py` y luego `.venv/bin/pytest -q`; agregar la entrada en `CHANGELOG.md`.

## Reglas comunes

- Agregar la entrada de este ticket en `CHANGELOG.md` bajo `## [Sin publicar]` (categoría que
  corresponda), en una línea, con el id del ticket. Otros tickets corren en paralelo y también
  escriben `CHANGELOG.md`: editar con `Edit` insertando la línea, sin reescribir el archivo entero.
- No modificar archivos fuera de la lista `writes` registrada para este ticket en
  `02-System/tickets.json`.
- `TEST_CMD=.venv/bin/pytest -q`; `BUILD_CMD=python -m compileall src`. Ambos deben salir 0 al
  terminar.

## Criterios de aceptación

Copiados literalmente del bloque `CAMBIO-03` de `docs/diseno/consolidado.md`:

- `grep -c "prop_cycle\|set_prop_cycle" src/chatbot/charts.py` ≥ 1; ninguna de las tools cambia su firma, validaciones ni `summary` (diff de `charts.py` no toca esas líneas); `.venv/bin/pytest -q tests/test_charts.py` en verde.

Además:

- Entrada en `CHANGELOG.md` con `HANK-TECH-110`.

## Fuera de alcance

- Cambiar el título del gráfico (capitalización, tamaño, peso): es HANK-TECH-114.
- Resaltar un elemento "más relevante" del gráfico o bordes en las barras (descartados en `consolidado.md`).
- Tocar `src/chatbot/agent.py`, `src/chatbot/llm.py` o `src/chatbot/data.py`.
- Cambiar firmas, validaciones o `summary` de las tools de graficado.
- Reemplazar Streamlit o agregar dependencias nuevas.

## Tickets relacionados

- Descubierto desde: HANK-TECH-107 (paso 2; `discovered_from: docs/diseno/consolidado.md`, bloque `CAMBIO-03`).
- Relacionado: HANK-ADR-021, HANK-ADR-022; HANK-TECH-106 (`consolidado.md`).
