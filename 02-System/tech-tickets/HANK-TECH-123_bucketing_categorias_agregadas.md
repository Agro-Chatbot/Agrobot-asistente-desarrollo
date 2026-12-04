---
domain: tech
type: tech-ticket
discovered_from: HANK-TECH-085
---

# HANK-TECH-123 — Bucketing de categorías agregadas no nativas (ej. "pasturas implantadas")

## Objetivo

Permitir que el agente responda preguntas que agrupan varios valores de una columna
categórica bajo una categoría de dominio que no existe como tal en el dataset (ej. "pasturas
implantadas" = todo `Recurso` distinto de "Campo natural").

## Contexto

La ronda 2 del jurado (HANK-TECH-085) confirmó que este tipo de agregación de dominio —una
categoría agregada que combina varios valores reales de una columna, y que el usuario nombra
en lenguaje natural sin saber los valores exactos del CSV— no es una tool ni un valor de
columna existente hoy en `src/chatbot/charts.py` (evidencia:
`docs/preguntas/validacion/validacion.json`,
`docs/preguntas/01-preguntas/01-preregistro.md` sección "Hallazgos posteriores al
pre-registro" 2026-09-12).

**Evidencia adicional (auditoría `20260914-185756`, `tipo=conocimiento_dominio`):**
- `definicion-pasturas-implantadas` (M040): no está definido si "pasturas implantadas"
  incluye verdeos anuales y promociones de raigrás o solo perennes base alfalfa/agropiro.
- `definicion-verdeos-recurso` (M047) y `verdeos-vs-promocion-raigras` (M048): el agente tomó
  "Promocion de raigras" como único proxy de "verdeos" sin regla del sistema.
Las definiciones de cada bucket (qué valores de `Recurso` lo componen) son parte del
refinamiento de este ticket: documentarlas (ADR o mapeo de dominio) antes de implementar, e
instruir al agente a declarar la limitación mientras el bucketing no exista. Evidencia: docs/preguntas/auditoria/FALTANTES.md; fragmentos en `docs/preguntas/modelo/_fragmentos/20260914-185756/`.

## Decisión resuelta (refinamiento 2026-09-15)

> **Precedencia:** esta sección tiene prioridad sobre `## Objetivo`, `## Tareas`,
> `## Criterios de aceptación` y `## Fuera de alcance` de abajo, que reflejan el estado del ticket
> antes del refinamiento. Ante contradicción, vale lo de acá.

- **Decisión:** **HANK-ADR-035** (`02-System/decisions/HANK-ADR-035_buckets_recurso_prompt.md`) cierra las dos
  decisiones abiertas. Mecanismo: **mapeo en el system prompt + `filters` multivalor** (HANK-ADR-034), no
  columna derivada. Taxonomía acordada con el usuario, con los valores literales del dataset:
  - `pasturas implantadas` = `Pastura consociada`, `Pastura de festuca`, `Pastura de agropiro`,
    `Pastura de agropiro y festuca`, `Pastura base alfalfa` (5);
  - `verdeos` = los 7 `Verdeo de *` (`Verdeo de invierno`, `Verdeo de avena`, `Verdeo de maiz`,
    `Verdeo de triticale`, `Verdeo de sorgo`, `Verdeo de raigras`, `Verdeo de verano`);
  - `promociones de raigrás` = `Promocion de raigras` + `Promocion intensiva de raigras`
    (**categoría propia, NO verdeos**);
  - `Silo de maiz` y `Campo natural`, cada uno su propia categoría.
- **Alcance ampliado:** absorbe la **regla de prompt** de HANK-TECH-152 (`cancelled`): "cuando la
  consulta compare dos o más valores de una columna, usá esa columna como `x` y `filters` con los
  valores pedidos; **nunca filtres por uno solo de los valores comparados**" (casos M034/M044).
- **Regla de explicación:** al usar un bucket, el agente **enumera en la explicación** qué valores
  concretos incluyó.
- **`writes` (autoritativo):** `src/chatbot/prompt/recursos.py`, `src/chatbot/prompt/filtros.py`,
  `tests/test_prompt.py`, `CHANGELOG.md`.
- **Criterios de aceptación (reemplazan a los de abajo):**
  - `.venv/bin/python -c "from chatbot.prompt import system_prompt; s=system_prompt('x'); assert 'Pastura base alfalfa' in s and 'Promocion intensiva de raigras' in s and 'pasturas implantadas' in s; print('ok')"`;
  - test en `tests/test_prompt.py` que verifique que los 5 valores del bucket "pasturas implantadas"
    y los 7 de "verdeos" están enumerados, y que las dos `Promocion*` **no** figuran dentro de
    "verdeos";
  - la regla de comparación multivalor está presente en `prompt/filtros.py`;
  - `.venv/bin/pytest -q` verde.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- Ninguna conocida.

## Tareas

- [ ] Relevar qué categorías agregadas de dominio son recurrentes en las preguntas reales
  (ronda 2 y futuras), más allá de "pasturas implantadas".
- [ ] Definir el mecanismo (requiere decisión antes de pasar a `ready`): mapeo explícito en el
  system prompt (Claude arma el filtro con los valores reales que componen la categoría) vs.
  un parámetro de filtro que acepte listas de valores (`filter_val` como lista) vs. una
  columna derivada pre-computada en `data.py`.
- [ ] Implementar el mecanismo elegido.
- [ ] Actualizar el system prompt con al menos el caso "pasturas implantadas" como ejemplo.
- [ ] Tests para el mecanismo elegido.
- [ ] Verificar manualmente con una pregunta real que use "pasturas implantadas" u otra
  categoría agregada equivalente.

## Criterios de aceptación

- Una pregunta que usa una categoría agregada conocida (ej. "pasturas implantadas") es
  respondible con gráfico, incluyendo correctamente todos los valores reales que la componen.
- `pytest` pasa completo.

## Fuera de alcance

- Un sistema genérico de taxonomías/sinónimos de dominio sin evidencia de necesidad más allá
  de los casos relevados.

## Tickets relacionados

- Descubierto en: HANK-TECH-085.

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
