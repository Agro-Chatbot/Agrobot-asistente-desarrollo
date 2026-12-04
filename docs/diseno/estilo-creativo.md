---
domain: tech
type: reference
proyecto: chatbot
estilo: creativo
---

# Comparación: estilo creativo vs Chatbot de datos

## Resumen

El estilo `creativo` de Sue es expresivo y saturado: primario violeta (`#6d28d9`), acento ámbar
(`#fbbf24`) reservado siempre como fondo de badge/highlight (nunca como texto), fondo cálido
(`#fffdf7`), tipografía display (Fredoka/Poppins) en headings sobre cuerpo neutro (Nunito),
radios grandes (8–24px) y sombras tintadas violeta. Su propia guía es explícita sobre el público
que no debería usarlo: "No para sitios institucionales, financieros ni documentación técnica
densa" — el chatbot se presenta al productor "como si le preguntara a un técnico de confianza",
un registro más cercano a ese perfil sobrio que al de una landing lúdica de producto. La pista
del ticket lo confirma: el color es la fortaleza real de este estilo dentro de la superficie
permitida —paleta de gráficos, acento puntual en el elemento destacado— pero ese mismo color
satura fácilmente y puede distraer del dato o contradecir la lectura de "técnico de confianza".
Los recursos de interacción del estilo (hover con rebote, `--transition-fast` marcada,
`cubic-bezier` lúdico) casi no aplican en Streamlit: se documentan como no aplicables en vez de
forzarlos.

Dentro de la superficie de HANK-ADR-021 (tema `config.toml` limitado a `base`/`primaryColor`/
`backgroundColor`/`secondaryBackgroundColor`/`textColor`/`font` + un bloque CSS inyectado desde
`src/chatbot/ui_theme.py` + layout de `app.py` + parámetros de matplotlib en `charts.py`), la
paleta cromática (violeta/ámbar/cálido) es aplicable con bajo esfuerzo vía `config.toml`; el
acento ámbar y la paleta de gráfico requieren más cuidado porque la propia guía de Sue exige
respetar 60-30-10 y nunca usar el ámbar como texto; la tipografía display "de verdad" (Fredoka/
Poppins) exige `@import` de fuente web, con el costo de red que eso implica para un productor con
conexión rural; los radios grandes y las sombras tintadas solo son aproximables vía CSS inyectado
sobre selectores puntuales, con el riesgo de cambio entre versiones de Streamlit que eso conlleva.

## Tokens: Chatbot hoy vs estilo creativo

