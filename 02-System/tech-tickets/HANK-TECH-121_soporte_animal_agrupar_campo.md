---
domain: tech
type: tech-ticket
discovered_from: HANK-TECH-085
---

# HANK-TECH-121 — `soporte_animal`: permitir agrupar por `Campo` (no solo por `Lote`)

## Objetivo

Extender la tool `soporte_animal` (`src/chatbot/charts.py`) para que pueda agrupar el
resultado por `Campo` además de por `Lote`, habilitando comparar disponibilidad total de
raciones entre campos o recursos.

## Contexto

`soporte_animal` (HANK-TECH-052, ya implementada) agrupa siempre por `Lote`. La ronda 2 del jurado
(HANK-TECH-085) confirmó que preguntas reales (P11, P15) piden comparar la carga animal soportable
*entre campos o recursos*, no dentro de un mismo campo por lote — un caso de uso real de
"soporte animal" (uno de los cinco casos de uso principales de `CLAUDE.md`) que hoy no tiene
forma directa de responderse (evidencia: `docs/preguntas/validacion/validacion.json`,
`docs/preguntas/01-preguntas/01-preregistro.md` sección "Hallazgos posteriores al
pre-registro" 2026-09-12).

**Evidencia adicional (auditoría `20260914-185756`):** clave
`soporte-animal-por-recurso` — M035 y M036 piden comparar raciones/EV **por `Recurso` dentro
de un campo**; `soporte_animal` agrupa fijo por `Lote`. Esto es la "evidencia adicional de
necesidad real" que la sección "Fuera de alcance" pedía para incluir `Recurso`: al refinar,
considerar un `group_col` genérico (`Lote` default, admitiendo `Campo` y `Recurso`) que
agregue Ha y kg MS por esa dimensión antes de calcular EV. Evidencia: docs/preguntas/auditoria/FALTANTES.md; fragmentos en `docs/preguntas/modelo/_fragmentos/20260914-185756/`.

## Decisión resuelta (refinamiento 2026-09-15)

> **Precedencia:** esta sección tiene prioridad sobre `## Objetivo`, `## Tareas`,
> `## Criterios de aceptación` y `## Fuera de alcance` de abajo, que reflejan el estado del ticket
> antes del refinamiento. Ante contradicción, vale lo de acá.

- **Decisión:** `group_by` con enum `{"Lote"` (default)`, "Campo", "Recurso"}` en `soporte_animal`.
  Esto **resuelve la inconsistencia interna** del ticket: el `## Fuera de alcance` excluía `Recurso`
  "salvo evidencia adicional" y el `## Contexto` ya trae esa evidencia (M035/M036, clave
  `soporte-animal-por-recurso`). Ese bullet queda sin efecto.
- **Alcance ampliado:** absorbe HANK-TECH-156 (`cancelled`): exponer `tasa_media`, `superficie` y
  `ms_disponible` en el detalle por grupo y en el total, y parámetro `n_ev` →
  `ha_requeridas = n_ev × racion_kg_dia / tasa_media` por grupo y para el conjunto. **El gráfico no
  cambia con `n_ev`**: se mantiene el de EV soportados y `ha_requeridas` va solo al summary (esa era
  la decisión que HANK-TECH-156 dejaba abierta).
- **Agregación en dos pasos (obligatoria):** primero agrupar por `Lote` (media de tasa, `max` de
  `Superficie ha`) y **después** sumar por el `group_by` pedido. Hay 95 lotes con superficie
  variable y 61 nombres de lote repetidos entre campos: agrupar directo por `Campo`/`Recurso`
  contaría hectáreas de más.
- **Alcance ampliado (2):** la regla de ruteo "producción total de MS por lote → usar
  `soporte_animal`, cuyo summary ya trae `ms_disponible`" se escribe acá, en
  `src/chatbot/prompt/soporte.py` (viene de HANK-TECH-155, que así queda sin dependencia de código).
- **`writes` (autoritativo):** `src/chatbot/charts/soporte.py`, `src/chatbot/prompt/soporte.py`,
  `tests/test_charts_soporte.py`, `CHANGELOG.md`.
- **Criterios de aceptación (reemplazan a los de abajo):**
  - `group_by="Campo"` sobre un df con dos campos conocidos da EV y EV/ha agregados correctos
    (assert numérico contra el valor calculado a mano);
  - un lote con dos superficies distintas no duplica hectáreas al agrupar por `Campo`;
  - `ms_disponible == tasa_media × superficie` y `ev_soportados == ms_disponible / racion_kg_dia`
    (assert numérico sobre el frame devuelto);
  - `n_ev=200` produce `ha_requeridas` en el summary y **no** cambia el gráfico;
  - `group_by` default (`"Lote"`) da el mismo resultado que hoy;
  - `.venv/bin/pytest -q` verde.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- HANK-TECH-052 (extiende la tool existente).
- Relacionado (no bloqueante): HANK-TECH-071 (identidad física del lote, `Lote_id`) — si HANK-TECH-071
  ya está resuelto para cuando se implemente este ticket, conviene revisar si el agrupamiento
  por `Campo` debería convivir con `Lote_id` en el mismo parámetro de agrupación.

## Tareas

- [ ] Agregar un parámetro opcional a `soporte_animal` (ej. `group_by`, con valores `"Lote"`
  default y `"Campo"`) que cambie la columna de agrupación del cálculo de EV
  soportados/EV por ha.
- [ ] Actualizar el schema JSON de la tool y el system prompt en `agent.py` con la nueva
  opción y cuándo usarla (comparar entre campos vs. dentro de un campo).
- [ ] Tests: agrupar por `Campo` sobre un DataFrame con 2 campos conocidos devuelve EV
  soportados y EV/ha agregados correctamente por campo; el comportamiento default (`Lote`)
  no cambia.
- [ ] Verificar manualmente con preguntas equivalentes a P11 y P15 de la ronda 2.

## Criterios de aceptación

- `soporte_animal(df, group_by="Campo", ...)` devuelve EV soportados y EV/ha agregados por
  `Campo`.
- El comportamiento default (agrupar por `Lote`) es idéntico al actual.
- `pytest` pasa completo.
- Las preguntas P11 y P15 de la ronda 2 (o su equivalente) son respondibles con gráfico.

## Fuera de alcance

- Agrupar por `Recurso` u otras columnas categóricas (evaluar solo si hay evidencia adicional
  de necesidad real).
- La ambigüedad de `Lote` entre campos distintos (eso es HANK-TECH-071).

## Tickets relacionados

- Descubierto en: HANK-TECH-085.
- Extiende: HANK-TECH-052.
- Relacionado: HANK-TECH-071.

## Reglas comunes

- Agregar la entrada de este ticket en `CHANGELOG.md` bajo `## [Sin publicar]` (categoría que
  corresponda), en una línea, con el id del ticket. Otros tickets corren en paralelo y también
  escriben `CHANGELOG.md`: editar con `Edit` insertando la línea, sin reescribir el archivo entero.
- No modificar archivos fuera de la lista `writes` registrada para este ticket en
  `02-System/tickets.json`.
- `TEST_CMD=.venv/bin/pytest -q`; `BUILD_CMD=python -m compileall src`. Ambos deben salir 0.
- **No invocar `claude` ni la API de Anthropic durante la implementación**: los tests corren sin red.
  La verificación contra las preguntas `M0xx` del golden set **no se hace en este ticket**: se
  concentra en HANK-TECH-164.
