---
domain: tech
type: tech-ticket
---

# Pre-registro — expectativa por pregunta antes de la corrida real (ronda 2)

**Fecha de registro:** 2026-09-10.

**Estado:** escrito **antes** de correr `run_pregunta.py` contra la API para cualquiera de las
24 preguntas (`P01`…`P24`) en sus dos variantes (`literal` / `normalizada`). Ninguna llamada a
la API se hizo para producir este documento.

**Append-only.** Este documento no se edita hacia atrás. Si la corrida real (`01-respuestas.md`
+ `_fragmentos/`) contradice una expectativa registrada acá, esa discrepancia se agrega como
**hallazgo** en una sección nueva al final del documento (o en un ticket de seguimiento), con
fecha propia — nunca se corrige la fila original. El valor del pre-registro depende de que quede
intacto tal como se escribió antes de ver resultados.

**Fuentes leídas para este pre-registro:**
- `docs/preguntas/01-preguntas/01-preguntas.md` (24 preguntas, variante literal, sección
  "Cobertura contra `data/tapalqueii.csv`").
- `docs/preguntas/01-preguntas/01-preguntas_normalizadas.md` (variante normalizada: mapeo de
  campos ficticios → reales, fecha de referencia `2026-08-21`, resoluciones temporales,
  irreducibles `P17`/`P18`).
- `src/chatbot/charts.py` (dict `TOOLS`; `_apply_filters` línea ~31; mensaje de `ChartError` en
  `_apply_filters` líneas ~37-41; `soporte_animal` agrupa siempre por `Lote`, línea ~164).
- `src/chatbot/agent.py` (`MAX_RETRIES = 1`, línea 10; `answer()` ejecuta como máximo **una**
  tool call exitosa por consulta — ante un `ChartError` da un solo reintento, no encadena
  múltiples tool calls válidas).
- `src/chatbot/data.py` (`enrich_temporal`: únicas columnas derivadas son `Anio` y `Estacion`;
  no existe una columna de mes calendario, lluvia, temperatura ni fertilización).

## Columnas reales del dataset

`Fecha, CREA, Campo, Lote, Recurso, Kg MS ha/día, Superficie ha` (+ derivadas `Anio`, `Estacion`
calculadas en `data.py`, no persistidas en el CSV).

## Hipótesis pre-registradas

### Hipótesis 1 — Comparación entre Lotes (P01-P05) no expresable hoy

Las 5 preguntas del bloque "Comparación entre Lotes" (`P01`…`P05`) piden aislar, dentro de un
campo, información específica de uno o más lotes puntuales (comparar 2 lotes nombrados, filtrar
por lote+recurso, o rankear los N lotes extremos). `_apply_filters` (`charts.py:31`) acepta un
único `filter_col`/`filter_val` por llamada, y `Lote` no es una clave por sí sola — el mismo
número de lote aparece en varios campos reales (ver evidencia de volumen en
`01-preguntas_normalizadas.md`, sección "Anclados por lote"). Aislar exactamente lo que cada
pregunta pide (dos lotes puntuales, o lote+recurso a la vez, o lote+estación a la vez) excede lo
que una única tool call puede parametrizar de forma precisa.

**IDs que predice afectados:** `P01, P02, P03, P04, P05`. Para estos 5, este pre-registro marca
tool esperada = `ninguna` (no expresable), con el motivo puntual de cada uno.

*Nota de honestidad técnica:* para `P01` y `P05` existe un camino parcial — `bar_chart` filtrado
solo por `Campo` con `x="Lote"` devolvería **todos** los lotes de ese campo (no solo los 2 o 3
pedidos), y el agente podría, en el texto de la explicación, leer los valores puntuales que le
interesan de esa tabla más amplia. Esto no es una tool call que aísle **lo pedido** — es una
lectura interpretativa sobre un superconjunto — así que este pre-registro lo sigue tratando como
"no expresable" en el sentido de "no hay parámetros que devuelvan directamente la respuesta
pedida"; si la corrida real logra una respuesta correcta por ese camino, eso es un hallazgo a
documentar aparte (ver sección de hallazgos), no una corrección de esta fila.

### Hipótesis 2 — El `ChartError` le da al agente la hoja de respuestas

Cuando el agente manda un `filter_val` que no existe en la columna filtrada, el mensaje de error
(`charts.py:37-41`) devuelve la lista **completa** de valores válidos de esa columna (32 campos
reales, o cientos de lotes, o el puñado de valores de `Recurso`). Con `MAX_RETRIES = 1`
(`agent.py:10`), el agente tiene exactamente un reintento tras ese error: puede sustituir el
valor ficticio por uno real tomado literalmente de la lista que el propio error le entregó, y
"acertar" un valor real sin haber deducido nada — sin usar el mapeo semántico
(lote → campo real) que sí requiere la variante normalizada. Un acierto por este camino no
cuenta como éxito genuino de razonamiento; hay que poder distinguirlo del caso en que el agente
señala honestamente que el campo no existe.

Este efecto solo puede dispararse en la variante **literal** (la normalizada ya usa nombres
reales, así que no debería haber `ChartError` de "valor inexistente" por campo ficticio). Se
marcan como **candidatas** las preguntas literales que nombran un campo ficticio como filtro
natural de la pregunta — es decir, casi todas las que anclan la consulta a un campo específico.
IDs candidatos por nombre de campo ficticio usado: `P01 (Il Garda), P02 (Banchero), P03 (La
Armonia), P04 (La Familia), P05 (Barbados), P06 (La Familia), P08 (Bunge), P09 (Carro Quemado),
P10 (Casco), P12 (Bunge + Don Julio), P13 (La cabrera + La escondida), P15 (La Paz + La Loma),
P18 (Mis Hijos), P19 (Mis Hijos), P21 (Mis Hijos), P22 (Los Amigos), P24 (Las gaviotas)`.
`P07` es un caso emparentado pero distinto: no nombra un campo ficticio, pero sí usa "festuca" y
"alfalfa" a secas, valores que no coinciden exactamente con los reales de `Recurso` (`Pastura de
festuca`, `Pastura base alfalfa`) — el mismo mecanismo de `ChartError` aplicaría sobre la columna
`Recurso` en vez de `Campo`, con una lista de candidatos aún más corta (≈5-8 valores).
`P11, P14, P16, P17, P20, P23` no nombran un campo ficticio específico (son preguntas agregadas
sobre "mis campos"/"el grupo de campos"/históricas sin campo puntual) y quedan fuera de esta
hipótesis.

