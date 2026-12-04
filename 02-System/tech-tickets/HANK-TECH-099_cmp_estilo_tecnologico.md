---
domain: tech
type: tech-ticket
---

# HANK-TECH-099 — Comparar el estilo tecnologico de Sue con la UI actual del chatbot

## Objetivo

Producir `docs/diseno/estilo-tecnologico.md`: comparación del estilo `tecnologico` de Sue con la UI actual del chatbot, con la estructura exacta de `_TEMPLATE_comparacion.md`, y una serie de recomendaciones concretas (`REC-tecnologico-NN`) aplicables dentro de la superficie de HANK-ADR-021 y evaluadas contra los objetivos de la app.

## Contexto

Decisiones de arquitectura: **HANK-ADR-003** (Streamlit como UI: `app.py` de ~100 líneas, tema por defecto,
sin personalización profunda) y **HANK-ADR-021** (superficie de personalización visual permitida: tema
`config.toml` + un bloque CSS inyectado + `app.py` + matplotlib; sin reescribir la UI). En Sue:
**HANK-ADR-003** de Sue (ejes ortogonales estilo × tipo; el estilo es un `tokens.css` con contrato de 56
variables definido en `knowledge/estilos/README.md`; el tipo es una ficha
`knowledge/tipos-pagina/<tipo>.md` + un starter) y **HANK-ADR-004/HANK-ADR-005** de Sue (análisis comparativos
de proyectos externos; cuando el destino tiene el toolkit completo, los tickets y los informes viven en
el destino y leen la KB de Sue por ruta absoluta).

Es una de 7 comparaciones que corren en paralelo (una por estilo), junto con la evaluación de tipos de página (HANK-TECH-105), y que después consolida HANK-TECH-106. **Pista para este estilo:** es tema oscuro: evaluar la lectura del productor en celular y exteriores (brillo, reflejos) y el choque del PNG de matplotlib con fondo blanco sobre una página oscura (¿se estiliza `fig.patch`/`ax` con la misma paleta?). El valor puede estar en RECs puntuales: `--font-mono` para el caption del dataset y rigor de contraste. Fuentes obligatorias: `docs/diseno/00-estado-actual.md` (fuente primaria de tokens de facto, componentes, objetivos y restricciones), `docs/diseno/_TEMPLATE_comparacion.md` (estructura), en Sue `knowledge/estilos/tecnologico/guia.md` + `tokens.css`, `knowledge/diseno-visual.md`, `knowledge/tipos-pagina/app-interactiva.md` (la ficha de tipo más cercana al chatbot hasta que HANK-TECH-105 decida otra). Verificación puntual del código real en `app.py` y `src/chatbot/charts.py` (solo lectura): si difiere del relevamiento, prevalece el archivo real y se anota en "Fuentes leídas".

### Chatbot — objetivos y restricciones (normativo)

- Proyecto: `/Users/lreinoso/Asistente/04-Proyectos/2026Q3_Chatbot/` (raíz de este repo). UI Streamlit **1.63.0** en `app.py` (`streamlit run app.py`); gráficos matplotlib en `src/chatbot/charts.py`. No existe `.streamlit/config.toml` ni CSS propio: la app usa el tema claro por defecto de Streamlit y la paleta/tipografía default de matplotlib.
- KB de Sue (**solo lectura, por ruta absoluta**): `/Users/lreinoso/Asistente/04-Proyectos/sue_generadora_de_paginas_web/knowledge/` — `estilos/README.md` (contrato de 56 variables y su orden), `estilos/<estilo>/guia.md` + `tokens.css`, `tipos-pagina/<tipo>.md`, `diseno-visual.md`, `catalogo-patrones.md`, `buenas-practicas.md`. No crear, modificar ni borrar nada bajo esa ruta.
- Público (de `CLAUDE.md` y `docs/presentaciones/02-propuesta.md`): **productor** ganadero no técnico que pregunta desde el navegador "como si le preguntara a un técnico de confianza" y espera un gráfico + una explicación en palabras simples; **evaluador** académico (TP Integrador de IA Agéntica, Maestría UBA: la app se muestra en una demo evaluada). Fin: que la respuesta (gráfico + texto) se lea con confianza y sin fricción, en notebook y en celular.
- Ejes de impacto de cada recomendación: `productor` · `evaluador` · `grafico` (legibilidad del PNG y de su explicación) · `chat` (legibilidad del hilo/historial), cada uno ∈ {alto, medio, bajo, ninguno}.
- Superficie de cambio permitida (**HANK-ADR-021**, `02-System/decisions/HANK-ADR-021_superficie_visual_streamlit.md`, normativa): (1) `.streamlit/config.toml` `[theme]`; (2) un único bloque CSS inyectado desde `src/chatbot/ui_theme.py` (56 custom properties + reglas acotadas sobre selectores estables, anotando el riesgo de cambio entre versiones de Streamlit); (3) layout/widgets de `app.py`; (4) parámetros visuales de matplotlib en `src/chatbot/charts.py` sin cambiar firmas, validaciones ni `summary` de las tools. Prohibido: dependencias nuevas, reescribir la UI, tocar `agent.py`/`llm.py`/`data.py`, romper `.venv/bin/pytest -q`.
- **Este ticket no toca código**: solo escribe bajo `docs/diseno/` y `CHANGELOG.md`.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- HANK-TECH-097 (`00-estado-actual.md` y `_TEMPLATE_comparacion.md`)

