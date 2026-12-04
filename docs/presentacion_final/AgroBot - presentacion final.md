# AgroBot-Hank: presentación final

Trabajo Práctico Integrador de IA Agéntica, Maestría en Explotación de Datos (UBA).
Corte: diciembre de 2026.

---

## 0.0 Problema, usuario y datos

### El problema

Los establecimientos ganaderos y los grupos CREA juntan muchos datos de crecimiento de pasto:
kilos de materia seca por hectárea y por día, por lote, recurso y campaña. Quien toma las
decisiones en el campo no tiene cómo aprovecharlos sin un analista de por medio. **El dato existe,
pero no se convierte en decisiones.**

### El usuario

Un productor o asesor rural **no técnico**. Sabe qué quiere decidir (cuántos animales cargar, qué
lote descansar, cómo vino la campaña), pero no maneja planillas, filtros ni promedios ponderados.

### Por qué hace falta un modelo de lenguaje

Un tablero convencional obliga al usuario a saber dónde buscar y cómo filtrar. Acá el usuario
pregunta como le preguntaría a su asesor ("¿qué lote de campo natural respondió mejor a las
últimas lluvias?"), y el modelo traduce esa pregunta a un análisis concreto sobre los datos. El
modelo aporta la **interpretación del lenguaje**; los números los calcula código controlado.

### Las preguntas que responde

- Tasas de crecimiento por lote, campo, recurso, campaña o período.
- Soporte animal: cuántos animales soporta un lote o cuántas hectáreas hacen falta.
- Comparación entre campañas, lotes y recursos.
- Impacto de la lluvia y la sequía sobre el recurso forrajero.
- Demanda de pasto y raciones.

Quedó afuera por decisión: variables financieras y planificación forrajera de 12 meses.

### Los datos

| Dataset | Contenido | Volumen |
|---|---|---|
| `tasas` | Tasa de crecimiento (kg MS/ha/día) por fecha, campo, lote y recurso, con superficie | 176.121 registros, ene-2019 a ago-2026; 32 campos, 721 lotes, 16 recursos forrajeros |
| `precipitaciones` | Lluvia acumulada por campo cada ~5 días | 19.968 registros, ene-2018 a ago-2026; 32 campos |

- Son datos reales de un grupo CREA (Tapalqué II).
- El repositorio público trae un **dataset sintético** con el mismo esquema, para no exponer datos
  de establecimientos.
- El análisis exploratorio inicial encontró trampas que después se volvieron reglas: la superficie
  inflada 322 veces al sumar filas repetidas, la tasa sumada como si fuera un acumulado (unas 5
  veces de más) y lotes con el mismo nombre en campos distintos.

---

## 1.0 Sistema agéntico (presentación)

**En una frase:** AgroBot es un asistente conversacional que deja que un productor ganadero le
pregunte a sus datos de pasturas en lenguaje común y reciba un gráfico con una explicación simple,
sin saber de planillas ni de análisis.

### La solución

El usuario pregunta cosas como "¿cuántos animales soporta el lote X este mes?", "¿cómo vino esta
campaña frente a la anterior?" o "¿cuánto nos pegó la sequía?". El sistema contesta con:

- un **gráfico** que muestra la respuesta;
- un **texto corto** que la explica en criollo.

### Por qué es confiable

- **La IA no inventa los números.** Interpreta la pregunta y elige entre herramientas de análisis
  predefinidas y validadas. Los cálculos y los gráficos salen de código controlado, no del modelo.
- **Autonomía acotada.** Para los cruces que esas herramientas no cubren, la IA solo puede hacer
  consultas de lectura sobre los datos, con límite de filas y de tiempo y sin acceso a nada más.
- **Honestidad explícita.** Si un dato no existe (temperatura, pronósticos, cantidad de animales),
  lo dice y no inventa un sustituto.

El resultado combina la flexibilidad de una conversación con el control de los números, que en la
industria es la objeción principal contra los chatbots con IA.

### Modelo de costo

No hay infraestructura pesada. El costo variable es el uso del modelo de lenguaje, que se paga por
consulta (por token) y escala con el uso real. El modelo se elige por configuración: hoy corre con
**Gemini**, y puede correr con Claude, Groq u otros sin cambiar el producto.

### Estado

MVP funcional sobre los datos reales del grupo, con la versión pública sobre datos sintéticos.
Ya tiene una primera validación contra un agrónomo (sección 5.0).

### Pitch de 20 segundos

> "Los productores tienen años de datos de pasturas que nadie mira. AgroBot les permite preguntarle
> a esos datos como le preguntarían a su asesor, y en segundos les devuelve un gráfico y una
> explicación sobre cuántos animales pueden cargar o cómo les fue frente a la campaña pasada. La IA
> entiende la pregunta, pero los números siempre salen de cálculos controlados, así que la
> respuesta es confiable."

---

## 2.0 Diseño agéntico de AgroBot

### 2.1 Por qué no tiene CLAUDE.md

AgroBot no es un proyecto que "corra en Claude". Es una aplicación Python que llama a un modelo por
API. El `CLAUDE.md` es el archivo de instrucciones de Claude Code, la herramienta con la que se
programó el repo; el producto en ejecución nunca lo lee.

Lo que gobierna el comportamiento del agente es el **system prompt**, escrito en Python
(`src/chatbot/prompt/`) y enviado en cada llamada al modelo. La carpeta `.claude/agents/` del repo
pertenece al toolkit de desarrollo y no forma parte del chatbot.

### 2.2 Arquitectura de proveedor: el agente no depende del modelo

```
agent.py  ──(formato interno único)──►  get_client()
                                          ├─ anthropic   → SDK Anthropic
                                          └─ gemini / groq / openrouter / local
                                               → adaptador OpenAI-compatible (llm_openai.py)
                                               → SDK OpenAI · chat.completions
                                               → Gemini (configuración actual)
```

- La lógica del agente se escribe una sola vez. Un adaptador traduce cada pedido y cada respuesta
  al formato de OpenAI, que es el que hablan Gemini, Groq, OpenRouter y los modelos locales.
- Cambiar de proveedor es cambiar **una línea de configuración**.
- El adaptador trae ajustes del mundo real: reintentos ante los límites de los planes gratuitos,
  corte a los 90 segundos y compatibilidad de esquemas entre proveedores.

**No hay lock-in con el proveedor:** el modelo se elige por costo o por calidad sin rehacer el
producto.

### 2.3 El system prompt: un manual de dominio en 12 secciones

**Qué es.** El texto de instrucciones que recibe el modelo antes de cada pregunta. Funciona como el
manual que se le da a un analista nuevo: quién es, con qué datos trabaja, cómo se hacen las cuentas
en este negocio y qué no tiene que hacer nunca.

**No hay RAG: el conocimiento está adentro del prompt.** En lugar de buscar en documentos, el
conocimiento agronómico necesario (equivalencias animales, raciones, categorías de recursos,
vocabulario del productor) está escrito como reglas explícitas. El modelo no recuerda nada de una
llamada a la otra, así que el manual completo viaja en cada llamada: unos 20.000 caracteres (5.000
a 6.000 tokens) más el esquema de los datos.

**Por qué está partido en secciones.** Por mantenimiento: cuando el agente se equivoca en algo de
clima, se corrige `clima.py` y no se toca nada más. Cada sección referencia el
ticket o la decisión que la originó. El ensamblado concatena las secciones en orden fijo, con dos
piezas dinámicas: el esquema real de los datos cargados y la sección de SQL, que solo aparece si
el motor de consultas está activo.

**Las 12 secciones, agrupadas por función:**

**A. Identidad y datos**
- **Base:** rol de analista, los dos datasets y el esquema real. Regla central: usar los nombres
  exactos de columna y no inventar ninguna.

**B. Traducción del lenguaje del productor al de los datos** (el grupo más importante)
- **Temporal:** "este mes" se calcula contra la última fecha con datos, no contra el día de hoy.
  "Salida del invierno" es del 1/8 al 30/9 y no es lo mismo que "primavera".
- **Valores:** "alfalfa" → "Pastura base alfalfa". Si el término es ambiguo, pregunta. Nunca
  afirma que algo "no existe" sin haberlo verificado.
- **Recursos:** categorías del productor que el dataset no tiene. "Pasturas implantadas" son 5
  recursos y "verdeos" son 7. Las promociones de raigrás no son verdeos.
- **Filtros:** cómo acotar por campo, lote, recurso o fechas. Para comparar A contra B, los dos
  tienen que entrar en el gráfico.

**C. Reglas de cálculo y conocimiento del negocio**
- **Soporte animal:** cuándo usar la calculadora de carga, con la ración de referencia INTA/CREA
  de 8 kg MS por animal por día. Obliga a aclarar que es una capacidad máxima teórica.
- **Ganadería:** equivalencias por categoría (vaca 1,0, vaquillona 0,7, novillo 0,8, ternero 0,5,
  toro 1,3) y errores de cálculo a evitar.
- **Clima:** la lluvia se suma, no se promedia. 2026 es un año parcial. "Año seco" se responde con
  milímetros. No hay temperatura, y si la pregunta depende de ella, lo dice.
- **SQL** (condicional): cuándo consultar en vez de graficar. La tasa nunca se suma y la
  superficie de un lote se cuenta una sola vez.

**D. Calidad y honestidad de la respuesta**
- **Gráficos:** decir sobre cuántos datos se apoya cada promedio. Nombrar las categorías sin datos
  en vez de omitirlas.
- **Conversación:** entender "y en 2023" o "ahora por lote" a partir de la pregunta anterior. Los
  números siempre salen de una consulta nueva.
- **Límites:** nunca presentar un resultado parcial como completo y pedir el dato antes de graficar
  si el usuario escribe "lote X" sin decir cuál.

Las secciones más extensas son Gráficos, SQL, Clima y Temporal, porque es donde más se equivocaba
el agente. **Cada regla nació de un error observado** y se agregó con su ticket, no por
anticipación.

### 2.4 Las tools

El modelo **elige y parametriza**; el código **calcula y dibuja**. Con Gemini, las tools se exponen
como *function calling* de OpenAI.

**Visualización** (pandas + Matplotlib):
- `bar_chart`, `line_chart`, `scatter_plot`, `histogram` y `pie_chart`: gráficos genéricos sobre
  cualquiera de los dos datasets, con filtros, agrupación y rankings.
- `soporte_animal`: la calculadora del negocio. Cuántos animales soporta un lote, campo o recurso,
  o cuántas hectáreas hacen falta para N animales.

**Consulta:**
- `consultar_sql`: un único `SELECT` sobre una base DuckDB en memoria, sin acceso a archivos, con
  hasta 20.000 filas y 15 segundos por consulta. Una barrera en código rechaza sumar la tasa de
  crecimiento.

**Autocorrección.** Si el modelo pide una columna o un valor inexistente, la tool devuelve el error
con las opciones válidas y el modelo corrige en el paso siguiente.

**Una tool por paso.** Mantiene el razonamiento ordenado y el historial consistente.

### 2.5 El flujo de cada conversación

```
Usuario pregunta en lenguaje natural
   │
   ▼
Capa de servicio: valida la entrada (no vacía, ≤ 2000 caracteres)
   │
   ▼
Contexto: system prompt + últimos 5 turnos
(cada turno anterior lleva anotada la tool y los parámetros que usó)
   │
   ▼
Adaptador → Gemini
   │
   ▼
┌─ LOOP AGÉNTICO (máx. 8 pasos) ─────────────────────────┐
│  El modelo decide:                                      │
│   a) responder en texto (aclaración, dato inexistente,  │
│      número puntual)                                    │
│   b) consultar_sql → recibe el resultado → sigue        │
│   c) tool de gráfico → se genera el gráfico             │
│  Error de tool → vuelve al modelo y corrige             │
│  Último paso: se lo obliga a responder con lo que       │
│  tenga, sin inventar                                    │
└─────────────────────────────────────────────────────────┘
   │
   ▼
Explicación: el modelo recibe los datos agregados del
gráfico y escribe 2-4 frases con el insight
   │
   ▼
La interfaz muestra gráfico + texto (o solo texto)
```

Tres decisiones clave:
1. **El modelo explica datos que ya calculó el código**, así que la explicación queda anclada a
   cifras reales.
2. **Cada respuesta sale de una consulta nueva**; del historial solo se toman los parámetros.
3. **Las fallas son acotadas:** pasos limitados y mensajes de error simples para el usuario.

### 2.6 Ejemplo de punta a punta

**Pregunta del productor:**
> "¿En cuál de los dos campos impactó más la falta de lluvias del último trimestre (La Cabrera o
> La Escondida)?"

