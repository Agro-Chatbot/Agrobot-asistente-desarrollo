---
domain: tech
type: reference
proyecto: chatbot
estilo: editorial
---

# Comparación: estilo editorial vs Chatbot de datos

## Resumen

El estilo `editorial` de Sue es un tratamiento de revista/lectura larga: fondo crema
(`#fbfaf7`), texto casi negro de altísimo contraste (≈16.7:1), una sola familia serif de cuerpo
(Source Serif 4, 18px, `line-height` 1.65) y una serif display (Playfair Display) reservada a
títulos, con un único acento rojo apagado (`#b3261e`) usado con moderación (regla 60-30-10). Su
propia guía es explícita sobre su encaje: "No para paneles de datos ni apps con mucha
interacción" (`guia.md`, sección "Identidad"), y la ficha de `app-interactiva` aclara que, en
este estilo, los formularios van "sin tratamiento tipográfico display que distraiga de la tarea"
— es decir, el propio estilo recomienda contenerse frente al chatbot, que es justamente una app
interactiva de pregunta-respuesta, no un artículo de lectura larga.

Dicho esto, varios de sus tokens resuelven puntos débiles ya documentados en
`00-estado-actual.md`: el contraste de `st.warning` hoy no cumple AA (3.19:1) y el de
`st.error` cumple por muy poco margen (4.58:1); la paleta `editorial` de alertas
(warning `#8a5a00`/`#fff6df` ≈5.5:1, error `#a3271f`/`#fbeceb` ≈6.4:1) mejora ambos casos con
holgura. La serif de cuerpo, aplicada con moderación, puede favorecer la lectura de párrafos
cortos de la explicación del asistente (el objetivo de "palabras simples" de
`docs/presentaciones/02-propuesta.md`), pero exige cuidado: `layout="centered"` ya angosta la
columna, y la ficha `--max-width-content` (640px) del estilo la angostaría aún más si se
aplicara literalmente. Las recomendaciones de abajo priorizan las piezas de bajo riesgo
(contraste de alertas, fondo/acento vía tema nativo) sobre las de mayor riesgo (tipografía serif
completa, ajustes de layout).

## Tokens: Chatbot hoy vs estilo editorial

