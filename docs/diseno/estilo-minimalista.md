---
domain: tech
type: reference
proyecto: chatbot
estilo: minimalista
---

# Comparación: estilo minimalista vs Chatbot de datos

## Resumen

El tema claro por defecto de Streamlit ya es sobrio y monocromo-ish (fondo blanco, texto gris
oscuro casi negro, sin sombras pronunciadas), así que "adoptar minimalista" en el chatbot no es
un cambio de identidad sino un ajuste fino: neutralizar el rojo de marca (`#FF4B4B`, sin relación
con el dominio forrajero) por un primario casi negro, y sumar los recursos que minimalista usa en
lugar del color — más aire entre bloques, jerarquía por tamaño/peso y un foco visible reforzado.
El contrato de 56 tokens de Sue choca con una limitación real de Streamlit: `[theme]` en
`.streamlit/config.toml` solo expone, por decisión de **HANK-ADR-021**, seis claves (`base`,
`primaryColor`, `backgroundColor`, `secondaryBackgroundColor`, `textColor`, `font`); todo lo
demás —escala de espaciado, radios, line-height, colores semánticos, foco— no tiene equivalente
nativo y solo es alcanzable, si vale la pena, vía el bloque CSS inyectado de
`src/chatbot/ui_theme.py`. El valor más concreto para el productor y para la lectura del
gráfico está en tres frentes: una paleta de gráficos coherente (en vez del `tab10` default de
matplotlib, que hoy falla el contraste mínimo en 4 de sus 10 colores), un anillo de foco visible
en el input del chat, y más espaciado vertical entre turnos del historial.

## Tokens: Chatbot hoy vs estilo minimalista

