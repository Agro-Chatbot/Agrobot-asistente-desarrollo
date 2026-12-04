# Preguntas modelo (golden set)

> Generado por `scripts/preguntas_modelo.py render` — no editar a mano.

Última actualización: 2026-10-29 10:33

Total: 84

Por estado de curación:

- `migrada`: 48
- `sin_curar`: 36

Por variante:

- `unica`: 20
- `literal`: 40
- `normalizada`: 24

## A. Tasas de crecimiento

| id | grupo/variante | pregunta | tool_esperada | estado_curacion |
|---|---|---|---|---|
| M001 | E01/unica | ¿Cuál es la tasa de crecimiento promedio (Kg MS/ha/día) por tipo de r… | — | sin_curar |
| M002 | E02/unica | ¿Qué lotes tienen las mayores tasas de crecimiento promedio? | — | sin_curar |
| M003 | E03/unica | ¿Cómo evolucionó la tasa de crecimiento promedio a lo largo del tiemp… | — | sin_curar |
| M004 | E04/unica | ¿Cómo se distribuyen las tasas de crecimiento en todo el establecimie… | — | sin_curar |
| M005 | E05/unica | ¿Qué campo tiene el mejor rendimiento forrajero promedio? | — | sin_curar |

## B. Comparación entre campañas

