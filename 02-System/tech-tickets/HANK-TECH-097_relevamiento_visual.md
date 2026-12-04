---
domain: tech
type: tech-ticket
---

# HANK-TECH-097 — Relevar el estado visual actual del chatbot y crear el template de comparación

## Objetivo

Producir la fuente única de "cómo se ve hoy" el chatbot (tokens de facto del tema default de Streamlit y de matplotlib mapeados al contrato de 56 variables de Sue, inventario de componentes de la UI, contraste, deuda visual y restricciones) y el template fijo de informe que usarán las 7 comparaciones de estilo (HANK-TECH-098..104) y, como referencia de formato, la de tipos de página (HANK-TECH-105).

## Contexto

Decisiones de arquitectura: **HANK-ADR-003** (Streamlit como UI: `app.py` de ~100 líneas, tema por defecto,
sin personalización profunda) y **HANK-ADR-021** (superficie de personalización visual permitida: tema
`config.toml` + un bloque CSS inyectado + `app.py` + matplotlib; sin reescribir la UI). En Sue:
**HANK-ADR-003** de Sue (ejes ortogonales estilo × tipo; el estilo es un `tokens.css` con contrato de 56
variables definido en `knowledge/estilos/README.md`; el tipo es una ficha
`knowledge/tipos-pagina/<tipo>.md` + un starter) y **HANK-ADR-004/HANK-ADR-005** de Sue (análisis comparativos
de proyectos externos; cuando el destino tiene el toolkit completo, los tickets y los informes viven en
el destino y leen la KB de Sue por ruta absoluta).

Siete tickets van a comparar un estilo cada uno contra la UI del chatbot y uno más va a evaluar los 7 tipos de página. Sin un relevamiento previo único, cada uno relevaría `app.py` y los defaults de Streamlit por su cuenta y produciría tablas inconsistentes. Este ticket lee el código propio y la KB de Sue (solo lectura) y deja todo en `docs/diseno/` (directorio nuevo).

### Chatbot — objetivos y restricciones (normativo)

- Proyecto: `/Users/lreinoso/Asistente/04-Proyectos/2026Q3_Chatbot/` (raíz de este repo). UI Streamlit **1.63.0** en `app.py` (`streamlit run app.py`); gráficos matplotlib en `src/chatbot/charts.py`. No existe `.streamlit/config.toml` ni CSS propio: la app usa el tema claro por defecto de Streamlit y la paleta/tipografía default de matplotlib.
- KB de Sue (**solo lectura, por ruta absoluta**): `/Users/lreinoso/Asistente/04-Proyectos/sue_generadora_de_paginas_web/knowledge/` — `estilos/README.md` (contrato de 56 variables y su orden), `estilos/<estilo>/guia.md` + `tokens.css`, `tipos-pagina/<tipo>.md`, `diseno-visual.md`, `catalogo-patrones.md`, `buenas-practicas.md`. No crear, modificar ni borrar nada bajo esa ruta.
- Público (de `CLAUDE.md` y `docs/presentaciones/02-propuesta.md`): **productor** ganadero no técnico que pregunta desde el navegador "como si le preguntara a un técnico de confianza" y espera un gráfico + una explicación en palabras simples; **evaluador** académico (TP Integrador de IA Agéntica, Maestría UBA: la app se muestra en una demo evaluada). Fin: que la respuesta (gráfico + texto) se lea con confianza y sin fricción, en notebook y en celular.
- Ejes de impacto de cada recomendación: `productor` · `evaluador` · `grafico` (legibilidad del PNG y de su explicación) · `chat` (legibilidad del hilo/historial), cada uno ∈ {alto, medio, bajo, ninguno}.
- Superficie de cambio permitida (**HANK-ADR-021**, `02-System/decisions/HANK-ADR-021_superficie_visual_streamlit.md`, normativa): (1) `.streamlit/config.toml` `[theme]`; (2) un único bloque CSS inyectado desde `src/chatbot/ui_theme.py` (56 custom properties + reglas acotadas sobre selectores estables, anotando el riesgo de cambio entre versiones de Streamlit); (3) layout/widgets de `app.py`; (4) parámetros visuales de matplotlib en `src/chatbot/charts.py` sin cambiar firmas, validaciones ni `summary` de las tools. Prohibido: dependencias nuevas, reescribir la UI, tocar `agent.py`/`llm.py`/`data.py`, romper `.venv/bin/pytest -q`.
- **Este ticket no toca código**: solo escribe bajo `docs/diseno/` y `CHANGELOG.md`.

### Template de comparación (normativo, contenido de `_TEMPLATE_comparacion.md`)

