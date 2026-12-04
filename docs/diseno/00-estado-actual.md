---
domain: tech
type: reference
proyecto: chatbot
fecha_relevamiento: 2026-09-12
streamlit_version: 1.63.0
---

# Chatbot de datos — estado visual actual

## Fuentes leídas

Chatbot (este repo, rutas relativas a la raíz):
- `app.py`
- `src/chatbot/charts.py`
- `pyproject.toml`
- `CLAUDE.md` (sección "Objetivo del proyecto")
- `docs/presentaciones/02-propuesta.md`
- `docs/flujo_producto.md`
- `02-System/decisions/HANK-ADR-003_streamlit_ui.md`
- `02-System/decisions/HANK-ADR-021_superficie_visual_streamlit.md`
- `.venv/lib/python3.11/site-packages/streamlit/config.py` (opciones `theme.*` y sus defaults documentados)
- `.venv/lib/python3.11/site-packages/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-theme-css-variables.md`
  (confirma `--st-primary-color: #ff4b4b` como ejemplo literal de serialización del tema)
- `.venv/lib/python3.11/site-packages/streamlit/static/static/js/*.js` (bundle minificado, para verificar
  qué `data-testid` existen realmente)
- Salida de `.venv/bin/python -c "import streamlit; print(streamlit.__version__)"` → `1.63.0`
- Salida de `.venv/bin/python -c "import matplotlib; ..."` (inspección de `plt.rcParams`)

KB de Sue (solo lectura, ruta absoluta,
`/Users/lreinoso/Asistente/04-Proyectos/sue_generadora_de_paginas_web/`):
- `knowledge/estilos/README.md`
- `knowledge/diseno-visual.md`

## Objetivos de la app

Del bloque normativo de este ticket (ver `02-System/tech-tickets/HANK-TECH-097_relevamiento_visual.md`):

- **Público:** productor ganadero no técnico que pregunta desde el navegador, y evaluador
  académico (TP Integrador de IA Agéntica, Maestría UBA) que presencia una demo evaluada.
- **Fin:** que la respuesta (gráfico + texto) se lea con confianza y sin fricción, en notebook
  y en celular.
- **Ejes de impacto** que usarán las recomendaciones de HANK-TECH-098..105: `productor` ·
  `evaluador` · `grafico` (legibilidad del PNG y de su explicación) · `chat` (legibilidad del
  hilo/historial), cada uno ∈ {alto, medio, bajo, ninguno}.

`docs/presentaciones/02-propuesta.md` describe el mismo objetivo con estas frases literales:

> "Le escribe en lenguaje natural —como si le preguntara a un **técnico de confianza**— y
> recibe una respuesta con un gráfico y una explicación en **palabras simples**."

> "El modelo nunca escribe ni ejecuta código sobre los datos directamente. Solo elige entre
> herramientas predefinidas con parámetros validados. Eso lo hace predecible y seguro."

Estos dos objetivos —confianza sin tecnicismos, y previsibilidad/seguridad— son el criterio
contra el que se van a juzgar las recomendaciones visuales de los tickets siguientes: una
mejora que agregue ruido visual o tecnicismo no sirve al primer objetivo, aunque sea
estéticamente atractiva; una mejora que dependa de reescribir la UI no sirve al segundo
(HANK-ADR-003, HANK-ADR-021).

## Stack y estructura de la UI

Streamlit **1.63.0**, `app.py` (94 líneas) ejecutado con `streamlit run app.py`.
`st.set_page_config(page_title="Chatbot de datos", layout="centered")` — sin `page_icon`.

Secuencia de widgets en orden de aparición (según `app.py`):

1. `st.title("Chatbot de datos")` — encabezado único (H1) de la página.
2. Carga cacheada del dataset (`@st.cache_data`); en error, `st.error` + `st.stop()`.
3. `st.caption(f"Dataset: {...} — {len(df)} filas, {len(df.columns)} columnas")` — único
   contexto visible sobre el dataset.
4. Inicialización de `st.session_state.history` (lista vacía si es la primera vez).
5. Render del historial: por cada interacción previa, `st.chat_message("user")` + `st.write`
   (la consulta), luego `st.chat_message("assistant")` + `st.image` (el PNG) + `st.write`
   (la explicación).
6. Si el historial está vacío: `st.expander("Ejemplos de preguntas que podés hacer",
   expanded=True)` con 4 ejemplos en `st.markdown`. Desaparece apenas hay una primera
   interacción (no se vuelve a mostrar).
