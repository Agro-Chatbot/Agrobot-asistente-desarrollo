---
domain: tech
type: reference
proyecto: chatbot
estilo: empresarial
---

# Comparación: estilo empresarial vs Chatbot de datos

## Resumen

El estilo `empresarial` de Sue es claro, conservador y confiable: un solo primario navy
(`#1e40af`), un acento teal reservado a highlights puntuales, una única familia tipográfica,
foco visible obligatorio y componentes (cards, tablas, inputs) con bordes definidos y sombras
sutiles y consistentes. Comunica formalidad institucional — pensado para portales B2B,
intranets y productos financieros/de salud — lo que encaja bien con el evaluador académico de
este proyecto (demo de un TP Integrador), pero exige cuidado para no correrse del objetivo de
que el productor sienta que "le pregunta a un técnico de confianza": una estética demasiado
corporativa puede leerse fría o distante para un usuario rural no técnico. La mayor parte de
sus tokens de color y varios pesos/tamaños tipográficos son aplicables hoy sin fricción vía
`theme.*` de Streamlit (`.streamlit/config.toml`); el resto (foco, sombras, radios finos,
escala de espaciado) solo es alcanzable con el bloque CSS inyectado permitido por HANK-ADR-021, y
una parte (sidebar, navbar, ancho "wide") no aplica porque el chatbot no usa esos patrones de
layout ni está en el alcance de este ticket proponer que los adopte.

## Tokens: Chatbot hoy vs estilo empresarial

