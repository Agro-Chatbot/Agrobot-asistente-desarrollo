---
domain: tech
type: reference
proyecto: chatbot
---

# Consolidado de diseño visual — chatbot

## Resumen ejecutivo

Estilo base elegido: **minimalista** (único de los 7 con puntaje de aptitud 3/5 junto a
`empresarial` y `elegante`, pero el más cercano al tema claro que Streamlit ya usa de facto y
el de menor riesgo dentro de la superficie de **HANK-ADR-021**). Tipo de página de referencia:
**`app-interactiva`**, confirmado sin cambios respecto de `docs/diseno/tipos-pagina.md`. De las
71 recomendaciones (`REC-*`) de los 8 informes de origen, 13 grupos de duplicados (`G-01`..`G-13`)
cubren 58 de ellas; la evaluación contra los objetivos del chatbot (productor, evaluador, gráfico,
chat, MVP sin sobre-ingeniería) deja **9 cambios finales** (`CAMBIO-01`..`CAMBIO-09`), 7 de
esfuerzo S y 2 de esfuerzo M, todos dentro de los 4 archivos que habilita HANK-ADR-021
(`.streamlit/config.toml`, `app.py`, `src/chatbot/ui_theme.py`, `src/chatbot/charts.py`). El resto
de las recomendaciones (27 `REC-*`) queda en `## Descartado`, principalmente por requerir recursos
fuera de la superficie permitida (fuentes web vía `@import`), por no aportar valor más allá de lo
que ya logra el tema por defecto, o por tensionar con "confianza sin tecnicismos" para el productor.

## Matriz de recomendaciones

