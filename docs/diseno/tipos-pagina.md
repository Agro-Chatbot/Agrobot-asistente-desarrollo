---
domain: tech
type: reference
proyecto: chatbot
tipo_referencia: app-interactiva
---

# Tipos de página de Sue vs Chatbot de datos

## Resumen

Ninguno de los 7 tipos de página del catálogo de Sue modela una UI de chat sobre un dataset:
todos asumen navegación entre secciones, contenido mayormente estático o una entidad de negocio
con CRUD/carrito/catálogo, y el chatbot es una sola vista continua que responde a una pregunta en
lenguaje natural con un gráfico y una explicación. Se elige **app-interactiva** como tipo de
referencia — no por sus formularios ni su auth, que el chatbot no tiene, sino porque es el único
tipo pensado para una vista que "responde a acciones del usuario en tiempo real, sin recarga",
que es exactamente el modelo de rerun de Streamlit. Se descartan `dashboard` (exige sidebar de
navegación persistente y una grilla de métricas que el chatbot no tiene) y los cinco tipos de
contenido estático (`blog`, `documentacion`, `landing`, `portfolio`, `tienda`), que asumen
navegación entre páginas o un catálogo de entidades, ausentes aquí. Este informe produce 8
recomendaciones (`REC-tipo-01` a `REC-tipo-08`) tomadas de patrones de Card, Badge, Sidebar y
Estado vacío del catálogo de Sue, aplicables dentro de la superficie HANK-ADR-021 sin reescribir la
UI. La sección final deja constancia de que el catálogo de Sue carece de un tipo `chat`/`asistente`
propio, y de que este ticket no crea nada en Sue.

## El chatbot como página

### Layout actual

Una sola vista, una sola columna, `layout="centered"` (`app.py` línea 13), sin `st.sidebar`, sin
navbar propia (solo el header mínimo que Streamlit agrega siempre) y sin ninguna otra página o
ruta. De arriba hacia abajo: título (`st.title`, H1 único), caption del dataset, el hilo de chat
acumulado en `st.session_state.history`, un expander de ejemplos (solo visible antes de la primera
pregunta) y el `st.chat_input` fijo al pie de la vista. No hay concepto de "sección" ni de
"página siguiente": todo ocurre en el mismo scroll vertical, que crece con cada interacción.

### Entidades visibles

- **Dataset** — un único CSV, representado hoy solo por el `st.caption` (`Dataset: {archivo} —
  {filas} filas, {columnas} columnas`).
- **Pregunta** — el texto que escribe el usuario en `st.chat_input`, mostrado como
  `st.chat_message("user")`.
- **Respuesta** — un par gráfico + texto (`st.image` + `st.write`) dentro de
  `st.chat_message("assistant")`; es la única "entidad de negocio" real de la app.
- **Ejemplos** — 4 preguntas sugeridas en Markdown dentro del expander inicial.

### Flujo del usuario

Según `docs/flujo_producto.md`: el usuario carga la página (dataset ya cacheado), lee el caption y,
si es su primera visita, los ejemplos del expander; escribe una pregunta en lenguaje natural;
la app la valida (vacía / > 2000 caracteres) y la muestra como turno de usuario; mientras un
`st.spinner("Analizando...")` corre, el agente llama al LLM dos veces (elegir tool de graficado,
luego explicar el resultado) con hasta un reintento si los parámetros de la tool fallan; al
terminar, aparece el turno del asistente (imagen + texto) y queda persistido en
`st.session_state.history` para sobrevivir a los reruns de Streamlit. No hay mutación de datos
persistente entre sesiones: todo el "estado" vive en memoria de la sesión del navegador.

### Patrones del catálogo de Sue ya presentes de forma implícita

- **Card (por entidad)** — cada turno de `st.chat_message` funciona de facto como una card: un
  bloque autocontenido con avatar + contenido, aunque sin el fondo/borde/radio que
  `catalogo-patrones.md` recomienda para delimitarlo del fondo de página.
- **Form** — `st.chat_input` cumple el rol de un formulario de un solo campo, con validación
  (vacío / longitud) y mensaje de error inline (`st.warning`), como pide `catalogo-patrones.md §
  Form`.
- **Estado vacío** — el expander de ejemplos es, en espíritu, el `empty-state` que
  `catalogo-patrones.md § List / List-item` recomienda para listas sin ítems: orienta al usuario
  antes de la primera interacción. Le falta, sin embargo, permanecer accesible después de la
  primera pregunta (ver Deuda visual en `00-estado-actual.md`).