7. `st.chat_input("Preguntá algo sobre los datos...")` — entrada de la consulta.
8. Al enviar: validación de vacío/longitud (`MAX_QUERY_LEN = 2000`) con `st.warning` si falla.
9. `st.chat_message("user")` + `st.write` con la consulta válida.
10. `st.chat_message("assistant")` con `st.spinner("Analizando...")` mientras se llama a
    `answer(query, df, schema)`.
11. En error: `st.error` con uno de tres mensajes según `ChartError` / `RuntimeError` /
    `Exception` genérica.
12. En éxito: `st.image(img_bytes)` + `st.write(text)`, se agrega al historial y se cierra la
    figura (`plt.close(fig)`).

El gráfico es una figura matplotlib generada en memoria (`io.BytesIO`, formato PNG) y también
persistida en disco (`config.OUTPUT_DIR / "ultimo_grafico.png"`).

**Qué no existe:** no hay `.streamlit/config.toml` (tema por defecto sin personalizar); no hay
CSS propio ni `st.markdown(..., unsafe_allow_html=True)`; no hay `st.sidebar`; no hay navbar
propia (solo el header mínimo que Streamlit agrega siempre); no hay `page_icon`/favicon
configurado (usa el genérico de Streamlit).

## Tokens de facto → contrato Sue

Tabla de las 56 variables del contrato de Sue (`knowledge/estilos/README.md`), en su mismo
orden. "Valor de facto" es lo que efectivamente ve el usuario hoy (tema claro por defecto de
Streamlit 1.63.0 + matplotlib default); "—" significa que Streamlit no expone esa variable
como opción de `theme.*` ni tiene un valor fijo inspeccionable fuera de runtime (JS).

