---
domain: tech
type: reference
proyecto: chatbot
estilo: tecnologico
---

# Comparación: estilo tecnologico vs Chatbot de datos

## Resumen

`tecnologico` es un estilo oscuro, denso, "de consola" (fondo `#0b1020`, acento cian `#22d3ee`,
`--font-mono` para datos), pensado para dashboards técnicos y productos SaaS de infraestructura.
El chatbot hoy corre con el tema claro por defecto de Streamlit (sin `.streamlit/config.toml`,
sin CSS propio) y gráficos matplotlib con fondo blanco. Los dos ejes de fricción concretos de
este estilo contra la superficie real del proyecto (HANK-ADR-021) son: (1) el PNG de matplotlib se
genera hoy con fondo blanco y quedaría como un recuadro claro flotando sobre una página oscura si
solo se cambia el tema de Streamlit sin tocar `charts.py`; y (2) un fondo oscuro exige mayor rigor
de contraste para texto secundario/muted y para el anillo de foco, algo que la propia guía de Sue
señala como "crítico" para este estilo. El resto de la superficie (`config.toml` + un bloque CSS
acotado + `app.py` + parámetros de matplotlib) alcanza para aplicar la paleta y la tipografía sin
reescribir la UI, pero deja fuera casi toda la escala de espaciado/layout de Sue (pensada para
dashboards con sidebar y grillas de tarjetas, que esta app no tiene). El valor concreto para el
productor está en recomendaciones puntuales (paridad de fondo entre chat y gráfico, `--font-mono`
para el caption del dataset, contraste de avisos) más que en adoptar el estilo completo.

## Tokens: Chatbot hoy vs estilo tecnologico

