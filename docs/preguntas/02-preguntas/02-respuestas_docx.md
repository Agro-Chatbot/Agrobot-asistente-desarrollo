# Respuestas — ronda 02

> Respuestas simuladas con `claude -p` (HANK-ADR-043): no son una corrida real contra la API.

## Comparación entre Lotes (Dentro del mismo campo)

### P01 — ¿Qué diferencia de tasa de crecimiento tengo hoy entre el Lote 4 y el Lote 8 de mi campo (Il Garda)?

![P01](_graficos/P01.png)

\## Tasa de crecimiento: Lote 4 vs. Lote 8 — Il Garda (21/08/2026)

> **"Hoy"** se resolvió como **2026-08-21**, la última fecha con datos cargados en el dataset (campaña 2026 parcial).

| Lote | Kg MS ha/día |
|------|-------------|
| Lote 4 | 16,08 |
| Lote 8 | **24,16** |

**El Lote 8 supera al Lote 4 en 8,08 kg MS/ha/día**, lo que representa un 50% más de tasa de crecimiento en esa fecha. Ambos valores corresponden a un único registro cada uno (n=1), por lo que no son promedios sino mediciones puntuales de ese día — no hay variabilidad que suavizar.

Vale mencionar que estamos en el período de **salida del invierno** (agosto), momento en que las tasas suelen ser aún moderadas antes del repunte primaveral, lo que es consistente con los valores observados.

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
    "date_to": "2026-08-21"
  }
}
```

### P02 — ¿Cuál es el lote con mayor crecimiento activo este mes con pastura base alfalfa para mandar el rodeo de ordeñe en Banchero?

![P02](_graficos/P02.png)

\## Lote con mayor crecimiento activo — Pastura base alfalfa | Banchero | Agosto 2026

> **Período analizado:** 01/08/2026 → 21/08/2026 (mes en curso, parcial — última fecha disponible en el dataset).

\---

\### 🏆 El lote con mayor crecimiento activo es **LOT 16/13**, con **35,1 kg MS/ha/día**

Está claramente destacado sobre el resto: más que **duplica el promedio** del grupo (13,67 kg MS/ha/día) y supera al segundo mejor (LOT 15 PAST, 13,38 kg MS/ha/día) por más de 21 kg MS/ha/día.

\### Ranking completo

| Lote | kg MS/ha/día | vs. promedio |
|---|---|---|
| **LOT 16/13** | **35,10** | ✅ +21,4 |
| LOT 15 PAST | 13,38 | ⬇️ -0,3 |
| LOT 9 | 13,17 | ⬇️ -0,5 |
| LOT 15 C | 13,09 | ⬇️ -0,6 |
| LOT 12 | 12,27 | ⬇️ -1,4 |
| LOT 15 B | 10,84 | ⬇️ -2,8 |
| LOT 23 A | 10,31 | ⬇️ -3,4 |
| LOT 7A PAST | 10,19 | ⬇️ -3,5 |
| LOT 23 CALLE | 9,20 | ⬇️ -4,5 |
| LOT 23 PAST 26 | 9,14 | ⬇️ -4,5 |

\---

\### ⚠️ Salvedad muestral importante

Cada lote tiene **n=5 registros pero solo 3 con valor cargado** (n_no_nulo=3) en el período. Esto implica que el promedio de cada lote se apoya en apenas 3 mediciones. Para LOT 16/13 en particular, su valor (35,1 kg MS/ha/día) es muy alto y con tan pocas mediciones podría estar influido por alguna lectura puntual elevada — te recomendaría verificar que esas 3 mediciones sean consistentes antes de tomar la decisión de pastoreo.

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
    "date_to": "2026-08-21"
  }
}
```

### P03 — Comparame la producción histórica del Lote 3c contra el Lote 4b durante la primavera en La Armonia.

![P03](_graficos/P03.png)

\## Producción primaveral: Lote 3c vs. Lote 4b — La Armonia

Ambos lotes muestran una **trayectoria muy similar a lo largo del período 2019–2025**: caen pronunciadamente en 2022 (3c: 10,2 kg MS/ha·día; 4b: 12,4 kg MS/ha·día, el piso histórico de la serie) y alcanzan su **pico en 2025** (3c: 39,7; 4b: 43,2). La divergencia más notoria ocurre en **2024**, donde el Lote 3c superó al 4b por ~6,5 kg MS/ha·día, mientras que en el resto de los años las diferencias son menores a 3 unidades.

En términos globales, **ninguno de los dos lotes domina consistentemente al otro**: compiten cabeza a cabeza y responden de forma muy parecida a los años "buenos" y "malos" de primavera.

\### ⚠️ Salvedad muestral
En todos los años, el `n_no_nulo` representa **solo el 60–80 % de los registros** del grupo (ej. 2025: n=20 pero n_no_nulo=14 en 3c y 12 en 4b), lo que indica que entre 30 y 40 % de las observaciones no tienen valor cargado para `Kg MS ha/día`. Los promedios son orientativos pero podrían ajustarse si esos registros faltantes fueran completados.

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
    ]
  }
}
```

### P04 — ¿Qué lote con campo natural respondió mejor a las últimas lluvias del mes en La Familia?

_sin gráfico (no_tool)_

El dataset **no contiene datos de precipitaciones** (lluvia, mm, ni temperatura): no existe esa columna ni de forma directa ni derivada, así que no es posible determinar cuándo llovió ni qué lote "respondió" a esas lluvias.

Tampoco es válido inferir las lluvias a partir de subas en la tasa de crecimiento: un aumento de `Kg MS ha/día` puede tener múltiples causas y el dataset no permite atribuirlo a un evento climático puntual.

\---

**Lo que sí puedo mostrarte con los datos disponibles:**

- 📊 **Tasa de crecimiento reciente de los lotes con Campo natural en La Familia**, por ejemplo en el último mes con datos (agosto 2026, hasta el 2026-08-21) o en la última estación.
- 📈 **Evolución temporal** de esos lotes para ver si hay un repunte reciente visible en la serie.
- 🏆 **Ranking de lotes** por tasa media de crecimiento en un período que vos elijas.

¿Querés que muestre alguna de estas opciones? Si me decís el período que te interesa (ej: "agosto 2026", "últimos 3 meses", "invierno 2026") lo grafico de inmediato.

### P05 — Decime cuáles son los 3 lotes con menor tasa de crecimiento en lo que va del mes para Barbados.

![P05](_graficos/P05.png)

\## 3 lotes con menor tasa de crecimiento — Barbados (agosto 2026, hasta el 21)

El período analizado es **1 al 21 de agosto de 2026** (último dato disponible), correspondiente a la salida del invierno. Los tres lotes con menor tasa media de crecimiento en el campo **Barbados** son:

| Ranking | Lote | Kg MS ha/día (prom.) |
|---------|------|----------------------|
| 🥇 menor | 5 | 5,73 |
| 2° | 3 | 13,09 |
| 3° | 2 | 14,23 |

**Insights principales:**

- El **Lote 5 es claramente el más rezagado**, con una tasa de apenas 5,7 kg MS/ha/día, menos de la mitad que los otros dos del podio — puede ser candidato prioritario para atención agronómica.
- Los tres lotes tienen **n=5 registros cada uno, pero solo 3 con valor cargado** (n_no_nulo=3): 2 de cada 5 mediciones están en blanco, lo que reduce la solidez de los promedios; interpretalos con cautela.
- Agosto 2026 es un **año/mes parcial** en el dataset (los datos llegan solo hasta el 21/08), por lo que los promedios podrían variar si se cargaran las mediciones del resto del mes.

**Llamada del agente:**

```json
{
  "name": "bar_chart",
  "input": {
    "x": "Lote",
    "y": "Kg MS ha/día",
    "agg": "mean",
    "filter_col": "Campo",
    "filter_val": "Barbados",
    "date_from": "2026-08-01",
    "date_to": "2026-08-21",
    "top_n": 3,
    "order": "asc"
  }
}
```

## Comparación entre Recursos Forrajeros (Mismo campo)

### P06 — ¿Qué rinde más en este momento: los verdeos de invierno o las pasturas consociadas en La Familia?

![P06](_graficos/P06.png)

\## Verdeos de invierno vs. Pasturas consociadas — La Familia (invierno 2026)

**"Este momento"** se resolvió como el período **01/06/2026 → 21/08/2026** (invierno 2026, campaña parcial), que es la última estación con datos en el dataset.

\---

\### Resultado

| Recurso | Tasa media (kg MS ha/día) | n registros | con valor |
|---|---|---|---|
| **Verdeo de invierno** | **38,09** | 34 | 16 |
| Pastura consociada | 22,20 | 153 | 75 |
| *Promedio conjunto* | *30,15* | — | — |

\---

\### Interpretación

En este invierno, los **verdeos de invierno en La Familia están rindiendo un 72% más** que las pasturas consociadas (38 vs. 22 kg MS ha/día), ubicándose claramente por encima del promedio conjunto de ambos recursos.

⚠️ **Salvedades importantes:**
- **Cobertura de datos baja en ambos:** solo el ~49% de los registros tienen valor cargado en pasturas consociadas (75/153) y el ~47% en verdeos de invierno (16/34). Los promedios se apoyan en la mitad de las observaciones, lo que introduce incertidumbre.
- **El verdeo tiene mucho menos respaldo muestral** (16 registros con valor vs. 75 de la pastura): el promedio de 38 kg MS ha/día es menos robusto que el de la consociada.
- Esta comparación es de **tasa de crecimiento potencial**, no descuenta pisoteo ni calidad nutritiva.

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
    "date_from": "2026-06-01",
    "date_to": "2026-08-21",
    "reference_line": "mean"
  }
}
```