**Lo que hizo el agente** (8 llamadas al modelo, 19 segundos):
1. Resolvió "último trimestre" contra la última fecha con datos: junio a agosto de 2026.
2. Consultó con SQL la lluvia acumulada de ese trimestre en cada campo.
3. Consultó el promedio histórico del mismo trimestre para comparar.
4. Detectó que la premisa de la pregunta era falsa y lo dijo.

**Respuesta (resumida):**
> Lejos de registrarse una sequía, ambos campos recibieron lluvias superiores a su promedio
> histórico: La Escondida acumuló 170 mm (promedio ~97 mm) y La Cabrera 225 mm (promedio
> ~129 mm). No hay evidencia de un impacto por falta de precipitaciones en este trimestre.

**Veredicto:** coincide con la referencia calculada de forma independiente y el agrónomo lo validó
("está ok"). Es el tipo de respuesta que diferencia al agente de un buscador: no contesta lo que
se le pidió al pie de la letra, sino que **corrige la premisa con datos**.

**Ejemplos adicionales para la presentación:**

| Pregunta | Qué muestra |
|---|---|
| "Decime cuáles son los 3 lotes con menor tasa de crecimiento en lo que va del mes para Barbados." | Ranking con gráfico; cifras exactas |
| "Si cierro el Lote 8a durante 20 días desde hoy, ¿cuántas raciones voy a acumular en Mis Hijos?" | Cálculo de negocio (raciones) a partir de la tasa |
| "¿Qué temperatura máxima hubo en La Paz en enero de 2025?" | Declara que no hay datos de temperatura, sin inventar |
| "¿Cuánto llovió en Banchero durante 2030?" | Detecta un período fuera del rango de datos |

