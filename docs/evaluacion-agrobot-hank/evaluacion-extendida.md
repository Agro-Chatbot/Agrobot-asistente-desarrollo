# AgroBot-Hank: evaluación integral (versión extendida)

**Corte:** 30-nov-2026 · **Sesión:** S-238 (`molde-personal:20261130-V58_evaluacion_agrobot_hank`)
**Alcance:** repo de desarrollo `~/Asistente/04-Proyectos/Chatbot-Hank_agro` y export público
`~/Asistente/04-Proyectos/AgroBot-Hank_solution`.
**Acompaña a:** `evaluacion-agrobot-hank.pptx` (17 slides) y su guion, `presentacion.md`.

## Método

La evaluación salió de un fan-out de 8 agentes de solo lectura, uno por eje: problema, diseño,
evolución, progreso, observabilidad, costos, IAA según la wiki de Cerebro e IAA según las clases y
la consigna. Cada agente citó sus fuentes. Ninguno modificó el repo: `mlflow.db` se abrió en modo
`ro` y los costos se sumaron directamente desde `history/*.json`, sin copiarlos de ningún reporte.

Cuando dos fuentes dan cifras distintas, este documento lo dice y explica por qué; la sección 10
las reúne. Todas las rutas son relativas a `Chatbot-Hank_agro/`, salvo que se indique otra cosa.

## Índice