| Token | Chatbot (de facto) | creativo | Delta | Comentario |
|---|---|---|---|---|
| `--color-primary` | `#FF4B4B` | `#6d28d9` | distinto | Vía tema `config.toml` (`primaryColor`); reemplaza el rojo genérico de Streamlit por un violeta saturado, más lúdico que el rojo actual pero igual de ajeno al dominio forrajero. |
| `--color-primary-hover` | — | `#5b21b6` | no definido | No aplicable en Streamlit: el hover se deriva automáticamente con opacidad, sin una segunda opción de tema; el "rebote" de hover de la guía creativa tampoco aplica (Streamlit no expone transiciones de tema). |
| `--color-primary-contrast` | `#FFFFFF` | `#ffffff` | igual | Streamlit ya fija texto blanco sobre `primaryColor`; coincide sin cambio necesario. |
| `--color-accent` | — | `#fbbf24` | no definido | No hay opción de tema para un acento secundario; solo emulable vía CSS inyectado sobre selectores puntuales (p.ej. un badge de estado), y siempre como fondo con texto oscuro encima (regla de la guía creativa, nunca como color de texto). |
| `--color-bg-page` | `#FFFFFF` | `#fffdf7` | distinto | Vía tema `config.toml` (`backgroundColor`); pasa de blanco puro a un cálido cremoso, más suave que el blanco pero sin la carga expresiva completa del estilo. |
| `--color-bg-surface` | `#FFFFFF` | `#ffffff` | igual | No aplicable directamente: Streamlit no distingue "superficie" de fondo de página sin CSS inyectado sobre contenedores de `stChatMessage`. |
| `--color-bg-muted` | `#F0F2F6` | `#f3eefc` | distinto | Vía tema `config.toml` (`secondaryBackgroundColor`); hoy no se usa en ningún componente visible de la app (sin sidebar, sin `st.code`). |
| `--color-text` | `#31333F` | `#17111f` | distinto | Vía tema `config.toml` (`textColor`); un negro violáceo más oscuro que el gris azulado actual. |
| `--color-text-secondary` | `#31333F` @ 60% opacidad | `#4b4358` | distinto | No aplicable como opción de tema (Streamlit deriva `grayTextColor` automáticamente); ajustable solo vía CSS inyectado sobre `stCaptionContainer`. |
| `--color-text-muted` | `#31333F` @ 60% opacidad | `#6e6580` | distinto | Mismo mecanismo que el anterior: no aplicable como tema, solo vía CSS inyectado. |
| `--color-link` | `#0054A3` | `#6d28d9` | distinto | Vía tema `config.toml` (`linkColor`); no usado hoy en la UI del chat (no hay links en el historial). |
| `--color-border` | — | `#e6dff5` | no definido | No parte de la superficie HANK-ADR-021 dentro de `config.toml` (solo admite `base`/`primaryColor`/`backgroundColor`/`secondaryBackgroundColor`/`textColor`/`font`); solo ajustable vía CSS inyectado sobre selectores puntuales. |
| `--color-border-strong` | — | `#c9bde6` | no definido | Ídem; no aplica hoy porque la app no usa `st.dataframe`. |
| `--color-focus` | — | `#6d28d9` | no definido | No aplicable como opción de tema; solo vía CSS inyectado con `:focus-visible` sobre selectores conocidos (ej. `stChatInputTextArea`), coherente con el énfasis de la guía creativa en foco visible violeta. |
| `--color-success` | `#158237` | `#15803d` | distinto | Fuera de la superficie HANK-ADR-021 dentro de `config.toml` (no incluye `greenTextColor`); no usado hoy (`st.success` no se llama). |
| `--color-success-bg` | `#E9F9EE` (aprox.) | `#ecfdf3` | distinto | Ídem; no aplicable dentro de la superficie permitida sin CSS inyectado. |
| `--color-warning` | `#E2660C` | `#b45309` | distinto | Fuera de la superficie HANK-ADR-021 dentro de `config.toml`; usado hoy por `st.warning`, cuyo color solo se ajusta cambiando el widget en `app.py` (ver REC-creativo-08), no vía tema. |
| `--color-warning-bg` | `#FFF6E9` (aprox.) | `#fff7e6` | distinto | Ídem. |
| `--color-error` | `#BD4043` | `#b91c1c` | distinto | Fuera de la superficie HANK-ADR-021 dentro de `config.toml`; usado hoy por `st.error`. |
| `--color-error-bg` | `#FFEAEA` (aprox.) | `#fef2f2` | distinto | Ídem. |
| `--font-body` | sans-serif (Source Sans) | `"Nunito", "Segoe UI", system-ui, sans-serif` | distinto | La keyword genérica vía tema `config.toml` (`font="sans serif"`) da el mismo fallback sans; "Nunito" de verdad requeriría `@import` en el CSS inyectado. |
| `--font-heading` | sans-serif (Source Sans) | `"Fredoka", "Poppins", "Segoe UI", system-ui, sans-serif` | distinto | `theme.headingFont` no forma parte de la superficie HANK-ADR-021 dentro de `config.toml`; un peso/tamaño "display" de fallback (sin cargar fuente) solo es aproximable vía CSS inyectado sobre `stHeading`. |
| `--font-mono` | monospace | `"Fira Code", Menlo, Consolas, monospace` | distinto | No usado hoy (la app no llama a `st.code`); fuera de la superficie permitida de `config.toml`. |
| `--font-size-sm` | — | `0.875rem` | no definido | No aplicable en Streamlit: sin escala de tamaños intermedios configurable. |
| `--font-size-base` | `16px` | `16px` | igual | Coinciden en valor absoluto; `theme.baseFontSize` no forma parte de la superficie HANK-ADR-021, así que no hay acción que tomar aquí. |
| `--font-size-lg` | — | `1.25rem` | no definido | No aplicable en Streamlit. |
| `--font-size-xl` | — (h5 ≈ `1.25rem`) | `1.5rem` | no definido | No aplicable como token genérico: Streamlit fija tamaños por nivel de heading, sin escala reutilizable. |
| `--font-size-2xl` | — (h2 = `2.25rem`) | `2.25rem` | no definido | Coincide en valor absoluto con el h2 default de Streamlit, sin relación causal; no es un token configurable. |
| `--font-size-3xl` | — (h1 = `2.75rem`) | `3.25rem` | no definido | El H1 real (`2.75rem`) es más chico que el título display de creativo (`3.25rem`); solo ajustable vía CSS inyectado sobre `stHeading`. |
| `--line-height-base` | — | `1.6` | no definido | No aplicable en Streamlit; ajustable solo vía CSS inyectado sobre `stMarkdownContainer`. |
| `--line-height-heading` | — | `1.1` | no definido | No aplicable en Streamlit; ajustable solo vía CSS inyectado sobre `stHeading` — compacta un título de una sola línea como `st.title`, con poco efecto práctico salvo si el título se hiciera más grande. |
| `--font-weight-normal` | `400` | `400` | igual | Coinciden; fuera de la superficie HANK-ADR-021 de `config.toml` en cualquier caso. |
| `--font-weight-semibold` | `600` | `600` | igual | Coinciden; `theme.headingFontWeights` no forma parte de la superficie permitida. |
| `--font-weight-bold` | `700` | `800` | distinto | El peso 800 de creativo es deliberadamente alto para reforzar el carácter display; solo ajustable vía CSS inyectado sobre `stHeading` (fuera de `config.toml`). |
| `--space-1` | — | `0.25rem` | no definido | No aplicable en Streamlit: sin escala de espaciado en el tema. |
| `--space-2` | — | `0.5rem` | no definido | No aplicable en Streamlit. |
| `--space-3` | — | `0.75rem` | no definido | No aplicable en Streamlit. |
| `--space-4` | — | `1rem` | no definido | Ajustable de forma acotada vía CSS inyectado sobre padding/margin de selectores puntuales (ej. `stChatMessage`). |
| `--space-5` | — | `1.5rem` | no definido | Ídem, solo vía CSS inyectado. |
| `--space-6` | — | `2.5rem` | no definido | Ídem; valor ya alto para el ritmo de un hilo de chat denso. |
| `--space-7` | — | `4rem` | no definido | No aplicable/desaconsejable vía CSS inyectado en un hilo de chat: pensado para separar secciones de un hero o landing, no turnos consecutivos. |
| `--space-8` | — | `6rem` | no definido | Ídem; el whitespace "de impacto" de creativo no encaja con la densidad esperable de un historial de chat en celular. |
| `--max-width-content` | — | `720px` | no definido | Parcialmente vía `layout="centered"` en `app.py` (no fija un valor px exacto); ajuste fino solo vía CSS inyectado sobre `stMainBlockContainer`. |
| `--max-width-wide` | — | `1240px` | no definido | No aplica: la app usa `layout="centered"`, no `"wide"` (creativo lo reserva para heros y grillas de beneficios, ajenos al chatbot). |
| `--sidebar-width` | — | `260px` | no definido | No aplica: la app no usa `st.sidebar`. |
| `--navbar-height` | — | `64px` | no definido | No aplica: Streamlit no tiene una navbar propia, solo un header mínimo. |
| `--padding-x-page` | — | `1.5rem` | no definido | No aplicable en Streamlit (runtime fijo, sin opción de tema); ajustable solo vía CSS inyectado sobre `stMainBlockContainer`. |
| `--padding-y-page` | — | `3rem` | no definido | Ídem, solo vía CSS inyectado; el margen "generoso" de creativo (pensado para heros) debe moderarse para no restar espacio útil al hilo de chat. |
| `--radius-sm` | — | `8px` | no definido | `theme.baseRadius` admite `"small"` sin documentar el valor exacto y no forma parte de la superficie HANK-ADR-021 de `config.toml`; ajuste fino solo vía CSS inyectado. |
| `--radius-md` | — | `16px` | no definido | Fuera de la superficie permitida de `config.toml`; solo vía CSS inyectado sobre selectores puntuales (ej. `stImage`, `stChatMessage`). |
| `--radius-lg` | — | `24px` | no definido | Ídem; el radio grande es parte central de la identidad lúdica del estilo, pero es un valor alto para un contenedor de gráfico técnico. |
| `--radius-pill` | — | `999px` | no definido | Fuera de la superficie permitida; no se observan elementos tipo "pill" en la UI actual del chatbot. |
| `--border-width` | — | `2px` | no definido | No aplicable en Streamlit: sin opción de tema para el grosor de borde. |
| `--shadow-sm` | — | `0 2px 8px rgba(109, 40, 217, 0.12)` | no definido | No aplicable en Streamlit (el tema no expone sombras); solo vía CSS inyectado sobre selectores puntuales, con el tinte violeta característico de creativo. |
| `--shadow-md` | — | `0 12px 32px rgba(109, 40, 217, 0.18)` | no definido | Ídem, solo vía CSS inyectado; pensada para hover (ver nota de no aplicabilidad de hover en Streamlit). |
| `--transition-fast` | — | `200ms cubic-bezier(0.2, 0.8, 0.2, 1)` | no definido | No aplicable en Streamlit: sin opción de tema para duración de transición, y el "rebote sutil" que describe la guía creativa depende de eventos de hover que Streamlit no expone de forma estable — no forzar. |

