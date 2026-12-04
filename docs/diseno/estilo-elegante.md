---
domain: tech
type: reference
proyecto: chatbot
estilo: elegante
---

# Comparación: estilo elegante vs Chatbot de datos

## Resumen

El estilo `elegante` de Sue es premium y sobrio: fondo crema, primario negro cálido, acento
dorado oscuro, tipografía serif en títulos (Cormorant Garamond/Playfair Display) sobre cuerpo
sans (Inter), whitespace generoso como recurso central. Su propia guía es explícita: "No para
herramientas densas de datos ni sitios que necesiten alta velocidad de escaneo" — el chatbot no
es un dashboard denso, pero sí es una "herramienta de datos" en el sentido de que cada respuesta
combina un gráfico y una lectura rápida de un productor que no quiere demorarse. La tensión
central para este estilo es doble: (1) whitespace generoso vs. densidad del hilo de chat en
celular (mencionada explícitamente en el ticket) y (2) su tipografía "de verdad" (Cormorant
Garamond/Playfair Display) requiere una fuente web, mientras que `theme.font` de Streamlit
1.63.0 solo acepta las keywords `sans serif` / `serif` / `monospace` — la identidad real del
estilo solo se logra con un `@import` en el CSS inyectado, con el costo de red que eso implica.

Dentro de la superficie de HANK-ADR-021 (tema `config.toml` + un bloque CSS inyectado desde
`src/chatbot/ui_theme.py` + layout de `app.py` + parámetros de matplotlib en `charts.py`), buena
parte de la paleta cromática y de la tipografía "de fallback" (serif genérico, sin cargar fuente)
es aplicable con bajo esfuerzo y bajo riesgo; la escala de espaciado, los radios exactos y las
sombras del contrato de 56 variables no tienen equivalente directo en `theme.*` y solo son
aproximables con CSS inyectado sobre selectores puntuales — con el riesgo de cambio entre
versiones de Streamlit que eso conlleva.

## Tokens: Chatbot hoy vs estilo elegante