```markdown
---
domain: tech
type: reference
proyecto: chatbot
estilo: <estilo>
---

# Comparación: estilo <estilo> vs Chatbot de datos

## Resumen

## Tokens: Chatbot hoy vs estilo <estilo>

| Token | Chatbot (de facto) | <estilo> | Delta | Comentario |
|---|---|---|---|---|
| `--color-primary` | … | … | … | … |
(las 56 filas del contrato, en el orden de `knowledge/estilos/README.md` de Sue)

## Diferencias por dimensión

### Tipografía
### Color
### Contraste
### Espaciado
### Layout
### Componentes
(bullets fijos, en este orden: título + caption del dataset · expander de ejemplos · mensaje de usuario
(`st.chat_message("user")`) · mensaje del asistente (`st.chat_message("assistant")`) · gráfico (PNG
matplotlib: paleta, título, ejes, grilla, figsize) · texto de la explicación · `st.chat_input` ·
spinner "Analizando..." · avisos (`st.warning` / `st.error`) · contenedor y ancho de página
(`layout="centered"`) · fondo y superficie secundaria)

## Recomendaciones

### REC-<estilo>-01 — <título corto>
- **Qué cambiar:** …
- **Archivos:** `.streamlit/config.toml` | `app.py` | `src/chatbot/ui_theme.py` | `src/chatbot/charts.py` (uno o más, relativos a la raíz del repo)
- **Esfuerzo:** S
- **Impacto:** productor=alto · evaluador=medio · grafico=bajo · chat=ninguno
- **Dimensión:** tipografía
- **Riesgo:** …
(mínimo 5, máximo 12 RECs, numeradas consecutivas con dos dígitos; `Esfuerzo` ∈ {S, M, L}; cada valor de
`Impacto` ∈ {alto, medio, bajo, ninguno}; `Dimensión` ∈ {tipografía, color, contraste, espaciado, layout,
componentes}; `Archivos` solo dentro de la superficie de HANK-ADR-021)

## Aptitud del estilo para el Chatbot

**Puntaje:** N/5

(justificación contra los objetivos: productor / evaluador / gráfico + explicación / hilo de chat / superficie HANK-ADR-021)

## Fuentes leídas
```

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

Ninguna

## Tareas

1. Leer completos: `app.py`, `src/chatbot/charts.py` (todas las funciones de graficado: `figsize`, títulos, ejes, `tight_layout`, ausencia de paleta/rcParams), `pyproject.toml`, `CLAUDE.md` (Objetivo del proyecto), `docs/presentaciones/02-propuesta.md`, `docs/flujo_producto.md`, `02-System/decisions/HANK-ADR-003_streamlit_ui.md`, `02-System/decisions/HANK-ADR-021_superficie_visual_streamlit.md`. En Sue: `knowledge/estilos/README.md` (contrato y orden de las 56 variables) y `knowledge/diseno-visual.md`.
2. Determinar los valores de facto del tema claro de Streamlit **desde el paquete instalado** (`.venv/bin/python -c "import streamlit; print(streamlit.__version__)"` y `grep -n -i "ff4b4b\|secondaryBackgroundColor\|f0f2f6\|31333f" .venv/lib/python*/site-packages/streamlit/config.py`; los defaults del tema claro están documentados en las opciones `theme.*` de ese archivo): esperados `primaryColor #FF4B4B`, `backgroundColor #FFFFFF`, `secondaryBackgroundColor #F0F2F6`, `textColor #31333F`, `font` sans serif (Source Sans). Si el paquete difiere, prevalece el paquete. Determinar los defaults de matplotlib que ve el usuario: paleta `tab10` (`#1f77b4`, `#ff7f0e`, …), fuente DejaVu Sans, `figsize` (8,5) y (7,7) con dpi 100, fondo blanco.
3. Crear `docs/diseno/00-estado-actual.md` con frontmatter `domain: tech`, `type: reference`, `proyecto: chatbot`, `fecha_relevamiento: <fecha ART>`, `streamlit_version: <versión>`; título `# Chatbot de datos — estado visual actual`; y **exactamente estas 8 H2 en este orden**:
   1. `## Fuentes leídas` — lista de rutas (absolutas para Sue, relativas a la raíz para este repo).
   2. `## Objetivos de la app` — el bloque normativo de este ticket contrastado con `02-propuesta.md` (citar frases literales: "técnico de confianza", "palabras simples").
   3. `## Stack y estructura de la UI` — Streamlit 1.63, `layout="centered"`, secuencia de widgets de `app.py` en orden de aparición (title, caption, historial con chat_message user/assistant + image + write, expander de ejemplos cuando el historial está vacío, chat_input, spinner, warning/error), `st.session_state.history`, gráfico PNG generado en memoria; qué no existe (config.toml, CSS, sidebar, navbar, favicon/page_icon).
   4. `## Tokens de facto → contrato Sue` — tabla de **56 filas** (una por variable del contrato, en el orden del README, primera celda `` `--nombre` ``): `Token | Valor de facto | Dónde (tema Streamlit / selector / matplotlib) | Observación`. Mapear lo que el tema cubre (`--color-primary` ← primaryColor, `--color-bg-page` ← backgroundColor, `--color-bg-muted` ← secondaryBackgroundColor, `--color-text` ← textColor, `--font-body` ← font) y, para el resto, el valor efectivo que aplica Streamlit 1.63 si se puede leer del CSS del paquete o inspeccionar, o `—` con observación "no definido / lo fija Streamlit".
   5. `## Inventario de componentes` — tabla `Componente | Widget / archivo | Selector estable (data-testid) | Valores de facto | Accesibilidad` con, al menos, los 11 componentes del template: título + caption del dataset · expander de ejemplos · mensaje de usuario · mensaje del asistente · gráfico (paleta, título, ejes, grilla, figsize) · texto de la explicación · chat_input · spinner · avisos warning/error · contenedor y ancho de página · fondo y superficie secundaria. Los `data-testid` se verifican contra el paquete instalado (el JS está minificado, así que el atributo no aparece literal: `grep -rho '"st[A-Z][A-Za-z]*"' .venv/lib/python*/site-packages/streamlit/static/static/js/ | sort -u` lista los nombres; en 1.63.0 existen, entre otros, `stChatMessage`, `stChatMessageContent`, `stChatInput`, `stChatInputTextArea`, `stBottom`, `stExpander`, `stCaptionContainer`, `stMarkdownContainer`, `stImage`, `stSpinner`, `stAlert`, `stHeading`, `stMainBlockContainer`), no se inventan.
   6. `## Contraste actual` — pares medidos (ratio WCAG): `#31333F`/`#FFFFFF`, `#31333F`/`#F0F2F6`, `#FF4B4B`/`#FFFFFF` (esperado < 4.5: no cumple AA como texto), texto de aviso sobre fondo de `st.warning`/`st.error`, colores `tab10` sobre blanco en el gráfico (verificar y completar).
   7. `## Deuda visual` — bullets: sin tema ni identidad; `primaryColor` rojo por defecto de Streamlit sin relación con el dominio; sin `page_icon`; caption del dataset como único contexto; expander de ejemplos que desaparece tras la primera pregunta; gráfico con paleta default y título generado por f-string (`"{agg} de {y} por {x}"`) sin formato; `figsize` fijo que no respeta el ancho del contenedor en celular; sin `:focus-visible` propio; sin estado vacío diseñado; historial sin separación visual entre turnos más allá del avatar default.
   8. `## Restricciones para cualquier cambio` — la superficie de HANK-ADR-021 (los 4 puntos permitidos y los prohibidos), `TEST_CMD=.venv/bin/pytest -q`, `BUILD_CMD=python -m compileall src`, y que los selectores `data-testid` se documentan con la versión de Streamlit.