| Token | Chatbot (de facto) | minimalista | Delta | Comentario |
|---|---|---|---|---|
| `--color-primary` | `#FF4B4B` | `#111111` | distinto | Vía `config.toml` (`theme.primaryColor`, una de las 6 claves permitidas por HANK-ADR-021). |
| `--color-primary-hover` | — (opacidad dinámica de Streamlit, sin segundo hex) | `#000000` | no definido | No aplicable: Streamlit no expone un segundo color de hover, aplica opacidad en runtime. |
| `--color-primary-contrast` | `#FFFFFF` | `#ffffff` | igual | No aplicable como clave propia: Streamlit deriva el texto de botón automáticamente del `primaryColor`. |
| `--color-accent` | — (no distingue acento de primario) | `#111111` (= primario) | no definido | No aplicable en Streamlit nativo; minimalista tampoco lo necesita (accent = primary por diseño monocromo). |
| `--color-bg-page` | `#FFFFFF` | `#ffffff` | igual | Vía `config.toml` (`theme.backgroundColor`); ya coincide, sin cambio necesario. |
| `--color-bg-surface` | `#FFFFFF` (= bg-page, sin superficie propia) | `#ffffff` | igual | No aplicable como clave separada en Streamlit; coincide de facto sin cambio. |
| `--color-bg-muted` | `#F0F2F6` (no usado hoy en la UI) | `#f7f7f7` | distinto | Vía `config.toml` (`theme.secondaryBackgroundColor`, una de las 6 claves). |
| `--color-text` | `#31333F` | `#111111` | distinto | Vía `config.toml` (`theme.textColor`, una de las 6 claves). |
| `--color-text-secondary` | `#31333F` @ 60% (derivado, no configurable) | `#555555` | distinto | No aplicable vía `config.toml` (fuera de las 6 claves de HANK-ADR-021); solo ajustable con CSS inyectado sobre `stCaptionContainer`. |
| `--color-text-muted` | `#31333F` @ 60% (mismo valor que secondary) | `#8a8a8a` | distinto | No aplicable vía `config.toml`; Streamlit no distingue "muted" de "secondary", requeriría CSS inyectado puntual. |
| `--color-link` | `#0054A3` (no usado, sin links en la UI) | `#111111` (subrayado, no color) | distinto | `theme.linkColor` queda fuera de las 6 claves de HANK-ADR-021; no aplicable vía tema, y hoy no hay links que ajustar. |
| `--color-border` | — (sin default documentado) | `#e6e6e6` | no definido | `theme.borderColor` fuera del subconjunto de HANK-ADR-021; solo vía CSS inyectado si se quiere un borde sutil. |
| `--color-border-strong` | — (hereda `borderColor`, no usado) | `#cccccc` | no definido | Fuera del subconjunto de HANK-ADR-021; no aplica hoy (la app no usa `st.dataframe`). |
| `--color-focus` | — (foco default del navegador/Streamlit) | `#111111` | no definido | No existe como opción de tema; solo vía CSS inyectado sobre `:focus-visible` de `stChatInputTextArea` (selector verificado en 1.63.0, riesgo de cambio entre versiones). |
| `--color-success` | `#158237` (no usado, sin `st.success`) | `#1a7f37` | distinto | `theme.greenTextColor` fuera del subconjunto de HANK-ADR-021; CSS inyectado sobre `stAlert` si se usara. |
| `--color-success-bg` | `#E9F9EE` aprox. (no usado) | `#eef8f0` | distinto | Ídem: fuera del subconjunto de `config.toml`; no usado hoy. |
| `--color-warning` | `#E2660C` (usado por `st.warning`, no cumple AA 4.5:1) | `#9a6700` | distinto | `theme.orangeTextColor` fuera del subconjunto de HANK-ADR-021; solo alcanzable vía CSS inyectado sobre `stAlert` — relevante porque corrige un problema de contraste real. |
| `--color-warning-bg` | `#FFF6E9` aprox. | `#fff8e1` | distinto | Ídem, vía CSS inyectado junto con el color de texto de warning. |
| `--color-error` | `#BD4043` (usado por `st.error`) | `#b42318` | distinto | `theme.redTextColor` fuera del subconjunto de HANK-ADR-021; CSS inyectado sobre `stAlert` si se busca igualar el tono. |
| `--color-error-bg` | `#FFEAEA` aprox. | `#fdecec` | distinto | Ídem. |
| `--font-body` | sans-serif (Source Sans, default) | `"Inter", system-ui, -apple-system, "Segoe UI", sans-serif` | distinto | Vía `config.toml` (`theme.font`, una de las 6 claves); cargar "Inter" real requeriría `@import`/`<link>` externo, fuera de lo que admite `tokens.css` y con costo de red — el fallback del sistema ya alcanza el espíritu sobrio. |
| `--font-heading` | sans-serif (hereda `font`, sin definir aparte) | mismo valor que `--font-body` | igual | `theme.headingFont` fuera del subconjunto de HANK-ADR-021; de facto ya hereda de `font`, igual que minimalista. |
| `--font-mono` | monospace (no usado, sin `st.code`) | `ui-monospace, SFMono-Regular, Menlo, monospace` | distinto | `theme.codeFont` fuera del subconjunto; no usado hoy en ningún componente visible. |
| `--font-size-sm` | — (sin escala intermedia) | `0.875rem` | no definido | No existe como opción de tema en Streamlit. |
| `--font-size-base` | `16px` (default) | `16px` | igual | `theme.baseFontSize` fuera del subconjunto de HANK-ADR-021, pero ya coincide de facto sin necesidad de cambio. |
| `--font-size-lg` | — | `1.125rem` | no definido | No existe como opción de tema en Streamlit. |
| `--font-size-xl` | — (headings fijos por nivel, h5=1.25rem) | `1.375rem` | no definido | No hay una escala reutilizable en Streamlit, solo tamaños fijos por `<h2>`–`<h6>`; no comparable 1:1. |
| `--font-size-2xl` | — (h2=2.25rem) | `1.75rem` | no definido | Ídem: sin escala genérica en Streamlit. |
| `--font-size-3xl` | — (h1=2.75rem, usado por `st.title`) | `2.25rem` | distinto | `theme.headingFontSizes` fuera del subconjunto de HANK-ADR-021; ajustable solo con CSS inyectado sobre `stHeading`, con riesgo de tocar el único H1 de la vista. |
| `--line-height-base` | — | `1.6` | no definido | No existe como opción de tema; solo vía CSS inyectado sobre `stMarkdownContainer` (afecta todo el cuerpo de texto de golpe). |
| `--line-height-heading` | — | `1.2` | no definido | No existe como opción de tema; CSS inyectado sobre `stHeading` si se quisiera ajustar. |
| `--font-weight-normal` | `400` (default) | `400` | igual | `theme.baseFontWeight` fuera del subconjunto de HANK-ADR-021, pero ya coincide de facto. |
| `--font-weight-semibold` | `600` (h2–h6 default) | `500` | distinto | `theme.headingFontWeights` fuera del subconjunto; solo vía CSS inyectado sobre `stHeading` si se quisiera aligerar. |
| `--font-weight-bold` | `700` (h1 default, usado por `st.title`) | `600` | distinto | Ídem: fuera del subconjunto de `config.toml`; CSS inyectado sobre `stHeading`. |
| `--space-1` | — (sin escala de espaciado) | `0.25rem` | no definido | No existe opción de tema; Streamlit calcula todo el padding/gap en runtime (JS). |
| `--space-2` | — | `0.5rem` | no definido | Ídem. |
| `--space-3` | — | `1rem` | no definido | Ídem. |
| `--space-4` | — | `1.5rem` | no definido | Ídem; ajustable parcialmente vía CSS inyectado en selectores puntuales (ej. `stChatMessage`), con riesgo de romper el layout interno. |
| `--space-5` | — | `2rem` | no definido | Ídem. |
| `--space-6` | — | `3rem` | no definido | Ídem. |
| `--space-7` | — | `4rem` | no definido | Ídem. |
| `--space-8` | — | `6rem` | no definido | Ídem; extremo alto de la escala, poco realista de imponer sobre el layout compacto de Streamlit sin romperlo. |
| `--max-width-content` | — (`layout="centered"`, sin px inspeccionable) | `680px` | no definido | Se aproxima vía `app.py` (`layout="centered"`, superficie 3 de HANK-ADR-021), ya en uso; el valor exacto en px solo sería ajustable con CSS inyectado sobre `stMainBlockContainer` (riesgo). |
| `--max-width-wide` | — (la app usa `centered`, no `wide`) | `1120px` | no aplica | No aplicable: `app.py` no usa `layout="wide"`. |
| `--sidebar-width` | — (sin `st.sidebar`) | `240px` | no aplica | No aplicable: la app no usa sidebar. |
| `--navbar-height` | — (sin navbar propia) | `56px` | no aplica | No aplicable: Streamlit no tiene una navbar propia configurable. |
| `--padding-x-page` | — | `1.5rem` | no definido | No existe opción de tema; solo vía CSS inyectado sobre `stMainBlockContainer` (riesgo). |
| `--padding-y-page` | — | `3rem` | no definido | Ídem. |
| `--radius-sm` | — (`baseRadius` admite `"small"`, sin px documentado) | `2px` | no definido | `theme.baseRadius` fuera del subconjunto de HANK-ADR-021; solo vía CSS inyectado sobre inputs/expander. |
| `--radius-md` | — (`baseRadius` default, sin px documentado) | `4px` | no definido | Ídem. |
| `--radius-lg` | — (`baseRadius` admite `"large"`) | `6px` | no definido | Ídem. |
| `--radius-pill` | — (sin elementos tipo pill hoy) | `999px` | no aplica | Fuera del subconjunto de HANK-ADR-021; no aplica hoy porque la UI no tiene badges/pills. |
| `--border-width` | — | `1px` | no definido | No existe opción de tema; fijo por CSS interno de Streamlit. |
| `--shadow-sm` | — (sin sombra pronunciada de facto) | `none` | igual | No existe opción de tema, pero de facto el chatbot ya no muestra sombras marcadas: coincide con el espíritu de minimalista sin necesidad de cambio. |
| `--shadow-md` | — (sin sombra visible de facto) | `0 1px 2px rgba(0,0,0,0.04)` (casi imperceptible) | igual | Ídem: no existe opción de tema, y de facto tampoco hay sombra perceptible hoy. |
| `--transition-fast` | — | `150ms ease` | no definido | No existe opción de tema; solo vía `transition` en CSS inyectado sobre selectores interactivos puntuales. |