| ID | Origen | Dimensión | Esfuerzo | productor | evaluador | grafico | chat | Grupo |
|---|---|---|---|---|---|---|---|---|
| REC-minimalista-01 | minimalista | color | S | medio | medio | ninguno | bajo | G-07 |
| REC-minimalista-02 | minimalista | color | M | alto | medio | alto | ninguno | G-01 |
| REC-minimalista-03 | minimalista | contraste | S | medio | bajo | ninguno | medio | G-02 |
| REC-minimalista-04 | minimalista | espaciado | S | medio | bajo | ninguno | alto | G-03 |
| REC-minimalista-05 | minimalista | componentes | S | bajo | bajo | ninguno | ninguno | — |
| REC-minimalista-06 | minimalista | componentes | S | bajo | bajo | ninguno | bajo | G-08 |
| REC-minimalista-07 | minimalista | contraste | M | alto | medio | ninguno | medio | G-04 |
| REC-minimalista-08 | minimalista | tipografía | S | medio | medio | alto | ninguno | G-05 |
| REC-tecnologico-01 | tecnologico | color | S | alto | medio | ninguno | alto | G-07 |
| REC-tecnologico-02 | tecnologico | color | M | alto | alto | alto | ninguno | G-01 |
| REC-tecnologico-03 | tecnologico | contraste | S | alto | medio | ninguno | medio | G-04 |
| REC-tecnologico-04 | tecnologico | tipografía | S | bajo | medio | ninguno | ninguno | G-13 |
| REC-tecnologico-05 | tecnologico | contraste | S | medio | bajo | ninguno | medio | G-02 |
| REC-tecnologico-06 | tecnologico | contraste | S | medio | medio | ninguno | medio | — |
| REC-tecnologico-07 | tecnologico | color | M | medio | bajo | ninguno | alto | G-03 |
| REC-tecnologico-08 | tecnologico | componentes | S | bajo | bajo | ninguno | ninguno | G-08 |
| REC-tecnologico-09 | tecnologico | espaciado | S | bajo | bajo | ninguno | medio | — |
| REC-tecnologico-10 | tecnologico | tipografía | S | medio | ninguno | ninguno | bajo | G-09 |
| REC-empresarial-01 | empresarial | color | S | medio | alto | ninguno | medio | G-07 |
| REC-empresarial-02 | empresarial | color | S | bajo | medio | ninguno | bajo | G-07 |
| REC-empresarial-03 | empresarial | contraste | S | alto | medio | ninguno | alto | G-04 |
| REC-empresarial-04 | empresarial | tipografía | S | bajo | medio | ninguno | bajo | G-10 |
| REC-empresarial-05 | empresarial | tipografía | M | medio | medio | ninguno | bajo | G-10 |
| REC-empresarial-06 | empresarial | contraste | M | medio | medio | ninguno | medio | G-02 |
| REC-empresarial-07 | empresarial | espaciado | M | medio | bajo | ninguno | alto | G-03 |
| REC-empresarial-08 | empresarial | layout | M | alto | medio | bajo | alto | G-11 |
| REC-empresarial-09 | empresarial | componentes | M | alto | alto | alto | ninguno | G-01 |
| REC-editorial-01 | editorial | color | S | alto | medio | ninguno | alto | G-07 |
| REC-editorial-02 | editorial | color | S | bajo | bajo | ninguno | bajo | G-07 |
| REC-editorial-03 | editorial | contraste | M | alto | medio | ninguno | alto | G-04 |
| REC-editorial-04 | editorial | tipografía | S | medio | bajo | ninguno | alto | — |
| REC-editorial-05 | editorial | tipografía | S | bajo | medio | ninguno | ninguno | — |
| REC-editorial-06 | editorial | contraste | S | medio | alto | ninguno | medio | G-02 |
| REC-editorial-07 | editorial | color | M | alto | medio | alto | ninguno | G-01 |
| REC-editorial-08 | editorial | tipografía | S | medio | bajo | medio | ninguno | G-06 |
| REC-editorial-09 | editorial | espaciado | S | bajo | bajo | ninguno | bajo | — |
| REC-editorial-10 | editorial | color | S | bajo | bajo | ninguno | bajo | — |
| REC-elegante-01 | elegante | color | S | medio | medio | ninguno | medio | G-07 |
| REC-elegante-02 | elegante | tipografía | S | bajo | medio | ninguno | ninguno | G-09 |
| REC-elegante-03 | elegante | tipografía | M | bajo | bajo | ninguno | ninguno | G-09 |
| REC-elegante-04 | elegante | contraste | S | medio | bajo | ninguno | bajo | G-04 |
| REC-elegante-05 | elegante | color | M | alto | medio | alto | ninguno | G-01 |
| REC-elegante-06 | elegante | color | S | medio | medio | alto | ninguno | G-06 |
| REC-elegante-07 | elegante | tipografía | S | alto | bajo | alto | ninguno | G-05 |
| REC-elegante-08 | elegante | espaciado | S | medio | bajo | ninguno | alto | G-03 |
| REC-elegante-09 | elegante | componentes | S | bajo | medio | medio | ninguno | — |
| REC-elegante-10 | elegante | layout | S | alto | bajo | ninguno | medio | G-12 |
| REC-creativo-01 | creativo | color | S | medio | medio | ninguno | medio | G-07 |
| REC-creativo-02 | creativo | color | M | alto | medio | alto | ninguno | G-01 |
| REC-creativo-03 | creativo | color | M | alto | bajo | alto | ninguno | — |
| REC-creativo-04 | creativo | tipografía | S | alto | bajo | alto | ninguno | G-05 |
| REC-creativo-05 | creativo | color | S | bajo | medio | medio | ninguno | G-06 |
| REC-creativo-06 | creativo | componentes | S | bajo | medio | medio | medio | G-03 |
| REC-creativo-07 | creativo | componentes | S | medio | bajo | ninguno | medio | G-02 |
| REC-creativo-08 | creativo | contraste | S | medio | bajo | ninguno | bajo | G-04 |
| REC-creativo-09 | creativo | tipografía | S | bajo | medio | ninguno | ninguno | G-09 |
| REC-brutalista-01 | brutalista | color | S | medio | medio | ninguno | bajo | G-07 |
| REC-brutalista-02 | brutalista | componentes | M | bajo | medio | ninguno | medio | G-03 |
| REC-brutalista-03 | brutalista | contraste | S | medio | bajo | ninguno | medio | G-02 |
| REC-brutalista-04 | brutalista | componentes | S | medio | bajo | medio | ninguno | — |
| REC-brutalista-05 | brutalista | tipografía | S | bajo | bajo | ninguno | bajo | G-13 |
| REC-brutalista-06 | brutalista | tipografía | S | bajo | bajo | medio | ninguno | G-05 |
| REC-brutalista-07 | brutalista | contraste | M | alto | medio | ninguno | medio | G-04 |
| REC-tipo-01 | tipo | layout | S | medio | alto | ninguno | bajo | — |
| REC-tipo-02 | tipo | componentes | M | alto | medio | ninguno | bajo | G-12 |
| REC-tipo-03 | tipo | componentes | S | bajo | medio | ninguno | ninguno | — |
| REC-tipo-04 | tipo | tipografía | S | medio | bajo | ninguno | ninguno | G-10 |
| REC-tipo-05 | tipo | layout | S | alto | medio | alto | ninguno | G-11 |
| REC-tipo-06 | tipo | componentes | M | alto | bajo | ninguno | medio | G-12 |
| REC-tipo-07 | tipo | espaciado | S | medio | bajo | ninguno | alto | G-03 |
| REC-tipo-08 | tipo | componentes | S | bajo | medio | ninguno | ninguno | — |

## Deduplicación

### G-01 — formulación unificada: paleta de gráficos accesible en vez de `tab10`

