---
domain: tech
type: tech-ticket
discovered_from: auditoria:20260914-185756
---

# HANK-TECH-156 — `soporte_animal`: exponer `tasa_media`, `superficie` y `ms_disponible` en el summary y modo inverso `n_ev`

## Objetivo

Que el detalle por lote del summary de `soporte_animal` (`src/chatbot/charts.py`) exponga los
insumos del cálculo (`tasa_media` kg MS/ha/día, `superficie` ha, `ms_disponible` kg MS/día)
además de `ev_soportados`/`ev_por_ha`, y que acepte un parámetro opcional `n_ev` para el modo
inverso (hectáreas requeridas para N EV).

## Contexto

`soporte_animal` calcula internamente `ms_disponible = tasa_media × superficie` pero solo
expone EV; el prompt le pide al agente resolver la demanda inversa "con texto usando los datos
del resumen", que no los contiene. La auditoría de completitud (corrida `20260914-185756`):

- `ms-disponible-en-resumen` (M017): ninguna tool devuelve la producción total de MS (kg/día)
  de un lote, exactamente lo que pide la pregunta.
- `resumen-soporte-tasa-superficie` (M062): el agente infirió la superficie a partir de
  `ev_por_ha` y confundió `ev_por_ha` con la tasa de crecimiento.
- `superficie-requerida-n-animales` (M018): no hay modo inverso; el agente hace la aritmética
  en la explicación sobre un promedio ponderado global que mezcla recursos y campañas.

Evidencia: `docs/preguntas/auditoria/FALTANTES.md` y
`docs/preguntas/modelo/_fragmentos/20260914-185756/M017.json`, `M018.json`, `M062.json`.

## Decisión resuelta (refinamiento 2026-09-15)

> **Precedencia:** esta sección tiene prioridad sobre `## Objetivo`, `## Tareas`,
> `## Criterios de aceptación` y `## Fuera de alcance` de abajo, que reflejan el estado del ticket
> antes del refinamiento. Ante contradicción, vale lo de acá.

- **Decisión: este ticket queda `cancelled`** (fusionado en **HANK-TECH-121**): mismo archivo
  (`src/chatbot/charts/soporte.py`), mismo schema, mismo bloque de prompt y mismo archivo de tests;
  el propio ticket ya se declaraba "serializar con HANK-TECH-121".
- HANK-TECH-121 implementa las tres capacidades: `tasa_media`/`superficie`/`ms_disponible` en el summary,
  `n_ev` → `ha_requeridas` (sin cambiar el gráfico) y `group_by`.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- HANK-TECH-121 (también modifica `soporte_animal`; serializar — si HANK-TECH-121 agrega `group_col`,
  los campos nuevos deben exponerse por grupo).
- Relacionado (no bloqueante): HANK-TECH-071 (`Lote_id`), HANK-TECH-155 (equivalencias en el prompt),
  HANK-ADR-010.

## Tareas

- [ ] Agregar `tasa_media`, `superficie` y `ms_disponible` al detalle por lote (y al total
  ponderado) del summary; mantener `ev_soportados`/`ev_por_ha`.
- [ ] Parámetro opcional `n_ev` (int): si viene, calcular `ha_requeridas = n_ev ×
  racion_kg_dia / tasa_media` por lote y para el conjunto, e incluirlo en el summary; decidir
  si el gráfico cambia (p. ej. barras de ha requeridas) o se mantiene.
- [ ] Actualizar el schema JSON de la tool y el bloque de `_system_prompt` sobre
  `soporte_animal` (la demanda inversa deja de calcularse "con texto").
- [ ] Tests: campos nuevos presentes y consistentes (`ms_disponible = tasa_media ×
  superficie`, `ev_soportados = ms_disponible / racion`); `n_ev` produce `ha_requeridas`.
- [ ] Verificación manual contra M017, M018, M062.

## Criterios de aceptación

- "¿Cuánta MS produce por día el lote X?" se responde con `ms_disponible` del summary, sin
  derivar EV × ración a mano.
- "¿Cuántas ha necesito para 200 EV en campo natural?" se responde con `ha_requeridas`.
- `pytest` pasa completo.

## Fuera de alcance

- Agrupar por `Campo`/`Recurso` (HANK-TECH-121).
- Tabla categoría → EV en el prompt (HANK-TECH-155).

## Tickets relacionados

- Descubierto en: auditoría `20260914-185756` (HANK-TECH-132).
- Serializar con: HANK-TECH-121.
- Relacionado: HANK-TECH-071, HANK-TECH-155, HANK-ADR-010.