| Token | Chatbot (de facto) | empresarial | Delta | Comentario |
|---|---|---|---|---|
| `--color-primary` | `#FF4B4B` | `#1e40af` | distinto | Vía tema (`theme.primaryColor`, `.streamlit/config.toml`). |
| `--color-primary-hover` | — | `#1e3a8a` | no definido | No aplicable en Streamlit: no expone un segundo hex de hover, aplica opacidad dinámica en `:hover`. |
| `--color-primary-contrast` | `#FFFFFF` | `#ffffff` | igual | Vía tema (implícito): Streamlit calcula el texto de botones automáticamente, no es un token independiente. |
| `--color-accent` | — | `#0f766e` | no definido | No aplicable en Streamlit como opción de tema; solo declarable en el CSS inyectado, sin componente que lo consuma hoy (la app no tiene badges). |
| `--color-bg-page` | `#FFFFFF` | `#f4f6f9` | distinto | Vía tema (`theme.backgroundColor`). |
| `--color-bg-surface` | `#FFFFFF` | `#ffffff` | igual | No aplicable en Streamlit como opción de tema propia (widgets sin fondo distinto al de la página); forzable vía CSS inyectado si se quisiera diferenciar. |
| `--color-bg-muted` | `#F0F2F6` | `#e9edf3` | distinto | Vía tema (`theme.secondaryBackgroundColor`); sin uso hoy en ningún componente visible. |
| `--color-text` | `#31333F` | `#1f2937` | distinto | Vía tema (`theme.textColor`). |
| `--color-text-secondary` | `#31333F` @60% | `#4b5563` | distinto | No aplicable como opción de tema directa (Streamlit deriva el gris atenuado de `textColor`); ajustable solo vía CSS inyectado sobre `stCaptionContainer`. |
| `--color-text-muted` | `#31333F` @60% | `#6b7280` | distinto | Mismo caso que `--color-text-secondary`, vía CSS inyectado. |
| `--color-link` | `#0054A3` | `#1d4ed8` | distinto | Vía tema (`theme.linkColor`); sin uso hoy (el chat no muestra links). |
| `--color-border` | — | `#d9dee7` | no definido | Vía CSS inyectado (Streamlit no documenta un hex default para `theme.borderColor`). |
| `--color-border-strong` | — | `#b8c2d1` | no definido | Vía CSS inyectado (`theme.dataframeBorderColor`, sin uso hoy: no hay `st.dataframe`). |
| `--color-focus` | — | `#1e40af` | no definido | Vía CSS inyectado (`:focus-visible` en selectores estables); Streamlit no expone opción de tema para el foco. |
| `--color-success` | `#158237` | `#15803d` | distinto | Vía tema (`theme.greenTextColor`); sin uso actual (no hay `st.success`). |
| `--color-success-bg` | `#E9F9EE` (aprox.) | `#ecfdf3` | distinto | Vía tema (`theme.greenBackgroundColor`); sin uso actual. |
| `--color-warning` | `#E2660C` | `#b45309` | distinto | Vía tema (`theme.orangeTextColor`); usado hoy por `st.warning` (validación de query vacía/larga). |
| `--color-warning-bg` | `#FFF6E9` (aprox.) | `#fffbeb` | distinto | Vía tema (`theme.orangeBackgroundColor`). |
| `--color-error` | `#BD4043` | `#b91c1c` | distinto | Vía tema (`theme.redTextColor`); usado hoy por `st.error` (carga de dataset, `ChartError`/`RuntimeError`). |
| `--color-error-bg` | `#FFEAEA` (aprox.) | `#fef2f2` | distinto | Vía tema (`theme.redBackgroundColor`). |
| `--font-body` | sans-serif (Source Sans, fallback de sistema) | `"Source Sans 3", "Segoe UI", system-ui, sans-serif` | distinto | Vía tema (`theme.font`); cargar Source Sans 3 real exigiría `@import`/`<link>` externo (riesgo de red/rendimiento, ver Tipografía). |
| `--font-heading` | sans-serif (Source Sans, fallback de sistema) | `"Source Sans 3", "Segoe UI", system-ui, sans-serif` | distinto | Vía tema (`theme.headingFont`); mismo condicionamiento que `--font-body`. |
| `--font-mono` | monospace | `Consolas, "Courier New", monospace` | distinto | Vía tema (`theme.codeFont`); sin uso hoy (`st.code` no se usa en la app). |
| `--font-size-sm` | — | `0.875rem` | no definido | Vía CSS inyectado (sin opción de tema para tamaños intermedios). |
| `--font-size-base` | `16px` | `16px` | igual | Vía tema (`theme.baseFontSize`), ambos en 16px por default. |
| `--font-size-lg` | — | `1.125rem` | no definido | Vía CSS inyectado. |
| `--font-size-xl` | — | `1.25rem` | no definido | Vía CSS inyectado (Streamlit fija tamaños de heading por nivel, no expone una escala). |
| `--font-size-2xl` | — | `1.5rem` | no definido | Vía CSS inyectado. |
| `--font-size-3xl` | — | `2rem` | no definido | Parcialmente vía tema (`theme.headingFontSizes` para h1), sin mapeo exacto de escala reutilizable. |
| `--line-height-base` | — | `1.6` | no definido | Vía CSS inyectado (sin opción de tema para line-height de cuerpo). |
| `--line-height-heading` | — | `1.25` | no definido | Vía CSS inyectado. |
| `--font-weight-normal` | `400` | `400` | igual | Vía tema (`theme.baseFontWeight`), ambos 400. |
| `--font-weight-semibold` | `600` | `600` | igual | Vía tema (`theme.headingFontWeights`, h2–h6), ambos 600. |
| `--font-weight-bold` | `700` | `700` | igual | Vía tema (`theme.headingFontWeights`, h1), ambos 700. |
| `--space-1` | — | `0.25rem` | no definido | Vía CSS inyectado (padding/gap puntuales sobre selectores estables). |
| `--space-2` | — | `0.5rem` | no definido | Vía CSS inyectado. |
| `--space-3` | — | `0.75rem` | no definido | Vía CSS inyectado. |
| `--space-4` | — | `1rem` | no definido | Vía CSS inyectado. |
| `--space-5` | — | `1.5rem` | no definido | Vía CSS inyectado. |
| `--space-6` | — | `2rem` | no definido | Vía CSS inyectado. |
| `--space-7` | — | `3rem` | no definido | Vía CSS inyectado. |
| `--space-8` | — | `4rem` | no definido | Vía CSS inyectado. |
| `--max-width-content` | — | `760px` | no definido | Vía layout de `app.py` (`layout="centered"`) + CSS inyectado para acotar el ancho exacto. |
| `--max-width-wide` | — | `1200px` | no definido | No aplicable en Streamlit hoy: la app usa `layout="centered"`, no `"wide"`. |
| `--sidebar-width` | — | `256px` | no definido | No aplicable en Streamlit: la app no usa `st.sidebar`. |
| `--navbar-height` | — | `64px` | no definido | No aplicable en Streamlit: sin navbar propia, solo el header mínimo nativo. |
| `--padding-x-page` | — | `1.5rem` | no definido | Vía CSS inyectado (riesgo: selector de layout interno, sin garantía de estabilidad entre versiones). |
| `--padding-y-page` | — | `2rem` | no definido | Vía CSS inyectado (mismo riesgo). |
| `--radius-sm` | — | `3px` | no definido | Vía tema (`theme.baseRadius: "small"`). |
| `--radius-md` | — | `4px` | no definido | Vía tema (`theme.baseRadius`, default). |
| `--radius-lg` | — | `8px` | no definido | Vía tema (`theme.baseRadius: "large"`). |
| `--radius-pill` | — | `999px` | no definido | Vía tema (`theme.baseRadius: "full"`); sin elementos tipo pill en la UI actual. |
| `--border-width` | — | `1px` | no definido | Vía CSS inyectado. |
| `--shadow-sm` | — | `0 1px 2px rgba(16, 24, 40, 0.06)` | no definido | Vía CSS inyectado (Streamlit no expone sombras). |
| `--shadow-md` | — | `0 4px 12px rgba(16, 24, 40, 0.10)` | no definido | Vía CSS inyectado. |
| `--transition-fast` | — | `200ms ease` | no definido | Vía CSS inyectado (`transition` en reglas de hover/focus). |