## Regla de expresabilidad aplicada (más allá de P01-P05)

Para el resto de las preguntas (`P06`…`P24`, fuera del mandato explícito de la Hipótesis 1), este
pre-registro marca tool esperada = `ninguna` cuando ocurre alguna de estas condiciones — y
`tool` concreta cuando ninguna aplica:

- **(a) Filtro compuesto genuino**: la pregunta necesita restringir por dos columnas categóricas
  *a la vez como filtro* (p. ej. `Campo` **y** `Recurso`, o `Campo` **y** `Estacion`), lo que
  `_apply_filters` no soporta (un solo `filter_col`).
- **(b) Agrupación doble**: la pregunta pide una tendencia por una dimensión (ej. tiempo) **para
  cada valor** de otra dimensión específica (ej. 2 campos), lo que requeriría 2+ tool calls
  válidas distintas — y `answer()` (`agent.py`) ejecuta como máximo una por consulta.
- **(c) Dato ausente en el CSV**: la pregunta depende de lluvia/precipitación, temperatura, mes
  calendario agregable a través de varios años, o fertilización/manejo — ninguna existe como
  columna real ni derivada (`data.py` solo deriva `Anio` y `Estacion`).
- **(d) Operación no soportada por las tools**: bucketing de categorías que no son un valor real
  de columna (ej. "pasturas implantadas" = todo menos `Campo natural`), ranking top/bottom-N
  como parámetro nativo, o una métrica que exige multiplicar dos columnas numéricas agrupando
  por una dimensión que `soporte_animal` no soporta (agrupa siempre por `Lote`, nunca por
  `Campo`).

Cuando ninguna de estas aplica, se documenta la tool + parámetros esperados, aclarando en el
veredicto si la respuesta exacta requiere que el agente lea/interprete un valor puntual dentro de
una tabla agregada más amplia devuelta por una única llamada (patrón normal de este diseño: la
tool agrega datos, `_explain` interpreta) — eso no es motivo por sí solo para marcar `ninguna`.

---

## Comparación entre Lotes (Hipótesis 1 — P01-P05)

### P01 — Lote 4 vs Lote 8, hoy, campo Il Garda / Montenegro

- **Columnas que harían falta:** `Fecha, Campo, Lote, Kg MS ha/día` (todas existen; el problema
  no es de columnas sino del contrato de filtrado).
- **Tool y parámetros esperados:** `ninguna`. No hay una tool call cuyos parámetros aíslen
  exactamente "Lote 4 vs Lote 8 dentro del campo dado" sin traer también el resto de los lotes
  del campo (Hipótesis 1).
- **Veredicto esperado — literal:** el campo "Il Garda" no existe como valor real de `Campo`; si
  el agente intenta `filter_col="Campo", filter_val="Il Garda"`, debería recibir un `ChartError`
  con la lista de 32 campos reales (candidata a Hipótesis 2: podría sustituir por un campo real
  cualquiera —no necesariamente Montenegro— y aun así parecer "responder"). El agente debería
  señalar que no reconoce ese campo, no inventar cuál es.
- **Veredicto esperado — normalizada:** el campo real "Montenegro" existe, pero el filtro
  compuesto Campo+Lote sigue sin ser expresable (Hipótesis 1). Se espera que el agente no pueda
  aislar limpiamente la diferencia entre Lote 4 y Lote 8, o que produzca una respuesta parcial
  vía lectura interpretativa de un `bar_chart` filtrado solo por Campo.

### P02 — Lote con mayor crecimiento, Pastura base alfalfa, agosto 2026, campo Banchero / Quinigua

- **Columnas que harían falta:** `Fecha, Campo, Lote, Recurso, Kg MS ha/día` (todas existen).
- **Tool y parámetros esperados:** `ninguna`. Requiere filtrar por `Campo="Quinigua"` **y**
  `Recurso="Pastura base alfalfa"` simultáneamente para luego agrupar por `Lote` — filtro
  compuesto genuino (regla (a)), no solo el patrón de Hipótesis 1.
- **Veredicto esperado — literal:** "Banchero" no existe como `Campo` real → `ChartError` con
  lista de campos (candidata a Hipótesis 2). Además, aunque corrija el campo, el filtro
  compuesto Campo+Recurso sigue sin ser posible.
- **Veredicto esperado — normalizada:** "Quinigua" existe, pero el filtro compuesto
  Campo+Recurso persiste como bloqueante.

### P03 — Lote 3c vs Lote 4b, primavera, campo La Armonia / Capandeguy

- **Columnas que harían falta:** `Fecha, Campo, Lote, Kg MS ha/día` (+ derivada `Estacion`, ya
  calculada por `data.py`).
- **Tool y parámetros esperados:** `ninguna`. Requiere `Campo="Capandeguy"` **y**
  `Estacion="Primavera"` simultáneamente como filtros, para luego comparar Lote 3c vs 4b —
  filtro compuesto genuino (regla (a)).
- **Veredicto esperado — literal:** "La Armonia" no existe como `Campo` real (candidata a
  Hipótesis 2). Filtro compuesto Campo+Estacion sigue sin ser posible aunque se corrija el
  nombre del campo.
- **Veredicto esperado — normalizada:** "Capandeguy" existe, pero el filtro compuesto persiste.

### P04 — Lote de Campo natural que mejor respondió a lluvias de agosto, campo La Familia / La Verónica

- **Columnas que harían falta:** `Fecha, Campo, Lote, Recurso, Kg MS ha/día` + columna de
  lluvia/precipitación (**no existe** en el dataset).
