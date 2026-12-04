# Preguntas respondidas — Dataset Tapalque II

Este documento es **autogenerado** por `scripts/demo_preguntas.py`. Recorre las preguntas respondibles hoy y ejecuta el **loop agéntico real** (tool use contra la API de Claude). En lugar del gráfico se muestran las **llamadas (tool calls) que hace el agente** —el `name` de la tool y sus parámetros— y el texto de respuesta.

- Modelo: `claude-sonnet-4-6`
- Dataset: `tapalqueii.csv` (176121 filas)
- Regenerar: `.venv/bin/python scripts/demo_preguntas.py`

> Nota: las tool calls y el texto pueden variar entre corridas (el agente decide en tiempo real). Quedan fuera las preguntas que aún requieren capacidades no implementadas (detección de anomalías de sequía, demanda inversa de superficie).

---

## A. Tasas de crecimiento

### 1. ¿Cuál es la tasa de crecimiento promedio (Kg MS/ha/día) por tipo de recurso forrajero?

**Llamada(s) del agente** (reemplaza al gráfico):

```json
{
  "name": "bar_chart",
  "input": {
    "x": "Recurso",
    "y": "Kg MS ha/día",
    "agg": "mean"
  }
}
```

**Respuesta del agente:**

## 🌿 Tasa de crecimiento promedio por tipo de recurso forrajero

Aquí los resultados ordenados por productividad:

| Recurso | Kg MS/ha/día |
|---|---|
| 🥇 Verdeo de maíz | **64.4** |
| 🥈 Silo de maíz | **54.0** |
| 🥉 Verdeo de verano | **50.3** |
| Verdeo de sorgo | 44.5 |
| Verdeo de invierno | 28.6 |
| Verdeo de avena | 28.5 |
| Promoción intens. de raigras | 27.7 |
| Pastura consociada | 26.8 |
| Pastura de festuca | 24.9 |
| Verdeo de triticale | 23.9 |
| Promoción de raigras | 23.1 |
| Pastura base alfalfa | 21.7 |
| Pastura de agropiro | 21.6 |
| Pastura de agropiro y festuca | 20.1 |
| Verdeo de raigras | 20.0 |
| Campo natural | **16.5** |

---

### 📌 Insights principales

1. **Los verdeos de verano (maíz y sorgo) son claramente los más productivos**, con tasas entre 44 y 64 kg MS/ha/día, superando ampliamente al resto de los recursos.

2. **Los verdeos de invierno** (avena, raigras, triticale) tienen un desempeño intermedio-alto, en torno a los **23–29 kg MS/ha/día**.

3. **Las pasturas perennes** (festuca, agropiro, consociadas) se ubican en un rango medio de **20–27 kg MS/ha/día**, ofreciendo estabilidad a lo largo del año.

4. **El campo natural es el recurso de menor productividad** (16.5 kg MS/ha/día), aunque cumple un rol estructural en el sistema al tener los menores costos de implantación y mantenimiento.

<details><summary>Datos agregados que usó el agente</summary>

```
Recurso
Campo natural                     16.527986
Pastura base alfalfa              21.717561
Pastura consociada                26.793108
Pastura de agropiro               21.563353
Pastura de agropiro y festuca     20.121680
Pastura de festuca                24.911451
Promocion de raigras              23.133926
Promocion intensiva de raigras    27.664586
Silo de maiz                      53.977926
Verdeo de avena                   28.498528
Verdeo de invierno                28.578979
Verdeo de maiz                    64.424670
Verdeo de raigras                 20.017553
Verdeo de sorgo                   44.467638
Verdeo de triticale               23.944843
Verdeo de verano                  50.276372
```

</details>

### 2. ¿Qué lotes tienen las mayores tasas de crecimiento promedio?

**Llamada(s) del agente** (reemplaza al gráfico):

```json
{
  "name": "bar_chart",
  "input": {
    "x": "Lote",
    "y": "Kg MS ha/día",
    "agg": "mean"
  }
}
```

**Respuesta del agente:**

## 🏆 Lotes con Mayor Tasa de Crecimiento Promedio

El gráfico muestra la **tasa de crecimiento media (Kg MS/ha/día)** para todos los lotes del dataset. Aquí están los **destacados** con los valores más altos:

| # | Lote | Kg MS/ha/día |
|---|------|-------------|
| 1 | **quinta** | 🥇 111.8 |
| 2 | **13a** | 95.3 |
| 3 | **20A** | 79.2 |
| 4 | **15 Loma** | 71.6 |
| 5 | **3loma** | 70.9 |
| 6 | **19A** | 66.2 |
| 7 | **16d** | 62.7 |
| 8 | **LT 3 S** | 63.7 |
| 9 | **4 Calle N** | 65.7 |
| 10 | **14a** | 61.4 |

### 📌 Insights principales

- **"quinta"** lidera ampliamente con **111.8 kg MS/ha/día**, prácticamente el doble del segundo puesto. Probablemente es un lote con recursos muy intensificados (verdeos, pasturas mejoradas).
- Los lotes con nombres que incluyen **"Loma"** (3loma, 15 Loma, 4 Loma, 18 loma) aparecen frecuentemente entre los mejores, lo que sugiere que las **posiciones topográficas altas** favorecen mayor productividad forrajera.
- La mayoría de los lotes se concentra entre **15 y 35 kg MS/ha/día**, con un promedio general de ~20.8 kg MS/ha/día.
- Los lotes con prefijo **"LOT"** (ej: LOT 15 B, LOT 12 NAT) tienden a mostrar valores **más bajos**, posiblemente asociados a campo natural o recursos menos productivos.

<details><summary>Datos agregados que usó el agente</summary>

```
Lote
1                                        20.989062
1 Avenida                                32.093006
1 Canal                                  57.791932
1 Loma                                   33.681076
1 Lote                                   13.890361
1 Molino                                 58.383661
10                                       16.945002
10 Loma                                   4.059107
10 Manga                                 21.133762
10 Vecino Medio                          16.685841
10 Vecino Norte                          24.160709
10 Vecino Sur                            21.027562
10/11                                    28.009533
10/Vecino                                28.002414
10b                                      22.923561
10c                                      16.844154
11                                       15.660160
11 B                                     22.941416
11 Bajo                                  23.858399
11 Fondo                                 48.835245
11 Laguna                                26.249412
11 Medio                                 27.771845
11 Norte                                 29.023813
11 Rincon                                21.217681
11 Sur                                   17.983142
11A                                      24.885100
11B                                      17.702336
11a                                      42.758942
11b                                      22.999661
... (593 filas más)
```

</details>

### 3. ¿Cómo evolucionó la tasa de crecimiento promedio a lo largo del tiempo?

**Llamada(s) del agente** (reemplaza al gráfico):

```json
{
  "name": "line_chart",
  "input": {
    "x": "Fecha",
    "y": "Kg MS ha/día",
    "agg": "mean"
  }
}
```

**Respuesta del agente:**

## Evolución de la Tasa de Crecimiento Promedio (2019–2026)

El gráfico de línea muestra la tasa de crecimiento promedio (kg MS/ha/día) a lo largo del tiempo, medida en intervalos de ~5 días. Aquí los principales hallazgos:

---

### 📊 Patrones clave identificados

| Período | Comportamiento |
|---|---|
| **Verano (dic–feb)** | Picos altos: 20–50 kg MS/ha/día |
| **Invierno (jun–ago)** | Mínimos sostenidos: 3–10 kg MS/ha/día |
| **Primavera (sep–nov)** | Aceleración marcada, picos máximos del año |
| **Otoño (mar–may)** | Descenso progresivo desde valores altos |

---

### 🔍 Tendencia interanual

- **2019–2022**: Tasas promedio moderadas, con primaveras en torno a 20–35 kg MS/ha/día.
- **2023–2024**: Se observa un **incremento notable**, con picos primaverales que superan los **40–50 kg MS/ha/día**, especialmente en noviembre-diciembre.
- **2025**: Continúa la tendencia ascendente, con valores récord en **noviembre de 2025 (~56 kg MS/ha/día)**.
- **2026**: Los datos disponibles (hasta agosto) muestran tasas estables con una primavera aún en desarrollo.

---

### 💡 Insight principal
La tasa de crecimiento sigue un **patrón estacional muy marcado y consistente**, con picos en primavera-verano y mínimos en invierno. En los últimos años (2024–2025) se registran los **valores máximos históricos**, lo que podría indicar mejores condiciones climáticas, mejoras en la gestión forrajera o ambas.

