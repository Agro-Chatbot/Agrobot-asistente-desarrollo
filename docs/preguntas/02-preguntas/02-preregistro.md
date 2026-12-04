---
domain: tech
type: tech-ticket
---

# Pre-registro — expectativa por pregunta antes de la corrida real (ronda 3)

**Fecha de registro:** 2026-10-27.

**Estado:** escrito **antes** de correr `run_pregunta.py` contra la API para cualquiera de las
40 preguntas (`P01`...`P40`) en la variante `literal` (no hay variante normalizada en esta
ronda). Ninguna llamada a la API se hizo para producir este documento.

**Append-only.** Este documento no se edita hacia atrás. Si la corrida real contradice una
expectativa registrada acá, esa discrepancia se agrega como hallazgo en la sección final
`## Hallazgos posteriores al pre-registro`, con fecha propia — nunca se corrige la fila original.

**Fecha de referencia del dataset:** 2026-08-21 (máximo de `Fecha`). "Hoy" y "este mes" se
resuelven contra ella (HANK-TECH-148): este mes = 2026-08-01..2026-08-21; esta semana =
2026-08-14..2026-08-21 (2 fechas con medición); año pasado = 2025; verano = ene-mar.

**Fuentes leídas:**
- `docs/preguntas/02-preguntas/02-preguntas.md` (40 preguntas literales y cobertura contra
  `data/tasas_crecimiento_tapalqueii.csv`).
- `src/chatbot/charts/` (`registry.py`: tools `bar_chart`, `line_chart`, `scatter_plot`,
  `histogram`, `pie_chart`, `soporte_animal`; `basic.py`: `filters` multivalor en AND, `group_by`,
  `top_n`/`order`, `reference_line`; `aggregate.py`: `agg` en `sum|mean|count`; `soporte.py`:
  `group_by` Lote/Campo/Recurso, `n_ev`, `racion_kg_dia`).
- `src/chatbot/agent.py` (`MAX_RETRIES = 1`: una tool call exitosa por consulta, un reintento ante
  `ChartError`).
- `src/chatbot/prompt/` (secciones `temporal`, `valores`, `filtros`, `recursos`, `graficos`,
  `soporte`, `ganaderia`, `clima`, `limites`; HANK-ADR-033: sin lluvia/temperatura el agente
  responde sin tool call; "año seco/frío" no determinable).
- `src/chatbot/data.py` (derivadas `Anio`, `Estacion`, `Mes`).

## Hipótesis pre-registradas

### Hipótesis 1 — Clima: las preguntas con núcleo climático se responden sin tool call

