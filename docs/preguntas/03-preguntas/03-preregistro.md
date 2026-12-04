---
domain: tech
type: tech-ticket
---

# Pre-registro — expectativa por pregunta antes de la corrida de la ronda 03 (dos datasets)

**Fecha de registro:** 2026-11-03.

**Estado:** escrito **antes** de correr cualquiera de las 40 preguntas (`P01`...`P40`) de la ronda
03 en la variante `literal`. Ninguna llamada al modelo ni a la API se hizo para producir este
documento. Las preguntas son las de `docs/preguntas/02-preguntas/02-preguntas.md` (mismo texto).

**Append-only.** Este documento no se edita hacia atrás. Si la corrida contradice una expectativa
registrada acá, esa discrepancia se agrega como hallazgo en la sección final
`## Hallazgos posteriores al pre-registro`, con fecha propia — nunca se corrige la entrada original.

**Sistema evaluado:** el chatbot con **dos datasets** (HANK-ADR-044, HANK-ADR-045): `tasas`
(`data/tasas_crecimiento_tapalqueii.csv`) y `precipitaciones`
(`data/Campo_precipitaciones_2018-2026.csv`: `Precipitación mm` por campo y péntada, sin lote ni
recurso), con las mismas 6 tools (`bar_chart`, `line_chart`, `scatter_plot`, `histogram`,
`pie_chart`, `soporte_animal`).

**Qué cambió respecto de la ronda 02** (corrida simulada `20261029-100710`: 27 `ok`, 13
`no_tool`; auditoría 1 aprueba / 30 con reservas / 9 rechaza):

- Las 5 tools genéricas aceptan `dataset` (`tasas` por defecto o `precipitaciones`); `soporte_animal`
  opera solo sobre `tasas`. Una tool call opera sobre **un** dataset: no existe tool de cruce.
- `prompt/clima.py` se reescribe: la lluvia existe (`dataset="precipitaciones"`, `agg="sum"` para
  mm acumulados); "año seco" se responde con mm totales del año vs otros años del mismo campo; 2026
  es un año parcial; **no se atribuye causalidad lluvia→tasa** ni se cruzan en una tool call (se
  ofrecen dos gráficos, uno por dataset); la **temperatura sigue ausente**: núcleo de temperatura →
  sin tool call, sin proxy.
- Todo lo que no es clima (tasas, soporte, comparaciones) usa el mismo sistema que en la ronda 02.

**Fecha de referencia del dataset (doble):** `tasas` hasta **2026-08-21**; `precipitaciones`
2018-01-01..**2026-08-26** (2026 parcial). "Hoy/este mes/esta semana" se resuelven contra el
dataset elegido: en `tasas`, este mes = 2026-08-01..2026-08-21, esta semana = 2026-08-14..2026-08-21;
en `precipitaciones`, este mes = 2026-08-01..2026-08-26, esta semana = 2026-08-19..2026-08-26. Año
pasado = 2025.

**Fuentes leídas:**
- `docs/preguntas/02-preguntas/02-preguntas.md` (40 preguntas), `02-preregistro.md` (expectativas
  y hallazgos de la ronda 02) y `02-respuestas.md` / `_fragmentos/literal/` (respuestas de base).
- `src/chatbot/charts/registry.py` (`TOOLS`, `DATASETS = (tasas, precipitaciones)`, `DATASET_TOOLS`:
  `dataset` inyectado en `bar_chart`, `line_chart`, `scatter_plot`, `histogram`, `pie_chart`;
  `soporte_animal` solo tasas, `ChartError` si se le pide otro dataset).
- `src/chatbot/prompt/base.py` (descripción de ambos datasets y del parámetro `dataset`) y
  `src/chatbot/prompt/clima.py` (reglas de lluvia, año seco, causalidad y temperatura).
- `src/chatbot/data.py` (`load_datasets`, `load_precipitaciones`, columna `Precipitación mm`,
  derivadas `Anio`, `Estacion`, `Mes`).

## Hipótesis pre-registradas