## Diferencias por dimensión

### Tipografía

Hoy el chatbot usa una única familia sans-serif (Source Sans, default de Streamlit) para todo:
título, caption, mensajes y explicación, sin distinción entre heading y cuerpo. El estilo
creativo define dos familias con roles marcados (Fredoka/Poppins display en headings, Nunito
neutra en cuerpo) y una escala de tamaños con saltos pronunciados (`--font-size-3xl` `3.25rem`,
peso `800`) pensada para dar "impacto inmediato" a un hero o una landing. `theme.headingFont` y
`theme.headingFontWeights` no forman parte de la superficie HANK-ADR-021 dentro de `config.toml`, así
que la única vía real es un ajuste acotado por CSS inyectado sobre `stHeading` (tamaño/peso, sin
cargar la fuente real). Cargar Fredoka/Poppins y Nunito de verdad exige `@import`, con el costo
de red que la propia guía de Sue advierte explícitamente al describir esta misma limitación.

### Color

Esta es la dimensión donde creativo tiene más para ofrecer dentro de la superficie permitida,
y también la de mayor riesgo si se aplica sin cuidado. El violeta primario (`#6d28d9`) reemplaza
un rojo sin significado semántico por otro color igual de ajeno al dominio forrajero/ganadero,
pero más saturado — coherente con "creativo", en tensión con la lectura de "técnico de
confianza" que buscan el productor y el evaluador. El acento ámbar (`#fbbf24`) es la pieza más
delicada: la guía de Sue prohíbe usarlo como texto sobre fondo claro (ratio 1.6:1) y exige
reservarlo como fondo con `--color-text` encima, cubriendo como máximo el 10% del área (regla
60-30-10). Dentro del chatbot, el uso más seguro del acento es puntual: resaltar el elemento más
relevante de un gráfico (la barra o porción de torta que responde la pregunta), no toda la
paleta ni ningún elemento de texto de la UI.