## Diferencias por dimensión

### Tipografía

- minimalista usa una sola familia para heading y body (`"Inter"` con fallback `system-ui`); el
  chatbot ya cumple ese mismo principio de facto porque `headingFont` hereda de `font` sin
  definirse aparte — no hay nada que corregir, solo formalizarlo si se toca `theme.font`.
- minimalista define 3 niveles visibles (título/subtítulo/cuerpo, por tamaño y peso); el chatbot
  hoy solo tiene 2 en la práctica: el H1 (`st.title`) y un cuerpo uniforme (el `st.caption` del
  dataset y el texto de la explicación comparten prácticamente el mismo tratamiento tipográfico).
- Los line-height explícitos de minimalista (1.6 cuerpo / 1.2 heading) no tienen equivalente en
  el tema de Streamlit; quedan en el valor interno del framework, no documentado ni ajustable sin
  CSS inyectado.

### Color

- minimalista es monocromo (`--color-primary` = `--color-accent` = `--color-text` = `#111111`):
  adoptarlo en el chatbot equivale a neutralizar el rojo de marca actual (`#FF4B4B`, sin relación
  con el dominio forrajero/ganadero) por un tono casi negro, coherente con "confianza sin
  tecnicismos" del objetivo del producto.
- La regla de minimalista "los links se distinguen por subrayado, no por color" no tiene hoy
  ningún link visible en la UI del chatbot para aplicarla.
