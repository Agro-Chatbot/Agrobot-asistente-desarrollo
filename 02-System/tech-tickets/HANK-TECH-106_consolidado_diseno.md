---
domain: tech
type: tech-ticket
---

# HANK-TECH-106 — Consolidar las comparaciones de estilo y tipos y definir la lista final de cambios visuales

## Objetivo

Producir `docs/diseno/consolidado.md`: matriz de todas las recomendaciones de los 8 informes (7 estilos + tipos de página), deduplicación, evaluación contra los objetivos de la app y la superficie de HANK-ADR-021, selección justificada de un estilo base y confirmación del tipo de referencia, y una **lista final de cambios** (`CAMBIO-NN`) en formato listo para convertirse en tickets de este proyecto.

## Contexto

Decisiones de arquitectura: **HANK-ADR-003** (Streamlit como UI: `app.py` de ~100 líneas, tema por defecto,
sin personalización profunda) y **HANK-ADR-021** (superficie de personalización visual permitida: tema
`config.toml` + un bloque CSS inyectado + `app.py` + matplotlib; sin reescribir la UI). En Sue:
**HANK-ADR-003** de Sue (ejes ortogonales estilo × tipo; el estilo es un `tokens.css` con contrato de 56
variables definido en `knowledge/estilos/README.md`; el tipo es una ficha
`knowledge/tipos-pagina/<tipo>.md` + un starter) y **HANK-ADR-004/HANK-ADR-005** de Sue (análisis comparativos
de proyectos externos; cuando el destino tiene el toolkit completo, los tickets y los informes viven en
el destino y leen la KB de Sue por ruta absoluta).

Es la síntesis de los 7 informes `docs/diseno/estilo-<estilo>.md`, de `docs/diseno/tipos-pagina.md` y de `00-estado-actual.md`. Los cambios de la lista final los capturará Main como tickets nuevos de este proyecto (HANK-TECH-107), numerados con el próximo ID libre en `02-System/tickets.json` **al momento de la captura** (no asumir un número fijo): por eso cada CAMBIO tiene que ser autocontenido, con archivos y criterios verificables en este repo.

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

- HANK-TECH-097 (estado actual)
- HANK-TECH-098 (comparación minimalista)
- HANK-TECH-099 (comparación tecnologico)
- HANK-TECH-100 (comparación empresarial)
- HANK-TECH-101 (comparación editorial)
- HANK-TECH-102 (comparación elegante)
- HANK-TECH-103 (comparación creativo)
- HANK-TECH-104 (comparación brutalista)
- HANK-TECH-105 (tipos de página)

## Tareas

1. Leer `00-estado-actual.md`, los 7 informes de estilo y `tipos-pagina.md` completos. Contar las RECs de cada uno (`grep -c "^### REC-"`).
2. Crear `docs/diseno/consolidado.md` (frontmatter `domain: tech`, `type: reference`, `proyecto: chatbot`) con **estas 10 H2 en este orden**:
   1. `## Resumen ejecutivo` — 5–10 líneas: estilo elegido, tipo de referencia, cuántos cambios, esfuerzo total.
   2. `## Matriz de recomendaciones` — tabla `ID | Origen | Dimensión | Esfuerzo | productor | evaluador | grafico | chat | Grupo` (la columna `ID` lleva el `REC-<estilo>-NN` o `REC-tipo-NN` de cada fila; `Origen` = nombre del estilo o `tipo`; encabezado literal `ID`) con **todas** las RECs de los 8 informes (el número de filas debe ser igual a la suma de RECs); `Grupo` = `G-NN` o `—`.
   3. `## Deduplicación` — grupos `### G-NN — formulación unificada` listando las RECs equivalentes entre informes.
   4. `## Evaluación contra los objetivos` — productor / evaluador / gráfico + explicación / hilo de chat; "MVP sin sobre-ingeniería"; superficie de HANK-ADR-021 (qué grupos caen fuera y por qué). Qué grupos pasan y cuáles no.
   5. `## Selección de estilo base` — tabla `Estilo | Puntaje (del informe) | Fortalezas | Debilidades` de los 7, y la decisión: **un** estilo base, o base + hasta 5 tokens sobreescritos tomados de otro estilo, con justificación explícita contra los objetivos.
   6. `## Tipo de página de referencia` — confirmar o corregir el `tipo_referencia` de `tipos-pagina.md` y qué RECs de tipo entran.
   7. `## Lista final de cambios` — entre 4 y 12 bloques `### CAMBIO-NN — título` con bullets fijos: **Objetivo**, **Archivos** (solo dentro de la superficie de HANK-ADR-021: `.streamlit/config.toml`, `app.py`, `src/chatbot/ui_theme.py`, `src/chatbot/charts.py`; más `tests/test_*.py` si el cambio necesita test), **Criterios de aceptación** (verificables por `grep` sobre esos archivos y por `.venv/bin/pytest -q`), **Prioridad** P1|P2|P3, **Dependencias** (CAMBIO-xx o "Ninguna"), **Origen** (REC-ids), **Esfuerzo** S|M|L. Salvo justificación explícita: `CAMBIO-01` es "crear `.streamlit/config.toml` con el `[theme]` derivado del estilo elegido" y `CAMBIO-02` es "crear `src/chatbot/ui_theme.py` con las 56 variables del contrato como custom properties en `:root` y las reglas acotadas, e inyectarlo una vez desde `app.py`"; los demás dependen de ellos. Ninguno puede requerir dependencias nuevas, reescribir la UI ni tocar `agent.py`/`llm.py`/`data.py`.
   8. `## Descartado` — RECs no adoptadas, con motivo en una línea cada una (incluir las que caen fuera de la superficie de HANK-ADR-021).
   9. `## Anexo: config.toml y bloque CSS propuestos` — un bloque ```toml con la sección `[theme]` completa y un bloque ```css con las 56 variables (estilo base + overrides), una por línea con dos espacios de indentación, encabezado `/* Chatbot de datos — tokens (base: <estilo>) — contrato knowledge/estilos/README.md de Sue */`.
   10. `## Próximo paso` — indicar que Main captura cada CAMBIO como un ticket nuevo de este proyecto (HANK-TECH-107), numerado con el próximo ID libre en `tickets.json` al momento de la captura, y registra la ADR de adopción de estilo.