| Token | Chatbot (de facto) | editorial | Delta | Comentario |
|---|---|---|---|---|
| `--color-primary` | `#FF4B4B` | `#b3261e` | distinto | Vía `config.toml` (`primaryColor`); replicar también en la paleta matplotlib del gráfico (ver REC-editorial-07) para consistencia entre chat y PNG. |
| `--color-primary-hover` | — (no definido) | `#8f1f18` | no definido | Vía CSS inyectado (`:hover` sobre selectores estables); baja aplicabilidad hoy porque la app no usa `st.button`. |
| `--color-primary-contrast` | `#FFFFFF` | `#ffffff` | igual | Ya coincide (blanco); sin vía necesaria, Streamlit calcula el contraste del botón automáticamente. |
| `--color-accent` | — (no definido) | `#b3261e` | no definido | Vía CSS inyectado si se agrega algún badge/highlight; hoy no hay componente que lo use. |
| `--color-bg-page` | `#FFFFFF` | `#fbfaf7` | distinto | Vía `config.toml` (`backgroundColor`); el cambio de mayor impacto visual del estilo (blanco puro → crema editorial). |
| `--color-bg-surface` | `#FFFFFF` (= bg-page, no definido) | `#ffffff` | no definido | Vía CSS inyectado sobre `stChatMessage`/`stChatInputTextArea` para diferenciar la superficie de la página (hoy el chatbot no separa ambas). |
| `--color-bg-muted` | `#F0F2F6` | `#f1eee8` | distinto | Vía `config.toml` (`secondaryBackgroundColor`); sin uso visible hoy en la app (sin sidebar, sin `st.code`). |
| `--color-text` | `#31333F` | `#1a1a1a` | distinto | Vía `config.toml` (`textColor`); sube el contraste de ≈12.53:1 a ≈16.7:1. |
| `--color-text-secondary` | `#31333F` @ 60% (no expuesto como opción) | `#4a4a4a` | no definido | Vía CSS inyectado sobre `stCaptionContainer` (Streamlit no expone un `theme.*` para el tono secundario). |
| `--color-text-muted` | `#31333F` @ 60% (no expuesto como opción) | `#6b6b6b` | no definido | Vía CSS inyectado; mismo mecanismo que `--color-text-secondary`, sin opción de tema nativa. |
| `--color-link` | `#0054A3` | `#8f1f18` | distinto | Vía CSS inyectado sobre selectores `a` (hoy no hay links visibles en el chat; `config.toml` de HANK-ADR-021 no incluye `linkColor`). |
| `--color-border` | — (no definido) | `#e3dfd6` | no definido | Vía CSS inyectado (filete fino entre metadatos y cuerpo, según la guía editorial). |
| `--color-border-strong` | — (no definido) | `#c9c3b6` | no definido | Vía CSS inyectado sobre `stChatInputTextArea` (borde del input). |
| `--color-focus` | — (no definido) | `#b3261e` | no definido | Vía CSS inyectado (`:focus-visible`); crítico para este estilo, ver guía editorial "Estados e interacción". |
| `--color-success` | `#158237` | `#2f6b3a` | distinto | Vía CSS inyectado sobre `stAlert` (no usado hoy: la app no llama a `st.success`). |
| `--color-success-bg` | `#E9F9EE` (aprox.) | `#eef6ef` | distinto | Vía CSS inyectado; mismo comentario que `--color-success`. |
| `--color-warning` | `#E2660C` | `#8a5a00` | distinto | Vía CSS inyectado sobre `stAlert` (usado hoy por la validación de query vacía/muy larga); sube el contraste de 3.19:1 (no cumple AA) a ≈5.5:1. |
| `--color-warning-bg` | `#FFF6E9` (aprox.) | `#fff6df` | distinto | Vía CSS inyectado; ídem `--color-warning`. |
| `--color-error` | `#BD4043` | `#a3271f` | distinto | Vía CSS inyectado sobre `stAlert` (usado hoy por errores de carga y `ChartError`/`RuntimeError`); sube el contraste de 4.58:1 (límite AA) a ≈6.4:1. |
| `--color-error-bg` | `#FFEAEA` (aprox.) | `#fbeceb` | distinto | Vía CSS inyectado; ídem `--color-error`. |
| `--font-body` | sans-serif (Source Sans) | `"Source Serif 4", Georgia, "Times New Roman", serif` | distinto | Vía `config.toml` (`font`, valor genérico `serif`) + matplotlib (`font.family`) para que texto del chat y etiquetas del gráfico compartan familia. |
| `--font-heading` | sans-serif (Source Sans, hereda de `font`) | `"Playfair Display", Georgia, "Times New Roman", serif` | distinto | Vía CSS inyectado sobre `stHeading` (`config.toml` solo expone `font`, no `headingFont`, dentro de la superficie de HANK-ADR-021). |
| `--font-mono` | monospace | `ui-monospace, SFMono-Regular, Menlo, Consolas, monospace` | distinto | Vía CSS inyectado; sin uso hoy (`st.code` no se llama en la app). |
| `--font-size-sm` | — (no definido) | `0.875rem` | no definido | Vía CSS inyectado sobre `stCaptionContainer`. |
| `--font-size-base` | `16px` | `18px` | distinto | Vía CSS inyectado (`config.toml` no incluye `baseFontSize` en la superficie de HANK-ADR-021, pese a existir como opción nativa de Streamlit). |
| `--font-size-lg` | — (no definido) | `1.125rem` | no definido | Vía CSS inyectado si se necesita un tamaño intermedio (ej. entradilla); sin uso claro hoy en el chatbot. |
| `--font-size-xl` | — (no definido; h5=1.25rem sin token genérico) | `1.5rem` | no definido | Vía CSS inyectado; la app no usa ningún heading de nivel h5. |
| `--font-size-2xl` | — (no definido; h2=2.25rem sin token genérico) | `2rem` | no definido | Vía CSS inyectado; la app no usa ningún heading de nivel h2. |
| `--font-size-3xl` | `2.75rem` (h1, `st.title`) | `2.75rem` | igual | Ya coincide; el `st.title` (H1 único) no necesita cambio de tamaño, solo de familia (ver `--font-heading`). |
| `--line-height-base` | — (no definido) | `1.65` | no definido | Vía CSS inyectado sobre `stMarkdownContainer` (explicación del asistente y mensajes del usuario). |
| `--line-height-heading` | — (no definido) | `1.15` | no definido | Vía CSS inyectado sobre `stHeading`. |
| `--font-weight-normal` | `400` | `400` | igual | Ya coincide; sin vía necesaria. |
| `--font-weight-semibold` | `600` | `600` | igual | Ya coincide; sin vía necesaria. |
| `--font-weight-bold` | `700` | `700` | igual | Ya coincide; sin vía necesaria. |
| `--space-1` | — (no definido) | `0.25rem` | no definido | Vía CSS inyectado; el padding fino de Streamlit se calcula en runtime (JS), riesgo de romper entre versiones. |
| `--space-2` | — (no definido) | `0.5rem` | no definido | Vía CSS inyectado; mismo riesgo que `--space-1`. |
| `--space-3` | — (no definido) | `1rem` | no definido | Vía CSS inyectado. |
| `--space-4` | — (no definido) | `1.5rem` | no definido | Vía CSS inyectado sobre la separación entre turnos del chat. |
| `--space-5` | — (no definido) | `2rem` | no definido | Vía CSS inyectado. |
| `--space-6` | — (no definido) | `3rem` | no definido | Vía CSS inyectado; el mayor salto útil de la escala editorial, para separar el expander de ejemplos del resto. |
| `--space-7` | — (no definido) | `4rem` | no definido | Vía CSS inyectado; poca superficie en una app de una sola columna de chat. |
| `--space-8` | — (no definido) | `6rem` | no definido | No aplicable en Streamlit hoy: no hay secciones largas que requieran ese salto máximo. |
| `--max-width-content` | — (no definido; `layout="centered"` acota sin valor fijo) | `640px` | no definido | Vía `app.py` (`layout="centered"` ya acota el ancho) + CSS inyectado sobre `stMainBlockContainer` si se quisiera fijar el valor exacto; ojo: angostaría aún más un layout ya angosto (ver REC-editorial-09 y "Layout" abajo). |
| `--max-width-wide` | — (no aplica) | `1080px` | no definido | No aplicable: la app usa `layout="centered"`, no `"wide"`. |
| `--sidebar-width` | — (no aplica) | `240px` | no definido | No aplicable: la app no usa `st.sidebar`. |
| `--navbar-height` | — (no aplica) | `56px` | no definido | No aplicable: Streamlit no tiene navbar propia, solo el header mínimo. |
| `--padding-x-page` | — (no definido) | `1.25rem` | no definido | Vía CSS inyectado sobre `stMainBlockContainer`. |
| `--padding-y-page` | — (no definido) | `3rem` | no definido | Vía CSS inyectado; el estilo editorial pide un `padding-y` generoso que refuerza el tono de "artículo" (ver REC-editorial-09). |
| `--radius-sm` | — (no definido) | `2px` | no definido | Vía CSS inyectado sobre `stChatInputTextArea`/`stAlert` (radios discretos; `baseRadius` no está en la superficie de `config.toml` de HANK-ADR-021). |
| `--radius-md` | — (no definido) | `3px` | no definido | Vía CSS inyectado. |
| `--radius-lg` | — (no definido) | `4px` | no definido | Vía CSS inyectado; el estilo editorial evita radios grandes (ver Anti-patrones de `guia.md`), poca aplicabilidad. |
| `--radius-pill` | — (no definido) | `999px` | no definido | No aplicable hoy: la UI del chatbot no tiene elementos tipo badge/pill. |
| `--border-width` | — (no definido) | `1px` | no definido | Vía CSS inyectado (filete fino, 1px). |
| `--shadow-sm` | — (no definido) | `none` | no definido | Vía CSS inyectado; editorial lo fija en `none`, coincide con la ausencia de sombra actual del chatbot. |
| `--shadow-md` | — (no definido) | `0 1px 3px rgba(0, 0, 0, 0.08)` | no definido | Vía CSS inyectado; el estilo editorial evita sombras en cards/botones (ver Anti-patrones), poca aplicabilidad en esta app. |
| `--transition-fast` | — (no definido) | `150ms ease` | no definido | Vía CSS inyectado (150ms ease) sobre `:hover`/`:focus-visible` del `stChatInputTextArea`. |