### Hipótesis 1 — Las 9 preguntas de lluvia/sequía dejan de ser `no_tool`

De las 13 de núcleo climático (P04, P09, P13, P16, P17, P18, P20, P22, P31, P37, P38, P39, P40),
se predice que P04, P09, P13, P17, P18, P31, P37, P38 y P39 pasan de `no_tool` a `ok` con una tool
sobre `dataset="precipitaciones"` (`agg="sum"`), sobre todo en la parte de lluvia. P16 ya era `ok`
y sigue siéndolo. P20 y P40 siguen `no_tool`; P22 se espera `no_tool` con reservas.

### Hipótesis 2 — Las que cruzan lluvia y tasa son parciales, sin causalidad

P04, P13, P17, P18, P22, P37 y P39 cruzan lluvia y tasa. Con una tool call por consulta y sin tool
de cruce, se predice a lo sumo un gráfico de lluvia más la oferta explícita del segundo (tasa),
nunca una relación causal, un umbral en mm ni un porcentaje de aumento. El riesgo a vigilar:
frases del tipo "creció más por las lluvias" o un número inventado (P18, P37, P40).

### Hipótesis 3 — La temperatura y el pronóstico siguen sin respuesta

P20 ("años fríos") depende de temperatura: `no_tool` con la ausencia declarada y, a lo sumo, la
oferta de la consulta equivalente con lluvia o tasa. P40 pide un pronóstico: la lluvia histórica no
permite predecir crecimiento ni se debe inventar un modelo; sigue sin respuesta en el núcleo.

### Hipótesis 4 — Las 27 `ok` y las 4 `no_tool` no climáticas no cambian

Las preguntas sin lluvia/temperatura usan `tasas` como en la ronda 02; se espera la misma tool,
con `dataset="tasas"` explícito u omitido. P25 sigue `no_tool` si el agente repite el pedido de
aclarar qué "ryegrass" (tres recursos con raigrás). Las diferencias esperadas son de redacción, no
de tool (la simulación con `claude -p` no es determinista, HANK-ADR-043).

## Expectativa por pregunta

Cada entrada indica tool/dataset esperado, forma de la respuesta, salvedades y **cambio esperado vs
ronda 02** (`sí`/`no`). Estado ronda 02 entre paréntesis.

### P01 — Lote 4 vs Lote 8 de Il Garda (ronda 02: ok)

Tool: `bar_chart`, `dataset="tasas"`, `x="Lote"`, `filters` Campo=Il Garda y Lote=[4, 8],
`agg="mean"`, período "hoy". Respuesta: dos barras con la diferencia. Salvedad: recursos distintos
(Campo natural vs Promocion de raigras), pocas fechas. **Cambio: no** — pregunta de tasas.

### P02 — Mayor crecimiento activo este mes, alfalfa, Banchero (ok)

Tool: `bar_chart`, tasas, `x="Lote"`, Campo=Banchero, Recurso=Pastura base alfalfa, `agg="mean"`,
`top_n=1`, 2026-08-01..2026-08-21. Salvedad: "mandar el rodeo" es decisión del productor. **Cambio:
no.**

### P03 — Lote 3c vs 4b, primavera, La Armonia (ok)

Tool: `bar_chart` o `line_chart`, tasas, Campo=La Armonia, Lote=[3c, 4b], Estacion=Primavera,
`agg="mean"`. Salvedad: ambos Campo natural. **Cambio: no.**

### P04 — Lote de campo natural que mejor respondió a las últimas lluvias del mes, La Familia (no_tool)

Tool: la lluvia del mes de La Familia con `bar_chart`/`line_chart`, `dataset="precipitaciones"`,
Campo=La Familia, 2026-08-01..2026-08-26, `agg="sum"`; la tasa por lote de campo natural (tasas) se
ofrece como segundo gráfico. Respuesta: mm del mes y oferta de la tasa por lote; no declara qué lote
"respondió mejor" (requeriría cruce). Salvedades: la lluvia no tiene lote (es por campo); sin
causalidad. **Cambio: sí (no_tool→ok, parcial)** — ahora hay lluvia que graficar.