## Tareas

1. Leer las fuentes obligatorias completas.
2. Crear `docs/diseno/estilo-tecnologico.md` copiando la estructura del template (mismos H2/H3, mismo orden) con `estilo: tecnologico` en el frontmatter.
3. Tabla de tokens: las **56 filas** del contrato en el orden de `knowledge/estilos/README.md`, con el valor de facto tomado de `00-estado-actual.md`, el valor de `knowledge/estilos/tecnologico/tokens.css`, el delta (igual / distinto / no definido) y un comentario breve que diga **por qué vía** se aplicaría (tema `config.toml`, CSS inyectado, matplotlib, o no aplicable en Streamlit).
4. Diferencias por dimensión: seis H3 (Tipografía, Color, Contraste, Espaciado, Layout, Componentes); en Componentes, los 11 bullets fijos del template en su orden. Incluir el gráfico como componente de pleno derecho: cómo se vería la paleta, el título y los ejes con este estilo.
5. Recomendaciones: entre 5 y 12 `### REC-tecnologico-NN — título`, numeradas `01`, `02`, …, cada una con los 6 bullets fijos (**Qué cambiar**, **Archivos** dentro de la superficie de HANK-ADR-021, **Esfuerzo** S|M|L, **Impacto** con los 4 ejes productor/evaluador/grafico/chat ∈ alto|medio|bajo|ninguno, **Dimensión**, **Riesgo**). Todas aplicables sin dependencias nuevas y sin reescribir la UI; si una implica cargar una fuente web vía `@import` en el CSS inyectado, marcar el riesgo de rendimiento y de red; si una depende de un selector `data-testid`, nombrarlo y marcar el riesgo de cambio entre versiones. Priorizar las que sirven al productor y a la legibilidad del gráfico + explicación.
6. Aptitud: `**Puntaje:** N/5` y justificación contra los objetivos.
7. Fuentes leídas: rutas (absolutas para Sue).
8. Longitud objetivo 250–450 líneas. Entrada en `CHANGELOG.md`.

## Reglas comunes

- Agregar la entrada de este ticket en `CHANGELOG.md` bajo `## [Sin publicar]` (categoría que
  corresponda), en una línea, con el id del ticket. Otros tickets corren en paralelo y también
  escriben `CHANGELOG.md`: editar con `Edit` insertando la línea, sin reescribir el archivo entero.
- Los `.md` de `docs/diseno/` llevan frontmatter `domain: tech` / `type: reference` / `proyecto: chatbot`.
- No modificar archivos fuera de la lista `writes` registrada para este ticket en
  `02-System/tickets.json` (otros tickets de la misma ola escriben otros archivos).
- Verificación de que no se tocó código: `git status --porcelain -- app.py src .streamlit pyproject.toml | wc -l` = 0.

## Criterios de aceptación

- `diff <(sed "s/<estilo>/tecnologico/g" docs/diseno/_TEMPLATE_comparacion.md | grep "^## \|^### " | grep -v "^### REC-") <(grep "^## \|^### " docs/diseno/estilo-tecnologico.md | grep -v "^### REC-")` vacío.
- `N=$(grep -c "^### REC-tecnologico-[0-9][0-9] " docs/diseno/estilo-tecnologico.md)`; 5 ≤ N ≤ 12; `grep -c "^- \*\*Esfuerzo:\*\* [SML]$" docs/diseno/estilo-tecnologico.md` = N; `grep -c "^- \*\*Impacto:\*\* productor=" docs/diseno/estilo-tecnologico.md` = N.
- Toda ruta citada en un bullet `**Archivos:**` pertenece a la superficie de HANK-ADR-021: `grep "^- \*\*Archivos:\*\*" docs/diseno/estilo-tecnologico.md | grep -o "\`[^\`]*\`" | tr -d "\`" | sort -u | grep -v "^\(.streamlit/config.toml\|app.py\|src/chatbot/ui_theme.py\|src/chatbot/charts.py\)$"` no imprime nada.
- `grep -c "^| \`--" docs/diseno/estilo-tecnologico.md` = 56.
- `grep -n "^\*\*Puntaje:\*\* [1-5]/5" docs/diseno/estilo-tecnologico.md` encuentra.
- `grep -n "^estilo: tecnologico" docs/diseno/estilo-tecnologico.md` encuentra.
- `git status --porcelain -- app.py src .streamlit pyproject.toml | wc -l` = 0.
- Entrada en `CHANGELOG.md` con `HANK-TECH-099`.

## Fuera de alcance

- Implementar cambios en el chatbot.
- Elegir el estilo final (HANK-TECH-106).
- Evaluar tipos de página (HANK-TECH-105).
- Modificar cualquier archivo de Sue.

## Tickets relacionados

- Depende de: HANK-TECH-097.
- Bloquea: HANK-TECH-106.
- Hermanos: HANK-TECH-098, HANK-TECH-100, HANK-TECH-101, HANK-TECH-102, HANK-TECH-103, HANK-TECH-104, HANK-TECH-105.
- Relacionado: HANK-ADR-021; HANK-ADR-004/HANK-ADR-005 de Sue.