| Token | Chatbot (de facto) | Dónde (tema Streamlit / selector / matplotlib) | Observación |
|---|---|---|---|
| `--color-primary` | `#FF4B4B` | `theme.primaryColor` | Confirmado como default literal en `ccv2-theme-css-variables.md` (`--st-primary-color: #ff4b4b`). Usado en botones, checkboxes, sliders, links activos; no aparece en `chat_message`/`chat_input`. |
| `--color-primary-hover` | — | `theme.primaryColor` (hover) | No definido / lo fija Streamlit: aplica una opacidad dinámica en `:hover`, sin un segundo hex de tema. |
| `--color-primary-contrast` | `#FFFFFF` | Texto sobre botones `primaryColor` | Texto blanco sobre fondo rojo en los pocos botones que usa la app (ninguno visible hoy: la app no usa `st.button`). |
| `--color-accent` | — | — | No definido / lo fija Streamlit: el tema base no distingue un acento secundario del `primaryColor`. |
| `--color-bg-page` | `#FFFFFF` | `theme.backgroundColor` | Fondo de toda la página (`stApp`). |
| `--color-bg-surface` | `#FFFFFF` | Widgets sin fondo propio | No definido / lo fija Streamlit: sin `.streamlit/config.toml`, inputs y contenedores no tienen una superficie distinta del fondo de página (no hay `showWidgetBorder` activado). |
| `--color-bg-muted` | `#F0F2F6` | `theme.secondaryBackgroundColor` | No se usa hoy en la UI del chatbot (sin sidebar, sin `st.code`); es el color de fondo que Streamlit reserva para eso. |
| `--color-text` | `#31333F` | `theme.textColor` | Texto de `st.write`, `st.caption`, `st.title`, etc. |
| `--color-text-secondary` | `#31333F` @ 60% opacidad | `theme.grayTextColor` (derivado de `textColor`) | No expuesto como opción directa; Streamlit lo deriva internamente para texto atenuado (ayuda, metadatos). |
| `--color-text-muted` | `#31333F` @ 60% opacidad | `theme.grayTextColor` | Mismo valor que `--color-text-secondary`: Streamlit no distingue "secundario" de "muted", usa un único tono atenuado. |
| `--color-link` | `#0054A3` | `theme.linkColor` (resuelve a `blueTextColor`) | No usado hoy en la UI del chatbot (no hay links en el chat). |
| `--color-border` | — | `theme.borderColor` | No definido / lo fija Streamlit: `config.py` declara la opción pero no documenta un hex de default. |
| `--color-border-strong` | — | `theme.dataframeBorderColor` (hereda `borderColor` si no se define) | No definido / lo fija Streamlit; no aplica hoy porque la app no muestra `st.dataframe`. |
| `--color-focus` | — | — | No definido / lo fija Streamlit (o el navegador): no hay una opción `theme.*` para el color de foco. |
| `--color-success` | `#158237` | `theme.greenTextColor` | No usado en la app (no hay `st.success`); default documentado en `config.py`. |
| `--color-success-bg` | `#E9F9EE` (aprox.) | `theme.greenBackgroundColor` | Flatten de `#21c354` al 10% de opacidad sobre `#FFFFFF` (fórmula de `config.py`); no usado hoy. |
| `--color-warning` | `#E2660C` | `theme.orangeTextColor` | Streamlit renderiza `st.warning` en naranja, no en amarillo, pese al ícono ⚠️. |
| `--color-warning-bg` | `#FFF6E9` (aprox.) | `theme.orangeBackgroundColor` | Flatten de `#ffa421` al 10% de opacidad sobre `#FFFFFF`. Usado por `st.warning` (validación de query vacía / muy larga). |
| `--color-error` | `#BD4043` | `theme.redTextColor` | Usado por `st.error` (errores de carga del dataset y de `ChartError`/`RuntimeError`). |
| `--color-error-bg` | `#FFEAEA` (aprox.) | `theme.redBackgroundColor` | Flatten de `#ff2b2b` al 10% de opacidad sobre `#FFFFFF`. |
| `--font-body` | sans-serif (Source Sans) | `theme.font` (default `"sans-serif"`) | Tipografía de todo el texto salvo código. |
| `--font-heading` | sans-serif (Source Sans) | `theme.headingFont` | "Si no se define, Streamlit usa `theme.font` para headings" (`config.py`). |
| `--font-mono` | monospace | `theme.codeFont` | No usado hoy (la app no llama a `st.code`). |
| `--font-size-sm` | — | — | No definido / lo fija Streamlit: no hay una opción de tema para tamaños intermedios (ej. `st.caption` usa un tamaño fijo interno, no configurable). |
| `--font-size-base` | `16px` | `theme.baseFontSize` (default) | "Si no se define, el tamaño de fuente es 16px" (`config.py`). |
| `--font-size-lg` | — | — | No definido / lo fija Streamlit. |
| `--font-size-xl` | — | `theme.headingFontSizes` (h5 = `1.25rem`) | No definido como token genérico; Streamlit fija tamaños por nivel de heading, no una escala reutilizable. |
| `--font-size-2xl` | — | `theme.headingFontSizes` (h2 = `2.25rem`) | Ídem: no hay token de escala, solo tamaños fijos por `<h2>`. |
| `--font-size-3xl` | — | `theme.headingFontSizes` (h1 = `2.75rem`) | El `st.title` de `app.py` (H1) usa este tamaño por default. |
| `--line-height-base` | — | — | No definido / lo fija Streamlit: sin opción de tema para line-height de cuerpo. |
| `--line-height-heading` | — | — | No definido / lo fija Streamlit. |
| `--font-weight-normal` | `400` | `theme.baseFontWeight` (default) | "Si no se define, el peso de fuente es 400" (`config.py`). |
| `--font-weight-semibold` | `600` | `theme.headingFontWeights` (h2–h6, default) | Default documentado para encabezados h2 a h6. |
| `--font-weight-bold` | `700` | `theme.headingFontWeights` (h1, default) | Default documentado para el h1 (`st.title`). |
| `--space-1` | — | — | No definido / lo fija Streamlit: no expone una escala de espaciado en `theme.*`. |
| `--space-2` | — | — | No definido / lo fija Streamlit. |
| `--space-3` | — | — | No definido / lo fija Streamlit. |
| `--space-4` | — | — | No definido / lo fija Streamlit. |
| `--space-5` | — | — | No definido / lo fija Streamlit. |
| `--space-6` | — | — | No definido / lo fija Streamlit. |
| `--space-7` | — | — | No definido / lo fija Streamlit. |
| `--space-8` | — | — | No definido / lo fija Streamlit: todo el padding/gap interno es fijo por componente, calculado en runtime (JS), no configurable vía tema. |
| `--max-width-content` | — | `layout="centered"` (`st.set_page_config`) | No definido / lo fija Streamlit: `layout="centered"` acota el ancho del contenedor central en runtime (JS), sin un valor fijo inspeccionable en el CSS estático ni en `theme.*`. |
| `--max-width-wide` | — | — | No aplica: `app.py` usa `layout="centered"`, no `"wide"`. |
| `--sidebar-width` | — | — | No aplica: la app no usa `st.sidebar`. |
| `--navbar-height` | — | — | No aplica: Streamlit no tiene una navbar propia, solo un header mínimo (menú superior). |
| `--padding-x-page` | — | — | No definido / lo fija Streamlit en runtime, sin opción de tema. |
| `--padding-y-page` | — | — | No definido / lo fija Streamlit en runtime, sin opción de tema. |
| `--radius-sm` | — | `theme.baseRadius` (admite `"small"`) | No definido / lo fija Streamlit: `config.py` no documenta un valor px para la opción `"small"`. |
| `--radius-md` | — | `theme.baseRadius` (default) | No definido / lo fija Streamlit: sin `.streamlit/config.toml`, `config.py` no documenta el default numérico de `baseRadius`. |
| `--radius-lg` | — | `theme.baseRadius` (admite `"large"`) | No definido / lo fija Streamlit. |
| `--radius-pill` | — | `theme.baseRadius` (admite `"full"`) | No definido / lo fija Streamlit; no se observan elementos tipo "pill" en la UI actual del chatbot. |
| `--border-width` | — | — | No definido / lo fija Streamlit, sin opción de tema. |
| `--shadow-sm` | — | — | No definido / lo fija Streamlit: el tema no expone sombras. |
| `--shadow-md` | — | — | No definido / lo fija Streamlit. |
| `--transition-fast` | — | — | No definido / lo fija Streamlit, sin opción de tema para duración de transiciones. |