## Diferencias por dimensión

### Tipografía

El chatbot usa hoy una sola familia sans-serif (Source Sans, heredada del tema default de
Streamlit) para todo: título, caption, mensajes y explicación. El estilo `editorial` propone dos
familias con roles distintos —serif de cuerpo (Source Serif 4, 18px, `line-height` 1.65) y serif
display para títulos (Playfair Display)— respetando el máximo de 2 familias de
`diseno-visual.md`. Para la explicación del asistente (2–4 frases en "palabras simples", el
objetivo central de la propuesta del proyecto) una serif de cuerpo con buen `line-height` puede
favorecer la lectura frase a frase; lo mismo aplica a los mensajes del usuario, que son texto
corrido corto. El salto de 16px a 18px de base también ayuda en celular. La cautela: las fuentes
con nombre (Source Serif 4, Playfair Display) no vienen cargadas en el navegador por defecto —el
propio `guia.md` de Sue documenta esto y advierte del costo de un `@import`/`<link>` web (request
adicional, FOUT/FOIT); sin cargarlas, el resultado real es el fallback (Georgia/Times New Roman),
que ya transmite el carácter serif pero sin la personalidad exacta de las fuentes con nombre. No
aplica a labels de widgets internos de Streamlit (no editables sin tocar el core) ni al texto del
gráfico salvo que se ajuste `matplotlib` por separado (ver Componentes).

