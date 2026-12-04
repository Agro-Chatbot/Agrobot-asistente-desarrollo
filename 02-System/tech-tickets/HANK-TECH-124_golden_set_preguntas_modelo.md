---
domain: tech
type: tech-ticket
discovered_from: 20260914-V01_workflow_auditoria_y_chatbot_template
---

# HANK-TECH-124 — Golden set: `scripts/preguntas_modelo.py` consolida las preguntas existentes en `preguntas_modelo.json`

## Objetivo

Crear el golden set de preguntas modelo como JSON fuente de verdad (HANK-ADR-024) con un script
determinista que consolida las 68 entradas existentes (20 de ronda 1 + 24×2 variantes de ronda 2),
migra `tool_esperada` / expectativa desde el pre-registro, y expone `agregar` con dedup para que la
skill de generación (HANK-TECH-129) sume preguntas nuevas sin editar el JSON a mano.

## Contexto

Decisión: **HANK-ADR-024** (`02-System/decisions/HANK-ADR-024_formato_golden_set.md`): una entrada por texto,
ids `M###` append-only, `grupo` + `variante`, `hash_texto` como clave de dedup, `respuesta_esperada`
como rúbrica, `estado_curacion`. Registro hermano: HANK-ADR-023.

Fuentes (solo lectura):
- `docs/preguntas/00-preguntas_ejemplo.md` — ronda 1, 20 preguntas, formato `1. ✅ texto` bajo
  `## A. Categoría`. Parser existente: `parse_ejemplo(path)` en `scripts/validacion_preguntas.py`
  (devuelve dicts `{numero, categoria, pregunta, respondida}`).
- `docs/preguntas/01-preguntas/01-preguntas.md` y `01-preguntas_normalizadas.md` — ronda 2, 24
  preguntas `- **Pxx** — texto` bajo `## Categoría`. Parser existente: `parse(path)` en
  `scripts/preguntas_io.py` (devuelve `{id, categoria, texto}`).
- `PREREGISTRO_RONDA2` (dict `numero -> {tool_esperada, motivo, veredicto_esperado{literal, normalizada}}`)
  importable desde `scripts/validacion_preguntas.py`.

Importar los scripts hermanos como lo hace `tests/test_validacion_preguntas.py`
(`sys.path.insert(0, str(PROJECT_ROOT / "scripts"))`). Escritura atómica: copiar el patrón
`write_registry` de `validacion_preguntas.py` (`tempfile.mkstemp` + validar + `os.replace`).

Los ids de `validacion.json` (`00-preguntas_ejemplo:07`, `01-preguntas:07:literal`,
`01-preguntas:07:normalizada`) se guardan en `origen.id_origen` para trazabilidad (HANK-ADR-023).

- **Origen:** sesión `20260914-V01_workflow_auditoria_y_chatbot_template` (plan aprobado 2026-09-14).
- **Esfuerzo estimado:** M.
- **`writes`:** `scripts/preguntas_modelo.py`, `docs/preguntas/modelo/preguntas_modelo.json`, `docs/preguntas/modelo/PREGUNTAS_MODELO.md`, `tests/test_preguntas_modelo.py`, `CHANGELOG.md`.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

Ninguna (HANK-ADR-024 ya aceptada).

## Tareas

1. Crear `scripts/preguntas_modelo.py` con subcomandos (`argparse`):
   - `build [--registro PATH]`: consolida las fuentes en `docs/preguntas/modelo/preguntas_modelo.json`.
   - `render [--registro PATH]`: genera `docs/preguntas/modelo/PREGUNTAS_MODELO.md`.
   - `agregar [--registro PATH]`: lee JSON por stdin
     `{"preguntas": [{"categoria", "pregunta", "variante"?, "grupo"?, "tool_esperada"?, "respuesta_esperada"?, "fuente"?}]}`,
     dedup por `hash_texto`, asigna el siguiente `M###`, `origen.tipo = "generada"`,
     `estado_curacion = "propuesta"` si trae `respuesta_esperada`, si no `sin_curar`; imprime
     `agregar: N nuevas, K duplicadas (ids)`; exit 0.
   - `listar [--categoria X] [--variante V] [--estado E] [--categorias]`: una línea por entrada
     (`id<TAB>grupo/variante<TAB>categoria<TAB>pregunta`); con `--categorias` imprime solo el
     catálogo de categorías distintas, una por línea.
   - `mostrar <id>`: imprime la entrada completa en JSON.
