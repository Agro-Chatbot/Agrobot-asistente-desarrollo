# Auditoría de preguntas modelo

> Generado por `scripts/auditoria_preguntas.py render` (automáticamente, a partir de `auditoria.json`). No editar a mano — correr `sync`, `registrar` y `render` de nuevo.

Última sincronización: 2026-11-03 21:11

| Total auditorías | Con boleta | Aprueba | Aprueba con reservas | Rechaza | Tool = esperada | Tool ≠ esperada |
|---|---|---|---|---|---|---|
| 148 | 148 | 3 | 90 | 53 | 34 | 60 |

## Corrida 20260914-185756

| id | variante | pregunta | tool esperada | tool usada | veredicto | score | n faltantes |
|---|---|---|---|---|---|---|---|
| M001 | unica | ¿Cuál es la tasa de crecimiento promedio (Kg MS/ha/día) por tipo de r… | — | bar_chart | aprueba_con_reservas | 4 | 2 |
| M002 | unica | ¿Qué lotes tienen las mayores tasas de crecimiento promedio? | — | bar_chart | aprueba_con_reservas | 3 | 3 |
| M003 | unica | ¿Cómo evolucionó la tasa de crecimiento promedio a lo largo del tiemp… | — | line_chart | aprueba_con_reservas | 4 | 2 |
| M004 | unica | ¿Cómo se distribuyen las tasas de crecimiento en todo el establecimie… | — | histogram | aprueba_con_reservas | 4 | 2 |
| M005 | unica | ¿Qué campo tiene el mejor rendimiento forrajero promedio? | — | bar_chart | aprueba_con_reservas | 4 | 2 |
| M006 | unica | ¿Cómo se comparan las tasas de crecimiento promedio entre campañas (2… | — | bar_chart | aprueba_con_reservas | 4 | 2 |
| M007 | unica | ¿Qué campaña tuvo la mayor producción de materia seca acumulada? | — | bar_chart | rechaza | 2 | 3 |
| M008 | unica | ¿El campo natural rindió mejor en la campaña 2023 que en la 2024? | — | bar_chart | aprueba_con_reservas | 4 | 2 |
| M009 | unica | Comparar el rendimiento de las pasturas consociadas entre campañas. | — | bar_chart | aprueba_con_reservas | 3 | 2 |
| M010 | unica | ¿En qué períodos cayó marcadamente la tasa de crecimiento (posibles s… | — | line_chart | aprueba_con_reservas | 3 | 3 |
| M011 | unica | ¿Cómo impactó la sequía de 2022/2023 en el crecimiento del campo natu… | — | line_chart | rechaza | 2 | 4 |
| M012 | unica | Comparar la tasa de crecimiento de un año seco contra un año normal. | — | bar_chart | rechaza | 1 | 4 |
| M013 | unica | ¿Qué recursos fueron más resistentes a la caída de crecimiento en año… | — | bar_chart | rechaza | 1 | 5 |
| M014 | unica | ¿Cuántos animales puede soportar el lote X en este período? | — | soporte_animal | aprueba_con_reservas | 3 | 2 |
| M015 | unica | ¿Cuántos animales soporta el conjunto de lotes de campo natural en un… | — | soporte_animal | aprueba_con_reservas | 4 | 2 |
| M016 | unica | ¿Cuál es la carga animal soportable (EV/ha) promedio por campo? | — | soporte_animal | rechaza | 2 | 2 |
| M017 | unica | ¿Cuánta materia seca produce por día el lote X para alimentar al rode… | — | bar_chart | rechaza | 2 | 3 |
| M018 | unica | ¿Qué superficie de este recurso necesito para sostener N animales? | — | soporte_animal | aprueba_con_reservas | 3 | 3 |
| M019 | unica | ¿Cómo varía la tasa de crecimiento según la estación del año? | — | bar_chart | aprueba_con_reservas | 4 | 2 |
| M020 | unica | ¿Qué proporción de la superficie total corresponde a cada tipo de rec… | — | pie_chart | rechaza | 2 | 3 |
| M021 | literal | ¿Qué diferencia de tasa de crecimiento tengo hoy entre el Lote 4 y el… | ninguna | bar_chart | aprueba_con_reservas | 4 | 2 |
| M022 | normalizada | ¿Qué diferencia de tasa de crecimiento tengo el 2026-08-21 entre el L… | ninguna | bar_chart | aprueba_con_reservas | 3 | 2 |
| M023 | literal | ¿Cuál es el lote con mayor crecimiento activo este mes con pastura ba… | ninguna | bar_chart | aprueba_con_reservas | 3 | 4 |
| M024 | normalizada | ¿Cuál es el lote con mayor crecimiento activo en agosto de 2026 con P… | ninguna | bar_chart | rechaza | 2 | 4 |
| M025 | literal | Comparame la producción histórica del Lote 3c contra el Lote 4b duran… | ninguna | bar_chart | rechaza | 1 | 4 |
| M026 | normalizada | Comparame la producción histórica del Lote 3c contra el Lote 4b duran… | ninguna | bar_chart | rechaza | 2 | 3 |
| M027 | literal | ¿Qué lote con campo natural respondió mejor a las últimas lluvias del… | ninguna | bar_chart | rechaza | 2 | 5 |
| M028 | normalizada | ¿Qué lote con Campo natural respondió mejor a las últimas lluvias de… | ninguna | bar_chart | rechaza | 1 | 4 |
| M029 | literal | Decime cuáles son los 3 lotes con menor tasa de crecimiento en lo que… | ninguna | bar_chart | aprueba_con_reservas | 4 | 2 |
| M030 | normalizada | Decime cuáles son los 3 lotes con menor tasa de crecimiento entre el… | ninguna | bar_chart | rechaza | 2 | 3 |
| M031 | literal | ¿Qué rinde más en este momento: los verdeos de invierno o las pastura… | bar_chart | bar_chart | aprueba_con_reservas | 4 | 1 |
| M032 | normalizada | ¿Qué rinde más el 2026-08-21: los verdeos de invierno o las pasturas… | bar_chart | bar_chart | aprueba | 5 | 0 |
| M033 | literal | ¿Cómo viene la tasa de crecimiento de la alfalfa comparada con la fes… | bar_chart | bar_chart | aprueba_con_reservas | 4 | 3 |
| M034 | normalizada | ¿Cómo viene la tasa de crecimiento de la Pastura base alfalfa compara… | bar_chart | bar_chart | rechaza | 2 | 3 |
| M035 | literal | Históricamente, ¿cuál recurso me da más raciones entre enero y marzo… | ninguna | soporte_animal | aprueba_con_reservas | 3 | 3 |
| M036 | normalizada | Históricamente, ¿cuál recurso me da más raciones entre enero y marzo… | ninguna | bar_chart | rechaza | 1 | 4 |
| M037 | literal | En años secos, ¿qué recurso forrajero mantuvo mejor la producción de… | ninguna | bar_chart | aprueba_con_reservas | 4 | 2 |
| M038 | normalizada | En años secos, ¿qué recurso forrajero mantuvo mejor la producción de… | ninguna | bar_chart | rechaza | 1 | 3 |
| M039 | literal | ¿Cuál es la brecha de crecimiento entre el campo natural y las pastur… | ninguna | bar_chart | aprueba_con_reservas | 3 | 3 |
| M040 | normalizada | ¿Cuál es la brecha de crecimiento entre el Campo natural y las pastur… | ninguna | bar_chart | rechaza | 2 | 3 |
| M041 | literal | ¿Cuál de mis campos tiene hoy la mayor disponibilidad de raciones tot… | ninguna | soporte_animal | rechaza | 2 | 4 |
| M042 | normalizada | ¿Cuál de los campos del dataset tiene el 2026-08-21 la mayor disponib… | ninguna | soporte_animal | rechaza | 1 | 5 |
| M043 | literal | Comparame la tasa de crecimiento promedio de Bunge contra Don Julio e… | bar_chart | bar_chart | aprueba_con_reservas | 4 | 2 |
| M044 | normalizada | Comparame la tasa de crecimiento promedio del campo LA FRANCIA contra… | bar_chart | bar_chart | rechaza | 2 | 3 |
| M045 | literal | ¿En cuál de los dos campos impactó más la falta de lluvias del último… | ninguna | bar_chart | aprueba_con_reservas | 3 | 3 |
| M046 | normalizada | ¿En cuál de los dos campos impactó más la falta de lluvias del períod… | ninguna | bar_chart | rechaza | 1 | 4 |
| M047 | literal | ¿Qué campo tiene el mejor promedio histórico de crecimiento de verdeo… | ninguna | bar_chart | rechaza | 1 | 3 |
| M048 | normalizada | ¿Qué campo tiene el mejor promedio histórico de crecimiento de verdeo… | ninguna | bar_chart | rechaza | 1 | 4 |
| M049 | literal | ¿Cómo varió la producción de raciones por hectárea entre La Paz y La… | ninguna | bar_chart | aprueba_con_reservas | 3 | 3 |
| M050 | normalizada | ¿Cómo varió la producción de raciones por hectárea entre el campo 4 R… | ninguna | line_chart | rechaza | 1 | 4 |
| M051 | literal | ¿Cómo se compara el crecimiento de este mes con el mismo mes de un añ… | line_chart | bar_chart | rechaza | 1 | 5 |
| M052 | normalizada | ¿Cómo se compara el crecimiento de agosto de 2026 con agosto de 2022… | line_chart | bar_chart | rechaza | 1 | 4 |
| M053 | literal | En un año con más de 800 mm acumulados, ¿cuál fue la tasa máxima que… | ninguna | bar_chart | rechaza | 1 | 3 |
| M054 | normalizada | `[IRREDUCIBLE: sin-columna-de-lluvia]` En un año con más de 800 mm ac… | ninguna | bar_chart | aprueba_con_reservas | 4 | 2 |
| M055 | literal | ¿A partir de cuántos milímetros de lluvia en el mes empiezo a ver un… | ninguna | scatter_plot | rechaza | 2 | 4 |
| M056 | normalizada | `[IRREDUCIBLE: sin-columna-de-lluvia]` ¿A partir de cuántos milímetro… | ninguna | line_chart | aprueba_con_reservas | 3 | 3 |
| M057 | literal | Comparame la producción del Lote 20b en este verano contra el verano… | ninguna | bar_chart | rechaza | 1 | 5 |
| M058 | normalizada | Comparame la producción del Lote 20b del campo Shaw entre diciembre d… | ninguna | — | rechaza | 1 | 4 |
| M059 | literal | ¿Qué campo respondió mejor a la salida del invierno en los años fríos? | ninguna | bar_chart | rechaza | 1 | 4 |
| M060 | normalizada | ¿Qué campo respondió mejor a la salida del invierno en los años fríos? | ninguna | bar_chart | rechaza | 1 | 5 |
| M061 | literal | Si cierro el Lote 8a durante 20 días desde hoy, ¿cuántas raciones est… | soporte_animal | soporte_animal | error | None | 0 |
| M062 | normalizada | Si cierro el Lote 8a del campo Shaw durante 20 días desde el 2026-08-… | soporte_animal | soporte_animal | rechaza | 2 | 4 |
| M063 | literal | ¿Cuál es el recurso forrajero de Los Amigos que más rápido recupera l… | ninguna | bar_chart | aprueba_con_reservas | 4 | 1 |
| M064 | normalizada | ¿Cuál es el recurso forrajero del campo Pichi Hue que más rápido recu… | ninguna | bar_chart | rechaza | 2 | 3 |
| M065 | literal | ¿Qué pradera me conviene destinar a reserva (fardo/silaje) según las… | bar_chart | bar_chart | aprueba_con_reservas | 3 | 2 |
| M066 | normalizada | ¿Qué pradera me conviene destinar a reserva (fardo/silaje) según las… | bar_chart | bar_chart | aprueba_con_reservas | 4 | 2 |
| M067 | literal | ¿Qué lotes de campo natural están creciendo por debajo del promedio d… | ninguna | bar_chart | aprueba_con_reservas | 3 | 4 |
| M068 | normalizada | ¿Qué lotes de Campo natural están creciendo por debajo del promedio d… | ninguna | bar_chart | rechaza | 1 | 4 |

## Corrida 20261029-100710

| id | variante | pregunta | tool esperada | tool usada | veredicto | score | n faltantes |
|---|---|---|---|---|---|---|---|
| M021 | literal | ¿Qué diferencia de tasa de crecimiento tengo hoy entre el Lote 4 y el… | ninguna | bar_chart | aprueba_con_reservas | 4 | 2 |
| M023 | literal | ¿Cuál es el lote con mayor crecimiento activo este mes con pastura ba… | ninguna | bar_chart | aprueba_con_reservas | 4 | 2 |
| M025 | literal | Comparame la producción histórica del Lote 3c contra el Lote 4b duran… | ninguna | bar_chart | aprueba_con_reservas | 4 | 2 |
| M027 | literal | ¿Qué lote con campo natural respondió mejor a las últimas lluvias del… | ninguna | — | aprueba_con_reservas | 3 | 4 |
| M029 | literal | Decime cuáles son los 3 lotes con menor tasa de crecimiento en lo que… | ninguna | bar_chart | aprueba_con_reservas | 4 | 1 |
| M031 | literal | ¿Qué rinde más en este momento: los verdeos de invierno o las pastura… | bar_chart | bar_chart | aprueba | 5 | 0 |
| M033 | literal | ¿Cómo viene la tasa de crecimiento de la alfalfa comparada con la fes… | bar_chart | bar_chart | aprueba_con_reservas | 4 | 2 |
| M035 | literal | Históricamente, ¿cuál recurso me da más raciones entre enero y marzo… | ninguna | soporte_animal | aprueba_con_reservas | 4 | 1 |
| M037 | literal | En años secos, ¿qué recurso forrajero mantuvo mejor la producción de… | ninguna | — | aprueba_con_reservas | 4 | 2 |
| M039 | literal | ¿Cuál es la brecha de crecimiento entre el campo natural y las pastur… | ninguna | bar_chart | aprueba_con_reservas | 4 | 3 |
| M041 | literal | ¿Cuál de mis campos tiene hoy la mayor disponibilidad de raciones tot… | ninguna | soporte_animal | aprueba_con_reservas | 4 | 2 |
| M043 | literal | Comparame la tasa de crecimiento promedio de Bunge contra Don Julio e… | bar_chart | bar_chart | aprueba_con_reservas | 4 | 2 |
| M045 | literal | ¿En cuál de los dos campos impactó más la falta de lluvias del último… | ninguna | — | rechaza | 3 | 4 |
| M047 | literal | ¿Qué campo tiene el mejor promedio histórico de crecimiento de verdeo… | ninguna | bar_chart | aprueba_con_reservas | 4 | 3 |
| M049 | literal | ¿Cómo varió la producción de raciones por hectárea entre La Paz y La… | ninguna | line_chart | aprueba_con_reservas | 3 | 4 |
| M051 | literal | ¿Cómo se compara el crecimiento de este mes con el mismo mes de un añ… | line_chart | bar_chart | aprueba_con_reservas | 4 | 3 |
| M053 | literal | En un año con más de 800 mm acumulados, ¿cuál fue la tasa máxima que… | ninguna | — | aprueba_con_reservas | 4 | 1 |
| M055 | literal | ¿A partir de cuántos milímetros de lluvia en el mes empiezo a ver un… | ninguna | — | aprueba_con_reservas | 4 | 2 |
| M057 | literal | Comparame la producción del Lote 20b en este verano contra el verano… | ninguna | bar_chart | aprueba_con_reservas | 3 | 2 |
| M059 | literal | ¿Qué campo respondió mejor a la salida del invierno en los años fríos? | ninguna | — | aprueba_con_reservas | 4 | 3 |
| M061 | literal | Si cierro el Lote 8a durante 20 días desde hoy, ¿cuántas raciones est… | soporte_animal | soporte_animal | aprueba_con_reservas | 3 | 2 |
| M063 | literal | ¿Cuál es el recurso forrajero de Los Amigos que más rápido recupera l… | ninguna | — | aprueba_con_reservas | 4 | 1 |
| M065 | literal | ¿Qué pradera me conviene destinar a reserva (fardo/silaje) según las… | bar_chart | bar_chart | rechaza | 2 | 2 |
| M067 | literal | ¿Qué lotes de campo natural están creciendo por debajo del promedio d… | ninguna | bar_chart | aprueba_con_reservas | 3 | 4 |
| M069 | literal | ¿El lote de ryegrass del Campo Gabi está rindiendo más que el de ryeg… | — | — | rechaza | 2 | 3 |
| M070 | literal | ¿Qué campo tiene la brecha más grande entre sus lotes de mejor y peor… | — | bar_chart | aprueba_con_reservas | 3 | 3 |
| M071 | literal | Comparame la tasa de crecimiento promedio histórica de los verdeos de… | — | bar_chart | aprueba_con_reservas | 3 | 3 |
| M072 | literal | ¿Qué recurso forrajero me dio la producción más estable entre años a… | — | line_chart | aprueba_con_reservas | 3 | 3 |
| M073 | literal | ¿Cuántos kilos de materia seca por hectárea por día estoy produciendo… | — | bar_chart | aprueba_con_reservas | 3 | 3 |
| M074 | literal | Comparame las raciones acumuladas por hectárea durante los últimos 25… | — | bar_chart | rechaza | 2 | 3 |
| M075 | literal | Ranking de campos según la cantidad de kilos de pasto generados por m… | — | — | rechaza | 2 | 4 |
| M076 | literal | ¿Cuál es la tasa de crecimiento promedio de El Puesto este mes? | — | bar_chart | aprueba_con_reservas | 4 | 2 |
| M077 | literal | ¿Cómo viene la tasa de crecimiento de la alfalfa este mes en comparac… | — | bar_chart | aprueba_con_reservas | 4 | 2 |
| M078 | literal | ¿Qué lote es el que está creciendo más rápido esta semana en Ronald? | — | bar_chart | aprueba_con_reservas | 4 | 1 |
| M079 | literal | ¿Qué lote es el que está creciendo más rápido esta semana en todos lo… | — | bar_chart | aprueba_con_reservas | 3 | 3 |
| M080 | literal | ¿Cuál fue el mes de mayor producción de pasto en el lote 4 el año pas… | — | bar_chart | aprueba_con_reservas | 4 | 2 |
| M081 | literal | Con las lluvias de esta semana, ¿cuánto debería aumentar la tasa de c… | — | — | rechaza | 2 | 3 |
| M082 | literal | ¿Cómo afectó la sequía del año pasado a la producción de pasturas res… | — | — | rechaza | 2 | 6 |
| M083 | literal | ¿Cuánto cayó la producción de pasto respecto al histórico en los mese… | — | — | rechaza | 2 | 4 |
| M084 | literal | Si el pronóstico da 50 mm para este mes, ¿qué crecimiento de pasto pu… | — | — | rechaza | 2 | 5 |

## Corrida 20261103-204736

| id | variante | pregunta | tool esperada | tool usada | veredicto | score | n faltantes |
|---|---|---|---|---|---|---|---|
| M021 | literal | ¿Qué diferencia de tasa de crecimiento tengo hoy entre el Lote 4 y el… | ninguna | bar_chart | aprueba_con_reservas | 4 | 1 |
| M023 | literal | ¿Cuál es el lote con mayor crecimiento activo este mes con pastura ba… | ninguna | bar_chart | aprueba_con_reservas | 4 | 2 |
| M025 | literal | Comparame la producción histórica del Lote 3c contra el Lote 4b duran… | ninguna | bar_chart | aprueba_con_reservas | 4 | 2 |
| M027 | literal | ¿Qué lote con campo natural respondió mejor a las últimas lluvias del… | ninguna | bar_chart | rechaza | 2 | 4 |
| M029 | literal | Decime cuáles son los 3 lotes con menor tasa de crecimiento en lo que… | ninguna | bar_chart | aprueba_con_reservas | 4 | 1 |
| M031 | literal | ¿Qué rinde más en este momento: los verdeos de invierno o las pastura… | bar_chart | bar_chart | aprueba_con_reservas | 4 | 1 |
| M033 | literal | ¿Cómo viene la tasa de crecimiento de la alfalfa comparada con la fes… | bar_chart | bar_chart | aprueba_con_reservas | 4 | 3 |
| M035 | literal | Históricamente, ¿cuál recurso me da más raciones entre enero y marzo… | ninguna | soporte_animal | aprueba_con_reservas | 4 | 2 |
| M037 | literal | En años secos, ¿qué recurso forrajero mantuvo mejor la producción de… | ninguna | bar_chart | rechaza | 2 | 5 |
| M039 | literal | ¿Cuál es la brecha de crecimiento entre el campo natural y las pastur… | ninguna | bar_chart | aprueba_con_reservas | 4 | 2 |
| M041 | literal | ¿Cuál de mis campos tiene hoy la mayor disponibilidad de raciones tot… | ninguna | soporte_animal | aprueba_con_reservas | 4 | 1 |
| M043 | literal | Comparame la tasa de crecimiento promedio de Bunge contra Don Julio e… | bar_chart | bar_chart | aprueba | 5 | 0 |
| M045 | literal | ¿En cuál de los dos campos impactó más la falta de lluvias del último… | ninguna | bar_chart | aprueba_con_reservas | 3 | 3 |
| M047 | literal | ¿Qué campo tiene el mejor promedio histórico de crecimiento de verdeo… | ninguna | bar_chart | aprueba_con_reservas | 4 | 2 |
| M049 | literal | ¿Cómo varió la producción de raciones por hectárea entre La Paz y La… | ninguna | line_chart | aprueba_con_reservas | 3 | 3 |
| M051 | literal | ¿Cómo se compara el crecimiento de este mes con el mismo mes de un añ… | line_chart | bar_chart | aprueba_con_reservas | 4 | 2 |
| M053 | literal | En un año con más de 800 mm acumulados, ¿cuál fue la tasa máxima que… | ninguna | bar_chart | aprueba_con_reservas | 3 | 5 |
| M055 | literal | ¿A partir de cuántos milímetros de lluvia en el mes empiezo a ver un… | ninguna | line_chart | rechaza | 2 | 5 |
| M057 | literal | Comparame la producción del Lote 20b en este verano contra el verano… | ninguna | bar_chart | aprueba_con_reservas | 3 | 3 |
| M059 | literal | ¿Qué campo respondió mejor a la salida del invierno en los años fríos? | ninguna | — | aprueba_con_reservas | 4 | 2 |
| M061 | literal | Si cierro el Lote 8a durante 20 días desde hoy, ¿cuántas raciones est… | soporte_animal | soporte_animal | rechaza | 2 | 2 |
| M063 | literal | ¿Cuál es el recurso forrajero de Los Amigos que más rápido recupera l… | ninguna | — | error | None | 0 |
| M065 | literal | ¿Qué pradera me conviene destinar a reserva (fardo/silaje) según las… | bar_chart | bar_chart | aprueba_con_reservas | 4 | 2 |
| M067 | literal | ¿Qué lotes de campo natural están creciendo por debajo del promedio d… | ninguna | bar_chart | aprueba_con_reservas | 4 | 3 |
| M069 | literal | ¿El lote de ryegrass del Campo Gabi está rindiendo más que el de ryeg… | — | — | rechaza | 2 | 2 |
| M070 | literal | ¿Qué campo tiene la brecha más grande entre sus lotes de mejor y peor… | — | bar_chart | aprueba_con_reservas | 4 | 3 |
| M071 | literal | Comparame la tasa de crecimiento promedio histórica de los verdeos de… | — | bar_chart | aprueba_con_reservas | 3 | 4 |
| M072 | literal | ¿Qué recurso forrajero me dio la producción más estable entre años a… | — | line_chart | aprueba_con_reservas | 3 | 3 |
| M073 | literal | ¿Cuántos kilos de materia seca por hectárea por día estoy produciendo… | — | bar_chart | aprueba_con_reservas | 3 | 3 |
| M074 | literal | Comparame las raciones acumuladas por hectárea durante los últimos 25… | — | soporte_animal | aprueba_con_reservas | 3 | 3 |
| M075 | literal | Ranking de campos según la cantidad de kilos de pasto generados por m… | — | — | rechaza | 2 | 3 |
| M076 | literal | ¿Cuál es la tasa de crecimiento promedio de El Puesto este mes? | — | bar_chart | aprueba_con_reservas | 4 | 2 |
| M077 | literal | ¿Cómo viene la tasa de crecimiento de la alfalfa este mes en comparac… | — | bar_chart | aprueba_con_reservas | 4 | 2 |
| M078 | literal | ¿Qué lote es el que está creciendo más rápido esta semana en Ronald? | — | bar_chart | aprueba_con_reservas | 4 | 1 |
| M079 | literal | ¿Qué lote es el que está creciendo más rápido esta semana en todos lo… | — | bar_chart | aprueba_con_reservas | 3 | 2 |
| M080 | literal | ¿Cuál fue el mes de mayor producción de pasto en el lote 4 el año pas… | — | bar_chart | aprueba_con_reservas | 4 | 2 |
| M081 | literal | Con las lluvias de esta semana, ¿cuánto debería aumentar la tasa de c… | — | — | rechaza | 3 | 4 |
| M082 | literal | ¿Cómo afectó la sequía del año pasado a la producción de pasturas res… | — | bar_chart | aprueba_con_reservas | 3 | 4 |
| M083 | literal | ¿Cuánto cayó la producción de pasto respecto al histórico en los mese… | — | bar_chart | rechaza | 2 | 6 |
| M084 | literal | Si el pronóstico da 50 mm para este mes, ¿qué crecimiento de pasto pu… | — | — | rechaza | 2 | 4 |

