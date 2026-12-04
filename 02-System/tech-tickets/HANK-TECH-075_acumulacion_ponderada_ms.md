---
domain: tech
type: tech-ticket
---

# HANK-TECH-075 — Acumulación de MS ponderada por intervalo real

## Objetivo

Poder responder de verdad "¿qué campaña tuvo la mayor producción de materia seca acumulada?":
acumular multiplicando cada tasa por el intervalo real hasta la medición siguiente del mismo lote.

## Contexto

HANK-TECH-072 bloquea `agg="sum"` sobre `Kg MS ha/día` porque sumar una tasa no es acumular. Eso evita
el número equivocado pero deja la pregunta 7 sin respuesta.

El EDA habilita la solución correcta: la cadencia es muy uniforme —mediana 5,0 días, p90 5,0 días,
y 588 de 622 lotes (94,53%) con esa misma mediana (`docs/eda/eda_tapalqueii.md` sección 4)— así que
ponderar por el intervalo real entre mediciones consecutivas es viable y defendible.

Es una **capacidad nueva**, no un bug fix: por eso va separada de HANK-TECH-072.

**Evidencia adicional (auditoría `20260914-185756`):** M007 (clave
`kg-ms-acumulado-por-periodo`, `tipo=dato`) — el auditor propone derivar en `enrich_temporal`
`Dias_periodo` (diferencia de `Fecha` entre registros consecutivos del mismo Lote/Campo) y
`Kg MS ha acumulado = Kg MS ha/día × Dias_periodo`, para que `bar_chart(x=Anio, agg=sum)`
sobre esa columna sea una acumulación válida. Es una variante de diseño (columna derivada vs.
`agg` nueva) a considerar en el refinamiento. Sugiere `P1`; se mantiene `P2` hasta que el
planner lo refine. Evidencia: docs/preguntas/auditoria/FALTANTES.md; fragmentos en `docs/preguntas/modelo/_fragmentos/20260914-185756/`.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- HANK-TECH-072 (la guarda tiene que existir antes de ofrecer la alternativa).

## Estado

`not_ready` — requiere refinamiento del planner. Preguntas abiertas:

- ¿Es una `agg` nueva (`"acumulado"`) en las tools existentes, o una tool propia?
- ¿Cómo se trata el último intervalo de cada serie, que no tiene medición siguiente?
- ¿Qué se hace con los nulos intermedios (33,14% de la columna): se interpola, se saltea, o se
  corta la acumulación?
- ¿Qué se hace con los 5 gaps aislados de más de 200 días, donde ponderar por el intervalo real
  produciría un acumulado absurdo?

## Tareas

Pendientes de refinamiento.

## Criterios de aceptación

Pendientes de refinamiento.

## Tickets relacionados

- Depende de: HANK-TECH-072. Padre: HANK-TECH-069.
- Origen: HANK-TECH-068, hallazgo 3.
