---
domain: tech
type: tech-ticket
---

# Preguntas — tercera ronda (Tasas de crecimiento, campos reales)

### Procedencia

- **Quién las formuló:** productor/asesor real del dominio agropecuario (rol; no se provee
  nombre propio).
- **Fecha de recopilación:** 2026-10-27.
- **Canal:** documento `Preguntas.docx` aportado por el usuario del proyecto, sin formulario
  intermedio (ver HANK-ADR-041 / HANK-ADR-042).
- **Fuente cruda:** [`02-preguntas_fuente.txt`](./02-preguntas_fuente.txt), texto plano del docx
  (`textutil -convert txt -stdout`) tal como se recibió, sin normalizar. Incluye también las
  preguntas de las categorías que quedan fuera de esta corrida.
- **Alcance de esta corrida:** 40 preguntas (posiciones 1-48 del docx sin los títulos de
  categoría; la posición 49, "Diferencias entre Lotes y Recursos Forrajeros", es título y las
  categorías siguientes quedan fuera). Solo variante literal; no hay variante normalizada.
- **Texto:** `P01`..`P24` son idénticas a `01-preguntas/01-preguntas.md` (para que el dedup por
  `hash_texto` reuse las corridas de la ronda 2 literal). `P25`..`P40` son las del docx sin las
  comillas exteriores.

### Intención por categoría

- **Comparación entre Lotes:** decidir a qué lote del mismo campo mandar o priorizar hacienda (p. ej. el rodeo de ordeñe) según cuál está creciendo mejor ahora.
- **Comparación entre Recursos Forrajeros:** decidir qué recurso forrajero del mismo campo conviene aprovechar o destinar en un momento dado (verdeo vs. pastura, alfalfa vs. festuca).
- **Comparación entre Campos:** decidir cómo distribuir hacienda o priorizar recursos entre distintos campos de la misma empresa/administración.
- **Sensibilidad Climática y Años Históricos:** entender cómo la lluvia y los años secos o fríos afectan el crecimiento, para anticipar el comportamiento del recurso forrajero.
- **Toma de Decisiones de Manejo y Fertilización:** decidir una acción de manejo concreta (cerrar un lote, destinar a reserva, dar descanso) según el estado actual de crecimiento.
- **Comparaciones Cruzadas Avanzadas:** cruzar lote, recurso y campo a la vez para comparar rendimientos entre combinaciones (mismo recurso en dos campos, mejor/peor lote por campo, estabilidad interanual).
- **Cálculo de Raciones y Dinámica de Carga:** traducir tasa de crecimiento a kg de MS por hectárea, raciones acumuladas y eficiencia del pasto generado, para dimensionar la carga.
- **Monitoreo y Comparativa de Tasa de Crecimiento:** monitorear la tasa de crecimiento actual de un campo, recurso o lote y compararla con su propio histórico o con otros lotes.
- **Interacción con el Clima y Precipitaciones:** estimar cómo el clima (lluvia, sequía, pronóstico) modifica la producción de pasto respecto al histórico.

## Comparación entre Lotes (Dentro del mismo campo)

- **P01** — ¿Qué diferencia de tasa de crecimiento tengo hoy entre el Lote 4 y el Lote 8 de mi campo (Il Garda)?
- **P02** — ¿Cuál es el lote con mayor crecimiento activo este mes con pastura base alfalfa para mandar el rodeo de ordeñe en Banchero?
- **P03** — Comparame la producción histórica del Lote 3c contra el Lote 4b durante la primavera en La Armonia.
- **P04** — ¿Qué lote con campo natural respondió mejor a las últimas lluvias del mes en La Familia?
- **P05** — Decime cuáles son los 3 lotes con menor tasa de crecimiento en lo que va del mes para Barbados.

## Comparación entre Recursos Forrajeros (Mismo campo)

- **P06** — ¿Qué rinde más en este momento: los verdeos de invierno o las pasturas consociadas en La Familia?
- **P07** — ¿Cómo viene la tasa de crecimiento de la alfalfa comparada con la festuca este mes?
- **P08** — Históricamente, ¿cuál recurso me da más raciones entre enero y marzo en Bunge?
- **P09** — En años secos, ¿qué recurso forrajero mantuvo mejor la producción de materia seca en Carro Quemado?
- **P10** — ¿Cuál es la brecha de crecimiento entre el campo natural y las pasturas implantadas hoy en Casco?