> **Video demo:** a grabar manualmente.

### 2.7 Stack tecnológico

| Capa | Tecnología |
|---|---|
| Interfaz | Streamlit (chat con historial, gráficos y portada propia) |
| Orquestación del agente | Python (`agent.py`, `service.py`) |
| Modelo de lenguaje | Gemini vía SDK de OpenAI (configurable: Claude, Groq, OpenRouter, local) |
| Cálculo y gráficos | pandas + Matplotlib |
| Consultas | DuckDB en memoria, solo lectura |
| Observabilidad | MLflow (opcional, activado por configuración) |
| Tests | pytest (445 tests) |
| Desarrollo | Claude Code con un sistema multi-agente propio (sección 3.0) |

### 2.8 Áreas de profundización

| Área de la consigna | Nivel | Qué se presenta |
|---|---|---|
| **Tools / function calling** (principal) | Fuerte | Tools parametrizadas con validación, errores aptos para que el modelo corrija y una calculadora de negocio en código |
| **Orquestación** (segunda) | Media | Loop con SQL de hasta 8 pasos, reintentos y último paso forzado. Su evolución: de prohibir todo código generado por la IA a abrir solo SQL de lectura |
| Memoria | Básica, complementaria | 5 turnos de contexto dentro de la sesión; no persiste |
| Retrieval | No se presenta | No hay RAG; el conocimiento de dominio va en el prompt (*context engineering*) |

