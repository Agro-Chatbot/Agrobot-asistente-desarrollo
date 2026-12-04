# Respuestas — ronda 03

> Respuestas simuladas con `claude -p` (HANK-ADR-043): no son una corrida real contra la API.

## Comparación entre Lotes (Dentro del mismo campo)

### P01 — ¿Qué diferencia de tasa de crecimiento tengo hoy entre el Lote 4 y el Lote 8 de mi campo (Il Garda)?

![P01](_graficos/P01.png)

\## Tasa de crecimiento — Il Garda, Lote 4 vs Lote 8 (21/08/2026)

> "Hoy" se resolvió como el **21/08/2026**, última fecha con datos en el dataset `tasas`.

| Lote | Kg MS ha/día | n |
|------|-------------|---|
| **4** | 16,08 | 1 |
| **8** | 24,16 | 1 |
| **Diferencia** | **+8,08** a favor del Lote 8 | — |

El **Lote 8 crece un 50% más rápido** que el Lote 4 en esta fecha: 24,16 vs 16,08 kg MS/ha/día, una diferencia de **8,08 kg MS/ha/día**. Ambos valores corresponden a un único registro (n=1 cada uno), típico de una medición puntual de tasa, por lo que no hay dispersión que ponderar. En el contexto de salida del invierno (agosto), ambas tasas son relativamente moderadas, lo que es esperable para la época; la diferencia puede reflejar distintos recursos forrajeros, estado del lote o manejo reciente — ¿querés ver el recurso de cada lote para contextualizarlo?

**Llamada del agente:**

```json
{
  "name": "bar_chart",
  "input": {
    "x": "Lote",
    "y": "Kg MS ha/día",
    "agg": "mean",
    "filters": [
      {
        "col": "Campo",
        "vals": "Il Garda"
      },
      {
        "col": "Lote",
        "vals": [
          "4",
          "8"
        ]
      }
    ],
    "date_from": "2026-08-21",
    "date_to": "2026-08-21",
    "dataset": "tasas"
  }
}
```

### P02 — ¿Cuál es el lote con mayor crecimiento activo este mes con pastura base alfalfa para mandar el rodeo de ordeñe en Banchero?

![P02](_graficos/P02.png)

\## Lote con mayor crecimiento — Pastura base alfalfa, Banchero (agosto 2026 hasta el día 21)

El **LOT 16/13 es el candidato claro**: con **35,1 kg MS/ha/día** casi triplica al segundo lote más productivo (LOT 15 PAST, 13,38 kg MS/ha/día) y supera ampliamente el promedio del campo de **13,67 kg MS/ha/día**. Todos los demás lotes quedan por debajo del promedio, lo que hace que LOT 16/13 sea una elección destacada para destinar el rodeo de ordeñe.

\### Algunas consideraciones antes de decidir:

| Lote | Tasa media (kg MS/ha/día) | n registros | n con valor |
|---|---|---|---|
| **LOT 16/13** | **35,1** | 5 | 3 |
| LOT 15 PAST | 13,38 | 5 | 3 |
| LOT 15 C | 13,09 | 5 | 3 |
| LOT 9 | 13,17 | 5 | 3 |
| Promedio campo | 13,67 | — | — |

⚠️ **Respaldo muestral acotado**: todos los lotes tienen **3 mediciones efectivas sobre 5 posibles** en el período (2 valores no cargados por lote). El promedio de LOT 16/13 se apoya en solo 3 registros — el número es suficiente para identificarlo como líder, pero si hay dudas sobre esa tasa, conviene verificar si hay alguna medición atípica que esté inflando el promedio.

📅 **Período parcial**: "este mes" se resolvió como **1 al 21 de agosto de 2026** (última fecha disponible en el dataset), en plena salida del invierno, momento en que la alfalfa suele retomar el crecimiento activo.

> **Recomendación**: LOT 16/13 es el lote más productivo con diferencia. Si querés confirmar, podés pedirme la serie temporal de ese lote para ver si la tasa es sostenida o si es un pico puntual.

**Llamada del agente:**

```json
{
  "name": "bar_chart",
  "input": {
    "x": "Lote",
    "y": "Kg MS ha/día",
    "agg": "mean",
    "order": "desc",
    "reference_line": "mean",
    "filters": [
      {
        "col": "Campo",
        "vals": "Banchero"
      },
      {
        "col": "Recurso",
        "vals": "Pastura base alfalfa"
      }
    ],
    "date_from": "2026-08-01",
    "date_to": "2026-08-21",
    "dataset": "tasas"
  }
}
```

### P03 — Comparame la producción histórica del Lote 3c contra el Lote 4b durante la primavera en La Armonia.

![P03](_graficos/P03.png)

\## Lote 3c vs. Lote 4b — Primavera histórica, Campo La Armonía

El gráfico compara la tasa media de crecimiento primaveral (kg MS ha/día) de ambos lotes entre 2019 y 2025. Los dos lotes siguen una trayectoria **muy similar año a año**, lo que sugiere condiciones de manejo y/o tipo de recurso parecidos: el piso común se dio en **2022** (10–12 kg MS ha/día), mientras que **2025 fue la mejor primavera registrada** para ambos (Lote 3c: 39,7 / Lote 4b: 43,2 kg MS ha/día).

El **insight principal** es que las diferencias entre lotes son menores que la variabilidad interanual: en la mayoría de los años las brechas son de 1–5 kg MS ha/día, con la excepción de **2024**, donde el Lote 3c superó al 4b por casi 6,5 kg MS ha/día (29,8 vs. 23,3), lo que merece indagar si hubo algún cambio de recurso o manejo ese año.

> **Salvedad muestral:** en cada año el `n_no_nulo` ronda el 60–70% del total de registros (ej. 12–14 de 18–20), por lo que los promedios se apoyan en un subconjunto de las mediciones disponibles. No hay registros de primavera 2026 todavía (el dataset de tasas llega hasta agosto de 2026).

¿Querés ver el recurso de cada lote para entender la diferencia de 2024, o preferís comparar por estación en vez de por año?

**Llamada del agente:**

```json
{
  "name": "bar_chart",
  "input": {
    "x": "Anio",
    "y": "Kg MS ha/día",
    "agg": "mean",
    "group_by": "Lote",
    "filters": [
      {
        "col": "Campo",
        "vals": "La Armonia"
      },
      {
        "col": "Estacion",
        "vals": "Primavera"
      },
      {
        "col": "Lote",
        "vals": [
          "3c",
          "4b"
        ]
      }
    ],
    "dataset": "tasas"
  }
}
```

### P04 — ¿Qué lote con campo natural respondió mejor a las últimas lluvias del mes en La Familia?

![P04](_graficos/P04.png)

\## Campo Natural en La Familia — agosto 2026 (1 al 21)

El período analizado es **agosto 1 al 21 de 2026** (últimas fechas disponibles en `tasas`; agosto 2026 es parcial).

**El lote 3B lideró la respuesta** con una tasa media de **26 kg MS/ha/día**, superando el promedio del campo (20,84 kg MS/ha/día) en más de 5 kg. Lo siguen **E2** (21,6) y **B4** (21,3), también por encima del promedio. En el extremo opuesto, **8B** fue el que menos respondió con 14,7 kg MS/ha/día.

> ⚠️ **Dos salvedades importantes:**
> - Cada lote tiene **n=5 registros** en el período, pero solo **3 con valor cargado** (`n_no_nulo=3`): los promedios se calculan sobre esos 3 datos, con cobertura parcial del mes.
> - El lote **5B no tiene ningún dato** en el período (n=0); no es posible evaluarlo.
>
> Para confirmar si la mejora se correlaciona con las lluvias, podría complementarse con un gráfico de precipitaciones del campo La Familia en el mismo período usando el dataset `precipitaciones`.

**Llamada del agente:**

```json
{
  "name": "bar_chart",
  "input": {
    "x": "Lote",
    "y": "Kg MS ha/día",
    "agg": "mean",
    "filters": [
      {
        "col": "Campo",
        "vals": "La Familia"
      },
      {
        "col": "Recurso",
        "vals": "Campo natural"
      }
    ],
    "date_from": "2026-08-01",
    "date_to": "2026-08-21",
    "reference_line": "mean",
    "dataset": "tasas"
  }
}
```

### P05 — Decime cuáles son los 3 lotes con menor tasa de crecimiento en lo que va del mes para Barbados.

![P05](_graficos/P05.png)

**Período analizado: 1 al 21 de agosto de 2026** (última fecha con datos en el dataset).

Los 3 lotes de **Barbados** con menor tasa media de crecimiento en lo que va de agosto son el **Lote 5** (5,7 kg MS/ha/día), el **Lote 3** (13,1 kg MS/ha/día) y el **Lote 2** (14,2 kg MS/ha/día). El Lote 5 se destaca como el más rezagado, con una tasa casi 3 veces menor que los otros dos, lo que podría justificar revisar su estado o diferir el ingreso del rodeo.

⚠️ **Salvedad de respaldo muestral:** los tres lotes muestran `n=5` registros en el período pero solo `n_no_nulo=3` con valor cargado, es decir, 2 registros sin datos en cada lote. Los promedios se calculan sobre 3 observaciones, por lo que conviene tomar estos valores como orientativos y no definitivos.

**Llamada del agente:**

```json
{
  "name": "bar_chart",
  "input": {
    "x": "Lote",
    "y": "Kg MS ha/día",
    "agg": "mean",
    "top_n": 3,
    "order": "asc",
    "filters": [
      {
        "col": "Campo",
        "vals": "Barbados"
      }
    ],
    "date_from": "2026-08-01",
    "date_to": "2026-08-21",
    "dataset": "tasas"
  }
}
```

## Comparación entre Recursos Forrajeros (Mismo campo)

### P06 — ¿Qué rinde más en este momento: los verdeos de invierno o las pasturas consociadas en La Familia?

![P06](_graficos/P06.png)

\## Resultado para La Familia — 1 al 21 de agosto de 2026

**En este momento, el verdeo de invierno rinde más** que la pastura consociada:

| Recurso | Kg MS ha/día | Registros con valor |
|---|---|---|
| Verdeo de invierno | **43,25** | 6 de 10 |
| Pastura consociada | 29,76 | 27 de 45 |