Todas proponen lo mismo: fijar en `charts.py` un ciclo de color propio verificado a ≥3:1 contra
fondo blanco (4 de los 10 colores de `tab10` hoy no llegan a ese mínimo), en vez del color cycle
default de matplotlib. `REC-minimalista-02`, `REC-tecnologico-02`, `REC-empresarial-09`,
`REC-editorial-07`, `REC-elegante-05`, `REC-creativo-02`.

### G-02 — formulación unificada: anillo de foco visible en `stChatInputTextArea`

Agregar una regla `:focus-visible` con un anillo de color sobre el input del chat, que hoy depende
enteramente del foco default del navegador. `REC-minimalista-03`, `REC-tecnologico-05`,
`REC-empresarial-06`, `REC-editorial-06`, `REC-creativo-07`, `REC-brutalista-03`.

### G-03 — formulación unificada: diferenciar visualmente los turnos del historial de chat

Recurso distinto según el estilo (espaciado, fondo alterno o borde), pero el objetivo es el mismo:
que cada turno de `stChatMessage` se perciba como una unidad separada sin depender solo del
avatar. `REC-minimalista-04`, `REC-empresarial-07`, `REC-elegante-08`, `REC-tipo-07`,
`REC-tecnologico-07`, `REC-brutalista-02`, `REC-creativo-06`.

### G-04 — formulación unificada: corregir el contraste AA de `stAlert` (warning/error)

`st.warning` hoy no cumple AA (3.19:1) y `st.error` cumple por muy poco margen (4.58:1); las 7
RECs proponen sobrescribir texto/fondo de `stAlert` con tonos propios del estilo, todas fuera de
las 6 claves de `[theme]`. `REC-minimalista-07`, `REC-tecnologico-03`, `REC-empresarial-03`,
`REC-editorial-03`, `REC-elegante-04`, `REC-creativo-08`, `REC-brutalista-07`.

### G-05 — formulación unificada: título del gráfico legible y jerarquizado

Capitalizar/formatear el título generado por f-string (hoy produce literalmente "sum de X por Y")
y darle mayor tamaño/peso que las etiquetas de los ejes. `REC-minimalista-08`, `REC-elegante-07`,
`REC-creativo-04`, `REC-brutalista-06`.

### G-06 — formulación unificada: fondo del gráfico alineado al tema de la página

Ajustar `figure.facecolor`/`axes.facecolor` para que el PNG no quede "roto" visualmente sobre el
resto de la UI. `REC-editorial-08`, `REC-elegante-06`, `REC-creativo-05`.

### G-07 — formulación unificada: adoptar un tema de color propio vía `config.toml`

Las 9 RECs proponen lo mismo estructuralmente —reemplazar el `primaryColor`/`backgroundColor`/
`secondaryBackgroundColor`/`textColor` default de Streamlit por una paleta propia, vía las 6
claves de `[theme]`— aunque cada estilo propone tonos distintos. `REC-minimalista-01`,
`REC-tecnologico-01`, `REC-empresarial-01`, `REC-empresarial-02`, `REC-editorial-01`,
`REC-editorial-02`, `REC-elegante-01`, `REC-creativo-01`, `REC-brutalista-01`.

### G-08 — formulación unificada: radio y sombra sutil en expander/inputs

`REC-minimalista-06`, `REC-tecnologico-08`.

### G-09 — formulación unificada: no cargar fuentes web externas, usar fallback de sistema

Todas coinciden en que el costo de red de un `@import`/`<link>` de fuente web no se justifica para
el público objetivo (conexión posiblemente limitada en el campo); usar la familia de fallback del
sistema alcanza el espíritu del estilo. `REC-tecnologico-10`, `REC-elegante-02`, `REC-elegante-03`,
`REC-creativo-09`.

### G-10 — formulación unificada: jerarquía tipográfica título/caption reforzada

`REC-empresarial-04`, `REC-empresarial-05`, `REC-tipo-04`.

### G-11 — formulación unificada: ancho del contenedor de contenido coherente con el gráfico

`REC-empresarial-08` (760px institucional) y `REC-tipo-05` (`use_container_width` en `st.image`)
persiguen lo mismo desde dos ángulos: que el ancho de columna y el del gráfico respondan al
viewport real en vez de un valor fijo.

### G-12 — formulación unificada: mantener accesibles los ejemplos más allá de la primera pregunta

El expander de ejemplos desaparece hoy tras la primera pregunta sin forma de volver a verlo.
`REC-elegante-10`, `REC-tipo-02`, `REC-tipo-06`.

### G-13 — formulación unificada: tipografía monoespaciada acotada al caption del dataset

`REC-tecnologico-04`, `REC-brutalista-05`.

## Evaluación contra los objetivos

