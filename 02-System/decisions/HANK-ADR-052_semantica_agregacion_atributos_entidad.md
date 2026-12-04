---
domain: tech
type: decision
---

# HANK-ADR-052 — Semántica de agregación de atributos de entidad: `dedup_by` explícito + guardas de suma

## Estado

`Aceptada`

(El estado vive en `02-System/decisions.json`; acá se refleja para lectura.)

## Fecha

2026-11-30

## Contexto

El dataset `tasas` es una tabla larga de mediciones: cada fila es una observación, no una
entidad. `Superficie ha` es un atributo del lote que se repite ~283 veces por lote; sumarlo fila a
fila infla 322x (8.772.736,92 ha). La respuesta publicada P20 (72,5% de Campo natural) salió de
ese error. Además:

- `Lote` no es clave: 61 de 622 nombres aparecen en más de un `Campo`. Deduplicar solo por `Lote`
  da 27.217,16 ha (la cifra del EDA), que subestima la superficie física: por (`Campo`, `Lote`) da
  **30.271,32 ha**.
- Los lotes rotan de `Recurso` en el tiempo: el desglose por (`Campo`, `Lote`, `Recurso`) suma
  32.064,97 ha (Campo natural 48,3%), porque un lote rotado cuenta en cada recurso que tuvo.
- La UI responde por el loop SQL (HANK-ADR-047), donde solo existía la barrera `_SUM_TASA` para
  tasas; `SUM("Superficie ha")` no estaba bloqueado.

## Opciones consideradas

### Opción A — Tools explícitas: parámetro `dedup_by` + guarda dirigida por datos

- Pros: el modelo declara qué identifica a la entidad; el error legible (`ChartError` / `SqlError`)
  dispara el reintento ya diseñado en HANK-ADR-002; la guarda solo salta si el df realmente tiene
  filas repetidas por lote, así que no hay falso positivo sobre resultados SQL ya deduplicados.
- Contras: un parámetro más en los schemas; la guarda es por columna conocida (`Superficie ha`).

### Opción B — Inferir por nombre de columna qué es atributo y qué es flujo

- Pros: transparente para el modelo.
- Contras: frágil ante datasets nuevos y nombres distintos; colapsa en silencio sin que el modelo
  sepa qué pasó.

### Opción C — Prohibir `sum` globalmente

- Pros: simple.
- Contras: rompe casos legítimos (lluvia: `agg="sum"` sobre `Precipitación mm`, conteos).

## Decisión

Opción A. `dedup_by` acepta un string o una lista de columnas (default sugerido
`["Campo","Lote"]`; `"Lote_id"` cuando exista, HANK-TECH-071) y colapsa a una fila por
(`dedup_by` + clave de grupo) tomando `max` antes de agregar, en `bar_chart`, `line_chart` y
`pie_chart`. `agg="sum"` sobre `Superficie ha` sin `dedup_by`, con filas repetidas por lote, levanta
`ChartError`. En SQL, una barrera `_SUM_SUPERFICIE` análoga a `_SUM_TASA` bloquea
`SUM("Superficie ha")` directo. Cuando tras deduplicar un lote cae en más de un grupo (rotación),
el resumen lo advierte. La superficie física se mide por `Campo`+`Lote`.

## Consecuencias

- Positivas: la superficie deja de inflarse por los dos caminos (gráficos y SQL); el criterio
  numérico queda corregido (30.271,32 ha).
- Deuda / costo asumido: la guarda cubre `Superficie ha`; otros atributos de entidad futuros
  necesitan sumarse a la lista. El desglose por recurso sigue contando rotaciones (advertido, no
  resuelto: resolverlo exige cortar por período).
- Habilita: HANK-TECH-072 (guarda sobre tasas en gráficos) se apoya en esta misma semántica;
  HANK-TECH-071 (`Lote_id`) simplifica la clave a una sola columna.

## Relacionadas

- Relacionada con: HANK-ADR-002 (error legible → reintento), HANK-ADR-047 (modo SQL).
- Tickets: HANK-TECH-070, HANK-TECH-216, HANK-TECH-072, HANK-TECH-071.
- Origen: sesión `20261130-V01_dedup_suma_superficie` (S-230), plan HANK-PLAN-007.
