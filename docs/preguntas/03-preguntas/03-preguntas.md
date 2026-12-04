---
domain: tech
type: tech-ticket
---

# Preguntas — ronda 03 (re-corrida sobre tasas + precipitaciones)

### Procedencia

- **Qué es:** re-corrida de la ronda 02 (mismas 40 preguntas literales, `P01`..`P40`, texto idéntico a
  [`02-preguntas.md`](../02-preguntas/02-preguntas.md)); ver HANK-ADR-045.
- **Fecha:** 2026-11-03.
- **Motivo:** validar HANK-PLAN-002 (dataset de precipitaciones, HANK-ADR-044): las preguntas de
  lluvia y sequía que en la ronda 02 no eran respondibles ahora disponen de los dos datasets.
- **Modo:** respuestas simuladas con `claude -p` (HANK-ADR-043), no una corrida real contra la API.
- **Correspondencia con modelos:** el texto es idéntico al de 02, por lo que `hash_texto` resuelve cada
  `Pxx` al mismo `M` que en la ronda 02.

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

P01..P40 = mismos P de `02-preguntas.md`.

### Cobertura contra los dos datasets

- **Tasas de crecimiento** (`data/tasas_crecimiento_tapalqueii.csv`): cobertura por pregunta en
  [`02-preguntas.md`](../02-preguntas/02-preguntas.md#cobertura-contra-datatasas_crecimiento_tapalqueiicsv)
  (176.121 filas, 2019-01-05 a 2026-08-21).
- **Precipitaciones:** 19.968 filas, 32 campos, 2018-01-01..2026-08-26; la variable es
  `Precipitación mm` por péntada. Cubre lo que en 02 figuraba como "sin variables climáticas"
  (lluvia, sequía); temperatura y pronóstico siguen sin dato.