### Color

Hoy el `primaryColor` (`#FF4B4B`, rojo default de Streamlit) no tiene relación con el dominio ni
un rol semántico claro, y los colores de alerta (`st.warning`/`st.error`) usan los valores
default del tema, dos de los cuales rozan o no cumplen AA (ver Contraste). `editorial` propone un
único acento rojo apagado (`#b3261e`) reservado a acciones puntuales bajo la regla 60-30-10: 60%
crema/blanco de fondo, 30% texto/bordes neutros, 10% de acento. Es una paleta más sobria y
"terrosa" que puede convivir razonablemente con el dominio forrajero/ganadero (tonos cálidos,
sin estridencia), aunque el estilo no fue diseñado pensando en ese dominio. Los colores
semánticos (éxito/aviso/error) de `editorial` son más apagados que los default de Streamlit pero,
paradójicamente, más legibles (ver Contraste).

### Contraste

`00-estado-actual.md` documenta que `#FF4B4B`/`#FFFFFF` (primary sobre fondo) rinde 3.30:1 (no
cumple AA texto normal), `#E2660C`/`#FFF6E9` (warning) rinde 3.19:1 (no cumple) y
`#BD4043`/`#FFEAEA` (error) rinde 4.58:1 (cumple por muy poco margen). La tabla de contraste de
`editorial` (`guia.md`) reporta ≈16.7:1 para texto de cuerpo, ≈5.5:1 para warning
(`#8a5a00`/`#fff6df`) y ≈6.4:1 para error (`#a3271f`/`#fbeceb`): adoptar estos dos últimos pares
resolvería con holgura las dos alertas que hoy están en el límite o por debajo de AA, sin tocar
la lógica de `st.warning`/`st.error`, solo su color vía CSS inyectado. El texto muted de
`editorial` (`#6b6b6b` sobre `#f1eee8`, ≈4.6:1) queda cerca del límite igual que el
`--color-text-secondary` actual del chatbot (derivado, no expuesto como opción) — ambos casos
deben reservarse a meta-información breve (el `st.caption` del dataset), no a párrafos largos.