## Inventario de componentes

`data-testid` verificados contra el bundle instalado
(`.venv/lib/python3.11/site-packages/streamlit/static/static/js/`, Streamlit 1.63.0) con:

```
grep -rhoa '`st[A-Z][A-Za-z]*`' .venv/lib/python*/site-packages/streamlit/static/static/js/ | sort -u
```

(nota: en Streamlit 1.63.0 el bundle minificado declara estos identificadores como *template
literals* entre comillas invertidas (`` `stChatMessage` ``), no entre comillas dobles; el
patrón con comillas dobles no encuentra ninguna coincidencia aunque el token exista — ver
`## Restricciones para cualquier cambio`).

| Componente | Widget / archivo | Selector estable (data-testid) | Valores de facto | Accesibilidad |
|---|---|---|---|---|
| Título + caption del dataset | `st.title` / `st.caption` (`app.py` líneas 14, 34) | `data-testid="stHeading"` (título) · `data-testid="stCaptionContainer"` (caption) | H1 único de la vista, `2.75rem`/`700` default; caption en `--color-text-secondary` de facto (`#31333F` @ 60%) | Un solo `<h1>` por vista (cumple la regla de jerarquía de Sue); sin `page_icon` asociado. |
| Expander de ejemplos | `st.expander` (`app.py` línea 49) | `data-testid="stExpander"` | Visible solo si `st.session_state.history` está vacío; contenido en `st.markdown` | Desaparece tras la primera pregunta sin alternativa posterior para volver a verlo (ver Deuda visual). |
| Mensaje de usuario | `st.chat_message("user")` (`app.py` líneas 40, 65) | `data-testid="stChatMessage"` (contenedor) · `data-testid="stChatMessageAvatarUser"` (avatar) | Avatar default de Streamlit (sin `avatar=` custom); fondo `--color-bg-page` | Sin distinción visual adicional entre turnos más allá del avatar. |
| Mensaje del asistente | `st.chat_message("assistant")` (`app.py` líneas 42, 67) | `data-testid="stChatMessage"` (contenedor) · `data-testid="stChatMessageAvatarAssistant"` (avatar) | Igual que el de usuario, avatar default | Ídem. |
| Gráfico (PNG matplotlib) | `st.image` (`app.py` líneas 43, 87) sobre figura de `src/chatbot/charts.py` | `data-testid="stImage"` | Paleta `tab10` (color cycle default de matplotlib); título por f-string sin formato (ej. `"sum de X por Y"`); ejes con `set_xlabel`/`set_ylabel`; sin grilla (`axes.grid=False` default); `figsize=(8,5)` (barras/líneas/dispersión/histograma) o `(7,7)` (torta); `dpi=100`; fondo blanco (`figure.facecolor`/`axes.facecolor`); fuente DejaVu Sans | Sin `alt` text propio en el PNG (limitación de `st.image` con bytes en memoria); tamaño fijo no responde al viewport (ver Deuda visual). |
| Texto de la explicación | `st.write` (`app.py` líneas 44, 88) | `data-testid="stMarkdownContainer"` | Texto plano generado por el LLM, 2–4 frases, en `--color-text` (`#31333F`) | Sin jerarquía tipográfica propia (mismo tamaño/peso que el resto del cuerpo). |
| `st.chat_input` | `st.chat_input` (`app.py` línea 57) | `data-testid="stChatInput"` (contenedor) · `data-testid="stChatInputTextArea"` (textarea) | Placeholder "Preguntá algo sobre los datos..."; fijo al pie de la vista (comportamiento nativo de Streamlit) | Placeholder como única pista de uso; sin `aria-label` adicional definido por la app. |
| Spinner "Analizando..." | `st.spinner("Analizando...")` (`app.py` línea 68) | `data-testid="stSpinner"` | Texto + ícono de carga default de Streamlit | Único estado de carga diseñado; no hay estado "vacío" ni "sin resultados" distinto del error genérico. |
| Avisos (`st.warning` / `st.error`) | `app.py` líneas 27, 31, 61, 63, 73, 76, 79 | `data-testid="stAlert"` | `st.warning` → texto `#E2660C` sobre fondo `#FFF6E9` (aprox., naranja); `st.error` → texto `#BD4043` sobre fondo `#FFEAEA` (aprox., rojo) | Los mensajes de error no distinguen tipos de fallo más allá del texto (icono + color, no dependen solo del color: cumple la regla "nunca comunicar un estado solo con color" de `diseno-visual.md`). |
| Contenedor y ancho de página | `st.set_page_config(layout="centered")` (`app.py` línea 13) | `data-testid="stMainBlockContainer"` | Ancho acotado al centro de la pantalla (valor exacto no inspeccionable de forma estática, ver tabla de tokens); sin `page_icon` | Sin `sidebar`, sin navbar propia. |
| Fondo y superficie secundaria | Tema por defecto (sin `.streamlit/config.toml`) | `data-testid="stApp"` (raíz) | `--color-bg-page` `#FFFFFF`; `--color-bg-muted` `#F0F2F6` no se usa hoy en ningún componente visible (sin sidebar, sin `st.code`) | — |

