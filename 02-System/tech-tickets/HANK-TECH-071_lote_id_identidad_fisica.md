---
domain: tech
type: tech-ticket
---

# HANK-TECH-071 — `Lote_id`: identidad física del lote (`Campo` / `Lote`)

## Objetivo

Dejar de tratar el nombre de lote como si fuera una clave: agregar una columna derivada `Lote_id`
que combine `Campo` y `Lote`, y usarla donde hoy se agrupa por `Lote`.

## Contexto

`Lote` no identifica una parcela: **61 de 622 lotes (9,81%)** aparecen asociados a más de un
`Campo` — hay lotes llamados "5" o "3" en hasta cinco campos distintos
(`docs/eda/eda_tapalqueii.md` sección 3). `soporte_animal` hace `groupby("Lote")` sin `Campo`
(`src/chatbot/charts.py`), así que cuando el usuario pregunta por "el lote 5" la respuesta mezcla
datos de predios distintos sin que él lo sepa. Afecta las preguntas 2, 14 y 15.

**Estado `pending` a propósito**: ver HANK-TECH-070.

**Evidencia adicional (HANK-TECH-085, ronda 2 del jurado, 2026-09-12)**: el caso `P03/literal`
confirmó empíricamente contra `data/tapalqueii.csv` que filtrar solo por `Lote` (sin `Campo`)
mezcla datos de campos reales distintos en la respuesta entregada al usuario — contaminación
de datos silenciosa, no solo un problema de agrupación. Refuerza la prioridad `P1` ya asignada
a este ticket. Evidencia: `docs/preguntas/validacion/validacion.json`,
`docs/preguntas/01-preguntas/01-preregistro.md` sección "Hallazgos posteriores al
pre-registro". No cambia el alcance de este ticket (sigue acotado a `Lote_id` y
`soporte_animal`); el gap correspondiente del lado del *filtrado* (no del agrupamiento) se
capturó por separado en HANK-TECH-118.

**Evidencia adicional (auditoría `20260914-185756`):** clave `lote-ambiguo-entre-campos` —
M002 (`tipo=dato`: ranking por `Lote` mezcla '1', '2', '6 Loma' de establecimientos distintos
sin identificar el campo) y M026 (`tipo=prompt`: promedios de 3c/4b sin filtrar `Campo`
pueden mezclar lotes homónimos y la explicación no lo advierte). La columna compuesta
`Campo-Lote` que propone el auditor es `Lote_id`; la salvedad en la explicación mientras no
exista queda dentro de este ticket. Evidencia: docs/preguntas/auditoria/FALTANTES.md; fragmentos en `docs/preguntas/modelo/_fragmentos/20260914-185756/`.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- HANK-TECH-072 (toca `charts.py`; se serializan para no pisarse).
- HANK-TECH-073 (toca `data.py`; ídem).

## Decisión pendiente (ADR antes de pasar a `ready`)

Columna derivada `Lote_id` pre-computada en `data.py`, extendiendo HANK-ADR-008, en lugar de cambiar el
`groupby` dentro de cada tool. Alternativas a documentar: `groupby(["Campo","Lote"])` en cada tool
(duplicación en cinco lugares, no le sirve a `bar_chart(x="Lote")`); renombrar `Lote` (rompe los
filtros que el usuario escribe en lenguaje natural).

## Tareas

- [ ] `data.py`: agregar `Lote_id` = `"<Campo> / <Lote>"` en el enriquecimiento de carga, junto a
      `Anio` y `Estacion`. Fallback al valor de `Lote` si no existe columna `Campo`.
- [ ] `soporte_animal`: agrupar por `Lote_id` y etiquetar el eje como "Campo / Lote".
- [ ] `_system_prompt`: explicar cuándo usar `Lote_id` (comparar lotes entre campos) y cuándo
      `Lote` (el usuario nombra un lote dentro de un campo ya filtrado).
- [ ] Tests: dos campos con un lote homónimo producen dos grupos, no uno; un DataFrame sin columna
      `Campo` no rompe.

## Criterios de aceptación

- `load_csv("data/tapalqueii.csv")` devuelve una columna `Lote_id` con más valores distintos que
  `Lote` (622).
- `soporte_animal` sobre dos campos con lotes homónimos devuelve filas separadas.
- `schema_summary` expone `Lote_id` sin cambios adicionales (se descubre sola, como `Anio` y
  `Estacion`).
- `pytest` pasa completo.

## Fuera de alcance

- Las guardas de agregación (HANK-TECH-070, HANK-TECH-072).
- Corregir el nombre de lote en el dataset de origen: el CSV no se modifica.

## Tickets relacionados

- Depende de: HANK-TECH-072, HANK-TECH-073. Bloquea: HANK-TECH-074. Padre: HANK-TECH-069.
- Decisiones: extiende HANK-ADR-008. Origen: HANK-TECH-068, hallazgos 2, 6 y 7.
- Evidencia adicional: HANK-TECH-085 (ronda 2 del jurado). Relacionado: HANK-TECH-118 (gap análogo del
  lado del filtrado, no del agrupamiento).