**Encuadre importante:** en ejecución, AgroBot es **un solo agente**. La parte multi-agente está en
**cómo se construyó** (sección 3.0), no en el producto. Así se evita que 218 tickets y 52
decisiones se lean como sobreingeniería del MVP.

### 2.9 En una frase

> AgroBot es un agente acotado e independiente del proveedor: el producto es un prompt modular con
> el conocimiento agronómico, herramientas de cálculo que garantizan los números y un loop con
> límites claros, sobre un modelo que se elige por costo y se cambia con una línea de
> configuración.

---

## 3.0 Cómo se desarrolló

### 3.1 Dos repositorios con roles distintos

- **`Chatbot-Hank_agro`, el taller:** código, sistema agéntico de desarrollo, tickets, decisiones,
  evaluaciones y telemetría.
- **`AgroBot-Hank_solution`, la vitrina:** solo el producto, exportado por lista blanca con un
  script. Por eso la solución publicada no tiene `CLAUDE.md` y el taller sí.

### 3.2 El sistema multi-agente de desarrollo (Claude Code)

El producto no se programó a mano: lo construyó un equipo de agentes con roles separados, cada uno
con su archivo de instrucciones.

| Rol | Qué hace |
|---|---|
| **Planner** | Convierte un objetivo en tickets con criterios de aceptación y dependencias |
| **Coordinator** | Toma un ticket y dirige el ciclo de implementación |
| **Coder ↔ Reviewer** | Uno implementa y el otro revisa, hasta 3 vueltas. Si no converge, el ticket queda bloqueado |
| **run-parallel** | Ejecuta varios tickets a la vez, por olas, respetando las dependencias |
| **Jurado** (3 agentes) y **Auditor** | Evalúan si las respuestas del bot son correctas y qué les falta |
| **Data-analyst**, **Architect**, **Sanity** | Exploración de datos, análisis de estructura y chequeo de salud del proyecto |