3. Entrada en `CHANGELOG.md`.

## Reglas comunes

- Agregar la entrada de este ticket en `CHANGELOG.md` bajo `## [Sin publicar]` (categoría que
  corresponda), en una línea, con el id del ticket. Otros tickets corren en paralelo y también
  escriben `CHANGELOG.md`: editar con `Edit` insertando la línea, sin reescribir el archivo entero.
- Los `.md` de `docs/diseno/` llevan frontmatter `domain: tech` / `type: reference` / `proyecto: chatbot`.
- No modificar archivos fuera de la lista `writes` registrada para este ticket en
  `02-System/tickets.json` (otros tickets de la misma ola escriben otros archivos).
- Verificación de que no se tocó código: `git status --porcelain -- app.py src .streamlit pyproject.toml | wc -l` = 0.

## Criterios de aceptación

- `N=$(grep -c "^### CAMBIO-[0-9][0-9] " docs/diseno/consolidado.md)`; 4 ≤ N ≤ 12; `grep -c "^- \*\*Prioridad:\*\* P[123]" docs/diseno/consolidado.md` = N; `grep -c "^- \*\*Origen:\*\*" docs/diseno/consolidado.md` = N.
- `grep -c "^  --" docs/diseno/consolidado.md` = 56.
- `grep -c "^\[theme\]" docs/diseno/consolidado.md` = 1 y `grep -c "^primaryColor" docs/diseno/consolidado.md` = 1.
- Suma de `grep -c "^### REC-" docs/diseno/estilo-{minimalista,tecnologico,empresarial,editorial,elegante,creativo,brutalista}.md docs/diseno/tipos-pagina.md` = `grep -c "^| REC-" docs/diseno/consolidado.md`.
- `grep -c "^## " docs/diseno/consolidado.md` = 10 con los títulos literales de la tarea 2; `grep -n "^## Tipo de página de referencia" docs/diseno/consolidado.md` encuentra.
- Toda ruta citada en un bullet `**Archivos:**` pertenece a la superficie de HANK-ADR-021 o a `tests/`: `grep "^- \*\*Archivos:\*\*" docs/diseno/consolidado.md | grep -o "\`[^\`]*\`" | tr -d "\`" | sort -u | grep -v "^\(.streamlit/config.toml\|app.py\|src/chatbot/ui_theme.py\|src/chatbot/charts.py\|tests/test_[a-z_]*.py\)$"` no imprime nada.
- `git status --porcelain -- app.py src .streamlit pyproject.toml | wc -l` = 0.
- Entrada en `CHANGELOG.md` con `HANK-TECH-106`.

## Fuera de alcance

- Crear tickets (HANK-TECH-107, Main).
- Implementar.
- Modificar los 8 informes o `00-estado-actual.md`.

## Tickets relacionados

- Depende de: HANK-TECH-097..HANK-TECH-105.
- Bloquea: HANK-TECH-107.
- Relacionado: HANK-ADR-021; HANK-ADR-004/HANK-ADR-005 de Sue.