2. Esquema de cada entrada (HANK-ADR-024):
   `id` (`M%03d`), `grupo` (`E01..E20` ronda 1; `P01..P24` ronda 2; `G%03d` generadas),
   `variante` (`unica` | `literal` | `normalizada` | `generada`),
   `origen` `{tipo: ronda1|ronda2|generada, archivo, id_origen, fecha_alta}`,
   `categoria` (string original), `pregunta`, `hash_texto` (NFKD → sin diacríticos → minúsculas → sin
   puntuación → espacios colapsados → `sha1[:12]`), `tags` (lista; `respondible_declarada` si la
   pregunta de ronda 1 tiene ✅), `tool_esperada` (ronda 2: de `PREREGISTRO_RONDA2`; ronda 1: `null`),
   `expectativa_preregistrada` (ronda 2: `veredicto_esperado[variante]` + `motivo`; ronda 1: `null`),
   `respuesta_esperada` `{resumen: null, debe_incluir: [], no_debe: [], salvedades: []}`,
   `estado_curacion` (`migrada` si trae `tool_esperada`, si no `sin_curar`), `notas: null`,
   `huerfana: false`.
   Top-level: `{"schema_version": 1, "generado_por": "scripts/preguntas_modelo.py", "updated_at", "preguntas": [...]}`.
3. `build` idempotente: orden determinista (ronda 1 por número; ronda 2 por número, `literal` antes
   que `normalizada`); asigna ids nuevos solo a `hash_texto` no vistos; preserva los campos curados
   (`tool_esperada` si `estado_curacion != sin_curar`, `respuesta_esperada`, `estado_curacion`, `notas`)
   de las entradas existentes; nunca borra (marca `huerfana: true` si el texto desaparece de la fuente
   y `origen.tipo != generada`).
4. `render`: encabezado "Generado por `scripts/preguntas_modelo.py render` — no editar a mano",
   contadores (total, por `estado_curacion`, por `variante`) y una tabla por categoría:
   `| id | grupo/variante | pregunta (truncada a 70) | tool_esperada | estado_curacion |`.
5. La función `build` que conoce las fuentes de este proyecto va dentro de un bloque
   `# --- DOMINIO: fuentes de preguntas de este proyecto ---` / `# --- FIN DOMINIO ---`; esquema,
   hash, dedup, `agregar`, `listar`, `mostrar` y `render` quedan fuera del bloque (genéricos).
6. `tests/test_preguntas_modelo.py` (sobre archivos temporales; `--registro` apunta a `tmp_path`):
   `build` con las fuentes reales genera 68 entradas (test de integración de lectura, sin escribir en
   `docs/`); dedup en `agregar`; preservación de curados en re-`build`; `hash_texto` invariante a
   mayúsculas/acentos/espacios/puntuación; `render` contiene todas las ids; `listar --categorias`.
7. Correr `python3 scripts/preguntas_modelo.py build && python3 scripts/preguntas_modelo.py render`
   para dejar los dos artefactos generados en `docs/preguntas/modelo/`.
8. `.venv/bin/pytest -q`; entrada en `CHANGELOG.md`.

## Criterios de aceptación