📌 **Insight principal:** El verdeo de invierno supera a la pastura consociada en un ~45% durante la salida del invierno en La Familia, lo que es esperable dado que los verdeos anuales están en su pico de producción en esta época. Sin embargo, **el dato del verdeo se apoya en solo 6 registros con valor cargado** (n_no_nulo=6 sobre n=10), frente a 27 de la pastura consociada, por lo que el promedio del verdeo es menos robusto y conviene tomarlo con cautela.

> **Notas metodológicas:**
> - "Este momento" = últimas 3 semanas con datos disponibles en `tasas` (01/08 – 21/08/2026), año parcial.
> - En La Familia solo existen estos dos recursos más "Campo natural" (no "Verdeo de avena", "Triticale", etc.).
> - Ambos grupos tienen registros sin valor cargado (n vs n_no_nulo): si hay lotes sin medición reciente, el promedio podría estar subestimado o sesgado.

**Llamada del agente:**

```json
{
  "name": "bar_chart",
  "input": {
    "x": "Recurso",
    "y": "Kg MS ha/día",
    "agg": "mean",
    "reference_line": "mean",
    "filters": [
      {
        "col": "Campo",
        "vals": "La Familia"
      },
      {
        "col": "Recurso",
        "vals": [
          "Verdeo de invierno",
          "Pastura consociada"
        ]
      }
    ],
    "date_from": "2026-08-01",
    "date_to": "2026-08-21",
    "dataset": "tasas"
  }
}
```

### P07 — ¿Cómo viene la tasa de crecimiento de la alfalfa comparada con la festuca este mes?

![P07](_graficos/P07.png)

\## Tasa de crecimiento: Alfalfa vs. Festuca — agosto 2026 (1 al 21)

> **Período efectivo:** 2026-08-01 → 2026-08-21 (última fecha con datos en `tasas`). Agosto 2026 es un mes parcial.

\### Resultados

| Recurso | Kg MS ha/día | Registros con valor |
|---|---|---|
| Pastura base alfalfa | **15,5** | 49/105 |
| Pastura de agropiro y festuca | **17,2** | 56/90 |
| Pastura de festuca (pura) | **25,5** | 107/220 |

\---

La **festuca pura** lidera claramente con 25,5 kg MS ha/día, casi el doble que la alfalfa (15,5 kg MS ha/día) en este período. Esto es esperable en la **salida del invierno**: las gramíneas de estación fría como festuca tienen su pico de actividad en agosto–septiembre, mientras que la alfalfa recién empieza a despertar. Vale aclarar que en todos los recursos **menos del 50–62% de los registros tienen valor cargado** (ej. alfalfa: solo 49 de 105 con dato), lo que añade incertidumbre a los promedios — especialmente el de alfalfa, que tiene el respaldo muestral más bajo. Si querés una comparación más robusta, podría convenir ampliar el rango al mes completo o a la estación "Invierno".

**Llamada del agente:**

```json
{
  "name": "bar_chart",
  "input": {
    "x": "Recurso",
    "y": "Kg MS ha/día",
    "agg": "mean",
    "filters": [
      {
        "col": "Recurso",
        "vals": [
          "Pastura base alfalfa",
          "Pastura de festuca",
          "Pastura de agropiro y festuca"
        ]
      }
    ],
    "date_from": "2026-08-01",
    "date_to": "2026-08-21",
    "dataset": "tasas"
  }
}
```

### P08 — Históricamente, ¿cuál recurso me da más raciones entre enero y marzo en Bunge?

![P08](_graficos/P08.png)

\## Raciones de enero a marzo en Bunge 🌱

**Ganador en raciones totales: Promoción de raigras**, con **785 EV soportados** (6.284 kg MS/día), frente a los 549 EV del Campo natural (4.394 kg MS/día).

El resultado se explica principalmente por la **superficie**: la Promoción de raigras ocupa 302 ha contra las 183 ha del Campo natural. De hecho, si mirás la eficiencia por hectárea, el **Campo natural produce más raciones por ha** (3,0 EV/ha vs. 2,6 EV/ha), gracias a una tasa media superior (24,1 vs. 20,8 kg MS/ha/día).

> ⚠️ Estos valores son **capacidad potencial máxima** en el verano histórico de Bunge: no descuentan pérdidas por pisoteo, rechazo ni calidad nutritiva. Entre enero y marzo, ambos recursos están en su pico estival, así que la tasa de 20–24 kg MS/ha/día es consistente con esa época.

**Resumen ejecutivo:** si querés más raciones absolutas → Promoción de raigras; si querés mayor eficiencia por hectárea → Campo natural.

**Llamada del agente:**

```json
{
  "name": "soporte_animal",
  "input": {
    "filters": [
      {
        "col": "Campo",
        "vals": "Bunge"
      },
      {
        "col": "Mes",
        "vals": [
          "Enero",
          "Febrero",
          "Marzo"
        ]
      }
    ],
    "group_by": "Recurso"
  }
}
```

### P09 — En años secos, ¿qué recurso forrajero mantuvo mejor la producción de materia seca en Carro Quemado?

![P09](_graficos/P09.png)

\## Carro Quemado: recursos forrajeros en años secos

Los **años secos** en Carro Quemado (lluvia acumulada anual por debajo del promedio de 942 mm) fueron **2019 (892 mm), 2020 (875 mm), 2021 (941 mm) y 2022 (840 mm)**. Con ese contexto, esto muestra el gráfico:

\---

\### 🏆 Recurso más resiliente en seco: **Pastura de agropiro**
En 2022 (el año más seco, 840 mm) alcanzó **~25 kg MS/ha/día**, su mejor valor en período seco, y mostró la menor caída relativa entre las pasturas implantadas. No obstante, el respaldo muestral es bajo (n=24 por año, es decir, un solo lote), por lo que este resultado hay que tomarlo con cautela.

\---

\### 📊 Comportamiento por recurso en años secos (2019–2022)

| Recurso | Rango en años secos | Observación clave |
|---|---|---|
| **Pastura de agropiro** | 20–25 kg MS/ha/día | Mayor producción absoluta en seco; caída mínima |
| **Pastura consociada** | 16–23 kg MS/ha/día | Creció incluso en seco (posible efecto de maduración de la pastura) |
| **Pastura de festuca** | 19–23 kg MS/ha/día | Leve dip en 2021, se recuperó en 2022 |
| **Pastura de agropiro y festuca** | 18–22 kg MS/ha/día | Similar a festuca, dip en 2021 |
| **Campo natural** | 15–17 kg MS/ha/día | El más estable en términos relativos (~88% del valor de años lluviosos); menor producción absoluta |
| **Promoción de raigrás** | 19–22 kg MS/ha/día | La **más sensible a la sequía**: cayó claramente en 2021 (18.8) y 2022 (19.1), los dos años más secos |

\---

\### ⚠️ Salvedad importante: tendencia ascendente confunde el análisis

Todos los recursos muestran una **tendencia creciente general entre 2019 y 2026**, independientemente de la lluvia. Esto dificulta aislar el "efecto sequía" del efecto natural de maduración/establecimiento de las pasturas. Los años secos (2019–2022) coinciden con la primera mitad del período, y los años lluviosos (2023–2025) con la segunda, lo que confunde la comparación seco/húmedo con joven/maduro.

\---

\### 🌧️ Patrón más claro
El único recurso que **sí muestra un dip claro y consistente en los años más secos (2021–2022)**, diferenciándose del resto, es la **Promoción de raigrás**: cayó cuando los demás se mantuvieron o subieron, lo que sugiere mayor sensibilidad hídrica. En el otro extremo, el **Campo natural** es el más estable en términos relativos, aunque su nivel de producción absoluta es el más bajo.

¿Querés profundizar en algún recurso específico o comparar por estación dentro de los años secos?

**Llamada del agente:**

```json
{
  "name": "bar_chart",
  "input": {
    "x": "Anio",
    "y": "Precipitación mm",
    "agg": "sum",
    "dataset": "precipitaciones",
    "filter_col": "Campo",
    "filter_val": "Carro Quemado",
    "reference_line": "mean"
  }
}
```

### P10 — ¿Cuál es la brecha de crecimiento entre el campo natural y las pasturas implantadas hoy en Casco?

![P10](_graficos/P10.png)

\## Brecha de crecimiento en Casco — 21 de agosto de 2026

> **"Hoy"** se resolvió contra la última fecha con datos del dataset: **2026-08-21** (año parcial). De las 5 pasturas implantadas definidas en la categoría, solo **Pastura consociada** y **Pastura de agropiro** tienen registros en Casco; Pastura de festuca, Pastura de agropiro y festuca y Pastura base alfalfa no existen en ese campo.

\---

En ese corte de **salida del invierno**, el campo natural de Casco crece a **22,9 kg MS/ha/día**, mientras que las pasturas implantadas lo superan claramente: la consociada alcanza **30,5 kg MS/ha/día** y el agropiro **32,0 kg MS/ha/día**, lo que implica una **brecha de +7,6 a +9,1 kg MS/ha/día** (≈ +33 a +40 %).

La brecha es esperable en esta época: las pasturas implantadas, especialmente las de gramíneas estivales tardías como el agropiro, están mejor posicionadas para crecer en el arranque de primavera frente a un campo natural todavía lento.

⚠️ **Salvedad:** el dato de Pastura de agropiro se apoya en **un solo registro (n=1)**, por lo que ese valor debe tomarse con cautela — puede no ser representativo del comportamiento real del recurso en el campo.

**Llamada del agente:**

```json
{
  "name": "bar_chart",
  "input": {
    "x": "Recurso",
    "y": "Kg MS ha/día",
    "agg": "mean",
    "filters": [
      {
        "col": "Campo",
        "vals": "Casco"
      },
      {
        "col": "Recurso",
        "vals": [
          "Campo natural",
          "Pastura consociada",
          "Pastura de agropiro"
        ]
      }
    ],
    "date_from": "2026-08-21",
    "date_to": "2026-08-21",
    "dataset": "tasas"
  }
}
```

## Comparación entre Campos (Misma empresa / administración)

### P11 — ¿Cuál de mis campos tiene hoy la mayor disponibilidad de raciones totales?

![P11](_graficos/P11.png)

\## Campo con mayor disponibilidad de raciones — 21/08/2026

> **"Hoy"** se resolvió contra la última fecha con datos en `tasas`: **2026-08-21** (año parcial).