## Contraste actual

Ratios calculados con la fórmula de luminancia relativa WCAG
(`L = 0.2126·R + 0.7152·G + 0.0722·B` con canales linealizados,
`ratio = (L1 + 0.05) / (L2 + 0.05)`), sobre los valores de facto de la tabla de tokens:

| Par | Ratio | ¿Cumple AA texto normal (≥4.5:1)? | ¿Cumple AA texto grande / UI (≥3:1)? |
|---|---|---|---|
| `#31333F` (texto) / `#FFFFFF` (bg página) | **12.53:1** | Sí | Sí |
| `#31333F` (texto) / `#F0F2F6` (bg muted) | **11.18:1** | Sí | Sí |
| `#FF4B4B` (primary) / `#FFFFFF` (bg página) | **3.30:1** | **No** | Sí |
| `#BD4043` (texto de `st.error`) / `#FFEAEA` (fondo de `st.error`, flatten) | **4.58:1** | Sí (por muy poco margen) | Sí |
| `#E2660C` (texto de `st.warning`) / `#FFF6E9` (fondo de `st.warning`, flatten) | **3.19:1** | **No** | Sí |

Paleta `tab10` de matplotlib sobre fondo blanco (usada en todos los gráficos de barras, líneas,
dispersión e histograma; el texto de títulos/ejes usa negro por default de matplotlib, con
contraste ≈21:1, no se repite en esta tabla):

| Color `tab10` | Ratio vs `#FFFFFF` | ¿Cumple 3:1 (objeto gráfico / UI)? |
|---|---|---|
| `#1f77b4` (azul) | 4.82:1 | Sí |
| `#ff7f0e` (naranja) | 2.53:1 | **No** |
| `#2ca02c` (verde) | 3.40:1 | Sí (justo) |
| `#d62728` (rojo) | 5.02:1 | Sí |
| `#9467bd` (violeta) | 4.26:1 | Sí |
| `#8c564b` (marrón) | 5.92:1 | Sí |
| `#e377c2` (rosa) | 2.73:1 | **No** |
| `#7f7f7f` (gris) | 4.00:1 | Sí |
| `#bcbd22` (oliva) | 2.01:1 | **No** |
| `#17becf` (cian) | 2.26:1 | **No** |