1. [El problema que resuelve](#1-el-problema-que-resuelve)
2. [Diseño actual](#2-diseño-actual)
3. [Evolución desde la primera iteración](#3-evolución-desde-la-primera-iteración)
4. [Progreso y forma de trabajo](#4-progreso-y-forma-de-trabajo)
5. [Observabilidad y evaluación](#5-observabilidad-y-evaluación)
6. [Costo de desarrollo por ticket](#6-costo-de-desarrollo-por-ticket)
7. [Límites](#7-límites)
8. [Contraste con IA Agéntica (IAA)](#8-contraste-con-ia-agéntica-iaa)
9. [Recomendaciones priorizadas](#9-recomendaciones-priorizadas)
10. [Discrepancias entre fuentes](#10-discrepancias-entre-fuentes)
11. [Fuentes](#11-fuentes)

---

## 1. El problema que resuelve

### 1.1 Usuario y dolor

El usuario es un productor ganadero o asesor rural **no técnico**. La propuesta lo resume así:
"El problema no es que falten datos… el usuario que los necesita no puede acceder a ellos por sus
propios medios" (`docs/presentaciones/02-propuesta.md`). La necesidad ya figura en el
anteproyecto: "El usuario de los datos no maneja nivel técnico, pero necesita automatización"
(`docs/00-primeras_aproximaciones.md`).

Hay una usuaria de referencia del dominio, Magu, que aporta preguntas y datos. Las preguntas
tienen procedencia documentada:

- **Ronda 2:** 24 preguntas (P01–P24) recogidas el 2026-09-10 de un productor real. Se guardan en
  variante literal y normalizada, para distinguir "falta el dato" de "el agente no sabe
  analizarlo" (HANK-ADR-019).
- **Ronda 3:** 40 preguntas tomadas de `Preguntas.docx` (recibido el 2026-10-27), que trae unas 70
  en total.

Las preguntas reales giran sobre decisiones concretas: a qué lote mandar el rodeo de ordeñe, qué
recurso conviene aprovechar, cómo repartir hacienda entre campos, cerrar un lote o dejarlo
descansar.

### 1.2 Qué hace y qué decisiones habilita

El productor escribe una pregunta con palabras del campo y recibe un gráfico más 2 a 4 frases que
lo explican. El modelo elige una tool, **la tool hace el cálculo** y el modelo explica.

| Decisión | Cómo la resuelve | Fuente |
|---|---|---|
| Carga animal | `soporte_animal`: producción del lote / ración, en EV y EV/ha (8 kg MS/día por EV, estándar INTA/CREA). Se presenta como "capacidad potencial máxima", no como recomendación | HANK-ADR-010, 038 |
| Comparar campañas | campaña = año calendario; agrupación por `Anio` y `Estacion` (hemisferio sur) | HANK-ADR-006/007/008 |
| Comparar lotes, recursos y campos | `filters` multivalor y `group_by` en una sola tool call | HANK-ADR-034/036 |
| Sequía y lluvia | segundo dataset de precipitaciones por campo 2018–2026; regla de no afirmar causalidad | HANK-ADR-044 |
| Raciones y demanda | `soporte_animal` con ración configurable | HANK-ADR-010 |
| Cruces que las tools no cubren | `consultar_sql`: un `SELECT`, 20.000 filas, 15 s, sin acceso externo | HANK-ADR-047 |

**Datos:** `tasas_crecimiento_tapalqueii` tiene 176.121 filas entre 2019-01-05 y 2026-08-21, con
32 campos (HANK-ADR-041). El repo público trae solo `sample.csv`, sintético: 504 filas, 3 campos,
12 lotes y 7 recursos, generado con semilla 42 (HANK-ADR-031).

### 1.3 Por qué un agente y no un dashboard

"Un sistema convencional puede mostrar gráficos… solo si el usuario ya sabe qué botón apretar, qué
columna elegir, qué fórmula aplicar" (`02-propuesta.md`). El LLM convierte una intención imprecisa
en una consulta concreta, y es lo único que hace. El diseño lo protege así:

- los gráficos salen siempre de tools predefinidas que validan sus parámetros;
- el único código que puede escribir el modelo es un `SELECT`;
- puede contestar sin gráfico cuando falta el dato. Por ejemplo, "¿Cuántas heladas hubo en 2023?"
  se responde solo con texto (HANK-ADR-037).

### 1.4 Alcance

- **Dentro:** tasas por lote, campaña y período; soporte animal; comparación de campañas;
  lluvia contra crecimiento; UI conversacional con historial.
- **Fuera:** variables financieras, plan forrajero anual, multiusuario, autenticación, ingesta
  automática y **recomendaciones agronómicas** ("describe e informa, no recomienda").
- **Fuera en la práctica:** el docx de la ronda 3 deja sin correr varias categorías:
  disponibilidad de raciones y planificación de pastoreo, presupuesto forrajero invernal,
  tratamientos y fertilización, heterogeneidad ambiental (napa, tosca) y degradación por edad de
  la pastura.
- **Plan B declarado y no implementado:** confirmar la interpretación antes de graficar.

### 1.5 La consigna de la materia

Es el TP integrador de IA Agéntica (Maestría en Explotación de Datos, UBA) y vale el 50% de la
nota. Pide:
- utilidad real y un LLM en el núcleo;
- una hipótesis medible contra un baseline, con partición dev/test fija;
- datos verificados;
- economía del sistema (costo por tarea y latencia);
- git con trabajo distribuido y revisión de antecedentes;
- profundizar en al menos 2 de 4 áreas: retrieval/context engineering, tools/function calling,
  orquestación y memoria.

Ponderación: problema 15%, diseño 25%, evaluación y costos 25%, ingeniería 10%, exposición 25%.

**Brecha de partida:** la hipótesis era "≥80% de respuestas correctas" y "≥70% de acuerdo entre
juez y humano". Ninguna de las dos se alcanzó ni se midió como se propuso (ver sección 5).

**Detalle formal:** la propuesta declara "tools/function calling" y "Evaluación" como áreas de
profundización. Pero en la consigna Evaluación es una *skill*, no una de las 4 áreas. La segunda
área defendible es la orquestación (loop SQL) o la memoria (multi-turno). El RAG, que hubiera sido
la tercera, no existe en código.

---

## 2. Diseño actual

### 2.1 Arquitectura

Son tres capas (HANK-ADR-050), con unas 2.930 líneas de Python:

| Capa | Archivo | Responsabilidad |
|---|---|---|
| UI | `app.py` (151 líneas) | Streamlit. Solo dibuja; ofrece 4 "accesos" y 4 preguntas frecuentes |
| Servicio | `src/chatbot/service.py` (97) | valida la entrada (vacía o >2000 caracteres) y traduce las excepciones a `Reply` |
| Agente | `src/chatbot/agent.py` (400) | loop de tool use, guardas de dominio y explicación |

**Stack:** Python ≥3.10, `anthropic`, `pandas`, `matplotlib`, `streamlit` y `duckdb`. Extras
opcionales: `mlflow` (observabilidad) y `openai` (proveedores alternativos).

### 2.2 Flujo de una consulta

1. `app.py` carga los datasets una sola vez (`@st.cache_resource`) y construye el `Warehouse`
   DuckDB.
2. `service.ask` valida la entrada y llama a `agent.answer(query, dfs, schema, history, warehouse)`.
3. `agent.answer` arma `messages` con los últimos 5 turnos más la pregunta, y el system prompt con
   la sección SQL.
4. `_sql_loop` repite hasta `MAX_STEPS = 8` veces. En cada paso llama al LLM con `max_tokens=1024`,
   las 7 tools y `tool_choice=auto`, sin tools en paralelo. Según la respuesta:
   - **Texto sin tool:** se devuelve como respuesta de solo texto.
   - **`consultar_sql`:** pasa las guardas regex `_SUM_TASA` y `_SUM_SUPERFICIE`, se ejecuta y
     el resultado vuelve como CSV de hasta 60 filas. Un error vuelve como `is_error` para que el
     modelo corrija.
   - **Tool de gráfico:** grafica el resultado del último SQL exitoso o, si no hubo, los
     DataFrames. Después `_explain` hace una segunda llamada al LLM, con `tool_choice=none`, que
     produce las 2 a 4 frases. Ahí termina el loop.
5. En el paso 8 se fuerza `tool_choice=none` y un aviso pide responder "sin inventar".
6. `service` convierte la figura a PNG y la UI la agrega al historial.

```mermaid
flowchart TD
  U[Productor] -->|pregunta| UI[app.py Streamlit]
  UI --> S[service.ask: valida]
  S --> A[agent.answer: historial 5 turnos + prompt 12 secciones]
  A --> L{_sql_loop paso n<=8}
  L -->|texto| R1[Respuesta texto]
  L -->|consultar_sql| G{Guardas regex}
  G -->|rechaza| L
  G -->|ok| W[DuckDB: 1 SELECT, 15s, <=20k filas]
  W -->|CSV <=60 filas o error| L
  L -->|tool de gráfico| C[charts.run_tool]
  C -->|ChartError| L
  C --> X[_explain: 2da llamada, 2-4 frases]
  X --> R2[Gráfico + texto]
```

### 2.3 Tools

| Tool | Requeridos | Opcionales relevantes |
|---|---|---|
| `bar_chart` | `x`, `agg` | `y`, `reference_line`, `top_n`, `order`, `group_by`, `dedup_by`, filtros, `dataset` |
| `line_chart` | `x`, `agg` | `y`, `top_n`, `order`, `group_by`, `dedup_by`, filtros, `dataset` |
| `scatter_plot` | `x`, `y` | filtros, `dataset` |
| `histogram` | `column` | `bins`, filtros, `dataset` |
| `pie_chart` | `category`, `agg` | `value`, `top_n`, `dedup_by`, filtros, `dataset` |
| `soporte_animal` | — | `racion_kg_dia` (8 por defecto), `group_by`, `n_ev`, filtros |
| `consultar_sql` | `sql` | — |

La autocorrección se apoya en errores pensados para el modelo: `_require_column` lista las
columnas disponibles, las sugerencias de valores se cortan en 30 y los mensajes de las guardas
incluyen la fórmula correcta.

### 2.4 Sandbox SQL

Fuente: `src/chatbot/warehouse.py` y HANK-ADR-047.

- DuckDB en `:memory:` con `memory_limit='1GB'`, `enable_external_access=false` y
  `lock_configuration=true`.
- Exactamente **una** sentencia, y de tipo `SELECT`.
- Timeout de 15 s (`threading.Timer` y `cur.interrupt`).
- Un resultado de más de 20.000 filas se rechaza.
- Un cursor por consulta.
- Solo existen las tablas `tasas` y `precipitaciones`.

### 2.5 System prompt

Es un paquete de 12 secciones (HANK-ADR-032) con unos 21,8k caracteres fijos más el esquema
interpolado. La más grande es `graficos` (5.933 caracteres); siguen `sql` (3.381) y `clima`
(1.972). Reglas clave:
- no sumar la tasa `Kg MS ha/día`;
- contar la superficie una sola vez por Campo y Lote;
- lluvia = suma de mm, sin causalidad;
- no hay temperatura;
- 2026 es un año parcial;
- no mencionar SQL al productor;
- declarar los límites y el `n` muestral.

Dos de esas reglas se refuerzan además en código con regex (HANK-ADR-052).

### 2.6 Memoria, proveedores y errores

- **Multi-turno** (HANK-ADR-046): los últimos 5 turnos van como texto plano, más una anotación
  `[Gráfico generado: …]` o `[Consulta SQL: …]`. No se reenvían datos ni imágenes, y la memoria
  vive solo en la sesión del navegador.
- **Proveedores** (HANK-ADR-049): Anthropic `claude-sonnet-4-6` por defecto. Gemini, Groq,
  OpenRouter y `openai_compat` funcionan mediante un adaptador que imita `messages.create`
  (`oneOf` pasa a `anyOf`, conserva la primera tool call y reenvía la `thought_signature` de
  Gemini).
- **Errores:** los de tools y SQL vuelven al LLM como `is_error` para que corrija. Cuando no hay
  "ni tool ni texto" se trata como fallo real (HANK-ADR-037).

### 2.7 Decisiones que definen el diseño

En total hay 52 ADRs: 48 aceptadas y 4 supersedidas.

| ADR | Qué decide |
|---|---|
| 002 → 047 | de "tools predefinidas, sin código del LLM" a "SQL solo SELECT en DuckDB aislado" |
| 004 → 049 | de SDK Anthropic sin abstracción a proveedores intercambiables |
| 033 → 044 | de "sin clima" a precipitaciones como segundo dataset |
| 032 | system prompt por secciones |
| 037 | `tool_choice=auto`: se puede responder sin tool |
| 046 / 048 / 050 | multi-turno, MLflow, capa `service.py` |
| 052 | `dedup_by` y guardas de suma de superficie (la más reciente, 30-nov) |

### 2.8 Riesgos de diseño

- **El export va detrás del desarrollo.** A `AgroBot-Hank_solution` le falta la guarda
  `_SUM_SUPERFICIE` (ADR-052) y no incluye las ADRs 048 ni 052.
- **Costo por pregunta.** Puede haber hasta 9 llamadas al LLM y en cada una se reenvía el prompt
  completo. No hay `cache_control` y `MAX_TOKENS=1024` puede truncar respuestas largas.
- **Las guardas regex son frágiles:** un alias o una subquery las evade (HANK-TECH-217/218).
- **El modelo ve 60 filas** de cada resultado y puede razonar sobre datos truncados.
- **Queda una rama legacy** ("solo gráfico + 1 reintento") duplicada entre `answer` y
  `answer_trace` que la UI ya no usa. Lo que se audita puede no ser exactamente lo que ve el
  usuario.
- **Hay documentación desfasada:**
  - `README.md` y `docs/flujo_producto.md` todavía describen 5 tools y `tool_choice=any`;
  - `docs/diseno/00-estado-actual.md` describe una `app.py` que ya no existe;
  - HANK-ADR-049 dice que MLflow cubre solo Anthropic, pero el código ya activa
    `openai.autolog()`.

---

## 3. Evolución desde la primera iteración

### 3.1 Punto de partida (3 al 8 de septiembre)

El MVP cargaba un CSV y tenía 5 tools de gráfico, 12 tests y `tool_choice=any`, de modo que
siempre había gráfico: si el modelo contestaba solo texto, se lanzaba un error. Usaba Streamlit y
el SDK directo de Anthropic. La propuesta estimaba ~800 tokens de entrada y 300 de salida, unos
USD 0,003 por consulta. El riesgo principal identificado era elegir mal columnas o tipo de
gráfico.

### 3.2 Fases

| Fase | Fecha | Qué cambió | Por qué |
|---|---|---|---|
| F0 MVP | 28-ago → 3-sep | tools predefinidas, sin codegen (ADR-002); Streamlit; SDK directo | seguridad y previsibilidad |
| F1 Dominio | 8-sep | campaña, estaciones, columnas derivadas, filtros, `soporte_animal` | las preguntas respondibles pasan de 6 a 14 de 20 |
| F2 RAG | 9-sep | ADR-011/012/013: BM25 + denso sobre corpus INTA/CREA | cubrir un tercer eje. **No se implementó** |
| F3 EDA + jurado | 10 → 12-sep | EDA de Tapalqué II; jurado heterogéneo (ADR-017); preguntas reales | el EDA encontró superficie inflada 322×, lotes homónimos mezclados y tasa sumada como acumulado (~5×) |
| F4 UI | 12-sep | estilo minimalista, 56 tokens de tema | consistencia |
| F5 Auditoría | 14-sep | golden set, `auditor-respuestas`, template | separar "¿es correcta?" de "¿qué le falta?" |
| F6 Refinamiento | 15-sep | prompt por secciones, clima declarado ausente, filtros compuestos, `group_by`, **`tool_choice=auto`** | con `any` era "imposible abstenerse"; el agente atribuía sequía sin datos |
| F7 Publicación | 15-sep | export por lista blanca a `AgroBot-Hank_solution` (ADR-039) | separar toolkit y solución |
| F8 Versionado | 15-oct | al monorepo (ADR-040) | sincronización entre máquinas |
| F9 Dataset real | 27 → 29-oct | 176k filas (ADR-041); simulación con `claude -p` (ADR-043) | crédito de API agotado |
| F10 Precipitaciones | 3-nov | segundo dataset (ADR-044) | 7 preguntas pasan de `no_tool` a `ok` |
| F11 Producto | 21-nov | multi-turno, **SQL SELECT**, MLflow, multi-proveedor, `service.py` | aportes del fork de Daniel, probados con 57 preguntas reales; los cruces lluvia/tasa no entraban en las tools |
| F12 Semántica | 30-nov | `dedup_by` y guarda de superficie (ADR-052) | la superficie correcta es 30.271,32 ha, no 27.217 |

### 3.3 Primera iteración contra hoy

| Dimensión | Sep-2026 | Nov-2026 |
|---|---|---|
| Arquitectura | `app.py` → 5 tools sobre 1 CSV; prompt monolítico | 7 tools, 2 datasets, loop SQL, prompt de 12 secciones, `service.py`, `LLM_PROVIDER` |
| Seguridad | sin ejecución de código del LLM | SQL del LLM en sandbox, con guardas de dominio |
| Calidad | siempre un gráfico; sequía atribuida sin datos; sumas infladas | puede abstenerse; declara límites; clima real; `dedup_by`; rechazos del auditor 51% → 22,5% |
| Evaluación | plan: 15–25 preguntas + juez + muestra humana | jurado, auditor, golden set de 84, 3 rondas comparables con pre-registro |
| Observabilidad | ninguna | MLflow autolog opcional |
| UX | una respuesta por pregunta | tema propio, historial de chat con 5 turnos de contexto, respuesta de solo texto cuando no hay gráfico |
| Costo | estimado en USD 0,003 por consulta | ~USD 0,05 por pregunta observado (HANK-ADR-043) |

### 3.4 El giro central

El cambio más importante tuvo dos tiempos. En septiembre se prohibió todo código generado por el
LLM (ADR-002). En noviembre se abrió una ventana acotada: SQL `SELECT` en un sandbox con 5
controles (ADR-047). Coincide con lo que plantea la clase del 8-oct sobre el gradiente de
autonomía: abrir autonomía solo donde las soluciones determinísticas no alcanzan. Las tools fijas
no podían cruzar lluvia con tasa de crecimiento.

### 3.5 Regresión documentada

La corrida de verificación del 15-sep, posterior a `tool_choice=auto`, dio 29 ok, 35 no_tool y 4
error. La base había sido 36 ok, 14 no_tool y 1 error. Las abstenciones se dispararon, que era
justamente la contra-hipótesis pre-registrada en `COMPARATIVA_20260915.md`. La auditoría de esa
corrida (HANK-TECH-164) quedó bloqueada por falta de crédito y nunca se completó. Es la única
comparación apples-to-apples que había disponible.

---

## 4. Progreso y forma de trabajo

### 4.1 Tickets

Hay 218 tickets HANK-TECH en `02-System/tickets.json`:

| Estado | n | % |
|---|---|---|
| done | 147 | 67,4 |
| pending | 29 | 13,3 |
| not_ready | 21 | 9,6 |
| blocked | 9 | 4,1 |
| cancelled | 7 | 3,2 |
| ready | 5 | 2,3 |

- **Prioridad declarada:** P0 4, P1 96, P2 86, P3 32. Quedan 11 P1 abiertos.
- **Metadatos:** 129 tickets tienen `depends_on` y 98 tienen `writes`, pero solo 38 tienen
  `origen`. La trazabilidad a la sesión recién se volvió sistemática en los tickets recientes.
- **Por tramo de numeración:** los tramos 101–150 (UI y template) cerraron casi completos. Lo
  abierto se concentra en evaluación (076–100), en la cola del batch del 15-sep (151–175) y en el
  hardening (023–029).

### 4.2 Volumen por mes

| Fecha | Corridas | USD |
|---|---|---|
| 28-ago | 1 | 0,92 |
| 3-sep | 12 | 9,86 |
| 8-sep | 14 | 21,28 |
| 10-sep | 32 | 70,02 |
| 12-sep | 23 | 41,98 |
| 14-sep | 24 | 52,75 |
| 15-sep | 24 | 37,08 |
| 27-oct | 6 | 5,66 |
| 29-oct | 1 | 0,92 |
| 3-nov | 7 | 5,09 |
| 21-nov | 11 | 7,92 |

Septiembre concentró 129 de 155 corridas y USD 233 de 253. Desde octubre se trabaja en ciclos
cortos de `/construir` de USD 3 a 8 por feature. La sesión del 30-nov sumó USD 3,64 más, que
todavía no están en este corte.

### 4.3 Sesiones: el número engaña

`docs/sessions.md` registra 390 aliases únicos, pero **solo 18 sesiones tienen "Trabajo realizado"
con contenido**. Las demás son corridas headless:
- 148 votos del jurado;
- 71 coordinators;
- 68 auditorías;
- ~50 preguntas;
- 32 artefactos de `/login`.

Además, el índice está dañado: 776 filas, de las cuales 385 son fragmentos. Hay 4 archivos
huérfanos. Contar "sesiones" sin filtrar sobreestima el trabajo unas 20 veces.

### 4.4 Forma de trabajo

- **Ciclo `/construir`:** plan con ADR → refinamiento con `refine_loop.sh` (forks headless, USD
  0,63 a 2,54 por plan) → ejecución por olas con `run-parallel.sh` (coordinator → coder ↔
  reviewer, hasta 3 iteraciones) → pytest → validación del usuario.
- **Evaluación:** `run-jurado.sh` (3 agentes) y `run-auditoria.sh` (auditor sobre el golden set).
- **Export:** `scripts/export_agrobot.py` exporta a `AgroBot-Hank_solution` y se pushea a dos
  remotes.
- **Fricción recurrente:**
  - crédito de API agotado el 15-sep y el 27/28-oct;
  - el coordinator headless no sostiene procesos largos;
  - `git add -A` barre todo el working tree;
  - el cambio de home de `/Users/lreinoso` a `/Users/mac` rompió el `.venv`;
  - el hook crea sesiones espurias (HANK-TECH-117).

### 4.5 Tests, sanity y CHANGELOG

- **Tests:** pasaron de 25 a 445. Hay 409 funciones `def test_` en 32 archivos; la diferencia con
  445 son tests parametrizados. Quedan 8 fallas previas de la línea base de Windows.
- **`SANITY.md`:** la última corrida es del 2026-10-01, hace unos 60 días, aunque el archivo dice
  "fresco". Marcaba warn en arquitectura, seguridad (sin auth, rate limit ni tope de gasto), code
  sanity (`answer` contra `answer_trace`) y drift de docs (RAG sin código).
- **`CHANGELOG.md`:** 227 bullets, todos bajo `[Sin publicar]`. Nunca se consolidó por fecha
  (HANK-TECH-168 está blocked).

---

## 5. Observabilidad y evaluación

### 5.1 Trazas en vivo: MLflow

Fuentes: `src/chatbot/llm.py` y HANK-ADR-048.

Si `MLFLOW_TRACKING_URI` está definida, se activa `mlflow.anthropic.autolog()` (o
`openai.autolog()` con otros proveedores), en el experimento `Trace_AgroBot`.

Contenido de `mlflow.db`:

| Métrica | Valor |
|---|---|
| Trazas | 19 (18 OK, 1 ERROR por API key inválida) |
| Ventana | todas del 21-nov, 20:51 a 22:17 UTC |
| Latencia por llamada | media 3.438 ms, mediana ~3.490, mín. 1.076, máx. 8.379 |
| Tokens por llamada | ~14.365 de entrada y ~132 de salida |
| Cache | 0 tokens leídos, 0 creados |
| Costo trazado | USD 0,81 (≈ USD 0,045 por llamada, consistente con la tarifa de Sonnet de 3/15 USD por MTok) |
| Modelo | `claude-sonnet-4-6` |

- Las trazas son **pruebas manuales**: preguntas de datos, pruebas del multi-turno ("el primer
  número es 44, acordate") y preguntas sobre el modelo. Del modo SQL hay **una sola** llamada
  observada.
- **Granularidad:** cada traza tiene un solo span (`Messages.create`). No hay span raíz por
  consulta ni spans de tools o SQL; es la opción A de la ADR, y el árbol LLM → tool → LLM quedó
  diferido. `session_id` es NULL en todas.
- MLflow se usa solo como visor: `runs`, `metrics`, `assessments`, `scorers` y
  `evaluation_datasets` están vacíos.
- Los ~14k tokens de entrada salen del system prompt, las definiciones de tools y el historial. Al
  no haber `cache_control`, se pagan completos en cada llamada.

### 5.2 Evaluación offline: jurado

Fuentes: HANK-ADR-017/018 y `run-jurado.sh`.

Votan tres agentes con roles ortogonales (`data-analyst`, `code-reviewer`, `evaluador-dominio`) y
el veredicto sale por mayoría. La ADR justifica no usar N corridas del mismo juez: "mide
consistencia, no correctitud".

- **Ronda 1** (20 preguntas sintéticas): 14 votadas, 3 rechazadas, 4 sin consenso, ningún
  "aprueba" pleno. Salieron HANK-TECH-070..073.
- **Ronda 2** (24 preguntas reales × 2 variantes = 48): 16 rechazadas y 16 sin consenso. La tool
  coincidió con la pre-registrada 19 veces y no coincidió 29.
- **Costo real:** USD 101,47 en 313 votos, unos USD 0,32 por voto. Es 4,8 veces lo que documenta
  el README (USD 0,067), y la diferencia no está explicada.
- Un 33% de "sin consenso" muestra que la rúbrica no está calibrada. Es parte de la razón para
  separar jurado y auditor (ADR-025).

### 5.3 Evaluación offline: auditor de completitud

Fuentes: HANK-ADR-023/024/025 y `run-auditoria.sh`.

El golden set es `docs/preguntas/modelo/preguntas_modelo.json`: 84 preguntas modelo, 48 migradas
y 36 sin curar. Un auditor emite una boleta por respuesta con veredicto, score de 1 a 5, faltantes
tipados (prompt, tool, dato o conocimiento de dominio) y coincidencia de tool.

| Corrida | Modo | n | Aprueba | Con reservas | Rechaza | Error | Score medio | Score ≥4 | Faltantes |
|---|---|---|---|---|---|---|---|---|---|
| 20260914-185756 (base) | API real | 68 | 1 | 31 | 35 | 1 | 2,48 | 18 | 205 |
| 20261029-100710 (ronda 02) | `claude -p` | 40 | 1 | 30 | 9 | 0 | 3,35 | 21 | 104 |
| 20261103-204736 (ronda 03) | `claude -p` | 40 | 1 | 29 | 9 | 1 | 3,33 | 20 | 104 |

- **Totales:** 148 auditorías, con 3 aprueba, 90 con reservas y 53 rechaza. La tool coincide con la
  esperada en 34 casos y difiere en 60.
- **Ronda 03 contra 02:** 7 preguntas pasan de `no_tool` a `ok` y ninguna al revés; hay 8 cambios
  de tool y 7 de dataset, y `no_tool` baja de 13 a 6. Siguen sin tool P20, P22, P25, P31, P37 y
  P40.
- **El bucle de mejora funciona:** los faltantes se convirtieron en tickets.

| Faltante | n | Ticket |
|---|---|---|
| fecha-referencia-dataset | 24 | HANK-TECH-148 |
| columna-lluvia | 19 | HANK-TECH-120 |
| filtro-compuesto-campo-lote | 16 | HANK-TECH-118 |
| multiples-tool-calls | 11 | HANK-TECH-122 |
| ranking-top-n | 10 | HANK-TECH-119 |

- **Costo real de las auditorías:** USD 57,85 (28,16 + 14,73 + 14,96), entre USD 0,37 y 0,41 por
  pregunta. El README todavía dice que el costo "queda pendiente de medir".

### 5.4 Cómo leer la mejora

La lectura correcta es "mejoró, pero la magnitud no está demostrada". Tres variables cambian a la
vez:
1. **El set:** 68 preguntas del golden set contra 40 reales.
2. **El modo:** API real contra `claude -p`. Según HANK-ADR-043, la simulación agrega un prefijo
   del harness y la fecha del día, pasa las tools como texto y no valida el schema. El propio ADR
   dice que la API real "sigue siendo la referencia para mediciones formales".
3. **El código** entre corridas.

Con el criterio de la propuesta (score ≥4), la última ronda da **20/40 = 50%**, contra la meta de
80%.

### 5.5 Latencia de la respuesta completa

- **Agente real por API:** media 12,3 s y mediana 9,3 s por pregunta en la línea base. Incluye el
  loop y la explicación.
- **Simulado:** entre 32 y 50 s de media. No representa a la app.
- **App en vivo:** 3,4 s por llamada al LLM. Una consulta encadena entre 2 y 9 llamadas, pero
  MLflow no las agrupa.

### 5.6 Qué se mide y qué no

**Se mide:**
- por llamada al LLM: prompt, tools, tokens, costo y latencia (solo si MLflow está activo);
- por pregunta evaluada: veredicto, score, faltantes, tool contra la esperada, status y duración;
- el costo de cada juez.

**No se mide:**
- la consulta como unidad (pasos, reintentos, latencia de DuckDB);
- el uso real (sin `session_id`, feedback ni tráfico);
- **el diseño actual:** ninguna auditoría cubre el modo SQL ni el multi-turno, porque la última es
  del 3-nov y ambos son del 21-nov;
- la exactitud numérica contra un cálculo determinista;
- el acuerdo entre jueces o con un humano: "validación manual: 0", y `revision_manual.hecha=false`
  en las 148;
- las alertas o topes de costo y el ahorro posible con caching.

**Desbalance de costos:** evaluar costó ≈ USD 159, unas 200 veces lo trazado en uso (USD 0,81).

---

## 6. Costo de desarrollo por ticket

### 6.1 Metodología

1. Se tomaron los 218 tickets de `02-System/tickets.json`.
2. Se tomaron los 156 archivos de `history/*.json`. Uno pesa 0 bytes (`TECH-084_20260910-160815`),
   así que quedan 155 runs válidos. Los IDs viejos se normalizan con `02-System/id_map.json`.
3. **Tokens:** se usó `modelUsage` (por modelo, incluye subagentes) y no `usage` (solo el loop del
   coordinator). Hay validación cruzada: para HANK-TECH-059, `usage.csv` y `modelUsage` coinciden
   exactamente.
4. **USD:** `total_cost_usd`, el costo reportado por Claude Code. Coincide con la suma de
   `modelUsage.costUSD` en los 155 runs. Es costo de lista sobre la suscripción ("nocional"), no
   un cargo real de API.
5. **Fase:** heurística de keywords del título, tomada de `docs/eda/tickets_agrobot_hank/build_dataset.py`.
6. **Salida:** `costos_por_ticket.csv` (218 filas, 17 columnas), en esta carpeta.

### 6.2 Totales

| Métrica | Valor |
|---|---|
| USD | **253,48** |
| Runs | 155 (+1 vacío) |
| Tickets con dato | 128 de 218 (58,7%) |
| Tickets `done` sin dato | 21, hechos a mano o en conversación |
| Turns / duración | 1.383 turns / 17,0 h sumadas (no son horas de reloj) |
| Tokens totales | 463.317.356 |
| Cache-read | 421,9 M (91,1%) |
| Cache-creation | 32,7 M |
| Output | 6,24 M |
| Input sin cache | 2,52 M |

**Por modelo:** `claude-sonnet-5` USD 198,22; `claude-sonnet-4-6` 32,07; `claude-sonnet-5-5` 19,58;
`claude-haiku-4-5` 3,61 (casi todo en HANK-TECH-061).

**Distribución por ticket:** mediana USD 1,40, media 1,98, P25 0,77, P75 2,29, mínimo 0,43 y
máximo 15,72.

**Por período:**

| Período | Runs | Tickets | USD | Mediana/ticket | Media/ticket |
|---|---|---|---|---|---|
| ago–sep | 130 | 103 | 233,89 | 1,55 | 2,27 |
| oct–nov | 25 | 25 | 19,58 | 0,73 | 0,78 |

### 6.3 Costo por fase

| Fase | Tickets | Con dato | USD | % |
|---|---:|---:|---:|---:|
| Evaluación / golden set | 53 | 29 | 103,27 | 40,7 |
| Infra agéntica | 30 | 20 | 38,20 | 15,1 |
| UI Streamlit | 20 | 17 | 20,47 | 8,1 |
| Datos / CSV | 19 | 12 | 18,20 | 7,2 |
| Lógica de dominio | 20 | 9 | 13,36 | 5,3 |
| Gráficos / tools | 14 | 10 | 13,27 | 5,2 |
| Docs / presentación | 10 | 8 | 11,98 | 4,7 |
| Deploy / export | 11 | 7 | 10,60 | 4,2 |
| Agente / LLM | 16 | 6 | 8,61 | 3,4 |
| RAG / corpus | 4 | 1 | 7,16 | 2,8 |
| Tests / fixes | 7 | 3 | 3,34 | 1,3 |
| Otros | 9 | 3 | 2,66 | 1,0 |
| Entorno / setup | 5 | 3 | 2,34 | 0,9 |

**Validar que el bot responde bien costó más que construirlo.** El producto propiamente dicho (UI,
datos, dominio, gráficos y agente) suma USD 73,9, el 29%. Los USD 7,16 del RAG son el único costo
hundido visible: HANK-TECH-061 está bloqueado tras 4 runs.

La heurística de fase se equivoca a veces. HANK-TECH-215 ("UI nueva… FAQ") cae en Evaluación por
"FAQ", y HANK-TECH-209 (`consultar_sql`) también, por "answer_trace". Los porcentajes de oct–nov
son aproximados.

### 6.4 Los diez tickets más caros

| # | Ticket | Qué | Fase | USD | Runs | Tokens |
|---|---|---|---|---:|---:|---:|
| 1 | HANK-TECH-085 | Votación del jurado extendida a 24 preguntas | Evaluación | 15,72 | 3 | 37,2 M |
| 2 | HANK-TECH-080 | Primera votación del jurado (20 preguntas) | Evaluación | 10,44 | 3 | 20,9 M |
| 3 | HANK-TECH-084 | Ronda 2 con un subagente por pregunta | Evaluación | 9,68 | 3 | 15,9 M |
| 4 | HANK-TECH-079 | Orquestación del jurado: `run-jurado.sh` | Evaluación | 9,09 | 2 | 21,1 M |
| 5 | HANK-TECH-141 | Workflow de auditoría en el template | Evaluación | 7,64 | 1 | 18,8 M |
| 6 | HANK-TECH-061 | Corpus agronómico e ingesta (RAG) | RAG | 7,16 | 4 | 7,1 M |
| 7 | HANK-TECH-083 | Runner por pregunta y ensamblador | Evaluación | 6,21 | 2 | 14,6 M |
| 8 | HANK-TECH-128 | Orquestador `run-auditoria.sh` | Evaluación | 4,89 | 2 | 11,9 M |
| 9 | HANK-TECH-097 | Relevar estado visual + template | Infra agéntica | 4,66 | 2 | 10,9 M |
| 10 | HANK-TECH-132 | Primera corrida sobre el golden set | Evaluación | 4,63 | 3 | 9,3 M |

- **Top-10:** USD 80,1 (31,6%).
- **Reintentos:** 18 tickets con 2 o más runs suman USD 98,18 (38,7%).
- **Pareto:** 68 tickets (53% de los que tienen dato) concentran el 80% del costo.

### 6.5 La segunda iteración salió a mitad de precio

Los 25 tickets de oct–nov (precipitaciones, `warehouse.py`, `consultar_sql`, multi-turno,
`service.py`, proveedores y UI nueva) costaron USD 19,58 en ejecución, más unos USD 7,31 de
refinamiento estimado. Cada ticket se resolvió en **un solo run**, contra los 2 a 4 runs de la
fase del jurado. Tickets más chicos y mejor refinados bajaron el costo por ticket de USD 1,55 a
0,73.

### 6.6 El costo que no está en el history

`~/.claude/metrics/usage.csv` solo tiene filas de Hank del 21-nov, que coinciden con 27 sesiones
locales. Ese día:

| run_mode | Filas | USD est. |
|---|---:|---:|
| interactive (conversaciones, Opus) | 342 | 36,41 |
| refine | 57 | 7,31 |
| parallel (tickets) | 257 | 8,97 (real según history: 7,84) |

**Ese día, las conversaciones costaron 4,6 veces la ejecución de tickets.** Si el patrón se
repitió en agosto–noviembre, el costo real del proyecto es bastante mayor. El piso verificable es
**~USD 297** (253,48 + 7,31 + 36,41).

Cuidados al usar `usage.csv`:
- hay dos etiquetas de proyecto con 494 UUID compartidos, y la vieja tiene ~365 filas duplicadas.
  Solo se usó `Chatbot-Hank_agro`;
- `pricing.json` no tiene tarifas para los modelos 5-5, así que `cost_usd_est` queda vacío y se
  estimó con las tarifas de `opus-5` y `sonnet-5` como supuesto explícito.

### 6.7 Costo de operar el bot (no de desarrollarlo)

| Fuente | Costo por consulta |
|---|---|
| Propuesta | ~USD 0,003 (800 + 300 tokens). A tarifa de Sonnet esa cuenta ya da ~USD 0,007 |
| MLflow | ~USD 0,045 **por llamada**; una pregunta hace entre 2 y 9 |
| HANK-ADR-043 | ~USD 2 por 40 preguntas, ≈ USD 0,05 por pregunta |

El costo real es 15 a 20 veces la estimación de la propuesta, y no hay medición sistemática por
consulta (HANK-TECH-171 not_ready).

---

## 7. Límites

### 7.1 Evaluación

- **Lo publicado no es lo evaluado.** El modo SQL, el multi-turno y los proveedores son del 21-nov,
  y la última auditoría es del 3-nov.
- **Las dos últimas rondas son simuladas** con `claude -p`.
- **Juez sin calibrar:** 0 de 148 revisiones humanas, y el juez es de la misma familia de modelo
  que el agente. Es el sesgo que el propio HANK-ADR-017 quería evitar.
- **Sin baseline ni split dev/test:** HANK-TECH-157 ("comparación contra baseline") está cancelled.
- **La referencia está vacía:** la `respuesta_esperada` del golden set no está curada
  (HANK-TECH-165 blocked).
- **Los seguimientos multi-turno no se evalúan:** `answer_trace` es de un solo turno.

### 7.2 Correctitud

- Guardas regex eludibles: no detectan columnas calificadas y tienen backtracking exponencial
  (HANK-TECH-217). La guarda `dedup_by` también se puede eludir (218).
- HANK-TECH-202: lluvia agregada con `mean` y presentada como total anual.
- HANK-TECH-203: explicaciones que afirman datos que no salieron de ninguna tool call.
- HANK-TECH-071..074: semántica de agregación (`Lote_id`, suma de tasas, cobertura de nulos,
  revotar). Varios son P1.
- HANK-TECH-057 (HTTP 400 con `tool_use` en paralelo) y 058 (la UI se rompe si `_explain` no
  devuelve texto).
- No hay verificación determinística de que las cifras del texto coincidan con el resultado.

### 7.3 Seguridad

- Sin auth, rate limit (HANK-TECH-026) ni tope de gasto.
- Prompt injection vía valores del CSV, que se interpolan en el system prompt, y vía resultados
  SQL sin delimitar: HANK-TECH-024 pending P3. Es aceptable con un solo usuario y datos propios,
  no con otros datasets.
- Hardening diferido: path traversal, thread-safety de `llm.py` y lockfile (023..029).
- `output/ultimo_grafico.png` se sobreescribe en cada consulta, lo que genera colisiones con varios
  usuarios. El cliente LLM es un singleton global.

### 7.4 Costo y latencia

- Hasta 9 llamadas por pregunta, de ~14k tokens de entrada cada una, sin prompt caching.
- Sin circuit breaker por presupuesto ni por tokens.
- Las corridas se cortaron tres veces: dos por falta de crédito y una por key inválida.

### 7.5 Producto y dominio

- No hay temperatura (no responde heladas ni "año frío"), pronóstico ni finanzas.
- Siguen sin respuesta las preguntas de pronóstico o de causalidad climática (P37, P40, M081,
  M084) y las de ventanas discontinuas.
- Soporte animal es "capacidad potencial máxima", no una recomendación.
- La memoria no persiste entre sesiones, y los 5 turnos no llevan datos.
- Con modelos chicos la elección de tools empeora (HANK-ADR-049), y no hay benchmark entre
  proveedores.
- Con `sample.csv`, las preguntas relativas ("este año") quedan raras.

### 7.6 Repo y documentación

- El export va detrás del desarrollo: le falta la guarda de ADR-052 y las ADRs 048 y 052.
- El export no incluye la evaluación (`auditoria/`, `validacion/`, rondas). Tiene un link roto a
  `docs/arquitectura_sistema.md` y no trae Dockerfile ni Makefile.
- Git: 9 commits de un solo autor. Los aportes del fork entraron por copia.
- Hay deuda documental:
  - el RAG figura con ADR aceptada pero no tiene código;
  - el `.md` de ADR-002 todavía dice "Aceptada";
  - el README y `flujo_producto.md` están desactualizados;
  - el EDA de costos está desactualizado (subestima tokens 7 veces);
  - `SANITY.md` está vencido;
  - el CHANGELOG nunca se consolidó;
  - `01-Stories/` está vacío.

---

## 8. Contraste con IA Agéntica (IAA)

Hay dos marcos: la wiki de Cerebro (`~/Asistente/02-Cerebro/wiki/conceptos/`) y las clases más la
consigna (`~/Asistente/02-Cerebro/fuentes/iaa/`).

### 8.1 Qué pidió la cátedra (resumen por clase)

| Clase | Ideas clave |
|---|---|
| 13-ago | dataset representativo, anotación humana o LLM juez; el protocolo de anotación es lo difícil; guardrails y prompt injection |
| 20-ago | preferir lo determinístico; context rot (~40% de la ventana); harness; changelog append-only; tests como control de los loops; "no presentar PPTs con números inventados" |
| 3-sep | consigna del TP |
| 1-oct | CLAUDE.md, SDD, hooks, sensores (tests y LLM juez), ADR y changelog; el retrieval se evalúa aparte (NDCG, recall) |
| 8-oct | gradiente de autonomía; "calidad de tools = calidad de datos"; circuit breaker; prompt injection vía tools; tipos de memoria; "MVP cercano a producción, sin sobreingeniería" |
| 5-nov | definir el programa por input, output y tipos; DSPy; optimizar costos después de tener calidad |
| 12-nov | benchmark propio (examen + rúbrica + scoring function); Goodhart; inferencia local contra API |
| 19-nov | checklist de despliegue, sesgo de automatización, transparencia |

### 8.2 Lo que está bien aplicado

| Concepto | Aplicación | Nota |
|---|---|---|
| Preferir lo determinístico (20-ago, 8-oct) | gráficos con tools fijas; soporte animal en código; barrera en código contra `SUM` de la tasa | Alto |
| Gradiente de autonomía | dos modos: cadena corta (tool + explain) y loop ReAct con SQL, que solo abre autonomía donde las tools no alcanzan | Alto |
| Tools = calidad de datos (8-oct) | parametrizadas ("una tool con la institución como parámetro, no 50 tools"): `dataset`, `filters`, `group_by`; errores tipados aptos para el modelo | Alto |
| ReAct acotado | `_sql_loop` de 8 pasos, validación en el harness, último paso forzado a texto | Bien |
| Evaluador-optimizador liviano | `is_error` con un validador duro, el modelo corrige | Parcial |
| Context engineering / context rot | prompt modular, historial compacto sin reenviar `tool_result`, SQL truncado a 60 filas, `schema_summary` con cobertura temporal (resolvió el faltante más frecuente) | Medio–Bien |
| Memoria procedural | system prompt curado a mano (los prompts curados rinden mejor que los autogenerados) | Bien |
| Transparencia de límites (19-nov) | `prompt/limites.py`, 7 reglas | Alto |
| Benchmark propio (12-nov) | golden set `M###` append-only, pre-registro de la tool esperada, comparación entre rondas | Medio |
| Harness y agentic coding (20-ago, 1-oct) | 52 ADRs, CHANGELOG, agentes, reglas, hooks, 445 tests; "ADR (por qué) + changelog (qué)" | Muy alto |
| Utilidad real | productor real, dataset real de 176k filas, decisiones concretas | Alto |

### 8.3 Lo que falta o está flojo

| Criterio | Estado | Evidencia | Mejora |
|---|---|---|---|
| Hipótesis contra baseline con split dev/test (consigna) | **No cumple** | HANK-TECH-157 cancelled; sin split; 50% contra 80% | baseline zero-shot sin tools sobre un test fijo |
| Juez calibrado contra humano (13-ago) | Bajo | 0/148; misma familia de modelo; 33% sin consenso | 30 anotaciones, kappa, juez de otra familia, estabilidad (HANK-TECH-095) |
| Área RAG / retrieval evaluado (1-oct) | **No cumple** | ADR-011/012 aceptadas, `knowledge/` vacío, 060..064 abiertos | hacerlo con evaluación NDCG/recall o supersedir la ADR |
| Memoria | Básico | 5 turnos en texto; seguimientos sin evaluar | set multi-turno en `answer_trace` |
| Router / grafo mixto | Parcial | el LLM decide gráfico o SQL por prompt; no hay atajo determinístico | atajo para preguntas frecuentes o clasificador barato |
| Circuit breaker (8-oct) | Medio | hay límites de pasos, tiempo, filas e input; **no de presupuesto** | tope de tokens o USD por consulta, rate limit |
| Prompt injection vía tools (8-oct) | Bajo | HANK-TECH-024 pending | delimitar los valores interpolados y los resultados SQL; test adversarial |
| Guardrails de salida | Parcial | solo por prompt | check determinístico de cifras contra `summary` |
| Economía: costo y latencia por tarea (consigna) | Bajo | solo estimaciones; ningún fragmento registra `usage` | USD y p50/p95 por consulta con MLflow sobre el test |
| Observabilidad (skill) | Medio | MLflow opcional, 19 trazas, spans sueltos | traza por consulta (opción B) y reporte agregado |
| Inferencia local comparada (12-nov) | Bajo | el adaptador existe, pero no hay corrida comparativa | mismo test con un modelo local |
| Optimización de prompts (5-nov) | Bajo/manual | ciclo auditoría → ticket, sin algoritmo | al menos un barrido sistemático de variantes |
| Human in the loop (19-nov) | No cumple | el plan B (confirmar la interpretación) no está | confirmación opcional, midiendo tasa de rechazo |
| Repo replicable | Medio | sin Docker; export sin evaluación; links rotos | Dockerfile/Makefile; publicar la evaluación |
| Git distribuido (10%) | Bajo | 9 commits, 1 autor | commits por integrante o PRs del fork |
| Antecedentes de mercado y literatura | No verificado | — | revisar la propuesta completa |
| Regulación / transparencia | Sin evidencia | no se verificó si la UI avisa que responde una IA | aviso de "respuesta generada por IA" con los supuestos visibles |

### 8.4 Riesgo de lectura del evaluador

Hay 218 tickets y 52 ADRs para un MVP, y la clase del 8-oct pide "sin sobreingeniería". En la
defensa conviene encuadrarlo como **uso intensivo de asistentes de IA para construir**, que es
requisito de la consigna y fortaleza del proyecto, y no como complejidad del producto. En runtime
el producto es mono-agente; la parte multi-agente vive en el proceso de desarrollo.

### 8.5 Áreas de profundización: cómo declararlas

| Área de la consigna | Estado real | Recomendación |
|---|---|---|
| Tools / function calling | Fuerte | declararla como área principal |
| Orquestación | Media (loop ReAct con SQL, reintentos, último paso forzado) | declararla como segunda área, con la evolución ADR-002 → 047 como relato |
| Memoria | Básica (5 turnos) | mencionarla como complemento, no como área |
| Retrieval / context engineering | RAG ausente; context engineering del prompt sí existe | no presentar RAG; si se usa, enfocarlo en context engineering (prompt modular, schema summary) |

"Evaluación" no es un área de la consigna, es una skill: conviene presentarla como skill.

---

## 9. Recomendaciones priorizadas

Están ordenadas por retorno para la nota (25% de evaluación y costos) y por riesgo de producto. El
principio es **medir lo que existe antes de construir más**.

| # | Recomendación | Tickets | Impacto |
|---|---|---|---|
| 1 | **Medir el diseño actual:** correr el golden set con API real en modo SQL + multi-turno, con split dev/test fijo y baseline zero-shot sin tools | HANK-TECH-164, 207; reabrir 157 | cierra el hueco más grave (hipótesis contra baseline) |
| 2 | **Anclar el juez:** curar `respuesta_esperada`, 30 anotaciones humanas, kappa juez–humano, un juez de otra familia y estabilidad entre corridas | HANK-TECH-165, 056, 095 | da validez a todas las métricas de calidad |
| 3 | **Costo y freno:** USD y latencia p50/p95 por consulta, prompt caching del system prompt (~14k tokens por llamada, hoy 0% cache) y tope por pregunta | HANK-TECH-171, 172, 026 | responde la economía de la consigna; probablemente baja el costo por consulta varias veces |
| 4 | **Traza por consulta:** `@mlflow.trace` en `answer`, `_sql_loop` y `run_tool` (opción B de ADR-048), con `session_id` | nuevo | permite diagnosticar pasos, reintentos y errores de guarda |
| 5 | **Guardrails:** chequeo determinístico de cifras, delimitar datos del CSV y del SQL, arreglar regex | HANK-TECH-024, 217, 218, 202, 203 | correctitud y seguridad |
| 6 | **RAG: decidir.** Implementarlo con evaluación de retrieval o supersedir ADR-011..013 | HANK-TECH-060..064 | elimina la deuda "el registro dice que hace algo que no hace" |
| 7 | **Higiene del repo publicado:** sincronizar el export (ADR-052), publicar la evaluación, Dockerfile, arreglar links, commits distribuidos | — | replicabilidad e ingeniería (10%) |
| 8 | **Higiene de telemetría:** actualizar `pricing.json` con los modelos 5-5, deduplicar las etiquetas de `usage.csv`, regenerar el EDA de costos y el sanity | HANK-TECH-166 | que los próximos números sean confiables |

---

## 10. Discrepancias entre fuentes

| Tema | Fuente A | Fuente B | Explicación |
|---|---|---|---|
| USD total de desarrollo | EDA (10-oct): 233,89 | history hoy: 253,48 | el EDA corta el 15-sep; faltan 25 runs de oct–nov |
| Tokens | EDA: 65,2 M (`usage`) | `modelUsage`: 463,3 M | `usage` cubre solo el loop del coordinator. El USD coincide en ambas |
| Tickets | EDA: 180 | `tickets.json`: 218 | 38 tickets nuevos |
| Golden set | 68 (corrida base, HANK-ADR-024) | 84 (`preguntas_modelo.json` hoy) | se agregaron preguntas (HANK-TECH-187) después de la corrida base |
| Tests | `SANITY.md`: 284 | 409 funciones `def test_` / 445 passed | sanity vencido; la diferencia 409/445 son tests parametrizados |
| Costo por voto del jurado | README: USD 0,067 | `history/jurado`: USD 0,32 | no explicado (¿re-votos? ¿cambio de modelo?) |
| Sesiones | índice: 390 (776 filas) | con trabajo humano: 18 | sesiones headless e índice dañado |
| Costo del 21-nov en parallel | history: 7,84 | `usage.csv`: 8,97 | tarifa sustituta; los tokens coinciden exacto |
| Costo por consulta | propuesta: USD 0,003 | observado: ~0,05 por pregunta | prompt mucho mayor a 800 tokens y 2 a 9 llamadas |
| Proveedores en MLflow | HANK-ADR-049: solo Anthropic | `llm.py`: también `openai.autolog()` | ADR no actualizada |
| Estado de ADR-002 | `decisions.json`: supersedida | `.md`: "Aceptada" | el `.md` no se actualizó |

---

## 11. Fuentes

Repo de desarrollo (`~/Asistente/04-Proyectos/Chatbot-Hank_agro/`):

- **Producto:** `README.md`, `app.py`, `src/chatbot/{agent,service,warehouse,llm,llm_openai,config,data}.py`,
  `src/chatbot/charts/`, `src/chatbot/prompt/`, `pyproject.toml`, `tests/`.
- **Decisiones y backlog:** `02-System/decisions.json`, `02-System/decisions/` (ADR 002, 010,
  011, 017, 024, 025, 032, 037, 043, 044, 046–052), `02-System/tickets.json`,
  `02-System/id_map.json`.
- **Evaluación:** `docs/preguntas/auditoria/{AUDITORIA.md,auditoria.json,COMPARATIVA_20260915.md,FALTANTES.md}`,
  `docs/preguntas/validacion/VALIDACION.md`, `docs/preguntas/03-preguntas/03-comparacion_vs_02.md`,
  `docs/preguntas/modelo/preguntas_modelo.json`.
- **Costos y trazas:** `history/*.json`, `history/jurado/`, `history/auditoria/`, `mlflow.db`,
  `mlartifacts/`, `docs/eda/tickets_agrobot_hank/`.
- **Propuesta y consigna:** `docs/presentaciones/{00-consignas_del_trabajo,02-propuesta}.md`,
  `docs/00-primeras_aproximaciones.md`.
- **Proceso:** `docs/sessions.md`, `docs/sessions/`, `docs/MEMORY.md`, `SANITY.md`, `CHANGELOG.md`.
- **Antecedente:** `docs/presentacion-agrobot-hank/` (PPT de 15 slides del 10-oct).

Otros:

- **Export público:** `~/Asistente/04-Proyectos/AgroBot-Hank_solution/` (README, `src/`, `docs/`,
  git log).
- **Marco IAA:** `~/Asistente/02-Cerebro/wiki/conceptos/` (diseño agéntico, agentes y workflows,
  evaluación y riesgos, agentic coding, benchmarks, RAG, regulación) y
  `~/Asistente/02-Cerebro/fuentes/iaa/clase_*/resumen.md`.
- **Telemetría:** `~/.claude/metrics/usage.csv` y `pricing.json`.

**No verificado:** la revisión de antecedentes de mercado y literatura de la propuesta, las
transcripciones completas de las clases (solo se usaron los `resumen.md`) y si la UI avisa que las
respuestas son generadas por IA.