**Productor** (confianza sin tecnicismos): lo que más ayuda es lo que reduce fricción de lectura
sin agregar ruido — `G-01`/`G-05`/`G-06` (el gráfico se lee mejor y con un título en palabras
simples), `G-04` (el aviso de validación se lee sin forzar la vista) y `G-03` (el hilo de
preguntas/respuestas se distingue turno a turno). Lo que tensiona con este objetivo: estilos que
imponen una identidad fuerte —tecnológico (fondo oscuro "de consola"), creativo (saturación,
radios grandes), brutalista (bordes gruesos, tipografía monoespaciada de cuerpo)— porque
comunican "herramienta para developers" o "producto con personalidad" antes que "técnico de
confianza".

**Evaluador** (rigor, previsibilidad): favorece un tema sobrio y consistente (`G-07`), foco
visible (`G-02`) y contraste correcto (`G-04`); no depende de ninguna identidad visual llamativa.
`empresarial` puntúa mejor en este eje específico, pero aplicado a fondo se aleja del eje
productor (ver `## Selección de estilo base`).

**Gráfico** (legibilidad del PNG + su explicación): los grupos con impacto `alto` en esta columna
son `G-01` (paleta accesible), `G-05` (título jerarquizado) y `G-11`/`REC-tipo-05` (gráfico
responsive al viewport) — estos tres concentran la mayor parte del valor real medible (contraste
WCAG, legibilidad en celular).

**Chat** (legibilidad del hilo): `G-03` (diferenciación de turnos) y `G-02` (foco del input) son
los de mayor impacto; ninguno requiere tocar `agent.py`/`llm.py`.

**MVP sin sobre-ingeniería:** se descartan grupos que agregan estructura nueva sin necesidad —
`REC-tipo-01` (sidebar de navegación persistente, pensado para secciones que el chatbot no tiene),
`G-12` (cards/estado vacío enriquecido, útil pero no crítico para un MVP de demo académica) y
`G-10` (jerarquía de encabezados ya suficientemente clara con un único H1) — quedan documentados
para una iteración futura, no en la lista final.

**Superficie de HANK-ADR-021:** todos los 13 grupos son técnicamente alcanzables dentro de los 4
archivos habilitados; ningún grupo completo cae fuera por sí mismo. La única recomendación
individual que sí tensiona la superficie es `REC-elegante-03` (cargar una fuente web real vía
`@import`): está dentro de `ui_theme.py`, pero el costo de red para un público que puede navegar
con conexión limitada pesa más que el beneficio tipográfico — de ahí que `G-09` resuelva "no
cargarla" en vez de "cargarla". `G-03` vía bordes gruesos (`REC-brutalista-02`) es la otra
recomendación de riesgo: el propio informe de `brutalista` advierte que Streamlit no expone el
radio/sombra interno de cada widget de forma limpia vía CSS inyectado, por lo que el resultado
real sería un híbrido, no el brutalismo puro de la guía — se prefiere la vía de espaciado
(`minimalista`/`elegante`/`tipo`) para `G-03` en la lista final.

## Selección de estilo base

| Estilo | Puntaje (del informe) | Fortalezas | Debilidades |
|---|---|---|---|
| minimalista | 3/5 | Ya cercano al tema claro default de Streamlit (bajo riesgo); ningún REC necesita dependencias nuevas; coherente con "confianza sin tecnicismos" por ser monocromo y no competir con el gráfico. | Valor diferencial moderado: gran parte del contrato de 56 tokens queda "no aplicable" nativamente y solo alcanzable vía CSS inyectado. |
| tecnologico | 2/5 | Buena legibilidad de datos técnicos (`--font-mono`), reglas de uso de paleta claras (60-30-10). | Fondo oscuro + identidad "de consola" comunica "herramienta de developer", no "técnico de confianza"; el PNG de matplotlib con fondo blanco queda roto sobre una página oscura si no se toca `charts.py` a fondo. |
| empresarial | 3/5 | Mejor encaje con el eje evaluador (contraste alto, foco obligatorio, consistente); casi todo declarativo vía `theme.*`. | Aplicado a fondo (sidebar, navbar, tablas densas) se aleja del tono conversacional cercano que espera el productor rural. |
| editorial | 2/5 | La propia guía se autolimita ("no para paneles de datos ni apps con mucha interacción"); varios tokens sueltos sí aportan valor (contraste de alertas, paleta de gráfico). | Identidad completa (columna de 640px, dos familias serif) no calza con una app de preguntas y gráficos, no de lectura larga. |
| elegante | 3/5 | Mejora objetiva de contraste en warning/primario y en la paleta de gráfico; tipografía serif de fallback sin costo de red. | El whitespace generoso del estilo "de fábrica" compite con ver varios turnos sin scroll en celular; la identidad tipográfica real exige cargar fuente web. |
| creativo | 2/5 | La guía de Sue la descarta explícitamente para "sitios institucionales, financieros ni documentación técnica densa"; aporte real solo en paleta de gráfico acotada. | Color saturado y radios grandes compiten con "leerse sin fricción y con confianza"; tensiona con el registro de "técnico de confianza". |
| brutalista | 2/5 | Foco visible y corrección de contraste de avisos son de bajo riesgo y valor real. | El rasgo definitorio (bordes gruesos, radio cero) no tiene forma limpia de aplicarse vía CSS inyectado sobre los widgets internos de Streamlit; tipografía monoespaciada de cuerpo completo es un riesgo directo para el objetivo de "técnico de confianza". |