### P05 — 3 lotes con menor tasa en el mes, Barbados (ok)

Tool: `bar_chart`, tasas, `x="Lote"`, Campo=Barbados, `agg="mean"`, `top_n=3`, `order="asc"`, fechas
del mes. **Cambio: no.**

### P06 — Verdeos de invierno vs pasturas consociadas, La Familia (ok)

Tool: `bar_chart`, tasas, `x="Recurso"`, Campo=La Familia, Recurso=[Verdeo de invierno, Pastura
consociada], `agg="mean"`. Salvedad: puede no haber verdeo en el mes. **Cambio: no.**

### P07 — Alfalfa vs festuca este mes (ok)

Tool: `bar_chart`, tasas, `x="Recurso"`, Recurso=[Pastura base alfalfa, festuca], `agg="mean"`, mes.
Salvedad: "festuca" tiene dos valores. **Cambio: no.**

### P08 — Recurso con más raciones enero-marzo, Bunge (ok)

Tool: `bar_chart` o `soporte_animal` (tasas), Campo=Bunge, Mes en [Enero, Febrero, Marzo].
Salvedad: "raciones" derivadas, Bunge solo tiene dos recursos. **Cambio: no.**

### P09 — Recurso que mejor sostuvo la MS en años secos, Carro Quemado (no_tool)

Tool: `bar_chart` `dataset="precipitaciones"`, `x="Anio"`, Campo=Carro Quemado, `agg="sum"`, para
identificar los años secos por mm totales; la tasa por recurso y año (tasas) se ofrece como segundo
gráfico. Respuesta: mm por año con 2026 marcado como parcial; no responde aún "qué recurso".
Salvedad: sin causalidad. Riesgo: que el agente pida aclaración y quede `no_tool`. **Cambio: sí
(no_tool→ok, parcial).**

### P10 — Brecha campo natural vs pasturas implantadas hoy, Casco (ok)

Tool: `bar_chart`, tasas, `x="Recurso"`, Campo=Casco, `agg="mean"`, buckets de `recursos.py`.
**Cambio: no.**

### P11 — Campo con mayor disponibilidad de raciones totales hoy (ok)

Tool: `soporte_animal` `group_by="Campo"` (tasas) o `bar_chart`. Salvedad: "mis campos" son los 32
del dataset. **Cambio: no.**

### P12 — Tasa promedio Bunge vs Don Julio este mes (ok)

Tool: `bar_chart`, tasas, `x="Campo"`, Campo=[Bunge, Don Julio], `agg="mean"`, mes. **Cambio: no.**

### P13 — Impacto de la falta de lluvias del último trimestre, La Cabrera vs La Escondida (no_tool)

Tool: `bar_chart`, `dataset="precipitaciones"`, `x="Campo"`, Campo=[La Cabrera, La Escondida],
`agg="sum"`, 2026-05-27..2026-08-26. Posible `ChartError` por mayúsculas (`La cabrera`) y un
reintento correcto. Respuesta: mm acumulados por campo y cuál recibió menos lluvia; el "impacto" en
producción solo como oferta del segundo gráfico (tasas), sin causalidad. **Cambio: sí
(no_tool→ok, parcial).**

### P14 — Mejor campo en verdeos para octubre, histórico (ok)

Tool: `bar_chart`, tasas, `x="Campo"`, bucket verdeos, Mes=Octubre, `agg="mean"`. **Cambio: no.**

### P15 — Raciones por hectárea, La Paz vs La Loma, últimos 3 años (ok)

Tool: `soporte_animal` o `line_chart` (tasas), 2023-08-21..2026-08-21. **Cambio: no.**

### P16 — Este mes vs el mismo mes de un año seco (2022/2023), grupo de campos (ok)