- `python3 -c "import json;d=json.load(open('docs/preguntas/modelo/preguntas_modelo.json'));print(len(d['preguntas']))"` → `68`.
- `python3 -c "import json;from collections import Counter;d=json.load(open('docs/preguntas/modelo/preguntas_modelo.json'));print(Counter(p['variante'] for p in d['preguntas']))"` → `unica: 20, literal: 24, normalizada: 24`.
- `python3 -c "import json;d=json.load(open('docs/preguntas/modelo/preguntas_modelo.json'));print(sum(1 for p in d['preguntas'] if p['tool_esperada']))"` → `48`.
- `python3 scripts/preguntas_modelo.py build` corrido dos veces deja el JSON idéntico salvo `updated_at`: `cp docs/preguntas/modelo/preguntas_modelo.json /tmp/a.json && python3 scripts/preguntas_modelo.py build && python3 -c "import json;a=json.load(open('/tmp/a.json'));b=json.load(open('docs/preguntas/modelo/preguntas_modelo.json'));a.pop('updated_at');b.pop('updated_at');assert a==b;print('idempotente')"`.
- `cp docs/preguntas/modelo/preguntas_modelo.json /tmp/pm.json && echo '{"preguntas":[{"categoria":"A. Tasas de crecimiento","pregunta":"¿Cuál es la tasa de crecimiento promedio (Kg MS/ha/día) por tipo de recurso forrajero?"}]}' | python3 scripts/preguntas_modelo.py agregar --registro /tmp/pm.json` → `agregar: 0 nuevas, 1 duplicadas (M001)`.
- `python3 -c "import json;from collections import Counter;d=json.load(open('docs/preguntas/modelo/preguntas_modelo.json'));print(Counter(p['estado_curacion'] for p in d['preguntas']))"` → `migrada: 48, sin_curar: 20`.
- `python3 -c "import json;d=json.load(open('docs/preguntas/modelo/preguntas_modelo.json'));print(sum(1 for p in d['preguntas'] if 'respondible_declarada' in p['tags']))"` → `16`.
- `grep -c "^| M0" docs/preguntas/modelo/PREGUNTAS_MODELO.md` ≥ 68.
- `grep -c "DOMINIO: fuentes" scripts/preguntas_modelo.py` = 1.
- `.venv/bin/pytest -q` verde; entrada en `CHANGELOG.md` con `HANK-TECH-124`.

## Fuera de alcance

- Curar `respuesta_esperada` (queda vacía o `migrada`).
- Correr preguntas contra el chatbot (HANK-TECH-127) o auditarlas (HANK-TECH-126/128).
- Re-taxonomizar categorías.
- Tocar `scripts/validacion_preguntas.py`, `scripts/preguntas_io.py` o `validacion.json`.

## Clasificación de archivos

- `scripts/preguntas_modelo.py` — GENÉRICO con bloque de dominio (`build`).
- `tests/test_preguntas_modelo.py` — GENÉRICO (el test de integración con fuentes reales marcado con
  un comentario `# DOMINIO`).
- `docs/preguntas/modelo/preguntas_modelo.json`, `PREGUNTAS_MODELO.md` — DOMINIO.

## Tickets relacionados

- Bloquea: HANK-TECH-126, HANK-TECH-127, HANK-TECH-129.
- Relacionado: HANK-ADR-023, HANK-ADR-024, HANK-ADR-019, HANK-TECH-081, HANK-TECH-082, HANK-TECH-084.

## Precisiones de la revisión (2026-09-14)

Estas precisiones tienen precedencia sobre el texto anterior del ticket.

- `tool_esperada` se migra **literal** desde `PREREGISTRO_RONDA2`, incluido el valor `"ninguna"`
  (18 de 24 preguntas; significa "no expresable con una sola tool"). Es un string válido del
  dominio, **no** se normaliza a `null`. Por eso el criterio es 48 con `tool_esperada` y 48 `migrada`.
- `PREREGISTRO_RONDA2` está indexado por `int` (1..24 = número de `Pxx`), no por `"P01"`.
- `grupo` de ronda 1: `f"E{numero:02d}"`; ronda 2: el `id` del parser (`P01`).
- `hash_texto`: `unicodedata.normalize("NFKD", s)` → quitar marcas combinantes → `lower()` → quitar
  todo lo que no sea `[a-z0-9 ]` → colapsar espacios → `strip()` → `sha1(...).hexdigest()[:12]`.
- `write_registry` de `validacion_preguntas.py` se **copia** (no se importa: tiene prefijo y
  validador propios).
- Las categorías de ronda 2 no llevan letra (`Comparación entre Lotes (…)`); `listar --categorias`
  las lista tal cual, sin unificar con `A. Tasas…`.
- `tags`: `respondible_declarada` para las 16 preguntas con ✅ de ronda 1 (las 4 con ⏳ no lo llevan).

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

