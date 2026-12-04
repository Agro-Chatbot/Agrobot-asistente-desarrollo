---
domain: tech
type: tech-ticket
---

# HANK-TECH-072 — Guarda de `sum` sobre tasas diarias

## Objetivo

Impedir que `agg="sum"` sobre `Kg MS ha/día` se presente como producción acumulada, y decirle a
Claude qué usar en su lugar.

## Contexto

`Kg MS ha/día` es una tasa, no un flujo por observación. Sumarla a través de filas no reconstruye
materia seca acumulada: cada registro representa ~5 días de crecimiento (cadencia mediana medida en
`docs/eda/eda_tapalqueii.md` sección 4), no 1, así que la suma sin ponderar subestima el acumulado
real en un orden de ~5x.

La respuesta ya publicada a la pregunta 7 lo intuye sin cuantificarlo ("sería recomendable analizar
el promedio en lugar de la suma") y aun así reporta la suma como resultado principal.

**Estado `pending` a propósito**: ver HANK-TECH-070.

**Evidencia adicional (auditoría `20260914-185756`):** M007 (clave
`salvedad-suma-tasa-diaria`) — `bar_chart(x=Anio, y=Kg MS ha/día, agg=sum)` presentado como
producción acumulada sin advertir que escala con la cantidad de lotes monitoreados por campaña
(152 en 2019 vs 481 en 2025, 3,16x); la respuesta lo menciona como hipótesis, no como límite
conocido. Confirma la necesidad de la guarda y del texto orientativo hacia `mean`.
Evidencia: docs/preguntas/auditoria/FALTANTES.md; fragmentos en `docs/preguntas/modelo/_fragmentos/20260914-185756/`.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- HANK-TECH-070 (toca la misma función `_aggregate`; se serializan para no pisarse).

## Tareas

- [ ] `_aggregate` levanta `ChartError` ante `agg="sum"` sobre `Kg MS ha/día`, explicando que es
      una tasa diaria y que corresponde `agg="mean"` (o, cuando exista, la acumulación ponderada
      de HANK-TECH-075).
- [ ] Documentarlo en `_system_prompt` junto con la explicación de por qué.
- [ ] Tests: el `ChartError` con su mensaje, y que `agg="mean"` sobre la misma columna sigue
      funcionando sin cambios.

## Criterios de aceptación

- `bar_chart(df, x="Anio", y="Kg MS ha/día", agg="sum")` levanta `ChartError` legible.
- `agg="mean"` sobre la misma columna produce el mismo resultado que antes del cambio.
- `pytest` pasa completo.

## Fuera de alcance

- Implementar la acumulación ponderada por intervalo real (HANK-TECH-075).
- La guarda sobre atributos de entidad (HANK-TECH-070).

## Tickets relacionados

- Depende de: HANK-TECH-070. Bloquea: HANK-TECH-071, HANK-TECH-074. Padre: HANK-TECH-069.
- Relacionado: HANK-TECH-075. Origen: HANK-TECH-068, hallazgo 3.