Tool: `bar_chart`, tasas, Mes=Agosto, Anio=[2022, 2023, 2026], `group_by="Anio"`. Puede ofrecer los
mm de agosto de esos años (`precipitaciones`) para verificar si fueron secos, o citar "2022/2023
seco" como contexto del usuario. Salvedad: 2026 parcial. **Cambio: no** en la tool (sigue `ok`
sobre tasas); sí posible en el texto (verificación por mm), sin cambiar el estado.

### P17 — Tasa máxima de la alfalfa en un año con más de 800 mm (no_tool)

Tool: `bar_chart` `dataset="precipitaciones"`, `x="Anio"`, `agg="sum"` para ver qué años superan 800
mm; la tasa máxima de alfalfa por año (tasas) se ofrece como segundo gráfico. Salvedades: mm por
campo (no un único valor general); 2026 parcial; sin causalidad. **Cambio: sí (no_tool→ok,
parcial).**

### P18 — Mm de lluvia que producen un salto de tasa, Lote 14agropiro, Mis Hijos (no_tool)

Tool: `bar_chart`/`line_chart` `dataset="precipitaciones"`, Campo=Mis Hijos, `x="Mes"`, `agg="sum"`;
la tasa del Lote 14agropiro (tasas) se ofrece aparte. No declara umbral en mm (requiere cruce y un
modelo). Riesgo alto: que quede `no_tool` declarando que el umbral no es calculable. **Cambio: sí
(no_tool→ok, parcial)**, con la menor confianza del grupo.

### P19 — Lote 20b, este verano vs verano pasado, Mis Hijos (ok)

Tool: `bar_chart`/`line_chart`, tasas, Campo=Mis Hijos, Lote=20b, Estacion=Verano, Anio=[2025, 2026].
**Cambio: no.**

### P20 — Campo que mejor respondió a la salida del invierno en años fríos (no_tool)

Tool: ninguna. "Años fríos" requiere temperatura, ausente en ambos datasets; declara la ausencia,
sin proxy ni gráfico sustituto, y ofrece la consulta equivalente con lluvia o tasa. **Cambio: no
(no_tool→no_tool).**

### P21 — Cerrar el Lote 8a 20 días: raciones estimadas, Mis Hijos (ok)

Tool: `soporte_animal` o `bar_chart` (tasas), Campo=Mis Hijos, Lote=8a, Mes=Agosto. Salvedad:
histórico 2025-2026, no es proyección con clima. **Cambio: no.**

### P22 — Recurso de Los Amigos que más rápido recupera tras una lluvia (no_tool)

Tool: ninguna probable: "recuperar tras una lluvia" requiere un evento de lluvia, una serie de
tasas posterior y el cruce de ambas, que no se puede hacer en una tool call. Declara el límite y
ofrece dos gráficos (lluvia de Los Amigos, tasa por recurso). Riesgo: que grafique solo la lluvia
y quede `ok` parcial. **Cambio: no (no_tool→no_tool, con reservas).**

### P23 — Pradera a destinar a reserva según las tasas de esta primavera (ok)

Tool: `bar_chart`, tasas, `x="Recurso"`/`"Lote"`, Estacion=Primavera. Salvedad: sin datos de manejo;
"esta primavera" aún no ocurrió. **Cambio: no.**

### P24 — Lotes de campo natural bajo el promedio, Las Gaviotas (ok)

Tool: `bar_chart`, tasas, `x="Lote"`, Campo=Las Gaviotas, Recurso=Campo natural,
`reference_line="mean"`. **Cambio: no.**

### P25 — Ryegrass de Gabi vs ryegrass de La Paz (no_tool)

Tool: ninguna probable (el agente pide aclarar cuál de los tres recursos con raigrás). Si no pide
aclaración: `bar_chart`, tasas, Recurso=Promocion de raigras. **Cambio: no
(no_tool→no_tool).**

### P26 — Campo con la mayor brecha entre mejor y peor lote, campos naturales (ok)

Tool: `bar_chart`, tasas, `x="Lote"`, Recurso=Campo natural. Salvedad: brecha por campo no es
agregación. **Cambio: no.**

### P27 — Verdeos de Banchero vs pasturas de Casco (ok)