### Contraste

Los pares de texto principal de creativo (texto/fondo ≈18.2:1, texto secundario ≈9.2:1) superan
ampliamente los de facto del chatbot (texto/fondo 12.53:1). El texto muted (`#6e6580` sobre
`#fffdf7`, 5.4:1) cumple AA con margen razonable, aunque más ajustado que el resto — la propia
guía de creativo recomienda reservarlo para meta-información, no para contenido principal. Los
pares semánticos (éxito 4.8:1, aviso 4.7:1, error 5.9:1) mejoran los de facto: el `st.warning`
actual falla AA como texto normal (3.19:1, naranja `#E2660C` sobre `#FFF6E9`), mientras que el
warning de creativo (`#b45309`/`#fff7e6`) rinde 4.7:1, cumpliendo AA por un margen algo mayor.
Ninguno de estos colores semánticos es parte de la superficie HANK-ADR-021 de `config.toml`; la mejora
concreta y alcanzable pasa por cambiar el widget en `app.py` (ver REC-creativo-08), no por el
tema. El punto de mayor ganancia real es la paleta de gráfico: 4 de los 10 colores `tab10`
actuales no llegan a 3:1 contra fondo blanco, y el par violeta/ámbar de creativo, bien elegido,
sí lo hace (ver Recomendaciones).