| Token | Chatbot (de facto) | tecnologico | Delta | Comentario |
|---|---|---|---|---|
| `--color-primary` | `#FF4B4B` | `#22d3ee` | distinto | Vía `config.toml` → `[theme] primaryColor`. |
| `--color-primary-hover` | no definido | `#06b6d4` | no definido | Vía CSS inyectado (custom property; Streamlit no expone un segundo hex de tema para el hover del `primaryColor`). |
| `--color-primary-contrast` | `#FFFFFF` | `#0b1020` | distinto | Vía CSS inyectado (Streamlit deriva su propio color de contraste; no hay opción de tema para fijarlo). |
| `--color-accent` | no definido | `#a78bfa` | no definido | Vía CSS inyectado (variable custom sin componente nativo que la consuma; Streamlit no distingue un "acento" del `primaryColor`). |
| `--color-bg-page` | `#FFFFFF` | `#0b1020` | distinto | Vía `config.toml` → `[theme] backgroundColor`. |
| `--color-bg-surface` | `#FFFFFF` (= bg-page, sin superficie propia) | `#141a2e` | distinto | Vía CSS inyectado sobre `data-testid="stChatMessage"` / inputs (Streamlit no tiene una "surface" propia salvo `secondaryBackgroundColor`). |
| `--color-bg-muted` | `#F0F2F6` | `#1c2340` | distinto | Vía `config.toml` → `[theme] secondaryBackgroundColor`. |
| `--color-text` | `#31333F` | `#e6e9f2` | distinto | Vía `config.toml` → `[theme] textColor`. |
| `--color-text-secondary` | `#31333F` @ 60% | `#a5adc4` | distinto | Vía CSS inyectado (Streamlit deriva `grayTextColor` internamente, sin opción de tema directa). |
| `--color-text-muted` | `#31333F` @ 60% (igual a secondary) | `#6f7891` | distinto | Vía CSS inyectado (Sue distingue secondary de muted; Streamlit usa un único tono atenuado). |
| `--color-link` | `#0054A3` | `#22d3ee` | distinto | Vía CSS inyectado sobre selectores de link (Streamlit deriva `linkColor` de `blueTextColor`, sin opción directa). |
| `--color-border` | no definido | `#26304d` | no definido | Vía CSS inyectado (`theme.borderColor` existe pero sin default documentado). |
| `--color-border-strong` | no definido | `#3a4667` | no definido | Vía CSS inyectado; no aplica hoy (la app no muestra `st.dataframe`). |
| `--color-focus` | no definido | `#22d3ee` | no definido | Vía CSS inyectado (`:focus-visible` propio; hoy depende del navegador/Streamlit). |
| `--color-success` | `#158237` | `#34d399` | distinto | Vía `config.toml` → `[theme] greenTextColor` (no usado hoy en la app). |
| `--color-success-bg` | `#E9F9EE` (aprox.) | `#0f2a22` | distinto | Vía `config.toml` → `[theme] greenBackgroundColor` (no usado hoy). |
| `--color-warning` | `#E2660C` | `#fbbf24` | distinto | Vía `config.toml` → `[theme] orangeTextColor`; usado por `st.warning`. |
| `--color-warning-bg` | `#FFF6E9` (aprox.) | `#2d2410` | distinto | Vía `config.toml` → `[theme] orangeBackgroundColor`; usado por `st.warning`. |
| `--color-error` | `#BD4043` | `#f87171` | distinto | Vía `config.toml` → `[theme] redTextColor`; usado por `st.error`. |
| `--color-error-bg` | `#FFEAEA` (aprox.) | `#2d1414` | distinto | Vía `config.toml` → `[theme] redBackgroundColor`; usado por `st.error`. |
| `--font-body` | sans-serif (Source Sans) | `"IBM Plex Sans"` | distinto | Vía `config.toml` → `[theme] font`; sin `@import`/`<link>` cae al fallback `system-ui`. |
| `--font-heading` | sans-serif (Source Sans) | `"Space Grotesk"` | distinto | Vía `config.toml` → `[theme] headingFont`; mismo requisito de carga externa que `--font-body`. |
| `--font-mono` | monospace | `"JetBrains Mono"` | distinto | Vía `config.toml` → `[theme] codeFont`; hoy sin uso (no hay `st.code`) — ver REC-tecnologico-04. |
| `--font-size-sm` | no definido | `0.8125rem` | no definido | No aplicable en Streamlit (sin opción de tema para tamaños intermedios). |
| `--font-size-base` | `16px` | `15px` | distinto | Vía `config.toml` → `[theme] baseFontSize`. |
| `--font-size-lg` | no definido | `1.125rem` | no definido | No aplicable en Streamlit. |
| `--font-size-xl` | no definido (h5 = `1.25rem` fijo) | `1.375rem` | no definido | No aplicable en Streamlit (tamaños de heading fijos por nivel, no una escala reutilizable). |
| `--font-size-2xl` | no definido (h2 = `2.25rem` fijo) | `1.875rem` | no definido | No aplicable en Streamlit. |
| `--font-size-3xl` | no definido (h1 = `2.75rem` fijo) | `2.5rem` | no definido | No aplicable en Streamlit; afecta al único `st.title` de la vista. |
| `--line-height-base` | no definido | `1.55` | no definido | No aplicable en Streamlit (sin opción de tema para line-height de cuerpo). |
| `--line-height-heading` | no definido | `1.15` | no definido | No aplicable en Streamlit. |
| `--font-weight-normal` | `400` | `400` | igual | Vía `config.toml` → `[theme] baseFontWeight` (coincide con el default de Streamlit). |
| `--font-weight-semibold` | `600` | `600` | igual | Vía `config.toml` → `[theme] headingFontWeights` (h2–h6, coincide con el default). |
| `--font-weight-bold` | `700` | `700` | igual | Vía `config.toml` → `[theme] headingFontWeights` (h1, coincide con el default). |
| `--space-1` | no definido | `0.25rem` | no definido | Vía CSS inyectado (parcial, solo en selectores puntuales; sin escala global de tema). |
| `--space-2` | no definido | `0.5rem` | no definido | Vía CSS inyectado (parcial). |
| `--space-3` | no definido | `0.75rem` | no definido | Vía CSS inyectado (parcial). |
| `--space-4` | no definido | `1rem` | no definido | Vía CSS inyectado (parcial). |
| `--space-5` | no definido | `1.25rem` | no definido | Vía CSS inyectado (parcial). |
| `--space-6` | no definido | `1.75rem` | no definido | Vía CSS inyectado (parcial). |
| `--space-7` | no definido | `2.5rem` | no definido | Vía CSS inyectado (parcial). |
| `--space-8` | no definido | `3.5rem` | no definido | Vía CSS inyectado (parcial; todo el padding/gap interno nativo sigue siendo fijo por componente). |
| `--max-width-content` | no definido (`layout="centered"`) | `720px` | no definido | Vía CSS inyectado sobre `data-testid="stMainBlockContainer"` (Streamlit solo expone el modo `centered`/`wide`, no un valor px de tema). |
| `--max-width-wide` | no aplica (`layout="centered"`) | `1280px` | no definido | No aplicable hoy: la app no usa `layout="wide"` ni grillas de tarjetas. |
| `--sidebar-width` | no aplica (sin sidebar) | `260px` | no definido | No aplicable: la app no usa `st.sidebar`. |
| `--navbar-height` | no aplica | `56px` | no definido | No aplicable: Streamlit no tiene navbar propia, solo un header mínimo. |
| `--padding-x-page` | no definido | `1.25rem` | no definido | Vía CSS inyectado sobre `stMainBlockContainer` (selector estable pero no oficial). |
| `--padding-y-page` | no definido | `1.5rem` | no definido | Vía CSS inyectado (ídem). |
| `--radius-sm` | no definido | `4px` | no definido | Vía `config.toml` → `[theme] baseRadius="small"` (Streamlit no documenta el valor px exacto). |
| `--radius-md` | no definido | `8px` | no definido | Vía `config.toml` → `[theme] baseRadius` (default). |
| `--radius-lg` | no definido | `12px` | no definido | Vía `config.toml` → `[theme] baseRadius="large"`. |
| `--radius-pill` | no definido | `999px` | no definido | Vía `config.toml` → `[theme] baseRadius="full"`; sin elementos tipo "pill" en la UI actual. |
| `--border-width` | no definido | `1px` | no definido | No aplicable en Streamlit (sin opción de tema). |
| `--shadow-sm` | no definido | glow cian sutil (`0 0 0 1px rgba(34,211,238,.12)`) | no definido | Vía CSS inyectado (Streamlit no expone sombras vía tema). |
| `--shadow-md` | no definido | sombra oscura (`0 8px 24px rgba(0,0,0,.45)`) | no definido | Vía CSS inyectado; reservado a elementos flotantes que la app no usa hoy (sin modales/dropdowns propios). |
| `--transition-fast` | no definido | `120ms ease-out` | no definido | Vía CSS inyectado (sin opción de tema para duración de transiciones). |

