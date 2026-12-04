---
domain: tech
type: decision
---

# HANK-PLAN-002 — Agregar el dataset de precipitaciones (`Campo_precipitaciones_2018-2026.csv`)

Sesión: `20261103-V01_agregar_csv_precipitaciones` · S-180 · `/construir 1-5`

## Contexto

Hoy el agente trabaja con un único dataset, `data/tasas_crecimiento_tapalqueii.csv`. Se carga vía
`CSV_PATH` (`config.py`) con `load_csv`, y su `schema_summary` va al system prompt
(`prompt/base.py`, "un único dataset"). Las tools reciben ese df en
`registry.run_tool(name, df, params)`. Además, `prompt/clima.py` (HANK-ADR-033) le ordena al
agente declarar que **no hay** datos de lluvia.

El usuario dejó `data/Campo_precipitaciones_2018-2026.csv` y quiere que el chatbot lo use como
usa el de tasas.

Perfil del CSV:
- 19.968 filas: 32 campos × 624 péntadas. Rango 2018-01-01..2026-08-26, sin duplicados ni nulos.
- Columnas: `CAMPO, lat, lon, Atributo (= "<fecha>_precipitation"), fecha (int YYYYMMDD), año, mes, dia, milimetros`.
- `milimetros` es el acumulado de cada péntada (aprox. 5 días): min 0,24, media 13, max 129,6.
- **Encoding mixto**: el header está en latin-1 (`a\xf1o`) y los datos en UTF-8 (`Santa Fé`).
  Leído en UTF-8, los 32 campos coinciden exactamente con los `Campo` de tasas.

Decisión del usuario: se carga como **segundo dataset** y las tools existentes reciben un
parámetro `dataset` para elegir sobre cuál operan.

## Estrategia

1. **Carga** (`data.py`):
   - `load_precipitaciones(path)` lee el CSV original con `encoding_errors="replace"`. No hay
     archivo derivado ni script de conversión, así que si el usuario re-exporta el CSV sigue
     funcionando.
   - Renombra las columnas: `CAMPO→Campo`, `fecha→Fecha` (parseada `%Y%m%d`),
     `milimetros→Precipitación mm`. Descarta `Atributo/año/mes/dia/lat/lon`.
   - Aplica `enrich_temporal`, que agrega `Anio/Estacion/Mes`.
   - `load_datasets()` devuelve `({"tasas": df, "precipitaciones": dp}, schema)`. El schema es
     `schema_summary` de cada dataset, cada uno bajo su encabezado (`### Dataset tasas`,
     `### Dataset precipitaciones`).
   - Si el CSV de lluvias no existe, carga solo tasas e imprime un aviso por stderr.
   - `config.PRECIP_CSV_PATH` tiene como default `data/Campo_precipitaciones_2018-2026.csv`.
2. **Tools** (`charts/registry.py`):
   - `run_tool(name, df, params)` acepta un DataFrame (comportamiento actual, tests intactos) o un
     dict de DataFrames.
   - Saca `dataset` de `params` (default `"tasas"`) y elige el df. Si el dataset no existe o no
     está cargado, levanta `ChartError`.
   - `tool_schemas()` inyecta la propiedad `dataset` (enum `tasas|precipitaciones`) en
     `bar_chart`, `line_chart`, `scatter_plot`, `histogram` y `pie_chart`, en un solo lugar y sin
     tocar `basic.py`.
   - `soporte_animal` no recibe la propiedad: es solo para tasas.
3. **Prompt**:
   - `base.py` pasa a describir "dos datasets" y a exigir el `dataset` correcto.
   - `clima.py` se reescribe:
     - Lluvia disponible en `precipitaciones`: mm acumulados por péntada; `agg="sum"` para
       totales (mes/campaña) y `mean` solo para "lluvia promedio por péntada".
     - Cobertura: 2018 completo, 2026 parcial hasta el 26-08. Tasas arranca en 2019.
     - Temperatura sigue ausente.
     - Sin atribución causal entre lluvia y tasa: el cruce de una contra la otra no está en el
       alcance de este plan.
     - "Año seco" pasa a poder responderse con mm totales, contra la media del campo.
4. **Callers**:
   - `app.py`, `scripts/run_pregunta.py`, `run_modelo.py`, `demo_preguntas.py`,
     `graficos_respuestas.py` y `simular_pregunta.py` pasan a usar `load_datasets()`.
   - `answer`/`answer_trace` no cambian su firma: el `df` que reciben pasa a ser el dict.