4. Crear `docs/diseno/_TEMPLATE_comparacion.md` con **exactamente** el contenido del bloque "Template de comparación" de este ticket (con los placeholders `<estilo>`).
5. Entrada en `CHANGELOG.md`.

## Reglas comunes

- Agregar la entrada de este ticket en `CHANGELOG.md` bajo `## [Sin publicar]` (categoría que
  corresponda), en una línea, con el id del ticket. Otros tickets corren en paralelo y también
  escriben `CHANGELOG.md`: editar con `Edit` insertando la línea, sin reescribir el archivo entero.
- Los `.md` de `docs/diseno/` llevan frontmatter `domain: tech` / `type: reference` / `proyecto: chatbot`.
- No modificar archivos fuera de la lista `writes` registrada para este ticket en
  `02-System/tickets.json` (otros tickets de la misma ola escriben otros archivos).
- Verificación de que no se tocó código: `git status --porcelain -- app.py src .streamlit pyproject.toml | wc -l` = 0.

## Criterios de aceptación

- `grep -c "^| \`--" docs/diseno/00-estado-actual.md` = 56.
- `grep -c "^## " docs/diseno/00-estado-actual.md` = 8, con los títulos literales de la tarea 3.
- `grep -n "^proyecto: chatbot" docs/diseno/00-estado-actual.md` y `grep -n "^streamlit_version: " …` encuentran.
- `grep -c "data-testid" docs/diseno/00-estado-actual.md` ≥ 5 y cada `stXxx` citado como `data-testid` existe en el paquete: `grep -o 'data-testid="st[A-Za-z]*"' docs/diseno/00-estado-actual.md | grep -o 'st[A-Za-z]*' | sort -u | while read t; do grep -rqo "\"$t\"" .venv/lib/python*/site-packages/streamlit/static/static/js/ || echo "NO EXISTE $t"; done` no imprime nada.
- `grep -c "^## " docs/diseno/_TEMPLATE_comparacion.md` = 6 y `grep -c "^### " docs/diseno/_TEMPLATE_comparacion.md` = 7 (6 dimensiones + 1 REC de ejemplo); contiene `estilo: <estilo>` y `productor=`.
- `git status --porcelain -- app.py src .streamlit pyproject.toml | wc -l` = 0.
- Entrada en `CHANGELOG.md` con `HANK-TECH-097`.

## Fuera de alcance

- Recomendar cambios (eso lo hacen HANK-TECH-098..105).
- Modificar `app.py`, `charts.py` o crear `.streamlit/config.toml`.
- Modificar cualquier archivo de Sue.

## Tickets relacionados

- Bloquea: HANK-TECH-098..HANK-TECH-106.
- Relacionado: HANK-ADR-021, HANK-ADR-003; HANK-ADR-004/HANK-ADR-005 de Sue.