<details><summary>Datos agregados que usó el agente</summary>

```
Fecha
2019-01-05    32.634220
2019-01-10    33.124981
2019-01-15    28.626802
2019-01-20    28.594679
2019-01-25    26.745306
2019-01-30    30.289549
2019-02-04    29.298846
2019-02-09    20.941042
2019-02-14    24.325209
2019-02-19    23.223019
2019-02-24    21.606467
2019-03-01    18.818955
2019-03-06    19.050900
2019-03-11    23.452580
2019-03-16    21.911447
2019-03-21    22.227011
2019-03-26    21.871880
2019-03-31    21.026547
2019-04-05    15.223959
2019-04-10    16.194613
2019-04-15    16.020979
2019-04-20    15.665204
2019-04-25    15.194023
2019-04-30     8.567474
2019-05-05     7.889260
2019-05-10     9.128336
2019-05-15     9.671704
2019-05-20    10.781885
2019-05-25     8.997362
... (529 filas más)
```

</details>

### 4. ¿Cómo se distribuyen las tasas de crecimiento en todo el establecimiento?

**Llamada(s) del agente** (reemplaza al gráfico):

```json
{
  "name": "histogram",
  "input": {
    "column": "Kg MS ha/día"
  }
}
```

**Respuesta del agente:**

## Distribución de las Tasas de Crecimiento en el Establecimiento

El histograma muestra la distribución de **117.753 registros** de tasa de crecimiento (Kg MS/ha/día) en todo el establecimiento. Aquí los hallazgos principales:

### 📊 Estadísticos clave

| Indicador | Valor |
|-----------|-------|
| **Media** | 20,8 kg MS/ha/día |
| **Mediana (P50)** | 16,2 kg MS/ha/día |
| **Mínimo** | 0,0 kg MS/ha/día |
| **Máximo** | 275,6 kg MS/ha/día |
| **P25** | 9,4 kg MS/ha/día |
| **P75** | 27,3 kg MS/ha/día |

### 🔍 Insights principales

1. **Distribución asimétrica hacia la derecha**: La mayoría de los registros se concentran en valores bajos-medios, con una cola larga hacia valores altos. La mediana (16,2) está bastante por debajo de la media (20,8), lo que confirma esta asimetría.

2. **El 50% central** de las observaciones cae entre **9,4 y 27,3 kg MS/ha/día**, lo que representa el rango más frecuente de productividad del establecimiento.

3. **Valores extremos**: Existen registros puntuales muy altos (hasta 275 kg MS/ha/día), probablemente asociados a pasturas de alta calidad en condiciones óptimas (primavera), que distorsionan la media hacia arriba.

4. **Importante masa en valores bajos**: Una porción relevante de los registros se acerca a 0 kg MS/ha/día, posiblemente correspondiente a períodos de invierno o lotes con campo natural degradado.

> 💡 **Recomendación**: Vale la pena estratificar esta distribución por **Estación** o **Recurso** para identificar qué está generando los extremos y dónde hay mayor variabilidad.

<details><summary>Datos agregados que usó el agente</summary>

```
count    117753.000000
mean         20.810311
std          16.849514
min           0.000000
25%           9.397003
50%          16.213117
75%          27.261622
max         275.594671
```

</details>

### 5. ¿Qué campo tiene el mejor rendimiento forrajero promedio?

**Llamada(s) del agente** (reemplaza al gráfico):

```json
{
  "name": "bar_chart",
  "input": {
    "x": "Campo",
    "y": "Kg MS ha/día",
    "agg": "mean"
  }
}
```

**Respuesta del agente:**

## 🏆 Campo con Mejor Rendimiento Forrajero Promedio

El gráfico muestra la **tasa de crecimiento media (kg MS/ha/día)** para cada campo del dataset. El podio de los campos con mayor rendimiento es:

| Posición | Campo | Kg MS/ha/día |
|----------|-------|-------------|
| 🥇 1° | **Shaw** | 30.55 |
| 🥈 2° | **4 Robles** | 29.21 |
| 🥉 3° | **El Fortín** | 28.66 |

### 🔍 Insights principales:

- **Shaw** lidera con **30.55 kg MS/ha/día**, un rendimiento notablemente superior al promedio general del dataset (~20.8 kg MS/ha/día).
- Los tres primeros campos superan los **28 kg MS/ha/día**, lo que los posiciona muy por encima de la mediana del conjunto.
- En el extremo opuesto, **Los Tojos** (13.87) y **La Candelaria** (14.58) son los de menor rendimiento, con casi la **mitad** de la productividad de Shaw.
- La variabilidad entre campos es muy amplia, lo que sugiere diferencias importantes en tipo de recurso forrajero, suelo y manejo entre establecimientos.

<details><summary>Datos agregados que usó el agente</summary>

```
Campo
4 Robles               29.205827
BASARRI                17.200978
Capandeguy             23.635272
El Fortin              28.655541
El Puesto              19.145437
El Recuerdo            23.852427
GRECIETTE              16.256888
LA CELINA              16.109630
LA FRANCIA             28.181199
LA JULI                15.192089
LA NICOLASA            17.492107
LA TIGRA               16.661083
LOS TOJOS              13.870070
La Candelaria          14.584885
La Higuera             16.491486
La Oración             15.207720
La Verónica            22.736389
Los Ombues             28.080766
Miramonte              23.778711
Montenegro             21.461520
Pichi Hue              22.213246
Quinigua               14.835126
RINCON DEL 18          17.458130
SAN BENITO             15.713668
SAN JOSÉ               17.828904
SAN MIGUEL             17.729769
SANTA ADELA            19.682791
SANTA ROSA DE TRINO    25.392612
San Luis               17.271909
... (3 filas más)
```

</details>

## B. Comparación entre campañas

### 6. ¿Cómo se comparan las tasas de crecimiento promedio entre campañas (2019–2026)?

**Llamada(s) del agente** (reemplaza al gráfico):

```json
{
  "name": "bar_chart",
  "input": {
    "x": "Anio",
    "y": "Kg MS ha/día",
    "agg": "mean",
    "date_from": "2019-01-01",
    "date_to": "2026-12-31"
  }
}
```

**Respuesta del agente:**

## Tasas de Crecimiento Promedio por Campaña (2019–2026) 📊

### Resultados

| Campaña | Kg MS ha/día |
|---------|-------------|
| 2019 | 15,9 |
| 2020 | 15,5 |
| 2021 | 18,9 |
| 2022 | 16,9 |
| 2023 | 17,7 |
| 2024 | 22,6 |
| **2025** | **28,1** ⬆️ |
| 2026 | 20,2 * |

*\* 2026 tiene datos parciales (año en curso).*

---

### 📌 Insights principales

1. **Tendencia alcista sostenida desde 2022**: Las campañas 2024 y 2025 muestran los valores más altos del período, con un salto notable respecto a los años anteriores.

2. **2025 es el mejor año registrado** con 28,1 kg MS/ha/día, superando en un **76%** al peor año (2020 con 15,5 kg MS/ha/día).

3. **2019–2022 son los años más bajos y estables** (rango 15,5–18,9), sugiriendo condiciones climáticas o de manejo más limitantes en ese período.

4. **2026 parece "bajo"** (20,2 kg MS/ha/día) pero es esperable: al ser un año incompleto, puede estar sesgado hacia meses con menor producción forrajera.

> ⚠️ *Recordá que estas tasas son promedios de todos los recursos y campos del CREA TAPALQUÉ II. Las variaciones entre lotes y tipos de pasturas pueden ser considerables.*

<details><summary>Datos agregados que usó el agente</summary>

```
Anio
2019    15.903328
2020    15.506645
2021    18.865087
2022    16.929034
2023    17.705826
2024    22.582062
2025    28.102144
2026    20.204939
```

</details>

### 7. ¿Qué campaña tuvo la mayor producción de materia seca acumulada?

**Llamada(s) del agente** (reemplaza al gráfico):

```json
{
  "name": "bar_chart",
  "input": {
    "x": "Anio",
    "y": "Kg MS ha/día",
    "agg": "sum"
  }
}
```

**Respuesta del agente:**

## 📊 Producción Acumulada de Materia Seca por Campaña

El gráfico muestra la **suma total de Kg MS ha/día** registrada en cada año/campaña del dataset.

### 🏆 Resultado principal:

| Posición | Campaña | MS Acumulada (Kg MS ha/día) |
|----------|---------|----------------------------|
| 🥇 1° | **2025** | **756.285** |
| 🥈 2° | **2026** | 437.397 |
| 🥉 3° | **2024** | 297.473 |
| 4° | 2023 | 249.263 |
| 5° | 2021 | 216.967 |

### 💡 Insights clave:

- **2025 es la campaña con mayor producción acumulada**, con **756.284 kg MS ha/día totales**, casi el **doble** que 2026, que ocupa el segundo lugar.
- Se observa una **tendencia creciente sostenida** desde 2019 hasta 2025, lo que podría reflejar expansión en la cantidad de lotes y campos monitoreados, mejoras productivas, o mayor cobertura de registros.
- Los valores de **2025 y 2026** deben interpretarse con cautela, ya que podrían estar influenciados por la **cantidad de registros cargados** y no necesariamente por mayor productividad por hectárea. Para un análisis más preciso, sería recomendable analizar el **promedio** en lugar de la suma.

<details><summary>Datos agregados que usó el agente</summary>

```
Anio
2019    127322.046245
2020    152988.560121
2021    216967.367152
2022    212781.032140
2023    249262.621621
2024    297473.496515
2025    756284.911444
2026    437396.529234
```

</details>

### 8. ¿El campo natural rindió mejor en la campaña 2023 que en la 2024?

**Llamada(s) del agente** (reemplaza al gráfico):

```json
{
  "name": "bar_chart",
  "input": {
    "x": "Anio",
    "y": "Kg MS ha/día",
    "agg": "mean",
    "filter_col": "Recurso",
    "filter_val": "Campo natural"
  }
}
```

**Respuesta del agente:**

## Campo Natural: Campaña 2023 vs. 2024 🌿

El gráfico muestra la **tasa de crecimiento promedio del Campo Natural** por año. La respuesta es clara:

| Campaña | Kg MS/ha/día |
|---------|-------------|
| **2023** | 14,70 |
| **2024** | 18,54 |

**No, el campo natural rindió mejor en 2024 que en 2023.** La campaña 2024 superó a la 2023 en un **+26%** (18,5 vs. 14,7 kg MS/ha/día), marcando además uno de los mejores desempeños del período analizado, solo superado por 2025 (22,0 kg MS/ha/día).

> 📌 El año 2023 estuvo por debajo del promedio histórico del período (≈ 16 kg MS/ha/día), mientras que 2024 lo superó claramente.

<details><summary>Datos agregados que usó el agente</summary>

```
Anio
2019    15.222079
2020    14.452275
2021    16.690224
2022    14.487779
2023    14.697983
2024    18.535122
2025    22.010969
2026    13.599368
```

</details>

### 9. Comparar el rendimiento de las pasturas consociadas entre campañas.

**Llamada(s) del agente** (reemplaza al gráfico):

```json
{
  "name": "bar_chart",
  "input": {
    "x": "Anio",
    "y": "Kg MS ha/día",
    "agg": "mean",
    "filter_col": "Recurso",
    "filter_val": "Pastura consociada"
  }
}
```

**Respuesta del agente:**

## Rendimiento de Pasturas Consociadas por Campaña 📊

El gráfico muestra la **tasa de crecimiento promedio (kg MS/ha/día)** de las pasturas consociadas para cada año calendario (campaña).

### Principales hallazgos:

| Campaña | Kg MS/ha/día | Variación vs anterior |
|---------|-------------|----------------------|
| 2019 | 7.5 | — (base) |
| 2020 | 17.5 | +132% ↑ |
| 2021 | 26.2 | +50% ↑ |
| 2022 | 23.9 | -9% ↓ |
| 2023 | 24.3 | +2% → |
| 2024 | 29.4 | +21% ↑ |
| 2025 | **33.6** | +14% ↑ ⭐ |
| 2026 | 20.7 | -38% ↓ |

### 🔍 Insights clave:

1. **Tendencia ascendente sostenida (2019–2025):** El rendimiento creció más de **4 veces** desde 2019 (7,5) hasta 2025 (33,6 kg MS/ha/día), lo que puede reflejar mejoras en manejo, implantación de nuevas pasturas o condiciones climáticas más favorables.
2. **2025 es el mejor año registrado** con 33,6 kg MS/ha/día, marcando el pico histórico de la serie.
3. **2022 y 2026 son los únicos años con caída**, siendo la de 2026 la más pronunciada (-38%), aunque cabe considerar que 2026 aún podría tener datos incompletos al ser el año en curso.
4. **La campaña 2019 fue atípicamente baja**, posiblemente por ser el inicio del registro o por condiciones desfavorables.

<details><summary>Datos agregados que usó el agente</summary>

```
Anio
2019     7.543977
2020    17.480866
2021    26.204495
2022    23.927036
2023    24.339945
2024    29.449581
2025    33.559259
2026    20.664026
```

</details>

## C. Impacto de sequía

### 11. ¿Cómo impactó la sequía de 2022/2023 en el crecimiento del campo natural?

**Llamada(s) del agente** (reemplaza al gráfico):

```json
{
  "name": "line_chart",
  "input": {
    "x": "Fecha",
    "y": "Kg MS ha/día",
    "agg": "mean",
    "filter_col": "Recurso",
    "filter_val": "Campo natural",
    "date_from": "2021-01-01",
    "date_to": "2024-12-31"
  }
}
```

**Respuesta del agente:**

## 🌾 Impacto de la Sequía 2022/2023 en el Campo Natural

El gráfico de línea muestra la evolución quincenal de la tasa de crecimiento promedio (kg MS/ha/día) del **Campo natural** entre 2021 y 2024.

---

### 📉 Hallazgos principales

| Período | Pico primaveral (Oct–Nov) | Invierno mínimo |
|---|---|---|
| **2021** (año base) | ~30–37 kg MS/ha/día | ~4–7 kg MS/ha/día |
| **2022** (inicio sequía) | **~10–24 kg MS/ha/día** ⬇️ | **~3–5 kg MS/ha/día** ⬇️ |
| **2023** (sequía activa) | **~14–31 kg MS/ha/día** ⬇️ | **~2–7 kg MS/ha/día** ⬇️ |
| **2024** (recuperación) | ~19–43 kg MS/ha/día ⬆️ | ~2–7 kg MS/ha/día |

---

### 🔍 Análisis del impacto

1. **El impacto más severo se observó en 2022**, especialmente en la **primavera/verano**: los picos de octubre–noviembre fueron hasta un **50% menores** que en 2021, con valores que apenas superaron los 10–13 kg MS/ha/día en octubre (vs. 27–30 en 2021).

2. **Los inviernos de 2022 y 2023** registraron mínimos extremos, con tasas que cayeron a valores cercanos a **2–4 kg MS/ha/día** en julio, confirmando la falta de agua disponible incluso en la estación fría.

3. **La primavera 2022 fue la más afectada**: la ausencia de lluvias suprimió el rebrote primaveral típico del campo natural, que es su principal período de acumulación de MS.

4. **La recuperación es evidente a partir de finales de 2023**, con los picos primaverales volviendo a niveles superiores a los de 2021, alcanzando en 2024 valores de **~43 kg MS/ha/día** en noviembre, los más altos del período analizado.

> ⚠️ **Conclusión**: La sequía 2022/2023 generó una reducción del crecimiento del campo natural de entre **40% y 60%** en los momentos más críticos (primavera), con recuperación sostenida desde fines de 2023 en adelante.

<details><summary>Datos agregados que usó el agente</summary>

```
Fecha
2021-01-04    13.163425
2021-01-09    12.395050
2021-01-14    20.773860
2021-01-19    23.908663
2021-01-24    24.927518
2021-01-29    26.656752
2021-02-03    22.296250
2021-02-08    20.531228
2021-02-13    16.512771
2021-02-18    22.274172
2021-02-23    21.720937
2021-02-28    17.640921
2021-03-05    13.503940
2021-03-10    14.328722
2021-03-15    10.704544
2021-03-20    12.441258
2021-03-25    15.207061
2021-03-30    19.525499
2021-04-04    11.959529
2021-04-09    17.919025
2021-04-14    18.415895
2021-04-19    15.692510
2021-04-24    15.526431
2021-04-29    18.879113
2021-05-04    10.228645
2021-05-09    13.142219
2021-05-14    10.012868
2021-05-19     9.813948
2021-05-24     9.216976
... (263 filas más)
```