| id | grupo/variante | pregunta | tool_esperada | estado_curacion |
|---|---|---|---|---|
| M006 | E06/unica | ¿Cómo se comparan las tasas de crecimiento promedio entre campañas (2… | — | sin_curar |
| M007 | E07/unica | ¿Qué campaña tuvo la mayor producción de materia seca acumulada? | — | sin_curar |
| M008 | E08/unica | ¿El campo natural rindió mejor en la campaña 2023 que en la 2024? | — | sin_curar |
| M009 | E09/unica | Comparar el rendimiento de las pasturas consociadas entre campañas. | — | sin_curar |

## C. Impacto de sequía en el crecimiento del recurso

| id | grupo/variante | pregunta | tool_esperada | estado_curacion |
|---|---|---|---|---|
| M010 | E10/unica | ¿En qué períodos cayó marcadamente la tasa de crecimiento (posibles s… | — | sin_curar |
| M011 | E11/unica | ¿Cómo impactó la sequía de 2022/2023 en el crecimiento del campo natu… | — | sin_curar |
| M012 | E12/unica | Comparar la tasa de crecimiento de un año seco contra un año normal. | — | sin_curar |
| M013 | E13/unica | ¿Qué recursos fueron más resistentes a la caída de crecimiento en año… | — | sin_curar |

## Comparaciones Cruzadas Avanzadas (Lote vs. Recurso vs. Campo)

| id | grupo/variante | pregunta | tool_esperada | estado_curacion |
|---|---|---|---|---|
| M069 | P25/literal | ¿El lote de ryegrass del Campo Gabi está rindiendo más que el de ryeg… | — | sin_curar |
| M070 | P26/literal | ¿Qué campo tiene la brecha más grande entre sus lotes de mejor y peor… | — | sin_curar |
| M071 | P27/literal | Comparame la tasa de crecimiento promedio histórica de los verdeos de… | — | sin_curar |
| M072 | P28/literal | ¿Qué recurso forrajero me dio la producción más estable entre años a… | — | sin_curar |

## Comparación entre Campos (Misma empresa / administración)

| id | grupo/variante | pregunta | tool_esperada | estado_curacion |
|---|---|---|---|---|
| M041 | P11/literal | ¿Cuál de mis campos tiene hoy la mayor disponibilidad de raciones tot… | ninguna | migrada |
| M042 | P11/normalizada | ¿Cuál de los campos del dataset tiene el 2026-08-21 la mayor disponib… | ninguna | migrada |
| M043 | P12/literal | Comparame la tasa de crecimiento promedio de Bunge contra Don Julio e… | bar_chart | migrada |
| M044 | P12/normalizada | Comparame la tasa de crecimiento promedio del campo LA FRANCIA contra… | bar_chart | migrada |
| M045 | P13/literal | ¿En cuál de los dos campos impactó más la falta de lluvias del último… | ninguna | migrada |
| M046 | P13/normalizada | ¿En cuál de los dos campos impactó más la falta de lluvias del períod… | ninguna | migrada |
| M047 | P14/literal | ¿Qué campo tiene el mejor promedio histórico de crecimiento de verdeo… | ninguna | migrada |
| M048 | P14/normalizada | ¿Qué campo tiene el mejor promedio histórico de crecimiento de verdeo… | ninguna | migrada |
| M049 | P15/literal | ¿Cómo varió la producción de raciones por hectárea entre La Paz y La… | ninguna | migrada |
| M050 | P15/normalizada | ¿Cómo varió la producción de raciones por hectárea entre el campo 4 R… | ninguna | migrada |

## Comparación entre Lotes (Dentro del mismo campo)

| id | grupo/variante | pregunta | tool_esperada | estado_curacion |
|---|---|---|---|---|
| M021 | P01/literal | ¿Qué diferencia de tasa de crecimiento tengo hoy entre el Lote 4 y el… | ninguna | migrada |
| M022 | P01/normalizada | ¿Qué diferencia de tasa de crecimiento tengo el 2026-08-21 entre el L… | ninguna | migrada |
| M023 | P02/literal | ¿Cuál es el lote con mayor crecimiento activo este mes con pastura ba… | ninguna | migrada |
| M024 | P02/normalizada | ¿Cuál es el lote con mayor crecimiento activo en agosto de 2026 con P… | ninguna | migrada |
| M025 | P03/literal | Comparame la producción histórica del Lote 3c contra el Lote 4b duran… | ninguna | migrada |
| M026 | P03/normalizada | Comparame la producción histórica del Lote 3c contra el Lote 4b duran… | ninguna | migrada |
| M027 | P04/literal | ¿Qué lote con campo natural respondió mejor a las últimas lluvias del… | ninguna | migrada |
| M028 | P04/normalizada | ¿Qué lote con Campo natural respondió mejor a las últimas lluvias de… | ninguna | migrada |
| M029 | P05/literal | Decime cuáles son los 3 lotes con menor tasa de crecimiento en lo que… | ninguna | migrada |
| M030 | P05/normalizada | Decime cuáles son los 3 lotes con menor tasa de crecimiento entre el… | ninguna | migrada |

## Comparación entre Recursos Forrajeros (Mismo campo)

| id | grupo/variante | pregunta | tool_esperada | estado_curacion |
|---|---|---|---|---|
| M031 | P06/literal | ¿Qué rinde más en este momento: los verdeos de invierno o las pastura… | bar_chart | migrada |
| M032 | P06/normalizada | ¿Qué rinde más el 2026-08-21: los verdeos de invierno o las pasturas… | bar_chart | migrada |
| M033 | P07/literal | ¿Cómo viene la tasa de crecimiento de la alfalfa comparada con la fes… | bar_chart | migrada |
| M034 | P07/normalizada | ¿Cómo viene la tasa de crecimiento de la Pastura base alfalfa compara… | bar_chart | migrada |
| M035 | P08/literal | Históricamente, ¿cuál recurso me da más raciones entre enero y marzo… | ninguna | migrada |
| M036 | P08/normalizada | Históricamente, ¿cuál recurso me da más raciones entre enero y marzo… | ninguna | migrada |
| M037 | P09/literal | En años secos, ¿qué recurso forrajero mantuvo mejor la producción de… | ninguna | migrada |
| M038 | P09/normalizada | En años secos, ¿qué recurso forrajero mantuvo mejor la producción de… | ninguna | migrada |
| M039 | P10/literal | ¿Cuál es la brecha de crecimiento entre el campo natural y las pastur… | ninguna | migrada |
| M040 | P10/normalizada | ¿Cuál es la brecha de crecimiento entre el Campo natural y las pastur… | ninguna | migrada |

## Cálculo de Raciones y Dinámica de Carga

| id | grupo/variante | pregunta | tool_esperada | estado_curacion |
|---|---|---|---|---|
| M073 | P29/literal | ¿Cuántos kilos de materia seca por hectárea por día estoy produciendo… | — | sin_curar |
| M074 | P30/literal | Comparame las raciones acumuladas por hectárea durante los últimos 25… | — | sin_curar |
| M075 | P31/literal | Ranking de campos según la cantidad de kilos de pasto generados por m… | — | sin_curar |

## D. Soporte animal

| id | grupo/variante | pregunta | tool_esperada | estado_curacion |
|---|---|---|---|---|
| M014 | E14/unica | ¿Cuántos animales puede soportar el lote X en este período? | — | sin_curar |
| M015 | E15/unica | ¿Cuántos animales soporta el conjunto de lotes de campo natural en un… | — | sin_curar |
| M016 | E16/unica | ¿Cuál es la carga animal soportable (EV/ha) promedio por campo? | — | sin_curar |

## E. Demanda animal y raciones

| id | grupo/variante | pregunta | tool_esperada | estado_curacion |
|---|---|---|---|---|
| M017 | E17/unica | ¿Cuánta materia seca produce por día el lote X para alimentar al rode… | — | sin_curar |
| M018 | E18/unica | ¿Qué superficie de este recurso necesito para sostener N animales? | — | sin_curar |

## F. Estacionalidad y composición del recurso

| id | grupo/variante | pregunta | tool_esperada | estado_curacion |
|---|---|---|---|---|
| M019 | E19/unica | ¿Cómo varía la tasa de crecimiento según la estación del año? | — | sin_curar |
| M020 | E20/unica | ¿Qué proporción de la superficie total corresponde a cada tipo de rec… | — | sin_curar |

## Interacción con el Clima y Precipitaciones

| id | grupo/variante | pregunta | tool_esperada | estado_curacion |
|---|---|---|---|---|
| M081 | P37/literal | Con las lluvias de esta semana, ¿cuánto debería aumentar la tasa de c… | — | sin_curar |
| M082 | P38/literal | ¿Cómo afectó la sequía del año pasado a la producción de pasturas res… | — | sin_curar |
| M083 | P39/literal | ¿Cuánto cayó la producción de pasto respecto al histórico en los mese… | — | sin_curar |
| M084 | P40/literal | Si el pronóstico da 50 mm para este mes, ¿qué crecimiento de pasto pu… | — | sin_curar |

## Monitoreo y Comparativa de Tasa de Crecimiento

| id | grupo/variante | pregunta | tool_esperada | estado_curacion |
|---|---|---|---|---|
| M076 | P32/literal | ¿Cuál es la tasa de crecimiento promedio de El Puesto este mes? | — | sin_curar |
| M077 | P33/literal | ¿Cómo viene la tasa de crecimiento de la alfalfa este mes en comparac… | — | sin_curar |
| M078 | P34/literal | ¿Qué lote es el que está creciendo más rápido esta semana en Ronald? | — | sin_curar |
| M079 | P35/literal | ¿Qué lote es el que está creciendo más rápido esta semana en todos lo… | — | sin_curar |
| M080 | P36/literal | ¿Cuál fue el mes de mayor producción de pasto en el lote 4 el año pas… | — | sin_curar |

## Sensibilidad Climática y Años Históricos

| id | grupo/variante | pregunta | tool_esperada | estado_curacion |
|---|---|---|---|---|
| M051 | P16/literal | ¿Cómo se compara el crecimiento de este mes con el mismo mes de un añ… | line_chart | migrada |
| M052 | P16/normalizada | ¿Cómo se compara el crecimiento de agosto de 2026 con agosto de 2022… | line_chart | migrada |
| M053 | P17/literal | En un año con más de 800 mm acumulados, ¿cuál fue la tasa máxima que… | ninguna | migrada |
| M054 | P17/normalizada | `[IRREDUCIBLE: sin-columna-de-lluvia]` En un año con más de 800 mm ac… | ninguna | migrada |
| M055 | P18/literal | ¿A partir de cuántos milímetros de lluvia en el mes empiezo a ver un… | ninguna | migrada |
| M056 | P18/normalizada | `[IRREDUCIBLE: sin-columna-de-lluvia]` ¿A partir de cuántos milímetro… | ninguna | migrada |
| M057 | P19/literal | Comparame la producción del Lote 20b en este verano contra el verano… | ninguna | migrada |
| M058 | P19/normalizada | Comparame la producción del Lote 20b del campo Shaw entre diciembre d… | ninguna | migrada |
| M059 | P20/literal | ¿Qué campo respondió mejor a la salida del invierno en los años fríos? | ninguna | migrada |
| M060 | P20/normalizada | ¿Qué campo respondió mejor a la salida del invierno en los años fríos? | ninguna | migrada |

## Toma de Decisiones de Manejo y Fertilización

| id | grupo/variante | pregunta | tool_esperada | estado_curacion |
|---|---|---|---|---|
| M061 | P21/literal | Si cierro el Lote 8a durante 20 días desde hoy, ¿cuántas raciones est… | soporte_animal | migrada |
| M062 | P21/normalizada | Si cierro el Lote 8a del campo Shaw durante 20 días desde el 2026-08-… | soporte_animal | migrada |
| M063 | P22/literal | ¿Cuál es el recurso forrajero de Los Amigos que más rápido recupera l… | ninguna | migrada |
| M064 | P22/normalizada | ¿Cuál es el recurso forrajero del campo Pichi Hue que más rápido recu… | ninguna | migrada |
| M065 | P23/literal | ¿Qué pradera me conviene destinar a reserva (fardo/silaje) según las… | bar_chart | migrada |
| M066 | P23/normalizada | ¿Qué pradera me conviene destinar a reserva (fardo/silaje) según las… | bar_chart | migrada |
| M067 | P24/literal | ¿Qué lotes de campo natural están creciendo por debajo del promedio d… | ninguna | migrada |
| M068 | P24/normalizada | ¿Qué lotes de Campo natural están creciendo por debajo del promedio d… | ninguna | migrada |