**Decisión: estilo base único, `minimalista`, sin overrides de otro estilo.** De los tres
puntajes máximos (minimalista, empresarial, elegante, los tres en 3/5), `minimalista` es el que
menos se aparta de lo que el chatbot ya muestra hoy (tema claro default de Streamlit) — eso
importa porque el MVP no necesita una identidad de marca fuerte, necesita leerse con confianza sin
competir con el gráfico ni con la explicación. `empresarial` se descarta como base porque su
fortaleza (formalidad institucional) es justamente la debilidad frente al productor rural, que
espera "un técnico de confianza", no un panel administrativo; `elegante` se descarta porque su
identidad tipográfica real depende de cargar una fuente web (costo de red, fuera de lo deseable
para un público que puede navegar con conexión limitada), y su whitespace "de fábrica" no encaja
con un hilo de chat denso sin ajustarlo a mano. No se toman tokens sueltos de otros estilos: los
puntos débiles reales de `minimalista` (paleta de gráfico, foco, contraste de avisos) ya los
resuelve el propio estilo con sus RECs `02`/`03`/`07`, sin necesidad de mezclar — mantener un solo
estilo base es también la opción más simple de mantener (sin abstracciones prematuras).

## Tipo de página de referencia

Se **confirma** `app-interactiva` como `tipo_referencia` (ya así en el frontmatter de
`docs/diseno/tipos-pagina.md`): es el único de los 7 tipos del catálogo cuyo rasgo definitorio
—"responde a acciones del usuario en tiempo real, sin recarga"— coincide con el mecanismo real de
Streamlit (rerun completo del script en cada interacción). No se toma su auth, sus formularios
multi-campo ni sus mutaciones persistentes, que no aplican a este chatbot.

De las 8 `REC-tipo-*`, entran a la lista final únicamente las que no requieren estructura nueva:
`REC-tipo-05` (gráfico responsive al viewport, vía `G-11`) y `REC-tipo-08` (`page_icon` del
dominio, cambio de una sola línea sin dependencias ni riesgo). El resto —sidebar de contexto
(`REC-tipo-01`), badge de estado (`REC-tipo-03`), cards/estado vacío enriquecido para los ejemplos
(`REC-tipo-02`/`06`, grupo `G-12`) y jerarquía título/caption (`REC-tipo-04`, grupo `G-10`)— queda
en `## Descartado` por el criterio de "MVP sin sobre-ingeniería": son mejoras reales pero agregan
estructura (sidebar, cards persistentes) que el single-column chat actual no necesita para esta
entrega.

## Lista final de cambios

### CAMBIO-01 — Crear `.streamlit/config.toml` con el tema minimalista
- **Objetivo:** adoptar un tema claro propio (base `minimalista`) vía las 6 claves de `[theme]`
  habilitadas por HANK-ADR-021, reemplazando el rojo de marca default de Streamlit (`#FF4B4B`, sin
  relación con el dominio forrajero/ganadero) por la paleta casi monocroma elegida.
- **Archivos:** `.streamlit/config.toml`
- **Criterios de aceptación:** `grep -c "^\[theme\]" .streamlit/config.toml` = 1;
  `grep -c "^primaryColor" .streamlit/config.toml` = 1; los 6 valores coinciden con el bloque
  `toml` del Anexo de este documento; `.venv/bin/pytest -q` sigue en verde (el archivo no afecta
  lógica de negocio).
- **Prioridad:** P1
- **Dependencias:** Ninguna
- **Origen:** REC-minimalista-01 (grupo G-07: REC-tecnologico-01, REC-empresarial-01,
  REC-empresarial-02, REC-editorial-01, REC-editorial-02, REC-elegante-01, REC-creativo-01,
  REC-brutalista-01)
- **Esfuerzo:** S

### CAMBIO-02 — Crear `src/chatbot/ui_theme.py` con las 56 variables del contrato e inyectarlo desde `app.py`
- **Objetivo:** declarar las 56 custom properties del contrato de Sue (`knowledge/estilos/
  README.md`) como bloque `:root` único, con los valores del estilo `minimalista`, e inyectar ese
  bloque CSS una sola vez desde `app.py` vía `st.markdown(..., unsafe_allow_html=True)`. Deja la
  superficie lista para las reglas acotadas de los cambios siguientes, sin agregarlas todavía.