## Tickets

| ID | Título | P | depends_on | writes | Criterio de aceptación |
|---|---|---|---|---|---|
| HANK-TECH-192 | Cargar el CSV de precipitaciones como segundo dataset (`load_precipitaciones`, `load_datasets`, `PRECIP_CSV_PATH`) | P1 | — | `src/chatbot/config.py`, `src/chatbot/data.py`, `tests/test_data_precipitaciones.py`, `.env.example` | Con un CSV sintético de header latin-1 y datos UTF-8, sale `Campo/Fecha/Precipitación mm/Anio/Estacion/Mes`, y `Santa Fé` sale bien. Sobre el CSV real hay 19.968 filas y 32 campos iguales a los de tasas. pytest verde |
| HANK-TECH-193 | Parámetro `dataset` en las tools genéricas (`registry.run_tool` / `tool_schemas`) | P1 | — | `src/chatbot/charts/registry.py`, `tests/test_registry_dataset.py` | `bar_chart(dataset="precipitaciones", x="Anio", y="Precipitación mm", agg="sum")` opera sobre el df de lluvias. Sin `dataset` usa tasas. Un df suelto sigue andando. Un dataset inválido da `ChartError`. `soporte_animal` no expone `dataset` |
| HANK-TECH-194 | System prompt para dos datasets: `base.py` + reescritura de `clima.py` (supersede ADR-033) | P1 | — | `src/chatbot/prompt/base.py`, `src/chatbot/prompt/clima.py`, `tests/test_prompt.py` | El prompt nombra ambos datasets, la regla de `agg=sum` para mm, la cobertura y que no hay atribución causal. Los tests de clima se reemplazan por los de la regla nueva. pytest verde |
| HANK-TECH-195 | Cablear `load_datasets()` en la app y los scripts de corrida | P1 | 192, 193 | `app.py`, `scripts/run_pregunta.py`, `scripts/run_modelo.py`, `scripts/demo_preguntas.py`, `scripts/graficos_respuestas.py`, `scripts/simular_pregunta.py` | La app muestra el caption de los dos datasets. `run_pregunta.py --dry-run` carga ambos. Un `answer_trace` con un cliente fake y `dataset="precipitaciones"` devuelve un summary en mm. pytest verde |

Cada ticket termina con su entrada en `CHANGELOG.md`, en `[Sin publicar]`, bajo `### Added` o
`### Changed` según corresponda.

**Olas**:
- Ola 1: 192, 193 y 194, en paralelo; sus `writes` no se cruzan.
- Ola 2: 195.

## ADR

**HANK-ADR-044 — El dataset de precipitaciones entra como segundo dataset con parámetro `dataset` en las tools.**
- Opciones consideradas: segundo dataset con `dataset`, tool dedicada, join en el mismo df. El
  join se descarta porque duplicaría los mm por cada lote y recurso.
- **Supersede HANK-ADR-033**: la lluvia deja de ser una variable ausente y la temperatura se
  mantiene ausente.
- Matiza el "un solo CSV" del alcance del MVP: hasta dos datasets, fijos por config.

## Backlog (se captura, no se ejecuta)

- **HANK-TECH-196**, pending, P2: tool de cruce lluvia vs tasa de crecimiento por campo y
  período, para el caso de uso de impacto de sequía. Se deja fuera porque la pregunta de alcance
  quedó sin respuesta y "de la misma forma" no lo pide.
- Las entradas del golden set (`docs/preguntas/modelo/`) que esperan `no_tool` ante preguntas de
  lluvia quedan obsoletas. Va como nota en HANK-TECH-194 → ticket de curación HANK-TECH-197,
  pending, P2.

## Verificación

- `.venv/bin/python -m pytest -q`.
- Smoke de carga: `.venv/bin/python -c "from chatbot.data import load_datasets; d,s=load_datasets(); print({k:len(v) for k,v in d.items()}); print(s[:600])"`.
- Una pregunta real o simulada: `scripts/simular_pregunta.py` o `run_pregunta.py`, con
  "¿Cuánto llovió por año en Il Garda?". Lo esperable es un `bar_chart` con
  `dataset=precipitaciones` y `agg=sum`.
- Validación manual en Streamlit: `streamlit run app.py`, una pregunta de lluvia y una de tasas.
