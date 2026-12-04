---
domain: tech
type: tech-ticket
discovered_from: 20260914-V01_workflow_auditoria_y_chatbot_template
---

# HANK-TECH-126 — Registro de auditoría: `scripts/auditoria_preguntas.py` + `auditoria.json` / `AUDITORIA.md` / `FALTANTES.md`

## Objetivo

Registro hermano de `validacion.json` (HANK-ADR-023) que persiste una auditoría por `(id_modelo, corrida)`,
expone contexto/listado/registro para el orquestador (HANK-TECH-128), extrae boletas en Python testeable y
agrega los `faltantes` por `(tipo, clave)` en un reporte con mapeo a tickets.

## Contexto

Decisiones: **HANK-ADR-023** (registro hermano, derivados vs curados), HANK-ADR-024 (golden set), HANK-ADR-025
(boleta del auditor). Copiar el patrón de `scripts/validacion_preguntas.py`: `load_registry` /
`write_registry` atómico, `comando_contexto` (JSON a stdout), `listar-*` (un id por línea), `votar`
(payload por stdin) → acá `registrar`, `render`.

La extracción de boleta replica la lógica de `extraer_boleta` en `run-jurado.sh` (lee el output crudo
de `claude --output-format json`, chequea `is_error`, busca `re.search(r"\{.*\}", result, re.DOTALL)`,
valida campos) pero **como función Python** `extraer_boleta(raw_path, agente) -> dict` + subcomando,
para que `run-auditoria.sh` no repita el heredoc bash.

**Contrato del fragmento de corrida** (lo escribe `scripts/run_modelo.py`, HANK-TECH-127, que se
desarrolla en paralelo; este ticket lo asume tal cual y NO importa nada de `src/chatbot`):
`docs/preguntas/modelo/_fragmentos/<corrida>/<id>.json` con
`{schema_version: 1, id, grupo, variante, corrida, categoria, model, csv_rows, timestamp, duration_s,
dry_run, query, calls: [{name, input, error?}], summary, explanation, status}`;
`status ∈ {ok, ok_sin_texto, no_tool, failed, error}`; `corrida` = `YYYYMMDD-HHMMSS`. Es el esquema de
`scripts/run_pregunta.py` más `grupo`/`corrida`/`variante` (ver `_write_fragment` ahí).

Golden set: `docs/preguntas/modelo/preguntas_modelo.json` (HANK-TECH-124); leerlo con `json.load`, sin
importar `preguntas_modelo.py`.

- **Origen:** sesión `20260914-V01_workflow_auditoria_y_chatbot_template` (plan aprobado 2026-09-14).
- **Esfuerzo estimado:** L.
- **`writes`:** `scripts/auditoria_preguntas.py`, `docs/preguntas/auditoria/auditoria.json`, `docs/preguntas/auditoria/AUDITORIA.md`, `docs/preguntas/auditoria/FALTANTES.md`, `tests/test_auditoria_preguntas.py`, `CHANGELOG.md`.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- HANK-TECH-124 — **funcional** (existe `preguntas_modelo.json` con el esquema de HANK-ADR-024).

## Tareas

1. Esquema de `docs/preguntas/auditoria/auditoria.json`:
   `{schema_version: 1, generado_por, updated_at, corridas: [{corrida, fecha, model, n_fragmentos}],
   mapeo_tickets: {clave: {ticket, fuente, fecha}}, faltantes_agregados: [...], auditorias: [entrada]}`.
   Entrada — **derivados** (se pisan en `sync`): `id_auditoria` (`<id>@<corrida>`), `id`, `corrida`,
   `grupo`, `variante`, `categoria`, `pregunta`, `tool_esperada`, `estado_curacion_modelo`, `fragmento`
   (path relativo), `status_fragmento`, `tool_call` (`{tool, params}` de la última call, `null` si no hubo),
   `chart_error_en_algun_intento` (bool), `respondida` (`status ∈ {ok, ok_sin_texto, no_tool}`).
   **Curados** (se preservan): `boleta` (`null` o la boleta del auditor + `agente` + `fecha`),
   `revision_manual {hecha: false, fecha: null, por: null, notas: null}`.
