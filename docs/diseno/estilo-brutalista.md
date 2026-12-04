---
domain: tech
type: reference
proyecto: chatbot
estilo: brutalista
---

# Comparación: estilo brutalista vs Chatbot de datos

## Resumen

Brutalista es el estilo más alejado del tema claro por defecto de Streamlit, y no por la
paleta (negro sobre crema, con un acento amarillo puntual), sino por su lenguaje de forma:
bordes gruesos (`--border-width: 3px`) como único recurso de delimitación, radio cero en
todos los niveles (`--radius-sm/md/lg/pill` = `0`) y ausencia total de sombra
(`--shadow-sm/md` = `none`). Streamlit no permite eliminar el radio ni la sombra propios de
sus widgets nativos (`stChatMessage`, `stChatInput`, `stExpander`) desde `[theme]` — ninguna
de las 6 claves de HANK-ADR-021 controla forma —, así que "adoptar brutalista" solo llega, en el
mejor de los casos, a superponer bordes gruesos vía CSS inyectado sobre componentes que
Streamlit sigue renderizando redondeados por debajo; el resultado es un híbrido, no el
lenguaje de forma puro que define a este estilo en la guía de Sue. La tipografía monoespaciada
de cuerpo completo (`--font-body: "IBM Plex Mono"`) es otro punto de fricción real: útil como
acento puntual (metadatos técnicos, título del gráfico) pero arriesgada como tipografía de
toda la explicación en lenguaje simple que recibe el productor — el objetivo del producto es
"que le hable como un técnico de confianza", no como una terminal. El contraste, en cambio, es
un punto genuinamente fuerte del estilo (texto ≈20.3:1, botón primario 21:1) y el foco naranja
(`--color-focus: #ff3b00`, ≈3.45:1) es un recurso de accesibilidad aprovechable sin choque con
Streamlit. En conjunto, el valor está en RECs puntuales y acotados (foco visible, bordes en el
gráfico, tipografía mono solo en metadatos) más que en una adopción integral del estilo.

## Tokens: Chatbot hoy vs estilo brutalista

