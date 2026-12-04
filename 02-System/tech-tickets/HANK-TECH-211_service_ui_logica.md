---
domain: tech
type: tech-ticket
---

# HANK-TECH-211 — Capa `service.py` entre la UI y la lógica de IA

## Objetivo

Que `app.py` solo dibuje: carga de datos y consulta pasan por `chatbot.service` (`load_dataset()`,
`ask()`) y la UI recibe un `Reply(kind, text, image_png)`, sin importar `agent`, `charts` ni `matplotlib`.

## Contexto

Aporte del fork `danielkolod/AgroBot-Hank` (commit `5893301`, `src/chatbot/service.py`), referencia en
`/private/tmp/claude-501/-Users-mac-Asistente-04-Proyectos-Chatbot-Hank-agro/ee6f2568-232e-4e41-82f0-236a0b38faaf/scratchpad/fork/repo` (si no está: `gh repo clone danielkolod/AgroBot-Hank` en un directorio temporal). Decisión en HANK-ADR-050. Plan HANK-PLAN-006. Se porta adaptado a nuestro modelo: dos datasets
(`load_datasets()` → `dict` `tasas`/`precipitaciones` + schema), `Warehouse.from_datasets` siempre
activo y `answer(query, df, schema, history=, warehouse=)` con el historial en el formato actual
(lista de dicts `query`/`text`/`tool_call`/`img_bytes`, HANK-ADR-046). El fork tiene modo csv/sql y
`sql_agent.answer_sql`; nosotros no: no portar esa bifurcación.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

Ninguna

## Tareas

- [ ] `src/chatbot/service.py`: `MAX_QUERY_LEN = 2000`, `DatasetError`, `@dataclass(frozen=True) Reply`
      (`kind ∈ chart|text|invalid|error`, `text`, `image_png`, `tool_call` opcional para el historial)
      y `Dataset` (dfs, schema, warehouse, `caption` con nombre de archivo y filas por dataset).
- [ ] `load_dataset() -> Dataset`: envuelve `load_datasets()` + `Warehouse.from_datasets`; traduce
      `FileNotFoundError`/otros a `DatasetError` con mensaje amigable (el traceback a stderr).
- [ ] `ask(query, dataset, history) -> Reply`: valida vacío/largo (`invalid`), llama a `answer`,
      captura `ChartError`/`RuntimeError`/`Exception` con los mismos mensajes que hoy tiene `app.py`
      (`error`), serializa la figura a PNG, guarda `output/ultimo_grafico.png` como hoy y cierra la figura.
- [ ] `app.py`: usar solo `service` y `ui_theme`; misma UI que hoy (título, caption, ejemplos,
      historial); el historial se arma desde el `Reply` sin cambiar lo que recibe `answer`.
- [ ] `tests/test_service.py`: ask inválido (vacío, largo), chart (PNG no vacío), texto, error de
      `ChartError` y excepción genérica, con `answer` mockeado; `load_dataset` con archivo faltante.
- [ ] Entrada en CHANGELOG.md → [Sin publicar] → ### Changed

## Criterios de aceptación

- `grep -E "import (matplotlib|chatbot.agent|chatbot.charts)|from chatbot.(agent|charts)" app.py` no devuelve nada.
- `pytest -q tests/test_service.py` pasa; la suite completa no suma fallos a los 3 previos (HANK-TECH-189).
- El multi-turno sigue funcionando: `answer` recibe el historial con el mismo formato que antes.

## Fuera de alcance

- Rediseño visual de la UI (HANK-TECH-215). Proveedores LLM (HANK-TECH-213).

## Tickets relacionados

- Bloquea: HANK-TECH-215. Relacionado: HANK-ADR-050, HANK-ADR-046.

## Precisiones de la revisión

- Verificado contra el código: `load_datasets()` (`src/chatbot/data.py:56`) devuelve `(dfs, schema)` con
  `dfs = {"tasas": ...}` y suma `precipitaciones` solo si existe `config.PRECIP_CSV_PATH` (si falta, avisa a
  stderr y sigue). El `FileNotFoundError` solo sale si falta el CSV de tasas. `Warehouse.from_datasets`
  está en `src/chatbot/warehouse.py:53`.
- `answer(query, df, schema, history=None, warehouse=None)` (`src/chatbot/agent.py:79`) recibe en `df` el
  dict de datasets y devuelve `(fig, texto, tool_call)`. `fig` es `None` en las respuestas solo texto, y
  en modo SQL `tool_call` es el último SQL.
  `_history_messages` (`agent.py:59`) lee solo `query`, `text` y `tool_call` de cada turno, así que el
  historial que arma `app.py` desde el `Reply` tiene que conservar esas tres claves (`img_bytes` es solo
  para redibujar).
- Caché: hoy `app.py` usa `st.cache_data` para `load_datasets` y `st.cache_resource` para el
  `Warehouse` (una conexión DuckDB, que no se puede picklear). Con `service.load_dataset()` el `Dataset`
  entero (que incluye el warehouse) va con `st.cache_resource`.
- `Dataset.caption` reemplaza el caption actual de `app.py` (`config.CSV_PATH.name` /
  `config.PRECIP_CSV_PATH.name` + filas por dataset) y contempla que falte `precipitaciones`.
- Mensajes de error a conservar (hoy en `app.py`): dataset no encontrado → "No se pudo cargar el dataset.
  Verificá la configuración del servidor."; otro error de carga → "Error al cargar el dataset. Contactá
  al administrador."; `ChartError` / `RuntimeError` / genérico → los tres textos actuales; vacío y
  demasiado largo → los dos `st.warning` actuales (`kind="invalid"`).
- No existe `tests/test_service.py` ni ningún test de `app.py`: el test nuevo mockea `chatbot.service.answer`
  (y `load_datasets` para el caso de archivo faltante), así que no necesita red ni API key.