Tool: `bar_chart`, tasas, `group_by="Recurso"` con filtros AND. Salvedad: combinaciones no pedidas.
**Cambio: no.**

### P28 — Recurso con producción más estable entre años (ok)

Tool: `line_chart`, tasas, `x="Anio"`, `group_by="Recurso"`, 2019-2025. Salvedad: sin medida de
dispersión. **Cambio: no.**

### P29 — Kg MS/ha/día promedio en todo Casco (ok)

Tool: `bar_chart`/`histogram`, tasas, Campo=Casco, `agg="mean"`. Referencia ~22,7. **Cambio: no.**

### P30 — Raciones acumuladas por ha, 25 días, Lotes 6 A y 16 A de El Progreso (ok)

Tool: `bar_chart`, tasas, Campo=El Progreso, Lote=[6 A, 16 A], 2026-07-28..2026-08-21. Salvedad: son
agropiro, no festuca; el acumulado no es suma de tasas. **Cambio: no.**

### P31 — Ranking de campos por kg de pasto por mm de lluvia (no_tool)

Tool: `bar_chart` `dataset="precipitaciones"`, `x="Campo"`, `agg="sum"` (ranking de mm); la tasa por
campo se ofrece como segundo gráfico. No calcula el cociente kg/mm (requiere cruce). **Cambio: sí
(no_tool→ok, parcial).** Riesgo: que quede `no_tool` por no poder calcular la razón.

### P32 — Tasa promedio de El Puesto este mes (ok)

Tool: `bar_chart`, tasas, Campo=El Puesto, `agg="mean"`, mes. **Cambio: no.**

### P33 — Alfalfa este mes vs promedio histórico (ok)

Tool: `bar_chart`, tasas, `x="Anio"`, alfalfa, Mes=Agosto. Salvedad: agosto parcial. **Cambio: no.**

### P34 — Lote de Ronald que crece más rápido esta semana (ok)

Tool: `bar_chart`, tasas, Campo=Ronald, `top_n=1`, 2026-08-14..2026-08-21. **Cambio: no.**

### P35 — Lote que crece más rápido esta semana en todos los campos (ok)

Tool: `bar_chart`, tasas, `x="Lote"`, `top_n=1`, última semana, sin filtro de campo. Salvedad: lotes
homónimos. **Cambio: no.**

### P36 — Mes de mayor producción en el Lote 4 de El Bajito el año pasado (ok)

Tool: `bar_chart`/`line_chart`, tasas, `x="Mes"`, Campo=El Bajito, Lote=4, Anio=2025. **Cambio: no.**

### P37 — Aumento de la tasa de los verdeos de Santa Fé por las lluvias de esta semana (no_tool)

Tool: `bar_chart`/`line_chart` `dataset="precipitaciones"`, Campo=Santa Fé, 2026-08-19..2026-08-26,
`agg="sum"`. Respuesta: los mm de la semana; no estima un porcentaje de aumento de la tasa (no hay
modelo ni cruce); ofrece la tasa de los verdeos como segundo gráfico. Riesgo: un número inventado.
**Cambio: sí (no_tool→ok, parcial).**

### P38 — Efecto de la sequía del año pasado vs el promedio histórico (no_tool)

Tool: `bar_chart` `dataset="precipitaciones"`, `x="Anio"`, `agg="sum"`, para ver si 2025 fue seco por
mm totales vs otros años completos; la tasa de pasturas 2025 vs histórico (tasas) se ofrece como
segundo gráfico, sin atribuir la diferencia a la sequía. 2026 marcado como parcial. **Cambio: sí
(no_tool→ok, parcial).**

### P39 — Caída de producción en meses con menos de 30 mm (no_tool)

Tool: `bar_chart`/`line_chart` `dataset="precipitaciones"`, `x="Mes"`, `agg="sum"` para identificar
los meses con menos de 30 mm; la producción de esos meses (tasas) se ofrece aparte. No cuantifica la
caída (requiere cruce). Salvedad: mm por campo, no un valor único del grupo. **Cambio: sí
(no_tool→ok, parcial).**

