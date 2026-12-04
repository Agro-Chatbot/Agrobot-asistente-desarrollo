---
domain: tech
type: tech-ticket
---

# HANK-TECH-218 — Guarda `dedup_by` eludible y aviso de rotación impreciso (gráficos)

## Objetivo

Que `agg="sum"` sobre `Superficie ha` no devuelva totales falsos con un `dedup_by` que no
identifica al lote, y que el aviso de rotación solo afirme lo que es cierto sobre lo que se muestra.

## Contexto

Hallazgos no bloqueantes del code review de HANK-TECH-070 (semántica en HANK-ADR-052), ambos en
`_dedup` (`src/chatbot/charts/aggregate.py`):

1. **Guarda eludible.** Cualquier `dedup_by` desactiva la guarda, aunque no identifique al lote.
   Sobre `data/deprecated/tapalqueii_20261027.csv`, con `agg="sum"` sobre `Superficie ha` y
   `x="Campo"`, la revisión midió: `dedup_by="Campo"` totaliza 3.870,26 ha y
   `dedup_by=["Recurso"]` 8.632,35 ha, sin error ni aviso (correcto: 30.271,32 ha).
2. **Aviso de rotación posiblemente falso.**
   - Con `dedup_by=["Lote"]` y `x="Campo"`, los lotes homónimos se cuentan como rotación.
   - El aviso se calcula antes de `top_n`, así que puede afirmar que "el total supera la
     superficie física" cuando se muestra solo un subconjunto.

## Prioridad

`P2 — Importante pero postergable`

El punto 1 produce un número falso en silencio (el síntoma que HANK-TECH-070 corrige), pero exige
que el modelo pase un `dedup_by` distinto del que indican el prompt y el mensaje de la guarda.
Pendiente de revisión del planner.

## Dependencias

- HANK-TECH-070 (introduce `_dedup`).

## Tareas

- [ ] Guarda (solo `agg="sum"` sobre `Superficie ha`): exigir que `Lote` (y `Campo`, si existe)
      estén en `dedup_by` ∪ columnas de grupo; si no, `ChartError` con la misma sugerencia que sin
      `dedup_by`.
- [ ] Rotación: contar lotes por su identidad (`Campo`, `Lote`), no solo por `dedup_by`.
- [ ] Rotación con `top_n`: calcular o redactar el aviso según los grupos efectivamente mostrados.
- [ ] Tests en `tests/test_charts.py` para los tres casos.
- [ ] Entrada en `CHANGELOG.md`.

## Criterios de aceptación

- Sobre el CSV citado, `x="Campo"` con `dedup_by="Campo"` o `dedup_by=["Recurso"]` levanta
  `ChartError` legible.
- `dedup_by=["Campo","Lote"]` sigue totalizando 30.271,32 ha por `Campo`; un df sin `Lote` (p.ej.
  resultado SQL) no queda bloqueado.
- Lotes homónimos de campos distintos no se informan como rotación.
- Con `top_n`, el summary no afirma que el total supera la superficie física si lo mostrado no lo
  hace.
- `pytest -q` sin fallas nuevas.

## Notas para refinamiento

- La regla estática del punto 1 rechazaría llamadas correctas como `dedup_by=["Lote"]` filtrando un
  solo `Campo` (`Campo` no figura ni en `dedup_by` ni en el grupo). Decidir si se acepta ese
  rechazo (el reintento lo resuelve) o si la guarda se basa en los datos.
- La clave de identidad debe seguir siendo válida cuando exista `Lote_id` (HANK-TECH-071,
  HANK-ADR-052).

## Fuera de alcance

- La guarda en el loop SQL (HANK-TECH-216, HANK-TECH-217).
- La guarda sobre tasas diarias (HANK-TECH-072) y la columna `Lote_id` (HANK-TECH-071).

## Tickets relacionados

- discovered_from: HANK-TECH-070. No bloquea ningún ticket.
- Comparte `aggregate.py` con HANK-TECH-072 y HANK-TECH-071: no ejecutar en la misma ola.
- Relacionado: HANK-ADR-052.