## Diferencias por dimensión

### Tipografía

- El estilo empresarial usa una única familia (Source Sans 3, con fallback de sistema), igual
  que el chatbot hoy, que también reduce a una sola familia sans-serif por default de
  Streamlit: coinciden por default, sin fricción.
- Cargar Source Sans 3 de verdad exigiría un `@import`/`<link>` externo, fuera del alcance del
  CSS inyectado (la guía de Sue lo marca como prohibido dentro de `tokens.css`) y con costo de
  red (request adicional, FOUT/FOIT); se recomienda quedarse con el fallback de sistema, que ya
  cumple el espíritu conservador del estilo.
- La escala moderada del estilo (`--font-size-sm` a `--font-size-3xl`, ratio ~1.25–1.33) no
  tiene equivalente configurable en Streamlit: solo expone `baseFontSize` (16px) y tamaños fijos
  por nivel de heading, sin una escala reutilizable — solo aproximable vía CSS inyectado sobre
  `stMarkdownContainer`/`stCaptionContainer`.
- Los tres pesos del estilo (400/600/700) coinciden exactamente con los defaults de Streamlit:
  adoptar este eje del estilo empresarial no requiere ningún cambio.
- El line-height del estilo (1.6 en cuerpo, 1.25 en headings) no tiene opción de tema en
  Streamlit; el beneficio de forzarlo vía CSS es marginal dado que las respuestas del chatbot
  son 2–4 frases cortas, no párrafos largos de lectura.

### Color

- El primario del chatbot hoy (`#FF4B4B`, rojo genérico de Streamlit) no tiene relación con el
  dominio ni con una marca; el navy empresarial (`#1e40af`) comunica formalidad institucional y
  es aplicable directo vía `theme.primaryColor`.
- El acento teal (`--color-accent`) no tiene equivalente hoy: Streamlit no distingue un segundo
  color de marca, y la app no tiene badges ni highlights puntuales que lo consuman — su adopción
  sería solo declarativa en el CSS inyectado, sin efecto visual inmediato.
- El fondo de página pasaría de blanco puro a un gris frío (`#f4f6f9`) vía
  `theme.backgroundColor`; el gris "muted" también cambia (`#F0F2F6` → `#e9edf3`) vía
  `theme.secondaryBackgroundColor`, aunque hoy no se usa en ningún componente visible del
  chatbot (sin sidebar, sin `st.code`).
- Los colores semánticos (éxito/aviso/error) del estilo son todos configurables vía `theme.*`
  (`greenTextColor`, `orangeTextColor`, `redTextColor` y sus `*Background`) y aplican
  directamente a `st.warning`/`st.error`, los dos que la app usa hoy.