</details>

## D. Soporte animal

### 15. ¿Cuántos animales soporta el conjunto de lotes de campo natural en la campaña 2023?

**Llamada(s) del agente** (reemplaza al gráfico):

```json
{
  "name": "soporte_animal",
  "input": {
    "filter_col": "Recurso",
    "filter_val": "Campo natural",
    "date_from": "2023-01-01",
    "date_to": "2023-12-31"
  }
}
```

**Respuesta del agente:**

## 🐄 Soporte Animal — Campo Natural | Campaña 2023

### Resultado principal

| Indicador | Valor |
|---|---|
| **EV totales soportadas** | **17.015 EV** |
| **EV/ha promedio ponderado** | **1,78 EV/ha** |
| **Ración utilizada** | 8,0 kg MS/día por EV |

---

### ¿Qué nos dice el dato?

El conjunto de **todos los lotes de campo natural** registrados en la campaña 2023 tiene capacidad potencial para sostener aproximadamente **17.015 Equivalentes Vaca (EV)**, distribuidos a una carga media de **1,78 EV/ha**.

La variabilidad entre lotes es notable:
- 🔼 **Lotes de mayor carga**: *bajos 27-28* (3,5 EV/ha), *24bajos* (3,1 EV/ha), *E2* (2,9 EV/ha), *CV 2S* (2,9 EV/ha)
- 🔽 **Lotes de menor carga**: *LT 10 A* (0,84 EV/ha), *San Carlos* (0,92 EV/ha), *3bajo* (0,90 EV/ha)

Esta diferencia refleja la heterogeneidad productiva típica del campo natural, influenciada por posición topográfica (lomas vs. bajos), condición del pastizal y manejo histórico.

---

> ⚠️ **Importante:** Esta es una estimación de **capacidad potencial máxima**. No descuenta pérdidas por pisoteo, rechazo ni limitaciones por calidad nutritiva. Para una recomendación de carga real, se debe aplicar un factor de eficiencia de cosecha (típicamente 50–70%).

<details><summary>Datos agregados que usó el agente</summary>

```
Ración usada: 8.0 kg MS/día por EV
EV total del conjunto: 17014.8
EV/ha promedio ponderado: 1.78

Detalle por lote:
                                      ev_soportados  ev_por_ha
Lote                                                          
1 Lote                                   147.210521   1.828702
10                                        61.739437   1.598225
10c                                       67.852495   1.860267
11                                        36.663532   1.036278
11 Sur                                    62.194903   2.312078
11B                                      360.493752   1.737487
12B                                      208.522390   1.903792
12b                                       30.762233   1.588007
12bajo                                    10.492914   1.402796
13                                       190.737436   1.456122
14                                        94.341254   1.131869
16                                        72.836415   0.886088
16bajo                                    18.658439   2.818495
16e                                       35.678673   2.086887
17                                       277.461206   1.662539
17b                                       17.348800   2.379351
18                                       190.383514   1.367010
19                                       153.470576   1.713606
19D                                      561.679244   1.689312
19E                                      561.473366   1.689455
19F                                      175.058429   1.904051
19G                                      243.423313   1.799404
1B                                       158.371197   1.383275
... (119 filas más)
```

</details>

## E. Demanda animal y raciones

### 17. ¿Cuánta materia seca produce por día el campo natural para alimentar al rodeo?

**Llamada(s) del agente** (reemplaza al gráfico):

```json
{
  "name": "bar_chart",
  "input": {
    "x": "Anio",
    "y": "Kg MS ha/día",
    "agg": "mean",
    "filter_col": "Recurso",
    "filter_val": "Campo natural"
  }
}
```

**Respuesta del agente:**

_(El agente generó el gráfico; no devolvió texto explicativo: Claude no devolvió texto en la explicación.)_

<details><summary>Datos agregados que usó el agente</summary>

```
Anio
2019    15.222079
2020    14.452275
2021    16.690224
2022    14.487779
2023    14.697983
2024    18.535122
2025    22.010969
2026    13.599368
```

</details>

## F. Estacionalidad y composición

### 19. ¿Cómo varía la tasa de crecimiento según la estación del año?

**Llamada(s) del agente** (reemplaza al gráfico):