## Diferencias por dimensión

### Tipografía

Chatbot hoy usa una única familia (sans-serif default, "Source Sans") sin distinguir cuerpo de
títulos, tamaño base `16px` y pesos por default (`400`/`600`/`700`, que ya coinciden
numéricamente con `tecnologico`). `tecnologico` declara tres familias: `--font-body` (IBM Plex
Sans) y `--font-heading` (Space Grotesk) para contenido, más `--font-mono` (JetBrains Mono)
reservada a datos/código — dentro del límite de 2 familias de lectura que exige
`diseno-visual.md` (la mono no cuenta como una tercera familia de lectura corrida). El tamaño
base de `tecnologico` (`15px`) es más chico que el actual (`16px`) y que el propio `font-size-base`
de Streamlit; queda dentro del rango 15–17px recomendado, pero en el límite inferior, lo que pesa
en un público que puede estar leyendo desde el celular en exteriores. Ninguna de las dos familias
de texto se carga hoy en el chatbot: adoptarlas implica el mismo trade-off de rendimiento que
señala la propia guía de fuentes de Sue (ver REC-tecnologico-10).

### Color

Es el cambio más grande del estilo: de una paleta clara (`#FFFFFF`/`#31333F`, acento rojo
`#FF4B4B` sin significado semántico) a una paleta oscura de consola (`#0b1020`/`#e6e9f2`, acento
cian `#22d3ee` + violeta `#a78bfa` para highlights puntuales, siguiendo la regla 60-30-10). El
punto de fricción concreto para este proyecto es el gráfico: hoy `charts.py` genera figuras con
fondo blanco (`figure.facecolor`/`axes.facecolor` default de matplotlib) y paleta `tab10`; si se
adopta el tema oscuro de Streamlit sin tocar `charts.py`, el PNG queda como un recuadro blanco
"flotando" dentro de una página oscura — el choque de contraste exacto que señala la pista de
este ticket. `tecnologico` sí resuelve esto de forma consistente en su propia guía (estados
semánticos siempre en par texto+fondo, nunca color solo), lo que da un patrón claro a replicar en
`charts.py` (ver REC-tecnologico-02).