### P07 — ¿Cómo viene la tasa de crecimiento de la alfalfa comparada con la festuca este mes?

![P07](_graficos/P07.png)

\## Tasa de crecimiento: Alfalfa vs. Festuca — Agosto 2026 (1–21 ago.)

El gráfico compara las tres pasturas relevantes para la consulta en lo que va de agosto de 2026 (período parcial, hasta el 21/8):

- **Pastura de festuca pura**: 25,5 kg MS/ha/día — la más alta de las tres
- **Pastura de agropiro y festuca**: 17,2 kg MS/ha/día
- **Pastura base alfalfa**: 15,5 kg MS/ha/día — la más baja

**Insight principal:** La festuca pura está creciendo a un ritmo notablemente superior (~65% más que la alfalfa) en este tramo de agosto, lo cual es esperable: la alfalfa suele mostrar sus tasas más bajas en invierno y recién despega con el calor de primavera, mientras que las festucas arrancan antes en la salida del invierno.

**⚠️ Salvedad importante:** En todos los grupos, aproximadamente la mitad de los registros no tienen valor cargado (`n_no_nulo` es ~50% del `n` total: 49/105 en alfalfa, 107/220 en festuca, 56/90 en agropiro+festuca). Los promedios están calculados solo sobre los registros con dato, así que conviene verificar si hay lotes con medición pendiente que puedan modificar estos números.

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
    "date_to": "2026-08-21"
  }
}
```

### P08 — Históricamente, ¿cuál recurso me da más raciones entre enero y marzo en Bunge?

![P08](_graficos/P08.png)

\## Raciones enero–marzo en **Bunge**: Promoción de raigrás gana en volumen total

En el período enero–marzo, el campo **Bunge** tiene registros de solo dos recursos:

| Recurso | Tasa media (kg MS/ha/día) | Superficie (ha) | **EV soportados** | EV/ha |
|---|---|---|---|---|
| Promoción de raigrás | 20.8 | 302 ha | **786 EV** | 2.60 |
| Campo natural | 24.1 | 183 ha | 549 EV | 3.01 |

**La Promoción de raigrás genera más raciones en total (786 EV vs. 549 EV)**, principalmente por su mayor superficie (302 ha vs. 183 ha), aunque tiene una tasa de crecimiento ligeramente inferior.

Si el criterio es **eficiencia por hectárea**, el Campo natural resulta más productivo (3.0 EV/ha vs. 2.6 EV/ha): produce más raciones por unidad de superficie.

> ⚠️ Estos valores son estimaciones de **capacidad potencial máxima** (ración de referencia: 8 kg MS/día por EV) y no descuentan pérdidas por pisoteo ni calidad nutritiva real de la pastura.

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

_sin gráfico (no_tool)_

No puedo responder esa pregunta tal como está planteada, y te explico por qué:

**"Año seco" no es determinable con este dataset.** El dataset no tiene columnas de lluvia, precipitación ni temperatura — ninguna variable climática. Eso significa que no tengo forma de identificar qué años fueron secos ni de inferirlo a partir de la tasa de crecimiento (una caída en la tasa puede deberse a sequía, pero también a cambios de manejo, edad de la pastura, estación del año, etc.).

\---

**Lo que sí puedo mostrarte con los datos disponibles:**

1. **Evolución anual de la tasa de crecimiento por recurso en Carro Quemado** — podés ver qué recursos tuvieron menor variabilidad interanual (más estables entre campañas).
2. **Comparación estacional por recurso en Carro Quemado** — qué recurso mantuvo mejor producción en invierno/otoño (las estaciones típicamente más restrictivas).
3. **Producción de MS total por recurso en Carro Quemado** — para ver cuál aportó más a lo largo de todo el período.

¿Cuál de estas alternativas te resulta más útil, o tenés alguna otra pregunta concreta sobre Carro Quemado?

### P10 — ¿Cuál es la brecha de crecimiento entre el campo natural y las pasturas implantadas hoy en Casco?

![P10](_graficos/P10.png)

\## Brecha de crecimiento en Casco — 2026-08-21

> **"Hoy"** se resuelve contra la última fecha con datos del dataset: **21 de agosto de 2026** (período parcial). Es un único día de medición, no un promedio estacional.

En Casco, el **campo natural** registró **22,9 kg MS ha/día**, mientras que las pasturas implantadas con presencia en esa fecha mostraron valores superiores: **Pastura consociada en 30,5 kg MS ha/día** y **Pastura de agropiro en 32,0 kg MS ha/día** — una brecha de **+7,6 y +9,1 kg MS ha/día** respectivamente (≈33–40% más que el campo natural).

Sin embargo, hay una salvedad importante: el dato de **Pastura de agropiro se apoya en un solo registro (n=1)**, por lo que no es estadísticamente robusto; el dato de Pastura consociada (n=21) es mucho más confiable. Además, de los 5 recursos que componen "pasturas implantadas", **solo 2 tienen registros en Casco** en esa fecha — Pastura de festuca, Pastura de agropiro y festuca, y Pastura base alfalfa no tienen datos en ese campo.

> **En síntesis:** la brecha más sólida es la de Pastura consociada vs. Campo natural: ~7,7 kg MS ha/día adicionales, en lo que es la salida del invierno (agosto).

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
    "date_to": "2026-08-21"
  }
}
```

## Comparación entre Campos (Misma empresa / administración)

### P11 — ¿Cuál de mis campos tiene hoy la mayor disponibilidad de raciones totales?

![P11](_graficos/P11.png)

\## 🏆 Mayor disponibilidad de raciones totales — 21 de agosto de 2026