\### 🏆 El campo con mayor disponibilidad es **Casco**

| Campo | Tasa media (kg MS/ha/día) | Superficie (ha) | MS disponible (kg MS/día) | EV soportados |
|---|---|---|---|---|
| **Casco** | **31.3** | 1.545 | **48.405** | **6.051** |
| Ronald | 24.5 | 1.825 | 44.666 | 5.583 |
| Carro Quemado | 20.9 | 1.986 | 41.546 | 5.193 |
| Miguelito | 16.4 | 2.020 | 33.062 | 4.133 |

**Casco lidera con 48.405 kg de MS disponibles por día**, equivalente a **6.051 EV** con una ración de 8 kg MS/día. Su ventaja no es la mayor superficie (Miguelito y Carro Quemado son más grandes), sino su **tasa de crecimiento excepcional de 31,3 kg MS/ha/día**, la más alta de todos los campos con datos.

📌 **Tres campos muestran disponibilidad cero** (El Caminante, El Puesto, Santa Fé): no tienen registros cargados para esa fecha, no implica que no produzcan forraje.

> ⚠️ Estimación de capacidad **potencial máxima**: no descuenta pisoteo, rechazo ni pérdidas por calidad nutritiva.

**Llamada del agente:**

```json
{
  "name": "soporte_animal",
  "input": {
    "group_by": "Campo",
    "date_from": "2026-08-21",
    "date_to": "2026-08-21"
  }
}
```

### P12 — Comparame la tasa de crecimiento promedio de Bunge contra Don Julio este mes.

![P12](_graficos/P12.png)

\## Tasa de crecimiento promedio — Bunge vs. Don Julio | Agosto 2026 (1 al 21)

> **"Este mes"** se resolvió como **agosto 2026 hasta el 21/08/2026**, la última fecha con datos en `tasas` (mes y año parciales).

**Bunge** lidera con **15,9 kg MS/ha/día** contra **14,93 kg MS/ha/día** de **Don Julio**, una diferencia de apenas ~1 kg MS/ha/día que los deja a ambos muy cerca del promedio conjunto (15,42 kg MS/ha/día).

⚠️ **Salvedad importante sobre Don Julio:** sus 90 registros del período tienen solo **18 con valor cargado** (n_no_nulo=18 vs. n=90), lo que significa que **el 80% de sus registros no tiene dato**. El promedio de Don Julio se apoya en una base muy pequeña y debe tomarse con cautela — no es tan confiable como el de Bunge (n_no_nulo=40 sobre 50).

En resumen, **Bunge muestra un resultado ligeramente superior y con mucho mayor respaldo muestral**; para Don Julio sería recomendable revisar por qué tantos lotes no tienen tasa cargada en este período.

**Llamada del agente:**

```json
{
  "name": "bar_chart",
  "input": {
    "x": "Campo",
    "y": "Kg MS ha/día",
    "agg": "mean",
    "filters": [
      {
        "col": "Campo",
        "vals": [
          "Bunge",
          "Don Julio"
        ]
      }
    ],
    "date_from": "2026-08-01",
    "date_to": "2026-08-21",
    "reference_line": "mean",
    "dataset": "tasas"
  }
}
```

### P13 — ¿En cuál de los dos campos impactó más la falta de lluvias del último trimestre (La cabrera o La escondida?

![P13](_graficos/P13.png)

\## Lluvias en el último trimestre (26 may – 26 ago 2026)

El gráfico muestra el acumulado de precipitaciones en los últimos tres meses para ambos campos:

| Campo | mm acumulados |
|---|---|
| **La Escondida** | **170,9 mm** |
| La Cabrera | 226,2 mm |

**La Escondida fue el campo más afectado por la falta de lluvias**, acumulando ~55 mm menos que La Cabrera en el período — un 24% por debajo. Ambos campos están en pleno otoño-invierno (el trimestre más seco del año en la región), pero La Escondida quedó notablemente por debajo del promedio conjunto (198,6 mm).

> ⚠️ **Dos aclaraciones importantes:**
> - El período "último trimestre" se resolvió contra la última fecha disponible del dataset: **2026-05-26 → 2026-08-26** (año parcial).
> - Este gráfico muestra *cuál campo llovió menos*, pero **no confirma en sí mismo si esa lluvia es anómala** respecto a años anteriores. Para eso habría que comparar con el histórico del mismo trimestre. ¿Querés que lo haga?

**Llamada del agente:**

```json
{
  "name": "bar_chart",
  "input": {
    "x": "Campo",
    "y": "Precipitación mm",
    "agg": "sum",
    "dataset": "precipitaciones",
    "filters": [
      {
        "col": "Campo",
        "vals": [
          "La Cabrera",
          "La Escondida"
        ]
      }
    ],
    "date_from": "2026-05-26",
    "date_to": "2026-08-26",
    "reference_line": "mean"
  }
}
```

### P14 — ¿Qué campo tiene el mejor promedio histórico de crecimiento de verdeos para el mes de octubre?

![P14](_graficos/P14.png)

\## 🌾 Mejor promedio de crecimiento de verdeos en octubre

**El Progreso** lidera con **81,58 kg MS/ha/día**, seguido de **Ronald** con 69,36 kg MS/ha/día. Ambos están por encima del promedio general del subconjunto (54,28 kg MS/ha/día), mientras que los 5 campos restantes quedan por debajo.

Dos salvedades importantes antes de tomar este resultado como definitivo:

- **El Progreso tiene n_no_nulo=26 sobre n=51**: la mitad de sus registros de octubre no tiene valor de tasa cargado. Su promedio se calcula solo sobre los 26 registros con dato, lo que puede sobreestimarlo si los valores faltantes corresponden a campañas de bajo rendimiento.
- **Solo 7 de los 32 campos** tienen verdeos registrados en octubre; el resto no aparece porque no tiene datos de ese recurso en ese mes, no porque haya crecido menos.

> Los verdeos considerados fueron: Verdeo de invierno, Verdeo de avena, Verdeo de maíz, Verdeo de triticale, Verdeo de sorgo, Verdeo de raigrás y Verdeo de verano.

**Llamada del agente:**

```json
{
  "name": "bar_chart",
  "input": {
    "x": "Campo",
    "y": "Kg MS ha/día",
    "agg": "mean",
    "order": "desc",
    "reference_line": "mean",
    "filters": [
      {
        "col": "Recurso",
        "vals": [
          "Verdeo de invierno",
          "Verdeo de avena",
          "Verdeo de maiz",
          "Verdeo de triticale",
          "Verdeo de sorgo",
          "Verdeo de raigras",
          "Verdeo de verano"
        ]
      },
      {
        "col": "Mes",
        "vals": "Octubre"
      }
    ],
    "dataset": "tasas"
  }
}
```

### P15 — ¿Cómo varió la producción de raciones por hectárea entre La Paz y La Loma en los últimos 3 años?

![P15](_graficos/P15.png)

\## Tasa de crecimiento: La Paz vs. La Loma (ago 2023 – ago 2026)

El período analizado es **21/08/2023 → 21/08/2026** (últimos 3 años de datos disponibles en `tasas`).

\---

\### Qué muestra el gráfico

**La Loma** dominó claramente el período inicial (2023–2024), con picos de primavera–verano de **50–57 kg MS ha/día** (nov–dic 2023, dic 2024), mientras La Paz apenas alcanzaba 10–28 kg MS ha/día en esas mismas fechas. Ambos campos comparten el patrón estacional típico: pico en primavera–verano, caída en invierno.

**El quiebre ocurre a partir de fines de 2025:** La Paz escala fuertemente y en verano–otoño 2026 llega a valores de **60–75 kg MS ha/día** (pico en mar-2026: 74,9 kg), superando con claridad a La Loma, que en ese mismo período se mantiene entre 15 y 40 kg.

\---

\### ⚠️ Caveats importantes

| | La Paz (n lotes) | La Loma (n lotes) |
|---|---|---|
| Ago–dic 2023 | **1 solo lote** | 9 lotes |
| 2024 | 1 → 3 lotes | 9 → 12 lotes |
| 2025 | 3 → 7 lotes | 13 lotes |
| 2026 | 6–11 lotes | 15–26 lotes |

- **La Paz en 2023 está respaldada por apenas 1 lote** (n=1 en cada fecha): ese promedio es el valor de un único lote, no del campo. La comparación con La Loma (n=9) no es simétrica.
- El crecimiento de La Paz refleja en parte la **incorporación de más lotes al campo** a lo largo del período, no solo mejora de productividad en los lotes existentes.
- Hay varias fechas con `n_no_nulo=0` en ambos campos (medición ausente en esa péntada), lo que genera huecos en la serie.

\---

\### Resumen del insight principal

La Loma fue el campo más productivo en 2023–2024; La Paz revertió esa relación a partir de la primavera 2025 y lo superó ampliamente en verano–otoño 2026. Sin embargo, dado que La Paz triplicó su cantidad de lotes registrados durante el período, **parte del incremento observado es estructural (más lotes incorporados) y no puramente productivo**. Para separar ambos efectos, convendría analizar por lote individual o controlar por la cobertura de cada campo en cada año.

**Llamada del agente:**

```json
{
  "name": "line_chart",
  "input": {
    "x": "Fecha",
    "y": "Kg MS ha/día",
    "agg": "mean",
    "group_by": "Campo",
    "filters": [
      {
        "col": "Campo",
        "vals": [
          "La Paz",
          "La Loma"
        ]
      }
    ],
    "date_from": "2023-08-21",
    "date_to": "2026-08-21",
    "dataset": "tasas"
  }
}
```

## Sensibilidad Climática y Años Históricos

### P16 — ¿Cómo se compara el crecimiento de este mes con el mismo mes de un año seco como el 2022/2023 para el grupo de campos?

![P16](_graficos/P16.png)

\## Agosto 2026 vs. años "secos" — Crecimiento promedio del grupo de campos

El gráfico muestra el promedio de crecimiento (kg MS/ha/día) en agosto para cada año disponible, con una línea de referencia en **11,6 kg MS/ha/día** (promedio del período completo).

\### Lectura comparativa

| Año | Agosto (kg MS/ha/día) | n registros válidos |
|-----|----------------------|---------------------|
| 2022 | 8,4 | 1.089 |
| 2023 | 9,7 | 913 |
| **2026** | **21,2** | **1.944** |

