---
domain: tech
type: tech-ticket
---

# Preguntas — segunda ronda, variante normalizada al dataset real

Variante normalizada de [`01-preguntas.md`](./01-preguntas.md) (HANK-TECH-082), producida según
HANK-ADR-019 (`02-System/decisions/HANK-ADR-019_preguntas_dos_variantes.md`): mismos 24 IDs (`P01`…`P24`),
mismo texto e intención, pero con los 16 campos ficticios sustituidos por el campo real que
el propio productor ancló sin saberlo — a través de los lotes que sí existen en
`data/tapalqueii.csv` — y con toda referencia temporal relativa ("hoy", "este mes", "esta
primavera", …) resuelta contra una fecha de referencia fija. Corre junto con la variante
literal (`01-preguntas.md`) para que la comparación entre ambas atribuya cada fallo a su
causa: dato ausente en el dataset (falla en la literal, no en la normalizada) vs. capacidad
analítica del agente (falla en ambas).

## Fecha de referencia

**2026-08-21** — último dato disponible en `data/tapalqueii.csv` (`Fecha.max()`). Toda
referencia relativa a "hoy" o "ahora" en las preguntas originales se resuelve contra esta
fecha, no contra la fecha real de ejecución.

Resoluciones aplicadas:

| Expresión original | Resolución |
|---|---|
| "hoy" / "en este momento" | 2026-08-21 |
| "este mes" | agosto 2026 |
| "en lo que va del mes" | 1 al 21 de agosto de 2026 |
| "esta primavera" | septiembre–noviembre 2025 (última ventana de primavera completa) |
| "este verano" | diciembre 2025–febrero 2026 |
| "verano del año pasado" | diciembre 2024–febrero 2025 |
| "último trimestre" | 21 de mayo al 21 de agosto de 2026 |
| "últimos 3 años" | 21 de agosto de 2023 al 21 de agosto de 2026 |
| "un año seco como el 2022/2023" | agosto de 2022 |

Expresiones sin ventana temporal concreta en el original (p. ej. "primavera" sin "esta",
"años secos", "años fríos", "octubre" sin año) se dejan tal cual: son agregaciones
históricas sobre todo el rango del dataset, no una fecha puntual a resolver.

## Mapeo de campos ficticios → campos reales

El mapeo es de pares **(Campo, Lote)**, no de sustituciones independientes: `Lote` no es una
clave por sí sola (el mismo identificador de lote aparece en más de un campo real), así que
sustituir Campo y Lote por separado generaría combinaciones que no existen en el dataset. El
mapeo queda **congelado** en este documento — no se regenera por LLM en cada corrida — para
que las corridas sean comparables entre sí (HANK-ADR-019).

### Anclados por lote

Tres campos ficticios nombran lotes que existen en el CSV; el campo real se determina por
cuál concentra el volumen de filas de esos lotes:

| Campo ficticio | Campo real | Evidencia (filas por lote, `data/tapalqueii.csv`) |
|---|---|---|
| Il Garda | **Montenegro** | Lote `4`: Montenegro=564 filas vs. El Fortin=135; Lote `8`: Montenegro=569 filas vs. El Fortin=135 |
| La Armonia | **Capandeguy** | Lote `3c`: Capandeguy=569 filas vs. Miramonte=54; Lote `4b`: Capandeguy=570 filas vs. Miramonte=127 |
| Mis Hijos | **Shaw** | Lotes `20b`=128, `8a`=125, `14agropiro`=254 filas, los tres presentes solo en Shaw; `8a` también aparece aislado en Miramonte (35 filas) pero ningún otro campo real tiene los tres lotes juntos |

### Por volumen (sin lote asociado en la pregunta)

Los 13 campos ficticios restantes no mencionan un lote concreto, así que se resuelven contra
el campo real con más filas en el dataset, sin reutilizar ninguno de los tres campos ya
usados arriba:

| Campo ficticio | Campo real |
|---|---|
| Banchero | Quinigua |
| La Familia | La Verónica |
| Barbados | El Puesto |
| Bunge | LA FRANCIA |
| Carro Quemado | Miramonte |
| Casco | SAN MIGUEL |
| Don Julio | La Oración |
| La cabrera | Los Ombues |
| La escondida | BASARRI |
| La Paz | 4 Robles |
| La Loma | LA NICOLASA |
| Los Amigos | Pichi Hue |
| Las gaviotas | SAN JOSÉ |

## Resolución de Recurso (festuca / agropiro)

Ninguno de los recursos mencionados en las preguntas es ficticio, pero "festuca" y
"agropiro" a secas son ambiguos frente a los valores reales de la columna `Recurso` (hay tres
variantes: `Pastura de festuca`, `Pastura de agropiro y festuca`, `Pastura de agropiro`). Se
resuelven por volumen total de filas en el dataset:

| Término de la pregunta | Candidatos reales (filas) | Resuelto a |
|---|---|---|
| festuca | `Pastura de festuca` (12.643) vs. `Pastura de agropiro y festuca` (9.911) | **Pastura de festuca** |
| agropiro | `Pastura de agropiro y festuca` (9.911) vs. `Pastura de agropiro` (4.533) | **Pastura de agropiro y festuca** |

El resto de los recursos mencionados mapean 1:1 al valor real de `Recurso`: alfalfa →
`Pastura base alfalfa`, verdeo de invierno → `Verdeo de invierno`, consociada → `Pastura
consociada`, campo natural → `Campo natural`. Esta ambigüedad solo aparece en **P07**, la
única pregunta que nombra festuca/agropiro sin un campo específico.

## Irreducibles

`data/tapalqueii.csv` no tiene columna de lluvia/precipitación. Dos preguntas dependen de un
valor en milímetros que no existe en ninguna columna del dataset y no tiene sustituto
razonable — se marcan `[IRREDUCIBLE: sin-columna-de-lluvia]` y se mantienen en el set igual,
porque ver cómo reacciona el agente ante un pedido sin respaldo en el dato es parte de lo que
la ronda quiere medir (HANK-ADR-019): **P17** y **P18**.

Ninguna pregunta de esta ronda requirió el motivo `sin-dato-de-fertilización` (el dataset no
tiene columnas de manejo/fertilización, pero ninguna de las 24 preguntas pide ese dato de
forma irreducible; P21/P23 son preguntas de manejo pero se responden con las columnas de
crecimiento existentes).

## Preguntas normalizadas

## Comparación entre Lotes (Dentro del mismo campo)

- **P01** — ¿Qué diferencia de tasa de crecimiento tengo el 2026-08-21 entre el Lote 4 y el Lote 8 del campo Montenegro?
- **P02** — ¿Cuál es el lote con mayor crecimiento activo en agosto de 2026 con Pastura base alfalfa para mandar el rodeo de ordeñe en el campo Quinigua?
- **P03** — Comparame la producción histórica del Lote 3c contra el Lote 4b durante la primavera en el campo Capandeguy.
- **P04** — ¿Qué lote con Campo natural respondió mejor a las últimas lluvias de agosto de 2026 en el campo La Verónica?
- **P05** — Decime cuáles son los 3 lotes con menor tasa de crecimiento entre el 1 y el 21 de agosto de 2026 para el campo El Puesto.

## Comparación entre Recursos Forrajeros (Mismo campo)

- **P06** — ¿Qué rinde más el 2026-08-21: los verdeos de invierno o las pasturas consociadas en el campo La Verónica?
- **P07** — ¿Cómo viene la tasa de crecimiento de la Pastura base alfalfa comparada con la Pastura de festuca en agosto de 2026?
- **P08** — Históricamente, ¿cuál recurso me da más raciones entre enero y marzo en el campo LA FRANCIA?
- **P09** — En años secos, ¿qué recurso forrajero mantuvo mejor la producción de materia seca en el campo Miramonte?
- **P10** — ¿Cuál es la brecha de crecimiento entre el Campo natural y las pasturas implantadas el 2026-08-21 en el campo SAN MIGUEL?

## Comparación entre Campos (Misma empresa / administración)

- **P11** — ¿Cuál de los campos del dataset tiene el 2026-08-21 la mayor disponibilidad de raciones totales?
- **P12** — Comparame la tasa de crecimiento promedio del campo LA FRANCIA contra el campo La Oración en agosto de 2026.
- **P13** — ¿En cuál de los dos campos impactó más la falta de lluvias del período 21 de mayo al 21 de agosto de 2026 (el campo Los Ombues o el campo BASARRI?
- **P14** — ¿Qué campo tiene el mejor promedio histórico de crecimiento de verdeos para el mes de octubre?
- **P15** — ¿Cómo varió la producción de raciones por hectárea entre el campo 4 Robles y el campo LA NICOLASA entre el 21 de agosto de 2023 y el 21 de agosto de 2026?

## Sensibilidad Climática y Años Históricos

- **P16** — ¿Cómo se compara el crecimiento de agosto de 2026 con agosto de 2022 (año seco de referencia) para el grupo de campos?
- **P17** — `[IRREDUCIBLE: sin-columna-de-lluvia]` En un año con más de 800 mm acumulados, ¿cuál fue la tasa máxima que alcanzaron las alfalfas? — el dataset no tiene columna de lluvia/precipitación acumulada; no hay forma de identificar qué año del CSV superó los 800 mm.
- **P18** — `[IRREDUCIBLE: sin-columna-de-lluvia]` ¿A partir de cuántos milímetros de lluvia en el mes empiezo a ver un salto en la tasa de crecimiento del Lote 14agropiro del campo Shaw? — el campo y el lote sí quedan resueltos (Shaw / 14agropiro), pero la pregunta pide un umbral en milímetros que el dataset no tiene forma de expresar.
- **P19** — Comparame la producción del Lote 20b del campo Shaw entre diciembre de 2025-febrero de 2026 y diciembre de 2024-febrero de 2025.
- **P20** — ¿Qué campo respondió mejor a la salida del invierno en los años fríos?

## Toma de Decisiones de Manejo y Fertilización

- **P21** — Si cierro el Lote 8a del campo Shaw durante 20 días desde el 2026-08-21, ¿cuántas raciones estimadas voy a acumular según el histórico de agosto?
- **P22** — ¿Cuál es el recurso forrajero del campo Pichi Hue que más rápido recupera la tasa de crecimiento después de una lluvia?
- **P23** — ¿Qué pradera me conviene destinar a reserva (fardo/silaje) según las tasas de crecimiento de septiembre-noviembre de 2025 (última primavera completa)?
- **P24** — ¿Qué lotes de Campo natural están creciendo por debajo del promedio del campo SAN JOSÉ y necesitan descanso?