> **"Hoy"** se resolvió como la **última fecha con datos del dataset: 2026-08-21**.

El campo con mayor disponibilidad de raciones totales es **Casco**, con **6.051 EV soportados** (48.405 kg MS/día sobre 1.546 ha), gracias a una tasa de crecimiento media de **31,3 kg MS/ha/día** — la más alta de toda la cartera ese día. Lo siguen **Ronald** (5.583 EV) y **Carro Quemado** (5.193 EV), que compensan tasas más moderadas con superficies considerablemente mayores.

\### Top 5 por raciones totales (EV soportados):

| Campo | Tasa (kg MS/ha/día) | Superficie (ha) | EV soportados |
|---|---|---|---|
| 🥇 **Casco** | 31,3 | 1.546 | **6.051** |
| 🥈 Ronald | 24,5 | 1.825 | 5.583 |
| 🥉 Carro Quemado | 20,9 | 1.986 | 5.193 |
| Miguelito | 16,4 | 2.020 | 4.133 |
| El Progreso | 18,2 | 850 | 1.936 |

⚠️ **Tres campos sin datos ese día:** El Caminante (4.189 ha), Santa Fé (1.450 ha) y El Puesto (1.244 ha) reportan tasa 0 — no hay medición cargada para esa fecha, por lo que quedaron excluidos del ranking efectivo.

> **Salvedad:** estos valores son una estimación de capacidad potencial máxima (ración de 8 kg MS/EV/día). No descuentan pérdidas por pisoteo ni calidad nutritiva.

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

\## Tasa de crecimiento promedio — Bunge vs. Don Julio | Agosto 2026 (1–21)

> **Período efectivo:** 1 al 21 de agosto de 2026 (mes parcial, última fecha disponible en el dataset).

| Campo | Kg MS ha/día | n registros | n con valor |
|---|---|---|---|
| **Bunge** | **15,9** | 50 | 40 (80%) |
| Don Julio | 14,93 | 90 | 18 (20%) |

**Bunge supera levemente a Don Julio** en la tasa de crecimiento promedio de agosto (15,9 vs 14,93 kg MS ha/día), una diferencia de ~1 kg MS ha/día.

Sin embargo, el dato más importante es la **cobertura de valores de Don Julio**: solo 18 de sus 90 registros tienen valor cargado (20%), lo que hace que su promedio sea muy poco representativo — hay que tomarlo con cautela. Bunge, en cambio, tiene un 80% de sus registros con valor, lo que da mayor confianza a su media.

> ⚠️ Si querés un resultado más robusto para Don Julio, valdría la pena revisar si faltan cargas de datos en ese campo para el período.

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
    "date_to": "2026-08-21"
  }
}
```

### P13 — ¿En cuál de los dos campos impactó más la falta de lluvias del último trimestre (La cabrera o La escondida?

_sin gráfico (no_tool)_

El dataset **no tiene datos de lluvia ni precipitación**, por lo que no es posible determinar qué campo fue más afectado por la falta de lluvias del último trimestre ni cuantificar ese impacto hídrico directamente.

Tampoco es válido usar la tasa de crecimiento como proxy de las lluvias: una caída en `Kg MS ha/día` puede responder a múltiples factores (estación del año, manejo, tipo de recurso) y atribuirla a sequía sería una inferencia sin respaldo en los datos.

\---

**Lo que sí puedo mostrarte** con las columnas disponibles:

1. **Evolución de la tasa de crecimiento** de La Cabrera y La Escondida en el último trimestre (aproximadamente mayo–agosto 2026), para ver si alguna de las dos tuvo caídas más marcadas en ese período — sin atribuirlas causalmente a la lluvia.

2. **Comparación estacional** de ambos campos (por `Estacion`) para ver cómo se compara el Invierno/Otoño 2026 contra años anteriores en cada campo.

3. **Producción de MS total** (vía `soporte_animal`) de ambos campos en el período para contrastar magnitudes.

¿Querés que avance con alguna de estas opciones?

### P14 — ¿Qué campo tiene el mejor promedio histórico de crecimiento de verdeos para el mes de octubre?

![P14](_graficos/P14.png)

\## Crecimiento promedio de verdeos en octubre — por campo

**El Progreso lidera con 81,58 kg MS/ha/día**, seguido por Ronald con 69,36 kg MS/ha/día — ambos son los únicos campos por encima del promedio general de 54,28 kg MS/ha/día. El resto de los campos se ubica entre 36 y 51 kg MS/ha/día.

Algunas salvedades a tener en cuenta:

- **El Progreso** tiene el mayor respaldo muestral (n=51 registros en octubre), aunque solo 26 tienen valor cargado — el otro 50% no tiene medición, lo que puede sesgar el promedio hacia arriba si se midió en los mejores momentos.
- **Ronald** también tiene buen respaldo (n=22, con 16 valores), lo que da más confianza a su promedio.
- **Mis Hijos** tiene muy pocos registros (n=7, solo 5 con valor), por lo que su promedio de 46,84 kg MS/ha/día debe tomarse con cautela.
- Solo **7 de los 32 campos** del dataset tienen registros de verdeos en octubre — los demás no tienen datos para este recurso y mes.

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
    ]
  }
}
```

### P15 — ¿Cómo varió la producción de raciones por hectárea entre La Paz y La Loma en los últimos 3 años?

![P15](_graficos/P15.png)

\## Evolución de la tasa de crecimiento – La Paz vs. La Loma (ago 2023 – ago 2026)

El gráfico muestra **trayectorias opuestas**: La Loma partió siendo el campo más productivo (~37,5 kg MS/ha/día en 2023) y fue cayendo sostenidamente hasta ~21,2 en 2026, mientras que La Paz arrancó muy por debajo (~11,8 en 2023) y creció año a año hasta superar a La Loma con ~37,8 en 2026. El cruce ocurre aproximadamente entre 2024 y 2025.

\### Tabla resumen

| Campo | 2023* | 2024 | 2025 | 2026* |
|-------|------:|-----:|-----:|------:|
| **La Loma** | 37,5 | 26,1 | 29,4 | 21,2 |
| **La Paz** | 11,8 | 19,4 | 30,8 | 37,8 |

*\*Años parciales: 2023 desde el 21/08; 2026 hasta el 21/08.*

\### Consideraciones importantes

- **Respaldo muestral bajo en 2023 de La Paz** (n=25, solo 25 registros con valor): ese dato de 11,8 debe tomarse con cautela, no es tan robusto como los demás.
- En varios grupos, **`n_no_nulo` es notablemente menor que `n`** (por ejemplo, La Loma 2023: 161 registros con valor de 243 totales), lo que sugiere que una parte relevante de los registros tiene la columna `Kg MS ha/día` sin completar.
- La tasa media anual puede mezclar distintas estaciones y composición de lotes entre años; si querés ver si el cruce fue homogéneo en todas las épocas del año, puedo repetir el análisis desagregado por `Estacion`.

**Llamada del agente:**

```json
{
  "name": "line_chart",
  "input": {
    "x": "Anio",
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
    "date_to": "2026-08-21"
  }
}
```

## Sensibilidad Climática y Años Históricos

### P16 — ¿Cómo se compara el crecimiento de este mes con el mismo mes de un año seco como el 2022/2023 para el grupo de campos?

![P16](_graficos/P16.png)

\## Agosto 2026 vs. Agosto 2022 y 2023

\### ⚠️ Aclaración sobre "año seco"

El dataset **no tiene variables climáticas** (precipitaciones, temperatura), por lo que no puedo confirmar ni medir que 2022/2023 haya sido un año seco desde los datos. Lo tomo como contexto que vos aportás —no como un hallazgo de los datos— y comparo los tres agostos disponibles.