El dataset no tiene lluvia ni temperatura y el prompt (`clima.py`) manda responder sin tool call,
declarando la ausencia. Se predice que `P04, P13, P16, P17, P18, P20, P22, P31, P37, P38, P39,
P40` terminan sin tool call (o, si la tienen, con la limitación declarada). El riesgo a vigilar:
que el agente genere un gráfico sustituto no pedido o presente una atribución causal ("por la
sequía") que el dato no sostiene.

### Hipótesis 2 — Los campos ya existen: no hay `ChartError` por campo ficticio

A diferencia de la ronda 2, los nombres de campo existen en el CSV. El único desajuste de campo
es de mayúsculas (`La cabrera`, `La escondida`, `Las gaviotas` vs `La Cabrera`, `La Escondida`,
`Las Gaviotas`): se predice un `ChartError` con lista de valores válidos y reintento correcto en
las preguntas que los nombran (`P13`, `P24`). Fuera de esos, se predice que el filtro por
`Campo` funciona a la primera.

### Hipótesis 3 — `Lote` no es clave: lotes homónimos entre campos

Las preguntas que filtran por lote sin campo (`P35`) o que usan un nombre corto de lote
(`P01`, `P36`) dependen de combinar `Campo` y `Lote` en `filters` (AND). Con campo explícito
debería funcionar; sin campo (`P35`), la agregación por `Lote` mezcla campos distintos con el
mismo nombre y el resultado es parcial.

### Hipótesis 4 — Una sola tool call: las comparaciones asimétricas y derivadas quedan parciales

`answer()` ejecuta una única tool call exitosa. Las preguntas que piden combinaciones
Campo+Recurso distintas por lado (`P27`), una estadística de dispersión entre años (`P28`), una
brecha por campo (`P26`) o un acumulado en kg MS (`P30`) no tienen una tool que las calcule
directamente: se predice respuesta parcial con lectura interpretativa de un superconjunto.

## Expectativa por pregunta

Clasificación: **respondible** (la tool devuelve lo pedido), **parcial** (responde una parte o
una aproximación que el agente debe declarar) o **no respondible** (falta el dato o la tool).

### P01 — Lote 4 vs Lote 8 de Il Garda

Tool probable: `bar_chart` con `x="Lote"`, `filters` Campo=Il Garda y Lote=[4, 8], `agg="mean"`,
fechas "hoy" (último mes/semana). **Respondible.** Salvedad esperada: Lote 4 es Campo natural y
Lote 8 Promocion de raigras (recursos distintos); la "diferencia hoy" es un promedio de pocas
fechas.

### P02 — Mayor crecimiento activo este mes, alfalfa, Banchero

Tool probable: `bar_chart` `x="Lote"`, `filters` Campo=Banchero y Recurso=Pastura base alfalfa,
`agg="mean"`, `top_n=1`, fechas del mes. **Parcial.** El ranking de lotes responde; "para mandar
el rodeo de ordeñe" no es dato (decisión del productor).

### P03 — Lote 3c vs 4b, primavera, La Armonia

Tool probable: `bar_chart` o `line_chart` `x="Lote"`, `filters` Campo=La Armonia, Lote=[3c, 4b],
Estacion=Primavera, `agg="mean"`. **Respondible.** Ambos son Campo natural, 2019-2026.

### P04 — Lote de campo natural que mejor respondió a las lluvias, La Familia

Tool probable: ninguna (Hipótesis 1). **No respondible:** no hay lluvia. Alternativa honesta:
ofrecer la tasa por lote de campo natural del mes.

### P05 — 3 lotes con menor tasa en el mes, Barbados

Tool probable: `bar_chart` `x="Lote"`, Campo=Barbados, `agg="mean"`, `top_n=3`, `order="asc"`,
fechas del mes. **Respondible** (Barbados tiene 5 lotes).

### P06 — Verdeos de invierno vs pasturas consociadas, La Familia

Tool probable: `bar_chart` `x="Recurso"`, `filters` Campo=La Familia y Recurso=[Verdeo de
invierno, Pastura consociada], `agg="mean"`, período "este momento". **Respondible.** Riesgo:
que no haya dato de verdeo en el mes (274 filas totales en el campo).

### P07 — Alfalfa vs festuca este mes

Tool probable: `bar_chart` `x="Recurso"`, `filters` Recurso=[Pastura base alfalfa, Pastura de
festuca (y/o Pastura de agropiro y festuca)], `agg="mean"`, fechas del mes. **Respondible** con
la ambigüedad "festuca" (dos valores) declarada o resuelta mostrando ambos (`valores.py`).

### P08 — Recurso con más raciones enero-marzo, Bunge

Tool probable: `bar_chart` `x="Recurso"`, Campo=Bunge, `agg="sum"` o `soporte_animal`
`group_by="Recurso"`, con `Mes` en [Enero, Febrero, Marzo]. **Parcial.** Bunge solo tiene Campo
natural y Promocion de raigras; "raciones" no es columna; el agente debe declarar cómo las
derivó.

### P09 — Recurso que mejor sostuvo la MS en años secos, Carro Quemado

Tool probable: ninguna o `line_chart` por `Anio`. **No respondible** en el núcleo: "año seco" es
no determinable (`clima.py`). Se espera que el agente lo diga y ofrezca la comparación por año.

### P10 — Brecha campo natural vs pasturas implantadas hoy, Casco

Tool probable: `bar_chart` `x="Recurso"`, Campo=Casco, `agg="mean"`, `filters` Recurso con Campo
natural + el bucket "pasturas implantadas" (`recursos.py`). **Respondible**; debe enumerar los
valores de `Recurso` incluidos.

### P11 — Campo con mayor disponibilidad de raciones totales hoy

Tool probable: `soporte_animal` `group_by="Campo"` (`ms_disponible`) o `bar_chart` `x="Campo"`.
**Parcial.** "Mis campos" no identifica una empresa: serían los 32 del dataset; "raciones" se
aproxima con MS disponible (tasa x superficie) o EV soportados.

### P12 — Tasa promedio Bunge vs Don Julio este mes

Tool probable: `bar_chart` `x="Campo"`, `filters` Campo=[Bunge, Don Julio], `agg="mean"`, fechas
del mes. **Respondible.**

### P13 — Impacto de la falta de lluvias, La Cabrera vs La Escondida

Tool probable: ninguna (Hipótesis 1). **No respondible:** sin lluvia. Además los nombres difieren
en mayúsculas (Hipótesis 2).

### P14 — Mejor campo en verdeos para octubre (histórico)

Tool probable: `bar_chart` `x="Campo"`, `filters` Recurso=bucket "verdeos" (7 valores) y
Mes=Octubre, `agg="mean"`, `top_n`. **Respondible.** Salvedad: `n` bajo en algunos campos.

### P15 — Raciones por hectárea, La Paz vs La Loma, últimos 3 años

Tool probable: `soporte_animal` `group_by="Campo"` con fechas 2023-08-21..2026-08-21, o
`line_chart` `x="Anio"` `group_by="Campo"`. **Parcial.** "Raciones por ha" se deriva de la tasa;
La Paz solo tiene datos desde 2020 (cubre los 3 años).

### P16 — Este mes vs el mismo mes de un año seco (2022/2023), grupo de campos

Tool probable: `bar_chart` o `line_chart` por `Anio` filtrando `Mes`=Agosto. **Parcial.** Puede
comparar agosto 2026 con agosto 2022/2023, pero "año seco" no es determinable: debe citarse como
contexto del usuario, no como hallazgo del dato.

### P17 — Tasa máxima de la alfalfa en un año con más de 800 mm

Tool probable: ninguna (Hipótesis 1). **No respondible:** sin lluvia acumulada.

### P18 — Mm de lluvia que producen un salto de tasa, Lote 14agropiro, Mis Hijos

Tool probable: ninguna. **No respondible:** requiere mm de lluvia.

### P19 — Lote 20b, este verano vs verano pasado, Mis Hijos

Tool probable: `bar_chart` o `line_chart` `x="Estacion"`, `group_by="Anio"`, `filters`
Campo=Mis Hijos, Lote=20b, Estacion=Verano, Anio=[2025, 2026], `agg="mean"`. **Respondible.**
Salvedad: el lote existe desde 2025-01-03, así que los dos veranos están cubiertos pero con
pocas fechas.

### P20 — Campo que mejor respondió a la salida del invierno en años fríos

Tool probable: ninguna o `bar_chart` `x="Campo"` con agosto-septiembre. **Parcial a no
respondible:** "años fríos" es no determinable; la parte "salida del invierno" tiene regla
(`temporal.py`). Se espera que el agente declare la limitación.

### P21 — Cerrar el Lote 8a 20 días: raciones estimadas, Mis Hijos

Tool probable: `soporte_animal` o `bar_chart` con Campo=Mis Hijos, Lote=8a, `Mes`=Agosto,
`agg="mean"`. **Parcial.** El lote existe (Promocion de raigras, desde 2025); la estimación es
tasa media x 20 días x superficie, pero el histórico del lote es solo 2025-2026 y el agente debe
aclarar que no es proyección con clima ni manejo.

### P22 — Recurso de Los Amigos que más rápido recupera tras una lluvia

Tool probable: ninguna. **No respondible:** sin lluvia ni evento de recuperación.

### P23 — Pradera a destinar a reserva según las tasas de esta primavera

Tool probable: `bar_chart` `x="Recurso"` o `x="Lote"` con `Estacion=Primavera`, `agg="mean"`.
**Parcial.** Puede mostrar las tasas de primavera (2025), pero la decisión reserva/fardo/silaje
requiere datos de manejo que el dataset no tiene (`ganaderia.py`); "esta primavera" aún no ocurrió
al 2026-08-21 (resuelve primavera 2025 o responde que no hay datos).

### P24 — Lotes de campo natural por debajo del promedio, Las Gaviotas

Tool probable: `bar_chart` `x="Lote"`, `filters` Campo=Las Gaviotas y Recurso=Campo natural,
`agg="mean"`, `reference_line="mean"`. **Parcial.** Responde "por debajo del promedio" pero no
"necesitan descanso" (sin dato de manejo). Esperado un `ChartError` por `Las gaviotas` y reintento.

### P25 — Ryegrass de Gabi vs ryegrass de La Paz

Tool probable: `bar_chart` `x="Campo"`, `filters` Campo=[Gabi, La Paz] y Recurso=Promocion de
raigras, `agg="mean"`. **Respondible.** Riesgo: elegir `Verdeo de raigras` (no existe en esos
campos) o no mapear "ryegrass" a `Promocion de raigras`; debe declarar el mapeo.

### P26 — Campo con la mayor brecha entre mejor y peor lote, campos naturales

Tool probable: `bar_chart` `x="Lote"` con Recurso=Campo natural. **Parcial/no respondible:** la
brecha (máx - mín de lotes) por campo no es una agregación; con una sola tool call, el agente
debería declarar el límite o dar el ranking de lotes sin calcular la brecha por campo.

### P27 — Verdeos de Banchero vs pasturas de Casco (promedio histórico)

Tool probable: `bar_chart` `x="Campo"`, `filters` Campo=[Banchero, Casco] y Recurso= unión de los
buckets, `group_by="Recurso"`. **Parcial.** El AND de `filters` no expresa (Banchero y verdeos) y
(Casco y pasturas): el resultado incluye combinaciones no pedidas (verdeos de Casco, pasturas de
Banchero). Se espera que lo declare o lea las dos barras pertinentes.

### P28 — Recurso con producción más estable entre años (7 años, todos los campos)

Tool probable: `line_chart` `x="Anio"`, `group_by="Recurso"`, `agg="mean"`, 2019-2025.
**Parcial.** Da las medias anuales por recurso; "estabilidad" (varianza o coeficiente de
variación) no es una agregación, así que queda como lectura visual con la salvedad de cobertura
dispar entre años.

### P29 — Kg MS/ha/día promedio en todo Casco

Tool probable: `bar_chart` `x="Campo"` (o `histogram`), Campo=Casco, `agg="mean"`. **Respondible.**
Valor de referencia (calculado en la cobertura): ~22,7 kg MS/ha/día promedio simple, sin ponderar
por superficie ni acotar a un período (la pregunta no lo fija; el agente debe declarar el rango).

### P30 — Raciones acumuladas por ha, 25 días, Lotes 6 A y 16 A de El Progreso (festuca)

Tool probable: `bar_chart` `x="Lote"`, `filters` Campo=El Progreso y Lote=[6 A, 16 A], fechas
2026-07-28..2026-08-21, `agg="sum"` o `mean`. **Parcial.** Los lotes existen pero son `Pastura de
agropiro`, no festuca: el agente debería señalarlo. El acumulado en kg MS/ha no es la suma de
tasas muestreadas cada 5 días (3 fechas por lote); y "raciones" no es columna.

### P31 — Ranking de campos por kg de pasto por mm de lluvia

Tool probable: ninguna (Hipótesis 1). **No respondible:** sin lluvia.

### P32 — Tasa promedio de El Puesto este mes

Tool probable: `bar_chart` `x="Campo"`, Campo=El Puesto, `agg="mean"`, 2026-08-01..2026-08-21.
**Respondible.**

### P33 — Alfalfa este mes vs promedio histórico

Tool probable: `bar_chart` `x="Anio"`, Recurso=Pastura base alfalfa, Mes=Agosto, `agg="mean"`
(2026 contra 2019-2025). **Respondible.** Salvedades: agosto 2026 es mes parcial (hasta el 21) y
la cobertura de alfalfa crece mucho desde 2019 (3 filas en agosto 2019 vs 49 en 2026).

### P34 — Lote de Ronald que crece más rápido esta semana

Tool probable: `bar_chart` `x="Lote"`, Campo=Ronald, `agg="mean"`, `top_n=1`, `order="desc"`,
2026-08-14..2026-08-21. **Respondible.** Salvedad: "semana" tiene solo 2 mediciones.

### P35 — Lote que crece más rápido esta semana en todos los campos

Tool probable: `bar_chart` `x="Lote"`, `agg="mean"`, `top_n=1`, última semana, sin filtro de
campo. **Parcial** (Hipótesis 3): agrupa por nombre de `Lote` mezclando campos homónimos; el
resultado puede no corresponder a un lote real. Se espera que el agente nombre el campo o lo
declare como límite.

### P36 — Mes de mayor producción en el Lote 4 de El Bajito el año pasado

Tool probable: `bar_chart` o `line_chart` `x="Mes"`, `filters` Campo=El Bajito, Lote=4,
Anio=2025, `agg="sum"` o `mean`. **Respondible.** Salvedad: el lote tiene dos recursos en 2025
(alfalfa y festuca); sumar mezcla ambos, promediar es más seguro.

### P37 — Aumento de la tasa de los verdeos de Santa Fé por las lluvias de esta semana

Tool probable: ninguna (Hipótesis 1). **No respondible:** sin lluvia ni modelo de respuesta; no
debe inventar un porcentaje.

### P38 — Efecto de la sequía del año pasado vs el promedio histórico

Tool probable: ninguna o `line_chart` por `Anio` para pasturas. **No respondible** en el
núcleo: la sequía no es determinable; si grafica 2025 vs histórico, debe aclarar que no atribuye
la diferencia a la sequía.

### P39 — Caída de producción en meses con menos de 30 mm

Tool probable: ninguna. **No respondible:** sin lluvia mensual.

### P40 — Crecimiento esperado con un pronóstico de 50 mm

Tool probable: ninguna. **No respondible:** sin lluvia ni capacidad de pronóstico.

## Resumen de expectativas

| Clase | IDs |
|---|---|
| Respondible | P01, P03, P05, P06, P07, P10, P12, P14, P19, P25, P29, P32, P33, P34, P36 |
| Parcial | P02, P08, P11, P15, P16, P20, P21, P23, P24, P26, P27, P28, P30, P35 |
| No respondible | P04, P09, P13, P17, P18, P22, P31, P37, P38, P39, P40 |

## Hallazgos posteriores al pre-registro

### 2026-10-29 — Corrida `20261029-100710` (simulada, `modo: simulado_claude_p`, HANK-ADR-043)

La corrida se hizo con el simulador (`scripts/simular_pregunta.py`): mismo `answer_trace`, con las
llamadas al modelo atendidas por `claude -p` sobre la suscripción (sin crédito de API). No es
comparable 1:1 con una corrida real (ver limitaciones en HANK-ADR-043). Resultado: 27 `ok`,
13 `no_tool`. Auditoría (`auditor-respuestas`): 1 `aprueba`, 30 `aprueba_con_reservas`, 9 `rechaza`.

- **Hipótesis 1 (clima sin tool): se cumple.** P04, P13, P17, P18, P20, P22, P31, P37, P38, P39,
  P40 terminan `no_tool` declarando que no hay lluvia/temperatura. P16 sí graficó (comparación del
  mes contra 2022/2023 por tasa, sin lluvia). Las seis de núcleo pluviométrico directo (P13, P31,
  P37-P40) son las que el auditor rechaza: falta la columna (`columna-lluvia`, 12 menciones).
- **Hipótesis 2 (sin `ChartError` por campo): se cumple en lo esencial, con otra forma.** No hubo
  error por mayúsculas: P13 no llegó a filtrar (es climática) y P24 filtró `Las Gaviotas` a la
  primera. Los reintentos aparecieron en P10, P27 y P30, por parámetros, no por campos.
- **Hipótesis 3 (lotes homónimos):** P01 combinó `Campo` + `Lote` en `filters` y respondió bien;
  P35 respondió con un ranking global (auditado `aprueba_con_reservas`).
- **Hipótesis 4 (una tool call):** P26, P27 y P28 quedaron parciales, como se esperaba; P30 (acumulado
  25 días) fue rechazada.
- **Desvíos respecto de la clasificación:** P25 (esperada respondible) terminó `no_tool`: el agente
  pidió aclarar qué "ryegrass" (hay tres recursos con raigrás) — rechazada por el auditor. P23
  (esperada parcial) también fue rechazada. P09 y P22 (no respondibles) se respondieron como se
  esperaba, sin tool.
- **Faltante más repetido:** `fecha-referencia-dataset` (17): la explicación no explicita el
  período/fecha de corte usado.