El ciclo típico (`/construir`) va de objetivo a plan con decisión documentada, refinamiento,
ejecución por olas, tests y validación humana.

### 3.3 Gobernanza: decisiones y trabajo registrados

- **52 decisiones de arquitectura (ADRs).** Cada una con sus alternativas. 5 fueron reemplazadas
  por decisiones posteriores, lo que deja ver cómo evolucionó el criterio.
- **218 tickets:** 147 terminados (67%), 29 pendientes, 21 sin refinar, 9 bloqueados, 7 cancelados
  y 5 listos.
- **Tests:** de 25 a 445.

> **Comentario: la memoria del desarrollo.** Los agentes no recuerdan nada entre conversaciones,
> así que el contexto se persistió en archivos del repositorio, cada uno con un rol distinto:
>
> | Registro | Qué guarda | Uso real en el proyecto |
> |---|---|---|
> | **CHANGELOG** | *Qué* cambió, desde la perspectiva del usuario | Sí, de forma continua: ~230 entradas. Nunca se consolidó por fecha |
> | **Decisiones (ADRs)** | *Por qué* se eligió cada alternativa | 52 decisiones, append-only: una decisión que cambia se reemplaza, no se edita |
> | **Tickets** | *Qué falta* y en qué estado está | 218 tickets; fuente de verdad del trabajo pendiente |
> | **Bitácora de sesiones** | *Qué pasó* en cada conversación de trabajo y cómo se resolvió | ~390 registros, pero solo 18 con contenido: el resto son corridas automáticas (jurado, auditorías, tickets) |
> | **Memoria de largo plazo** (`MEMORY.md`) | Preferencias, convenciones y correcciones de comportamiento que sobreviven a cualquier sesión | 7 entradas; se escribe solo si pasa un umbral de relevancia |
> | **Instrucciones del proyecto** (`CLAUDE.md` y reglas) | Normas estables: objetivo, stack, restricciones | Se carga al inicio de cada conversación |
>
> Un hook al iniciar cada conversación inyecta el contexto (sesiones recientes, estado de tickets,
> memoria) y otro al cerrarla actualiza la bitácora. Es el equivalente, para el equipo de agentes de
> desarrollo, de la memoria que el producto no necesita.

### 3.4 Cronología

| Fase | Fecha | Qué cambió |
|---|---|---|
| MVP | fines de agosto | Tools predefinidas, sin código generado por la IA; Streamlit |
| Dominio | 8-sep | Campañas, estaciones, filtros y soporte animal: las preguntas respondibles pasan de 6 a 14 de 20 |
| Evaluación | 10 al 15-sep | Análisis de datos, jurado de agentes, golden set y auditor |
| Refinamiento | 15-sep | Prompt por secciones; el bot puede abstenerse en vez de graficar siempre |
| Dataset real | fines de octubre | 176k registros del grupo CREA |
| Lluvias | 3-nov | Segundo dataset: precipitaciones |
| Producto | 21-nov | Multi-turno, SQL de solo lectura, multi-proveedor, MLflow, interfaz nueva |
| Semántica | 30-nov | Corrección del cálculo de superficie |

**El giro central.** En septiembre se prohibió todo código generado por la IA. En
noviembre se abrió una ventana acotada: SQL de solo lectura en un entorno aislado, porque
las tools fijas no podían cruzar lluvia con crecimiento. Es abrir autonomía **solo donde lo
determinístico no alcanza**.

### 3.5 Aportes destacados

La iteración de noviembre incorporó, re-implementados con el ciclo de tickets, los aportes que
llevaron el MVP a producto:

| Aporte | Qué le dio al producto |
|---|---|
| **Modo SQL** | Responder cruces que las tools no cubrían: lluvia contra tasa, rankings, acumulados |
| **Proveedores intercambiables** | Correr sobre Gemini, Groq u otros |
| **Capa de servicio** | Separar la interfaz de la lógica de IA |
| **Interfaz nueva y estilo de gráficos** | Portada, accesos rápidos, preguntas frecuentes, paleta propia |
| **Lectura robusta y respuestas sin jerga** | Acepta CSV o Excel con problemas de codificación; responde en lenguaje de productor |

### 3.6 Costo de desarrollo