### Espaciado

Esta es la dimensión de mayor fricción con la superficie permitida y con el propio objetivo del
chatbot: el chatbot no expone ningún token de espaciado vía `theme.*` (todo es runtime fijo de
Streamlit), y la escala alta de creativo (`--space-6` a `--space-8`, de 2.5rem a 6rem) es un
recurso pensado para heros y landings, no para un hilo de chat que debe verse denso en celular.
Aplicar esos valores al padding entre turnos comería la pantalla, exactamente la tensión que
señala la pista del ticket sobre color/saturación vs. legibilidad del dato. Solo son razonables,
vía CSS inyectado, los valores bajos de la escala (`--space-4`/`--space-5`, 1–1.5rem) aplicados
con moderación a un separador entre mensajes.

### Layout

El `layout="centered"` actual ya se alinea conceptualmente con la columna de lectura acotada de
creativo (`--max-width-content` 720px), aunque Streamlit no expone el valor exacto en píxeles.
El resto de los tokens de layout de creativo (`--sidebar-width`, `--navbar-height`,
`--max-width-wide`) no aplican: el chatbot no tiene sidebar, no tiene navbar propia y usa un
único ancho centrado, no un layout `"wide"` con grillas de beneficios ni catálogos de producto —
los casos donde la ficha `app-interactiva` de Sue sitúa el foco de este estilo (foco violeta,
badges de estado en formularios) tampoco tienen equivalente directo, porque el chatbot no usa
formularios más allá del `chat_input`.

### Componentes

- **Título + caption del dataset:** con creativo, el `st.title` ganaría peso/tamaño display
  (vía CSS inyectado sobre `stHeading`, sin cargar fuente) y el `st.caption` pasaría a un tono
  violáceo atenuado (`--color-text-muted` `#6e6580`) en vez del gris azulado actual.
- **Expander de ejemplos:** hoy desaparece tras la primera pregunta; el patrón "Badge" de
  creativo (fondo ámbar, texto oscuro, radio pill) podría usarse para marcar los ejemplos como
  "sugerencias" visualmente destacadas mientras están visibles, sin cambiar cuándo se ocultan.
- **Mensaje de usuario (`st.chat_message("user")`):** sin cambio de estructura; el fondo pasaría
  del blanco puro actual al cálido de página, sin una superficie diferenciada propia salvo CSS
  inyectado sobre el contenedor.
- **Mensaje del asistente (`st.chat_message("assistant")`):** igual que el anterior; es el punto
  donde más rinde un radio grande y una sombra tintada violeta sutil (ver REC-creativo-06).
- **Gráfico (PNG matplotlib: paleta, título, ejes, grilla, figsize):** es el componente con más
  potencial de mejora dentro de la superficie permitida — ver la pista del ticket. La paleta
  `tab10` default deja 4 de 10 colores por debajo de 3:1 de contraste; una paleta violeta/ámbar/
  verdes-rojos de estado, con el acento reservado al elemento más relevante, mejoraría la
  legibilidad sin cubrir más del 10% del área con color saturado. El título por f-string sin
  formato ("sum de X por Y") contradice el carácter "display" e impactante que busca creativo —
  se vería más acorde capitalizado y traducido ("Suma de X por Y"). El fondo blanco de la figura
  podría pasar al cálido de página (`#fffdf7`) para integrarse con el resto de la vista.