\### Insight principal

**Agosto 2026 duplica ampliamente el crecimiento registrado en agosto de 2022 y 2023**, los años que señalás como secos. Mientras esos años mostraron valores de 8–10 kg MS/ha/día (ambos por debajo del promedio histórico de agosto), agosto 2026 marca 21,2 kg/ha/día, el valor más alto de la serie y muy por encima del promedio.

\### Salvedades importantes

1. **2026 es parcial**: los datos de agosto 2026 llegan hasta el 21/8, por lo que el promedio podría ajustarse levemente al cierre del mes.
2. **El n de 2026 es el más alto** (n=3.420 total, 1.944 con valor), mientras que años anteriores tienen menos campos monitoreados — parte del aumento en el promedio puede reflejar incorporación de lotes más productivos al seguimiento.
3. La atribución de "año seco" a 2022/2023 la tomé del contexto que vos aportás. Si querés confirmarlo con los datos, puedo mostrarte los mm acumulados de agosto en esos años desde el dataset de **precipitaciones**.

**Llamada del agente:**

```json
{
  "name": "bar_chart",
  "input": {
    "x": "Anio",
    "y": "Kg MS ha/día",
    "agg": "mean",
    "filter_col": "Mes",
    "filter_val": "Agosto",
    "reference_line": "mean",
    "dataset": "tasas"
  }
}
```

### P17 — En un año con más de 800 mm acumulados, ¿cuál fue la tasa máxima que alcanzaron las alfalfas?

![P17](_graficos/P17.png)

Aquí está la síntesis completa de ambos análisis:

\---

\## Respuesta: tasa máxima de alfalfa en años con >800 mm acumulados

\### Años con >800 mm (promedio entre los 32 campos)
Todos los años completos del dataset superan ese umbral:
| Año | Lluvia prom./campo | >800 mm? |
|-----|-------------------|----------|
| 2019 | ~802 mm | ✓ |
| 2020 | ~847 mm | ✓ |
| 2021 | ~929 mm | ✓ |
| 2022 | ~803 mm | ✓ |
| 2023 | ~858 mm | ✓ |
| 2024 | ~969 mm | ✓ |
| 2025 | ~1.253 mm | ✓ |
| 2026 | ~544 mm | ✗ parcial (sólo hasta ago.) |

\### Tasa máxima de Pastura base alfalfa
La tasa más alta registrada en esos años fue **275,59 kg MS/ha/día**, ocurrida en **2019**. Ese valor es además el máximo absoluto de todo el dataset `tasas`.

\---

\### ⚠️ Tres salvedades importantes

1. **n=1 en cada año**: el máximo de cada año corresponde a un solo registro. El 275,59 de 2019 es un valor puntual, muy alejado del segundo máximo histórico (183,11 en 2021 y 166,52 en 2025), lo que lo hace sospechoso de ser un dato atípico o de entrada excepcional. No es representativo del comportamiento habitual de la alfalfa.

2. **Comparación inter-dataset aproximada**: la lluvia que muestra el dataset `precipitaciones` es el promedio de los 32 campos. El campo específico donde se registró el máximo de alfalfa pudo haber tenido más o menos lluvia que ese promedio; no hay herramienta para cruzar ambos datasets campo por campo.

3. **2026 excluido**: es año parcial (datos hasta agosto en ambos datasets), por lo que no es comparable como "año con >800 mm acumulados".

¿Querés ver en qué campo y lote ocurrió ese máximo de 275,59 kg MS/ha/día en 2019?

**Llamada del agente:**

```json
{
  "name": "bar_chart",
  "input": {
    "x": "Anio",
    "y": "Precipitación mm",
    "agg": "mean",
    "dataset": "precipitaciones"
  }
}
```

### P18 — ¿A partir de cuántos milímetros de lluvia en el mes empiezo a ver un salto en la tasa de crecimiento del Lote 14agropiro de Mis Hijos?

![P18](_graficos/P18.png)

\## Lo que muestro vs. lo que preguntás — y por qué no puedo responder directamente

\### Límite técnico importante

La pregunta requiere **cruzar dos datasets** (precipitaciones + tasas) para encontrar un umbral: graficar mm mensuales contra tasa de crecimiento del mismo período en el mismo campo. **Las tools disponibles no soportan ese join**, así que solo puedo mostrarte las dos series por separado y razonar sobre ellas.

\---

\### Lo que dicen los datos por separado

**Serie de tasa de crecimiento (Lote 14agropiro, Mis Hijos):**
La variación es enorme: de ~5–10 kg MS/ha/día en invierno (jun–ago) a picos de **48–52 kg MS/ha/día** en noviembre–diciembre. El patrón es fuertemente estacional y se repite en 2023, 2024 y 2025.

**Lluvia por mes (Mis Hijos, promedio por péntada):**
La variación mensual es llamativamente pequeña: **10,4 mm/péntada en junio** (mínimo) hasta **16 mm/péntada en enero** (máximo). Expresado en mm/mes estimados ×6 péntadas, eso equivale a ~63 mm en invierno y ~96 mm en verano — un rango de apenas **±20%** respecto a la media anual.

\---

\### El problema de fondo: lluvia no explica el salto

| | Invierno (jun–ago) | Primavera (oct–nov) |
|---|---|---|
| Lluvia estimada/mes | ~63–64 mm | ~84–90 mm |
| Tasa de crecimiento | 5–10 kg MS/ha/día | 25–50 kg MS/ha/día |

El salto en tasa es de **5–8×**, mientras que la lluvia solo sube un ~40%. Para *agropiro* (gramínea de estación fría), **la temperatura es el principal disparador del crecimiento**, no la lluvia: el lote arranca fuerte cuando las temperaturas mínimas suben en primavera y frena en verano por calor. Los datos de temperatura **no existen en el dataset**, así que no puedo cuantificar ese efecto.

\---

\### Lo que sí podés hacer

Para identificar un umbral pluvial real necesitarías:
1. Agregar ambas series **por mes-año** (mm totales del mes vs. tasa media del mismo mes)
2. Un scatter plot mm × tasa con una línea de tendencia o un análisis de punto de quiebre

Eso excede las tools actuales. Lo que sí puedo darte es una **comparación por año** de lluvia acumulada vs. tasa promedio para identificar años secos con caída de tasa — ¿querés que lo arme así?

**Llamada del agente:**

```json
{
  "name": "line_chart",
  "input": {
    "x": "Fecha",
    "y": "Kg MS ha/día",
    "agg": "mean",
    "dataset": "tasas",
    "filters": [
      {
        "col": "Campo",
        "vals": "Mis Hijos"
      },
      {
        "col": "Lote",
        "vals": "14agropiro"
      }
    ]
  }
}
```

### P19 — Comparame la producción del Lote 20b en este verano contra el verano del año pasado en Mis Hijos.

![P19](_graficos/P19.png)

\## Lote 20b – Mis Hijos | Verano 2024/2025 vs. 2025/2026

El gráfico compara la tasa media (kg MS/ha/día) mes a mes entre los dos últimos veranos.

**⚠️ Limitación de la comparación por Anio:** el verano cruza el año calendario — diciembre pertenece a un Anio distinto que enero-febrero de la misma temporada. Por eso **diciembre 2025** aparece bajo *Anio=2025* (no bajo 2026), mientras que **enero y febrero 2026** aparecen bajo *Anio=2026*. Diciembre 2024 quedaría bajo *Anio=2024* y no fue capturado en los resultados. La comparación limpia mes-a-mes es solo para **enero y febrero**:

| Mes | Verano 2024/25 (Anio=2025) | Verano 2025/26 (Anio=2026) |
|---|---|---|
| Diciembre | 27,33 (n=5) ← **Dic 2025, no Dic 2024** | sin datos |
| Enero | 13,22 (n=5) | 17,21 (n=4) → **+30%** |
| Febrero | 16,51 (n=3) | 13,13 (n=10) → **−21%** |

**Insight principal:** donde la comparación es directa (enero y febrero), el lote arrancó el verano 2025/26 con un enero mejor (+4 kg/ha/día), pero cayó en febrero por debajo del año anterior. El diciembre con 27,33 kg/ha/día que aparece bajo *Anio=2025* corresponde en realidad a **diciembre 2025** (inicio del verano actual), no al verano pasado — es un dato positivo para la temporada corriente, pero sin el diciembre 2024 no podemos hacer esa comparación completa. Si necesitás afinar la comparación de diciembre en particular, puedo hacer dos consultas separadas con rangos de fecha exactos por temporada.

**Llamada del agente:**

```json
{
  "name": "bar_chart",
  "input": {
    "x": "Mes",
    "y": "Kg MS ha/día",
    "agg": "mean",
    "group_by": "Anio",
    "filters": [
      {
        "col": "Campo",
        "vals": "Mis Hijos"
      },
      {
        "col": "Lote",
        "vals": "20b"
      },
      {
        "col": "Estacion",
        "vals": "Verano"
      }
    ],
    "date_from": "2024-12-01",
    "date_to": "2026-02-28"
  }
}
```

### P20 — ¿Qué campo respondió mejor a la salida del invierno en los años fríos?

_sin gráfico (no_tool)_

La pregunta tiene dos partes que puedo responder de distinta manera:

**✅ "Salida del invierno"** → la traduzco al rango 01-ago al 30-sep de cada año: eso sí puedo graficarlo.

**❌ "Años fríos"** → **no hay datos de temperatura en ningún dataset** (ni mínima, ni máxima, ni índice de frío). No puedo identificar cuáles años fueron fríos, ni usar un proxy sin que sea engañoso.

\---

\### ¿Qué te puedo ofrecer en cambio?

**Opción A — Comparar todos los años en la salida del invierno**
Bar chart con `x=Campo`, `group_by=Anio`, `date_from=08-01` a `date_to=09-30` de cada año, para que veas qué campos crecieron más en ese período en cada campaña. Vos sabés cuáles años considerás "fríos" y podés leer los datos correspondientes.

**Opción B — Usar lluvia como indicador de años secos/húmedos (no de frío)**
Puedo mostrarte la lluvia acumulada en ago–sep por año (dataset `precipitaciones`), pero eso no es equivalente a "años fríos": seco ≠ frío.