- La regla 60-30-10 de la guía empresarial es coherente con el uso que ya hace hoy la app del
  color (predominantemente neutro, primario reservado a interacciones puntuales): adoptar el
  estilo no exige reestructurar proporciones, solo reemplazar los hex.

### Contraste

- El primario del chatbot hoy (`#FF4B4B` sobre blanco, ratio 3.30:1) no cumple AA de texto
  normal (medido en `00-estado-actual.md`); el navy empresarial mejora ese eje: la guía
  documenta ≈8.7:1 para el texto de botón sobre `--color-primary`, y el navy en sí es
  sensiblemente más oscuro que el rojo default.
- El aviso `st.warning` hoy (`#E2660C`/`#FFF6E9`, 3.19:1, no cumple AA) usa un naranja distinto
  al warning empresarial (`#b45309`/`#fffbeb`); Streamlit combina esos hex a través de
  `theme.orangeTextColor`/`orangeBackgroundColor`, por lo que el ratio final dependería de cómo
  Streamlit renderice ese par (no recalculado en este documento, ver REC-empresarial-05).
- El texto muted del estilo (`--color-text-muted`, `#6b7280` sobre `#f4f6f9`) queda justo en el
  límite AA (≈4.5:1, según la guía): en el chatbot debería reservarse solo para el `caption` del
  dataset, nunca para el texto principal de la explicación.
- La guía empresarial exige foco visible (`--color-focus`) en todo control interactivo — hoy el
  chatbot no define ninguno propio y depende enteramente del estilo default del navegador.

### Espaciado

- La escala de espaciado del estilo (múltiplos de 4, `--space-1` a `--space-8`) no tiene
  equivalente configurable en Streamlit: todo el padding/gap interno de los widgets nativos es
  fijo en runtime (JS), sin opción de tema.
- La guía empresarial pide densidad media (`--space-3`/`--space-4` en cards e inputs,
  `--space-6`/`--space-7` entre secciones); el chat de Streamlit ya tiene una separación fija
  entre turnos que solo podría ajustarse con CSS inyectado sobre selectores no garantizados
  entre versiones.
- `--padding-x-page` (1.5rem) / `--padding-y-page` (2rem) del estilo no tienen opción de tema:
  el margen actual de la página lo fija Streamlit según `layout="centered"`, sin un valor
  documentado ni estable para sobrescribir con precisión.

### Layout

- El estilo empresarial reserva `--max-width-content` (760px) para páginas de lectura/formularios
  institucionales y `--max-width-wide` (1200px) para dashboards; el chatbot ya usa
  `layout="centered"` (equivalente conceptual a una columna de lectura), aunque sin un ancho en
  píxeles inspeccionable de forma estática.
- `--sidebar-width` (256px) y `--navbar-height` (64px) no aplican hoy: el chatbot no tiene
  sidebar ni navbar propia, y agregar cualquiera de los dos sería un cambio de layout mayor,
  fuera del espíritu de "sin reescribir la UI" de HANK-ADR-003.