\---

\### Qué muestra el gráfico

**Agosto 2026 supera ampliamente a los dos años de referencia en casi todos los campos.** Algunos casos llamativos:

| Campo | Ago-2022 | Ago-2023 | Ago-2026 |
|---|---|---|---|
| Casco | 8,4 | 12,9 | **32,0** |
| La Armonía | 8,7 | 16,1 | **32,6** |
| La Familia | 9,3 | 11,5 | **28,7** |
| El Puesto | 5,6 | 10,4 | **27,7** |
| Carro Quemado | 7,4 | 12,2 | **24,0** |

En 2022 los valores son notoriamente bajos en la mayoría de los campos; 2023 mostró una recuperación parcial; y 2026 marca tasas que en varios casos **triplican o cuadruplican** las de 2022.

\---

\### ⚠️ Salvedades importantes

1. **Agosto 2026 es parcial**: los datos llegan hasta el 21/8, por lo que el promedio no cubre el mes completo.

2. **Registros con bajo n_no_nulo en 2026**: varios campos tienen muchas filas pero pocos valores cargados. Ejemplos: Don Julio (n=90, n_no_nulo=**18**), El Bajito (n=140, n_no_nulo=**26**), La Italia (n=85, n_no_nulo=**17**). Sus promedios deben leerse con cautela.

3. **Campos sin datos en 2022/2023**: Banchero, El Progreso, Il Garda, Las Gaviotas, Mis Hijos y San Felipe no tenían mediciones esos años —son incorporaciones posteriores al dataset.

4. **Los promedios mezclan recursos** (campo natural, pasturas, verdeos): una parte del salto puede deberse a cambios en la composición de lotes medidos, no solo a condiciones del año.

**Llamada del agente:**

```json
{
  "name": "bar_chart",
  "input": {
    "x": "Campo",
    "y": "Kg MS ha/día",
    "agg": "mean",
    "group_by": "Anio",
    "filters": [
      {
        "col": "Mes",
        "vals": "Agosto"
      },
      {
        "col": "Anio",
        "vals": [
          "2022",
          "2023",
          "2026"
        ]
      }
    ]
  }
}
```

### P17 — En un año con más de 800 mm acumulados, ¿cuál fue la tasa máxima que alcanzaron las alfalfas?

_sin gráfico (no_tool)_

El dataset **no tiene datos de lluvia ni precipitación acumulada** (ni en mm ni en ninguna otra unidad). No existe esa variable en ninguna columna, y no es posible inferirla a partir de la tasa de crecimiento u otras columnas disponibles. Por lo tanto, no puedo identificar "un año con más de 800 mm acumulados".

\---

**Lo que sí puedo hacer:**

Si te interesa la tasa máxima de **Pastura base alfalfa** en general, o acotada a un año o período particular, puedo mostrártelo. Por ejemplo:

- 📊 *¿Cuál fue la tasa máxima de Pastura base alfalfa por año?*
- 📊 *¿Cómo evolucionó la tasa de Pastura base alfalfa a lo largo del tiempo?*
- 📊 *¿Cuál fue el pico histórico de Pastura base alfalfa?*

¿Querés que arme alguno de esos análisis?

### P18 — ¿A partir de cuántos milímetros de lluvia en el mes empiezo a ver un salto en la tasa de crecimiento del Lote 14agropiro de Mis Hijos?

_sin gráfico (no_tool)_

El dataset **no tiene columnas de lluvia ni precipitación** (ni en mm ni en ninguna otra unidad), por lo que no es posible responder esa pregunta con los datos disponibles.

Lo que sí puedo hacer con los datos que tenemos para el Lote 14agropiro de Mis Hijos es, por ejemplo:

- 📈 **Evolución temporal de la tasa de crecimiento** (`Kg MS ha/día`) a lo largo del tiempo, para ver si hay saltos estacionales visibles.
- 📅 **Tasa de crecimiento promedio por estación o por mes**, para identificar en qué períodos del año se producen los picos de crecimiento.
- 📊 **Distribución de la tasa de crecimiento** (histograma), para ver cuáles son los rangos más frecuentes y si hay valores atípicamente altos.

¿Te interesa alguna de estas alternativas?

### P19 — Comparame la producción del Lote 20b en este verano contra el verano del año pasado en Mis Hijos.

![P19](_graficos/P19.png)

\## Lote 20b — Verano 2025 vs. 2026 | Campo Mis Hijos

El gráfico compara la tasa media de crecimiento del lote durante los veranos de los años calendario **2025** (enero–febrero 2025) y **2026** (enero–febrero 2026), que corresponden a los dos veranos más recientes con datos.

**Insight principal:** El rendimiento bajó de **19,4 a 14,3 kg MS ha/día**, una caída de aproximadamente **26%** entre un verano y el otro. Hay que tomar el dato con cierta cautela: en el verano 2025, solo 13 de los 18 registros tenían valor cargado (5 sin dato), y en 2026, 14 de 16. Esa falta de cobertura puede afectar los promedios. 

**Salvedad metodológica:** La columna `Anio` es año calendario (enero–diciembre), por lo que cada "verano" aquí agrupa enero y febrero de ese año — diciembre del año anterior queda en el año previo y no se sumó a este cálculo. Si querés una comparación que incluya diciembre, lo puedo hacer con rangos de fecha explícitos.

**Llamada del agente:**

```json
{
  "name": "bar_chart",
  "input": {
    "x": "Anio",
    "y": "Kg MS ha/día",
    "agg": "mean",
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
    ]
  }
}
```

### P20 — ¿Qué campo respondió mejor a la salida del invierno en los años fríos?

_sin gráfico (no_tool)_

Hay dos partes en esta pregunta, y necesito ser transparente sobre cada una:

\---

\### ❌ "Años fríos" — no determinable con este dataset

El dataset **no tiene columnas de temperatura ni precipitación**. No es posible identificar qué años fueron fríos a partir de los datos disponibles, ni inferirlo de la tasa de crecimiento: una caída en la tasa puede deberse a temperatura, déficit hídrico, manejo, densidad, entre otros factores, y el dataset no permite distinguirlos.

\---

\### ✅ Lo que sí puedo hacer

Puedo mostrarte el rendimiento por campo en la **salida del invierno** (1 ago – 30 sep) usando:

1. **Todos los años disponibles** → tasa media de `Kg MS ha/día` por campo, período 01/08 – 30/09, sin filtrar por año.
2. **Años específicos que vos indiques como fríos** (por ejemplo, si sabés que 2022 y 2023 fueron años fríos en tu zona, puedo filtrar solo esos).
3. **Comparación año a año** en ese período → `group_by='Anio'` por campo, para que veas en qué años cada campo rindió mejor o peor y vos determines cuáles fueron los más fríos.

\---

¿Con cuál de estas opciones querés que avance? Si tenés los años en mente, decime cuáles y los filtro directamente.

## Toma de Decisiones de Manejo y Fertilización

### P21 — Si cierro el Lote 8a durante 20 días desde hoy, ¿cuántas raciones estimadas voy a acumular según el histórico de este mes en Mis Hijos?

![P21](_graficos/P21.png)

\## Lote 8a – Mis Hijos | Cierre estimado de 20 días

Con base en los registros de **agosto 2026** (período parcial: datos disponibles hasta el 2026-08-21, que es la última fecha del dataset), el Lote 8a presenta los siguientes valores:

| Parámetro | Valor |
|---|---|
| Tasa media (ago-2026) | 18,99 kg MS/ha/día |
| Superficie | 25,3 ha |
| Producción diaria total | ≈ 480 kg MS/día |
| EV soportados/día | ≈ 60 EV |