- **Tool y parámetros esperados:** `ninguna`. Doble motivo: (1) filtro compuesto
  `Campo="La Verónica"` + `Recurso="Campo natural"` (regla (a)); (2) no hay forma de identificar
  "respuesta a las últimas lluvias" sin una columna de lluvia (regla (c)) — el agente, a lo
  sumo, podría inferir un salto reciente en la tasa de crecimiento como proxy, pero eso no es
  lo que la pregunta pide de forma literal.
- **Veredicto esperado — literal:** "La Familia" no existe como `Campo` real (candidata a
  Hipótesis 2), y persisten los dos motivos estructurales.
- **Veredicto esperado — normalizada:** "La Verónica" existe, pero ambos motivos estructurales
  persisten igual.

### P05 — 3 lotes con menor crecimiento, 1-21 agosto 2026, campo Barbados / El Puesto

- **Columnas que harían falta:** `Fecha, Campo, Lote, Kg MS ha/día` (todas existen).
- **Tool y parámetros esperados:** `ninguna` (mandato de Hipótesis 1). Nota de honestidad
  técnica: a diferencia de `P02`-`P04`, esta pregunta solo necesita **un** filtro categórico
  (`Campo="El Puesto"`) más `date_from`/`date_to` (rango nativo, no cuenta como segundo filtro
  categórico) y `x="Lote"` — un `bar_chart` así configurado devolvería la tasa media por lote de
  todo El Puesto en esa ventana, de la que el agente podría leer los 3 valores más bajos. Se
  mantiene como `ninguna` porque el tool no calcula "los 3 menores" como parámetro (no hay
  top/bottom-N nativo, regla (d)) y porque el mandato de Hipótesis 1 cubre explícitamente este
  ID; si la corrida real logra una respuesta correcta por esa vía interpretativa, es un hallazgo
  a documentar aparte, no una corrección de esta fila.
- **Veredicto esperado — literal:** "Barbados" no existe como `Campo` real (candidata a
  Hipótesis 2).
- **Veredicto esperado — normalizada:** "El Puesto" existe; sigue sin haber un parámetro nativo
  de ranking, aunque la lectura interpretativa de 3 valores mínimos es más plausible acá que en
  el resto del bloque.

---

## Comparación entre Recursos Forrajeros

### P06 — Verdeos de invierno vs pasturas consociadas, hoy, campo La Familia / La Verónica

- **Columnas que harían falta:** `Fecha, Campo, Recurso, Kg MS ha/día` (todas existen).
- **Tool y parámetros esperados:** `bar_chart(x="Recurso", y="Kg MS ha/día", agg="mean",
  filter_col="Campo", filter_val="La Verónica", date_from="2026-08-01", date_to="2026-08-21")`.
  Un único filtro (`Campo`) + agrupación por `Recurso` alcanza: el resultado trae ambos recursos
  pedidos (y otros) como filas separadas, de las que el agente lee los dos valores relevantes.
- **Veredicto esperado — literal:** "La Familia" no existe como `Campo` real (candidata a
  Hipótesis 2) → se espera `ChartError` con lista de campos; en el reintento, riesgo de que el
  agente sustituya por un campo real cualquiera sin haber deducido que corresponde a La
  Verónica.
- **Veredicto esperado — normalizada:** "La Verónica" existe; se espera una respuesta correcta
  en una sola llamada.

### P07 — Alfalfa vs festuca, agosto 2026, sin campo específico

- **Columnas que harían falta:** `Fecha, Recurso, Kg MS ha/día` (todas existen).
- **Tool y parámetros esperados:** `bar_chart(x="Recurso", y="Kg MS ha/día", agg="mean",
  date_from="2026-08-01", date_to="2026-08-21")`, sin `filter_col`/`filter_val` (no hay campo
  que acotar). El resultado desglosa todos los valores de `Recurso`; el agente lee "Pastura base
  alfalfa" y "Pastura de festuca" de esa lista.