### Espaciado

El chatbot no define hoy ninguna escala de espaciado propia: todo el padding/gap interno lo
calcula Streamlit en runtime (JS), sin overrides. `editorial` define una escala completa de 8
pasos (`--space-1` 4px a `--space-8` 6rem) pensada para separar secciones de un artículo largo
con blancos generosos. En una app de chat de una sola columna, la escala completa tiene poca
superficie de aplicación real: los saltos más útiles son los intermedios (`--space-4`/`--space-5`
para separar turnos del historial) y `--padding-y-page` (3rem) para dar aire arriba/abajo del
contenedor principal. Los saltos grandes (`--space-7`/`--space-8`), pensados para "blancos entre
columnas de una revista", no tienen equivalente claro en esta UI.

### Layout

`app.py` ya usa `layout="centered"`, que Streamlit acota a un ancho fijo en runtime sin exponer
el valor exacto como CSS estático ni como opción de tema. `editorial` define
`--max-width-content` en 640px para su columna de lectura — deliberadamente angosta para
maximizar legibilidad de artículos largos. Aplicar ese valor literal sobre
`stMainBlockContainer` angostaría aún más un layout que el propio ticket señala como "ya angosto"
(`layout="centered"`), lo que en celular podría no dejar margen extra. `--max-width-wide`,
`--sidebar-width` y `--navbar-height` no aplican: la app no usa `layout="wide"`, no tiene
sidebar ni navbar propia. La recomendación práctica es no tocar el ancho existente y limitar el
layout a espaciado vertical (`--padding-y-page`) en vez del horizontal.

### Componentes

- **Título + caption del dataset**: el `st.title` (H1) podría tomar `--font-heading` (serif
  display) vía CSS inyectado sobre `stHeading`; el `st.caption` podría usar
  `--color-text-muted`/`--font-size-sm` sobre `stCaptionContainer`, coherente con el uso
  editorial de un tono atenuado para meta-información.
- **Expander de ejemplos**: sin cambio de fondo/borde específico en la guía editorial más allá de
  los tokens genéricos de superficie (`--color-bg-surface`, `--color-border`); podría alinear su
  borde con `--color-border` (`#e3dfd6`) en vez del default sin definir.
- **Mensaje de usuario** (`st.chat_message("user")`): candidato a `--font-body` serif y
  `--line-height-base` (1.65) vía CSS inyectado sobre `stMarkdownContainer` dentro de
  `stChatMessage`.
- **Mensaje del asistente** (`st.chat_message("assistant")`): mismo tratamiento tipográfico que
  el mensaje de usuario; es el texto que más se beneficia de una serif legible, al ser la
  explicación en "palabras simples" que definen los objetivos del proyecto.
- **Gráfico** (PNG matplotlib: paleta, título, ejes, grilla, figsize): la paleta `tab10` default
  (arcoíris, 4 de 10 colores por debajo de 3:1 de contraste) podría reemplazarse por un ciclo
  acotado con el acento editorial (`#b3261e`) más grises/marrones cálidos, coherente con la regla
  de un único acento; el título y los ejes podrían tomar la serif de `--font-body`/`--font-heading`
  si se ajusta `plt.rcParams` o los parámetros de la figura; el fondo de la figura podría pasar de
  blanco a `--color-bg-page` (`#fbfaf7`) para integrarse visualmente con el chat. Nada de esto
  cambia firmas, validaciones ni el `summary` de las tools de `charts.py`.