2. Sembrar `mapeo_tickets` en el JSON inicial (fuente `seed HANK-TECH-126`, fecha 2026-09-14):
   `filtro-compuesto-campo-lote → HANK-TECH-118`, `ranking-top-n → HANK-TECH-119`, `columna-lluvia → HANK-TECH-120`,
   `columna-temperatura → HANK-TECH-120`, `mes-calendario-multianio → HANK-TECH-120`,
   `soporte-animal-por-campo → HANK-TECH-121`, `multiples-tool-calls → HANK-TECH-122`,
   `bucketing-pasturas-implantadas → HANK-TECH-123`.
3. Subcomandos de `scripts/auditoria_preguntas.py` (todos con `--registro PATH`, `--modelo PATH`,
   `--fragmentos DIR` opcionales para tests):
   - `sync [--corrida C]` (default: el último directorio de `_fragmentos/` por nombre): crea/actualiza
     entradas derivadas desde golden set + fragmentos, registra la corrida en `corridas`, preserva curados.
   - `contexto <id> [--corrida C]`: imprime `{id, corrida, pregunta_modelo: {…entrada del golden…},
     respuesta: {calls, summary, explanation, status}}`.
   - `listar-auditables [--corrida C] [--todas] [--id M007]`: respondidas o `status == error`, sin
     `boleta` (salvo `--todas`); un id por línea.
   - `extraer-boleta <raw.json> --agente auditor-respuestas`: imprime la boleta o
     `{"veredicto": "error", "score": null, "dimension": "error", "motivo": "<causa>", "faltantes": []}`;
     valida `veredicto ∈ {aprueba, aprueba_con_reservas, rechaza}`, `score` int 1-5, `dimension` y
     `motivo` no vacíos, `faltantes` lista con `tipo ∈ {dato, conocimiento_dominio, tool, prompt}` y
     `clave` no vacía; descarta silenciosamente `propuesta_respuesta_esperada` si no es un dict válido.
     Siempre exit 0.
   - `registrar <id> [--corrida C]`: boleta por stdin; reemplaza (no acumula); agrega `agente` y `fecha`.
   - `faltantes [--corrida C]`: agrega por `(tipo, clave)`: `n_preguntas`, `ids`, `descripciones`
     únicas, `propuestas` únicas, `ticket` (desde `mapeo_tickets`, `null` si no hay); escribe
     `docs/preguntas/auditoria/FALTANTES.md` (tabla ordenada por `n_preguntas` desc) y guarda el
     agregado en `faltantes_agregados`.
   - `render`: `docs/preguntas/auditoria/AUDITORIA.md` — encabezado "generado por … no editar a
     mano", contadores por veredicto y por `coincide_tool_esperada`, tabla por corrida
     `| id | variante | pregunta (70) | tool esperada | tool usada | veredicto | score | n faltantes |`.
   - `mapear-ticket <clave> <TECH-NNN>`: curado; fuente `manual`.
4. `tests/test_auditoria_preguntas.py` con fixtures temporales (golden mínimo de 3 entradas + 3
   fragmentos sintéticos + boletas crudas simuladas con el formato de `claude --output-format json`):
   `sync` crea/actualiza/preserva curados; `contexto`; `listar-auditables` por defecto / `--todas` /
   `--id`; `extraer-boleta` (archivo vacío, no JSON, `is_error: true`, sin JSON en `result`, `tipo`
   fuera de taxonomía → `error`; boleta válida → tal cual); `registrar` idempotente; `faltantes` agrupa
   dos preguntas con la misma `clave` y resuelve `ticket` desde `mapeo_tickets`; `render` contiene ids.
5. Dejar generados `auditoria.json` inicial (sin corridas, con `mapeo_tickets` sembrado),
   `AUDITORIA.md` y `FALTANTES.md` renderizados vacíos ("sin corridas").
6. `.venv/bin/pytest -q`; entrada en `CHANGELOG.md`.