Conclusión: el par `primaryColor`/fondo (`#FF4B4B`/`#FFFFFF`) y el aviso de `st.warning`
(`#E2660C`/`#FFF6E9`) no cumplen AA como texto normal (esperado, ver tarea 2 del ticket); el
`st.error` cumple por muy poco margen (4.58 vs 4.5 mínimo); 4 de los 10 colores de la paleta
`tab10` no llegan al mínimo de 3:1 para elementos gráficos no textuales (barras finas, marcadores
de dispersión, líneas) contra fondo blanco.

## Deuda visual

- Sin tema ni identidad propia: la app usa el tema claro genérico de Streamlit tal cual viene
  instalado, sin relación visual con el dominio forrajero/ganadero.
- `primaryColor` es el rojo por defecto de Streamlit (`#FF4B4B`), sin relación con el dominio
  ni con ningún significado semántico (no es ni alerta ni marca).
- Sin `page_icon`: la pestaña del navegador usa el ícono genérico de Streamlit.
- El `st.caption` del dataset es el único contexto que recibe el usuario sobre qué datos está
  consultando (sin más metadatos, ni fecha de actualización, ni fuente).
- El expander de ejemplos desaparece apenas se hace la primera pregunta y no hay forma de
  volver a verlo durante la sesión.
- El gráfico usa la paleta default de matplotlib y un título generado por f-string sin
  formato (ej. `"{agg} de {y} por {x}"` produce literalmente "sum de X por Y", sin
  capitalizar ni traducir la agregación).
- El `figsize` es fijo (`(8,5)` o `(7,7)` en pulgadas, `dpi=100`) y no respeta el ancho real
  del contenedor cuando se ve en un celular (el PNG se genera con proporciones fijas
  independientes del viewport).
- Sin `:focus-visible` propio: los elementos interactivos dependen enteramente del estilo de
  foco default del navegador/Streamlit, sin un anillo de foco definido por la app.
- Sin un estado vacío diseñado más allá del expander de ejemplos (no hay una pantalla de
  bienvenida ni guía adicional una vez que el historial tiene al menos una interacción).
- El historial de chat no tiene separación visual entre turnos más allá del avatar default de
  `st.chat_message` (sin fondo alterno, sin separador, sin marca de tiempo).

## Restricciones para cualquier cambio

Superficie de cambio permitida (**HANK-ADR-021**, normativa para HANK-TECH-098..107):

1. `.streamlit/config.toml` — sección `[theme]` (`base`, `primaryColor`, `backgroundColor`,
   `secondaryBackgroundColor`, `textColor`, `font`).
2. Un único bloque CSS inyectado desde `src/chatbot/ui_theme.py`: declara las 56 variables del
   contrato de Sue como custom properties en `:root` y aplica reglas acotadas sobre selectores
   estables (`data-testid`). Cada selector usado se documenta con la versión de Streamlit
   contra la que se verificó (**1.63.0**, ver el comando de verificación de la sección
   "Inventario de componentes").
3. Layout y widgets de `app.py` (layout, título, caption, expander de ejemplos, orden y
   agrupación de elementos, sidebar si aplica).
4. Parámetros visuales de matplotlib en `src/chatbot/charts.py` (paleta, `figsize`, grilla,
   fuente, tamaño de títulos/ejes) — sin cambiar las firmas de las tools, sus validaciones ni
   el `summary` que devuelven.

Prohibido: dependencias nuevas en `pyproject.toml`; reescribir la UI fuera de Streamlit; tocar
`src/chatbot/agent.py`, `llm.py`, `data.py`; romper la suite de tests.

Comandos de verificación:
- `TEST_CMD=.venv/bin/pytest -q`
- `BUILD_CMD=python -m compileall src`

Nota sobre `data-testid`: el JS de Streamlit está minificado y declara estos identificadores
como *template literals* entre comillas invertidas (por ejemplo `` `stChatMessage` ``), no
entre comillas dobles; un patrón de búsqueda con comillas dobles (`"stXxx"`) no encuentra
ninguna coincidencia aunque el token exista realmente (falso negativo del patrón, no ausencia
del token). Los selectores citados en este documento se verificaron con
`grep -rhoa '`st[A-Z][A-Za-z]*`' .venv/lib/python*/site-packages/streamlit/static/static/js/`
sobre el paquete **Streamlit 1.63.0** instalado en este proyecto; cualquier selector nuevo
debe volver a verificarse del mismo modo si se actualiza la versión de Streamlit.