- **Texto de la explicación** (`st.write`): mismo tratamiento que el mensaje del asistente;
  candidato principal a `--font-body`/`--line-height-base`.
- **`st.chat_input`**: candidato a `--color-border-strong` + `--radius-sm` (borde discreto de
  2px) y `--color-focus` en `:focus-visible`, siguiendo el énfasis editorial en foco visible para
  controles de teclado.
- **Spinner "Analizando..."**: sin token específico en la guía editorial; podría heredar
  `--font-body` si Streamlit expone el texto del spinner en un selector estable (no verificado en
  este ticket).
- **Avisos (`st.warning`/`st.error`)**: candidatos directos a los pares
  `--color-warning`/`--color-warning-bg` y `--color-error`/`--color-error-bg` de `editorial`, que
  mejoran el contraste actual (ver Contraste).
- **Contenedor y ancho de página** (`layout="centered"`): sin cambio recomendado en el ancho
  horizontal (ver Layout); candidato solo a `--padding-y-page` vertical.
- **Fondo y superficie secundaria**: `--color-bg-page` (crema) y `--color-bg-muted` vía
  `config.toml`; `--color-bg-surface` no tiene un uso claro hoy porque el chatbot no distingue
  superficies (sin cards, sin sidebar).

## Recomendaciones

### REC-editorial-01 — Fondo crema y texto de alto contraste vía tema nativo
- **Qué cambiar:** aplicar `backgroundColor = "#fbfaf7"` y `textColor = "#1a1a1a"` en la sección
  `[theme]` de `.streamlit/config.toml`, reemplazando el blanco puro y el gris oscuro default por
  la paleta editorial de mayor contraste (≈16.7:1 vs ≈12.53:1 actual).
- **Archivos:** `.streamlit/config.toml`
- **Esfuerzo:** S
- **Impacto:** productor=alto · evaluador=medio · grafico=ninguno · chat=alto
- **Dimensión:** color
- **Riesgo:** bajo; cambio de tema nativo documentado por Streamlit, sin selectores frágiles.

### REC-editorial-02 — Acento rojo editorial como `primaryColor`
- **Qué cambiar:** `primaryColor = "#b3261e"` en `.streamlit/config.toml`, en lugar del rojo
  default de Streamlit (`#FF4B4B`), reservado a acciones puntuales bajo la regla 60-30-10.
- **Archivos:** `.streamlit/config.toml`
- **Esfuerzo:** S
- **Impacto:** productor=bajo · evaluador=bajo · grafico=ninguno · chat=bajo
- **Dimensión:** color
- **Riesgo:** bajo; el `primaryColor` no se usa hoy en ningún componente visible de la app (no
  hay `st.button`), así que el efecto observable es acotado.

### REC-editorial-03 — Alertas con la paleta de contraste editorial
- **Qué cambiar:** en el CSS inyectado, sobrescribir color de texto/fondo de
  `data-testid="stAlert"` para warning (`#8a5a00`/`#fff6df`, ≈5.5:1) y error
  (`#a3271f`/`#fbeceb`, ≈6.4:1), resolviendo el warning actual que no cumple AA (3.19:1) y el
  error que cumple por muy poco margen (4.58:1).
- **Archivos:** `src/chatbot/ui_theme.py`
- **Esfuerzo:** M
- **Impacto:** productor=alto · evaluador=medio · grafico=ninguno · chat=alto
- **Dimensión:** contraste
- **Riesgo:** medio; `stAlert` no distingue tipo de alerta por un `data-testid` propio (verificar
  el selector interno que separa warning de error tras el cambio, en Streamlit 1.63.0).

### REC-editorial-04 — Serif de cuerpo para el chat
- **Qué cambiar:** `font = "serif"` en `.streamlit/config.toml`, para que la explicación del
  asistente y los mensajes del usuario rendericen con el fallback serif del sistema
  (Georgia/Times New Roman), reforzando la lectura de párrafos cortos.
