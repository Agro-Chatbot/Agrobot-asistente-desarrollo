---
domain: tech
type: tech-ticket
---

# HANK-TECH-105 — Evaluar los 7 tipos de página de Sue contra el chatbot y elegir el tipo de referencia

## Objetivo

Producir `docs/diseno/tipos-pagina.md`: evaluación de los 7 tipos de página del catálogo de Sue (`app-interactiva`, `blog`, `dashboard`, `documentacion`, `landing`, `portfolio`, `tienda`) contra lo que el chatbot es como página, elección justificada de **un** tipo de referencia, recomendaciones de layout y patrones (`REC-tipo-NN`) aplicables en Streamlit, y constancia de la brecha del catálogo (no existe un tipo `chat`).

## Contexto

Decisiones de arquitectura: **HANK-ADR-003** (Streamlit como UI: `app.py` de ~100 líneas, tema por defecto,
sin personalización profunda) y **HANK-ADR-021** (superficie de personalización visual permitida: tema
`config.toml` + un bloque CSS inyectado + `app.py` + matplotlib; sin reescribir la UI). En Sue:
**HANK-ADR-003** de Sue (ejes ortogonales estilo × tipo; el estilo es un `tokens.css` con contrato de 56
variables definido en `knowledge/estilos/README.md`; el tipo es una ficha
`knowledge/tipos-pagina/<tipo>.md` + un starter) y **HANK-ADR-004/HANK-ADR-005** de Sue (análisis comparativos
de proyectos externos; cuando el destino tiene el toolkit completo, los tickets y los informes viven en
el destino y leen la KB de Sue por ruta absoluta).

En First Class el tipo estaba fijo (`blog`); acá ninguno de los 7 tipos modela una UI de chat sobre un dataset, así que este ticket cubre el eje **tipo de página** en un solo informe (no uno por tipo: siete informes sobre una app de un único layout se repetirían). Corre en la misma ola que las 7 comparaciones de estilo (HANK-TECH-098..104) y lo consolida HANK-TECH-106. Fuentes obligatorias: `docs/diseno/00-estado-actual.md`, `docs/diseno/_TEMPLATE_comparacion.md` (formato de las RECs), en Sue las 7 fichas `knowledge/tipos-pagina/<tipo>.md`, `knowledge/catalogo-patrones.md`, `knowledge/buenas-practicas.md`, `knowledge/diseno-visual.md`. Verificación puntual en `app.py` (solo lectura).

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
2. Crear `docs/diseno/tipos-pagina.md` (frontmatter `domain: tech`, `type: reference`, `proyecto: chatbot`, `tipo_referencia: <tipo elegido>`) con **exactamente estas 7 H2 en este orden**:
   1. `## Resumen` — 5–10 líneas: tipo elegido, cuántas RECs, si hace falta un tipo `chat`.
   2. `## El chatbot como página` — layout actual (una columna centrada, sin nav ni sidebar, hilo de chat + gráfico), entidades visibles (dataset, pregunta, respuesta = gráfico + texto, ejemplos), flujo del usuario (de `docs/flujo_producto.md`), qué patrones del `catalogo-patrones.md` ya están presentes de forma implícita (Card, Badge, Form, Estado vacío…).
   3. `## Matriz de tipos` — tabla de **7 filas**, primera celda el nombre literal del tipo: `Tipo | Cuándo usarlo (ficha) | Layout | Patrones recomendados | Aptitud N/5 | Qué tomar para el chatbot`.
   4. `## Tipo de referencia` — la decisión (**un** tipo) y su justificación contra productor / evaluador / gráfico / chat; candidatos a discutir explícitamente: `app-interactiva` (formularios + mutaciones + respuesta en tiempo real) y `dashboard` (métricas + sidebar). Qué se toma y qué no de la ficha elegida.
   5. `## Recomendaciones` — entre 5 y 12 `### REC-tipo-NN — título` con los 6 bullets fijos del template (**Qué cambiar**, **Archivos** dentro de la superficie de HANK-ADR-021, **Esfuerzo**, **Impacto** productor/evaluador/grafico/chat, **Dimensión** ∈ {layout, componentes, espaciado, tipografía, color, contraste}, **Riesgo**). Candidatas a evaluar (no obligatorias): sidebar con ficha del dataset (nombre, filas, columnas, rango de fechas) en vez del caption; ejemplos de preguntas como chips/cards persistentes; badge del dataset; jerarquía título/caption; ancho de contenedor (`layout`) y del gráfico (`use_container_width`); estado vacío diseñado; separación visual entre turnos; `page_icon`.
   6. `## Brecha en el catálogo de Sue` — si un tipo `chat` (o `asistente`) debería existir: qué definiría (cuándo usarlo, layout, patrones, starter) y qué lo diferencia del tipo elegido. **No crear nada en Sue**: la captura al backlog de Sue la hace Main a partir de esta sección.
   7. `## Fuentes leídas` — rutas (absolutas para Sue).
3. Longitud objetivo 200–400 líneas. Entrada en `CHANGELOG.md`.

## Reglas comunes

- Agregar la entrada de este ticket en `CHANGELOG.md` bajo `## [Sin publicar]` (categoría que
  corresponda), en una línea, con el id del ticket. Otros tickets corren en paralelo y también
  escriben `CHANGELOG.md`: editar con `Edit` insertando la línea, sin reescribir el archivo entero.
- Los `.md` de `docs/diseno/` llevan frontmatter `domain: tech` / `type: reference` / `proyecto: chatbot`.
- No modificar archivos fuera de la lista `writes` registrada para este ticket en
  `02-System/tickets.json` (otros tickets de la misma ola escriben otros archivos).
- Verificación de que no se tocó código: `git status --porcelain -- app.py src .streamlit pyproject.toml | wc -l` = 0.

## Criterios de aceptación

- `grep -c "^## " docs/diseno/tipos-pagina.md` = 7 con los títulos literales de la tarea 2.
- `grep -c "^| \(app-interactiva\|blog\|dashboard\|documentacion\|landing\|portfolio\|tienda\) |" docs/diseno/tipos-pagina.md` = 7.
- `N=$(grep -c "^### REC-tipo-[0-9][0-9] " docs/diseno/tipos-pagina.md)`; 5 ≤ N ≤ 12; `grep -c "^- \*\*Esfuerzo:\*\* [SML]$" docs/diseno/tipos-pagina.md` = N; `grep -c "^- \*\*Impacto:\*\* productor=" docs/diseno/tipos-pagina.md` = N.
- Toda ruta citada en un bullet `**Archivos:**` pertenece a la superficie de HANK-ADR-021 (mismo comando de verificación que en HANK-TECH-098..104).
- `grep -n "^tipo_referencia: \(app-interactiva\|blog\|dashboard\|documentacion\|landing\|portfolio\|tienda\)$" docs/diseno/tipos-pagina.md` encuentra.
- `git status --porcelain -- app.py src .streamlit pyproject.toml | wc -l` = 0.
- Entrada en `CHANGELOG.md` con `HANK-TECH-105`.

## Fuera de alcance

- Implementar cambios en el chatbot.
- Comparar estilos (HANK-TECH-098..104) o elegir el estilo final (HANK-TECH-106).
- Crear un tipo de página o un starter en Sue.

## Tickets relacionados

- Depende de: HANK-TECH-097.
- Bloquea: HANK-TECH-106.
- Hermanos: HANK-TECH-098..HANK-TECH-104.
- Relacionado: HANK-ADR-021; HANK-ADR-003/HANK-ADR-004/HANK-ADR-005 de Sue.