```json
{
  "name": "bar_chart",
  "input": {
    "x": "Estacion",
    "y": "Kg MS ha/día",
    "agg": "mean"
  }
}
```

**Respuesta del agente:**

## 🌱 Tasa de Crecimiento por Estación del Año

### Resultados (Kg MS/ha/día):

| Estación | Tasa (Kg MS/ha/día) | Relación vs. Invierno |
|-----------|----------------------|------------------------|
| 🌸 **Primavera** | **27.6** | **+155%** |
| ☀️ **Verano** | **24.0** | +121% |
| 🍂 **Otoño** | **19.7** | +82% |
| ❄️ **Invierno** | **10.8** | — (base) |

---

### 📊 Principales Hallazgos:

1. **Primavera es el pico productivo** con 27.6 Kg MS/ha/día, la estación más favorable para el crecimiento forrajero, impulsada por temperatura, luz y humedad óptimas.

2. **Verano se mantiene alto** (24.0 Kg MS/ha/día), aunque levemente por debajo de primavera, posiblemente por estrés hídrico en algunos recursos.

3. **Otoño muestra producción intermedia** (19.7 Kg MS/ha/día), sostenida por recursos como pasturas de festuca y agropiro que tienen su segundo pico otoñal.

4. **Invierno es la estación crítica**: con solo 10.8 Kg MS/ha/día, representa menos de la mitad de la producción primaveral. Es el principal **cuello de botella forrajero** del sistema y donde la planificación de reservas resulta fundamental. 🚨

<details><summary>Datos agregados que usó el agente</summary>

```
Estacion
Invierno     10.849418
Otoño        19.706795
Primavera    27.644276
Verano       24.048196
```

</details>

### 20. ¿Qué proporción de la superficie total corresponde a cada tipo de recurso?

**Llamada(s) del agente** (reemplaza al gráfico):

```json
{
  "name": "pie_chart",
  "input": {
    "category": "Recurso",
    "value": "Superficie ha",
    "agg": "sum"
  }
}
```

**Respuesta del agente:**

## 🌿 Proporción de Superficie por Tipo de Recurso

El gráfico de torta muestra claramente el **dominio absoluto del Campo Natural**, que concentra la gran mayoría de la superficie. Aquí el detalle con los porcentajes:

| Recurso | Superficie (ha·días) | % del Total |
|---|---|---|
| 🟢 **Campo natural** | 6.169.676 | **72,5%** |
| 🔵 Pastura consociada | 897.082 | **10,5%** |
| 🟡 Promoción de raigrás | 523.881 | **6,2%** |
| 🟠 Pastura de festuca | 448.151 | **5,3%** |
| 🟣 Pastura agropiro y festuca | 209.909 | **2,5%** |
| 🔴 Pastura base alfalfa | 156.123 | **1,8%** |
| ⚪ Pastura de agropiro | 142.979 | **1,7%** |
| 🟤 Verdeos (varios) | ~154.000 | **~1,8%** |

---

### 📌 Insights principales

1. **El Campo Natural domina con el 72,5%** de la superficie total acumulada, siendo la base forrajera del sistema.
2. Las **pasturas consociadas** son el segundo recurso más relevante (10,5%), reflejando una base de mejoramiento.
3. La **promoción de raigrás** (6,2%) y la **festuca** (5,3%) completan el núcleo forrajero, mostrando diversificación dentro de las pasturas mejoradas.
4. Los **verdeos y silos** representan apenas un ~2% de la superficie, siendo recursos de uso puntual y estacional.

<details><summary>Datos agregados que usó el agente</summary>

```
Recurso
Campo natural                     6.169676e+06
Pastura base alfalfa              1.561233e+05
Pastura consociada                8.970823e+05
Pastura de agropiro               1.429791e+05
Pastura de agropiro y festuca     2.099088e+05
Pastura de festuca                4.481514e+05
Promocion de raigras              5.238809e+05
Promocion intensiva de raigras    1.114434e+04
Silo de maiz                      1.843058e+03
Verdeo de avena                   5.772622e+04
Verdeo de invierno                5.918380e+04
Verdeo de maiz                    7.584306e+04
Verdeo de raigras                 1.121000e+03
Verdeo de sorgo                   7.022387e+03
Verdeo de triticale               7.014314e+03
Verdeo de verano                  4.037000e+03
```

</details>