- **Archivos:** `src/chatbot/ui_theme.py`, `app.py`
- **Criterios de aceptación:** `grep -c "^  --" src/chatbot/ui_theme.py` = 56;
  `grep -c "unsafe_allow_html=True" app.py` ≥ 1; `python -m compileall src` sin errores;
  `.venv/bin/pytest -q` sigue en verde.
- **Prioridad:** P1
- **Dependencias:** CAMBIO-01
- **Origen:** REC-minimalista-01 (infraestructura requerida por HANK-ADR-021 para cualquier token
  fuera de las 6 claves de `[theme]`)
- **Esfuerzo:** S

### CAMBIO-03 — Paleta de gráficos accesible en `charts.py` (reemplazar `tab10`)
- **Objetivo:** fijar en las funciones de graficado un ciclo de color propio verificado a ≥3:1
  contra fondo blanco, evitando los 4 colores de `tab10` que hoy fallan ese mínimo (naranja, rosa,
  oliva, cian), y alinear `figure.facecolor`/`axes.facecolor` a blanco explícito.
- **Archivos:** `src/chatbot/charts.py`, `tests/test_charts.py`
- **Criterios de aceptación:** `grep -c "prop_cycle\|set_prop_cycle" src/chatbot/charts.py` ≥ 1;
  ninguna de las tools cambia su firma, validaciones ni `summary` (diff de `charts.py` no toca
  esas líneas); `.venv/bin/pytest -q tests/test_charts.py` en verde.
- **Prioridad:** P1
- **Dependencias:** Ninguna
- **Origen:** REC-minimalista-02 (grupo G-01: REC-tecnologico-02, REC-empresarial-09,
  REC-editorial-07, REC-elegante-05, REC-creativo-02)
- **Esfuerzo:** M

### CAMBIO-04 — Anillo de foco visible en el input del chat
- **Objetivo:** agregar una regla CSS para `[data-testid="stChatInputTextArea"]:focus-visible`
  con un anillo de `2px` en el tono primario del tema y una transición breve, reemplazando la
  dependencia total del foco default del navegador.
- **Archivos:** `src/chatbot/ui_theme.py`
- **Criterios de aceptación:** `grep -c "stChatInputTextArea" src/chatbot/ui_theme.py` ≥ 1;
  `grep -c "focus-visible" src/chatbot/ui_theme.py` ≥ 1; `.venv/bin/pytest -q` sigue en verde.
- **Prioridad:** P2
- **Dependencias:** CAMBIO-02
- **Origen:** REC-minimalista-03 (grupo G-02: REC-tecnologico-05, REC-empresarial-06,
  REC-editorial-06, REC-creativo-07, REC-brutalista-03)
- **Esfuerzo:** S

### CAMBIO-05 — Diferenciación visual entre turnos del historial de chat
- **Objetivo:** aumentar el margen vertical de `[data-testid="stChatMessage"]` para separar cada
  turno del historial con espacio, en vez de depender solo del avatar default de
  `st.chat_message`.
- **Archivos:** `src/chatbot/ui_theme.py`
- **Criterios de aceptación:** `grep -c "stChatMessage" src/chatbot/ui_theme.py` ≥ 1;
  `.venv/bin/pytest -q` sigue en verde.
- **Prioridad:** P2
- **Dependencias:** CAMBIO-02
- **Origen:** REC-minimalista-04 (grupo G-03: REC-empresarial-07, REC-elegante-08, REC-tipo-07,
  REC-tecnologico-07, REC-brutalista-02, REC-creativo-06)
- **Esfuerzo:** S

### CAMBIO-06 — Colores de aviso/error alineados a AA en `stAlert`
- **Objetivo:** sobrescribir el color de texto/fondo de `stAlert` para `st.warning`/`st.error`
  con tonos que cumplan AA (≥4.5:1), corrigiendo el ratio insuficiente del aviso actual
  (`#E2660C`/`#FFF6E9`, 3.19:1).
- **Archivos:** `src/chatbot/ui_theme.py`
- **Criterios de aceptación:** `grep -c "stAlert" src/chatbot/ui_theme.py` ≥ 1; el par de colores
  usado cumple ≥4.5:1 (verificar con la misma fórmula de luminancia relativa WCAG de
  `00-estado-actual.md`); `.venv/bin/pytest -q` sigue en verde.
- **Prioridad:** P1
- **Dependencias:** CAMBIO-02
- **Origen:** REC-minimalista-07 (grupo G-04: REC-tecnologico-03, REC-empresarial-03,
  REC-editorial-03, REC-elegante-04, REC-creativo-08, REC-brutalista-07)
- **Esfuerzo:** M