- Los colores semánticos de minimalista (warning/error, más apagados que los de Streamlit) quedan
  fuera de las 6 claves permitidas de `[theme]` por HANK-ADR-021: solo serían alcanzables vía el bloque
  CSS inyectado sobre `stAlert`.

### Contraste

- El texto de cuerpo del chatbot (`#31333F`/blanco, 12.53:1) ya supera ampliamente el 18.9:1 de
  minimalista (`#111111`/blanco); ambos cumplen AA con margen amplio, sin urgencia de cambio en
  este par.
- El punto débil real de contraste está en `st.warning` (`#E2660C`/`#FFF6E9`, 3.19:1, no cumple
  AA 4.5:1) y no se resuelve simplemente "adoptando minimalista" por la vía nativa de `config.toml`
  (fuera del subconjunto de 6 claves); requeriría CSS inyectado sobre `stAlert` con los tonos de
  minimalista (`#9a6700`/`#fff8e1`), que además reduce la severidad visual del aviso.
- La paleta `tab10` de matplotlib (4 de 10 colores por debajo de 3:1 contra fondo blanco) tampoco
  la resuelve el estilo minimalista en sí — es monocromo y no define una paleta categórica para
  gráficos de barras/líneas/dispersión; ver `REC-minimalista-02`.

### Espaciado

- La escala de minimalista (`--space-1` 0.25rem a `--space-8` 6rem, con `--padding-y-page: 3rem`
  mayor que `--padding-x-page: 1.5rem`) es notablemente más generosa que cualquier espaciado por
  defecto de Streamlit, que no expone ninguna escala configurable vía tema.
- El recurso distintivo de minimalista —el aire como sustituto del color para dar énfasis— se
  traduciría, en el chatbot, en más separación vertical entre turnos del historial de chat y
  entre las secciones fijas de la vista (título, caption, expander, input), todo alcanzable solo
  vía CSS inyectado en selectores puntuales, nunca vía `config.toml`.

### Layout

- minimalista prioriza una columna de lectura angosta (`--max-width-content: 680px`); el chatbot
  ya usa `layout="centered"` en `app.py`, que persigue el mismo objetivo de foco en una sola
  columna, aunque sin exponer un valor en píxeles ajustable.