\---

\### 🐄 Raciones acumuladas en 20 días de cierre

```
Raciones acumuladas = EV soportados × días de cierre
                    = 60 EV × 20 días
                    = 1.200 raciones (EV×día)
```

O en términos de materia seca total:
```
MS acumulada = 480 kg MS/día × 20 días = 9.600 kg MS
```

\---

\### ⚠️ Consideraciones importantes

1. **Período de referencia**: se usó la tasa histórica de agosto 2026 (campaña parcial). Los 20 días de cierre desde el 2026-08-21 llegan al 2026-09-09, cruzando hacia septiembre, donde la tasa podría cambiar (inicio de primavera).

2. **Estimación de capacidad máxima potencial**: no descuenta pérdidas por pisoteo, rechazo ni calidad nutritiva — el valor real disponible será menor.

3. **Contexto**: 1.200 raciones equivalen a, por ejemplo, **60 vacas de cría durante 20 días** o **75 novillos durante 20 días** (a 0,8 EV c/u).

Si querés proyectar con una tasa de otro período (por ejemplo, promedio histórico de septiembre), puedo recalcularlo.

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

Esta pregunta no puedo responderla con los datos disponibles, por dos razones:

1. **El dataset no tiene datos de lluvia.** No existe ninguna columna de precipitación, mm de lluvia ni temperatura. No hay forma de identificar cuándo ocurrió una lluvia ni de medir el tiempo de respuesta posterior de la tasa de crecimiento.

2. **Inferir lluvia a partir de la tasa de crecimiento no es válido.** Un salto en `Kg MS ha/día` puede deberse a la estación, al tipo de recurso, al manejo del lote u otros factores. Usarlo como proxy de lluvia llevaría a conclusiones sin sustento.

\---

**¿Qué sí puedo mostrarte sobre Los Amigos?**

Con los datos disponibles podría responder preguntas como:

- 📊 **¿Cuál es la tasa de crecimiento promedio por recurso en Los Amigos?** (para ver qué recurso tiene mayor productividad media)
- 📈 **¿Cómo evoluciona la tasa de crecimiento por recurso a lo largo del año o por estación?** (para ver el comportamiento estacional de cada recurso)
- 🔍 **¿Qué recurso tiene mayor variabilidad en su tasa de crecimiento?** (un histograma o dispersión por recurso)

¿Te sirve alguna de estas alternativas?

### P23 — ¿Qué pradera me conviene destinar a reserva (fardo/silaje) según las tasas de crecimiento de esta primavera?

![P23](_graficos/P23.png)

\## Tasas de crecimiento · Primavera 2025 · por Campo

> ⚠️ **Nota temporal:** "Esta primavera" en el contexto del dataset corresponde a **Primavera 2025** (septiembre–noviembre 2025), ya que la última fecha con datos es 2026-08-21 y la Primavera 2026 (sep–nov 2026) aún no tiene registros cargados.

\---

\### ¿Qué muestra el gráfico?

El gráfico compara la **tasa media de crecimiento de cada campo durante la Primavera 2025**, con una línea de referencia en el promedio general (**36,34 kg MS/ha/día**). Los campos por encima de esa línea son los que acumulan pasto más rápido de lo que normalmente se puede pastorear, y son los candidatos naturales a reserva.

\---

\### 🏆 Campos más recomendados para destinar a reserva (fardo/silaje)

| Campo | Tasa media (kg MS/ha/día) | Registros (n) |
|---|---|---|
| **Il Garda** | 49,8 | 283 — sólido |
| **Santa Fé** | 46,3 | 409 — sólido |
| **La Armonía** | 46,4 | 76 — ⚠️ bajo |
| **Casco** | 45,9 | 547 — sólido |
| **Ronald** | 45,3 | 1.425 — muy robusto |
| **El Progreso** | 44,9 | 602 — sólido |
| **El Refugio** | 44,0 | 431 — sólido |

**Il Garda** lidera con ~50 kg MS/ha/día, casi 14 puntos por encima del promedio. **Ronald**, aunque no es el más alto, tiene el respaldo muestral más confiable (1.425 registros) y supera el promedio en ~9 puntos — un candidato muy seguro para planificar un reserva. **La Armonía** tiene una tasa comparable a Casco/Santa Fé, pero solo 76 registros válidos, así que ese promedio es menos robusto.

\---

\### Campos a priorizar para pastoreo directo

Los campos **por debajo del promedio** (Don Matías, Gabi, La Italia, Los Hermanos, La Escondida, San Felipe, entre otros) deberían priorizarse para pastoreo directo: su acumulación no justifica diferir el recurso.

\---

\### ⚠️ Salvedades importantes

1. **Estas tasas son la media de toda la Primavera 2025**: no reflejan el pico puntual actual. Para decidir el momento exacto de corte conviene ver la evolución semanal reciente.
2. **La tasa sola no alcanza**: también importa la **superficie disponible** de cada campo para calcular la MS total que podría ensilarse o enfardarse. ¿Querés que calcule la producción total de MS por campo (kg MS totales) combinando tasa y hectáreas?
3. Esta herramienta **no descuenta pérdidas por pisoteo, calidad nutritiva ni logística de corte** — es una estimación de potencial máximo.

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
        "col": "Estacion",
        "vals": "Primavera"
      },
      {
        "col": "Anio",
        "vals": "2025"
      }
    ],
    "order": "desc",
    "reference_line": "mean"
  }
}
```

### P24 — ¿Qué lotes de campo natural están creciendo por debajo del promedio del campo Las gaviotas y necesitan descanso?

![P24](_graficos/P24.png)

\## Campo Natural – Las Gaviotas: lotes por debajo del promedio

El promedio de tasa de crecimiento de campo natural en Las Gaviotas es **17,27 kg MS ha/día**. Cinco lotes quedan por debajo de ese umbral:

| Lote | Tasa media (kg MS ha/día) | Diferencia vs. promedio |
|---|---|---|
| **8pajosoB** | 14,15 | −3,12 |
| **8pajosoA** | 14,61 | −2,66 |
| **9paja** | 14,90 | −2,37 |
| **8pajosoC** | 15,72 | −1,55 |
| **Triángulo** | 16,37 | −0,90 |

Los lotes **8pajosoB**, **8pajosoA** y **9paja** son los más rezagados, con tasas ~14–15 kg MS ha/día, casi 3 puntos por debajo del promedio del campo.

\---

**⚠️ Sobre la recomendación de descanso:**
La tasa de crecimiento baja es una señal de alerta, pero **el dataset no contiene datos de carga animal, remanente ni historial de pastoreo**, que son los insumos necesarios para diagnosticar si un lote realmente necesita descanso. Lo que sí puedo afirmar es que estos cinco lotes están por debajo del rendimiento típico del campo; si querés, puedo analizar su evolución temporal para ver si la baja es sostenida o puntual.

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
    ]
  }
}
```

## Comparaciones Cruzadas Avanzadas (Lote vs. Recurso vs. Campo)

### P25 — ¿El lote de ryegrass del Campo Gabi está rindiendo más que el de ryegrass del Campo La Paz?

_sin gráfico (no_tool)_

Antes de graficar, necesito aclarar un punto: el término **"ryegrass"** (raigrás) coincide con **tres valores distintos** de la columna `Recurso` en el dataset:

1. **"Verdeo de raigras"** – siembra anual de raigrás como cultivo de invierno.
2. **"Promocion de raigras"** – promoción de raigrás natural/espontáneo.
3. **"Promocion intensiva de raigras"** – idem pero con manejo intensificado.

