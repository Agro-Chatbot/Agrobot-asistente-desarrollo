---
domain: tech
type: tech-ticket
---

# HANK-TECH-107 — Capturar y ejecutar los cambios visuales de consolidado.md

## Objetivo

Convertir la lista final de cambios de `docs/diseno/consolidado.md` en tickets nuevos de este proyecto (numerados con el próximo ID libre en `02-System/tickets.json` al momento de ejecutar este ticket), registrar la ADR de adopción de estilo, ejecutarlos con `run-parallel.sh` y dejar la trazabilidad en `docs/diseno/captura.md`.

## Contexto

Decisiones de arquitectura: **HANK-ADR-003** (Streamlit como UI: `app.py` de ~100 líneas, tema por defecto,
sin personalización profunda) y **HANK-ADR-021** (superficie de personalización visual permitida: tema
`config.toml` + un bloque CSS inyectado + `app.py` + matplotlib; sin reescribir la UI). En Sue:
**HANK-ADR-003** de Sue (ejes ortogonales estilo × tipo; el estilo es un `tokens.css` con contrato de 56
variables definido en `knowledge/estilos/README.md`; el tipo es una ficha
`knowledge/tipos-pagina/<tipo>.md` + un starter) y **HANK-ADR-004/HANK-ADR-005** de Sue (análisis comparativos
de proyectos externos; cuando el destino tiene el toolkit completo, los tickets y los informes viven en
el destino y leen la KB de Sue por ruta absoluta).

**Este ticket lo ejecuta Main (el agente principal de la conversación), no un coder.** Su `status` permanece `pending` hasta que Main lo cierre; **nunca** se pasa a `ready`, así `run-parallel.sh --auto` lo ignora. Motivo: crear tickets y orquestar olas es tarea del `backlog-manager`, el `planner` y `run-parallel.sh` invocados desde Main, no de un coder dentro de un ticket. El próximo ADR y el próximo ID de ticket avanzan de forma independiente de este ticket (a la fecha de su redacción, 2026-09-12, el máximo era HANK-TECH-107 y la última ADR la 021): **no asumir números fijos**; consultar `tickets.json` y `decisions.json` al momento de ejecutar.

### Chatbot — objetivos y restricciones (normativo)

- Proyecto: `/Users/lreinoso/Asistente/04-Proyectos/2026Q3_Chatbot/` (raíz de este repo). UI Streamlit **1.63.0** en `app.py` (`streamlit run app.py`); gráficos matplotlib en `src/chatbot/charts.py`. No existe `.streamlit/config.toml` ni CSS propio: la app usa el tema claro por defecto de Streamlit y la paleta/tipografía default de matplotlib.
- KB de Sue (**solo lectura, por ruta absoluta**): `/Users/lreinoso/Asistente/04-Proyectos/sue_generadora_de_paginas_web/knowledge/` — `estilos/README.md` (contrato de 56 variables y su orden), `estilos/<estilo>/guia.md` + `tokens.css`, `tipos-pagina/<tipo>.md`, `diseno-visual.md`, `catalogo-patrones.md`, `buenas-practicas.md`. No crear, modificar ni borrar nada bajo esa ruta.
- Público (de `CLAUDE.md` y `docs/presentaciones/02-propuesta.md`): **productor** ganadero no técnico que pregunta desde el navegador "como si le preguntara a un técnico de confianza" y espera un gráfico + una explicación en palabras simples; **evaluador** académico (TP Integrador de IA Agéntica, Maestría UBA: la app se muestra en una demo evaluada). Fin: que la respuesta (gráfico + texto) se lea con confianza y sin fricción, en notebook y en celular.
- Ejes de impacto de cada recomendación: `productor` · `evaluador` · `grafico` (legibilidad del PNG y de su explicación) · `chat` (legibilidad del hilo/historial), cada uno ∈ {alto, medio, bajo, ninguno}.
- Superficie de cambio permitida (**HANK-ADR-021**, `02-System/decisions/HANK-ADR-021_superficie_visual_streamlit.md`, normativa): (1) `.streamlit/config.toml` `[theme]`; (2) un único bloque CSS inyectado desde `src/chatbot/ui_theme.py` (56 custom properties + reglas acotadas sobre selectores estables, anotando el riesgo de cambio entre versiones de Streamlit); (3) layout/widgets de `app.py`; (4) parámetros visuales de matplotlib en `src/chatbot/charts.py` sin cambiar firmas, validaciones ni `summary` de las tools. Prohibido: dependencias nuevas, reescribir la UI, tocar `agent.py`/`llm.py`/`data.py`, romper `.venv/bin/pytest -q`.
- **Este ticket no implementa**: crea tickets, registra la ADR y orquesta la ejecución; el código lo cambian los tickets que salen de él.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- HANK-TECH-106 (`consolidado.md`)