- **Texto de la explicación:** se beneficia del `--line-height-base` (1.6) de creativo, similar
  al actual comportamiento default de Streamlit, sin cambio drástico de legibilidad en prosa.
- **`st.chat_input`:** el foco violeta (`--color-focus`) de creativo, aplicado vía CSS inyectado
  sobre `stChatInputTextArea`, da una señal de foco más marcada que el default del navegador —
  sin el "rebote" de hover que la guía sugiere para botones, no aplicable en Streamlit.
- **Spinner "Analizando...":** sin cambio funcional; heredaría el `primaryColor` violeta del
  tema.
- **Avisos (`st.warning` / `st.error`):** ambos mejoran su contraste AA al migrar a los colores
  semánticos de creativo (ver sección Contraste arriba), aunque el cambio real solo es posible
  vía `app.py` (no vía `config.toml`, fuera de la superficie HANK-ADR-021 para esos colores).
- **Contenedor y ancho de página (`layout="centered"`):** conceptualmente compatible con
  `--max-width-content`, sin cambio de layout necesario.
- **Fondo y superficie secundaria:** pasa de blanco/gris azulado a cálido/lila muy claro vía
  `config.toml`, sin tocar la lógica de la app.

## Recomendaciones

### REC-creativo-01 — Tema base violeta y fondo cálido
- **Qué cambiar:** aplicar `[theme]` en `.streamlit/config.toml` con `primaryColor="#6d28d9"`, `backgroundColor="#fffdf7"`, `secondaryBackgroundColor="#f3eefc"`, `textColor="#17111f"`, `base="light"`. Reemplaza el rojo genérico de Streamlit —sin significado semántico hoy— por la identidad violeta/cálida del estilo.
- **Archivos:** `.streamlit/config.toml`
- **Esfuerzo:** S
- **Impacto:** productor=medio · evaluador=medio · grafico=ninguno · chat=medio
- **Dimensión:** color
- **Riesgo:** medio; el violeta saturado es más lúdico que el rojo actual y puede leerse menos "técnico de confianza" para un productor que espera un tono sobrio; validar con el objetivo de la app antes de dar por cerrada la recomendación (ver HANK-TECH-106).

### REC-creativo-02 — Paleta de gráfico violeta/ámbar/verdes de estado en vez de `tab10`
- **Qué cambiar:** en `src/chatbot/charts.py`, fijar `plt.rcParams["axes.prop_cycle"]` con un ciclo de colores derivado de la paleta creativa (violeta primario, ámbar de acento, verdes/rojos de estado) en vez del `tab10` default, del cual 4 de 10 colores no llegan a 3:1 de contraste contra fondo blanco.
- **Archivos:** `src/chatbot/charts.py`
- **Esfuerzo:** M
- **Impacto:** productor=alto · evaluador=medio · grafico=alto · chat=ninguno
- **Dimensión:** color
- **Riesgo:** medio; con muchas categorías (más lotes/recursos que colores del ciclo) el ámbar puede repetirse y perder su función de resaltar; conviene reservarlo para REC-creativo-03 en vez de incluirlo como color "más" del ciclo general.

### REC-creativo-03 — Resaltar en ámbar solo el elemento más relevante del gráfico
- **Qué cambiar:** en `bar_chart` y `pie_chart` (`src/chatbot/charts.py`), colorear en `--color-accent` (`#fbbf24`) únicamente la barra o porción de mayor valor, y el resto en el violeta/paleta neutra de REC-creativo-02, para dirigir la lectura del dato sin cubrir más del 10% del área con color saturado (regla 60-30-10 de la guía creativa).
- **Archivos:** `src/chatbot/charts.py`
- **Esfuerzo:** M
- **Impacto:** productor=alto · evaluador=bajo · grafico=alto · chat=ninguno
- **Dimensión:** color
- **Riesgo:** medio; requiere lógica extra para identificar el elemento a destacar y mantenerla sin cambiar la firma ni el `summary` de las tools; si se aplica a todas las categorías por error, rompe la regla 60-30-10 y compite con la lectura del dato en vez de ayudarla.