- El tipo de página más cercano de Sue (`app-interactiva`) prioriza justamente foco, transición
  y bordes de input reforzados en el estilo empresarial ("cards con bordes definidos y color de
  marca en botones primarios y badges") — coincide con la naturaleza de "formulario
  conversacional" del `st.chat_input` del chatbot.

### Componentes

- **Título + caption del dataset:** el H1 (`st.title`) mantendría su tamaño/peso actual (que ya
  coincide con `--font-size-3xl`/`--font-weight-bold` del estilo); el `caption` pasaría a
  `--color-text-muted` navy-gris (`#6b7280`) en vez del gris neutro actual, reforzando la
  jerarquía "tamaño > peso > color" que pide la guía.
- **Expander de ejemplos:** el estilo empresarial trataría este bloque como una card sobria —
  borde `--color-border` y fondo `--color-bg-surface` — en vez del contenedor sin borde definido
  que usa Streamlit por default.
- **Mensaje de usuario (`st.chat_message("user")`):** sin cambio estructural; solo el fondo del
  contenedor pasaría del blanco puro actual al `--color-bg-page` gris frío del estilo si se
  ajusta `secondaryBackgroundColor`.
- **Mensaje del asistente (`st.chat_message("assistant")`):** mismo tratamiento; podría además
  distinguirse levemente del mensaje de usuario con `--color-bg-muted`, una separación que hoy
  no existe (deuda visual señalada en `00-estado-actual.md`).
- **Gráfico (PNG matplotlib: paleta, título, ejes, grilla, figsize):** con la paleta empresarial,
  las series usarían navy (`--color-primary`) como color principal y teal (`--color-accent`)
  como secundario, en vez de la paleta `tab10` genérica; el título pasaría de un f-string crudo
  (`"sum de X por Y"`) a una versión capitalizada/traducida ("Suma de X por Y"), y los ejes se
  mantendrían con la tipografía del sistema — coherente con la sobriedad institucional del
  estilo, sin agregar grilla decorativa (la guía no la pide).
- **Texto de la explicación (`st.write`):** el estilo empresarial no cambia el tratamiento de
  cuerpo de texto salvo el color (`--color-text` `#1f2937` en vez de `#31333F`), manteniendo una
  sola jerarquía tipográfica para no competir con el gráfico.
- **`st.chat_input`:** ganaría un anillo de foco visible (`--color-focus` navy) y, si se cambia
  `primaryColor`, el cursor/borde activo pasaría a navy en vez del rojo default — coherente con
  "app-interactiva" de Sue, que prioriza justamente el foco en formularios.
- **Spinner "Analizando...":** hereda `primaryColor`, así que pasaría de rojo a navy sin cambios
  adicionales de código.
- **Avisos (`st.warning` / `st.error`):** tomarían los tonos empresariales de warning/error
  (`#b45309`/`#fffbeb` y `#b91c1c`/`#fef2f2`), coherente con la exigencia de la guía de que los
  estados semánticos sean consistentes en todo el sitio y nunca dependan solo del color (hoy ya
  se acompañan de texto, cumpliendo ese punto).
- **Contenedor y ancho de página (`layout="centered"`):** el ancho quedaría implícitamente más
  cercano al `--max-width-content` institucional (760px) si se decide acotarlo con CSS, aunque
  el layout en sí (`"centered"`) no cambia.
- **Fondo y superficie secundaria:** pasarían del blanco/gris-Streamlit actual al gris frío
  institucional (`#f4f6f9`/`#e9edf3`) definido por el estilo, reforzando la sensación de "panel
  administrativo" propia de este estilo.

## Recomendaciones

### REC-empresarial-01 — Navy institucional como `primaryColor`
- **Qué cambiar:** reemplazar el rojo default (`#FF4B4B`) por el navy empresarial (`#1e40af`) en
  `theme.primaryColor`, para que el spinner, el foco del `chat_input` y cualquier elemento que
  herede `primaryColor` transmitan identidad institucional en vez del rojo genérico de
  Streamlit.
- **Archivos:** `.streamlit/config.toml`
- **Esfuerzo:** S
- **Impacto:** productor=medio · evaluador=alto · grafico=ninguno · chat=medio
- **Dimensión:** color
- **Riesgo:** bajo; es un cambio de configuración estándar de Streamlit, sin afectar código ni
  tests. Verificar el contraste del navy sobre blanco antes de dar por cerrada la mejora.

### REC-empresarial-02 — Fondo gris institucional (`backgroundColor`/`secondaryBackgroundColor`)
- **Qué cambiar:** ajustar `theme.backgroundColor` a `#f4f6f9` y `theme.secondaryBackgroundColor`
  a `#e9edf3`, acercando el fondo de página al gris frío "panel administrativo" del estilo
  empresarial.
- **Archivos:** `.streamlit/config.toml`
- **Esfuerzo:** S
- **Impacto:** productor=bajo · evaluador=medio · grafico=ninguno · chat=bajo
- **Dimensión:** color
- **Riesgo:** bajo; verificar que el contraste de `--color-text` sobre el nuevo fondo siga
  cumpliendo AA (la guía documenta ≈14:1, con margen amplio).

### REC-empresarial-03 — Colores semánticos de aviso/error institucionales
- **Qué cambiar:** mapear `theme.orangeTextColor`/`orangeBackgroundColor` y
  `theme.redTextColor`/`redBackgroundColor` a los tonos empresariales
  (`#b45309`/`#fffbeb`, `#b91c1c`/`#fef2f2`), mejorando el contraste del aviso de query
  inválida/larga (`st.warning`) respecto al 3.19:1 actual que no cumple AA.
- **Archivos:** `.streamlit/config.toml`
- **Esfuerzo:** S
- **Impacto:** productor=alto · evaluador=medio · grafico=ninguno · chat=alto
- **Dimensión:** contraste
- **Riesgo:** bajo; recalcular el ratio final una vez aplicado, porque Streamlit combina el hex
  de texto y de fondo internamente y el resultado exacto no está confirmado en este documento.

### REC-empresarial-04 — Pesos tipográficos consistentes en headings/caption
- **Qué cambiar:** declarar explícitamente `theme.baseFontWeight` (400) y
  `theme.headingFontWeights` (600 h2–h6, 700 h1) en el tema, dejando registrado el contrato de
  pesos del estilo empresarial aunque hoy coincida con el default — evita que un futuro cambio
  de versión de Streamlit lo modifique sin que se note.
- **Archivos:** `.streamlit/config.toml`
- **Esfuerzo:** S
- **Impacto:** productor=bajo · evaluador=medio · grafico=ninguno · chat=bajo
- **Dimensión:** tipografía
- **Riesgo:** bajo; cambio puramente declarativo, sin efecto visual inmediato porque ya coincide
  con el default.

### REC-empresarial-05 — Jerarquía tipográfica reforzada en el `caption` del dataset
- **Qué cambiar:** en el CSS inyectado, aplicar `--font-size-sm` (0.875rem) y
  `--font-weight-semibold` (600) al selector `data-testid="stCaptionContainer"`, para que el
  contexto del dataset se perciba como meta-información secundaria y no compita con el gráfico
  ni con el texto de la explicación.
- **Archivos:** `src/chatbot/ui_theme.py`
- **Esfuerzo:** M
- **Impacto:** productor=medio · evaluador=medio · grafico=ninguno · chat=bajo
- **Dimensión:** tipografía
- **Riesgo:** medio; depende del selector `data-testid="stCaptionContainer"`, verificado contra
  Streamlit 1.63.0 — puede cambiar en versiones futuras (documentar la versión verificada en el
  propio CSS, como pide HANK-ADR-021).

### REC-empresarial-06 — Anillo de foco visible en controles interactivos
- **Qué cambiar:** agregar una regla `:focus-visible` con `--color-focus` (navy) sobre
  `data-testid="stChatInputTextArea"` y `data-testid="stExpander"`, cubriendo la exigencia de la
  guía empresarial de foco visible en todo control interactivo (crítico para usuarios que
  navegan con teclado).
- **Archivos:** `src/chatbot/ui_theme.py`
- **Esfuerzo:** M
- **Impacto:** productor=medio · evaluador=medio · grafico=ninguno · chat=medio
- **Dimensión:** contraste
- **Riesgo:** medio; depende de los selectores `data-testid="stChatInputTextArea"` /
  `"stExpander"`, verificados contra Streamlit 1.63.0 — riesgo de cambio entre versiones.

### REC-empresarial-07 — Separación visual entre turnos del chat
- **Qué cambiar:** aplicar `--color-bg-muted` como fondo alterno del mensaje del asistente
  (`data-testid="stChatMessage"` con `stChatMessageAvatarAssistant`) y un padding interno acorde
  a `--space-3`/`--space-4`, para que el historial de chat distinga visualmente cada turno más
  allá del avatar default — hoy señalado como deuda visual en `00-estado-actual.md`.
- **Archivos:** `src/chatbot/ui_theme.py`
- **Esfuerzo:** M
- **Impacto:** productor=medio · evaluador=bajo · grafico=ninguno · chat=alto
- **Dimensión:** espaciado
- **Riesgo:** medio; selector `data-testid="stChatMessage"` verificado contra Streamlit 1.63.0,
  sin garantía de estabilidad entre versiones; probar que no rompa el avatar ni el layout del
  `st.image`/`st.write` internos.

### REC-empresarial-08 — Acotar el ancho de contenido al institucional (760px)
- **Qué cambiar:** dentro del `layout="centered"` ya usado (sin cambiarlo a `"wide"`), aplicar
  un `max-width: 760px` vía CSS inyectado sobre `data-testid="stMainBlockContainer"`, acercando
  el ancho de lectura al `--max-width-content` de la guía empresarial — mejora la legibilidad en
  notebook, sin afectar la vista en celular (que ya es angosta).
- **Archivos:** `src/chatbot/ui_theme.py`
- **Esfuerzo:** M
- **Impacto:** productor=alto · evaluador=medio · grafico=bajo · chat=alto
- **Dimensión:** layout
- **Riesgo:** medio; selector `data-testid="stMainBlockContainer"` verificado contra Streamlit
  1.63.0 — el ancho exacto de `layout="centered"` no está documentado de forma estable, riesgo
  de cambio entre versiones.

### REC-empresarial-09 — Paleta institucional y títulos legibles en los gráficos
- **Qué cambiar:** en `src/chatbot/charts.py`, reemplazar el color cycle default de matplotlib
  (`tab10`) por una paleta de dos-tres colores derivada de `--color-primary`/`--color-accent`
  (navy/teal, con un tercer tono neutro para series adicionales), y capitalizar/traducir el
  título generado por f-string (ej. `"sum de X por Y"` → `"Suma de X por Y"`), sin tocar firmas,
  validaciones ni el `summary` de las tools.
- **Archivos:** `src/chatbot/charts.py`
- **Esfuerzo:** M
- **Impacto:** productor=alto · evaluador=alto · grafico=alto · chat=ninguno
- **Dimensión:** componentes
- **Riesgo:** bajo; cambio acotado a parámetros visuales de matplotlib (colores, `set_title`),
  verificar que la paleta elegida mantenga ≥3:1 de contraste contra fondo blanco para barras y
  marcadores finos (4 de los 10 colores `tab10` actuales ya no cumplen ese mínimo, según
  `00-estado-actual.md`).

## Aptitud del estilo para el Chatbot

**Puntaje:** 3/5

El estilo empresarial resuelve bien el eje "evaluador": su formalidad institucional, el foco
obligatorio, los estados semánticos consistentes y el contraste alto (varios pares ≥6:1) se
alinean con una demo académica que necesita leerse prolija y previsible. También encaja sin
fricción con la restricción de "sin reescribir la UI" (HANK-ADR-003/HANK-ADR-021): casi todos sus tokens
de color y peso tipográfico son declarativos vía `theme.*` de `.streamlit/config.toml`, sin
depender de una fuente web externa (el propio estilo advierte del costo de cargar Source Sans 3
y su fallback de sistema ya es aceptable). El punto débil es el otro objetivo igual de
importante: el productor rural espera "un técnico de confianza", no un panel administrativo o
un portal B2B — la estética empresarial, aplicada de forma literal (navy + gris frío +
tipografía institucional), puede sentirse más corporativa/distante que cercana, sobre todo si se
llevaran al extremo patrones como cards con bordes marcados en cada mensaje del chat. Aplicado
con moderación (paleta y foco, sin llegar a un layout tipo dashboard/sidebar que no tiene
sentido para un chat de una sola columna), el estilo aporta confianza sin alejar al productor;
llevado a fondo (sidebar, navbar, tablas densas) se aleja del espíritu conversacional simple que
pide `docs/presentaciones/02-propuesta.md`. De ahí un puntaje intermedio: sólido para el eje
evaluador y para la superficie de HANK-ADR-021, pero requiere curaduría deliberada para no perder
calidez con el productor.

## Fuentes leídas

Chatbot (este repo, rutas relativas a la raíz):
- `docs/diseno/00-estado-actual.md`
- `docs/diseno/_TEMPLATE_comparacion.md`
- `app.py`
- `src/chatbot/charts.py`

KB de Sue (solo lectura, rutas absolutas,
`/Users/lreinoso/Asistente/04-Proyectos/sue_generadora_de_paginas_web/`):
- `knowledge/estilos/empresarial/guia.md`
- `knowledge/estilos/empresarial/tokens.css`
- `knowledge/estilos/README.md`
- `knowledge/diseno-visual.md`
- `knowledge/tipos-pagina/app-interactiva.md`