| Token | Chatbot (de facto) | elegante | Delta | Comentario |
|---|---|---|---|---|
| `--color-primary` | `#FF4B4B` | `#1f1a17` | distinto | Vía tema `config.toml` (`primaryColor`); reemplaza el rojo genérico de Streamlit por un negro cálido sin significado de alerta. |
| `--color-primary-hover` | — | `#000000` | no definido | No aplicable en Streamlit: el hover se deriva automáticamente con opacidad, sin una segunda opción de tema. |
| `--color-primary-contrast` | `#FFFFFF` | `#ffffff` | igual | No aplicable como acción explícita: Streamlit ya fija texto blanco sobre `primaryColor`, coincide sin cambio necesario. |
| `--color-accent` | — | `#7d6220` | no definido | No hay opción de tema para un acento secundario; solo emulable parcialmente vía CSS inyectado sobre selectores puntuales (p.ej. `stCaptionContainer`). |
| `--color-bg-page` | `#FFFFFF` | `#f8f5f0` | distinto | Vía tema `config.toml` (`backgroundColor`); pasa de blanco puro a un crema cálido. |
| `--color-bg-surface` | `#FFFFFF` | `#ffffff` | igual | No aplicable directamente: Streamlit no distingue "superficie" de fondo de página sin CSS inyectado sobre contenedores de `stChatMessage`. |
| `--color-bg-muted` | `#F0F2F6` | `#efe9e0` | distinto | Vía tema `config.toml` (`secondaryBackgroundColor`); hoy no se usa en ningún componente visible de la app. |
| `--color-text` | `#31333F` | `#2b2621` | distinto | Vía tema `config.toml` (`textColor`). |
| `--color-text-secondary` | `#31333F` @ 60% opacidad | `#5c534a` | distinto | No aplicable como opción de tema (Streamlit deriva `grayTextColor` automáticamente); ajustable solo vía CSS inyectado sobre `stCaptionContainer`. |
| `--color-text-muted` | `#31333F` @ 60% opacidad | `#6f665c` | distinto | Mismo mecanismo que el anterior: no aplicable como tema, solo vía CSS inyectado. |
| `--color-link` | `#0054A3` | `#7a5c14` | distinto | Vía tema `config.toml` (`linkColor`); no usado hoy en la UI del chat. |
| `--color-border` | — | `#e4ddd2` | no definido | Vía tema `config.toml` (`borderColor`), aunque Streamlit no documenta un default numérico. |
| `--color-border-strong` | — | `#c8bfb1` | no definido | Vía tema `config.toml` (`dataframeBorderColor`); no aplica hoy porque la app no usa `st.dataframe`. |
| `--color-focus` | — | `#7d6220` | no definido | No aplicable como opción de tema; solo vía CSS inyectado con `:focus-visible` sobre selectores conocidos (ej. `stChatInputTextArea`). |
| `--color-success` | `#158237` | `#2e6b45` | distinto | Vía tema `config.toml` (`greenTextColor`); no usado hoy (`st.success` no se llama). |
| `--color-success-bg` | `#E9F9EE` (aprox.) | `#eaf4ee` | distinto | Vía tema `config.toml` (`greenBackgroundColor`). |
| `--color-warning` | `#E2660C` | `#8a5a00` | distinto | Vía tema `config.toml` (`orangeTextColor`); usado hoy por `st.warning`. |
| `--color-warning-bg` | `#FFF6E9` (aprox.) | `#fbf3e0` | distinto | Vía tema `config.toml` (`orangeBackgroundColor`). |
| `--color-error` | `#BD4043` | `#9c2f2f` | distinto | Vía tema `config.toml` (`redTextColor`); usado hoy por `st.error`. |
| `--color-error-bg` | `#FFEAEA` (aprox.) | `#f9ecec` | distinto | Vía tema `config.toml` (`redBackgroundColor`). |
| `--font-body` | sans-serif (Source Sans) | `"Inter", "Helvetica Neue", Arial, system-ui, sans-serif` | distinto | La keyword genérica vía tema `config.toml` (`font="sans serif"`); "Inter" de verdad requeriría `@import` en el CSS inyectado. |
| `--font-heading` | sans-serif (Source Sans) | `"Cormorant Garamond", "Playfair Display", Georgia, serif` | distinto | `theme.headingFont` solo acepta la keyword `"serif"`; la fuente real (Cormorant/Playfair) exige `@import` en el CSS inyectado, con costo de red. |
| `--font-mono` | monospace | `Menlo, Consolas, "Courier New", monospace` | igual | Vía tema `config.toml` (`codeFont`); misma familia genérica, no usado hoy en ninguno de los dos flujos (sin `st.code`). |
| `--font-size-sm` | — | `0.875rem` | no definido | No aplicable en Streamlit: sin escala de tamaños intermedios configurable. |
| `--font-size-base` | `16px` | `17px` | distinto | Vía tema `config.toml` (`baseFontSize`); diferencia mínima (1px). |
| `--font-size-lg` | — | `1.125rem` | no definido | No aplicable en Streamlit. |
| `--font-size-xl` | — | `1.5rem` | no definido | No aplicable como token genérico: Streamlit fija tamaños por nivel de heading (h5≈1.25rem), sin escala reutilizable. |
| `--font-size-2xl` | — | `2.25rem` | no definido | No aplicable como token; coincide en valor absoluto con el h2 default de Streamlit (2.25rem), sin relación causal. |
| `--font-size-3xl` | — | `3rem` | no definido | No aplicable directamente vía tema; el H1 real (2.75rem por `theme.headingFontSizes`) solo se ajustaría vía CSS inyectado sobre `stHeading`. |
| `--line-height-base` | — | `1.7` | no definido | No aplicable en Streamlit; ajustable solo vía CSS inyectado sobre `stMarkdownContainer`. |
| `--line-height-heading` | — | `1.15` | no definido | No aplicable en Streamlit; ajustable solo vía CSS inyectado sobre `stHeading`. |
| `--font-weight-normal` | `400` | `400` | igual | Vía tema `config.toml` (`baseFontWeight`); coinciden. |
| `--font-weight-semibold` | `600` | `500` | distinto | Vía tema `config.toml` (`headingFontWeights`, h2–h6). |
| `--font-weight-bold` | `700` | `600` | distinto | Vía tema `config.toml` (`headingFontWeights`, h1); elegante usa un bold más moderado a propósito. |
| `--space-1` | — | `0.25rem` | no definido | No aplicable en Streamlit: sin escala de espaciado en el tema. |
| `--space-2` | — | `0.5rem` | no definido | No aplicable en Streamlit. |
| `--space-3` | — | `1rem` | no definido | No aplicable en Streamlit. |
| `--space-4` | — | `1.5rem` | no definido | Ajustable de forma acotada vía CSS inyectado sobre padding de selectores puntuales (ej. `stChatMessage`). |
| `--space-5` | — | `2.5rem` | no definido | Ídem, solo vía CSS inyectado. |
| `--space-6` | — | `4rem` | no definido | Ídem, solo vía CSS inyectado; valor alto para un hilo de chat denso. |
| `--space-7` | — | `6rem` | no definido | No aplicable/desaconsejable vía CSS inyectado en un hilo de chat (demasiado espacio por turno). |
| `--space-8` | — | `8rem` | no definido | No aplicable/desaconsejable en este tipo de página (ver tensión whitespace vs. densidad). |
| `--max-width-content` | — | `720px` | no definido | Parcialmente vía `layout="centered"` en `app.py` (no fija un valor px exacto); ajuste fino solo vía CSS inyectado sobre `stMainBlockContainer`. |
| `--max-width-wide` | — | `1200px` | no definido | No aplica: la app usa `layout="centered"`, no `"wide"`. |
| `--sidebar-width` | — | `260px` | no definido | No aplica: la app no usa `st.sidebar`. |
| `--navbar-height` | — | `72px` | no definido | No aplica: Streamlit no tiene una navbar propia. |
| `--padding-x-page` | — | `2rem` | no definido | No aplicable en Streamlit (runtime fijo); ajustable solo vía CSS inyectado sobre `stMainBlockContainer`. |
| `--padding-y-page` | — | `4rem` | no definido | Ídem, solo vía CSS inyectado. |
| `--radius-sm` | — | `2px` | no definido | `theme.baseRadius` admite `"small"` sin documentar el valor exacto; ajuste fino solo vía CSS inyectado. |
| `--radius-md` | — | `4px` | no definido | Vía tema `config.toml` (`baseRadius`, default) de forma aproximada; ajuste fino vía CSS inyectado. |
| `--radius-lg` | — | `8px` | no definido | Vía tema `config.toml` (`baseRadius="large"`) de forma aproximada. |
| `--radius-pill` | — | `999px` | no definido | Vía tema `config.toml` (`baseRadius="full"`); no hay elementos tipo "pill" en la UI actual. |
| `--border-width` | — | `1px` | no definido | No aplicable en Streamlit: sin opción de tema para el grosor de borde. |
| `--shadow-sm` | — | `0 1px 2px rgba(43, 38, 33, 0.05)` | no definido | No aplicable en Streamlit (el tema no expone sombras); solo vía CSS inyectado sobre selectores puntuales. |
| `--shadow-md` | — | `0 8px 24px rgba(43, 38, 33, 0.08)` | no definido | Ídem, solo vía CSS inyectado. |
| `--transition-fast` | — | `250ms ease` | no definido | No aplicable en Streamlit (sin opción de tema para duración de transición); solo vía CSS inyectado. |