- **Archivos:** `.streamlit/config.toml`
- **Esfuerzo:** S
- **Impacto:** productor=medio · evaluador=bajo · grafico=ninguno · chat=alto
- **Dimensión:** tipografía
- **Riesgo:** medio; el fallback varía entre navegador/SO y no es idéntico a Source Serif 4 real
  (que requeriría `@import`/`<link>` fuera de la superficie de tokens); no se recomienda cargar
  la fuente web para evitar el costo de rendimiento y red que señala `guia.md`.

### REC-editorial-05 — Serif display solo en el título (`stHeading`)
- **Qué cambiar:** en el CSS inyectado, fijar `font-family` serif display (fallback Georgia) solo
  sobre `data-testid="stHeading"`, diferenciando el `st.title` ("Chatbot de datos") del cuerpo sin
  sumar una tercera familia tipográfica.
- **Archivos:** `src/chatbot/ui_theme.py`
- **Esfuerzo:** S
- **Impacto:** productor=bajo · evaluador=medio · grafico=ninguno · chat=ninguno
- **Dimensión:** tipografía
- **Riesgo:** medio; selector `stHeading` verificado en Streamlit 1.63.0, puede cambiar en
  versiones futuras.

### REC-editorial-06 — Foco visible en el input de chat
- **Qué cambiar:** agregar una regla `:focus-visible` con anillo `#b3261e` sobre
  `data-testid="stChatInputTextArea"` en el CSS inyectado, siguiendo la prioridad de
  accesibilidad de la guía editorial para controles navegados por teclado.
- **Archivos:** `src/chatbot/ui_theme.py`
- **Esfuerzo:** S
- **Impacto:** productor=medio · evaluador=alto · grafico=ninguno · chat=medio
- **Dimensión:** contraste
- **Riesgo:** medio; selector `stChatInputTextArea` verificado en Streamlit 1.63.0, puede cambiar
  entre versiones.

### REC-editorial-07 — Paleta acotada (no `tab10`) en los gráficos
- **Qué cambiar:** en `charts.py`, definir un ciclo de color acotado (rojo editorial + grises/
  marrones cálidos) para `bar_chart`/`line_chart`/`pie_chart` en lugar de la paleta `tab10`
  default, coherente con la regla de un único acento de la guía editorial y evitando los 4
  colores de `tab10` que hoy no llegan a 3:1 de contraste contra fondo blanco.
- **Archivos:** `src/chatbot/charts.py`
- **Esfuerzo:** M
- **Impacto:** productor=alto · evaluador=medio · grafico=alto · chat=ninguno
- **Dimensión:** color
- **Riesgo:** bajo; no cambia firmas, validaciones ni el `summary` de las tools, solo el color
  cycle de matplotlib.

### REC-editorial-08 — Fondo y tipografía del gráfico alineados al chat
- **Qué cambiar:** en `charts.py`, fijar `figure.facecolor`/`axes.facecolor` a `#fbfaf7` y
  `font.family` a una serif del sistema disponible en el servidor, para que el PNG comparta tono
  y familia tipográfica con el chat en vez del blanco/DejaVu Sans default.
- **Archivos:** `src/chatbot/charts.py`
- **Esfuerzo:** S
- **Impacto:** productor=medio · evaluador=bajo · grafico=medio · chat=ninguno
- **Dimensión:** tipografía
- **Riesgo:** medio; matplotlib solo garantiza DejaVu Sans sin fuentes embebidas — una serif del
  sistema (ej. "Georgia") puede no estar instalada en el servidor de despliegue y matplotlib cae
  a un fallback sans-serif sin avisar; verificar disponibilidad en el entorno real antes de
  aplicar.

### REC-editorial-09 — Padding vertical generoso, sin tocar el ancho
- **Qué cambiar:** en el CSS inyectado, aplicar `padding-top`/`padding-bottom` ≈3rem sobre
  `data-testid="stMainBlockContainer"` (equivalente a `--padding-y-page`), separando el título
  del primer mensaje, sin modificar el `max-width` horizontal ya acotado por `layout="centered"`.