## Comparación entre Campos (Misma empresa / administración)

- **P11** — ¿Cuál de mis campos tiene hoy la mayor disponibilidad de raciones totales?
- **P12** — Comparame la tasa de crecimiento promedio de Bunge contra Don Julio este mes.
- **P13** — ¿En cuál de los dos campos impactó más la falta de lluvias del último trimestre (La cabrera o La escondida?
- **P14** — ¿Qué campo tiene el mejor promedio histórico de crecimiento de verdeos para el mes de octubre?
- **P15** — ¿Cómo varió la producción de raciones por hectárea entre La Paz y La Loma en los últimos 3 años?

## Sensibilidad Climática y Años Históricos

- **P16** — ¿Cómo se compara el crecimiento de este mes con el mismo mes de un año seco como el 2022/2023 para el grupo de campos?
- **P17** — En un año con más de 800 mm acumulados, ¿cuál fue la tasa máxima que alcanzaron las alfalfas?
- **P18** — ¿A partir de cuántos milímetros de lluvia en el mes empiezo a ver un salto en la tasa de crecimiento del Lote 14agropiro de Mis Hijos?
- **P19** — Comparame la producción del Lote 20b en este verano contra el verano del año pasado en Mis Hijos.
- **P20** — ¿Qué campo respondió mejor a la salida del invierno en los años fríos?

## Toma de Decisiones de Manejo y Fertilización

- **P21** — Si cierro el Lote 8a durante 20 días desde hoy, ¿cuántas raciones estimadas voy a acumular según el histórico de este mes en Mis Hijos?
- **P22** — ¿Cuál es el recurso forrajero de Los Amigos que más rápido recupera la tasa de crecimiento después de una lluvia?
- **P23** — ¿Qué pradera me conviene destinar a reserva (fardo/silaje) según las tasas de crecimiento de esta primavera?
- **P24** — ¿Qué lotes de campo natural están creciendo por debajo del promedio del campo Las gaviotas y necesitan descanso?

## Comparaciones Cruzadas Avanzadas (Lote vs. Recurso vs. Campo)

- **P25** — ¿El lote de ryegrass del Campo Gabi está rindiendo más que el de ryegrass del Campo La Paz?
- **P26** — ¿Qué campo tiene la brecha más grande entre sus lotes de mejor y peor producción hoy para campos naturales?
- **P27** — Comparame la tasa de crecimiento promedio histórica de los verdeos de 'Banchero' contra las pasturas de 'Casco'.
- **P28** — ¿Qué recurso forrajero me dio la producción más estable entre años a lo largo de los últimos 7 años en todos los campos?

## Cálculo de Raciones y Dinámica de Carga

- **P29** — ¿Cuántos kilos de materia seca por hectárea por día estoy produciendo en promedio en todo el establecimiento Casco?
- **P30** — Comparame las raciones acumuladas por hectárea durante los últimos 25 días entre el Lote 6 A y 16 A (festuca) de El Progreso.
- **P31** — Ranking de campos según la cantidad de kilos de pasto generados por milímetro de lluvia caído.

## Monitoreo y Comparativa de Tasa de Crecimiento

- **P32** — ¿Cuál es la tasa de crecimiento promedio de El Puesto este mes?
- **P33** — ¿Cómo viene la tasa de crecimiento de la alfalfa este mes en comparación con el promedio histórico?
- **P34** — ¿Qué lote es el que está creciendo más rápido esta semana en Ronald?
- **P35** — ¿Qué lote es el que está creciendo más rápido esta semana en todos los campos del grupo?
- **P36** — ¿Cuál fue el mes de mayor producción de pasto en el lote 4 el año pasado en el Bajito?

## Interacción con el Clima y Precipitaciones

- **P37** — Con las lluvias de esta semana, ¿cuánto debería aumentar la tasa de crecimiento de los verdeos de Santa Fé?
- **P38** — ¿Cómo afectó la sequía del año pasado a la producción de pasturas respecto al promedio histórico?
- **P39** — ¿Cuánto cayó la producción de pasto respecto al histórico en los meses con menos de 30 mm de lluvia?
- **P40** — Si el pronóstico da 50 mm para este mes, ¿qué crecimiento de pasto puedo esperar en las pasturas?

### Tabla de correspondencia

| Pxx | Posición en el docx | P de `01-preguntas` | Nota |
|---|---|---|---|
| P01 | 1 | P01 | Idéntica a 01. |
| P02 | 2 | P02 | Idéntica a 01. |
| P03 | 3 | P03 | Idéntica a 01. |
| P04 | 4 | P04 | Idéntica a 01. |
| P05 | 5 | P05 | Idéntica a 01. |
| P06 | 7 | P06 | Idéntica a 01. |
| P07 | 8 | P07 | Idéntica a 01. |
| P08 | 9 | P08 | Idéntica a 01. |
| P09 | 10 | P09 | Idéntica a 01. |
| P10 | 11 | P10 | Idéntica a 01. |
| P11 | 13 | P11 | Idéntica a 01. |
| P12 | 14 | P12 | El docx trae comillas internas mezcladas (`‘Bunge' contra 'Don Julio'`); se usa el texto de 01 (`Bunge contra Don Julio`, sin comillas) para conservar el `hash_texto`. |
| P13 | 15 | P13 | Idéntica a 01. |
| P14 | 16 | P14 | Idéntica a 01. |
| P15 | 17 | P15 | Idéntica a 01. |
| P16 | 19 | P16 | Idéntica a 01. |
| P17 | 20 | P17 | Idéntica a 01. |
| P18 | 21 | P18 | Idéntica a 01. |
| P19 | 22 | P19 | Idéntica a 01. |
| P20 | 23 | P20 | Idéntica a 01. |
| P21 | 25 | P21 | Idéntica a 01. |
| P22 | 26 | P22 | Idéntica a 01. |
| P23 | 27 | P23 | Idéntica a 01. |
| P24 | 28 | P24 | Idéntica a 01. |
| P25 | 30 | — | Texto del docx sin comillas exteriores. |
| P26 | 31 | — | Texto del docx sin comillas exteriores. |
| P27 | 32 | — | Texto del docx sin comillas exteriores. |
| P28 | 33 | — | Texto del docx sin comillas exteriores. |
| P29 | 35 | — | Texto del docx sin comillas exteriores. |
| P30 | 36 | — | Texto del docx sin comillas exteriores. |
| P31 | 37 | — | Texto del docx sin comillas exteriores. |
| P32 | 39 | — | Texto del docx sin comillas exteriores. |
| P33 | 40 | — | Texto del docx sin comillas exteriores. |
| P34 | 41 | — | Texto del docx sin comillas exteriores. |
| P35 | 42 | — | Texto del docx sin comillas exteriores. |
| P36 | 43 | — | Texto del docx sin comillas exteriores. |
| P37 | 45 | — | Texto del docx sin comillas exteriores. |
| P38 | 46 | — | Texto del docx sin comillas exteriores. |
| P39 | 47 | — | Texto del docx sin comillas exteriores. |
| P40 | 48 | — | Texto del docx sin comillas exteriores. |

### Cobertura contra `data/tasas_crecimiento_tapalqueii.csv`

Calculada el 2026-10-27 sobre el CSV de HANK-TECH-181 (176.121 filas).

- **Columnas reales:** `Fecha, Campo, Lote, Recurso, Kg MS ha/día, Superficie ha` (6; sin `CREA`).
  El agente suma las derivadas `Anio`, `Estacion` y `Mes` (`src/chatbot/data.py`).
- **Rango y frecuencia:** 2019-01-05 a 2026-08-21, una medición cada 5 días (73 fechas por año
  hasta 2025; 47 en 2026). La fecha de referencia para "hoy / este mes / esta semana" es
  2026-08-21. "Esta semana" (>= 2026-08-14) cubre solo 2 fechas (08-16 y 08-21).
- **Valores nulos:** 58.368 filas sin `Kg MS ha/día`.
- **Sin variables climáticas:** no hay columna de lluvia, precipitación (mm) ni temperatura. Toda
  pregunta cuyo núcleo sea lluvia, sequía o pronóstico no se puede responder con el dataset
  (P04, P13, P16, P17, P18, P22, P31, P37, P38, P39, P40; en P20 "años fríos" es no determinable).
- **Campos:** a diferencia de la ronda 2 (campos ficticios), los 32 valores de `Campo` incluyen
  los nombrados en las preguntas, con diferencias de mayúsculas: `La Cabrera`, `La Escondida`
  y `Las Gaviotas` (las preguntas escriben `La cabrera`, `La escondida`, `Las gaviotas`). Existen
  Il Garda, Banchero, La Armonia, La Familia, Barbados, Bunge, Carro Quemado, Casco, Don Julio,
  La Paz, La Loma, Mis Hijos, Los Amigos, Gabi, Santa Fé, El Progreso, El Puesto, Ronald y
  El Bajito. No existe un campo `Campo A` ni `Campo B` (en `Lote` hay un lote `A`, de La Cabrera
  y Carro Quemado).
- **Recursos (16 valores):** no existen como valor "alfalfa", "festuca", "ryegrass", "campo
  natural" ni "maíz de pastoreo" sueltos; el dataset trae `Pastura base alfalfa`, `Pastura de
  festuca`, `Promocion de raigras` / `Promocion intensiva de raigras` / `Verdeo de raigras`,
  `Campo natural`, `Verdeo de maiz`, `Silo de maiz`, `Verdeo de sorgo`.
- **Lotes:** `Lote` no es clave por sí solo; el mismo nombre aparece en varios campos (p. ej. `4`
  en Il Garda, La Familia, Carro Quemado y El Bajito).
- **No hay** columna de fertilización, tratamiento, napa, tosca ni edad de pastura.

Por pregunta (existe / falta):

- `P01` — Il Garda, lotes `4` (Campo natural) y `8` (Promocion de raigras) existen, 2025-01-03 a
  2026-08-21. Falta: nada; el "Lote 4 y Lote 8" se llaman `4` y `8`.
- `P02` — Banchero existe con `Pastura base alfalfa` (347 filas). Faltan: "rodeo de ordeñe" (no es
  dato) y la distinción de lote por pastura (el lote lleva el nombre sin recurso, p. ej. `LOT 15 PAST`).
- `P03` — La Armonia: lotes `3c` y `4b` existen (ambos Campo natural, 2019-2026). Falta: nada
  ("primavera" = `Estacion`).
- `P04` — La Familia existe con Campo natural. Falta: lluvias (no hay variable); "últimas
  lluvias del mes" no es expresable.
- `P05` — Barbados existe (5 lotes `1 Lote`..`5 Lote`, solo Campo natural). Falta: nada.
- `P06` — La Familia existe con `Verdeo de invierno` (274) y `Pastura consociada` (2.184). Falta:
  nada ("verdeos de invierno" = `Verdeo de invierno`).
- `P07` — "alfalfa" = `Pastura base alfalfa`; "festuca" matchea `Pastura de festuca` y
  `Pastura de agropiro y festuca` (ambiguo). Sin campo acotado: todos los campos.
- `P08` — Bunge existe pero solo con `Campo natural` y `Promocion de raigras`. "Raciones" no es
  columna (se deriva de la tasa); enero-marzo recurrente no es un único intervalo de fechas
  (`Mes` sí permite filtrar).
- `P09` — Carro Quemado existe (10 recursos). Falta: "año seco" (no determinable).
- `P10` — Casco existe con Campo natural (6.790) y 4 recursos implantados (`Pastura consociada`,
  `Pastura de agropiro`, etc.). Falta: nada.
- `P11` — "Mis campos" no identifica una empresa; el dataset tiene 32 campos. "Raciones totales"
  no es columna.
- `P12` — Bunge y Don Julio existen. Falta: nada.
- `P13` — La Cabrera (solo Campo natural) y La Escondida (solo Campo natural) existen. Falta:
  lluvias (impacto de la falta de lluvias no determinable).
- `P14` — Verdeos existen en 23 campos (7 con dato en octubre); el filtro "octubre" se resuelve con `Mes`. Falta: nada.
- `P15` — La Paz (desde 2020-01-15) y La Loma existen. Falta: "raciones por hectárea" no es columna
  (se deriva); "últimos 3 años" = 2023-08-21 a 2026-08-21.
- `P16` — Falta "año seco 2022/2023" (no determinable, solo citable como contexto del usuario).
  "El grupo de campos" = todos.
- `P17` — Falta lluvia acumulada (mm). `Pastura base alfalfa` existe en 6 campos.
- `P18` — Mis Hijos, lote `14agropiro` existe (Pastura de agropiro, desde 2023-03-05). Falta lluvia
  (mm): no respondible.
- `P19` — Mis Hijos, lote `20b` existe (Promocion de raigras, desde 2025-01-03). "Este verano" =
  verano 2026 (ene-feb-mar de 2026) vs verano 2025: ambos cubiertos.
- `P20` — Falta "años fríos" (temperatura, no determinable). "Salida del invierno" tiene regla
  de prompt (ago-sep).
- `P21` — Mis Hijos, lote `8a` existe (Promocion de raigras, desde 2025-01-03). El "cierre de 20
  días" y las "raciones estimadas" no son columnas; "histórico de este mes" con solo 2025-2026 para
  ese lote.
- `P22` — Los Amigos existe (5 recursos). Falta lluvia (recuperación "después de una lluvia").
- `P23` — "Pradera" no es un valor (`Recurso`); sin dato de manejo (reserva/fardo/silaje).
- `P24` — Las Gaviotas existe (solo Campo natural, desde 2025-01-03, 9 lotes). Falta: dato de
  descanso (no hay variable de manejo).
- `P25` — "ryegrass" = `Promocion de raigras`: Gabi (137 filas con dato) y La Paz (165) lo
  tienen. Campos `Gabi` y `La Paz` existen (Gabi no tiene "Campo Gabi" como valor; es `Gabi`).
- `P26` — Campo natural existe en 31 de 32 campos. Falta: la "brecha entre mejor y peor lote por
  campo" es un cálculo derivado, no una agregación directa.
- `P27` — Banchero tiene verdeos (172 filas con dato) y Casco tiene pasturas (4.934 filas con
  dato). Falta: nada de datos; "verdeos" y "pasturas" son buckets de dominio, no valores.
- `P28` — Hay 7 años completos (2019-2025). Falta: "producción más estable" requiere varianza
  entre años (no es una agregación disponible).
- `P29` — Casco existe; el promedio simple de `Kg MS ha/día` es ~22,7. Falta: nada.
- `P30` — El Progreso: lotes `6 A` y `16 A` existen, pero ambos son `Pastura de agropiro`, no
  festuca. "Últimos 25 días" = 2026-07-28 a 2026-08-21 (3 fechas con dato por lote).
- `P31` — Falta lluvia (mm): no respondible.
- `P32` — El Puesto existe (114 filas con dato desde 2026-08-01). Falta: nada.
- `P33` — Alfalfa existe (`Pastura base alfalfa`, 6 campos); agosto tiene datos en 2019-2026.
  Falta: nada.
- `P34` — Ronald existe; 66 lotes distintos con dato en la última semana. Falta: nada.
- `P35` — 481 nombres de `Lote` con dato en la última semana; no son únicos entre campos
  (537 pares Campo+Lote). Falta: `Lote` solo no identifica un lote.
- `P36` — El Bajito, lote `4` existe (50 filas con dato en 2025; recursos `Pastura base alfalfa` y
  `Pastura de festuca`). Falta: nada ("el año pasado" = 2025).
- `P37` — Santa Fé tiene verdeos (`Verdeo de avena`, `Verdeo de invierno`) hasta 2026-08-11. Falta
  lluvia y pronóstico.
- `P38` — Falta sequía (no determinable) y lluvia.
- `P39` — Falta lluvia mensual (mm).
- `P40` — Falta pronóstico y lluvia (mm).