**Opción C — Que me indiques qué años considerás "fríos"**
Si me decís "los años fríos son 2020, 2022 y 2024" (por ejemplo, según tu propia información climática), puedo filtrar exactamente esos años y comparar el desempeño de cada campo en la salida del invierno.

¿Cuál de las tres opciones preferís, o combinamos A con C si ya tenés los años en mente?

## Toma de Decisiones de Manejo y Fertilización

### P21 — Si cierro el Lote 8a durante 20 días desde hoy, ¿cuántas raciones estimadas voy a acumular según el histórico de este mes en Mis Hijos?

![P21](_graficos/P21.png)

\## Lote 8a – Mis Hijos: raciones acumuladas en 20 días de descanso

\### Aclaración temporal importante
"Este mes" se resolvió contra **agosto 2026** (2026-08-01 → 2026-08-21), que es el último mes con datos en el dataset `tasas`. No hay datos cargados para noviembre 2026 (fecha real del sistema), por lo que el histórico usado corresponde a **agosto parcial** — tomate la tasa como representativa de esa época del año, no del momento actual.

\---

\### Cálculo de raciones acumuladas

| Parámetro | Valor |
|---|---|
| Tasa media (agosto) | **18,99 kg MS/ha/día** |
| Superficie del lote | **25,27 ha** |
| Producción diaria total | **≈ 480 kg MS/día** |
| Días de descanso | **20 días** |
| **MS acumulada total** | **≈ 9.600 kg MS** |
| Ración por EV/día | 8 kg MS |
| **Raciones acumuladas** | **≈ 1.200 raciones (EV-día)** |

> **1.200 EV-día** equivale, por ejemplo, a ingresar 60 vacas de cría y que cada una tenga forraje disponible para 20 días, o 120 vacas con 10 días de pastoreo.

\---

\### Salvedades
- **Estimación de capacidad potencial máxima**: no descuenta pérdidas por pisoteo, rechazo ni calidad nutritiva de la pastura — en la práctica el forraje aprovechable es menor.
- La tasa de agosto es un **histórico parcial** (solo hasta el 21/08/2026): si hay pocos registros de ese mes, la media puede no ser representativa.
- El cálculo asume tasa constante durante los 20 días; en la realidad puede variar según el estado de la pastura y las condiciones climáticas del período de descanso.

**Llamada del agente:**

```json
{
  "name": "soporte_animal",
  "input": {
    "filters": [
      {
        "col": "Campo",
        "vals": "Mis Hijos"
      },
      {
        "col": "Lote",
        "vals": "8a"
      }
    ],
    "date_from": "2026-08-01",
    "date_to": "2026-08-21",
    "group_by": "Lote"
  }
}
```

### P22 — ¿Cuál es el recurso forrajero de Los Amigos que más rápido recupera la tasa de crecimiento después de una lluvia?

_sin gráfico (no_tool)_

Esa pregunta requiere cruzar dos datasets distintos: detectar eventos de lluvia en `precipitaciones` y medir cuánto tarda cada recurso en recuperar su tasa de crecimiento en `tasas` después de esos eventos. **Las tools disponibles no soportan ese cruce**: operan sobre un único dataset por llamada y no pueden calcular "tiempo de respuesta post-lluvia" entre los dos.

\---

**Lo que sí puedo hacer por separado:**

1. **Evolución temporal de la tasa de crecimiento por recurso en Los Amigos** (`tasas`, `line_chart`, `x=Fecha`, `y=Kg MS ha/día`, `group_by=Recurso`, `filter_col=Campo`, `filter_val=Los Amigos`): te muestra cómo fluctúa cada recurso a lo largo del tiempo — podés observar visualmente los valles y recuperaciones.

2. **Lluvia acumulada por péntada en Los Amigos** (`precipitaciones`, `line_chart`, `x=Fecha`, `y=Precipitación mm`, `agg=sum`, `filter_col=Campo`, `filter_val=Los Amigos`): te muestra cuándo ocurrieron los eventos de lluvia.

Con ambos gráficos en paralelo, **vos podés identificar visualmente** qué recurso muestra un pico de crecimiento más rápido y pronunciado luego de cada evento de precipitación.

¿Querés que genere esos dos gráficos? También podés acotar el período (ej: un año o una estación puntual) para que la comparación sea más legible.

### P23 — ¿Qué pradera me conviene destinar a reserva (fardo/silaje) según las tasas de crecimiento de esta primavera?

![P23](_graficos/P23.png)

\## 🌿 Tasas de crecimiento – Primavera 2025 (por recurso)

> **Período efectivo:** 01/09/2025 – 30/11/2025 (Primavera 2025, la última completa disponible; la del dataset termina en 2026-08-21, por lo que la primavera 2026 aún no tiene datos). El filtro aplicado fue `Estacion = Primavera` + rango de fecha. El promedio general del subconjunto fue **45,2 kg MS ha/día**.

\---

\### 🎯 Recomendación de destino a reserva

| Recurso | kg MS ha/día | n | Recomendación |
|---|---|---|---|
| **Verdeo de maíz** | **83,3** | 293 | 🌽 Destino natural a **silaje** – tasa excepcional |
| **Pastura consociada** | **48,0** | 1.584 | ✂️ Primera candidata a **fardo o silaje de pradera** |
| **Pastura de agropiro y festuca** | **45,9** | 273 | ✂️ Buena candidata a **fardo** |
| Pastura de festuca | 44,4 | 587 | ✂️ Aceptable para fardo |
| Pastura base alfalfa | 43,0 | 218 | ⚠️ Exige manejo cuidadoso (punto óptimo de corte) |
| Promoción de raigrás | 40,2 | 1.518 | 🐄 Mejor aprovechamiento en pastoreo directo |

\---

\### 📌 Lectura del gráfico e insights

1. **Verdeo de maíz** sobresale ampliamente (83 kg MS ha/día, casi el doble del promedio), pero su destino ya suele ser el silaje de maíz: no es una "decisión nueva", sino confirmar el manejo habitual.

2. **Pastura consociada** es la **candidata más sólida a reserva entre las perennes**: es la de mayor tasa entre las pasturas implantadas, con buen respaldo muestral (n ≈ 1.584). En primavera tiende a crecer por encima de la carga del rodeo, generando excedente cortable sin comprometer la persistencia.

3. **Pastura de agropiro y festuca** y **festuca pura** también superan o rozan el promedio y toleran bien el corte para fardo — útil cuando la consociada ya fue diferida.

4. **Pastura base alfalfa** queda ligeramente por debajo del promedio (43 vs. 45 kg/ha/día): si se destina a fardo, el momento de corte es crítico (10% floración) para preservar calidad; una demora lo degrada rápidamente.

\---

\### ⚠️ Salvedades importantes

- **Estos son promedios entre todos los campos y lotes**: el rendimiento individual de tu lote puede diferir. Antes de decidir, conviene ver la tasa de cada lote específico (podés pedirme ese desglose por campo o lote).
- **Esta estimación no descuenta pisoteo, rechazo ni pérdidas de fardado/ensilado**: la decisión final requiere conocer la carga actual, el remanente disponible y el historial de cada potrero.
- El **silo de maíz** y el **verdeo de verano** no tienen datos en primavera (esperado: son cultivos de otra estación).

¿Querés que lo desagregue por **campo** o por **lote** específico para alguno de estos recursos?

**Llamada del agente:**

```json
{
  "name": "bar_chart",
  "input": {
    "x": "Recurso",
    "y": "Kg MS ha/día",
    "agg": "mean",
    "order": "desc",
    "reference_line": "mean",
    "filter_col": "Estacion",
    "filter_val": "Primavera",
    "date_from": "2025-09-01",
    "date_to": "2025-11-30",
    "dataset": "tasas"
  }
}
```

### P24 — ¿Qué lotes de campo natural están creciendo por debajo del promedio del campo Las gaviotas y necesitan descanso?

![P24](_graficos/P24.png)

\## Campo natural – Las Gaviotas: lotes por debajo del promedio

El promedio del campo natural en Las Gaviotas es **17,27 kg MS ha/día**. Los **5 lotes por debajo** de ese umbral son:

| Lote | Tasa media (kg MS ha/día) | Diferencia vs. promedio |
|---|---|---|
| **8pajosoB** | 14,15 | −3,12 |
| **8pajosoA** | 14,61 | −2,66 |
| **9paja** | 14,90 | −2,37 |
| **8pajosoC** | 15,72 | −1,55 |
| **Triangulo** | 16,37 | −0,90 |

Los tres primeros (8pajosoB, 8pajosoA y 9paja) son los más rezagados, con tasas ~14–15 kg MS ha/día, casi 3 puntos por debajo del campo.

\### ⚠️ Salvedad sobre el respaldo de los datos
En todos los lotes, `n_no_nulo` es notablemente menor que `n` (alrededor del 65–70% de los registros tienen valor cargado). Esto significa que los promedios se apoyan en unos 90–97 registros efectivos sobre ~135 totales —no en todos los períodos relevados—, lo cual puede sesgar el promedio si las fechas sin dato coinciden con épocas de baja o alta tasa.

\### ⚠️ Sobre el diagnóstico de "descanso"
La tasa de crecimiento baja es una **señal de alerta**, pero la decisión de descansar un lote requiere información de manejo que el dataset no contiene: carga actual, remanente, historial de pastoreo, estación y estado de la pastura. Te recomiendo complementar este análisis con esos datos antes de tomar una decisión de manejo. ¿Querés ver la evolución temporal de alguno de estos lotes para identificar si la baja es estructural o puntual?

**Llamada del agente:**

```json
{
  "name": "bar_chart",
  "input": {
    "x": "Lote",
    "y": "Kg MS ha/día",
    "agg": "mean",
    "reference_line": "mean",
    "filters": [
      {
        "col": "Campo",
        "vals": "Las Gaviotas"
      },
      {
        "col": "Recurso",
        "vals": "Campo natural"
      }
    ],
    "dataset": "tasas"
  }
}
```

## Comparaciones Cruzadas Avanzadas (Lote vs. Recurso vs. Campo)

### P25 — ¿El lote de ryegrass del Campo Gabi está rindiendo más que el de ryegrass del Campo La Paz?

_sin gráfico (no_tool)_

El término **"ryegrass"** (raigrás) matchea tres valores distintos en la columna `Recurso` del dataset:

1. **Verdeo de raigras** — un verdeo anual sembrado específicamente de raigrás.
2. **Promocion de raigras** — manejo para promover el raigrás en un recurso existente.
3. **Promocion intensiva de raigras** — ídem, con mayor intensidad de manejo.

¿A cuál te referís? Las opciones son:

- **Solo "Verdeo de raigras"** (el lote sembrado).
- **Solo las promociones** ("Promocion de raigras" + "Promocion intensiva de raigras").
- **Los tres tipos juntos** (todo lo que involucra raigrás).

Aclarándolo puedo armar la comparación entre Campo Gabi y Campo La Paz sin mezclar recursos distintos. 🌾

### P26 — ¿Qué campo tiene la brecha más grande entre sus lotes de mejor y peor producción hoy para campos naturales?

![P26](_graficos/P26.png)

\## Campo con mayor brecha entre lotes de campo natural — 2026-08-21

> **"Hoy"** se resolvió contra la última fecha con datos en `tasas`: **2026-08-21**.

\### 🏆 El Progreso tiene la brecha más grande: **15.1 Kg MS ha/día**

| Lote | Tasa (Kg MS ha/día) |
|---|---|
| **2 Bajo S** *(mejor)* | **22.52** |
| 27 bajo S | 19.37 |
| 27 bajo N | 18.09 |
| 7 bajo | 16.80 |
| 15 p cautivo | 16.46 |
| … | … |
| 3 Bajo S | 7.877 |
| **15 p B** *(peor)* | **7.391** |

\### Top 5 campos por amplitud de brecha interna

| Campo | Lote mejor | Lote peor | Brecha |
|---|---|---|---|
| **El Progreso** | 2 Bajo S (22.52) | 15 p B (7.39) | **15.1** |
| Carro Quemado | 22 (21.99) | DL4 (8.56) | 13.4 |
| San Felipe | LOTE 2-SB (17.20) | CALLEJON-SB (5.01) | 12.2 |
| La Familia | 3B (26.06) | 8B (14.47) | 11.6 |
| La Loma | 4b (27.62) | 1E (17.01) | 10.6 |

\### Interpretación

**El Progreso** muestra la mayor heterogeneidad interna en campo natural ese día: el lote "2 Bajo S" triplica prácticamente al "15 p B" (22.5 vs. 7.4 kg MS/ha/día). Esta brecha de 15 kg puede reflejar diferencias en posición topográfica (bajos productivos vs. lomas más restrictivas), historial de pastoreo u otras condiciones de suelo. Vale aclarar que cada valor corresponde a **n=1** (una sola medición por lote en esa fecha), por lo que el ranking es indicativo y no promedia múltiples observaciones.

**Llamada del agente:**

```json
{
  "name": "bar_chart",
  "input": {
    "x": "Lote",
    "y": "Kg MS ha/día",
    "agg": "mean",
    "group_by": "Campo",
    "filters": [
      {
        "col": "Recurso",
        "vals": "Campo natural"
      }
    ],
    "date_from": "2026-08-21",
    "date_to": "2026-08-21",
    "dataset": "tasas"
  }
}
```

### P27 — Comparame la tasa de crecimiento promedio histórica de los verdeos de 'Banchero' contra las pasturas de 'Casco'.

![P27](_graficos/P27.png)

\## Verdeos de Banchero vs. Pasturas de Casco — Tasa promedio histórica

El gráfico compara los recursos disponibles en cada campo (verdeos en Banchero, pasturas implantadas en Casco), con los siguientes hallazgos principales:

**Verdeos de Banchero:**
- **Verdeo de triticale:** 23,9 kg MS/ha/día (n=296, respaldo razonable)
- **Verdeo de invierno:** 8,0 kg MS/ha/día — pero con solo 25 registros (12 no nulos), es un promedio de muy baja confianza

**Pasturas de Casco:**
- **Pastura consociada:** 26,3 kg MS/ha/día — el dato más sólido del análisis con n=5.834 (4.901 no nulos)
- **Pastura de agropiro:** 20,0 kg MS/ha/día (n=38, n_no_nulo=33)

📌 **Insight principal:** Las pasturas de Casco, especialmente la consociada (26,3 kg MS/ha/día), superan históricamente a los verdeos de Banchero, aunque el Verdeo de triticale es bastante competitivo (23,9 kg MS/ha/día). El contraste más marcado es con el Verdeo de invierno de Banchero (8,0 kg MS/ha/día), aunque ese promedio tiene muy bajo soporte muestral.

⚠️ **Nota sobre nulos:** En Banchero, aproximadamente la mitad de los registros de tasas no tienen valor cargado (ej. Pastura base alfalfa: 347 registros, solo 188 con dato), lo que puede afectar la representatividad de los promedios.

**Llamada del agente:**

```json
{
  "name": "bar_chart",
  "input": {
    "x": "Recurso",
    "y": "Kg MS ha/día",
    "agg": "mean",
    "group_by": "Campo",
    "filters": [
      {
        "col": "Campo",
        "vals": [
          "Banchero",
          "Casco"
        ]
      },
      {
        "col": "Recurso",
        "vals": [
          "Verdeo de invierno",
          "Verdeo de triticale",
          "Pastura base alfalfa",
          "Pastura consociada",
          "Pastura de agropiro"
        ]
      }
    ],
    "dataset": "tasas"
  }
}
```

### P28 — ¿Qué recurso forrajero me dio la producción más estable entre años a lo largo de los últimos 7 años en todos los campos?

![P28](_graficos/P28.png)

\## Recurso más estable entre años: **Campo natural**

Analizando los datos del gráfico para los recursos con presencia en todo el período 2019–2026:

\### Recursos comparables (con datos en ≥ 6 años)

| Recurso | Rango 2020–2025 | Media aprox. | CV estimado |
|---|---|---|---|
| **Campo natural** | 14,5 – 22,0 | 16,8 | **~16%** ✅ |
| **Pastura base alfalfa** | 17,9 – 27,8 | 21,2 | **~17%** |
| Pastura de festuca | 21,0 – 32,6 | 25,5 | ~18% |
| Promoción de raigrás | 17,1 – 28,1 | 20,9 | ~19% |
| Pastura de agropiro y festuca | 16,1 – 29,7 | 20,9 | ~21% |
| Pastura consociada | 17,5 – 33,6 | — | muy variable (tendencia creciente) |

> Los **verdeos, silos y promoción intensiva** aparecen recién en 2024–2026: no pueden evaluarse para estabilidad a 7 años.

\---

\### Conclusión

🏆 **Campo natural** es el recurso más estable interanualmente, con un rango absoluto de ~8 kg MS/ha/día entre 2020 y 2025 y el coeficiente de variación más bajo (~16%). La **Pastura base alfalfa** es muy cercana (~17% CV) y ofrece mayor nivel productivo promedio a cambio de algo más de variabilidad.

\### ⚠️ Tres salvedades importantes

1. **2019 y 2026 son años parciales** — sus medias son bajas por cobertura incompleta (en especial 2026, cortado en agosto, sin primavera ni verano), lo que infla la variación aparente de todos los recursos.
2. **Tendencia upward en 2024–2025** visible en *todos* los recursos: puede reflejar más campos incorporados al monitoreo (más lotes, mayor cobertura) más que un salto real de productividad. Conviene no atribuirle una causa agronómica sin más datos.
3. La **estabilidad inter-anual** medida aquí mezcla estaciones con distinta cobertura por año — si querés una comparación más limpia, te recomiendo comparar por `Estacion` dentro de cada año para aislar el efecto estacional.

**Llamada del agente:**

```json
{
  "name": "line_chart",
  "input": {
    "x": "Anio",
    "y": "Kg MS ha/día",
    "agg": "mean",
    "group_by": "Recurso",
    "date_from": "2019-08-21",
    "date_to": "2026-08-21",
    "dataset": "tasas"
  }
}
```

## Cálculo de Raciones y Dinámica de Carga

### P29 — ¿Cuántos kilos de materia seca por hectárea por día estoy produciendo en promedio en todo el establecimiento Casco?

![P29](_graficos/P29.png)

\## Campo Casco — Tasa de crecimiento promedio por lote

El establecimiento **Casco** produce en promedio **24,15 kg MS/ha/día** considerando todos sus lotes y el período completo con datos.

Los lotes más productivos son **LV 1N** (35,32 kg/ha/día), **DR 6A** (33,34 kg/ha/día) y **LM 26** (33,20 kg/ha/día), aunque conviene tomar estos valores con precaución ya que tienen relativamente pocos registros (n=41 los tres), lo que los hace menos representativos que lotes con mayor cobertura temporal.

En el otro extremo, los lotes de menor tasa media son **DR 5B** (17,23), **LV 6** (17,29) y **CV 5S** (16,30 kg/ha/día), estos sí con respaldo más sólido de registros (n ≈ 575 los dos primeros).

> ⚠️ **Salvedad temporal:** el promedio mezcla todos los años y estaciones disponibles (2019–2026). La cobertura varía lote a lote (algunos tienen ~575 registros, otros apenas ~39), por lo que diferencias entre lotes pueden reflejar en parte distintos períodos o estaciones con más mediciones, no solo diferencias reales de productividad. Si querés afinar, podemos filtrar por estación o año específico.

**Llamada del agente:**

```json
{
  "name": "bar_chart",
  "input": {
    "x": "Lote",
    "y": "Kg MS ha/día",
    "agg": "mean",
    "filter_col": "Campo",
    "filter_val": "Casco",
    "reference_line": "mean",
    "dataset": "tasas"
  }
}
```

### P30 — Comparame las raciones acumuladas por hectárea durante los últimos 25 días entre el Lote 6 A y 16 A (festuca) de El Progreso.

![P30](_graficos/P30.png)

\## Comparación Lote 6 A vs. 16 A — El Progreso (28/07 al 21/08/2026, 25 días)

> ⚠️ **Aviso sobre el recurso:** Al intentar filtrar por "Pastura de festuca" en El Progreso, el sistema confirmó que ese recurso **no existe en ese campo**: el único recurso registrado es **Pastura de agropiro**. Los resultados muestran esa pastura, no festuca.

\---

\### Raciones acumuladas por hectárea (tasa_media × 25 días)