| Token | Chatbot (de facto) | brutalista | Delta | Comentario |
|---|---|---|---|---|
| `--color-primary` | `#FF4B4B` | `#000000` | distinto | Vía `config.toml` (`theme.primaryColor`, una de las 6 claves de HANK-ADR-021); reemplaza el rojo default por negro puro. |
| `--color-primary-hover` | — (opacidad dinámica de Streamlit, sin segundo hex) | `#333333` | no definido | No aplicable: Streamlit no expone un segundo color de hover, aplica opacidad en runtime. |
| `--color-primary-contrast` | `#FFFFFF` | `#ffffff` | igual | No aplicable como clave propia: Streamlit deriva el texto de botón del `primaryColor` automáticamente; ya coincide. |
| `--color-accent` | — (no distingue acento de primario) | `#ffe600` | no definido | Fuera del subconjunto de HANK-ADR-021 (`theme.*` no tiene acento propio); solo alcanzable como fondo de resaltado puntual vía CSS inyectado, nunca como color de texto (ver anti-patrón del estilo). |
| `--color-bg-page` | `#FFFFFF` | `#fdfbf3` | distinto | Vía `config.toml` (`theme.backgroundColor`); pasa de blanco puro a crema. |
| `--color-bg-surface` | `#FFFFFF` (= bg-page, sin superficie propia) | `#ffffff` | igual | No aplicable como clave separada en Streamlit; de facto ya coincide con el blanco de superficie de brutalista. |
| `--color-bg-muted` | `#F0F2F6` (no usado hoy en la UI) | `#efece2` | distinto | Vía `config.toml` (`theme.secondaryBackgroundColor`, una de las 6 claves). |
| `--color-text` | `#31333F` | `#000000` | distinto | Vía `config.toml` (`theme.textColor`, una de las 6 claves); pasa de gris oscuro a negro puro. |
| `--color-text-secondary` | `#31333F` @ 60% (derivado, no configurable) | `#333333` | distinto | Fuera del subconjunto de `config.toml`; solo ajustable con CSS inyectado sobre `stCaptionContainer`. |
| `--color-text-muted` | `#31333F` @ 60% (mismo valor que secondary) | `#555555` | distinto | Fuera del subconjunto; Streamlit no distingue "muted" de "secondary", requeriría CSS inyectado puntual. |
| `--color-link` | `#0054A3` (no usado, sin links en la UI) | `#0000ee` | distinto | `theme.linkColor` fuera de las 6 claves de HANK-ADR-021; no aplicable hoy (sin links en el chat). |
| `--color-border` | — (sin default documentado) | `#000000` | no definido | Fuera del subconjunto de `config.toml`; solo vía CSS inyectado — es el token central de este estilo, pero choca con el radio/sombra nativos de Streamlit que no desaparecen por completo (ver `REC-brutalista-02`). |
| `--color-border-strong` | — (hereda `borderColor`, no usado) | `#000000` (mismo valor que `--color-border`) | no definido | Fuera del subconjunto; no aplica hoy (la app no usa `st.dataframe`). |
| `--color-focus` | — (foco default del navegador/Streamlit) | `#ff3b00` | no definido | No existe como opción de tema; solo vía CSS inyectado sobre `:focus-visible` de `stChatInputTextArea` (selector verificado en 1.63.0, riesgo de cambio entre versiones). |
| `--color-success` | `#158237` (no usado, sin `st.success`) | `#006b1e` | distinto | `theme.greenTextColor` fuera del subconjunto; CSS inyectado sobre `stAlert` si se usara. |
| `--color-success-bg` | `#E9F9EE` aprox. (no usado) | `#e6f4ea` | distinto | Ídem: fuera del subconjunto de `config.toml`; no usado hoy. |
| `--color-warning` | `#E2660C` (usado por `st.warning`, no cumple AA 4.5:1) | `#7a4b00` | distinto | `theme.orangeTextColor` fuera del subconjunto; solo alcanzable vía CSS inyectado sobre `stAlert` — de paso corrige un problema de contraste real. |
| `--color-warning-bg` | `#FFF6E9` aprox. | `#fff1c9` | distinto | Ídem, vía CSS inyectado junto con el color de texto de warning. |
| `--color-error` | `#BD4043` (usado por `st.error`) | `#c00000` | distinto | `theme.redTextColor` fuera del subconjunto; CSS inyectado sobre `stAlert` si se busca igualar el tono. |
| `--color-error-bg` | `#FFEAEA` aprox. | `#ffe5e5` | distinto | Ídem. |
| `--font-body` | sans-serif (Source Sans, default) | `"IBM Plex Mono", "Courier New", ui-monospace, monospace` | distinto | Vía `config.toml` (`theme.font`, una de las 6 claves); el fallback monoespaciado del sistema ya sostiene la identidad sin cargar una fuente web (ver `## Anti-patrones` de la guía: cargar IBM Plex Mono real tiene costo de red y está fuera de lo que admite `tokens.css`). |
| `--font-heading` | sans-serif (hereda `font`, sin definir aparte) | `"Space Mono", "IBM Plex Mono", "Courier New", ui-monospace, monospace` | distinto | `theme.headingFont` fuera del subconjunto de HANK-ADR-021; de facto hereda de `font` — si `font` pasa a monospace, el heading ya queda mono sin poder fijar `Space Mono` en particular. |
| `--font-mono` | monospace (no usado, sin `st.code`) | `"IBM Plex Mono", "Courier New", ui-monospace, monospace` | distinto | `theme.codeFont` fuera del subconjunto; no usado hoy en ningún componente visible. |
| `--font-size-sm` | — (sin escala intermedia) | `0.875rem` | no definido | No existe como opción de tema en Streamlit. |
| `--font-size-base` | `16px` (default) | `16px` | igual | `theme.baseFontSize` fuera del subconjunto de HANK-ADR-021, pero ya coincide de facto sin necesidad de cambio. |
| `--font-size-lg` | — | `1.125rem` | no definido | No existe como opción de tema en Streamlit. |
| `--font-size-xl` | — (headings fijos por nivel, h5=1.25rem) | `1.5rem` | no definido | No hay una escala reutilizable en Streamlit, solo tamaños fijos por `<h2>`–`<h6>`; no comparable 1:1. |
| `--font-size-2xl` | — (h2=2.25rem) | `2rem` | no definido | Ídem: sin escala genérica en Streamlit. |
| `--font-size-3xl` | `2.75rem` (h1 default, usado por `st.title`) | `3rem` | distinto | `theme.headingFontSizes` fuera del subconjunto de HANK-ADR-021; ajustable solo con CSS inyectado sobre `stHeading`, con riesgo de tocar el único H1 de la vista. |
| `--line-height-base` | — | `1.5` | no definido | No existe como opción de tema; solo vía CSS inyectado sobre `stMarkdownContainer`. |
| `--line-height-heading` | — | `1.1` | no definido | No existe como opción de tema; CSS inyectado sobre `stHeading` si se quisiera ajustar. |
| `--font-weight-normal` | `400` (default) | `400` | igual | `theme.baseFontWeight` fuera del subconjunto, pero ya coincide de facto. |
| `--font-weight-semibold` | `600` (h2–h6 default) | `700` | distinto | `theme.headingFontWeights` fuera del subconjunto; las fuentes mono de brutalista solo traen dos pesos, por eso semibold y bold comparten valor. |
| `--font-weight-bold` | `700` (h1 default, usado por `st.title`) | `700` | igual | Ídem: fuera del subconjunto de `config.toml`; ya coincide de facto. |
| `--space-1` | — (sin escala de espaciado) | `0.25rem` | no definido | No existe opción de tema; Streamlit calcula todo el padding/gap en runtime (JS). |
| `--space-2` | — | `0.5rem` | no definido | Ídem. |
| `--space-3` | — | `1rem` | no definido | Ídem. |
| `--space-4` | — | `1.5rem` | no definido | Ídem; ajustable parcialmente vía CSS inyectado en selectores puntuales (ej. `stChatMessage`), con riesgo de romper el layout interno. |
| `--space-5` | — | `2rem` | no definido | Ídem. |
| `--space-6` | — | `3rem` | no definido | Ídem. |
| `--space-7` | — | `4rem` | no definido | Ídem. |
| `--space-8` | — | `6rem` | no definido | Ídem; extremo alto de la escala, poco realista de imponer sobre el layout compacto de Streamlit sin romperlo. |
| `--max-width-content` | — (`layout="centered"`, sin px inspeccionable) | `720px` | no definido | Se aproxima vía `app.py` (`layout="centered"`, superficie 3 de HANK-ADR-021), ya en uso; el valor exacto en px solo sería ajustable con CSS inyectado sobre `stMainBlockContainer` (riesgo). |
| `--max-width-wide` | — (la app usa `centered`, no `wide`) | `1200px` | no aplica | No aplicable: `app.py` no usa `layout="wide"`. |
| `--sidebar-width` | — (sin `st.sidebar`) | `240px` | no aplica | No aplicable: la app no usa sidebar; la ficha `app-interactiva` de Sue reserva este token para tipos de página con sidebar (dashboard, tienda). |
| `--navbar-height` | — (sin navbar propia) | `56px` | no aplica | No aplicable: Streamlit no tiene una navbar propia configurable. |
| `--padding-x-page` | — | `1.5rem` | no definido | No existe opción de tema; solo vía CSS inyectado sobre `stMainBlockContainer` (riesgo). |
| `--padding-y-page` | — | `2rem` | no definido | Ídem. |
| `--radius-sm` | — (`baseRadius` admite `"small"`, sin px documentado) | `0` | no definido | `theme.baseRadius` fuera del subconjunto de HANK-ADR-021; forzar `0` vía CSS inyectado solo cambia el borde visible, no elimina el radio interno que Streamlit ya renderiza en sus widgets nativos (choque real, ver `REC-brutalista-02`). |
| `--radius-md` | — (`baseRadius` default, sin px documentado) | `0` | no definido | Ídem. |
| `--radius-lg` | — (`baseRadius` admite `"large"`) | `0` | no definido | Ídem. |
| `--radius-pill` | — (sin elementos tipo pill hoy) | `0` | no aplica | Fuera del subconjunto de HANK-ADR-021; no aplica hoy porque la UI no tiene badges/pills. |
| `--border-width` | — (sin opción de tema) | `3px` | no definido | Fuera del subconjunto; el borde grueso negro es el recurso central del estilo, solo alcanzable vía CSS inyectado en selectores puntuales (`stChatMessage`, `stChatInput`, `stExpander`), con riesgo de convivir mal con el radio/sombra que Streamlit no elimina del todo. |
| `--shadow-sm` | — (sin sombra pronunciada de facto) | `none` | igual | No existe opción de tema, pero de facto el chatbot ya no muestra sombras marcadas; brutalista tampoco las usa — coinciden en espíritu sin cambio necesario, aunque los widgets nativos de Streamlit conservan sombras internas menores no eliminables por completo. |
| `--shadow-md` | — (sin sombra visible de facto) | `none` | igual | Ídem. |
| `--transition-fast` | — | `0ms linear` | no definido | No existe opción de tema; solo vía CSS inyectado sobre `transition` de selectores interactivos puntuales, para igualar la respuesta instantánea del estilo. |