## Diferencias por dimensión

### Tipografía

Hoy el chatbot usa una única familia sans-serif (Source Sans, default de Streamlit) para todo:
título, caption, mensajes y explicación, sin distinción entre heading y cuerpo. El estilo
elegante define dos familias con roles distintos (serif en headings, sans en cuerpo/UI) como
parte central de su identidad "premium". La keyword genérica `serif` de `theme.headingFont` ya
da, sin costo de red, una aproximación razonable (fallback a Georgia/system serif) que separa
visualmente el `st.title` del resto del texto — la fuente real (Cormorant Garamond/Playfair
Display) exige `@import` en el CSS inyectado. El tamaño base sube apenas 1px (16px → 17px) y el
`line-height-base` generoso (1.7) favorece la lectura de la explicación en prosa, coherente con
el objetivo de "explicación en palabras simples"; los pesos máximos de elegante son más
moderados (600 vs. 700 en h1), lo que reduce ligeramente el contraste de peso del título actual.

### Color

El cambio más notorio: negro cálido/dorado sobre fondo crema en vez de rojo/blanco. El
`primaryColor` rojo actual no tiene significado semántico (no es alerta ni marca del dominio,
según releva `00-estado-actual.md`); el negro cálido de elegante tampoco tiene relación directa
con el dominio forrajero, pero al menos elimina la asociación accidental con "alerta" que
produce el rojo. El acento dorado oscuro (`#7d6220`) podría evocar tangencialmente "campo/pastura
dorada", aunque esto es una lectura subjetiva y no debe sobrepesarse en la decisión. La regla
60-30-10 de la guía elegante (crema/blanco dominante, texto 30%, negro/dorado 10%) es coherente
con la superficie HANK-ADR-021 vía `config.toml`, sin tocar `agent.py` ni la lógica de datos.