| Concepto | Valor |
|---|---|
| Ejecución de tickets (155 corridas) | **USD 253** (costo de lista sobre la suscripción, no un cargo real) |
| Piso verificable con refinamiento y conversaciones | **~USD 297** |
| Costo mediano por ticket | USD 1,40 |
| Septiembre (construcción + jurado) | USD 234, el 92% del total |
| Octubre–noviembre (segunda iteración) | USD 20; el costo por ticket bajó a la mitad (de 1,55 a 0,73) con tickets más chicos y mejor refinados |

**Lectura ejecutiva:** validar el bot costó más que construirlo. Evaluación y auditoría se llevaron
el 41% del gasto; el producto en sí (interfaz, datos, dominio, gráficos y agente), el 29%.

### 3.7 Lo que se propuso al principio, y cómo terminó

| Punto | Origen | Estado |
|---|---|---|
| Que la IA no elija mal columnas ni gráficos | riesgo central del anteproyecto | **Resuelto:** tools con parámetros validados y autocorrección |
| Responder carga animal y raciones | anteproyecto | **Resuelto:** calculadora con criterios INTA/CREA |
| Equivalencias por categoría animal | anteproyecto | **Resuelto:** vaca, vaquillona, novillo, ternero y toro |
| Comparar campañas | anteproyecto | **Resuelto:** campañas, estaciones, filtros compuestos y comparación de series |
| Cruzar lluvias con crecimiento | anteproyecto | **Resuelto en noviembre:** segundo dataset más SQL |
| Cuentas infladas (superficie, tasas sumadas, lotes homónimos) | análisis de datos | **Mayormente resuelto:** reglas en el prompt, barreras en código y deduplicación |
| El bot siempre graficaba y atribuía la sequía sin datos | rondas del jurado | **Resuelto:** puede abstenerse o pedir aclaración |
| Medir que funciona (preguntas + experto) | anteproyecto | **Avanzado:** primera validación con agrónomo (sección 5.0); falta el baseline |
| Registrar preguntas y armar las FAQ | anteproyecto | **Parcial:** el golden set y las preguntas reales cubren las FAQ; las FAQ de la interfaz no se cachean |
| Conocimiento agronómico de documentos (RAG) | decidido en septiembre | **No implementado:** el conocimiento quedó dentro del prompt |

---

## 4.0 Observabilidad y economía

### 4.1 Qué se observa del bot en funcionamiento

**MLflow**, opcional y activado por configuración. Registra cada llamada al modelo
con su latencia, sus tokens y su costo, tanto con Claude como con Gemini.

Lo registrado hasta ahora son pruebas manuales del 21/11:

| Métrica | Valor |
|---|---|
| Trazas | 19 (18 correctas, 1 error por clave de API inválida) |
| Latencia por llamada | mediana ~3,5 s (mín. 1,1 s, máx. 8,4 s) |
| Tokens por llamada | ~14.400 de entrada y ~130 de salida |
| Caché | 0% |
| Costo | ~USD 0,045 por llamada con Claude Sonnet |

**Límite actual:** cada traza es una llamada suelta. No se ve el árbol completo de una pregunta
(pregunta → SQL → gráfico → explicación), así que no se puede diagnosticar en qué paso se equivocó
el agente. Está identificado como mejora (traza por consulta).

### 4.2 Qué se observa del desarrollo

- Cada corrida de ticket deja su registro (`history/`) con tokens, costo, turnos y duración: es la
  fuente del costo de desarrollo de la sección 3.6.
- Un registro global de uso permite separar el costo de las conversaciones del de la ejecución de
  tickets. El 21/11, las conversaciones costaron 4,6 veces más que los tickets.

### 4.3 Costo y latencia por consulta

La mejor medición disponible es la de `comparacion.xlsx` (46 preguntas, con Gemini):

| Métrica | Mediana | Promedio | Máximo |
|---|---|---|---|
| Tiempo de respuesta | 5,1 s | 8,3 s | 64,8 s |
| Llamadas al modelo | 3 | 3,5 | 10 |
| Tokens de entrada | ~27.000 | ~32.000 | ~84.000 |

- **Respuesta simple** (un dato puntual): 2 llamadas, ~18.000 tokens.
- **Respuesta con gráfico:** 3 llamadas, ~27.000 tokens.
- **Cruce complejo con SQL:** 5 a 10 llamadas, 45.000 a 85.000 tokens.
- **Cuando el bot no entiende la pregunta, gasta más:** las respuestas equivocadas tienen una
  mediana de 41.000 tokens contra 27.000 de las correctas.