### REC-creativo-04 — Título de gráfico legible, capitalizado y sin jerga de agregación cruda
- **Qué cambiar:** en `src/chatbot/charts.py`, formatear el título de cada tool ("Suma de {y} por {x}" en vez de "sum de {y} por {x}"), acorde al carácter display e impactante que busca creativo y a la legibilidad para un público no técnico.
- **Archivos:** `src/chatbot/charts.py`
- **Esfuerzo:** S
- **Impacto:** productor=alto · evaluador=bajo · grafico=alto · chat=ninguno
- **Dimensión:** tipografía
- **Riesgo:** ninguno; no cambia firmas, validaciones ni el `summary` textual que devuelven las tools, solo el texto visual del título de la figura.

### REC-creativo-05 — Fondo del gráfico integrado al tema cálido
- **Qué cambiar:** en `src/chatbot/charts.py`, fijar `fig.patch.set_facecolor("#fffdf7")` y `ax.set_facecolor("#fffdf7")` en las funciones de graficado, integrando visualmente el PNG con el fondo cálido del resto de la página.
- **Archivos:** `src/chatbot/charts.py`
- **Esfuerzo:** S
- **Impacto:** productor=bajo · evaluador=medio · grafico=medio · chat=ninguno
- **Dimensión:** color
- **Riesgo:** bajo; el contraste de texto oscuro (`#17111f`) sobre este fondo cálido sigue superando ampliamente AA (>17:1); verificar que el cambio no quede "desacoplado" si REC-creativo-01 no se aplica a la vez (fondo de página blanco + gráfico cálido se vería inconsistente).

### REC-creativo-06 — Radio grande y sombra tintada violeta en el gráfico y en los mensajes del asistente
- **Qué cambiar:** en `src/chatbot/ui_theme.py`, aplicar `border-radius` equivalente a `--radius-md`/`--radius-lg` (16–24px) y una sombra suave con tinte violeta (equivalente a `--shadow-sm`) sobre los contenedores `data-testid="stImage"` y `data-testid="stChatMessage"`, reforzando la identidad lúdica del estilo sin animación de hover (no aplicable en Streamlit, se omite deliberadamente).
- **Archivos:** `src/chatbot/ui_theme.py`
- **Esfuerzo:** S
- **Impacto:** productor=bajo · evaluador=medio · grafico=medio · chat=medio
- **Dimensión:** componentes
- **Riesgo:** medio; selectores `data-testid="stImage"`/`data-testid="stChatMessage"` verificados en Streamlit 1.63.0, pueden no envolver el contenido exactamente igual en distintas resoluciones o versiones futuras — revisar en mobile antes de dar por cerrada la recomendación.

### REC-creativo-07 — Foco violeta visible en el `chat_input`, sin animación forzada
- **Qué cambiar:** en `src/chatbot/ui_theme.py`, agregar una regla `:focus-visible` con anillo `--color-focus` (`#6d28d9`) sobre `data-testid="stChatInputTextArea"`, dando una señal de foco clara. No se agrega ningún `transition`/rebote de hover: la guía creativa lo sugiere para botones, pero Streamlit no expone eventos de hover de forma estable, así que se marca como no aplicable en vez de forzarlo.
- **Archivos:** `src/chatbot/ui_theme.py`
- **Esfuerzo:** S
- **Impacto:** productor=medio · evaluador=bajo · grafico=ninguno · chat=medio
- **Dimensión:** componentes
- **Riesgo:** medio; selector `data-testid="stChatInputTextArea"` verificado contra Streamlit 1.63.0, puede dejar de existir o cambiar de nombre en versiones futuras.

### REC-creativo-08 — Resolver el incumplimiento AA del aviso de validación
- **Qué cambiar:** dado que `orangeTextColor`/`orangeBackgroundColor` no forman parte de la superficie HANK-ADR-021 dentro de `config.toml`, reemplazar en `app.py` el `st.warning` de validación de longitud/vacío por `st.error` (que sí cumple AA, 4.58:1 de facto), reservando `st.warning` para avisos no críticos si se agregan a futuro.
- **Archivos:** `app.py`
- **Esfuerzo:** S
- **Impacto:** productor=medio · evaluador=bajo · grafico=ninguno · chat=bajo
- **Dimensión:** contraste
- **Riesgo:** bajo; cambia la semántica visual del aviso de "advertencia" a "error" — revisar que el texto siga sonando amable y no alarmista para el productor.