¿A cuál te referís? ¿O querés que compare los tres tipos combinados entre Campo Gabi y Campo La Paz?

### P26 — ¿Qué campo tiene la brecha más grande entre sus lotes de mejor y peor producción hoy para campos naturales?

![P26](_graficos/P26.png)

\## Campo con mayor brecha en campo natural: **El Progreso**

**Fecha analizada:** 2026-08-21 (última fecha con datos del dataset, que se usa como "hoy").

Analizando todos los campos, las brechas (máximo − mínimo entre lotes con dato ese día) quedan así en los principales:

| Campo | Lote mejor | Kg MS ha/día | Lote peor | Kg MS ha/día | **Brecha** |
|---|---|---|---|---|---|
| **El Progreso** | 2 Bajo S | 22.52 | 15 p B | 7.39 | **15.1** |
| Carro Quemado | 22 | 21.99 | DL4 | 8.56 | 13.4 |
| San Felipe | LOTE 2 (SB) | 17.20 | CALLEJON (SB) | 5.01 | 12.2 |
| La Familia | 3B | 26.06 | 8B | 14.47 | 11.6 |
| Casco | DR 4S | 28.80 | DR 5B | 18.48 | 10.3 |

**El Progreso** tiene la brecha más amplia: **15.1 kg MS ha/día** entre su lote más productivo ("2 Bajo S", 22.52 kg MS ha/día) y el más bajo ("15 p B", 7.39 kg MS ha/día), lo que representa una diferencia de más del doble. Esto puede reflejar diferencias en posición topográfica (bajos vs. lomas), pero el dataset no incluye esa variable explícitamente.

**Salvedad importante:** cada valor se apoya en un único registro del día (n=1 por lote), por lo que son lecturas puntuales —no promedios históricos— y pueden estar influidas por el momento de la medición.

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
    "date_to": "2026-08-21"
  }
}
```

### P27 — Comparame la tasa de crecimiento promedio histórica de los verdeos de 'Banchero' contra las pasturas de 'Casco'.

![P27](_graficos/P27.png)

\## Verdeos de Banchero vs. Pasturas de Casco

El gráfico compara los tipos de recurso que existen en cada campo: en **Banchero** se encontraron verdeos (Triticale: **23,9 kg MS/ha/día** y Verdeo de invierno: **8,0**) más pasturas de alfalfa y consociada; mientras que **Casco** tiene principalmente pastura consociada (**26,3 kg MS/ha/día**, con el mayor respaldo muestral: n=5.834) y Verdeo de invierno (**33,3 kg MS/ha/día**, n=172).

**Insight principal:** En los recursos comparables, **Casco supera consistentemente a Banchero**: su Verdeo de invierno casi cuadruplica al de Banchero (33,3 vs. 8,0 kg MS/ha/día), y su Pastura consociada es un 61% más productiva (26,3 vs. 16,4 kg MS/ha/día). El triticale de Banchero (23,9) es el recurso más parejo al rendimiento promedio de Casco.

⚠️ **Salvedades importantes:**
- **Recursos no comparables simétricamente**: Banchero tiene alfalfa pero Casco no; Casco tiene agropiro pero Banchero no; solo "Verdeo de invierno" y "Pastura consociada" son comparables directamente.
- **Valores nulos elevados**: en varios grupos, `n_no_nulo` ronda el 50% de `n` (ej. Banchero alfalfa: 188 de 347 registros tienen valor cargado), lo que puede afectar los promedios.
- Esta es una estimación de tasa promedio histórica; no descuenta manejo, carga animal ni estacionalidad.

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
    ]
  }
}
```

### P28 — ¿Qué recurso forrajero me dio la producción más estable entre años a lo largo de los últimos 7 años en todos los campos?

![P28](_graficos/P28.png)

\## Recurso más estable entre años (últimos 7 años, todos los campos)

\### Resultado principal: **Campo natural** y **Pastura de agropiro y festuca** son los más estables — con matices importantes

Solo 5 recursos tienen datos en los 7 años (2019–2025; excluyo 2026 por ser año parcial hasta agosto). Para medir estabilidad usé **rango** (máx − mín) y **coeficiente de variación** (CV = desvío / media):

| Recurso | Mín | Máx | Rango | Media | CV estimado |
|---|---|---|---|---|---|
| **Campo natural** | 13,1 | 22,0 | **8,9** | 16,3 | ~17,6% |
| Pastura de festuca | 20,9 | 32,6 | 11,8 | 24,8 | ~16,8% |
| Pastura base alfalfa | 16,5 | 27,8 | 11,3 | 20,6 | ~17,8% |
| Promocion de raigras | 15,9 | 28,1 | 12,2 | 20,2 | ~19,6% |
| Pastura de agropiro y festuca | 16,1 | 29,7 | **13,6** | 20,7 | ~20,1% |

\---

\### Interpretación

1. **Campo natural tiene el rango absoluto más bajo (8,9 kg/ha/día)** y un CV competitivo: nunca cayó por debajo de 13 ni superó 22 en 7 años completos. Es el recurso más predecible año a año.

2. **Pastura de agropiro y festuca fue excepcionalmente estable de 2019 a 2023** (solo 3 kg de diferencia: 16,1–19,1), pero luego saltó a 23 y 30 en 2024–2025. Si la pregunta fuera "más estable en los primeros 5 años", ganaría claramente.

3. **Todos los recursos muestran una tendencia alcista de 2019 a 2025**, por lo que la "estabilidad" que se ve es relativa: ninguno fue plano, pero Campo natural tuvo la pendiente más suave.

4. **Muchos recursos no aplican a la comparación**: todos los verdeos, Silo de maíz, Promocion intensiva y Verdeo de raigras aparecen recién en 2025–2026 → no tienen historia de 7 años para evaluar.

\---

\### Salvedad clave
- 2019 es año parcial en el dataset (desde 05/01/2019) y 2026 es parcial (hasta 21/08/2026, sin primavera/verano). Los usé en el gráfico pero **excluí 2026 del análisis de estabilidad** para no penalizar a ningún recurso por la ausencia de meses pico.
- Los n de 2019 son muy bajos en pasturas implantadas (ej: Pastura base alfalfa n=27, Pastura consociada n=54), lo que hace sus medias de ese año poco confiables.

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
    "date_to": "2026-08-21"
  }
}
```

## Cálculo de Raciones y Dinámica de Carga

### P29 — ¿Cuántos kilos de materia seca por hectárea por día estoy produciendo en promedio en todo el establecimiento Casco?

![P29](_graficos/P29.png)

\## Producción media de MS en Campo **Casco**

El promedio general del establecimiento es **24,15 kg MS ha/día**, con los 39 lotes distribuidos a ambos lados de esa referencia. Los lotes de mayor producción son **LV 1N** (35,3 kg MS ha/día), **DR 6A** (33,3) y **LM 26** (33,2), mientras que los de menor producción son **CV 5S** (16,3), **DR 5B** (17,2) y **LV 6** (17,3).

**Salvedad importante:** los tres lotes con mayor promedio (LV 1N, DR 6A, LM 26) tienen apenas **n=41 registros** (frente a los ~575 del grueso del establecimiento), por lo que sus medias son menos robustas y pueden estar capturando solo un período particular con condiciones favorables. Interpretá esos valores con cautela.

En total, **20 lotes superan el promedio** y **19 quedan por debajo**, lo que sugiere una distribución bastante heterogénea dentro del campo.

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
    "reference_line": "mean"
  }
}
```

### P30 — Comparame las raciones acumuladas por hectárea durante los últimos 25 días entre el Lote 6 A y 16 A (festuca) de El Progreso.

![P30](_graficos/P30.png)