### 4.4 Economía de operación

| Escenario | Costo por pregunta |
|---|---|
| Estimación del anteproyecto | ~USD 0,003 |
| Observado con Claude Sonnet | ~USD 0,05 (unas 15 veces más) |
| Con Gemini en plan gratuito | casi nulo, a cambio de límites de uso y algo de latencia |

**Por qué cuesta más de lo previsto:** cada pregunta hace varias llamadas, y en cada una se reenvía
el system prompt completo (~14.000 tokens con tools e historial).

**Dónde está el ahorro:**
- **Caché del prompt:** el system prompt es idéntico en todas las llamadas y hoy no se cachea.
  Cachearlo bajaría el costo por consulta varias veces.
- **FAQ cacheadas:** las preguntas frecuentes de la interfaz se recalculan cada vez. Guardar sus
  respuestas las haría instantáneas y gratuitas.
- **Tope de gasto:** hoy no hay límite por consulta ni por usuario.

---

## 5.0 Evaluación y resultados

### 5.1 El golden set: el examen fijo del bot

El **golden set** es una lista de preguntas de referencia que se le hace al bot siempre igual, para
medir si una versión responde mejor o peor que la anterior. Es una prueba de regresión sobre la
calidad de las respuestas.

- **84 preguntas** en 6 categorías (tasas, campañas, soporte animal, clima, etc.), tomadas del
  anteproyecto, de preguntas reales de productores y de las rondas de evaluación.
- Algunas están en **dos versiones**: tal como las escribió el productor (*literal*) y reescritas
  en términos del dataset (*normalizada*), para medir cuánto le cuesta al bot el lenguaje
  coloquial.
- Sobre el golden set corrió un **auditor** de IA. Con las mejoras, los rechazos bajaron del 51%
  al 22,5%.

**El hueco:** las respuestas esperadas no estaban curadas por una persona, y el juez era otro
modelo de la misma familia que el agente. El examen existía, pero sin respuestas correctas
validadas.

### 5.2 La validación con un agrónomo (`comparacion.xlsx`)

Es la evaluación más sólida del proyecto, porque cierra ese hueco.

**Protocolo:**

| Paso | Quién |
|---|---|
| Responde la pregunta (y registra tiempo, tokens y llamadas) | **AgroBot con Gemini**, la configuración actual |
| Calcula una respuesta de referencia de forma independiente y emite un veredicto | **Claude**, sobre los mismos datos |
| Revisa el veredicto con criterio del rubro y sugiere mejoras | **Un agrónomo** |

**Muestra:** 46 preguntas. 40 son reales de productores y 6 son "trampa" (un campo inexistente, el
año 2030, maní, temperatura, cantidad de vacas).

**Resultados:**

| Veredicto | Total | Reales (40) | Trampa (6) |
|---|---|---|---|
| Coincide | **34 (74%)** | 29 (72,5%) | 5 |
| Parcial | 8 (17%) | 7 | 1 |
| Difiere | 4 (9%) | 4 | 0 |

### 5.3 Qué hace bien

- **Corrige premisas falsas.** Ante "¿cómo afectó la sequía del año pasado?" responde que 2025 no
  fue seco, sino el año más lluvioso del período.
- **No inventa:** temperatura, pronósticos, cantidad de animales, lotes o cultivos inexistentes.
- **Cálculos directos correctos:** rankings, promedios del mes, raciones acumuladas y eficiencia
  por milímetro, en general con cifras exactas.

### 5.4 Dónde falla: cuatro patrones

| Patrón | Casos | Qué pasa |
|---|---|---|
| **"Hoy" o "este momento" leído como promedio** | #7, #11, #28, #34 | El productor pregunta por la situación actual y el bot promedia 30 días, desde julio o el histórico |
| **Expresiones del productor mal interpretadas** | #10, #22, #26 | "Mantuvo mejor la producción" es la que menos cayó, no la de mayor tasa. "Recupera más rápido" es el mayor aumento. "Este verano" es dic–feb contiguo, no el año calendario |
| **Mezclas que un agrónomo no haría** | #16, #19, #31 | Junta verdeos de invierno y de verano; compara años mezclando recursos en vez de analizarlos por separado |
| **Errores de cálculo o de procedimiento** | #2, #13, #23, #34, #36, #101 | Toma una medición en vez del promedio del mes; pondera mal la superficie; trata "años fríos" como años secos; usa un nombre parecido sin pedir confirmación |