- **Badge** — no está presente hoy en ningún componente (no hay indicador de estado del dataset ni
  de la respuesta), pero es el patrón más directo para agregar sin romper el layout de una sola
  columna (ver `REC-tipo-03`).

## Matriz de tipos

| Tipo | Cuándo usarlo (ficha) | Layout | Patrones recomendados | Aptitud N/5 | Qué tomar para el chatbot |
|---|---|---|---|---|---|
| app-interactiva | Apps con auth y datos por usuario, formularios y mutaciones desde el cliente, páginas que responden a acciones del usuario en tiempo real sin recarga. | Navbar + `.page-content` centrado en `--max-width-content`, formularios, cards por entidad. | Navbar, Card, Form, Auth, Button, Badge. | 4/5 | El modelo de "responde en tiempo real sin recarga" (= rerun de Streamlit), el `.page-content` centrado (= `layout="centered"`), y Card/Badge para tratar cada turno y el estado del dataset. |
| blog | Bitácora cronológica de posts, SEO/indexación prioritaria, sin auth ni mutaciones. | Nav + columna de lectura + footer; índice de posts y página de post. | Layout de contenido, Navbar, List/List-item. | 1/5 | Nada estructural: el chatbot no tiene posts ni cronología pública; como mucho, el ancho de columna de lectura para el texto de la explicación. |
| dashboard | Panel de gestión con métricas y navegación lateral persistente entre secciones, usuario autenticado. | Sidebar fijo + topbar + grid de stats + tabla, colapsa a una columna <768px. | Sidebar, Stats grid, Badge, List/List-item, Navbar. | 2/5 | El patrón de Sidebar para una ficha de contexto del dataset (`REC-tipo-01`) y la idea de "definir estados empty/loading/error por bloque", ya cubierta en parte por el spinner y los `st.error`. |
| documentacion | Guías/referencia jerárquica, navegación lateral entre páginas + TOC de la página activa, contenido estático versionado. | Topbar + sidebar de secciones + artículo + TOC lateral; colapsa TOC <1024px, sidebar <768px. | Sidebar de documentación, Layout de contenido, TOC. | 2/5 | El criterio de sidebar como "ficha de contexto" persistente (mismo patrón conceptual que dashboard) y la idea de fondo `--color-bg-muted` para diferenciar un panel lateral del área de contenido. |
| landing | Página única de conversión con un CTA claro, contenido breve y estático (hero, beneficios, FAQ). | Navbar + hero + grid de beneficios + CTA banner + FAQ + footer, a `--max-width-wide`. | Navbar, Hero/CTA, Card, FAQ/Accordion. | 1/5 | Poco aplicable: el chatbot no busca conversión ni tiene un CTA único; el expander de ejemplos comparte espíritu con el FAQ (`<details>`/`<summary>`, colapsable sin JS) pero ya está resuelto de forma nativa por `st.expander`. |
| portfolio | Vitrina curada de proyectos en grilla de cards, sin auth, cada proyecto con su ficha. | Nav + grilla de proyectos + footer; índice de cards y ficha de proyecto. | Navbar, Card, Badge, List/List-item. | 1/5 | El tratamiento de Card con metadata en `--color-text-muted` (tamaño pequeño, color secundario) es un buen modelo para los metadatos del dataset, pero no hay "colección de proyectos" que mostrar. |
| tienda | Catálogo de productos con carrito visible, sin checkout real. | Topbar + grilla de catálogo + carrito lateral sticky, colapsa <768px. | Grilla de tarjetas, Product card, Badge, List/List-item, Navbar. | 1/5 | Nada estructural: no hay catálogo de ítems ni acumulación de una selección; el "estado vacío explícito en el carrito" es el mismo principio que el estado vacío del historial de chat. |

## Tipo de referencia

**Elegido: `app-interactiva`.**

### Por qué sí

El rasgo que define a `app-interactiva` en su propia ficha —"páginas que responden a acciones del
usuario en tiempo real, sin recarga"— describe con precisión el modelo de ejecución de Streamlit:
cada interacción (`st.chat_input`) dispara un rerun completo del script que actualiza la vista sin
que el usuario navegue a otra URL. Ningún otro tipo del catálogo define ese comportamiento como su
rasgo central: los cinco tipos de contenido estático (`blog`, `documentacion`, `landing`,
`portfolio`, `tienda`) asumen HTML pre-renderizado en build-time (Eleventy/SSG) y `dashboard`
asume una sesión autenticada con navegación entre secciones. De la ficha de `app-interactiva` se
toma, además, el `.page-content` centrado en un ancho máximo de lectura (equivalente conceptual de
`layout="centered"`, ya en uso) y los patrones Card/Badge/Button para dar tratamiento visual a los
turnos del chat y al contexto del dataset — sin necesitar auth ni mutaciones reales.