### Contraste

`tecnologico` documenta sus propios pares de contraste (texto principal ~15:1, texto secundario
~7:1, botón primario ~10:1, avisos de error/éxito ≥4.5:1), todos cumpliendo AA salvo
`--color-text-muted` (~4.3:1), que la propia guía marca como "crítico" y restringe a texto grande.
Comparado con el estado actual del chatbot —donde `primaryColor`/fondo (3.30:1) y
`st.warning` (3.19:1) ya fallan AA para texto normal, y `st.error` pasa por muy poco margen
(4.58:1)— adoptar los pares de `tecnologico` mejora el contraste de los avisos si se mapean los
hex exactos de su guía (ver REC-tecnologico-03), pero agrega una restricción nueva que no existe
hoy: vigilar que `--color-text-muted` nunca se use como color de párrafo (ver
REC-tecnologico-06). El fondo oscuro también exige un anillo de foco explícito y visible
(`--color-focus`), porque la pérdida de foco es más difícil de notar sobre un fondo oscuro que
sobre uno claro — hoy el chatbot no define ninguno (ver REC-tecnologico-05).

### Espaciado

El chatbot no expone hoy ninguna escala de espaciado (Streamlit calcula el padding/gap interno en
runtime, sin opción de tema). `tecnologico` sí define una escala compacta (`--space-1` a
`--space-8`, 4px a 56px aprox.), más ajustada que un estilo minimalista, coherente con la
densidad "de consola" que busca. Aplicarla en el chatbot es parcial por naturaleza: solo alcanza
para los pocos selectores estables que Streamlit expone (`stMainBlockContainer`,
`stCaptionContainer`, `stExpander`), no para reconstruir un sistema de espaciado completo dentro
de los componentes nativos de Streamlit, que siguen calculando su propio padding interno.

### Layout

`tecnologico` define tokens de layout pensados para dashboards con sidebar y grillas de tarjetas
(`--max-width-wide` 1280px, `--sidebar-width` 260px, `--navbar-height` 56px), ninguno de los
cuales aplica hoy: el chatbot usa `layout="centered"`, sin `st.sidebar` ni navbar propia. El único
token de layout con correlato real es `--max-width-content` (720px), que podría orientar el ancho
efectivo del contenedor central, aunque Streamlit no expone ese valor como opción de tema (solo el
modo `centered`/`wide`) y requeriría CSS inyectado sobre `stMainBlockContainer` para acotarlo con
precisión.

### Componentes

- **Título + caption del dataset**: el H1 pasaría a `--font-heading` (Space Grotesk) sobre
  `--color-text` claro (`#e6e9f2`) contra el fondo oscuro; el caption es el punto natural para
  `--font-mono`, tratando el nombre del dataset y el conteo de filas/columnas como un dato técnico
  (ver REC-tecnologico-04).
- **Expander de ejemplos**: hoy es un expander plano; con `tecnologico` ganaría `--radius-lg` y un
  `--shadow-sm` (glow cian sutil) para leerse como una card de consola, consistente con el resto
  del estilo (ver REC-tecnologico-08).
- **Mensaje de usuario (`st.chat_message("user")`)**: quedaría sobre `--color-bg-page`
  (`#0b1020`), sin cambio de superficie respecto al fondo.
- **Mensaje del asistente (`st.chat_message("assistant")`)**: es el punto de mayor oportunidad de
  diferenciación: aplicar `--color-bg-surface` (`#141a2e`) le da una separación visual entre
  turnos que hoy no existe, más perceptible en tema oscuro que en el tema claro actual (ver
  REC-tecnologico-07).
- **Gráfico (PNG matplotlib: paleta, título, ejes, grilla, figsize)**: sin ajustar `charts.py`,
  el PNG blanco actual choca directamente con el fondo oscuro de la página; el patrón correcto es
  fondo `--color-bg-surface`, texto/ejes en `--color-text`, y una paleta con buen contraste sobre
  ese fondo oscuro (ver REC-tecnologico-02). El `figsize`/grilla no cambian por el estilo en sí.
- **Texto de la explicación**: hoy hereda el color de cuerpo default; con `tecnologico` pasa a
  `--color-text` (`#e6e9f2`) sobre fondo oscuro, sin cambio de jerarquía tipográfica.