| Lote | Tasa media (kg MS/ha/día) | Acumulado 25 días (kg MS/ha) | Superficie |
|------|--------------------------|------------------------------|------------|
| **6 A** | 27.41 | **685 kg MS/ha** | 17.5 ha |
| **16 A** | 22.64 | **566 kg MS/ha** | 44.3 ha |
| **Diferencia** | +4.77 | **+119 kg MS/ha (+21%)** | — |

\---

\### Interpretación

El **Lote 6 A** acumuló ~685 kg MS/ha en los últimos 25 días, superando al **Lote 16 A** (566 kg MS/ha) en aproximadamente **119 kg MS/ha, un 21% más**. Esto se traduce en una mayor capacidad potencial: 3.4 EV/ha en Lote 6 A vs. 2.8 EV/ha en Lote 16 A.

Sin embargo, el **Lote 16 A es 2.5 veces más grande** (44.3 ha vs. 17.5 ha), por lo que en términos de producción total aporta más MS absoluta al sistema (1.003 t MS/día vs. 480 kg MS/día para Lote 6 A).

> **Salvedades:** Son estimaciones de capacidad potencial máxima sobre Pastura de agropiro (no festuca); no descuentan pérdidas por pisoteo ni calidad nutritiva. El período incluye el final del invierno, estación de tasa típicamente baja.

**Llamada del agente:**

```json
{
  "name": "soporte_animal",
  "input": {
    "filters": [
      {
        "col": "Campo",
        "vals": "El Progreso"
      },
      {
        "col": "Lote",
        "vals": [
          "6 A",
          "16 A"
        ]
      }
    ],
    "date_from": "2026-07-28",
    "date_to": "2026-08-21",
    "group_by": "Lote"
  }
}
```

### P31 — Ranking de campos según la cantidad de kilos de pasto generados por milímetro de lluvia caído.

_sin gráfico (no_tool)_

La métrica que pedís —**kg MS producidos por mm de lluvia caído**— requiere dividir un agregado del dataset `tasas` (producción de MS por campo) por uno de `precipitaciones` (mm totales por campo). Ese cruce entre dos datasets no lo puede ejecutar ninguna de las tools disponibles en un solo paso: cada tool opera sobre un único dataset a la vez, y no existe una tool de join o cociente entre datasets.

**Lo que sí puedo hacer en dos pasos separados:**

1. **Producción total de MS por campo** → usando `soporte_animal` con `group_by='Campo'` (trae `ms_disponible` por campo).
2. **Lluvia acumulada total por campo** → usando `bar_chart` sobre `precipitaciones` con `x='Campo'`, `y='Precipitación mm'`, `agg='sum'`.

Con esos dos resultados numéricos a la vista, **vos podés calcular el cociente manualmente** (MS / mm) para armar el ranking.

> ⚠️ **Salvedad de período**: `tasas` arranca en 2019-01-05 y `precipitaciones` en 2018-01-01. Para que la división tenga sentido, habría que usar el mismo rango en ambas consultas (por ejemplo, 2019-01-05 → 2026-08-21). Si no se alinean los períodos, el cociente no sería comparable.

¿Querés que arranque con esos dos gráficos (MS total y mm totales, mismo período superpuesto) para que tengas los números lado a lado? Si confirmás, los ejecuto en orden.

## Monitoreo y Comparativa de Tasa de Crecimiento

### P32 — ¿Cuál es la tasa de crecimiento promedio de El Puesto este mes?

![P32](_graficos/P32.png)

\## Tasa de crecimiento promedio — Campo **El Puesto** | Agosto 2026 (1 al 21)

> **Período efectivo:** 2026-08-01 → 2026-08-21, que corresponde a agosto 2026 parcial (la última fecha con datos en `tasas` es el 21/08/2026; 2026 es un año con cobertura parcial).

\---

**Promedio general del campo: 27,67 kg MS/ha/día**, con una variabilidad importante entre lotes.

Los **lotes más productivos** en este período son **11b (56,6)**, **1a (55,8)** y **5a (54,1)** — más del doble del promedio del campo. En el extremo opuesto, **2a (5,2)**, **8a (5,9)** y **5e (7,2)** están muy por debajo. Los lotes **11a y 14a** no tienen datos en este período, y **14b y 15a** reportan 0 kg MS/ha/día.

**Salvedad sobre el respaldo muestral:** la mayoría de los lotes tiene n=5 registros pero solo n_no_nulo=2, lo que significa que 3 de cada 5 observaciones del período no tienen valor cargado. Los promedios se calculan sobre esos 2 registros con dato, por lo que deben tomarse con cautela — un solo dato atípico puede sesgar el promedio del lote.

**Llamada del agente:**

```json
{
  "name": "bar_chart",
  "input": {
    "x": "Lote",
    "y": "Kg MS ha/día",
    "agg": "mean",
    "filter_col": "Campo",
    "filter_val": "El Puesto",
    "date_from": "2026-08-01",
    "date_to": "2026-08-21",
    "dataset": "tasas",
    "reference_line": "mean"
  }
}
```

### P33 — ¿Cómo viene la tasa de crecimiento de la alfalfa este mes en comparación con el promedio histórico?

![P33](_graficos/P33.png)

\## Tasa de crecimiento de Pastura base alfalfa — Agosto por año

**"Este mes"** se resuelve contra la última fecha del dataset (`2026-08-21`), por lo que "este mes" = **agosto 2026**. El promedio histórico corresponde a todos los agostos registrados (2019–2026).

\---

\### Lectura del gráfico

**Agosto 2026 está por encima del promedio histórico**: registra **15,47 kg MS/ha/día** contra un promedio histórico de agosto de **13,02 kg MS/ha/día**, lo que representa un rendimiento aproximadamente **19% superior** a la media. No obstante, queda lejos del pico de agosto 2025 (20,22 kg MS/ha/día), que fue el mejor agosto de la serie.

Los augustos más flojos fueron **2021 (8,53)** y **2022 (9,27)**, ambos claramente por debajo del promedio; en contraste, **2020, 2025 y 2026** son los únicos años que superan la línea de referencia.

\---

\### Salvedades importantes

| Año | n total | n con valor | Observación |
|-----|---------|-------------|-------------|
| 2019 | 6 | 3 | Muy pocos registros, poco representativo |
| 2026 | 105 | 49 | La cobertura de lotes creció, pero solo la mitad tiene valor cargado |
| 2025 | 81 | 49 | Ídem |

- En **2026**, 56 de los 105 registros no tienen valor cargado (`n_no_nulo=49`): el promedio se calcula sobre los 49 con dato, no sobre todos los lotes.
- Comparar medias anuales de agosto puede mezclar lotes distintos de un año a otro (la cobertura fue creciendo: de 6 registros en 2019 a 105 en 2026), así que el aumento observado podría reflejar parcialmente que se sumaron campos con mejor desempeño, no solo una mejora climática general.

En resumen: **la alfalfa en agosto 2026 viene bien por encima del promedio histórico**, aunque hay que tomar ese dato con cautela dado que casi la mitad de los registros de este año no tienen valor cargado todavía.

**Llamada del agente:**

```json
{
  "name": "bar_chart",
  "input": {
    "x": "Anio",
    "y": "Kg MS ha/día",
    "agg": "mean",
    "reference_line": "mean",
    "filters": [
      {
        "col": "Recurso",
        "vals": "Pastura base alfalfa"
      },
      {
        "col": "Mes",
        "vals": "Agosto"
      }
    ],
    "dataset": "tasas"
  }
}
```

### P34 — ¿Qué lote es el que está creciendo más rápido esta semana en Ronald?

![P34](_graficos/P34.png)

\## Ronald — Lotes con mayor tasa de crecimiento (semana del 15–21 ago 2026)

El **lote 16 Medio** lidera con **60,15 kg MS/ha/día**, seguido por **5 A** (52,78) y **5/Maruja** (39,12). El promedio del campo para esta semana es de **23,96 kg MS/ha/día**, y 24 lotes se ubican por encima de ese umbral.

\---

\### ⚠️ Salvedad importante

Cada lote tiene **n=2 registros pero solo n_no_nulo=1** en el período: el promedio de cada lote se apoya en **una sola medición**, lo cual es normal dada la frecuencia de muestreo (~pentadal), pero implica que no hay dos puntos para promediar — el valor mostrado *es* esa única medición. Tomalos como una instantánea, no como un promedio robusto.

Además, el período "esta semana" se resolvió contra la **última fecha disponible del dataset (2026-08-21)**, por lo que el rango efectivo fue **2026-08-15 → 2026-08-21**. Los lotes con `sin datos` simplemente no tenían registro en ese intervalo.

**Llamada del agente:**

```json
{
  "name": "bar_chart",
  "input": {
    "x": "Lote",
    "y": "Kg MS ha/día",
    "agg": "mean",
    "filters": [
      {
        "col": "Campo",
        "vals": "Ronald"
      }
    ],
    "date_from": "2026-08-15",
    "date_to": "2026-08-21",
    "order": "desc",
    "reference_line": "mean",
    "dataset": "tasas"
  }
}
```

### P35 — ¿Qué lote es el que está creciendo más rápido esta semana en todos los campos del grupo?

![P35](_graficos/P35.png)

\## Lotes con mayor tasa de crecimiento — semana del 17 al 21 de agosto de 2026

> ⚠️ **"Esta semana"** se resolvió como el último período con datos disponibles: **17 al 21 de agosto de 2026** (fecha máxima del dataset). Los datos de esta semana son parciales ya que 2026 es una campaña incompleta.

\### 🏆 Top 10 lotes más activos

| Lote | Tasa (kg MS/ha/día) |
|------|---|
| **16 Medio** | **60.15** |
| DR 6A | 56.97 |
| 5C | 55.80 |
| 5 A | 52.78 |
| 3a1 | 49.04 |
| LV 1N | 48.10 |
| Dbajo | 45.87 |
| 1c | 44.34 |
| LT 10 B | 43.92 |
| LOT 24 A | 43.77 |

\### Lectura

El lote **"16 Medio"** es el que creció más rápido en el período, con **60 kg MS/ha/día**, seguido de cerca por **DR 6A** (57) y **5C** (56). Los 10 primeros están todos por encima de los 43 kg MS/ha/día, lo que sugiere una buena actividad generalizada para finales de agosto (salida del invierno).