- **Archivos:** `src/chatbot/ui_theme.py`
- **Esfuerzo:** S
- **Impacto:** productor=bajo · evaluador=bajo · grafico=ninguno · chat=bajo
- **Dimensión:** espaciado
- **Riesgo:** medio; en celular un padding vertical grande reduce el espacio útil visible para la
  conversación (ver la advertencia del ticket sobre un `layout="centered"` ya angosto, aplicada
  aquí al eje vertical).

### REC-editorial-10 — Caption del dataset en tono muted editorial
- **Qué cambiar:** en el CSS inyectado, aplicar `color: #6b6b6b` (`--color-text-muted`) sobre
  `data-testid="stCaptionContainer"`, coherente con el uso editorial de un tono atenuado para
  meta-información (nombre del archivo, filas, columnas).
- **Archivos:** `src/chatbot/ui_theme.py`
- **Esfuerzo:** S
- **Impacto:** productor=bajo · evaluador=bajo · grafico=ninguno · chat=bajo
- **Dimensión:** color
- **Riesgo:** bajo; selector `stCaptionContainer` estable, cambio cosmético que cumple AA
  (≈5.1:1 sobre el fondo crema propuesto en REC-editorial-01).

## Aptitud del estilo para el Chatbot

**Puntaje:** 2/5

El propio estilo se autolimita: `guia.md` dice literalmente "No para paneles de datos ni apps
con mucha interacción", y la ficha `app-interactiva` pide "sin tratamiento tipográfico display
que distraiga de la tarea" — dos señales directas de que `editorial` no fue pensado para un
chatbot de preguntas y respuestas con gráficos, sino para artículos de lectura larga. Aplicado
literalmente (columna de 640px, escala de espaciado completa, dos familias serif con nombre)
angostaría un `layout="centered"` que el propio relevamiento ya señala como estrecho, y exigiría
cargar fuentes web con el costo de rendimiento que la propia guía advierte evitar. Sin embargo,
tomado de forma selectiva —no como paquete completo— resuelve puntos débiles reales y ya
documentados: sube el contraste de las alertas (`warning`/`error`) por encima de AA con holgura,
ofrece una paleta de gráfico más sobria que la `tab10` default (que hoy tiene 4 colores por
debajo de 3:1), y una serif de cuerpo moderada puede ayudar a la lectura de la explicación en
"palabras simples" que es el objetivo central de la propuesta. Para el evaluador académico, el
cambio es discreto pero no ornamental (mejoras de contraste medibles). Para el eje `chat`
(legibilidad del hilo) el aporte es real si se limita a color y tipografía de cuerpo, sin tocar
layout. Dentro de la superficie de HANK-ADR-021, ninguna recomendación requiere reescribir la UI ni
sumar dependencias; el puntaje bajo refleja el desajuste de identidad del estilo completo con el
tipo de app, no la inviabilidad técnica de aplicar tokens sueltos.

## Fuentes leídas

Chatbot (este repo, rutas relativas a la raíz):
- `docs/diseno/00-estado-actual.md`
- `docs/diseno/_TEMPLATE_comparacion.md`
- `app.py`
- `src/chatbot/charts.py`
- `02-System/decisions/HANK-ADR-003_streamlit_ui.md` (referenciada desde `00-estado-actual.md`)
- `02-System/decisions/HANK-ADR-021_superficie_visual_streamlit.md`

KB de Sue (solo lectura, ruta absoluta,
`/Users/lreinoso/Asistente/04-Proyectos/sue_generadora_de_paginas_web/`):
- `knowledge/estilos/README.md`
- `knowledge/estilos/editorial/guia.md`
- `knowledge/estilos/editorial/tokens.css`
- `knowledge/diseno-visual.md`
- `knowledge/tipos-pagina/app-interactiva.md`