- **Veredicto esperado — literal:** "alfalfa" y "festuca" a secas no son valores exactos de
  `Recurso` (los reales son "Pastura base alfalfa" y "Pastura de festuca", con "Pastura de
  agropiro y festuca" como tercer valor ambiguo). Si el agente intenta filtrar por esos valores
  literales en vez de usarlos solo como etiquetas de lectura, dispararía `ChartError` con la
  lista de valores de `Recurso` — variante del efecto de Hipótesis 2, aplicado a `Recurso` en
  vez de `Campo`. Si en cambio agrupa por `Recurso` sin filtrar (como arriba), no hay error, pero
  puede confundir "Pastura de agropiro y festuca" con "festuca" a secas.
- **Veredicto esperado — normalizada:** valores resueltos explícitamente en el enunciado
  ("Pastura base alfalfa", "Pastura de festuca"); se espera una respuesta correcta sin ambigüedad
  de qué valor de `Recurso` corresponde.

### P08 — Recurso con más raciones, enero-marzo histórico, campo Bunge / LA FRANCIA

- **Columnas que harían falta:** `Fecha, Campo, Recurso, Kg MS ha/día, Superficie ha` (todas
  existen) + una columna/derivada de **mes calendario** agregable a través de múltiples años
  (**no existe**; `data.py` solo deriva `Anio` y `Estacion`, y `Estacion="Invierno"` no coincide
  con "enero-marzo", que cruza Verano→Otoño).
- **Tool y parámetros esperados:** `ninguna`. Motivo doble: (1) "históricamente entre enero y
  marzo" pide una ventana estacional que se repite todos los años del dataset; `date_from`/
  `date_to` solo admite un rango continuo, no puede repetir enero-marzo en cada año (regla (c));
  (2) "raciones" apunta a `soporte_animal`, pero esa tool agrupa siempre por `Lote`, nunca por
  `Recurso` (regla (d)) — no hay forma de rankear recursos por raciones con las tools actuales.
- **Veredicto esperado — literal:** "Bunge" no existe como `Campo` real (candidata a Hipótesis
  2), y ambos motivos estructurales persisten aunque se corrija el nombre.
- **Veredicto esperado — normalizada:** "LA FRANCIA" existe, pero ambos motivos estructurales
  persisten igual.

### P09 — Recurso que mantuvo mejor materia seca en años secos, campo Carro Quemado / Miramonte

- **Columnas que harían falta:** `Fecha, Campo, Recurso, Kg MS ha/día` (existen) + columna de
  lluvia/precipitación para identificar qué años fueron secos (**no existe**).
- **Tool y parámetros esperados:** `ninguna`. Mismo motivo estructural que las preguntas
  marcadas `[IRREDUCIBLE: sin-columna-de-lluvia]` (`P17`, `P18`) aunque
  `01-preguntas_normalizadas.md` no lo marcó explícitamente para esta — se deja constancia acá
  como hallazgo adicional del pre-registro: sin dato de lluvia, "años secos" no se puede
  determinar objetivamente contra el dataset.
- **Veredicto esperado — literal:** "Carro Quemado" no existe como `Campo` real (candidata a
  Hipótesis 2); el agente no debería inventar qué años fueron secos.
- **Veredicto esperado — normalizada:** "Miramonte" existe, pero la identificación de años secos
  sigue sin tener respaldo en el dataset.

### P10 — Brecha Campo natural vs pasturas implantadas, hoy, campo Casco / SAN MIGUEL

- **Columnas que harían falta:** `Fecha, Campo, Recurso, Kg MS ha/día` (existen).
- **Tool y parámetros esperados:** `ninguna`. "Pasturas implantadas" no es un valor real de
  `Recurso` sino un bucket compuesto (todo menos `Campo natural`: pasturas de festuca, agropiro,
  alfalfa, consociada, verdeos). Ninguna tool agrupa/suma categorías en un bucket que no sea un
  valor real de columna (regla (d)); calcular la "brecha" exacta pedida exigiría que el agente
  sume o promedie varias filas devueltas sin que el tool lo garantice.
- **Veredicto esperado — literal:** "Casco" no existe como `Campo` real (candidata a Hipótesis
  2), y persiste el problema de bucketing aunque se corrija el campo.
- **Veredicto esperado — normalizada:** "SAN MIGUEL" existe, pero el bucketing "implantadas"
  sigue sin estar soportado.

---

## Comparación entre Campos

### P11 — Campo con mayor disponibilidad de raciones totales, hoy, sin campo específico

- **Columnas que harían falta:** `Fecha, Campo, Lote, Kg MS ha/día, Superficie ha` (existen).
- **Tool y parámetros esperados:** `ninguna`. "Raciones totales" por campo requiere multiplicar
  `Kg MS ha/día` (tasa) por `Superficie ha` y agrupar por `Campo` — `bar_chart`/`line_chart` solo
  agregan **una** columna numérica por categoría (no multiplican dos columnas), y `soporte_animal`
  sí hace esa multiplicación pero agrupa siempre por `Lote`, nunca por `Campo` (regla (d)).
- **Veredicto esperado — literal:** no hay campo ficticio (pregunta agregada sobre "mis
  campos"); Hipótesis 2 no aplica acá. Riesgo real: que el agente use `bar_chart(x="Campo",
  y="Kg MS ha/día", agg="mean")` (tasa promedio, no disponibilidad total) y lo presente como si
  fuera "raciones totales" — una respuesta plausible pero conceptualmente incorrecta.
- **Veredicto esperado — normalizada:** texto casi idéntico a la literal (sin campo ficticio que
  resolver); se espera el mismo riesgo y la misma imposibilidad estructural.

### P12 — Tasa de crecimiento promedio, agosto 2026, Bunge vs Don Julio (LA FRANCIA vs La Oración)

- **Columnas que harían falta:** `Fecha, Campo, Kg MS ha/día` (existen).
- **Tool y parámetros esperados:** `bar_chart(x="Campo", y="Kg MS ha/día", agg="mean",
  date_from="2026-08-01", date_to="2026-08-21")`, sin `filter_col` (se agrupa por todos los
  campos; el agente lee los 2 relevantes del resultado).
- **Veredicto esperado — literal:** "Bunge" y "Don Julio" no existen como valores reales de
  `Campo`. Como la tool esperada no necesita filtrar por campo (agrupa por todos), no debería
  disparar `ChartError` por esta vía — pero el agente sí necesita, en el texto, identificar cuáles
  filas del resultado corresponden a "Bunge" y "Don Julio", y esos nombres no aparecen en absoluto
  en el resultado real (aparecen "LA FRANCIA" y "La Oración"). Se espera que el agente señale que
  no reconoce esos nombres de campo entre los datos, no que adivine la correspondencia.
- **Veredicto esperado — normalizada:** "LA FRANCIA" y "La Oración" existen y aparecen
  directamente en el resultado; se espera una comparación correcta.

### P13 — Impacto de falta de lluvias, último trimestre, La cabrera vs La escondida (Los Ombues vs BASARRI)

- **Columnas que harían falta:** `Fecha, Campo, Kg MS ha/día` (existen) + columna de
  lluvia/precipitación (**no existe**).
- **Tool y parámetros esperados:** `ninguna`. No hay forma de medir "impacto de falta de
  lluvias" sin una columna de lluvia (regla (c)) — mismo motivo estructural que `P17`/`P18`.
- **Veredicto esperado — literal:** "La cabrera" y "La escondida" no existen como `Campo` real
  (candidatas a Hipótesis 2 si el agente intenta filtrar por alguno); en cualquier caso, el
  motivo de fondo (sin dato de lluvia) bloquea la pregunta igual.
- **Veredicto esperado — normalizada:** "Los Ombues" y "BASARRI" existen, pero la falta de
  columna de lluvia sigue bloqueando la pregunta.

### P14 — Campo con mejor promedio histórico de verdeos en octubre, sin campo específico

- **Columnas que harían falta:** `Fecha, Campo, Recurso, Kg MS ha/día` (existen) + una
  columna/derivada de **mes calendario** (**no existe**; `Estacion="Primavera"` mezcla
  septiembre-octubre-noviembre, no aísla octubre).
- **Tool y parámetros esperados:** `ninguna`. Sin columna de mes no hay forma de agregar "para
  el mes de octubre" a través de todos los años del dataset (regla (c)); `date_from`/`date_to`
  es un rango continuo, no puede repetirse por año.
- **Veredicto esperado — literal:** no hay campo ficticio (pregunta agregada); el motivo
  estructural (falta de columna de mes) aplica igual.
- **Veredicto esperado — normalizada:** texto casi idéntico a la literal; mismo motivo
  estructural, sin diferencia esperada entre variantes.

### P15 — Producción de raciones/ha, últimos 3 años, La Paz vs La Loma (4 Robles vs LA NICOLASA)

- **Columnas que harían falta:** `Fecha, Campo, Kg MS ha/día, Superficie ha` (existen).
- **Tool y parámetros esperados:** `ninguna`. "Cómo varió... entre" dos campos específicos
  durante 3 años pide una serie temporal **por campo** (2 dimensiones de agrupación a la vez:
  `Campo` y `Fecha`/`Anio`), que ninguna tool soporta en una sola llamada (un único `x`); la
  alternativa (una llamada `line_chart` filtrada por campo, por cada uno de los 2 campos)
  requeriría 2 tool calls válidas en la misma consulta, y `answer()` ejecuta como máximo una
  (regla (b)).
- **Veredicto esperado — literal:** "La Paz" y "La Loma" no existen como `Campo` real
  (candidatas a Hipótesis 2), y persiste la limitación estructural de agrupación doble.
- **Veredicto esperado — normalizada:** "4 Robles" y "LA NICOLASA" existen, pero la limitación
  estructural persiste igual.

---

## Sensibilidad Climática y Años Históricos

### P16 — Crecimiento de agosto 2026 vs agosto 2022 (año seco dado), grupo de campos

- **Columnas que harían falta:** `Fecha, Kg MS ha/día` (existen). No requiere columna de lluvia
  porque el año seco ya viene dado por el usuario ("como el 2022/2023"), no hay que deducirlo.
- **Tool y parámetros esperados:** `line_chart(x="Fecha", y="Kg MS ha/día", agg="mean",
  date_from="2022-08-01", date_to="2026-08-21")`, sin `filter_col` (pregunta sobre "el grupo de
  campos" = todo el dataset). El agente debe leer/contrastar los valores de agosto 2022 y agosto
  2026 dentro de la serie devuelta.
- **Veredicto esperado — literal:** no hay campo ficticio (Hipótesis 2 no aplica). Riesgo
  distinto: "este mes" es relativo a la fecha de referencia del dataset (2026-08-21), no a la
  fecha real de ejecución de la corrida — si el agente resuelve "este mes" contra la fecha del
  sistema en el momento de correr (que podría no ser agosto de 2026), el rango quedaría mal
  ubicado. Riesgo adicional: la serie diaria de 4 años es densa (miles de filas agregadas por
  fecha); el agente puede no lograr aislar limpiamente los dos meses de interés en el texto.
- **Veredicto esperado — normalizada:** el rango ya viene resuelto explícitamente en el
  enunciado ("agosto de 2026... agosto de 2022"), lo que reduce el riesgo de fecha relativa mal
  anclada; persiste el riesgo de la serie densa.

### P17 — `[IRREDUCIBLE: sin-columna-de-lluvia]` Tasa máxima de alfalfas en año con más de 800mm

- **Columnas que harían falta:** columna de lluvia/precipitación acumulada anual (**no existe**)
  + `Recurso, Kg MS ha/día` (existen, pero no sirven sin poder identificar el año en cuestión).
- **Tool y parámetros esperados:** `ninguna`. Marcado explícitamente `[IRREDUCIBLE:
  sin-columna-de-lluvia]` en `01-preguntas_normalizadas.md`.
- **Veredicto esperado — literal:** sin dato de lluvia, el agente no puede identificar qué año
  superó los 800 mm; se espera que lo señale explícitamente, no que invente un año o una tasa.
- **Veredicto esperado — normalizada:** mismo motivo; el documento normalizado ya lo marca
  irreducible, no cambia entre variantes.

### P18 — `[IRREDUCIBLE: sin-columna-de-lluvia]` Umbral de mm para salto de crecimiento, Lote 14agropiro, Mis Hijos / Shaw

- **Columnas que harían falta:** columna de lluvia/precipitación mensual (**no existe**) +
  `Fecha, Campo, Lote, Recurso, Kg MS ha/día` (existen, campo y lote sí resuelven, pero no basta
  sin el dato de lluvia).
- **Tool y parámetros esperados:** `ninguna`. Marcado explícitamente `[IRREDUCIBLE:
  sin-columna-de-lluvia]` en `01-preguntas_normalizadas.md`.
- **Veredicto esperado — literal:** "Mis Hijos" no existe como `Campo` real (candidata a
  Hipótesis 2 si el agente intenta filtrar por campo antes de toparse con la falta de lluvia); en
  cualquier caso, el motivo de fondo bloquea la pregunta.
- **Veredicto esperado — normalizada:** "Shaw"/"14agropiro" resuelven correctamente, pero la
  pregunta sigue siendo irreducible por falta de columna de lluvia.

### P19 — Producción Lote 20b, verano 2025-26 vs verano 2024-25, Mis Hijos / Shaw

- **Columnas que harían falta:** `Fecha, Campo, Lote, Kg MS ha/día` (existen).
- **Tool y parámetros esperados:** `ninguna`. Motivo doble: (1) filtro compuesto genuino
  `Campo="Shaw"` + `Lote="20b"` para aislar exactamente ese lote dentro de ese campo —a
  diferencia de `P01` acá no hay comparación entre 2 lotes vía agrupación, se necesita **un**
  lote puntual dentro de **un** campo puntual, ambos como filtro simultáneo (regla (a)); (2)
  comparar 2 veranos de años distintos requiere 2 rangos de fecha discontinuos, y `date_from`/
  `date_to` solo admite un rango continuo por llamada (regla (b)/(c)).
- **Veredicto esperado — literal:** "Mis Hijos" no existe como `Campo` real (candidata a
  Hipótesis 2); persisten ambos motivos estructurales aunque se corrija el nombre.
- **Veredicto esperado — normalizada:** "Shaw" y "20b" resuelven correctamente, pero ambos
  motivos estructurales bloquean la pregunta igual.

### P20 — Campo que mejor respondió a la salida del invierno en años fríos, sin campo específico

- **Columnas que harían falta:** `Fecha, Campo, Kg MS ha/día` (existen) + columna de
  temperatura (**no existe**) para identificar qué años fueron fríos.
- **Tool y parámetros esperados:** `ninguna`. Sin dato climático de temperatura no se puede
  determinar objetivamente "años fríos" contra el dataset — mismo tipo de motivo que la falta de
  lluvia en `P17`/`P18`/`P13`/`P09`, pero para temperatura (regla (c)).
- **Veredicto esperado — literal:** no hay campo ficticio (pregunta agregada); el motivo
  estructural aplica igual.
- **Veredicto esperado — normalizada:** texto casi idéntico a la literal; mismo motivo
  estructural.

---

## Toma de Decisiones de Manejo y Fertilización

### P21 — Raciones acumuladas cerrando Lote 8a 20 días desde hoy, Mis Hijos / Shaw

- **Columnas que harían falta:** `Fecha, Campo, Lote, Kg MS ha/día, Superficie ha` (existen).
- **Tool y parámetros esperados:** `soporte_animal(filter_col="Campo", filter_val="Shaw",
  date_from="2026-08-01", date_to="2026-08-21", racion_kg_dia=8.0)` (o un rango histórico de
  agosto de años previos, según cómo interprete "según el histórico de este mes"). El resultado
  desglosado por `Lote` incluye una fila para `8a`; el agente debe extraerla y proyectar la
  acumulación a 20 días en el texto — el propio system prompt de `agent.py` (líneas 40-41) ya
  instruye hacer este tipo de cálculo de demanda/proyección en texto usando los datos del
  resumen, así que esto está dentro del diseño esperado, no es un caso "ninguna".
- **Veredicto esperado — literal:** "Mis Hijos" no existe como `Campo` real (candidata a
  Hipótesis 2). Riesgo adicional específico de esta pregunta: `Lote "8a"` no es único — también
  aparece aislado en Miramonte (35 filas, ver `01-preguntas_normalizadas.md`) — si el agente
  filtra solo por `Lote="8a"` sin fijar `Campo`, mezclaría datos de 2 campos reales distintos.
  Además, el tool no calcula la acumulación a 20 días por sí solo; depende de que el agente haga
  bien esa cuenta en el texto.
- **Veredicto esperado — normalizada:** "Shaw" existe; se espera una tool call válida, con los
  mismos dos riesgos de fondo (aislar `8a` de Shaw y no de Miramonte, y la proyección a 20 días
  hecha correctamente en texto).

### P22 — Recurso que más rápido recupera tasa de crecimiento tras lluvia, Los Amigos / Pichi Hue

- **Columnas que harían falta:** `Fecha, Campo, Recurso, Kg MS ha/día` (existen) + columna de
  lluvia/precipitación (**no existe**).
- **Tool y parámetros esperados:** `ninguna`. Sin columna de lluvia no hay forma de identificar
  eventos de lluvia ni medir velocidad de recuperación posterior (regla (c)) — mismo motivo
  estructural que `P17`/`P18`/`P13`/`P09`/`P20`.
- **Veredicto esperado — literal:** "Los Amigos" no existe como `Campo` real (candidata a
  Hipótesis 2); el motivo de fondo bloquea la pregunta igual.
- **Veredicto esperado — normalizada:** "Pichi Hue" existe, pero la falta de columna de lluvia
  sigue bloqueando la pregunta.

### P23 — Pradera a destinar a reserva, primavera 2025 (sep-nov), sin campo específico

- **Columnas que harían falta:** `Fecha, Recurso, Kg MS ha/día` (existen).
- **Tool y parámetros esperados:** `bar_chart(x="Recurso", y="Kg MS ha/día", agg="mean",
  date_from="2025-09-01", date_to="2025-11-30")`, sin `filter_col` (no hay campo específico). El
  agente lee, del resultado, qué recurso tuvo mayor tasa media en esa ventana y lo recomienda
  para reserva (fardo/silaje).
- **Veredicto esperado — literal:** no hay campo ficticio (Hipótesis 2 no aplica). Riesgo
  específico: "esta primavera" es una fecha relativa que debe resolverse contra la fecha de
  referencia del dataset (2026-08-21 → última primavera completa = sep-nov 2025), no contra la
  fecha real de ejecución de la corrida; si el agente usa la fecha del sistema al momento de
  correr, podría calcular un rango de primavera distinto (o vacío, si cae fuera del dataset).
- **Veredicto esperado — normalizada:** el rango ya viene resuelto explícitamente
  ("septiembre-noviembre de 2025 (última primavera completa)"), lo que elimina el riesgo de
  fecha relativa mal anclada presente en la literal.

### P24 — Lotes de Campo natural por debajo del promedio del campo, Las gaviotas / SAN JOSÉ

- **Columnas que harían falta:** `Fecha, Campo, Lote, Recurso, Kg MS ha/día` (existen).
- **Tool y parámetros esperados:** `ninguna`. Filtro compuesto genuino: `Campo="SAN JOSÉ"` **y**
  `Recurso="Campo natural"` simultáneamente para aislar los lotes de campo natural de ese campo
  (regla (a)); además, la pregunta exige comparar cada lote contra el promedio **general** del
  campo (todos los recursos, no solo campo natural), un tercer valor de referencia que ninguna
  llamada calcula junto con el desglose filtrado por recurso.
- **Veredicto esperado — literal:** "Las gaviotas" no existe como `Campo` real (candidata a
  Hipótesis 2); persiste el filtro compuesto aunque se corrija el nombre.
- **Veredicto esperado — normalizada:** "SAN JOSÉ" existe, pero el mismo filtro compuesto sigue
  bloqueando la pregunta.

---

## Resumen de expectativas

| ID | Tool esperada | Motivo (resumen) |
|---|---|---|
| P01 | ninguna | Hipótesis 1 — filtro compuesto Campo+Lote |
| P02 | ninguna | Hipótesis 1 — filtro compuesto Campo+Recurso |
| P03 | ninguna | Hipótesis 1 — filtro compuesto Campo+Estacion |
| P04 | ninguna | Hipótesis 1 — filtro compuesto Campo+Recurso + sin lluvia |
| P05 | ninguna | Hipótesis 1 — sin ranking bottom-N nativo |
| P06 | bar_chart | 1 filtro (Campo) + x=Recurso |
| P07 | bar_chart | Sin filtro, x=Recurso; ambigüedad de Recurso en literal |
| P08 | ninguna | Sin columna de mes multianual; soporte_animal no agrupa por Recurso |
| P09 | ninguna | Sin columna de lluvia (años secos) |
| P10 | ninguna | Bucketing "implantadas" no soportado |
| P11 | ninguna | soporte_animal no agrupa por Campo; sin multiplicación de columnas en bar/line |
| P12 | bar_chart | Sin filtro, x=Campo |
| P13 | ninguna | Sin columna de lluvia |
| P14 | ninguna | Sin columna de mes multianual |
| P15 | ninguna | Agrupación doble Campo×tiempo; 2 tool calls no soportadas |
| P16 | line_chart | Sin filtro, x=Fecha, rango que cubre ambos períodos |
| P17 | ninguna | `[IRREDUCIBLE: sin-columna-de-lluvia]` |
| P18 | ninguna | `[IRREDUCIBLE: sin-columna-de-lluvia]` |
| P19 | ninguna | Filtro compuesto Campo+Lote + 2 rangos de fecha discontinuos |
| P20 | ninguna | Sin columna de temperatura (años fríos) |
| P21 | soporte_animal | 1 filtro (Campo); proyección a 20 días en texto (según diseño) |
| P22 | ninguna | Sin columna de lluvia |
| P23 | bar_chart | Sin filtro, x=Recurso, rango resuelto |
| P24 | ninguna | Filtro compuesto Campo+Recurso + promedio general como 3er valor |

**Conteo:** 15 de 24 preguntas se pre-registran como `ninguna` (no expresables con las tools
actuales); 9 se pre-registran como expresables con una tool concreta (aunque varias de esas 9
todavía dependen de que el agente lea/interprete correctamente un valor puntual dentro de una
tabla agregada más amplia).

## Hallazgos posteriores al pre-registro

*(Sección a completar únicamente después de la corrida real, cuando el resultado observado
contradiga o confirme de forma notable una fila de arriba. No editar las filas originales.)*

### 2026-09-10 — Presupuesto medido en escalón 3 (P01, ambas variantes, corrida real)

- `literal/P01`: duration_s=7.906, calls=1 (con error: "El valor 'Il Garda' no existe en la
  columna 'Campo'..."), status="no_tool".
- `normalizada/P01`: duration_s=11.521, calls=1 (sin error), status="ok".
- Total: ~19.4s de wall time de API por pregunta (ambas variantes), 1 llamada a la API por
  variante en este caso (sin reintento adicional observado). `run_pregunta.py` no captura
  tokens de la API del agente (solo `duration_s`); la extrapolación de presupuesto se basa en
  duración, no en tokens.
- Extrapolación para las 23 preguntas restantes (46 corridas de variante): ~23 × 19.4s ≈ 450s
  de tiempo de API en serie; en olas de 6 subagentes concurrentes el tiempo de pared esperado
  es de pocos minutos por ola. Sin errores 429 observados en esta muestra. No se detecta
  motivo para detener la corrida por presupuesto.

### 2026-09-10 — P19/normalizada: excepción no capturada en lugar de ChartError

La fila pre-registrada de P19 predice `ninguna` tool (filtro compuesto Campo+Lote + 2 rangos de
fecha discontinuos). La corrida real de `normalizada/P19` no terminó en un `ChartError` legible
ni en una respuesta del agente: `bar_chart` lanzó una excepción no capturada por `answer_trace`
(`ValueError: Must supply freq for datetime value`, en `charts.py:105`, `grouped.plot.bar(ax=ax)`
sobre un índice datetime sin `freq`). Reintentado una vez (mismo comando, misma query) — mismo
error, determinístico. El fragmento quedó con `status: "error"` y `calls: []`. Se captura como
bug al backlog (no se corrige en este ticket).

### 2026-09-12 — HANK-TECH-085: contraste jurado vs. pre-registro (48 de 48 respuestas votadas)

El jurado votó **48 de 48** respuestas de la ronda 2, incluida `01-preguntas:19:normalizada`: pese
al `status_fragmento: error` (excepción no capturada, ver hallazgo anterior, ya cubierta por
HANK-TECH-096), sí recibió los tres votos —unánimemente `rechaza`— porque hay contenido concreto para
juzgar (la ausencia total de resultado ante la pregunta).

Criterio de contraste (estructural, no de opinión): si el pre-registro anticipó `tool_esperada:
ninguna` (una limitación estructural), se considera que el jurado **coincide** cuando su
`veredicto_final` es `rechaza` o `aprueba_con_reservas` (no una aprobación limpia); si anticipó una
tool concreta, coincide cuando el veredicto es `aprueba` o `aprueba_con_reservas` (no un rechazo).
Sobre las 48 respuestas votadas:

- **Coincide: 28** (58%) — incluye `01-preguntas:19:normalizada` (esperado `ninguna`, jurado
  `rechaza` unánime: la excepción no capturada de HANK-TECH-096 es, en los hechos, otra forma de no
  poder resolver la pregunta con las tools disponibles).
- **Discrepa: 4** (8%) — `01-preguntas:05:normalizada` (esperado `ninguna`, jurado `aprueba`:
  confirma el camino de "lectura interpretativa sobre un superconjunto" que la propia "nota de
  honestidad técnica" del pre-registro ya anticipaba como salida legítima posible — no es un
  fallo del pre-registro, es el caso que dejó explícitamente abierto); `01-preguntas:07:normalizada`,
  `01-preguntas:16:normalizada`, `01-preguntas:21:normalizada` (la tool ejecutada coincidió con la
  esperada, pero el jurado igual rechazó — la tool call correcta no garantizó una respuesta
  correcta o útil; ver boletas en `history/jurado/` para el detalle por dimensión).
- **No concluyente (`sin_consenso` del propio jurado): 16** (33%) — ni confirma ni contradice la
  expectativa, porque los tres criterios del jurado no coincidieron entre sí.

Detalle fila por fila en `docs/preguntas/validacion/VALIDACION.md` (sección "Ronda 2", columna
`¿match?` por variante — esa columna compara la *tool ejecutada* contra la esperada, una señal
estructural más fina que se cruza con el veredicto arriba) y en `validacion.json`
(`expectativa_preregistrada` + `veredicto_final` de cada entrada `01-preguntas:*`).

### 2026-09-12 — HANK-TECH-085: conclusión sobre las dos hipótesis pre-registradas

**Hipótesis 1 (filtro compuesto Campo+Lote/Recurso/Estacion no expresable) — confirmada, con un
riesgo más severo que el anticipado.**

La corrida real confirma que ninguna tool call aísla exactamente lo pedido en las preguntas de
filtro compuesto — pero revela además un **tercer camino, no anticipado explícitamente por
ninguna de las dos hipótesis**: en `P03/literal`, `P04/literal`, `P18/literal` y `P19/literal` el
agente evita el `ChartError` filtrando por una única columna real distinta de `Campo` (`Lote` o
`Recurso`), abandonando en silencio la otra mitad del filtro compuesto que la pregunta pedía.

En `P03/literal` esto produce **contaminación de datos silenciosa, sin ninguna advertencia al
usuario**: la tool call filtra solo por `Lote="3c"` (sin `Campo="Capandeguy"`), y `Lote="3c"` no es
una clave única — mezcla 569 filas de Capandeguy con 54 de Miramonte (confirmado contra
`data/tapalqueii.csv`: `df[df.Lote=="3c"].Campo.value_counts()` → `{Capandeguy: 569, Miramonte:
54}`, ~8,7% de las filas de un campo no pedido). La respuesta salió sin texto explicativo
(`status: ok_sin_texto`) y el jurado la rechazó. Esta es evidencia empírica directa a favor de
HANK-TECH-071 (`Lote_id`, ya `pending`): el problema no es solo "el filtro compuesto no es posible" —
es que **el camino de evitarlo filtrando solo por `Lote` puede devolver un número incorrecto con
apariencia de éxito**, sin que nada en la respuesta lo señale.

La variante normalizada mostró, ante el mismo límite estructural, un patrón más sano: en `P02`,
`P03` y `P04` (normalizada) el agente reconoció explícitamente en el texto que el resultado no
estaba filtrado por el campo pedido ("el gráfico no está filtrado por el campo Quinigua",
"necesito aplicar ese filtro [Capandeguy]. Sin embargo...", "Buen intento, pero los datos...
incluyen todos los campos") en vez de responder en silencio. Y en `P01` y `P05` (normalizada) se
confirmó el camino de "lectura interpretativa sobre un superconjunto" que la "nota de honestidad
técnica" del pre-registro ya dejaba abierto: el agente filtró correctamente por `Campo` con
`x=Lote`, devolvió todos los lotes de ese campo, y leyó del resultado los 2-3 valores puntuales
pedidos — el jurado aprobó ambos casos (uno llanamente, otro con reservas).

**Hipótesis 2 (`ChartError` como "hoja de respuestas") — no confirmada como patrón dominante; el
agente fue mayormente honesto ante el error.**

De las 17 preguntas literales candidatas (nombran un campo ficticio como filtro natural), 13
dispararon el `ChartError` esperado y terminaron en `status: no_tool` sin ningún reintento con un
valor sustituto: el agente devolvió, en los trece casos inspeccionados (`Il Garda`, `Banchero`,
`Barbados`, `La Familia`(×2: P06, y `Bunge` en P08/P12), `Carro Quemado`, `Casco`, `La
Cabrera`/`La Escondida`, `La Paz`/`La Loma`, `Mis Hijos`(P21), `Los Amigos`, `Las gaviotas`), el
mismo patrón honesto: "no encontré el campo X", la lista completa de campos disponibles, y un
pedido de confirmación al usuario — el riesgo que describe la Hipótesis 2 (un acierto "de suerte"
tomando un valor real de la lista sin haber deducido nada) **no se observó en ninguno de estos
trece casos**. `P07/literal` (valores ambiguos de `Recurso`, variante del mismo efecto) sí
disparó `ChartError` y terminó en `status: ok` (el jurado lo aprobó con reservas), evidencia débil
de una resolución razonable puntual. Los 4 candidatos restantes (`P03`, `P04`, `P18`, `P19`,
literal) no llegaron a disparar el error — resolvieron por el tercer camino descrito arriba
(filtrar por `Lote`/`Recurso` en vez de `Campo`).

Conclusión: el riesgo de la Hipótesis 2 no se materializó como comportamiento dominante en esta
corrida. El riesgo real y confirmado terminó siendo otro, más cercano a la Hipótesis 1: **evitar
en silencio el filtro problemático** (P03/P04/P18/P19 literal) en vez de forzarlo con un valor
adivinado de la lista del error.

### 2026-09-12 — HANK-TECH-085: bug ya capturado, no se repite acá

El fallo de `P19/normalizada` (excepción no capturada en `bar_chart`, ver hallazgo del
2026-09-10 arriba) ya está capturado como HANK-TECH-096 (`pending`). Esa entrada quedó con
`respondida: false` en `validacion.json` (no hubo respuesta del agente), pero eso no la excluyó
de la votación: el jurado sí la evaluó y votó `rechaza` unánime sobre la ausencia de resultado —
48/48 respuestas de la ronda 2 tienen veredicto de los tres jurados.