### Contraste

Los pares de texto principal de elegante (texto/fondo ≈13.8:1, texto secundario ≈6.9:1) son
comparables o mejores que los de facto del chatbot (texto/fondo 12.53:1). La mejora más
concreta es en los estados semánticos: el `st.warning` actual falla AA como texto normal
(3.19:1, naranja `#E2660C` sobre `#FFF6E9`), mientras que el warning de elegante
(`#8a5a00`/`#fbf3e0`) rinde 5.4:1, cumpliendo AA con margen; lo mismo para el primario: el rojo
actual sobre fondo blanco (3.30:1) no cumple AA de texto normal, mientras que el negro cálido de
elegante sobre crema supera ampliamente cualquier mínimo. Migrar estos colores vía `config.toml`
resolvería, de paso, dos de los tres incumplimientos de AA detectados en el relevamiento base.

### Espaciado

Esta es la dimensión de mayor fricción con la superficie permitida: el chatbot no expone ningún
token de espaciado vía `theme.*` (todo es runtime fijo de Streamlit), y la escala de elegante
usa valores altos (`--space-6` a `--space-8`, de 4rem a 8rem) como recurso central de identidad.
Aplicar esos valores literalmente al padding entre turnos del chat comería la pantalla en
celular (ver la pista del ticket sobre whitespace vs. densidad del hilo). Solo son razonables,
vía CSS inyectado, los valores bajos/medios de la escala (`--space-4`/`--space-5`, 1.5–2.5rem)
aplicados con moderación a un separador entre mensajes, no a todo el layout.

### Layout

El `layout="centered"` actual ya se alinea conceptualmente con la columna de lectura acotada de
elegante (`--max-width-content` 720px), aunque Streamlit no expone el valor exacto en píxeles.
La mayoría de los tokens de layout de elegante (`--sidebar-width`, `--navbar-height`,
`--max-width-wide`) no aplican: el chatbot no tiene sidebar, no tiene navbar propia y usa un
único ancho centrado, no un layout `"wide"` con grillas.

### Componentes

