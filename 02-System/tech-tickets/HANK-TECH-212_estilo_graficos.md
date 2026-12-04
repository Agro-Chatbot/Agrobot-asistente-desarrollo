---
domain: tech
type: tech-ticket
---

# HANK-TECH-212 — Estilo de gráficos del fork (paleta verde/maíz, valores, dona, ortografía)

## Objetivo

Que los PNG del chatbot se vean como los del fork: paleta de verdes de la presentación con maíz para
destacar, fondo crema `#f2ecdc`, valores sobre las barras, pie en forma de dona, ejes suaves, leyendas
largas debajo del gráfico, ticks X legibles en líneas con pocos valores y ortografía correcta al mostrar.

## Contexto

Commits del fork `f667fce`, `2539361`, `07cbbf8`, `f2fa828`, `dd5bb92`, `ec959da`; código en
`src/chatbot/charts/style.py` (270 líneas: `_bonito`, `_titulo`, paleta, `_pulir_barras`, `_ajustar`,
`_new_figure`), `basic.py` y `soporte.py` del fork, referencia en `/private/tmp/claude-501/-Users-mac-Asistente-04-Proyectos-Chatbot-Hank-agro/ee6f2568-232e-4e41-82f0-236a0b38faaf/scratchpad/fork/repo` (si no está: `gh repo clone danielkolod/AgroBot-Hank` en un directorio temporal). Nuestro `style.py` tiene
43 líneas (`CHART_PALETTE`, `_new_figure`). Plan HANK-PLAN-006.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

Ninguna

## Tareas

- [ ] Portar a `charts/style.py` la paleta, `CREAM`, `HIGHLIGHT_COLOR`, `_bonito` (mapa
      Anio→Año, Estacion→Estación, Maiz→Maíz, etc.), `_titulo` y los helpers de pulido/ajuste.
- [ ] Aplicarlos en `basic.py` (las 5 tools + `reference_line` en maíz + `group_by`) y `soporte.py`,
      conservando firmas, validaciones y el `summary` que vuelve al agente (solo cambia lo dibujado).
- [ ] Revisar que la ortografía se aplique a títulos, ejes, ticks y leyendas, no a los datos ni al summary.
- [ ] Ajustar los tests existentes de charts que comparen colores o títulos; agregar uno para `_bonito`.
- [ ] Registrar `HANK-ADR-NNN` (siguiente libre) "Estilo de gráficos verde/maíz sobre crema", que supersede parcialmente a HANK-ADR-022 (solo paleta y fondo de los gráficos), con fila en `02-System/decisions.json`.
- [ ] Entrada en CHANGELOG.md → [Sin publicar] → ### Changed

## Criterios de aceptación

- `pytest -q tests/test_charts*.py` pasa; los summaries de las tools no cambian (mismos asserts).
- Un `bar_chart` por `Anio` muestra "Año" en el eje y valores sobre las barras; `pie_chart` sale como dona.
- La suite completa no suma fallos a los 3 previos (HANK-TECH-189).

## Fuera de alcance

- Tema de la UI Streamlit (HANK-TECH-215). Nuevas tools o cambios de parámetros.

## Precisiones de la revisión

- Verificado: los 6 commits citados existen en el fork y tocan `charts/style.py`, `basic.py`, `soporte.py` y `tests/test_charts.py`; nuestro `style.py` tiene 43 líneas (`AGG_LABELS`, `TITLE_FONTSIZE`, `_titulo`, `CHART_PALETTE`, `_new_figure`), el del fork 270.
- Piezas a portar del `style.py` del fork: `_ORTOGRAFIA`/`_bonito`, `CHART_PALETTE` verde (7 colores), `HIGHLIGHT_COLOR` `#b87a0a`, `CREAM` `#f2ecdc`, `BAR_COLOR`, `INK`/`MUTED`/`GRID`/`AXIS`, `colores_para`, `_fmt_es`/`_fmt_tick` (números con formato español), `_ylabel` ("Promedio de X" en vez de `mean(X)`), `_pulir`, `_colocar_leyenda`, `_ajustar`, `_pulir_barras`, `_ordenar_marcas_x`, `_marcas_de_indice`, `_pulir_lineas`. En `basic.py` hay que reemplazar `fig.tight_layout()` por `_pulir_*` + `_ajustar(fig)` en las 5 tools y los labels `f"{agg}({y})"` (líneas 127, 142, 161, 176) por `_ylabel(agg, y)`; `_add_reference_line` (línea 84) pasa a `HIGHLIGHT_COLOR`. En `soporte.py` (líneas 4, 66 y 70) van `BAR_COLOR`, `width=0.62`, `_pulir_barras` y `_ajustar`.
- Tests que cambian (`tests/test_charts.py`): `test_bar_chart_facecolor_blanco` (líneas 126-132) pasa a esperar `CREAM`. `test_pie_chart_usa_paleta_propia` (136-141) sigue valiendo con ≤7 categorías; con más, `colores_para` agrega tonos claros que no están en `CHART_PALETTE`. `test_titulo_tiene_mayor_fontsize_que_labels` (173-181) se cumple con título 15 contra labels 10.5. Se suman los tests del fork para `_bonito`, las marcas X y la leyenda inferior, adaptados a `sample_df`.
- "PNG nítido" (`dpi=150, bbox_inches="tight"` en `savefig`) vive en `service.py` del fork, o sea en HANK-TECH-211, no acá. Si 211 no lo incluye, va en `app.py` como seguimiento. Este ticket no toca `app.py`.
- HANK-ADR-022 fijó la paleta "minimalista" de `charts` (`#111111`…) y fondo blanco. Este ticket la reemplaza por decisión del usuario (selección "UI nueva + estilo gráficos", HANK-PLAN-006), así que tiene que registrar una ADR nueva que supersede parcialmente a HANK-ADR-022 en lo que respecta a los gráficos. El número se asigna al ejecutar (máximo + 1 sobre `02-System/decisions/` y `decisions.json`); se agrega la tarea y los `writes`.
- `__init__.py` reexporta `CHART_PALETTE`/`TITLE_*`/`AGG_LABELS`: mantener esos nombres (ningún otro módulo de `src`/`scripts`/`app.py` los importa); `TITLE_FONTSIZE` puede quedar como alias del tamaño nuevo.

## Tickets relacionados

- Relacionado: HANK-TECH-215 (misma paleta en la UI), HANK-TECH-211 (dpi del PNG), HANK-ADR-022 (supersedida en parte).