### Qué NO se toma de la ficha

- **Auth (login/register)** — el chatbot no tiene usuarios ni sesiones persistentes entre
  visitas; toda la sección "Auth" de la ficha no aplica.
- **Formularios de múltiples campos con validación por campo** — el único "formulario" es
  `st.chat_input`, un campo de texto libre; no hay campos estructurados que validar
  individualmente (`aria-describedby` por campo, etc.).
- **Mutaciones persistentes (crear/editar/eliminar entidades)** — el historial de chat vive en
  `st.session_state`, se pierde al recargar la página; no hay una base de datos ni operaciones
  CRUD sobre una entidad de negocio.

### Por qué NO `dashboard`

`dashboard` exige, como parte de su propia definición, una sidebar de navegación persistente entre
secciones relacionadas y una grilla de métricas (stats grid) como bloque principal de la vista. El
chatbot no tiene secciones: es una sola tarea (preguntar sobre el dataset) sin nada entre lo que
navegar, y no expone métricas propias del usuario (no hay "mi actividad" que resumir en números).
Se toma igualmente de `dashboard` el patrón de Sidebar para una ficha de contexto del dataset
(`REC-tipo-01`), pero como un widget aislado dentro de `app.py`, no como el layout estructural
completo de dos columnas que define al tipo.

### Aptitud comparada

`app-interactiva` puntúa 4/5 en la matriz porque es el único tipo cuyo rasgo definitorio (rerun
sin recarga) coincide con el mecanismo real de Streamlit; el resto de la ficha (auth, CRUD,
formularios estructurados) simplemente no aplica y se descarta sin conflicto. Los demás tipos
puntúan entre 1/5 y 2/5 porque su rasgo definitorio —contenido estático indexable, catálogo de
ítems, navegación jerárquica— no tiene ningún equivalente en una vista de una sola tarea como el
chatbot.

## Recomendaciones

### REC-tipo-01 — Sidebar con ficha del dataset
- **Qué cambiar:** mover el contexto del dataset del `st.caption` a un `st.sidebar` con nombre del
  archivo, filas, columnas y (si existe) el rango de fechas del dataset, siguiendo el patrón
  "Sidebar / layout de dashboard" (`catalogo-patrones.md`): navegación/contexto persistente
  separado del contenido principal, aunque aquí sin navegación entre secciones, solo como panel
  de referencia fijo.
- **Archivos:** `app.py`
- **Esfuerzo:** S
- **Impacto:** productor=medio, evaluador=alto, grafico=ninguno, chat=bajo
- **Dimensión:** layout
- **Riesgo:** en pantallas angostas (celular) Streamlit colapsa el sidebar detrás de un toggle, lo
  que puede esconder el contexto del dataset a un usuario que no lo abre; conviene dejar el
  caption breve también en el cuerpo principal como respaldo.

### REC-tipo-02 — Ejemplos de preguntas como cards persistentes
- **Qué cambiar:** reemplazar el expander de ejemplos (que desaparece tras la primera pregunta) por
  un bloque de cards breves con cada pregunta sugerida, visible en una sección plegable pero
  accesible en cualquier momento (no solo al inicio), siguiendo el patrón "Card (por entidad)":
  unidad autocontenida con la acción disponible sobre ella (en este caso, copiar/reusar la
  pregunta).
- **Archivos:** `app.py`
- **Esfuerzo:** M
- **Impacto:** productor=alto, evaluador=medio, grafico=ninguno, chat=bajo
- **Dimensión:** componentes
- **Riesgo:** Streamlit no tiene un widget nativo de "insertar texto en el chat_input al hacer
  clic"; sin JS custom, la card solo puede mostrar el texto de ejemplo para copiar a mano, no
  autocompletar el input — hay que fijar esa expectativa antes de implementar.

### REC-tipo-03 — Badge de estado junto al título del dataset
- **Qué cambiar:** agregar un badge pill corto (ej. "Dataset cargado" / número de filas) junto al
  título o en el sidebar, siguiendo "Badge / estado" de `catalogo-patrones.md`: texto breve,
  `border-radius` tipo pill, nunca como único portador de significado (acompañado de texto, no
  solo color).