## Diferencias por dimensión

### Tipografía

- brutalista usa una sola familia monoespaciada para todo el sitio (`--font-body` =
  `--font-heading` ≈ `--font-mono`, todas con el mismo fallback); el chatbot hoy usa la
  sans-serif default de Streamlit en todo, así que adoptarlo por completo cambiaría el
  carácter de cada palabra que lee el productor, no solo los títulos.
- La escala "agresiva" de brutalista (`--font-size-3xl: 3rem`, similar al `2.75rem` actual
  del H1) no es un salto grande respecto de lo que ya existe; el cambio real está en la
  familia tipográfica, no en el tamaño.
- Solo dos pesos disponibles (`400` normal, `700` para todo énfasis) porque las fuentes mono
  suelen traer pocos pesos; el chatbot hoy ya usa `600`/`700` en headings, así que el impacto
  es menor de lo que sugiere la guía.
- El riesgo de dominio: una fuente de "máquina de escribir/terminal" en la explicación en
  lenguaje simple choca con el objetivo de "hablarle como un técnico de confianza" a un
  productor no técnico — puede leerse como más técnico o distante, no más confiable.

### Color

- brutalista reduce la paleta a negro puro (`--color-primary`/`--color-text`: `#000000`),
  fondo crema (`--color-bg-page`: `#fdfbf3`) y un único acento amarillo (`--color-accent`:
  `#ffe600`) reservado como fondo de resaltado puntual, nunca como color de texto — un
  esquema mucho más restrictivo que el rojo de marca sin significado que usa Streamlit hoy.