**Período analizado:** 2026-07-28 → 2026-08-21 (últimos 25 días, últimas fechas disponibles en el dataset).

**⚠️ Aviso sobre el filtro de festuca:** En el campo **El Progreso**, los lotes 6 A y 16 A no tienen registros de "Pastura de festuca" ni "Pastura de agropiro y festuca" — el único recurso disponible en ese campo es **Pastura de agropiro**. El gráfico se generó sin filtro de recurso: incluye todos los registros disponibles de ambos lotes.

\---

**Resultados (kg MS acumulados/ha en el período):**

| Lote | kg MS/ha acumulado |
|------|--------------------|
| **6 A** | **82,2** |
| 16 A | 67,9 |

El **Lote 6 A** acumuló aproximadamente un **21% más de kg MS/ha** que el Lote 16 A en los últimos 25 días (≈14,3 kg/ha de diferencia). Esta diferencia es moderada para el período de invierno/salida de invierno y puede reflejar distintas fechas de medición dentro del período, diferencias de implantación o variaciones puntuales de crecimiento. Como caveat: la suma de tasas diarias es una aproximación — si hay fechas sin medición en alguno de los lotes, el acumulado real podría diferir.

**Llamada del agente:**

```json
{
  "name": "bar_chart",
  "input": {
    "x": "Lote",
    "y": "Kg MS ha/día",
    "agg": "sum",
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
    "date_to": "2026-08-21"
  }
}
```

### P31 — Ranking de campos según la cantidad de kilos de pasto generados por milímetro de lluvia caído.

_sin gráfico (no_tool)_

El dataset **no tiene datos de precipitaciones** (lluvia, mm, etc.): esa variable no existe en ninguna columna, ni de forma directa ni derivada. Por lo tanto, no es posible calcular kg MS / mm de lluvia para ningún campo.

\---

**Lo que sí puedo mostrarte con los datos disponibles:**

1. **Ranking de campos por producción total de MS (kg MS):** cuántos kilos de pasto generó cada campo en un período dado.
2. **Ranking de campos por tasa de crecimiento promedio (kg MS/ha/día):** eficiencia productiva relativa entre campos.
3. **Ranking de campos por producción de MS por hectárea:** normalizado por superficie, para comparar campos de distinto tamaño.

¿Querés que arme alguno de estos rankings? Si tenés los datos de lluvia por campo en otra fuente, podés cruzarlos vos con los valores que te devuelva cualquiera de estas consultas.

## Monitoreo y Comparativa de Tasa de Crecimiento

### P32 — ¿Cuál es la tasa de crecimiento promedio de El Puesto este mes?

![P32](_graficos/P32.png)

\## Tasa de crecimiento promedio de **El Puesto** — Agosto 2026 (01/08 al 21/08)

> **Nota temporal:** "Este mes" se resolvió contra la última fecha con datos del dataset (2026-08-21), por lo que el período efectivo es **agosto 2026** — campaña parcial.

\---

\### Resultado general
El promedio del campo en el período es **27,67 kg MS ha/día**, con una variabilidad importante entre lotes.

\### Highlights del gráfico

| Extremo | Lotes | Valor |
|---|---|---|
| 🔝 Más altos | 11b, 1a, 5a | 56,6 / 55,8 / 54,1 kg MS ha/día |
| ⬇️ Más bajos | 2a, 8a, 5e | 5,2 / 5,9 / 7,2 kg MS ha/día |
| ⚠️ Sin crecimiento | 14b, 15a | 0 kg MS ha/día |
| ❌ Sin datos | 11a, 14a | — |

33 lotes quedan **por encima** del promedio y 24 **por debajo**.

\---

\### Salvedad muestral importante
Cada lote tiene solo **n_no_nulo = 2** (sobre n = 4–5 registros), lo que indica que aproximadamente la mitad de las mediciones del período no tienen valor cargado para `Kg MS ha/día`. Los promedios son indicativos pero con soporte de muestra muy acotado para esas 3 semanas. Lotes como **14c** (n=10, n_no_nulo=4) tienen algo más de respaldo que el resto.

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
    "reference_line": "mean"
  }
}
```

### P33 — ¿Cómo viene la tasa de crecimiento de la alfalfa este mes en comparación con el promedio histórico?

![P33](_graficos/P33.png)

\## Tasa de crecimiento de Pastura base alfalfa — Agosto (todos los años)

La **fecha más reciente del dataset es el 21/08/2026**, por lo que "este mes" corresponde a **agosto 2026** (datos parciales, hasta el día 21).

\### Resultado principal

**Agosto 2026: 15,47 kg MS ha/día**, por **encima del promedio histórico de agosto** (13,02 kg MS ha/día), aunque por debajo del pico de agosto 2025 (20,22 kg MS ha/día), que fue el más alto de la serie.

\### Contexto histórico de agostos

| Año | Tasa media (kg MS ha/día) | n registros | con valor |
|-----|--------------------------|-------------|-----------|
| 2019 | 12,23 | 6 | 3 |
| 2020 | 15,58 | 24 | 9 |
| 2021 | 8,53 | 36 | 26 |
| 2022 | 9,27 | 48 | 40 |
| 2023 | 11,68 | 54 | 36 |
| 2024 | 11,21 | 74 | 33 |
| 2025 | **20,22** | 81 | 49 |
| **2026** | **15,47** | 105 | 49 |

\### Salvedades importantes

1. **Agosto 2026 es parcial**: solo cubre hasta el 21/08, por lo que el promedio puede moverse al cierre del mes.
2. **Alta proporción de registros sin valor**: en 2026, 105 registros pero solo 49 tienen dato cargado (53% sin valor) — lo mismo ocurre en varios años anteriores. El promedio se calcula sobre los registros con valor (`n_no_nulo`).
3. Los promedios mezclan distintos lotes y campos según la cobertura de cada año, por lo que un aumento interanual puede reflejar también cambios en qué lotes se miden, no solo en productividad.

**Conclusión:** agosto 2026 arranca bien, con una tasa 19% por encima del promedio histórico de ese mes, aunque lejos del excepcional agosto 2025.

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
    ]
  }
}
```

### P34 — ¿Qué lote es el que está creciendo más rápido esta semana en Ronald?

![P34](_graficos/P34.png)

\## Lote con mayor crecimiento esta semana en Ronald

**"Esta semana"** se resolvió como **2026-08-15 → 2026-08-21** (última semana con datos en el dataset, mitad de agosto de 2026 — salida del invierno en hemisferio sur).

\---

\### 🏆 Ranking de los lotes más activos

| Puesto | Lote | Kg MS ha/día |
|--------|------|--------------|
| 1° | **16 Medio** | **60,15** |
| 2° | **5 A** | 52,78 |
| 3° | **4 C** | 40,12 |
| 4° | **5/Maruja** | 39,12 |
| 5° | **16 Molino** | 37,37 |

\---

\### Interpretación

El lote **16 Medio** lidera con **60 kg MS/ha/día**, casi el doble que el segundo (5 A con ~53 kg MS/ha/día). Ambos destacan notablemente sobre la mayoría del campo, que en esta semana ronda entre 15 y 37 kg MS/ha/día.

\### ⚠️ Salvedad importante

Todos los valores se apoyan en **n=1 medición efectiva** por lote en esa ventana de 7 días — es decir, cada promedio refleja un único registro no nulo. Esto limita la confianza estadística: un valor puntual puede no ser representativo si hay variabilidad intraperiodo. Confirmá con la próxima medición antes de tomar decisiones de manejo sobre 16 Medio o 5 A.

Además, varios lotes aparecen **sin datos** en esta semana (ej: 1 Canal, 11 Bajo, 19 A, etc.) — no están ausentes del campo, simplemente no tienen registro en ese período.