### 5.5 El hallazgo más valioso: el juez de IA sobreestima

El agrónomo confirmó **todos** los veredictos negativos de Claude, pero en **5 de los 34
"Coincide"** (#7, #9, #11, #19, #31) encontró problemas que Claude no vio. Todos son de criterio
agronómico, no de cálculo. Un juez de IA sin calibrar **sobreestima la calidad en ~15% de los
casos aprobados**: la revisión humana de dominio es imprescindible.

### 5.6 Las sugerencias del agrónomo, convertibles en reglas del prompt

- preguntar la escala temporal cuando la pregunta es ambigua;
- responder "hoy" y "este momento" con el último dato disponible;
- separar los verdeos de invierno de los de verano;
- comparar años recurso por recurso;
- explicitar el factor de conversión a raciones;
- confirmar antes de usar un nombre parecido al pedido.

### 5.7 Lo que todavía no se midió

- **Baseline:** no hay comparación contra el mismo modelo **sin tools**, que es lo que demostraría
  cuánto aporta el diseño agéntico. La consigna lo pide y hoy no se cumple.
- **Split dev/test:** las mismas preguntas sirvieron para mejorar el bot y para medirlo.
- **Comparación entre proveedores:** las mismas 46 preguntas con Claude contra Gemini.
- **Conversaciones de varios turnos:** la evaluación es de una pregunta por vez.

---

## 6.0 Límites, lecciones y próximos pasos

### 6.1 Límites

**Del producto**
- No hay datos de temperatura, pronósticos ni variables financieras.
- El soporte animal es una capacidad potencial máxima, no una recomendación de manejo.
- La memoria dura solo la sesión (5 turnos).
- Con modelos más chicos, la elección de tools empeora.

**De seguridad y operación**
- Sin autenticación, sin límite de uso y sin tope de gasto.
- Sin protección contra instrucciones maliciosas escondidas en los datos (aceptable con un solo
  usuario y datos propios, no para abrirlo a terceros).
- Ningún control verifica que las cifras del texto coincidan con las calculadas.

**De documentación**
- El README público describe una versión anterior (un solo dataset, solo Anthropic).
- El export público va detrás del desarrollo.
- El RAG figura como decidido pero no existe: hay que retirarlo formalmente.

### 6.2 Lecciones

1. **Lo determinístico primero.** Las cuentas en código y la IA en la interpretación fue la
   decisión que más confianza dio. La autonomía se abrió solo donde hizo falta (SQL de lectura).
2. **Cada regla del prompt nace de un error observado.** El prompt modular permitió corregir el
   comportamiento pieza por pieza y con trazabilidad.
3. **Medir cuesta más que construir.** El 41% del costo de desarrollo fue evaluación, y aun así la
   evaluación más valiosa fue la de un agrónomo.
4. **Un juez de IA no reemplaza al experto.** Sin calibración humana, sobreestima la calidad.
5. **Tickets chicos y bien refinados abaratan.** La segunda iteración costó la mitad por ticket.
6. **Independencia del proveedor.** Poder pasar de Claude a Gemini sin tocar el agente permitió
   seguir evaluando cuando se agotó el crédito de API.

### 6.3 Próximos pasos

En orden, con el criterio de **medir lo que existe antes de construir más**:

1. **Llevar las 6 sugerencias del agrónomo al prompt** y volver a medir con las mismas 46
   preguntas.
2. **Baseline:** las mismas preguntas con el modelo sin tools, para cuantificar el aporte del diseño
   agéntico.
3. **Curar el golden set** con las respuestas de referencia validadas por el agrónomo.
4. **Costo:** caché del prompt, FAQ cacheadas, medición sistemática por consulta y tope de gasto.
5. **Trazabilidad por consulta** en MLflow, para ver cada paso del agente.
6. **Guardrails:** verificación de cifras y protección contra instrucciones en los datos.
7. **Higiene del repositorio público:** README, export al día y retiro formal del RAG.

### 6.4 En una frase

> AgroBot demostró que un agente acotado puede responder en lenguaje de productor con números
> confiables: coincide con la referencia en el 74% de las preguntas reales y trampa, y no inventa
> cuando el dato no existe. Lo que sigue no es construir más, sino incorporar el criterio del
> agrónomo y medir contra un baseline para demostrar cuánto vale el diseño.