- **`st.chat_input`**: ganaría `--color-bg-surface` como fondo del campo y `--color-focus` (cian)
  como anillo de foco visible al escribir, más notorio que el foco default sobre fondo claro.
- **Spinner "Analizando..."**: heredaría el color de texto/ícono del tema; sin cambio funcional,
  solo de paleta.
- **Avisos (`st.warning` / `st.error`)**: pasan de naranja/rojo sobre fondo claro (uno de ellos
  bajo AA hoy) a los pares oscuros de `tecnologico` (`--color-warning`/`-bg`,
  `--color-error`/`-bg`), que la guía documenta ya calculados ≥4.5:1 (ver REC-tecnologico-03).
- **Contenedor y ancho de página (`layout="centered"`)**: sin cambio de modo; solo cambia el color
  de fondo del contenedor y, opcionalmente, su padding vía `--padding-x-page`/`--padding-y-page`
  (ver REC-tecnologico-09).
- **Fondo y superficie secundaria**: pasa de `#FFFFFF`/`#F0F2F6` (superficie secundaria hoy no
  usada por ningún componente visible) a `#0b1020`/`#1c2340`, con la superficie secundaria ahora
  con más margen de uso real (mensaje del asistente, expander) que en el tema claro actual.

## Recomendaciones

### REC-tecnologico-01 — Tema oscuro vía config.toml (base cian/violeta)
- **Qué cambiar:** Crear `.streamlit/config.toml` con `[theme] base="dark"`, `primaryColor="#22d3ee"`, `backgroundColor="#0b1020"`, `secondaryBackgroundColor="#141a2e"`, `textColor="#e6e9f2"` (fuente: fallback del sistema, ver REC-tecnologico-10).
- **Archivos:** `.streamlit/config.toml`
- **Esfuerzo:** S
- **Impacto:** productor=alto · evaluador=medio · grafico=ninguno · chat=alto
- **Dimensión:** color
- **Riesgo:** cambia el look and feel de toda la app a la vez; obliga a revalidar el contraste de `st.warning`/`st.error` bajo el nuevo tema (ver REC-tecnologico-03) antes de darlo por cerrado.

### REC-tecnologico-02 — Fondo y paleta del gráfico coherentes con el tema oscuro
- **Qué cambiar:** en cada función de `charts.py` (`bar_chart`, `line_chart`, `scatter_plot`, `histogram`, `pie_chart`, `soporte_animal`) fijar `fig.patch.set_facecolor("#141a2e")`, `ax.set_facecolor("#141a2e")` y color de texto/ejes en `#e6e9f2`, para que el PNG no quede como un recuadro blanco sobre la página oscura.
- **Archivos:** `src/chatbot/charts.py`
- **Esfuerzo:** M
- **Impacto:** productor=alto · evaluador=alto · grafico=alto · chat=ninguno
- **Dimensión:** color
- **Riesgo:** hay que aplicarlo de forma consistente en las 6 funciones o el estilo queda parcial; requiere re-chequear el contraste de cada color de la paleta de datos contra el nuevo fondo oscuro (algunos colores de `tab10` ya fallan 3:1 hoy contra blanco, ver `00-estado-actual.md`).

### REC-tecnologico-03 — Mapear los pares de contraste de avisos ya calculados por Sue
- **Qué cambiar:** en `config.toml`, fijar `orangeTextColor`/`orangeBackgroundColor` y `redTextColor`/`redBackgroundColor` a los hex exactos de la guía de `tecnologico` (`#fbbf24`/`#2d2410`, `#f87171`/`#2d1414`), que la guía documenta ya ≥4.5:1, en vez de dejar los defaults de Streamlit (que hoy fallan AA para `st.warning`).
- **Archivos:** `.streamlit/config.toml`
- **Esfuerzo:** S
- **Impacto:** productor=alto · evaluador=medio · grafico=ninguno · chat=medio
- **Dimensión:** contraste
- **Riesgo:** bajo; Streamlit no garantiza documentalmente un mapeo 1:1 exacto entre `orangeTextColor` y el color final renderizado en todas las versiones, conviene verificar visualmente tras el cambio.