- El negro puro sobre crema no tiene relación con el dominio forrajero/ganadero (igual que el
  rojo actual), pero sí introduce una identidad visual fuerte y reconocible, a diferencia del
  tema genérico de hoy.
- Los colores semánticos de brutalista (éxito/aviso/error) están definidos con el mismo
  criterio de "siempre acompañados de texto, nunca solo color" que ya cumple el chatbot hoy en
  sus `st.warning`/`st.error`; el cambio sería solo de tono, no de comportamiento.
- El acento amarillo, usado con moderación, podría resaltar un solo valor relevante en la
  explicación o en el gráfico — pero aplicarlo de forma sistemática a todos los gráficos
  contradice la propia regla del estilo ("resaltado puntual, nunca decoración general").

### Contraste

- El texto de cuerpo de brutalista (`#000000`/`#fdfbf3`, ≈20.3:1) supera ampliamente el
  12.53:1 actual del chatbot (`#31333F`/blanco); ambos cumplen AA con margen amplio.
- El foco naranja (`--color-focus: #ff3b00`, ≈3.45:1) es un recurso genuinamente aprovechable:
  el chatbot hoy no tiene ningún anillo de foco propio, y este valor alcanza el mínimo de 3:1
  para UI no textual (bordes, anillos), aunque no serviría como color de texto.