- Ninguno de los dos lados usa sidebar ni navbar propia hoy: el chatbot no llama a `st.sidebar`, y
  la ficha `app-interactiva` de Sue (la más cercana al chatbot) reserva `--sidebar-width` y
  `--navbar-height` para tipos de página que sí los necesitan (dashboard, tienda) — no aplica a
  una vista de una sola tarea centrada como esta.

### Componentes

- Título + caption del dataset: minimalista reforzaría la jerarquía título/caption por tamaño y
  peso (título grande y en negrita, caption pequeño en `--color-text-muted`), en vez de dejar
  ambos con un tratamiento tipográfico similar como hoy.
- Expander de ejemplos: minimalista lo trataría con radios pequeños y consistentes (`--radius-sm`/
  `--radius-md`) y un borde sutil (`--color-border`) en vez del contenedor default de Streamlit.
- Mensaje de usuario (`st.chat_message("user")`): sin cambio de fondo por color; minimalista
  separaría cada turno con más espacio vertical (`--space-4`/`--space-5`) en vez de un fondo
  alterno.
- Mensaje del asistente (`st.chat_message("assistant")`): mismo tratamiento que el de usuario;
  la separación entre ambos roles seguiría dependiendo solo del avatar, como recomienda
  minimalista (nunca comunicar un estado solo con color).
- Gráfico (PNG matplotlib: paleta, título, ejes, grilla, figsize): la paleta `tab10` actual no es
  monocroma ni está pensada para el estilo; con minimalista se vería con una paleta reducida y
  coherente (grises + un acento, o colores verificados a ≥3:1), título en mayor tamaño/peso que
  las etiquetas de los ejes (jerarquía por tamaño, no por color), sin grilla (ya es así hoy) y
  fondo blanco (ya es así hoy).
- Texto de la explicación: hoy comparte tamaño/peso con el resto del cuerpo; minimalista no
  cambia esto en sí (no define un tratamiento especial para "texto de respuesta"), pero se
  beneficiaría del mismo line-height de cuerpo (1.6) para lecturas más largas en celular.
- `st.chat_input`: minimalista le daría un radio pequeño y consistente y, sobre todo, un anillo de
  foco definido (`--color-focus`) en vez de depender del foco default del navegador.
- Spinner "Analizando...": sin cambios sustanciales; minimalista no define un tratamiento propio
  de loading más allá de los colores semánticos ya cubiertos.
- Avisos (`st.warning` / `st.error`): minimalista los trata con colores más apagados que los de
  Streamlit por defecto, siempre acompañados de ícono/texto (nunca solo color), consistente con
  como ya se comportan `st.warning`/`st.error` hoy.
- Contenedor y ancho de página (`layout="centered"`): ya alineado en espíritu con
  `--max-width-content`, sin necesitar más que lo que `app.py` ya hace.
- Fondo y superficie secundaria: minimalista usa `#f7f7f7` para `--color-bg-muted` (vs `#F0F2F6`
  de Streamlit); ninguno de los dos se usa hoy en ningún componente visible del chatbot (sin
  sidebar, sin `st.code`).

## Recomendaciones

### REC-minimalista-01 — Adoptar el tema monocromo vía `config.toml`
- **Qué cambiar:** crear `.streamlit/config.toml` con `[theme] base = "light"`, `primaryColor =
  "#111111"`, `backgroundColor = "#FFFFFF"`, `secondaryBackgroundColor = "#F7F7F7"`, `textColor =
  "#111111"`, `font = "sans-serif"`. Neutraliza el rojo de marca sin relación con el dominio por
  un tono casi negro, sin tocar CSS ni código.
- **Archivos:** `.streamlit/config.toml`
- **Esfuerzo:** S
- **Impacto:** productor=medio · evaluador=medio · grafico=ninguno · chat=bajo
- **Dimensión:** color
- **Riesgo:** bajo; el único costo es perder el rojo default de Streamlit, que hoy no comunica
  ningún significado propio del dominio.