### REC-creativo-09 — Encabezado con peso display de fallback (sin cargar Fredoka/Poppins)
- **Qué cambiar:** en `src/chatbot/ui_theme.py`, agregar una regla CSS acotada sobre `data-testid="stHeading"` (el H1 de `st.title`) con `font-weight: 800` y `line-height: 1.1`, aproximando el carácter "display" de creativo sin ningún costo de red (se mantiene la fuente sans-serif del sistema).
- **Archivos:** `src/chatbot/ui_theme.py`
- **Esfuerzo:** S
- **Impacto:** productor=bajo · evaluador=medio · grafico=ninguno · chat=ninguno
- **Dimensión:** tipografía
- **Riesgo:** medio; selector `data-testid="stHeading"` verificado contra Streamlit 1.63.0, puede dejar de existir o cambiar de nombre en versiones futuras.

## Aptitud del estilo para el Chatbot

**Puntaje:** 2/5

La guía de Sue es explícita: creativo es "para landings de producto, marcas con personalidad,
eventos, apps de consumo y portfolios creativos. No para sitios institucionales, financieros ni
documentación técnica densa". El chatbot no es una landing ni un portfolio: es una herramienta de
consulta de datos donde el productor espera la sobriedad de "un técnico de confianza" y el
evaluador académico juzga rigor, no personalidad de marca. Para el **productor**, el color
saturado y los radios grandes compiten con el objetivo de leerse "sin fricción y con confianza"
— el riesgo señalado explícitamente en la pista del ticket (distraer del dato, contradecir el
registro técnico) es real y no se resuelve del todo dentro de la superficie HANK-ADR-021, aunque sí se
puede mitigar acotando el acento ámbar a un uso puntual (REC-creativo-03). Para el **evaluador**
académico, un tono expresivo puede leerse como menos riguroso que uno sobrio, aunque tampoco resta
funcionalidad ni mide negativamente per se. Para el eje **gráfico**, el estilo sí aporta una
ganancia concreta y acotada: una paleta violeta/ámbar bien elegida mejora el contraste de la
paleta `tab10` actual (4/10 colores por debajo de 3:1) y permite dirigir la lectura del dato
resaltando el elemento más relevante — este es el punto de mayor valor real dentro de la
superficie permitida. Para el eje **chat**, la escala de espaciado alta del estilo (`--space-6` a
`--space-8`) es inaplicable a un hilo denso en celular, y los recursos de interacción (hover con
rebote, `--transition-fast` marcada) no tienen equivalente estable en Streamlit — se documentan
como no aplicables en vez de forzarlos, lo que deja al eje chat con pocas ganancias reales del
estilo. En conjunto, dentro de HANK-ADR-021 hay recomendaciones aprovechables y de bajo riesgo (paleta
de gráfico, título legible, foco visible), pero la identidad central del estilo —saturación,
whitespace de impacto, tipografía display— tensiona con los dos objetivos normativos del proyecto
(confianza sin tecnicismos, previsibilidad), lo que explica un puntaje bajo dentro de la escala.

## Fuentes leídas

Chatbot (este repo, rutas relativas a la raíz):
- `docs/diseno/00-estado-actual.md`
- `docs/diseno/_TEMPLATE_comparacion.md`
- `app.py`
- `src/chatbot/charts.py`

KB de Sue (solo lectura, ruta absoluta,
`/Users/lreinoso/Asistente/04-Proyectos/sue_generadora_de_paginas_web/`):
- `knowledge/estilos/README.md`
- `knowledge/estilos/creativo/guia.md`
- `knowledge/estilos/creativo/tokens.css`
- `knowledge/diseno-visual.md`
- `knowledge/tipos-pagina/app-interactiva.md`

No se detectaron divergencias entre `app.py`/`src/chatbot/charts.py` (verificación puntual del
código real) y lo relevado en `00-estado-actual.md`.