## Criterios de aceptación

- `python3 scripts/auditoria_preguntas.py --help` lista los 8 subcomandos.
- `python3 -c "import json;d=json.load(open('docs/preguntas/auditoria/auditoria.json'));print(len(d['mapeo_tickets']), d['auditorias'])"` → `8 []`.
- `python3 scripts/auditoria_preguntas.py extraer-boleta /dev/null --agente auditor-respuestas` imprime `"veredicto": "error"` y sale 0.
- `head -5 docs/preguntas/auditoria/AUDITORIA.md | grep -ci "generado por"` ≥ 1.
- `grep -c "from chatbot\|import chatbot" scripts/auditoria_preguntas.py` = 0.
- `.venv/bin/pytest -q tests/test_auditoria_preguntas.py` verde; entrada en `CHANGELOG.md` con `HANK-TECH-126`.

## Fuera de alcance

- Correr el chatbot (HANK-TECH-127); invocar `claude` (HANK-TECH-128); captura al backlog (HANK-TECH-130).
- Tocar `scripts/validacion_preguntas.py`, `validacion.json`, `run-jurado.sh`.

## Clasificación de archivos

- `scripts/auditoria_preguntas.py` — GENÉRICO (solo lee JSON; sin imports de `src/chatbot`).
- `tests/test_auditoria_preguntas.py` — GENÉRICO.
- `docs/preguntas/auditoria/auditoria.json`, `AUDITORIA.md`, `FALTANTES.md` — DOMINIO (el
  `mapeo_tickets` sembrado es dato del proyecto; el template lo exporta con `mapeo_tickets: {}`).

## Tickets relacionados

- Depende de: HANK-TECH-124. Bloquea: HANK-TECH-128, HANK-TECH-130.
- Relacionado: HANK-ADR-018, HANK-ADR-023, HANK-ADR-025, HANK-TECH-127 (contrato del fragmento), HANK-TECH-118..123.

## Precisiones de la revisión (2026-09-14)

Estas precisiones tienen precedencia sobre el texto anterior del ticket.

- El fragmento de origen (`run_pregunta.py`) usa la clave `variant`; el contrato nuevo usa
  `variante`. `run_modelo.py` (HANK-TECH-127) escribe `variante`.
- `extraer-boleta`: si `veredicto == "aprueba"` y falta `faltantes`, normalizar a `[]` (no es error).
- Default de `--corrida` en `sync` (y en HANK-TECH-128): el mayor nombre de directorio de `_fragmentos/`
  que matchee `^\d{8}-\d{6}$`; se ignoran `dryrun-*`, ocultos y cualquier otro nombre.
- En fragmentos con `dry_run: true`, `csv_rows` es `0`: no es error.

## Reglas comunes

- Agregar la entrada de este ticket en `CHANGELOG.md` bajo `## [Sin publicar]` (categoría que
  corresponda), en una línea, con el id del ticket. Otros tickets corren en paralelo y también
  escriben `CHANGELOG.md`: editar con `Edit` insertando la línea, sin reescribir el archivo entero.
- No modificar archivos fuera de la lista `writes` registrada para este ticket en
  `02-System/tickets.json`.
- `TEST_CMD=.venv/bin/pytest -q`; `BUILD_CMD=python -m compileall src`. Ambos deben salir 0 al
  terminar.
- No invocar `claude` ni la API de Anthropic durante la implementación salvo que el ticket lo pida
  explícitamente (los tests deben correr sin red).

## Frontera genérico / dominio

Este workflow se exporta al `chatbot_template` (HANK-ADR-030). Cada archivo escrito se clasifica en el
ticket como:

- `GENÉRICO`: copiable tal cual a otro proyecto de chatbot.
- `GENÉRICO con bloque de dominio`: el conocimiento del proyecto vive en una sección delimitada por
  comentarios `# --- DOMINIO: <qué> ---` / `# --- FIN DOMINIO ---` (código) o bajo un heading que
  termina en `(reemplazar por proyecto)` (Markdown).
- `DOMINIO`: datos del proyecto, no se copia.