**Llamada del agente:**

```json
{
  "name": "bar_chart",
  "input": {
    "x": "Lote",
    "y": "Kg MS ha/día",
    "agg": "mean",
    "order": "desc",
    "filters": [
      {
        "col": "Campo",
        "vals": "Ronald"
      }
    ],
    "date_from": "2026-08-15",
    "date_to": "2026-08-21"
  }
}
```

### P35 — ¿Qué lote es el que está creciendo más rápido esta semana en todos los campos del grupo?

![P35](_graficos/P35.png)

\## Lotes con mayor tasa de crecimiento esta semana (17–21 agosto 2026)

> **Período resuelto:** 2026-08-17 → 2026-08-21 (última semana con datos disponibles en el dataset, que cubre hasta el 21/08/2026).

El **lote "16 Medio"** encabeza el ranking con **60,15 kg MS/ha/día**, seguido de cerca por "DR 6A" (57,0) y "5C" (55,8). Los 10 lotes del top muestran tasas muy elevadas para esta época del año —lo que es consistente con el arranque de primavera en el hemisferio sur (fines de agosto).

⚠️ **Caveat importante:** todos los lotes tienen **n=1** (una sola medición en la semana), por lo que estos valores son lecturas puntuales, no promedios confirmados. Un único registro puede estar influenciado por el momento exacto de la medición o por condiciones locales del lote ese día. No deberían tomarse como rankings definitivos sin más mediciones de respaldo.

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
    "date_to": "2026-08-21"
  }
}
```

### P36 — ¿Cuál fue el mes de mayor producción de pasto en el lote 4 el año pasado en el Bajito?

![P36](_graficos/P36.png)

\## Producción de pasto — Lote 4, El Bajito (2025)

**Octubre fue el mes de mayor producción**, con una tasa media de **48,75 kg MS/ha/día** (n=7, 5 con valor), seguido de cerca por **noviembre con 40,78 kg MS/ha/día** (n=9, 6 con valor). Esto es consistente con el pico primaveral típico del hemisferio sur.

En el otro extremo, **febrero fue el mes más bajo** (7,5 kg MS/ha/día), aunque ese promedio se apoya en solo 3 registros con valor — igual que julio (1 registro) y mayo (1 registro), que deben interpretarse con cautela por su muy bajo respaldo muestral.

> ⚠️ **Atención:** Los promedios de **mayo** (25,59) y **julio** (10,7) se calcularon sobre **1 solo registro con valor** cada uno: no son representativos del mes.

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
      }
    ],
    "date_from": "2025-01-01",
    "date_to": "2025-12-31",
    "order": "desc"
  }
}
```

## Interacción con el Clima y Precipitaciones

### P37 — Con las lluvias de esta semana, ¿cuánto debería aumentar la tasa de crecimiento de los verdeos de Santa Fé?

_sin gráfico (no_tool)_

El dataset **no tiene datos de lluvia ni precipitaciones** (tampoco mm acumulados ni temperatura), así que no es posible estimar cuánto debería aumentar la tasa de crecimiento en función de las lluvias de esta semana.

Lo que sí puedo mostrarte, con los datos disponibles, es:

1. **La evolución histórica de la tasa de crecimiento de los verdeos en Santa Fé** por fecha o estación, para que tengas una referencia de cuánto varía típicamente en este período (agosto).
2. **Comparar la tasa de crecimiento actual vs. años anteriores** en el mismo mes/estación, para contextualizar si la performance de esta salida de invierno está por encima o por debajo del promedio histórico.
3. **El soporte animal estimado** para los verdeos de Santa Fé en el período que quieras.

¿Te interesa alguna de estas alternativas? Si me decís cuál, la genero enseguida.

### P38 — ¿Cómo afectó la sequía del año pasado a la producción de pasturas respecto al promedio histórico?

_sin gráfico (no_tool)_

Hay dos dimensiones en tu pregunta que es importante separar:

\---

\### 🌧️ Lo que el dataset NO puede responder

El dataset **no tiene columnas de lluvia, precipitación ni temperatura** — ni en forma directa ni derivada. Por eso:

- **No puedo confirmar, cuantificar ni fechar la sequía** desde los datos.
- **"Año seco" no es determinable** a partir de la tasa de crecimiento de la pastura: una caída en `Kg MS ha/día` puede responder a sequía, pero también a cambios en el mix de recursos medidos, en la cobertura de lotes, o en la estación con más registros ese año.
- Si mencionás "la sequía del año pasado" como contexto propio o de terceros, puedo citarla como tal, pero **no puedo presentarla como un hallazgo de los datos**.

\---

\### 📊 Lo que SÍ puedo mostrarte

Puedo comparar la **tasa media de crecimiento de pasturas (`Kg MS ha/día`) en 2025 vs. el resto de los años** del dataset. Eso te daría una foto de si 2025 fue un año con valores bajos, altos o normales en relación al histórico disponible (2019–2026).

Podría hacerlo para:
- **Todas las pasturas implantadas** (Pastura consociada, de festuca, de agropiro, de agropiro y festuca, base alfalfa)
- O para **un recurso o campo específico** si querés acotar la comparación

**¿Querés que arme esa comparación?** Si es así, decime si preferís ver todos los recursos juntos o filtrar por alguno en particular.

### P39 — ¿Cuánto cayó la producción de pasto respecto al histórico en los meses con menos de 30 mm de lluvia?

_sin gráfico (no_tool)_

El dataset **no tiene datos de lluvia ni precipitaciones** (mm): no existe ninguna columna de clima (temperatura, lluvia, humedad ni similares), ni de forma directa ni derivada.

Por eso no es posible identificar qué meses tuvieron menos de 30 mm, y en consecuencia tampoco comparar la producción de pasto en esos meses con el histórico.

\---

**¿Qué sí puedo mostrarte con los datos disponibles?**

Algunas alternativas que responden preguntas cercanas a la tuya:

1. **Evolución mensual de la tasa de crecimiento** (`Kg MS ha/día` promedio por `Mes` o por `Fecha`) — sirve para ver en qué meses la producción suele ser más baja históricamente.
2. **Comparación por estación** (`Estacion`) — ver si el verano o el invierno muestran caídas sistemáticas respecto al promedio anual.
3. **Comparación año a año** por mes o estación — si tenés referencia externa de qué años fueron secos, podés pedirme que compare esos años contra el resto.
4. **Producción total de MS por año** (`soporte_animal`) — para ver si hubo años con producción total notablemente menor al promedio histórico.

¿Querés que arme alguna de estas consultas?

### P40 — Si el pronóstico da 50 mm para este mes, ¿qué crecimiento de pasto puedo esperar en las pasturas?

_sin gráfico (no_tool)_

El dataset **no tiene columnas de lluvia ni precipitación** (mm), por lo que no es posible vincular un pronóstico de 50 mm con una tasa de crecimiento esperada. No existe ninguna variable en los datos que permita hacer esa inferencia, ni directa ni como proxy.

\---

**Lo que sí puedo mostrarte con los datos disponibles:**

1. **Crecimiento histórico de las pasturas en este mes (octubre):** la tasa media de `Kg MS ha/día` para el mes de octubre en años anteriores, filtrada por los recursos que consideres pasturas implantadas (festuca, agropiro, consociada, base alfalfa).

2. **Evolución estacional:** cómo se comporta el crecimiento en Primavera en general, que es la estación en la que estamos.

3. **Comparación interanual de octubre:** ver si hubo variabilidad entre años en ese mes, lo que da una idea del rango esperable.

¿Querés que te muestre alguna de estas opciones?