- **Título + caption del dataset:** con elegante, el `st.title` pasaría a serif (Georgia de
  fallback o Cormorant/Playfair vía `@import`), y el `st.caption` a un tono cálido atenuado
  (`--color-text-muted` #6f665c) en vez del gris azulado actual.
- **Expander de ejemplos:** hoy desaparece tras la primera pregunta; el principio de whitespace
  intencional de elegante ("no rellenar, pero tampoco vaciar de guía") sugiere mantenerlo
  accesible como un expander colapsado permanente, no eliminarlo del todo.
- **Mensaje de usuario (`st.chat_message("user")`):** sin cambio de estructura; el fondo pasaría
  del blanco puro actual al crema de página, sin una superficie diferenciada propia salvo que se
  agregue CSS inyectado sobre el contenedor.
- **Mensaje del asistente (`st.chat_message("assistant")`):** igual que el anterior; es el punto
  donde más rinde un separador de whitespace moderado entre turnos (ver REC-elegante-08).
- **Gráfico (PNG matplotlib: paleta, título, ejes, grilla, figsize):** es el componente con más
  potencial de mejora dentro de la superficie permitida. La paleta `tab10` default deja 4 de 10
  colores por debajo de 3:1 de contraste; una paleta cálida y sobria (negro/dorado/verdes-rojos
  de estado, acordes a la identidad elegante) mejoraría tanto la legibilidad como la coherencia
  visual. El título por f-string sin formato ("sum de X por Y") contradice la sobriedad editorial
  del estilo — se vería más "elegante" capitalizado y traducido ("Suma de X por Y"). El fondo
  blanco de la figura podría pasar a crema (`#f8f5f0`) para integrarse con el resto de la página,
  y el `figsize` fijo sigue siendo una limitación no atribuible a este estilo en particular.
- **Texto de la explicación:** se beneficia directamente del `--line-height-base` generoso
  (1.7) de elegante, que favorece la lectura de una explicación en prosa de 2-4 frases.
- **`st.chat_input`:** el foco dorado oscuro (`--color-focus`) de elegante, aplicado vía CSS
  inyectado sobre `stChatInputTextArea`, daría una señal de foco más marcada que el default del
  navegador, coherente con el énfasis de la ficha `app-interactiva` en "foco visible en todo
  control interactivo".
- **Spinner "Analizando...":** sin cambio funcional; heredaría el `primaryColor` del tema.
- **Avisos (`st.warning` / `st.error`):** ambos mejoran su contraste AA al migrar a los colores
  semánticos de elegante (ver sección Contraste arriba).
- **Contenedor y ancho de página (`layout="centered"`):** conceptualmente compatible con
  `--max-width-content`, sin cambio de layout necesario.
- **Fondo y superficie secundaria:** pasa de blanco/gris azulado a crema/beige cálido vía
  `config.toml`, sin tocar la lógica de la app.

## Recomendaciones

### REC-elegante-01 — Tema base cálido y sobrio (paleta primaria + fondo crema)
- **Qué cambiar:** aplicar `[theme]` en `.streamlit/config.toml` con `backgroundColor="#f8f5f0"`, `primaryColor="#1f1a17"`, `secondaryBackgroundColor="#efe9e0"`, `textColor="#2b2621"`, `base="light"`. Reemplaza el rojo genérico de Streamlit —sin significado semántico hoy— por una paleta cálida y sobria.
- **Archivos:** `.streamlit/config.toml`
- **Esfuerzo:** S
- **Impacto:** productor=medio · evaluador=medio · grafico=ninguno · chat=medio
- **Dimensión:** color
- **Riesgo:** bajo; son opciones de tema soportadas y documentadas, sin selectores frágiles. El fondo crema reduce el contraste "de superficie" entre página y mensajes, que hoy son ambos blancos: revisar legibilidad del hilo tras el cambio.

### REC-elegante-02 — Encabezado serif de fallback (sin cargar fuente web)
- **Qué cambiar:** en `src/chatbot/ui_theme.py`, agregar una regla CSS acotada sobre `data-testid="stHeading"` (el H1 de `st.title`) con `font-family: Georgia, serif`, para diferenciar el título del cuerpo sans-serif sin ningún costo de red.
- **Archivos:** `src/chatbot/ui_theme.py`
- **Esfuerzo:** S
- **Impacto:** productor=bajo · evaluador=medio · grafico=ninguno · chat=ninguno
- **Dimensión:** tipografía
- **Riesgo:** medio; selector `data-testid="stHeading"` verificado contra Streamlit 1.63.0, puede dejar de existir o cambiar de nombre en versiones futuras.

### REC-elegante-03 — Cargar Cormorant Garamond/Playfair Display vía `@import` (evaluar antes de aplicar)
- **Qué cambiar:** sumar un `@import url(...)` de un proveedor de fuentes web dentro del bloque CSS inyectado y aplicar `font-family: "Cormorant Garamond", Georgia, serif` al H1, para lograr la tipografía real del estilo en vez del fallback Georgia.
- **Archivos:** `src/chatbot/ui_theme.py`
- **Esfuerzo:** M
- **Impacto:** productor=bajo · evaluador=bajo · grafico=ninguno · chat=ninguno
- **Dimensión:** tipografía
- **Riesgo:** alto; agrega una request adicional a un CDN externo (latencia de red, FOUT/FOIT), especialmente sensible para un productor con conexión rural — la propia guía de Sue marca esta carga como "fuera del alcance del `tokens.css`" y su costo debe evaluarse antes de sumarla.

### REC-elegante-04 — Resolver el incumplimiento AA del aviso de validación
- **Qué cambiar:** dado que Streamlit deriva `orangeTextColor`/`orangeBackgroundColor` de forma fija (sin una opción de tema independiente para ese aviso puntual), reemplazar en `app.py` el `st.warning` de validación de longitud/vacío por `st.error` (que si cumple AA, 4.58:1), reservando `st.warning` para avisos no críticos.
- **Archivos:** `app.py`
- **Esfuerzo:** S
- **Impacto:** productor=medio · evaluador=bajo · grafico=ninguno · chat=bajo
- **Dimensión:** contraste
- **Riesgo:** bajo; cambia la semántica visual del aviso de "advertencia" a "error" — revisar que el texto siga sonando amable y no alarmista para el productor.

### REC-elegante-05 — Paleta de gráfico cálida y sobria en vez de `tab10`
- **Qué cambiar:** en `src/chatbot/charts.py`, fijar `plt.rcParams["axes.prop_cycle"]` con un ciclo de colores derivado de la paleta elegante (negro cálido, dorado oscuro, verde/rojo de estado) en vez del `tab10` default de matplotlib, del cual 4 de 10 colores no llegan a 3:1 de contraste contra fondo blanco.
- **Archivos:** `src/chatbot/charts.py`
- **Esfuerzo:** M
- **Impacto:** productor=alto · evaluador=medio · grafico=alto · chat=ninguno
- **Dimensión:** color
- **Riesgo:** bajo; con pocas categorías (2-4 lotes/recursos) alcanza sin repetir color, pero si el dataset tiene más categorías que colores definidos en el ciclo hay que verificar el comportamiento de fallback de matplotlib (repite el ciclo).

### REC-elegante-06 — Fondo cálido y título en serif dentro del propio gráfico
- **Qué cambiar:** en `src/chatbot/charts.py`, fijar `fig.patch.set_facecolor("#f8f5f0")` y `ax.set_facecolor("#f8f5f0")`, y `plt.rcParams["font.family"] = "serif"` para el título de la figura, integrando visualmente el PNG con el resto de la página.
- **Archivos:** `src/chatbot/charts.py`
- **Esfuerzo:** S
- **Impacto:** productor=medio · evaluador=medio · grafico=alto · chat=ninguno
- **Dimensión:** color
- **Riesgo:** bajo; el contraste de texto oscuro sobre crema sigue superando ampliamente AA (>13:1); la familia genérica `"serif"` de matplotlib no depende de instalar una fuente nueva en el servidor.

### REC-elegante-07 — Título de gráfico legible y sobrio (capitalizado, sin jerga de agregación cruda)
- **Qué cambiar:** en `src/chatbot/charts.py`, formatear el título de cada tool ("Suma de {y} por {x}" en vez de "sum de {y} por {x}"), acorde a la sobriedad editorial del estilo y a la legibilidad para un público no técnico.
- **Archivos:** `src/chatbot/charts.py`
- **Esfuerzo:** S
- **Impacto:** productor=alto · evaluador=bajo · grafico=alto · chat=ninguno
- **Dimensión:** tipografía
- **Riesgo:** ninguno; no cambia firmas, validaciones ni el `summary` textual que devuelven las tools, solo el texto visual del título de la figura.

### REC-elegante-08 — Separación moderada entre turnos del chat
- **Qué cambiar:** en `src/chatbot/ui_theme.py`, agregar `margin-bottom` moderado (equivalente a `--space-4`, ~1.5rem) sobre el selector `data-testid="stChatMessage"`, dando al hilo una separación visible entre turnos sin llegar a los valores altos (`--space-7`/`--space-8`) de la escala completa de elegante.
- **Archivos:** `src/chatbot/ui_theme.py`
- **Esfuerzo:** S
- **Impacto:** productor=medio · evaluador=bajo · grafico=ninguno · chat=alto
- **Dimensión:** espaciado
- **Riesgo:** medio; en celular, un espaciado demasiado generoso reduce cuántos turnos se ven sin hacer scroll — esta es exactamente la tensión whitespace-vs-densidad señalada en el ticket, por eso se recomienda un valor bajo de la escala (`--space-4`), no el whitespace "completo" del estilo original.

### REC-elegante-09 — Contenedor tipo "card" sutil para el gráfico
- **Qué cambiar:** en `src/chatbot/ui_theme.py`, aplicar un radio pequeño (2–4px, equivalente a `--radius-sm`/`--radius-md`) y una sombra suave (equivalente a `--shadow-sm`) sobre el contenedor `data-testid="stImage"`, para que el gráfico se perciba como una card sobria, acorde al componente "Card" de la guía elegante.
- **Archivos:** `src/chatbot/ui_theme.py`
- **Esfuerzo:** S
- **Impacto:** productor=bajo · evaluador=medio · grafico=medio · chat=ninguno
- **Dimensión:** componentes
- **Riesgo:** medio; selector `data-testid="stImage"` verificado en Streamlit 1.63.0, puede no envolver el `<img>` exactamente igual en distintas resoluciones — revisar en mobile antes de dar por cerrada la recomendación.

### REC-elegante-10 — Mantener los ejemplos accesibles en vez de hacerlos desaparecer
- **Qué cambiar:** en `app.py`, cambiar el expander de ejemplos de `expanded=True` (visible solo antes de la primera pregunta) a un expander colapsado que persista siempre disponible arriba del hilo, coherente con el principio elegante de no vaciar de guía al usuario aunque se privilegie el whitespace.
- **Archivos:** `app.py`
- **Esfuerzo:** S
- **Impacto:** productor=alto · evaluador=bajo · grafico=ninguno · chat=medio
- **Dimensión:** layout
- **Riesgo:** bajo; cambia el comportamiento actual (hoy el expander desaparece del todo tras la primera interacción) — verificar que un expander colapsado persistente no compita visualmente con un historial ya largo.

## Aptitud del estilo para el Chatbot

**Puntaje:** 3/5

La guía de Sue advierte explícitamente que este estilo "no es para herramientas densas de
datos": el chatbot no es un dashboard, pero cada respuesta sí combina un gráfico técnico y una
explicación, lo que lo acerca más a una "herramienta de consulta" que a un portfolio o landing.
Para el **productor**, la sobriedad y la alta legibilidad de contraste (texto/fondo ≈13.8:1,
mejoras concretas de AA en warning/primario) juegan a favor de "leerse con confianza"; el
whitespace generoso, en cambio, compite con la necesidad de ver varios turnos del hilo sin
scroll excesivo en celular — mitigable, pero requiere moderar la escala de espaciado del estilo
"de fábrica" (ver REC-elegante-08). Para el **evaluador** académico, la identidad premium y la
paleta cálida transmiten cuidado visual sin parecer "juguete", aunque no aporta ninguna señal
específica de rigor técnico más allá de lo estético. Para el eje **gráfico**, el estilo mejora
objetivamente el contraste de la paleta actual (`tab10` deja 4/10 colores por debajo de 3:1) y
permite un título más sobrio y legible — este es el punto de mayor ganancia concreta. Para el
eje **chat**, el estilo aporta poco de forma directa salvo un separador de turnos moderado; su
recurso central (whitespace amplio) es el que menos encaja con un hilo conversacional denso.
Dentro de la superficie de HANK-ADR-021, la mayor parte de la paleta y una tipografía serif de
fallback (sin `@import`) son aplicables con esfuerzo bajo y riesgo bajo; la identidad tipográfica
"de verdad" del estilo (Cormorant Garamond/Playfair Display) solo se logra cargando una fuente
web, con el costo de red y el riesgo que eso implica para un público que puede navegar con
conexión limitada — motivo central del puntaje intermedio en vez de uno alto.

## Fuentes leídas

Chatbot (este repo, rutas relativas a la raíz):
- `docs/diseno/00-estado-actual.md`
- `docs/diseno/_TEMPLATE_comparacion.md`
- `app.py`
- `src/chatbot/charts.py`

KB de Sue (solo lectura, ruta absoluta,
`/Users/lreinoso/Asistente/04-Proyectos/sue_generadora_de_paginas_web/`):
- `knowledge/estilos/README.md`
- `knowledge/estilos/elegante/guia.md`
- `knowledge/estilos/elegante/tokens.css`
- `knowledge/diseno-visual.md`
- `knowledge/tipos-pagina/app-interactiva.md`

No se detectaron divergencias entre `app.py`/`src/chatbot/charts.py` (verificación puntual del
código real) y lo relevado en `00-estado-actual.md`.