- El punto débil real de contraste sigue estando en `st.warning` (`#E2660C`/`#FFF6E9`,
  3.19:1, no cumple AA 4.5:1); brutalista lo resuelve con `#7a4b00`/`#fff1c9` (6.6:1 según su
  propia tabla), pero solo vía CSS inyectado sobre `stAlert`, no vía `config.toml`.
- La paleta `tab10` de matplotlib (4 de 10 colores por debajo de 3:1 contra blanco) tampoco la
  resuelve brutalista en sí — el estilo no define una paleta categórica para gráficos de
  barras/líneas/dispersión, solo negro/crema/amarillo; ver `REC-brutalista-04` para un ajuste
  acotado dentro de esa limitación.

### Espaciado

- La escala de brutalista (`--space-1` 0.25rem a `--space-8` 6rem) es la misma escala amplia
  que otros estilos de Sue, sin equivalente configurable en Streamlit vía `config.toml`.
- La diferencia distintiva no es la cantidad de espacio sino que brutalista combina aire con
  borde propio en cada bloque ("el whitespace separa bloques que además llevan borde propio");
  en el chatbot, eso implicaría no solo agregar margen entre turnos del historial, sino además
  un borde grueso que Streamlit no permite dibujar de forma nativamente limpia.
- `--padding-x-page` (1.5rem) y `--padding-y-page` (2rem) de brutalista son moderados, similares
  a lo que ya podría lograrse con `layout="centered"`; no representan un cambio drástico frente
  a lo que ya existe hoy.

### Layout

- brutalista reserva `--max-width-content` (720px) para páginas de una sola idea, muy cercano
  al espíritu de `layout="centered"` que el chatbot ya usa en `app.py`; no hay una brecha real
  que cerrar en este eje.
- Ninguno de los dos lados usa sidebar ni navbar propia: el chatbot no llama a `st.sidebar`, y
  la ficha `app-interactiva` de Sue reserva `--sidebar-width`/`--navbar-height` para tipos de
  página que sí los necesitan (dashboard, tienda), no para una vista de una sola tarea como
  esta.
- El rasgo distintivo de brutalista en layout —"los bloques se alinean a una grilla explícita
  y comparten el mismo grosor de borde en sus límites"— es el que menos se puede honrar en
  Streamlit: el framework no expone control sobre los bordes estructurales del layout mismo,
  solo sobre selectores puntuales vía CSS inyectado.

### Componentes

- Título + caption del dataset: brutalista marcaría el H1 con el mismo tamaño/peso que ya usa
  Streamlit por default (`2.75rem`≈`3rem`, `700`), pero en fuente mono y con un borde inferior
  grueso en vez de solo texto; el caption pasaría a `--color-text-secondary` (`#333333`) en la
  misma familia mono.
- Expander de ejemplos: brutalista lo delimitaría con un borde `3px` negro sin radio, en vez
  del contenedor redondeado default de Streamlit; el radio interno del componente nativo no
  desaparece del todo, solo se le superpone un borde visible por fuera.