### CAMBIO-07 — Jerarquía tipográfica del título del gráfico
- **Objetivo:** en las funciones de `charts.py`, formatear el título generado por f-string (hoy
  produce literalmente "sum de X por Y") con capitalización legible y darle mayor tamaño/peso que
  las etiquetas de los ejes (`ax.set_title` vs `ax.set_xlabel`/`ax.set_ylabel`).
- **Archivos:** `src/chatbot/charts.py`, `tests/test_charts.py`
- **Criterios de aceptación:** `grep -c "fontsize\|fontweight" src/chatbot/charts.py` ≥ 1; el
  `summary` y las firmas de las tools no cambian; `.venv/bin/pytest -q tests/test_charts.py` en
  verde.
- **Prioridad:** P2
- **Dependencias:** CAMBIO-03
- **Origen:** REC-minimalista-08 (grupo G-05: REC-elegante-07, REC-creativo-04,
  REC-brutalista-06)
- **Esfuerzo:** S

### CAMBIO-08 — Gráfico responsive (`use_container_width`) y `page_icon` del dominio
- **Objetivo:** que `st.image` use `use_container_width=True` para que el gráfico responda al
  ancho real del contenedor centrado (se lea igual de bien en notebook y en celular), y definir un
  `page_icon` relacionado al dominio forrajero/ganadero en `st.set_page_config` en vez del ícono
  genérico de Streamlit.
- **Archivos:** `app.py`
- **Criterios de aceptación:** `grep -c "use_container_width" app.py` ≥ 1;
  `grep -c "page_icon" app.py` = 1; `.venv/bin/pytest -q` sigue en verde.
- **Prioridad:** P2
- **Dependencias:** Ninguna
- **Origen:** REC-tipo-05 (grupo G-11: REC-empresarial-08), REC-tipo-08
- **Esfuerzo:** S

### CAMBIO-09 — Tipografía monoespaciada acotada al caption del dataset
- **Objetivo:** aplicar `--font-mono` únicamente al `st.caption` del dataset (metadatos tipo
  "archivo — filas, columnas"), sin extenderlo al cuerpo del chat ni a la explicación, para no
  arriesgar la lectura de "técnico de confianza" con un registro de consola.
- **Archivos:** `src/chatbot/ui_theme.py`
- **Criterios de aceptación:** `grep -c "stCaptionContainer" src/chatbot/ui_theme.py` ≥ 1;
  ninguna regla de `font-family` monoespaciada se aplica a `stMarkdownContainer` ni a
  `stChatMessage` (verificar con `grep` que el selector de la regla monoespaciada es
  exclusivamente `stCaptionContainer`); `.venv/bin/pytest -q` sigue en verde.
- **Prioridad:** P3
- **Dependencias:** CAMBIO-02
- **Origen:** REC-tecnologico-04 (grupo G-13: REC-brutalista-05)
- **Esfuerzo:** S

## Descartado

- `REC-minimalista-05`, `REC-minimalista-06`, `REC-tecnologico-08` (grupo G-08) — borde sutil y
  radios del expander: cambio puramente cosmético de bajo impacto en todos los ejes, no
  justifica una tarea propia en el MVP.
- `REC-tecnologico-06` — restringir `--color-text-muted` a texto grande: relevante solo si se
  adoptara un fondo oscuro, que no es el estilo elegido.
- `REC-tecnologico-09` — densidad de padding del contenedor: impacto bajo/medio, redundante con el
  `layout="centered"` ya en uso.
- `REC-tecnologico-10`, `REC-elegante-02`, `REC-elegante-03`, `REC-creativo-09` (grupo G-09) — no
  cargar fuentes web externas: ya es el comportamiento de facto sin ningún cambio (el fallback de
  sistema se usa automáticamente si no se declara `@import`); no amerita una tarea.
- `REC-editorial-04` — serif de cuerpo para el chat: depende de la identidad `editorial`, no del
  estilo `minimalista` elegido.
- `REC-editorial-05` — serif display solo en el título: ídem, específico de `editorial`.
- `REC-editorial-08`, `REC-elegante-06`, `REC-creativo-05` (grupo G-06) — fondo del gráfico
  alineado al tema: no aplica con un tema claro que ya coincide con el fondo blanco default de
  matplotlib (sin el contraste de fondo oscuro que sí lo justificaba en `tecnologico`).
- `REC-editorial-09` — padding vertical generoso: impacto bajo, redundante con `layout="centered"`.
- `REC-editorial-10` — caption en tono muted editorial: específico de la paleta `editorial`, no
  del estilo base elegido.
- `REC-elegante-09` — contenedor tipo "card" para el gráfico: mejora cosmética de impacto
  medio/bajo, se posterga para no multiplicar reglas CSS sobre `stImage` en esta primera ronda.
- `REC-creativo-03` — resaltar en ámbar el elemento más relevante del gráfico: específico de la
  paleta `creativo`, que no es el estilo elegido; además requeriría lógica adicional en `charts.py`
  para detectar "el elemento más relevante", fuera del alcance de un cambio de estilo simple.