## Tareas

Pasos de Main (cwd = raíz de este repo):
1. Escribir `02-System/decisions/HANK-ADR-0NN_adopcion_estilo_<estilo>_ui.md` (desde `_TEMPLATE.md`, NN = próximo libre) + fila `Aceptada` en `02-System/decisions.json` (claves `adr_id/title/status/date/path`): estilo base elegido (+ overrides si los hay), tipo de página de referencia, referencia a `docs/diseno/consolidado.md` y a HANK-ADR-021.
2. Invocar el `backlog-manager` con `consolidado.md`: un ticket por `CAMBIO-NN`, con `depends_on` según **Dependencias**, `writes` según **Archivos**, `discovered_from: docs/diseno/consolidado.md`, criterios copiados; registrar en `tickets.json` como `pending`.
3. Refinar con el `planner` y pasar a `ready`.
4. `SHARED_FILES="CHANGELOG.md" ./run-parallel.sh --dry-run --wave` y luego `SHARED_FILES="CHANGELOG.md" ./run-parallel.sh --auto` (con `nohup`), iterando hasta que no queden ejecutables; re-lanzar `blocked` resueltos. Si varios tickets escriben `app.py` o `ui_theme.py`, ejecutarlos en serie con `run-ticket.sh` en vez de en paralelo (mismo criterio que se aplicó en First Class).
5. Verificar `.venv/bin/pytest -q` (exit 0), `python -m compileall src` (exit 0), `test -f .streamlit/config.toml`, `test -f src/chatbot/ui_theme.py`, y revisar visualmente con `streamlit run app.py` (una pregunta de ejemplo: gráfico + explicación con el estilo aplicado).
6. Escribir `docs/diseno/captura.md` (frontmatter `domain: tech`, `type: reference`, `proyecto: chatbot`) con tabla `CAMBIO | Ticket | Título | Prioridad | depends_on | Status` (una fila por CAMBIO, primera celda `CAMBIO-NN`) y las secciones `## Cómo se ejecutó`, `## Verificación`, `## Pendiente conocido`; entrada en `CHANGELOG.md`; `python3 scripts/update_ticket_status.py HANK-TECH-107 done`.
7. Si `tipos-pagina.md` / `consolidado.md` concluyen que a Sue le falta un tipo `chat`, capturarlo en el backlog **de Sue** (`/Users/lreinoso/Asistente/04-Proyectos/sue_generadora_de_paginas_web/02-System/`) vía su `backlog-manager`, con `discovered_from: 2026Q3_Chatbot/docs/diseno/tipos-pagina.md`.

## Reglas comunes

- Agregar la entrada de este ticket en `CHANGELOG.md` bajo `## [Sin publicar]`, en una línea, con el id del ticket.
- Los `.md` de `docs/diseno/` llevan frontmatter `domain: tech` / `type: reference` / `proyecto: chatbot`.
- No modificar archivos fuera de la lista `writes` registrada para este ticket (los cambios de código los hacen los tickets creados en el paso 2, cada uno con su propio `writes`).

## Criterios de aceptación

- `python3 -c "import json; caps=[l.split('|')[2].strip() for l in open('docs/diseno/captura.md') if l.strip().startswith('| CAMBIO-')]; ts={t['ticket_id']: t for t in json.load(open('02-System/tickets.json'))['tickets']}; print(len(caps), all(ts[c]['status']=='done' for c in caps))"` imprime `N True`, con N = cantidad de `### CAMBIO-` en `consolidado.md`.
- `grep -c "^| CAMBIO-" docs/diseno/captura.md` = N.
- `ls 02-System/decisions/HANK-ADR-0*_adopcion_estilo_*` existe y `decisions.json` lo registra.
- `.venv/bin/pytest -q` sale 0; `test -f .streamlit/config.toml`; `test -f src/chatbot/ui_theme.py`; `grep -c "ui_theme" app.py` ≥ 1 (si CAMBIO-01/02 son los de tema y tokens).
- Entrada en `CHANGELOG.md` con `HANK-TECH-107`.

## Fuera de alcance

- Implementar los cambios dentro de este ticket (los implementan los tickets creados).
- Modificar `agent.py`, `llm.py`, `data.py` o las tools de graficado más allá de su estilo visual.
- Reemplazar Streamlit.

## Tickets relacionados

- Depende de: HANK-TECH-106.
- Relacionado: HANK-ADR-021, HANK-ADR-003; HANK-ADR-004/HANK-ADR-005 de Sue.