### REC-minimalista-02 — Paleta de gráficos coherente en vez de `tab10`
- **Qué cambiar:** en `charts.py`, fijar un ciclo de color propio (`plt.rcParams["axes.prop_cycle"]`
  o `ax.set_prop_cycle`) con pocos tonos verificados a ≥3:1 contra fondo blanco (evitando los 4
  colores de `tab10` que hoy fallan ese mínimo: naranja, rosa, oliva, cian), y alinear
  `figure.facecolor`/`axes.facecolor` a blanco explícito.
- **Archivos:** `src/chatbot/charts.py`
- **Esfuerzo:** M
- **Impacto:** productor=alto · evaluador=medio · grafico=alto · chat=ninguno
- **Dimensión:** color
- **Riesgo:** elegir una paleta que siga distinguiendo categorías sin depender de los colores que
  fallan el contraste; requiere reverificar los ratios de los tonos elegidos antes de fijarlos.

### REC-minimalista-03 — Anillo de foco visible en el input del chat
- **Qué cambiar:** agregar en `ui_theme.py` una regla CSS para
  `[data-testid="stChatInputTextArea"]:focus-visible` con un anillo de `2px` en un tono casi
  negro y `transition` breve, siguiendo el patrón de minimalista de reforzar el foco con anillo en
  vez de depender de un color de marca llamativo.
- **Archivos:** `src/chatbot/ui_theme.py`, `app.py`
- **Esfuerzo:** S
- **Impacto:** productor=medio · evaluador=bajo · grafico=ninguno · chat=medio
- **Dimensión:** contraste
- **Riesgo:** depende del selector `data-testid="stChatInputTextArea"`, verificado contra
  Streamlit 1.63.0; puede requerir reverificación si se actualiza el framework.

### REC-minimalista-04 — Más aire entre turnos del historial de chat
- **Qué cambiar:** en `ui_theme.py`, aumentar el margen vertical de
  `[data-testid="stChatMessage"]` (del orden de `1.5rem`, equivalente a `--space-4`) para separar
  cada turno del historial con espacio en vez de con un fondo alterno o un borde.
- **Archivos:** `src/chatbot/ui_theme.py`
- **Esfuerzo:** S
- **Impacto:** productor=medio · evaluador=bajo · grafico=ninguno · chat=alto
- **Dimensión:** espaciado
- **Riesgo:** depende del selector `data-testid="stChatMessage"`, verificado en 1.63.0; sujeto a
  cambio entre versiones de Streamlit.

### REC-minimalista-05 — Borde sutil bajo el caption del dataset
- **Qué cambiar:** en `ui_theme.py`, agregar un `border-bottom: 1px solid #E6E6E6` (equivalente a
  `--color-border` de minimalista) al contenedor del caption para reforzar la separación entre el
  encabezado y el resto de la vista sin introducir color.
- **Archivos:** `src/chatbot/ui_theme.py`
- **Esfuerzo:** S
- **Impacto:** productor=bajo · evaluador=bajo · grafico=ninguno · chat=ninguno
- **Dimensión:** componentes
- **Riesgo:** depende del selector `data-testid="stCaptionContainer"`, verificado en 1.63.0;
  sujeto a cambio entre versiones.

### REC-minimalista-06 — Radios pequeños y consistentes en expander e input
- **Qué cambiar:** en `ui_theme.py`, fijar `border-radius: 4px` (equivalente a `--radius-md`) en
  `stExpander` y `stChatInput`, reemplazando el radio default de Streamlit para reforzar la
  sobriedad geométrica del estilo.
- **Archivos:** `src/chatbot/ui_theme.py`
- **Esfuerzo:** S
- **Impacto:** productor=bajo · evaluador=bajo · grafico=ninguno · chat=bajo
- **Dimensión:** componentes
- **Riesgo:** bajo, cambio cosmético; depende de selectores `data-testid` sujetos a cambio entre
  versiones de Streamlit.