- `REC-brutalista-04` — bordes negros en las barras del gráfico: específico de la identidad
  `brutalista`, no del estilo elegido.
- `REC-empresarial-04`, `REC-empresarial-05`, `REC-tipo-04` (grupo G-10) — jerarquía
  título/caption reforzada: el chatbot ya tiene un único H1 claro (`st.title`); ganancia marginal,
  se posterga.
- `REC-elegante-10`, `REC-tipo-02`, `REC-tipo-06` (grupo G-12) — mantener/enriquecer los ejemplos
  más allá de la primera pregunta: mejora real de UX pero agrega estructura nueva a `app.py`
  (cards persistentes, estado vacío enriquecido) que no es necesaria para esta entrega del MVP;
  capturar como mejora futura si se prioriza.
- `REC-tipo-01` — sidebar con ficha del dataset: `dashboard`/navegación persistente no es el
  modelo de esta vista de una sola tarea; además el informe de tipos de página ya señala el riesgo
  de que Streamlit colapse el sidebar detrás de un toggle en celular, escondiendo el contexto.
- `REC-tipo-03` — badge de estado junto al título: impacto bajo/medio, redundante con el
  `st.caption` ya existente; se posterga.

## Anexo: config.toml y bloque CSS propuestos

```toml
[theme]
base = "light"
primaryColor = "#111111"
backgroundColor = "#FFFFFF"
secondaryBackgroundColor = "#F7F7F7"
textColor = "#111111"
font = "sans-serif"
```

```css
/* Chatbot de datos — tokens (base: minimalista) — contrato knowledge/estilos/README.md de Sue */
  --color-primary: #111111;
  --color-primary-hover: #000000;
  --color-primary-contrast: #ffffff;
  --color-accent: #111111;
  --color-bg-page: #ffffff;
  --color-bg-surface: #ffffff;
  --color-bg-muted: #f7f7f7;
  --color-text: #111111;
  --color-text-secondary: #555555;
  --color-text-muted: #8a8a8a;
  --color-link: #111111;
  --color-border: #e6e6e6;
  --color-border-strong: #cccccc;
  --color-focus: #111111;
  --color-success: #1a7f37;
  --color-success-bg: #eef8f0;
  --color-warning: #9a6700;
  --color-warning-bg: #fff8e1;
  --color-error: #b42318;
  --color-error-bg: #fdecec;
  --font-body: "Inter", system-ui, -apple-system, "Segoe UI", sans-serif;
  --font-heading: "Inter", system-ui, -apple-system, "Segoe UI", sans-serif;
  --font-mono: ui-monospace, SFMono-Regular, Menlo, monospace;
  --font-size-sm: 0.875rem;
  --font-size-base: 16px;
  --font-size-lg: 1.125rem;
  --font-size-xl: 1.375rem;
  --font-size-2xl: 1.75rem;
  --font-size-3xl: 2.25rem;
  --line-height-base: 1.6;
  --line-height-heading: 1.2;
  --font-weight-normal: 400;
  --font-weight-semibold: 500;
  --font-weight-bold: 600;
  --space-1: 0.25rem;
  --space-2: 0.5rem;
  --space-3: 1rem;
  --space-4: 1.5rem;
  --space-5: 2rem;
  --space-6: 3rem;
  --space-7: 4rem;
  --space-8: 6rem;
  --max-width-content: 680px;
  --max-width-wide: 1120px;
  --sidebar-width: 240px;
  --navbar-height: 56px;
  --padding-x-page: 1.5rem;
  --padding-y-page: 3rem;
  --radius-sm: 2px;
  --radius-md: 4px;
  --radius-lg: 6px;
  --radius-pill: 999px;
  --border-width: 1px;
  --shadow-sm: none;
  --shadow-md: 0 1px 2px rgba(0, 0, 0, 0.04);
  --transition-fast: 150ms ease;
```

## Próximo paso

Main captura cada `CAMBIO-NN` de `## Lista final de cambios` como un ticket nuevo de este
proyecto (prefijo `HANK-TECH-107` en adelante), numerado con el próximo ID libre en
`02-System/tickets.json` **al momento de la captura** (no el número fijo `HANK-TECH-107` para los 9,
sino IDs consecutivos a partir de ahí), preservando `depends_on` según la columna
**Dependencias** de cada bloque (`CAMBIO-01`/`CAMBIO-02` primero, el resto depende de ellos donde
corresponda) y `writes` acotado a los archivos declarados en cada **Archivos**. Main también
registra la ADR de adopción del estilo `minimalista` como base visual del chatbot en
`02-System/decisions/` (contexto: este documento; opciones consideradas: la tabla de
`## Selección de estilo base`), antes de marcar como `ready` el primer ticket dependiente.