### REC-tecnologico-04 — `--font-mono` para el caption del dataset
- **Qué cambiar:** aplicar `font-family: var(--font-mono)` sobre `data-testid="stCaptionContainer"` en el bloque CSS de `ui_theme.py`, para que el nombre del archivo y el conteo de filas/columnas se lean como dato técnico, usando el fallback `ui-monospace, monospace` (sin cargar la fuente remota, ver REC-tecnologico-10).
- **Archivos:** `src/chatbot/ui_theme.py`
- **Esfuerzo:** S
- **Impacto:** productor=bajo · evaluador=medio · grafico=ninguno · chat=ninguno
- **Dimensión:** tipografía
- **Riesgo:** depende del selector `data-testid="stCaptionContainer"`, verificado contra Streamlit 1.63.0; puede cambiar en versiones futuras.

### REC-tecnologico-05 — Anillo de foco visible sobre fondo oscuro
- **Qué cambiar:** agregar `:focus-visible { outline: 2px solid var(--color-focus); }` acotado a `data-testid="stChatInputTextArea"` y al header de `data-testid="stExpander"` en el CSS inyectado, porque sobre fondo oscuro el foco default del navegador es aún menos perceptible (riesgo que la propia guía de este estilo marca como crítico).
- **Archivos:** `src/chatbot/ui_theme.py`
- **Esfuerzo:** S
- **Impacto:** productor=medio · evaluador=bajo · grafico=ninguno · chat=medio
- **Dimensión:** contraste
- **Riesgo:** depende de selectores `data-testid` puntuales, a re-verificar si cambia la versión de Streamlit.

### REC-tecnologico-06 — Restringir `--color-text-muted` a texto grande
- **Qué cambiar:** si se usa `--color-text-muted` (~4.3:1, bajo AA para texto de cuerpo según la propia guía) en el CSS inyectado, limitarlo a texto grande (≥18px) y usar `--color-text-secondary` (~7:1) para cualquier texto de cuerpo estándar (caption, historial de chat).
- **Archivos:** `src/chatbot/ui_theme.py`
- **Esfuerzo:** S
- **Impacto:** productor=medio · evaluador=medio · grafico=ninguno · chat=medio
- **Dimensión:** contraste
- **Riesgo:** bajo; es una restricción de uso al escribir el CSS, no un cambio visual por sí solo, pero evita reintroducir el mismo tipo de falla de contraste que hoy tiene `st.warning` en el tema claro.

### REC-tecnologico-07 — Superficie alterna para el mensaje del asistente
- **Qué cambiar:** aplicar `--color-bg-surface` (`#141a2e`) de fondo al `st.chat_message("assistant")` y dejar `--color-bg-page` en el de usuario, para introducir la separación visual entre turnos que hoy no existe (ver Deuda visual en `00-estado-actual.md`).
- **Archivos:** `src/chatbot/ui_theme.py`
- **Esfuerzo:** M
- **Impacto:** productor=medio · evaluador=bajo · grafico=ninguno · chat=alto
- **Dimensión:** color
- **Riesgo:** ambos mensajes comparten el mismo `data-testid="stChatMessage"` genérico; distinguir usuario de asistente puede requerir anidar por el `data-testid` del avatar (`stChatMessageAvatarUser`/`stChatMessageAvatarAssistant`), un selector más frágil entre versiones de Streamlit.

### REC-tecnologico-08 — Radio y sombra sutil en el expander de ejemplos
- **Qué cambiar:** aplicar `--radius-lg` y `--shadow-sm` (glow cian tenue, ya definido en `tokens.css`) sobre `data-testid="stExpander"`, para que se perciba como una card de consola en vez del expander plano por defecto.
- **Archivos:** `src/chatbot/ui_theme.py`
- **Esfuerzo:** S
- **Impacto:** productor=bajo · evaluador=bajo · grafico=ninguno · chat=ninguno
- **Dimensión:** componentes
- **Riesgo:** depende del selector `stExpander`, a re-verificar si cambia la versión de Streamlit; efecto puramente decorativo, sin riesgo funcional.