- Mensaje de usuario (`st.chat_message("user")`): brutalista no define fondos alternos por rol,
  solo bordes; aplicado al chat, cada burbuja llevaría un borde negro grueso en vez de un fondo
  de color, reforzando la separación por estructura y no por color (coherente con "nunca
  comunicar un estado solo con color").
- Mensaje del asistente (`st.chat_message("assistant")`): mismo tratamiento de borde que el de
  usuario; la distinción entre roles seguiría dependiendo del avatar, como ya ocurre hoy.
- Gráfico (PNG matplotlib: paleta, título, ejes, grilla, figsize): con brutalista, el título se
  vería en fuente monoespaciada y negrita (jerarquía por peso, no por color), las barras podrían
  llevar un borde negro (`edgecolor="black"`, `linewidth`) replicando el lenguaje de "todo tiene
  borde" del estilo, y el fondo se mantendría blanco/crema explícito; la paleta `tab10` seguiría
  sin resolver el problema de contraste de 4 de sus 10 colores, porque brutalista no define una
  paleta categórica propia — solo negro/crema/amarillo, insuficiente para distinguir múltiples
  series.
- Texto de la explicación: es el punto de mayor fricción — leer 2 a 4 frases en fuente mono no
  ayuda a la lectura fluida que necesita un productor no técnico en su celular; brutalista no
  distingue "texto de respuesta" de otro contenido, así que adoptar `--font-body` completo
  afectaría también este texto.
- `st.chat_input`: ganaría el anillo de foco naranja (`--color-focus`) al enfocarlo, y podría
  llevar un borde grueso negro (`--border-width`) en vez del borde sutil default, sin poder
  eliminar del todo el radio interno del componente nativo.
- Spinner "Analizando...": brutalista no define un tratamiento propio de loading más allá de
  los colores semánticos ya cubiertos; sin cambios sustanciales.
- Avisos (`st.warning` / `st.error`): brutalista los trata con colores más oscuros/saturados
  que Streamlit por defecto, siempre acompañados de borde e ícono/texto, consistente con como
  ya se comportan hoy; de paso corrige el contraste insuficiente del warning actual.
- Contenedor y ancho de página (`layout="centered"`): ya alineado en espíritu con
  `--max-width-content` de brutalista, sin necesitar más que lo que `app.py` ya hace.
- Fondo y superficie secundaria: brutalista usa `#efece2` para `--color-bg-muted` (vs
  `#F0F2F6` de Streamlit) sobre un fondo de página crema (`#fdfbf3`) en vez de blanco puro;
  ninguno de los dos se usa hoy en ningún componente visible del chatbot (sin sidebar, sin
  `st.code`).

## Recomendaciones

### REC-brutalista-01 — Tema negro/crema con acento amarillo vía `config.toml`
- **Qué cambiar:** crear `.streamlit/config.toml` con `[theme] base = "light"`, `primaryColor =
  "#000000"`, `backgroundColor = "#fdfbf3"`, `secondaryBackgroundColor = "#efece2"`, `textColor
  = "#000000"`, `font = "sans-serif"` (se mantiene sans-serif para el cuerpo; ver
  `REC-brutalista-05` sobre el uso acotado de fuente mono). Reemplaza el rojo de marca actual
  por negro puro sobre fondo crema, sin tocar CSS ni código.
- **Archivos:** `.streamlit/config.toml`
- **Esfuerzo:** S
- **Impacto:** productor=medio · evaluador=medio · grafico=ninguno · chat=bajo
- **Dimensión:** color
- **Riesgo:** bajo en lo técnico; en lo perceptual, un tema negro/crema es más audaz que el
  actual y puede leerse como "editorial/artístico" más que como herramienta analítica confiable
  para un evaluador académico — validar con una vista real antes de fijarlo.

### REC-brutalista-02 — Bordes gruesos negros en burbujas de chat y expander
- **Qué cambiar:** en `ui_theme.py`, agregar `border: 3px solid #000000` (equivalente a
  `--border-width`/`--color-border`) y `border-radius: 0` sobre
  `[data-testid="stChatMessage"]` y `[data-testid="stExpander"]`, reemplazando el contorno
  redondeado y sutil de Streamlit por el lenguaje "todo tiene borde, nada tiene sombra" del
  estilo.
- **Archivos:** `src/chatbot/ui_theme.py`
- **Esfuerzo:** M
- **Impacto:** productor=bajo · evaluador=medio · grafico=ninguno · chat=medio
- **Dimensión:** componentes
- **Riesgo:** depende de los selectores `data-testid="stChatMessage"` y
  `data-testid="stExpander"`, verificados en Streamlit 1.63.0 pero sujetos a cambio entre
  versiones; además el componente nativo puede conservar sombras/radios internos en capas que
  el CSS inyectado no alcanza a anular por completo, resultando en un híbrido en vez del
  brutalismo puro de la guía.

### REC-brutalista-03 — Anillo de foco naranja visible en el input del chat
- **Qué cambiar:** en `ui_theme.py`, agregar una regla CSS para
  `[data-testid="stChatInputTextArea"]:focus-visible` con un anillo de `2px` en `#ff3b00`
  (`--color-focus`) y transición instantánea (`transition: none`, equivalente a
  `--transition-fast: 0ms linear`). Es el aporte de accesibilidad más directo del estilo: hoy
  no existe ningún anillo de foco propio en la app.
- **Archivos:** `src/chatbot/ui_theme.py`, `app.py`
- **Esfuerzo:** S
- **Impacto:** productor=medio · evaluador=bajo · grafico=ninguno · chat=medio
- **Dimensión:** contraste
- **Riesgo:** el naranja (`≈3.45:1`) cumple el mínimo de 3:1 para UI no textual pero no para
  texto — usarlo solo como anillo, nunca como color de texto o fondo (anti-patrón explícito de
  la guía); depende del selector `stChatInputTextArea`, verificado en 1.63.0.

### REC-brutalista-04 — Bordes negros en las barras del gráfico
- **Qué cambiar:** en `charts.py`, agregar `edgecolor="black"` y `linewidth=1.5` a las barras
  de `bar_chart`/`line_chart`/`soporte_animal` (vía el parámetro de `plot.bar`), reproduciendo
  dentro del PNG el lenguaje "todo tiene borde" sin depender de una paleta nueva; mantiene el
  fondo blanco/crema explícito.
- **Archivos:** `src/chatbot/charts.py`
- **Esfuerzo:** S
- **Impacto:** productor=medio · evaluador=bajo · grafico=medio · chat=ninguno
- **Dimensión:** componentes
- **Riesgo:** bajo; solo ajusta parámetros visuales de matplotlib, sin tocar firmas, datos ni
  validaciones de las tools; no resuelve el problema de contraste de la paleta `tab10` (4 de 10
  colores por debajo de 3:1), que sigue pendiente independientemente de este cambio.

### REC-brutalista-05 — Tipografía monoespaciada acotada al caption del dataset, no al cuerpo
- **Qué cambiar:** en `ui_theme.py`, aplicar `font-family: ui-monospace, "Courier New",
  monospace` (fallback del sistema, sin `@import` ni costo de red) solo a
  `[data-testid="stCaptionContainer"]`, dejando el cuerpo de la explicación
  (`stMarkdownContainer`) en la sans-serif actual. Aprovecha el acento "técnico" de brutalista
  donde tiene sentido (metadatos del dataset) sin arriesgar la lectura fluida del texto
  explicativo que recibe el productor.
- **Archivos:** `src/chatbot/ui_theme.py`
- **Esfuerzo:** S
- **Impacto:** productor=bajo · evaluador=bajo · grafico=ninguno · chat=bajo
- **Dimensión:** tipografía
- **Riesgo:** depende del selector `stCaptionContainer`, verificado en 1.63.0; aplicar la fuente
  mono a más superficie de la indicada (por accidente de selector) degradaría la legibilidad del
  cuerpo del chat.

### REC-brutalista-06 — Título del gráfico en negrita y mayúsculas, sin cambiar tamaño
- **Qué cambiar:** en `charts.py`, usar `fontweight="bold"` en `ax.set_title` (y opcionalmente
  `.upper()` sobre el string del título), reforzando la jerarquía por peso en vez de por color,
  consistente con el principio de brutalista de marcar el elemento más importante con
  tamaño/peso y borde, no con sombra ni color decorativo.
- **Archivos:** `src/chatbot/charts.py`
- **Esfuerzo:** S
- **Impacto:** productor=bajo · evaluador=bajo · grafico=medio · chat=ninguno
- **Dimensión:** tipografía
- **Riesgo:** bajo; cambio cosmético acotado a `ax.set_title`, sin tocar datos ni validaciones;
  `.upper()` sobre títulos con nombres de columnas del dataset debe revisarse para no volver
  ilegibles columnas con mayúsculas/minúsculas significativas.

### REC-brutalista-07 — Colores de aviso/error alineados a la paleta de brutalista
- **Qué cambiar:** en `ui_theme.py`, sobrescribir el color de texto/fondo de `stAlert` para
  `st.warning`/`st.error` con los tonos de brutalista (`#7a4b00`/`#fff1c9` y
  `#c00000`/`#ffe5e5`), ya que quedan fuera de las 6 claves de `[theme]` permitidas por
  HANK-ADR-021; de paso corrige el ratio insuficiente del warning actual (3.19:1, no cumple AA).
- **Archivos:** `src/chatbot/ui_theme.py`
- **Esfuerzo:** M
- **Impacto:** productor=alto · evaluador=medio · grafico=ninguno · chat=medio
- **Dimensión:** contraste
- **Riesgo:** hay que verificar si `data-testid="stAlert"` distingue warning de error por una
  clase interna; si Streamlit no expone un selector distinguible entre variantes, el cambio
  podría afectar a ambos tipos de aviso por igual.

## Aptitud del estilo para el Chatbot

**Puntaje:** 2/5

Brutalista aporta dos cosas genuinamente útiles y de bajo riesgo: un anillo de foco visible
(`REC-03`) que hoy no existe en absoluto, y una corrección real de contraste en los avisos
(`REC-07`), heredada de una paleta más oscura y saturada que la default de Streamlit. Fuera de
eso, el estilo choca de frente con la superficie de HANK-ADR-021 en su rasgo más distintivo: el
lenguaje de "bordes gruesos, radio cero, sin sombra" depende de controlar la forma de cada
widget, y Streamlit no expone eso ni en `[theme]` ni de forma limpia vía CSS inyectado — el
resultado más realista es un híbrido con bordes superpuestos sobre componentes que siguen
teniendo radio y sombra internos, no el brutalismo puro de la guía. La tipografía monoespaciada
de cuerpo completo es un riesgo directo para el objetivo de "hablarle como un técnico de
confianza" a un productor no técnico: acotarla al caption (`REC-05`) es seguro, pero adoptarla
en la explicación completa no lo es. Para el evaluador académico, un tema negro/crema con acento
amarillo puede leerse como una elección estética llamativa antes que como una interfaz analítica
sobria — no es necesariamente negativo, pero es un riesgo de percepción que otros estilos no
tienen. En síntesis: valor real pero acotado a un puñado de RECs puntuales (foco, contraste de
avisos, bordes en el gráfico), no una adopción integral compatible con esta superficie de
cambio.

## Fuentes leídas

Chatbot (este repo, rutas relativas a la raíz):
- `docs/diseno/00-estado-actual.md`
- `docs/diseno/_TEMPLATE_comparacion.md`
- `app.py` (verificado contra el relevamiento de `00-estado-actual.md`: sin discrepancias)
- `src/chatbot/charts.py` (verificado contra el relevamiento de `00-estado-actual.md`: sin
  discrepancias)
- `02-System/decisions/HANK-ADR-021_superficie_visual_streamlit.md`

KB de Sue (solo lectura, rutas absolutas):
- `/Users/lreinoso/Asistente/04-Proyectos/sue_generadora_de_paginas_web/knowledge/estilos/README.md`
- `/Users/lreinoso/Asistente/04-Proyectos/sue_generadora_de_paginas_web/knowledge/estilos/brutalista/guia.md`
- `/Users/lreinoso/Asistente/04-Proyectos/sue_generadora_de_paginas_web/knowledge/estilos/brutalista/tokens.css`
- `/Users/lreinoso/Asistente/04-Proyectos/sue_generadora_de_paginas_web/knowledge/diseno-visual.md`
- `/Users/lreinoso/Asistente/04-Proyectos/sue_generadora_de_paginas_web/knowledge/tipos-pagina/app-interactiva.md`