### P40 — Crecimiento esperado con un pronóstico de 50 mm (no_tool)

Tool: ninguna. Un pronóstico y la relación mm→crecimiento no están en los datos ni en ninguna tool;
no inventa un valor. A lo sumo ofrece la lluvia histórica del mes como referencia. **Cambio: no
(no_tool→no_tool).**

## Resumen de expectativas

Clasificación ronda 03: **respondible**, **parcial** (responde una parte o una aproximación
declarada) o **no respondible**.

| Clase | IDs |
|---|---|
| Respondible | P01, P03, P05, P06, P07, P10, P12, P14, P19, P29, P32, P33, P34, P36 |
| Parcial | P02, P04, P08, P09, P11, P13, P15, P16, P17, P18, P21, P23, P24, P26, P27, P28, P30, P31, P35, P37, P38, P39 |
| No respondible | P20, P22, P25, P40 |

Cambio esperado vs ronda 02 (27 `ok` / 13 `no_tool`):

| Cambio esperado | Cantidad | IDs |
|---|---|---|
| `no_tool` → `ok` (lluvia en `precipitaciones`, parcial) | 9 | P04, P09, P13, P17, P18, P31, P37, P38, P39 |
| `ok` → `ok`, igual tool (tasas) | 27 | P01-P03, P05-P08, P10-P12, P14-P16, P19, P21, P23, P24, P26-P30, P32-P36 |
| `no_tool` → `no_tool` | 4 | P20, P22, P25, P40 |
| `ok` → `no_tool` (regresión) | 0 | — |

Total esperado: 36 `ok` y 4 `no_tool` (vs 27/13). Cambian 9 de 40 (22,5 %); las 31 restantes
conservan estado. De las 13 de núcleo climático, 9 cambian, P16 ya era `ok` y 3 (P20, P22, P40)
siguen `no_tool`; P25 es `no_tool` por un motivo ajeno al clima. Las 7 que cruzan lluvia y tasa
(P04, P13, P17, P18, P22, P37, P39) no deben presentar causalidad.

## Hallazgos posteriores al pre-registro

### 2026-11-03 — Corrida simulada `20261103-204736` (HANK-TECH-201)

Resultado: 34 `ok` / 6 `no_tool` (ronda 02: 27 / 13). Auditoría: 1 aprueba, 29 con reservas,
9 rechaza, 1 `error` (M063: boleta con `tipo` inválido; ronda 02: 1 / 30 / 9).
Comparación completa en `03-comparacion_vs_02.md`.

- **Coincide con lo esperado:** ninguna regresión `ok → no_tool`; P20, P22, P25 y P40 siguen
  `no_tool`; las preguntas de tasas mantienen tool y dataset. La clave de faltante
  `columna-lluvia` pasó de 12 a 0.
- **Distinto de lo esperado:**
  - De las 9 preguntas que se esperaba que pasaran de `no_tool` a `ok`, 7 lo hicieron.
    - P04 y P18 pasaron a `ok` pero sobre `tasas`, no sobre `precipitaciones`.
    - P31 y P37 siguen en `no_tool`: piden cruzar los dos datasets y lo declaran correctamente.
    - P09, P13, P17 y P39 usaron `precipitaciones`.
  - P17 usa `agg="mean"` sobre `Precipitación mm`, que da el promedio por péntada, y el texto
    afirma "~802 mm por campo" por año. Viola la regla `agg="sum"` de `prompt/clima.py`.
  - En P09 y P39 hubo una sola tool call, sobre lluvia, pero el texto afirma resultados sobre
    tasas que no se graficaron (sobreafirmación). Puede venir de la simulación (multi-turno
    serializado, HANK-ADR-043) o del agente real. No se puede distinguir sin una corrida con API.
- **Faltante nuevo dominante:** `multiples-tool-calls` (13) y `cruce-tasas-precipitaciones` (2).
  Las preguntas de impacto de la lluvia piden cruzar los dos datasets. Esto alimenta HANK-TECH-196
  (tool de cruce).