### REC-tecnologico-09 — Densidad de padding del contenedor principal
- **Qué cambiar:** aplicar `--padding-x-page`/`--padding-y-page` (más compactos que el default de Streamlit) sobre `data-testid="stMainBlockContainer"`, coherente con la densidad media-alta de este estilo, sin comprometer la separación entre el hilo de chat y el `chat_input` fijo al pie.
- **Archivos:** `src/chatbot/ui_theme.py`
- **Esfuerzo:** S
- **Impacto:** productor=bajo · evaluador=bajo · grafico=ninguno · chat=medio
- **Dimensión:** espaciado
- **Riesgo:** depende del selector `stMainBlockContainer`; en celular, un padding demasiado ajustado puede achicar el área táctil del `chat_input`, conviene probar en viewport angosto antes de aplicarlo.

### REC-tecnologico-10 — No cargar las fuentes remotas del estilo
- **Qué cambiar:** dejar `font="sans serif"` en `config.toml` (fallback del sistema) en vez de intentar cargar `"IBM Plex Sans"`/`"Space Grotesk"`/`"JetBrains Mono"` vía `@import` en el CSS inyectado; el propio `tokens.css` de Sue documenta que cargar tipografías remotas tiene costo de rendimiento (bloqueo de render, requests adicionales, posible FOIT/FOUT) y que el fallback del sistema ya es suficientemente legible.
- **Archivos:** `.streamlit/config.toml`, `src/chatbot/ui_theme.py`
- **Esfuerzo:** S
- **Impacto:** productor=medio · evaluador=ninguno · grafico=ninguno · chat=bajo
- **Dimensión:** tipografía
- **Riesgo:** rendimiento y de red si en el futuro se agrega el `@import` que esta REC recomienda evitar; para un productor rural con conexión potencialmente limitada, el costo de red pesa más que la fidelidad tipográfica exacta al estilo.

## Aptitud del estilo para el Chatbot

**Puntaje:** 2/5

`tecnologico` resuelve bien la legibilidad de datos técnicos (`--font-mono`, contraste alto en
texto principal) y ofrece una paleta con reglas claras de uso (60-30-10, estados siempre en par
texto+fondo), lo que sirve puntualmente al objetivo de "confianza sin tecnicismos" si se aplica
con cuidado en el caption y en algunos metadatos — no en el cuerpo del chat. Pero como estilo
completo choca con los dos objetivos centrales del proyecto (ver `00-estado-actual.md`): (1) un
fondo oscuro y una identidad "de consola" comunican más "herramienta de desarrollador" que
"técnico de confianza" para un productor rural no técnico, y añaden una fricción real de lectura
en exteriores/celular con brillo alto (mayor riesgo de reflejos y de que el usuario baje el brillo
de pantalla, reduciendo aún más el contraste ya ajustado de `--color-text-muted`); y (2) sin tocar
`charts.py`, el PNG de matplotlib con fondo blanco queda visualmente roto sobre una página oscura
— adoptarlo bien exige el cambio en las 6 funciones de graficado (REC-tecnologico-02), no solo un
`config.toml`. Para un evaluador académico el tema oscuro no aporta ni resta rigor a la demo, pero
tampoco refuerza la lectura de "predecible y seguro" (HANK-ADR-003/HANK-ADR-021) mejor que un tema neutro.
El estilo es viable dentro de la superficie de HANK-ADR-021 (no requiere reescribir la UI ni
dependencias nuevas), pero su identidad completa no es la mejor opción para este público; su
mayor valor está en recomendaciones puntuales de contraste y tipografía técnica, no en la adopción
integral del tema oscuro.

## Fuentes leídas

Chatbot (este repo, rutas relativas a la raíz):
- `docs/diseno/00-estado-actual.md`
- `docs/diseno/_TEMPLATE_comparacion.md`
- `app.py` (verificación puntual contra el código real)
- `src/chatbot/charts.py` (verificación puntual contra el código real)

KB de Sue (solo lectura, rutas absolutas,
`/Users/lreinoso/Asistente/04-Proyectos/sue_generadora_de_paginas_web/`):
- `knowledge/estilos/tecnologico/guia.md`
- `knowledge/estilos/tecnologico/tokens.css`
- `knowledge/estilos/README.md`
- `knowledge/diseno-visual.md`
- `knowledge/tipos-pagina/app-interactiva.md`

No se encontraron discrepancias entre `00-estado-actual.md` y el código real (`app.py`,
`src/chatbot/charts.py`): el `figsize` (`(8,5)`/`(7,7)`), los títulos por f-string, la ausencia de
`.streamlit/config.toml`/CSS propio y la secuencia de widgets descripta coinciden con el
relevamiento.
