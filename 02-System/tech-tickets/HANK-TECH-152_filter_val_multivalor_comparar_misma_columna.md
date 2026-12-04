---
domain: tech
type: tech-ticket
discovered_from: auditoria:20260914-185756
---

# HANK-TECH-152 — `filter_val` multivalor (lista/`isin`) y regla para comparar valores de una misma columna

## Objetivo

Permitir que `filter_val` acepte una lista de valores (`isin`) en `_apply_filters`
(`src/chatbot/charts.py`) y en los schemas de `TOOLS`, para que "A vs B" produzca un gráfico
con solo esas categorías; y que el system prompt indique que, al comparar dos o más valores de
una columna, no se filtre por uno solo de ellos.

## Contexto

`_apply_filters` (HANK-TECH-051) admite un único `filter_val` por igualdad exacta. HANK-TECH-118
(filtro compuesto de dos columnas) dejó explícitamente fuera de alcance "filtros por múltiples
*valores* de una misma columna". La auditoría de completitud (corrida `20260914-185756`) trae
ahora la evidencia:

- `filtro-multivalor-categoria` (M033, M034) y `filtro-multivalor` (M044), `tipo=tool`:
  comparar alfalfa vs festuca, o LA FRANCIA vs La Oración, obliga a graficar los 12 recursos
  / todos los campos y extraer los dos en texto.
- `no-filtrar-dimension-comparada` (M034) y `filtro-excluye-valor-comparado` (M044),
  `tipo=prompt`: el agente filtró por **uno** de los dos valores comparados y dejó afuera al
  otro; la expectativa pre-registrada era `x=Recurso`/`x=Campo` sin filtro.

Evidencia: `docs/preguntas/auditoria/FALTANTES.md` y
`docs/preguntas/modelo/_fragmentos/20260914-185756/M033.json`, `M034.json`, `M044.json`.

## Decisión resuelta (refinamiento 2026-09-15)

> **Precedencia:** esta sección tiene prioridad sobre `## Objetivo`, `## Tareas`,
> `## Criterios de aceptación` y `## Fuera de alcance` de abajo, que reflejan el estado del ticket
> antes del refinamiento. Ante contradicción, vale lo de acá.

- **Decisión: este ticket queda `cancelled`** (fusionado). Su contenido se redistribuye sin pérdida:
  - **implementación** (`filter_val` multivalor con `isin`) → **HANK-TECH-118**, dentro del parámetro
    `filters` de **HANK-ADR-034** (una sola forma para compuesto y multivalor);
  - **regla de prompt** ("al comparar valores de una columna, usá esa columna como `x` y `filters`
    con los valores; nunca filtres por uno solo") → **HANK-TECH-123**.
- El archivo se conserva para trazabilidad de las 5 preguntas que lo respaldaban.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- HANK-TECH-118 (misma función `_apply_filters` y mismos schemas; serializar. Si HANK-TECH-118 define
  listas paralelas `filter_cols`/`filter_vals`, este ticket debe encajar en ese diseño).

## Tareas

- [ ] `_apply_filters`: aceptar `filter_val` como `str | list[str]`; con lista, usar `isin`
  y validar la existencia de **cada** valor (levantar `ChartError` listando los inexistentes
  y los valores válidos, como hoy).
- [ ] Actualizar los schemas JSON de `bar_chart`, `line_chart`, `pie_chart`,
  `scatter_plot`, `histogram` y `soporte_animal` (`anyOf` string/array).
- [ ] `_system_prompt`: "cuando la consulta compare dos o más valores de una columna
  categórica, usá esa columna como `x` y `filter_val` como lista con los valores pedidos; nunca
  filtres por uno solo de los valores comparados".
- [ ] Tests: lista de dos valores devuelve exactamente esas categorías; lista con un valor
  inexistente levanta `ChartError`; `str` simple sigue funcionando igual.
- [ ] Verificación manual contra M033, M034 y M044.

## Criterios de aceptación

- "Comparame alfalfa y festuca" produce un gráfico con solo esas barras y la explicación
  cuantifica la diferencia.
- Un valor inexistente dentro de la lista se reporta con `ChartError` legible.
- `pytest` pasa completo.

## Fuera de alcance

- Filtro sobre dos columnas distintas (HANK-TECH-118).
- Desambiguación de nombres coloquiales (HANK-TECH-151).

## Tickets relacionados

- Descubierto en: auditoría `20260914-185756` (HANK-TECH-132).
- Serializar con: HANK-TECH-118 (que lo dejó fuera de alcance).
- Relacionado: HANK-TECH-051, HANK-TECH-151.
