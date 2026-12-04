# Validación de preguntas

> Generado automáticamente por `scripts/validacion_preguntas.py render` a partir de `validacion.json`. No editar a mano — correr `sync` y `render` de nuevo.

Última sincronización: 2026-09-12 08:36

| Total | Respondidas | Validación manual | Con errores | Votadas | Rechazadas (jurado) | Sin consenso |
|---|---|---|---|---|---|---|
| 20 | 16 | 0 | 14 | 14 | 3 | 4 |

| id | pregunta | validación manual | errores | corrige | votos | veredicto final |
|---|---|---|---|---|---|---|
| 00-preguntas_ejemplo:01 | ¿Cuál es la tasa de crecimiento promedio (Kg MS/ha/día) por tipo de r… | — | 1 (1 matiza) | HANK-TECH-073 | 1A/2AR | aprueba_con_reservas (2-1) |
| 00-preguntas_ejemplo:02 | ¿Qué lotes tienen las mayores tasas de crecimiento promedio? | — | 1 (1 invalida) | HANK-TECH-071 | 1A/2R | rechaza (2-1) |
| 00-preguntas_ejemplo:03 | ¿Cómo evolucionó la tasa de crecimiento promedio a lo largo del tiemp… | — | — | — | 1A/1R/1AR | sin_consenso (1-1-1) |
| 00-preguntas_ejemplo:04 | ¿Cómo se distribuyen las tasas de crecimiento en todo el establecimie… | — | 1 (1 matiza) | HANK-TECH-073 | 1A/1R/1AR | sin_consenso (1-1-1) |
| 00-preguntas_ejemplo:05 | ¿Qué campo tiene el mejor rendimiento forrajero promedio? | — | — | — | 1A/2AR | aprueba_con_reservas (2-1) |
| 00-preguntas_ejemplo:06 | ¿Cómo se comparan las tasas de crecimiento promedio entre campañas (2… | — | 2 (1 invalida, 1 matiza) | HANK-TECH-072, HANK-TECH-073 | 3AR | aprueba_con_reservas (2-1) |
| 00-preguntas_ejemplo:07 | ¿Qué campaña tuvo la mayor producción de materia seca acumulada? | — | 2 (1 invalida, 1 matiza) | HANK-TECH-072, HANK-TECH-073 | 2R/1AR | rechaza (2-1) |
| 00-preguntas_ejemplo:08 | ¿El campo natural rindió mejor en la campaña 2023 que en la 2024? | — | 2 (1 invalida, 1 matiza) | HANK-TECH-072, HANK-TECH-073 | 3AR | aprueba_con_reservas (2-1) |
| 00-preguntas_ejemplo:09 | Comparar el rendimiento de las pasturas consociadas entre campañas. | — | 3 (1 invalida, 2 matiza) | HANK-TECH-071, HANK-TECH-072, HANK-TECH-073 | 1R/2AR | sin_consenso (1-1-1) |
| 00-preguntas_ejemplo:10 | ¿En qué períodos cayó marcadamente la tasa de crecimiento (posibles s… | — | — | — | — | — |
| 00-preguntas_ejemplo:11 | ¿Cómo impactó la sequía de 2022/2023 en el crecimiento del campo natu… | — | 2 (1 invalida, 1 matiza) | HANK-TECH-072, HANK-TECH-073 | 3AR | aprueba_con_reservas (3) |
| 00-preguntas_ejemplo:12 | Comparar la tasa de crecimiento de un año seco contra un año normal. | — | 2 (1 invalida, 1 matiza) | HANK-TECH-072, HANK-TECH-073 | — | — |
| 00-preguntas_ejemplo:13 | ¿Qué recursos fueron más resistentes a la caída de crecimiento en año… | — | — | — | — | — |
| 00-preguntas_ejemplo:14 | ¿Cuántos animales puede soportar el lote X en este período? | — | 2 (1 invalida, 1 matiza) | HANK-TECH-071 | — | — |
| 00-preguntas_ejemplo:15 | ¿Cuántos animales soporta el conjunto de lotes de campo natural en un… | — | 2 (1 invalida, 1 matiza) | HANK-TECH-071 | 3AR | aprueba_con_reservas (2-1) |
| 00-preguntas_ejemplo:16 | ¿Cuál es la carga animal soportable (EV/ha) promedio por campo? | — | — | — | — | — |
| 00-preguntas_ejemplo:17 | ¿Cuánta materia seca produce por día el lote X para alimentar al rode… | — | 1 (1 matiza) | HANK-TECH-071 | 1R/2AR | sin_consenso (1-1-1) |
| 00-preguntas_ejemplo:18 | ¿Qué superficie de este recurso necesito para sostener N animales? | — | — | — | — | — |
| 00-preguntas_ejemplo:19 | ¿Cómo varía la tasa de crecimiento según la estación del año? | — | 2 (2 matiza) | HANK-TECH-073 | 3AR | aprueba_con_reservas (2-1) |
| 00-preguntas_ejemplo:20 | ¿Qué proporción de la superficie total corresponde a cada tipo de rec… | — | 1 (1 invalida) | HANK-TECH-070 | 2R/1AR | rechaza (2-1) |

## Ronda 2 — preguntas reales (literal vs. normalizada)

24 preguntas formuladas por un productor real (HANK-TECH-081..084), cada una en dos variantes: `literal` (tal como la formuló) y `normalizada` (reescrita contra entidades reales del dataset, HANK-TECH-082). `tool esperada` viene del pre-registro fijado antes de correr (HANK-TECH-084, `01-preregistro.md`, migrado a campo curado por HANK-TECH-085). `¿match?` compara la tool realmente ejecutada contra esa expectativa — **no** es el veredicto del jurado, que va en la columna siguiente. Las dos últimas columnas de esta fila resumen agregan esa misma señal estructural (tool ejecutada vs. tool esperada) — no confundir con "Coincide/Discrepa con pre-registro" (28/4/16) de `01-preregistro.md`/`CHANGELOG.md`, que contrasta el veredicto del jurado.

| Total | Respondidas | Votadas | Rechazadas (jurado) | Sin consenso | Tool ejecutada = esperada | Tool ejecutada ≠ esperada |
|---|---|---|---|---|---|---|
| 48 | 47 | 48 | 16 | 16 | 19 | 29 |

| P | pregunta (literal) | tool esperada | literal: status | literal: ¿match? | literal: veredicto | normalizada: status | normalizada: ¿match? | normalizada: veredicto |
|---|---|---|---|---|---|---|---|---|
| P01 | ¿Qué diferencia de tasa de crecimiento tengo hoy entre el Lote 4 y el… | ninguna | no_tool | ✓ | sin_consenso (1-1-1) | ok | ✗ | sin_consenso (1-1-1) |
| P02 | ¿Cuál es el lote con mayor crecimiento activo este mes con pastura ba… | ninguna | no_tool | ✓ | rechaza (2-1) | ok | ✗ | sin_consenso (1-1-1) |
| P03 | Comparame la producción histórica del Lote 3c contra el Lote 4b duran… | ninguna | ok_sin_texto | ✗ | rechaza (3) | ok | ✗ | rechaza (2-1) |
| P04 | ¿Qué lote con campo natural respondió mejor a las últimas lluvias del… | ninguna | ok | ✗ | aprueba_con_reservas (3) | ok | ✗ | rechaza (2-1) |
| P05 | Decime cuáles son los 3 lotes con menor tasa de crecimiento en lo que… | ninguna | no_tool | ✓ | sin_consenso (1-1-1) | ok | ✗ | aprueba (2-1) |
| P06 | ¿Qué rinde más en este momento: los verdeos de invierno o las pastura… | bar_chart | no_tool | ✗ | aprueba_con_reservas (2-1) | ok | ✓ | aprueba_con_reservas (2-1) |
| P07 | ¿Cómo viene la tasa de crecimiento de la alfalfa comparada con la fes… | bar_chart | ok | ✓ | aprueba_con_reservas (2-1) | ok_sin_texto | ✓ | rechaza (2-1) |
| P08 | Históricamente, ¿cuál recurso me da más raciones entre enero y marzo… | ninguna | no_tool | ✓ | sin_consenso (1-1-1) | ok | ✗ | sin_consenso (2-1) |
| P09 | En años secos, ¿qué recurso forrajero mantuvo mejor la producción de… | ninguna | no_tool | ✓ | aprueba_con_reservas (2-1) | ok_sin_texto | ✗ | sin_consenso (1-1-1) |
| P10 | ¿Cuál es la brecha de crecimiento entre el campo natural y las pastur… | ninguna | no_tool | ✓ | sin_consenso (1-1-1) | ok | ✗ | aprueba_con_reservas (2-1) |
| P11 | ¿Cuál de mis campos tiene hoy la mayor disponibilidad de raciones tot… | ninguna | ok | ✗ | sin_consenso (1-1-1) | ok | ✗ | rechaza (3) |
| P12 | Comparame la tasa de crecimiento promedio de Bunge contra Don Julio e… | bar_chart | no_tool | ✗ | sin_consenso (1-1-1) | ok_sin_texto | ✓ | sin_consenso (1-1-1) |
| P13 | ¿En cuál de los dos campos impactó más la falta de lluvias del último… | ninguna | no_tool | ✓ | sin_consenso (1-1-1) | ok_sin_texto | ✗ | rechaza (2-1) |
| P14 | ¿Qué campo tiene el mejor promedio histórico de crecimiento de verdeo… | ninguna | ok | ✗ | rechaza (3) | ok | ✗ | rechaza (3) |
| P15 | ¿Cómo varió la producción de raciones por hectárea entre La Paz y La… | ninguna | no_tool | ✓ | sin_consenso (1-1-1) | ok_sin_texto | ✗ | rechaza (3) |
| P16 | ¿Cómo se compara el crecimiento de este mes con el mismo mes de un añ… | line_chart | ok_sin_texto | ✗ | sin_consenso (1-1-1) | ok_sin_texto | ✗ | rechaza (2-1) |
| P17 | En un año con más de 800 mm acumulados, ¿cuál fue la tasa máxima que… | ninguna | ok_sin_texto | ✗ | rechaza (3) | no_tool | ✓ | aprueba_con_reservas (2-1) |
| P18 | ¿A partir de cuántos milímetros de lluvia en el mes empiezo a ver un… | ninguna | ok | ✗ | aprueba_con_reservas (2-1) | ok | ✗ | aprueba_con_reservas (2-1) |
| P19 | Comparame la producción del Lote 20b en este verano contra el verano… | ninguna | ok_sin_texto | ✗ | rechaza (2-1) | error | ✓ | rechaza (3) |
| P20 | ¿Qué campo respondió mejor a la salida del invierno en los años fríos? | ninguna | ok_sin_texto | ✗ | aprueba_con_reservas (2-1) | ok_sin_texto | ✗ | aprueba_con_reservas (2-1) |
| P21 | Si cierro el Lote 8a durante 20 días desde hoy, ¿cuántas raciones est… | soporte_animal | no_tool | ✗ | aprueba_con_reservas (2-1) | ok_sin_texto | ✓ | rechaza (2-1) |
| P22 | ¿Cuál es el recurso forrajero de Los Amigos que más rápido recupera l… | ninguna | no_tool | ✓ | sin_consenso (1-1-1) | ok | ✗ | sin_consenso (2-1) |
| P23 | ¿Qué pradera me conviene destinar a reserva (fardo/silaje) según las… | bar_chart | ok | ✓ | aprueba_con_reservas (2-1) | ok | ✓ | aprueba_con_reservas (2-1) |
| P24 | ¿Qué lotes de campo natural están creciendo por debajo del promedio d… | ninguna | no_tool | ✓ | aprueba_con_reservas (2-1) | ok_sin_texto | ✗ | rechaza (2-1) |