**Importante:** cada lote tiene solo **n=1** medición en el período (excepto "1c" con n=2 pero solo 1 valor no nulo), por lo que estos valores son puntales únicos, no promedios de varios registros — no deben interpretarse como tendencia, sino como la última lectura disponible de esa semana.

¿Querés ver a qué campo pertenece alguno de estos lotes, o comparar con la semana anterior?

**Llamada del agente:**

```json
{
  "name": "bar_chart",
  "input": {
    "x": "Lote",
    "y": "Kg MS ha/día",
    "agg": "mean",
    "top_n": 10,
    "order": "desc",
    "date_from": "2026-08-17",
    "date_to": "2026-08-21",
    "dataset": "tasas"
  }
}
```

### P36 — ¿Cuál fue el mes de mayor producción de pasto en el lote 4 el año pasado en el Bajito?

![P36](_graficos/P36.png)

\## Lote 4 — El Bajito, 2025

**Octubre fue el mes de mayor tasa de crecimiento**, con un promedio de **48,75 kg MS/ha/día**, seguido de cerca por noviembre (40,78 kg MS/ha/día) y septiembre (28,47 kg MS/ha/día). Esto es típico del ciclo primaveral en la región: la curva de producción arranca a subir fuerte en septiembre y alcanza su pico en octubre.

El promedio anual del lote fue de **22,09 kg MS/ha/día**, y solo los cinco meses primavero-otoñales (septiembre a noviembre + marzo y mayo) quedaron por encima de esa línea.

⚠️ **Salvedad sobre mayo y julio**: aunque mayo aparece con 25,59 kg MS/ha/día, ese promedio se apoya en **solo 1 registro con valor cargado** (n_no_nulo=1 sobre 6 observaciones), lo que lo hace poco confiable. Lo mismo para julio (n_no_nulo=1). Los valores de octubre y noviembre, en cambio, tienen mayor respaldo muestral (n_no_nulo=5 y 6, respectivamente) y son los más representativos.

**Llamada del agente:**

```json
{
  "name": "bar_chart",
  "input": {
    "x": "Mes",
    "y": "Kg MS ha/día",
    "agg": "mean",
    "filters": [
      {
        "col": "Campo",
        "vals": "El Bajito"
      },
      {
        "col": "Lote",
        "vals": "4"
      },
      {
        "col": "Anio",
        "vals": "2025"
      }
    ],
    "reference_line": "mean",
    "dataset": "tasas"
  }
}
```

## Interacción con el Clima y Precipitaciones

### P37 — Con las lluvias de esta semana, ¿cuánto debería aumentar la tasa de crecimiento de los verdeos de Santa Fé?

_sin gráfico (no_tool)_

Esta pregunta tiene dos limitaciones que tengo que declarar antes de graficar nada:

1. **No puedo cruzar lluvia con tasa de crecimiento.** No existe ninguna tool que combine ambos datasets ni que calcule una relación funcional entre `Precipitación mm` y `Kg MS ha/día`. Atribuir cuánto *debería aumentar* la tasa a partir de las lluvias implicaría asumir una causalidad cuantificada que los datos no me permiten establecer.

2. **"Esta semana" no tiene datos cargados aún en ninguno de los dos datasets.** La última fecha con datos en `precipitaciones` es **2026-08-26** y en `tasas` es **2026-08-21**; hoy es 2026-11-03, así que hay más de dos meses sin cobertura en ambos datasets. No hay registros de lluvia ni de tasas de crecimiento para "esta semana" (semana del 27-oct al 3-nov de 2026).

\---

**Lo que sí puedo mostrarte (por separado):**

- 📊 **Lluvia reciente en Santa Fé**: acumulado por péntada hasta la última fecha disponible (2026-08-26), desde el dataset `precipitaciones`.
- 📊 **Tasa de crecimiento de los verdeos en Santa Fé**: evolución temporal hasta 2026-08-21, desde el dataset `tasas`. Los verdeos incluyen: Verdeo de invierno, Verdeo de avena, Verdeo de maíz, Verdeo de triticale, Verdeo de sorgo, Verdeo de raigrás y Verdeo de verano.

¿Querés que grafique uno o ambos de esos paneles para que puedas comparar visualmente el comportamiento histórico reciente?

### P38 — ¿Cómo afectó la sequía del año pasado a la producción de pasturas respecto al promedio histórico?

![P38](_graficos/P38.png)

\## Tasas de crecimiento por año vs. promedio histórico

Mirando los datos con la perspectiva de "el año pasado" = **2025** (hoy es noviembre de 2026), el panorama es el opuesto a una sequía:

📊 **Lo que muestra el gráfico:**

- El promedio histórico del dataset es **19,47 kg MS ha/día** (línea de referencia).
- **2025 fue el año de mayor tasa media registrada: 28,1 kg MS ha/día**, un 44% por encima del promedio — el punto más alto de toda la serie.
- Los años con menor rendimiento, y los únicos sistemáticamente por debajo del promedio, son **2019–2023** (entre 15,5 y 17,7 kg MS ha/día).

⚠️ **Salvedad importante sobre 2025:** ese año tiene **n = 39.441 registros**, más del doble que cualquier año anterior (~15.000–23.000). Esto sugiere que se incorporaron nuevos lotes o campos al sistema, lo que puede sesgar el promedio al alza independientemente del clima.

🌧️ **Sobre la sequía mencionada:** los datos de tasa de crecimiento no muestran una sequía en 2025. Si te referís a la **sequía 2022/2023** (ampliamente documentada en la región pampeana), esos años sí están por debajo del promedio, aunque no de manera dramática. Para confirmar una sequía en datos propios, lo correcto sería revisar el dataset de **precipitaciones** — ¿querés que grafiquemos los mm anuales por campo?

> *Nota: 2026 es año parcial en el dataset (hasta agosto); no es comparable con años completos.*

**Llamada del agente:**

```json
{
  "name": "bar_chart",
  "input": {
    "x": "Anio",
    "y": "Kg MS ha/día",
    "agg": "mean",
    "reference_line": "mean",
    "dataset": "tasas"
  }
}
```

### P39 — ¿Cuánto cayó la producción de pasto respecto al histórico en los meses con menos de 30 mm de lluvia?

![P39](_graficos/P39.png)

Hay una limitación importante a aclarar antes de interpretar: **las tools no pueden cruzar directamente ambos datasets**, por lo que el análisis de "meses con <30 mm de lluvia" y "producción en esos meses" se hace en paralelo, no en un único filtro combinado. Te muestro lo que revelan ambos gráficos juntos:

\---

\## 🌧️ Gráfico 1 — Lluvia por mes (precipitaciones, suma total histórica acumulada)

Los valores son sumas acumuladas de todos los campos y años, **no promedios mensuales por campo**. Para estimar el promedio por campo-mes, el total de junio (~8.670 mm) dividido entre ~32 campos × ~8,5 años ≈ **~32 mm/campo en junio** — el mes más seco. Con esa aproximación, **junio es el único mes que roza el umbral de 30 mm**; julio (~55 mm) y agosto (~41 mm) están por encima pero son claramente los más secos del año.

\---

\## 🌿 Gráfico 2 — Tasa de crecimiento por mes (tasas, media histórica)

| Mes | Tasa media (kg MS/ha/día) | vs. promedio anual (19,76) |
|---|---|---|
| **Junio** | 9,6 | **−51%** |
| **Julio** | 10,6 | **−46%** |
| **Agosto** | 12,2 | **−38%** |
| Septiembre | 15,9 | −20% |
| Mayo | 15,0 | −24% |

Los **tres meses más lluviosos del invierno son también los de menor producción**: junio, julio y agosto se ubican entre 38% y 51% por debajo del promedio anual.

\---

\## ⚠️ Salvedad clave: lluvia ≠ única causa

La baja producción invernal **no puede atribuirse solo a la lluvia** con estos datos. La temperatura (que no existe en ninguno de los dos datasets) tiene un rol determinante en el crecimiento de las pasturas en invierno. El patrón que observás —meses secos + producción baja— es consistente, pero la caída de producción en junio-agosto es típica del ciclo estacional (días cortos, bajas temperaturas) más allá de los milímetros caídos. Para disentreñar la influencia específica de la lluvia vs. la temperatura se necesitarían datos climáticos adicionales.

¿Querés ver esto desagregado por campo o por recurso (campo natural vs. pasturas implantadas)?

**Llamada del agente:**

```json
{
  "name": "bar_chart",
  "input": {
    "x": "Mes",
    "y": "Precipitación mm",
    "agg": "sum",
    "dataset": "precipitaciones",
    "reference_line": "mean"
  }
}
```

### P40 — Si el pronóstico da 50 mm para este mes, ¿qué crecimiento de pasto puedo esperar en las pasturas?

_sin gráfico (no_tool)_

Hay tres limitaciones importantes que debo declarar antes de ofrecer cualquier gráfico:

\---

\### 1. 📅 "Este mes" (noviembre 2026) no tiene datos cargados

La última fecha con datos es **2026-08-21** en `tasas` y **2026-08-26** en `precipitaciones`. Noviembre 2026 está fuera del rango disponible, así que no hay registros con los que comparar el pronóstico.

\---

\### 2. ❌ No existe tool de cruce entre los dos datasets

No puedo correlacionar directamente "X mm de lluvia → Y kg MS/ha/día" en una sola consulta. Los datasets `tasas` y `precipitaciones` son independientes: puedo graficarte uno y otro por separado, pero no establecer una función de predicción entre ellos.

\---

\### 3. 🌡️ La temperatura no existe en ningún dataset

El crecimiento de las pasturas en primavera depende **tanto de la lluvia como de la temperatura** (y de la radiación solar). Sin datos de temperatura, cualquier estimación basada solo en mm de lluvia estaría incompleta y sería potencialmente engañosa.

\---

\### ¿Qué sí puedo hacer?

Te puedo mostrar el **comportamiento histórico de las tasas de crecimiento de pasturas implantadas en noviembre** (primavera), como referencia del rango esperable para esta época del año, y por separado la **lluvia histórica de noviembre** para que veas si 50 mm está por encima o por debajo de lo típico. Eso no es una predicción, pero te da contexto.

¿Querés que arme esos dos gráficos? ¿Y te referís a algún campo o conjunto de campos en particular?