- **Archivos:** `src/chatbot/ui_theme.py`, `app.py`
- **Esfuerzo:** S
- **Impacto:** productor=bajo, evaluador=medio, grafico=ninguno, chat=ninguno
- **Dimensión:** componentes
- **Riesgo:** bajo; requiere el bloque CSS inyectado de `ui_theme.py` para el estilo pill, ya que
  Streamlit no tiene un widget de badge nativo — depende del selector `data-testid` elegido para
  envolver el texto, sujeto a cambio entre versiones de Streamlit.

### REC-tipo-04 — Jerarquía tipográfica título/caption reforzada
- **Qué cambiar:** aplicar el principio de `dashboard` ("la métrica más importante primero y con
  mayor tamaño visual") al encabezado: mantener el `st.title` como único H1 grande, y reducir
  explícitamente el tamaño/peso del caption o de la ficha del sidebar para que la jerarquía se
  perciba sin leer, en vez de que ambos compartan un tratamiento tipográfico similar como hoy.
- **Archivos:** `src/chatbot/ui_theme.py`
- **Esfuerzo:** S
- **Impacto:** productor=medio, evaluador=bajo, grafico=ninguno, chat=ninguno
- **Dimensión:** tipografía
- **Riesgo:** depende del selector `data-testid="stCaptionContainer"` (o el de la ficha si se
  mueve al sidebar), verificado en Streamlit 1.63.0; sujeto a cambio entre versiones.

### REC-tipo-05 — Ancho de contenedor y del gráfico coherentes
- **Qué cambiar:** siguiendo el `.page-content` centrado de `app-interactiva` (ancho acotado a
  `--max-width-content`), verificar que `st.image` use `use_container_width=True` para que el
  gráfico responda al ancho real del contenedor centrado en vez de un tamaño fijo en píxeles, y
  así se lea correctamente tanto en notebook como en celular.
- **Archivos:** `app.py`
- **Esfuerzo:** S
- **Impacto:** productor=alto, evaluador=medio, grafico=alto, chat=ninguno
- **Dimensión:** layout
- **Riesgo:** bajo; `figsize`/`dpi` de `charts.py` siguen siendo fijos (fuera de esta REC), por lo
  que el gráfico se reescala pero no se regenera con una proporción distinta según el viewport.

### REC-tipo-06 — Estado vacío diseñado más allá del expander
- **Qué cambiar:** siguiendo "List / List-item" (`empty-state` explícito) y la práctica de
  `dashboard` de "definir estados empty/loading/error para cada bloque de datos", diseñar una
  pantalla de bienvenida más completa que el expander actual (ej. explicar en 1-2 frases qué puede
  preguntar el usuario y qué tipo de respuesta va a recibir), y mantenerla accesible via un botón
  o expander colapsado incluso después de la primera pregunta, en vez de desaparecer del todo.
- **Archivos:** `app.py`
- **Esfuerzo:** M
- **Impacto:** productor=alto, evaluador=bajo, grafico=ninguno, chat=medio
- **Dimensión:** componentes
- **Riesgo:** agregar contenido permanente compite por espacio vertical con el historial de chat en
  sesiones largas; conviene que quede colapsado por defecto tras la primera pregunta, no expandido.

### REC-tipo-07 — Separación visual entre turnos del chat como card
- **Qué cambiar:** dar a cada `st.chat_message` un tratamiento de card liviano (fondo
  `--color-bg-surface`/borde sutil o, alternativamente, solo más espacio vertical entre turnos),
  siguiendo "Card (por entidad)" de `catalogo-patrones.md`: unidad autocontenida delimitada del
  fondo de página, sin sobrecargarla de elementos.
- **Archivos:** `src/chatbot/ui_theme.py`
- **Esfuerzo:** S
- **Impacto:** productor=medio, evaluador=bajo, grafico=ninguno, chat=alto
- **Dimensión:** espaciado
- **Riesgo:** depende del selector `data-testid="stChatMessage"`, verificado en Streamlit 1.63.0;
  sujeto a cambio entre versiones del framework.

### REC-tipo-08 — `page_icon` para la identidad de la pestaña
- **Qué cambiar:** definir un `page_icon` en `st.set_page_config` (ej. un emoji relacionado al
  dominio forrajero/ganadero, como 🌾 o 🐄) en vez del ícono genérico de Streamlit, siguiendo la
  práctica general de identidad de página (`buenas-practicas.md § SEO básico`: cada página debe
  tener una identidad reconocible en el navegador).
- **Archivos:** `app.py`
- **Esfuerzo:** S
- **Impacto:** productor=bajo, evaluador=medio, grafico=ninguno, chat=ninguno
- **Dimensión:** componentes
- **Riesgo:** ninguno; cambio de una sola línea sin dependencias externas.

## Brecha en el catálogo de Sue

Ninguno de los 7 tipos existentes modela una **UI de chat/asistente sobre una fuente de datos**:
una sola tarea continua donde el usuario dialoga en lenguaje natural y recibe respuestas generadas
dinámicamente (texto, y opcionalmente un gráfico u otro artefacto), sin navegación entre páginas,
sin catálogo de entidades y sin necesariamente persistir nada entre sesiones. `app-interactiva` es
el más cercano porque comparte el mecanismo de "responde en tiempo real sin recarga", pero su ficha
completa está orientada a CRUD/auth/multi-entidad, que no describen a un chatbot.

Si se agregara un tipo `chat` (o `asistente`) al catálogo de Sue, debería definir:

- **Cuándo usarlo:** interfaces conversacionales de una sola tarea (pregunta → respuesta generada),
  con o sin persistencia de historial entre sesiones, típicamente sobre una fuente de datos o
  conocimiento acotada (no multi-entidad, no multi-sección).
- **Layout:** una columna centrada de ancho `--max-width-content`, sin sidebar obligatorio (opcional
  como panel de contexto, no de navegación), hilo de mensajes creciente + input fijo al pie —
  distinto del `.page-content` genérico de `app-interactiva`, que no define nada sobre el
  ordenamiento cronológico de "turnos".
- **Patrones:** Card por turno (usuario/asistente, con distinción visual mínima entre roles),
  estado vacío/bienvenida explícito, estados de carga (`spinner`) y error inline por turno, y —a
  diferencia de todo el catálogo actual— soporte para contenido enriquecido embebido en la
  respuesta (imagen, gráfico, tabla), no solo texto o cards de navegación.
- **Starter:** no aplicable a Streamlit hoy (los starters de Sue son Eleventy/React); un starter
  `chat` tendría sentido para stacks tipo React/Vite con un backend de LLM, fuera del alcance de
  este chatbot.

Qué lo diferencia de `app-interactiva`: `app-interactiva` asume identidad de usuario y entidades de
negocio persistentes con CRUD; un tipo `chat` asumiría una sola conversación como unidad central,
sin necesidad de auth ni de un modelo de entidades más allá de "mensaje" y opcionalmente "adjunto"
(imagen/gráfico).

**Aclaración:** este ticket no crea, modifica ni registra ningún tipo nuevo en
`knowledge/tipos-pagina/` de Sue — es una observación para que quien mantenga el catálogo de Sue
la evalúe por separado. No se tocó ningún archivo bajo esa ruta.

## Fuentes leídas

Chatbot (este repo, rutas relativas a la raíz):
- `docs/diseno/00-estado-actual.md`
- `docs/diseno/_TEMPLATE_comparacion.md`
- `docs/flujo_producto.md`
- `app.py`
- `02-System/decisions/HANK-ADR-003_streamlit_ui.md`
- `02-System/decisions/HANK-ADR-021_superficie_visual_streamlit.md`

KB de Sue (solo lectura, rutas absolutas):
- `/Users/lreinoso/Asistente/04-Proyectos/sue_generadora_de_paginas_web/knowledge/tipos-pagina/app-interactiva.md`
- `/Users/lreinoso/Asistente/04-Proyectos/sue_generadora_de_paginas_web/knowledge/tipos-pagina/blog.md`
- `/Users/lreinoso/Asistente/04-Proyectos/sue_generadora_de_paginas_web/knowledge/tipos-pagina/dashboard.md`
- `/Users/lreinoso/Asistente/04-Proyectos/sue_generadora_de_paginas_web/knowledge/tipos-pagina/documentacion.md`
- `/Users/lreinoso/Asistente/04-Proyectos/sue_generadora_de_paginas_web/knowledge/tipos-pagina/landing.md`
- `/Users/lreinoso/Asistente/04-Proyectos/sue_generadora_de_paginas_web/knowledge/tipos-pagina/portfolio.md`
- `/Users/lreinoso/Asistente/04-Proyectos/sue_generadora_de_paginas_web/knowledge/tipos-pagina/tienda.md`
- `/Users/lreinoso/Asistente/04-Proyectos/sue_generadora_de_paginas_web/knowledge/catalogo-patrones.md`
- `/Users/lreinoso/Asistente/04-Proyectos/sue_generadora_de_paginas_web/knowledge/buenas-practicas.md`
- `/Users/lreinoso/Asistente/04-Proyectos/sue_generadora_de_paginas_web/knowledge/diseno-visual.md`