### REC-minimalista-07 — Colores de aviso/error alineados a la paleta de minimalista
- **Qué cambiar:** en `ui_theme.py`, sobrescribir el color de texto/fondo de `stAlert` para
  `st.warning`/`st.error` con los tonos de minimalista (`#9a6700`/`#fff8e1` y `#b42318`/`#fdecec`),
  ya que quedan fuera de las 6 claves de `[theme]` permitidas por HANK-ADR-021; de paso corrige el
  ratio insuficiente del warning actual (3.19:1, no cumple AA).
- **Archivos:** `src/chatbot/ui_theme.py`
- **Esfuerzo:** M
- **Impacto:** productor=alto · evaluador=medio · grafico=ninguno · chat=medio
- **Dimensión:** contraste
- **Riesgo:** hay que verificar si `data-testid="stAlert"` distingue warning de error por una
  clase interna; si Streamlit no expone un selector distinguible entre variantes, el cambio podría
  afectar a ambos tipos de aviso por igual.

### REC-minimalista-08 — Jerarquía tipográfica del título del gráfico
- **Qué cambiar:** en `charts.py`, aumentar levemente el tamaño/peso del título del gráfico
  respecto de las etiquetas de los ejes (ej. `fontsize` mayor y `fontweight="semibold"` en
  `ax.set_title`, vs el tamaño default en `ax.set_xlabel`/`ax.set_ylabel`), reproduciendo dentro
  del PNG el patrón de minimalista de jerarquizar por tamaño y peso, no por color.
- **Archivos:** `src/chatbot/charts.py`
- **Esfuerzo:** S
- **Impacto:** productor=medio · evaluador=medio · grafico=alto · chat=ninguno
- **Dimensión:** tipografía
- **Riesgo:** bajo; solo ajusta parámetros tipográficos de matplotlib, sin tocar datos, firmas ni
  validaciones de las tools.

## Aptitud del estilo para el Chatbot

**Puntaje:** 3/5

El tema claro de Streamlit ya cumple buena parte del espíritu de minimalista (fondo blanco, texto
oscuro de alto contraste, sin sombras marcadas), lo que hace que adoptarlo formalmente sea de bajo
riesgo y perfectamente compatible con la superficie de HANK-ADR-021 — ningún REC de este documento
necesita dependencias nuevas ni reescribir la UI. Sirve bien al objetivo de "confianza sin
tecnicismos": un estilo sobrio no compite visualmente con el gráfico ni con la explicación, y el
evaluador académico ve una interfaz prolija sin ruido. Sin embargo, el valor diferencial es
moderado, no transformador: al ser tan cercano al default, gran parte del contrato de 56 tokens
queda "no aplicable" en Streamlit (espaciado, radios, line-height, foco) y solo es alcanzable vía
el bloque CSS inyectado, no vía tema nativo. El aporte más concreto para el productor y para la
lectura del gráfico + explicación está en la paleta de gráficos (`REC-02`), el foco visible del
chat (`REC-03`) y la corrección de contraste del aviso (`REC-07`) — mejoras reales pero puntuales,
no una transformación de la identidad visual del producto.

## Fuentes leídas

Chatbot (este repo, rutas relativas a la raíz):
- `docs/diseno/00-estado-actual.md`
- `docs/diseno/_TEMPLATE_comparacion.md`
- `app.py`
- `src/chatbot/charts.py`
- `02-System/decisions/HANK-ADR-021_superficie_visual_streamlit.md`

KB de Sue (solo lectura, rutas absolutas):
- `/Users/lreinoso/Asistente/04-Proyectos/sue_generadora_de_paginas_web/knowledge/estilos/README.md`
- `/Users/lreinoso/Asistente/04-Proyectos/sue_generadora_de_paginas_web/knowledge/estilos/minimalista/guia.md`
- `/Users/lreinoso/Asistente/04-Proyectos/sue_generadora_de_paginas_web/knowledge/estilos/minimalista/tokens.css`
- `/Users/lreinoso/Asistente/04-Proyectos/sue_generadora_de_paginas_web/knowledge/diseno-visual.md`
- `/Users/lreinoso/Asistente/04-Proyectos/sue_generadora_de_paginas_web/knowledge/tipos-pagina/app-interactiva.md`
