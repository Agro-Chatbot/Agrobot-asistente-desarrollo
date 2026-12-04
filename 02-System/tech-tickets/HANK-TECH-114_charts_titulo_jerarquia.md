---
domain: tech
type: tech-ticket
discovered_from: docs/diseno/consolidado.md
cambio: CAMBIO-07
---

# HANK-TECH-114 — Jerarquía tipográfica del título del gráfico

## Objetivo

En las funciones de `charts.py`, formatear el título generado por f-string (hoy produce literalmente "sum de X por Y") con capitalización legible y darle mayor tamaño/peso que las etiquetas de los ejes (`ax.set_title` vs `ax.set_xlabel`/`ax.set_ylabel`).

## Contexto

Decisiones de arquitectura: **HANK-ADR-021** (`02-System/decisions/HANK-ADR-021_superficie_visual_streamlit.md`,
superficie de personalización visual permitida: (1) `.streamlit/config.toml` `[theme]`; (2) un único
bloque CSS inyectado desde `src/chatbot/ui_theme.py` con las 56 custom properties del contrato de Sue
más reglas acotadas sobre selectores estables; (3) layout/widgets de `app.py`; (4) parámetros visuales
de matplotlib en `src/chatbot/charts.py` sin cambiar firmas, validaciones ni `summary` de las tools) y
**HANK-ADR-022** (`02-System/decisions/HANK-ADR-022_adopcion_estilo_minimalista_ui.md`: estilo base único
`minimalista`, sin overrides de otro estilo; tipo de página de referencia `app-interactiva`).

Fuente del cambio: bloque **CAMBIO-07** de `## Lista final de cambios` en `docs/diseno/consolidado.md`
(HANK-TECH-106). Los valores concretos (6 claves de `[theme]` y las 56 custom properties con sus valores
para `minimalista`) están en `## Anexo: config.toml y bloque CSS propuestos` del mismo documento;
usarlos tal cual, sin inventar tonos nuevos. Títulos actuales: `bar_chart`/`line_chart` usan `f"{agg} de {y or 'registros'} por {x}"`, `scatter_plot` `f"{y} vs {x}"`, `histogram` `f"Distribución de {column}"`, `soporte_animal` un literal ya legible. El `summary` (texto que vuelve al agente) no es el título: no debe cambiar.

Selectores `data-testid` de Streamlit **1.63.0** verificados en `docs/diseno/00-estado-actual.md`; al
tocar uno, anotar en un comentario del CSS que puede cambiar entre versiones de Streamlit (HANK-ADR-021).

- **Origen:** REC-minimalista-08 (grupo G-05: REC-elegante-07, REC-creativo-04, REC-brutalista-06).
- **Esfuerzo estimado:** S.
- **`writes`:** `src/chatbot/charts.py`, `tests/test_charts.py`, `CHANGELOG.md`.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- HANK-TECH-110 — **funcional** (CAMBIO-03: la paleta y el facecolor se fijan primero; ambos escriben `src/chatbot/charts.py` y `tests/test_charts.py`, por lo que la dependencia también serializa la escritura).

## Tareas

1. Agregar un helper privado (p. ej. `_titulo(agg, y, x)`) que traduzca la agregación a una palabra legible en español (`sum` → "Suma", `mean` → "Promedio", `count` → "Cantidad", etc., cubriendo todas las de `AGGS`) y capitalice la primera letra; usarlo en `bar_chart`, `line_chart`, `scatter_plot` e `histogram`.
2. Pasar `fontsize` y `fontweight` a `ax.set_title(...)` (p. ej. `fontsize=14, fontweight="bold"`) de modo que el título sea mayor y más pesado que `set_xlabel`/`set_ylabel` (que se dejan en el tamaño default o se fijan explícitamente menores).
3. Actualizar en `tests/test_charts.py` los tests que afirmen sobre el título (si los hay) y agregar uno que verifique que `ax.get_title()` no empieza con el nombre crudo de la agregación (`sum de ...`) y que su `fontsize` es mayor que el de las etiquetas de ejes.
4. No tocar firmas, validaciones, mensajes de `ChartError` ni el texto de `summary` de ninguna tool.
5. Correr `.venv/bin/pytest -q tests/test_charts.py` y luego `.venv/bin/pytest -q`; agregar la entrada en `CHANGELOG.md`.

## Reglas comunes

- Agregar la entrada de este ticket en `CHANGELOG.md` bajo `## [Sin publicar]` (categoría que
  corresponda), en una línea, con el id del ticket. Otros tickets corren en paralelo y también
  escriben `CHANGELOG.md`: editar con `Edit` insertando la línea, sin reescribir el archivo entero.
- No modificar archivos fuera de la lista `writes` registrada para este ticket en
  `02-System/tickets.json`.
- `TEST_CMD=.venv/bin/pytest -q`; `BUILD_CMD=python -m compileall src`. Ambos deben salir 0 al
  terminar.

## Criterios de aceptación

Copiados literalmente del bloque `CAMBIO-07` de `docs/diseno/consolidado.md`:

- `grep -c "fontsize\|fontweight" src/chatbot/charts.py` ≥ 1; el `summary` y las firmas de las tools no cambian; `.venv/bin/pytest -q tests/test_charts.py` en verde.

Además:

- Entrada en `CHANGELOG.md` con `HANK-TECH-114`.

## Fuera de alcance

- Cambiar la paleta o el fondo del gráfico (HANK-TECH-110).
- Cambiar el texto del `summary` que consume el agente.
- Tocar `src/chatbot/agent.py`, `src/chatbot/llm.py` o `src/chatbot/data.py`.
- Cambiar firmas, validaciones o `summary` de las tools de graficado.
- Reemplazar Streamlit o agregar dependencias nuevas.

## Tickets relacionados

- Descubierto desde: HANK-TECH-107 (paso 2; `discovered_from: docs/diseno/consolidado.md`, bloque `CAMBIO-07`).
- Depende de: HANK-TECH-110.
- Relacionado: HANK-ADR-021, HANK-ADR-022; HANK-TECH-106 (`consolidado.md`).
