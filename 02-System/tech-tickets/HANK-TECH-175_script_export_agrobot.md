---
domain: tech
type: tech-ticket
discovered_from: 20260915-V25_github_agrobot_hank
---

# HANK-TECH-175 — `scripts/export_agrobot.py`: export de la solución por lista blanca + overlay

## Objetivo

Un script determinista que copia la solución del chatbot (lista blanca de paths) más un overlay
de archivos propios del repo publicado a `../AgroBot-Hank/`, de forma idempotente y sin tocar el
`.git/` del destino ni nada fuera de lo que exporta.

## Contexto

HANK-ADR-039: lo publicado en GitHub es la solución, no el toolkit; el mecanismo es export + push
manual desde un clon hermano. La solución está repartida entre la raíz (`app.py`,
`pyproject.toml`), `src/`, `tests/` y `docs/`, así que la lista blanca es explícita. Los archivos
que existen **solo** en el repo publicado (README, `.gitignore`, LICENSE, `data/sample.csv`
sintético) viven en `export/AgroBot-Hank/` (HANK-TECH-176) y se copian encima del resultado.

- **Origen:** sesión `20260915-V25_github_agrobot_hank`, HANK-ADR-039.
- **Esfuerzo estimado:** M.
- **`writes`:** `scripts/export_agrobot.py`, `tests/test_export_agrobot.py`, `CHANGELOG.md`.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

Ninguna (corre en paralelo con HANK-TECH-174 y HANK-TECH-176; no requiere que el overlay exista: si
`export/AgroBot-Hank/` falta, el script lo informa y sigue).

## Diseño

- `MANIFEST`: lista de pares `(src, dest)` relativos (dest `None` = mismo path). Entradas
  (todas verificadas existentes el 2026-09-15):
  - `app.py`, `.streamlit/config.toml`, `src/chatbot/` (dir), `pyproject.toml`,
    `requirements.txt`, `.env.example`.
  - `tests/conftest.py`, `tests/test_agent.py`, `tests/test_agent_explain_leak.py`,
    `tests/test_charts.py`, `tests/test_charts_filtros.py`, `tests/test_charts_soporte.py`,
    `tests/test_data.py`, `tests/test_prompt.py`. **No** los 8 tests del workflow de auditoría
    (`test_auditor_respuestas_agente`, `test_auditoria_preguntas`, `test_preguntas_io`,
    `test_preguntas_modelo`, `test_run_auditoria`, `test_run_jurado_extraer_boleta`,
    `test_run_modelo`, `test_validacion_preguntas`), que importan de `scripts/`.
  - `docs/api_src_chatbot.md`, `docs/flujo_producto.md`, `docs/diagrams/product_flow.mmd`,
    `docs/diagrams/product_flow.svg`, `docs/diagrams/product_flow.png`.
    **No** `docs/arquitectura_sistema.md`: documenta la capa agéntica del toolkit (agentes,
    scripts, reglas), no el chatbot.
  - `docs/presentaciones/` (dir), `docs/00-primeras_aproximaciones.md`.
  - `docs/preguntas/00-preguntas_ejemplo.md`, `docs/preguntas/modelo/preguntas_modelo.json`
    (golden set, 68 entradas).
  - ADR de producto, copiadas verbatim de `02-System/decisions/` a `docs/decisiones/<mismo
    nombre>` (18 archivos): `HANK-ADR-001_entorno_python.md`,
    `HANK-ADR-002_tools_predefinidas_vs_codegen.md`, `HANK-ADR-003_streamlit_ui.md`,
    `HANK-ADR-004_sdk_anthropic_sin_abstraccion.md`, `HANK-ADR-006_campaña_forrajera_año_calendario.md`,
    `HANK-ADR-007_estaciones_hemisferio_sur.md`, `HANK-ADR-008_columnas_derivadas_binning_temporal.md`,
    `HANK-ADR-009_interfaz_filtros_tools.md`, `HANK-ADR-010_modelo_calculo_soporte_animal.md`,
    `HANK-ADR-021_superficie_visual_streamlit.md`, `HANK-ADR-022_adopcion_estilo_minimalista_ui.md`,
    `HANK-ADR-032_prompt_paquete_secciones.md`, `HANK-ADR-033_sin_datos_climaticos_mvp.md`,
    `HANK-ADR-034_filtros_compuestos_multivalor.md`, `HANK-ADR-035_buckets_recurso_prompt.md`,
    `HANK-ADR-036_comparacion_series_group_by.md`, `HANK-ADR-037_respuestas_sin_tool_call.md`,
    `HANK-ADR-038_equivalencias_ev_categoria.md`. Declararlas en el manifest como un dir virtual
    (`("02-System/decisions/HANK-ADR-001_entorno_python.md", "docs/decisiones/HANK-ADR-001_entorno_python.md")`,
    etc.) y tratar `docs/decisiones/` como raíz gestionada (ver semántica abajo).
- `OVERLAY_DIR = export/AgroBot-Hank/` (lo escribe HANK-TECH-176): sus archivos se suman al conjunto
  deseado con prioridad sobre el manifest (mismo path relativo → gana el overlay). Si el dir no
  existe, el script avisa por stderr y sigue (permite testear el script antes de HANK-TECH-176).
- CLI: `python3 scripts/export_agrobot.py [--dest PATH] [--dry-run]`. `--dest` default
  `<repo>/../AgroBot-Hank`.
- Semántica (sync por diff, no borrar-y-copiar): el script construye el **conjunto deseado**
  `{path_relativo_en_dest: path_fuente}` a partir de manifest + overlay (expandiendo dirs,
  ignorando `__pycache__/` y `*.pyc`), lo compara con el destino y clasifica cada archivo en
  `nuevo` (no existe en dest), `actualizado` (existe con bytes distintos), `sin cambios`, y
  `borrado` (existe en dest bajo una **raíz gestionada** y no está en el conjunto deseado).
  Raíces gestionadas = los dests de las entradas de tipo dir del manifest (`src/chatbot/`,
  `docs/presentaciones/`, `docs/decisiones/`) más los dirs del overlay. Fuera de esas raíces el
  script solo escribe los archivos del conjunto deseado y nunca borra nada; `dest/.git/` es
  intocable siempre. `--dry-run` imprime la clasificación y no escribe. Sin `--dry-run` aplica
  copias (`shutil.copy2`, creando dirs) y borrados (archivos; dirs que quedan vacíos también).
- Guardas (exit ≠ 0 con mensaje claro, antes de escribir nada): una fuente del manifest no
  existe; una fuente del manifest matchea `FORBIDDEN` = `.env`, `.env.*` (salvo `.env.example`),
  `data/**`, `history/**`, `.claude/**`, `docs/sessions/**`, `02-System/tickets.json`,
  `02-System/tech-tickets/**` (los datos publicados vienen **solo** del overlay); un archivo del
  overlay se llama `.env` o `.env.*` (salvo `.env.example`); `--dest` no existe (no crea el clon,
  eso es HANK-TECH-177) — con `--dry-run` se tolera y se reporta todo como `nuevo`. Si `dest/.git/`
  no existe se advierte por stderr pero no se aborta.
- Salida: resumen `nuevos: N, actualizados: M, borrados: K, sin cambios: J` y exit 0.

## Tareas

1. Escribir `scripts/export_agrobot.py` (stdlib: `argparse`, `pathlib`, `shutil`, `filecmp` o
   comparación de bytes; sin deps nuevas), con `MANIFEST`, `OVERLAY_DIR`, `FORBIDDEN` a nivel
   módulo y una función `export(repo_root, dest, *, dry_run=False, manifest=None,
   overlay_dir=None) -> dict` (contadores + listas por categoría) reutilizable desde tests.
2. `tests/test_export_agrobot.py` con `tmp_path` y un repo de juguete (no el real), pasando
   `manifest`/`overlay_dir` explícitos: copia respeta `(src, dest)`; entrada dir se expande y
   `__pycache__`/`*.pyc` se ignoran; el overlay pisa un archivo del manifest con el mismo path;
   un archivo stale bajo una raíz gestionada se borra; un archivo ajeno fuera de las raíces
   gestionadas y `dest/.git/` quedan intactos; segunda corrida reporta todo `sin cambios`;
   `dry_run=True` no escribe nada; una fuente inexistente o prohibida aborta antes de escribir
   (`SystemExit` o excepción propia, sin tocar `dest`).
3. Un test de humo sobre el repo real: `export(REPO_ROOT, tmp_path, dry_run=True)` no aborta —
   es decir, cada `src` del `MANIFEST` real existe (detecta la lista blanca desactualizada
   cuando se renombra un módulo).
4. Docstring de módulo con el uso, la semántica de sync y la referencia a HANK-ADR-039. Entrada en
   `CHANGELOG.md`.

## Criterios de aceptación

- `.venv/bin/pytest -q tests/test_export_agrobot.py` en verde; la suite completa
  (`.venv/bin/pytest -q`) sigue en verde.
- `.venv/bin/python scripts/export_agrobot.py --dry-run` sale 0 contra un `--dest` temporal vacío
  y lista todos los archivos del manifest como `nuevos` (sin `no existe`).
- Idempotencia: `export` real a un dir temporal seguido de `--dry-run` al mismo dir reporta
  `nuevos: 0, actualizados: 0, borrados: 0`.
- Ningún archivo exportado en el dir temporal proviene de `data/`, `history/`, `.claude/`,
  `02-System/tech-tickets/` ni `docs/sessions/` (`find` sobre el dir temporal).
- `grep -rn "sk-ant\|tapalqueii" scripts/export_agrobot.py` vacío.

## Fuera de alcance

- Crear el repo remoto, clonar, commitear o pushear (HANK-TECH-177).
- Escribir el contenido del overlay (HANK-TECH-176).
- Sincronización inversa (del clon al toolkit).
- Regenerar o retocar las docs exportadas (`docs/api_src_chatbot.md`, `docs/flujo_producto.md`
  están fechadas 2026-09-08 y citan `charts.py`, anterior al paquete `charts/`): se exportan tal
  cual; regenerarlas es `./run-docs.sh` (Main-only, ver "Precisiones").
- Reescribir enlaces de las docs/ADR exportadas que apunten a paths del toolkit (p.ej.
  `scripts/demo_preguntas.py` en `00-preguntas_ejemplo.md`, `02-System/decisions.json` y
  `TECH-NNN` en las ADR): se aceptan como referencias históricas.

## Reglas comunes

- Agregar la entrada de este ticket en `CHANGELOG.md` bajo `## [Sin publicar]` en una línea con el
  id del ticket, insertando con `Edit` (otros tickets escriben el archivo en paralelo).
- No modificar archivos fuera de la lista `writes` registrada en `02-System/tickets.json`.
- `TEST_CMD=.venv/bin/pytest -q`; `BUILD_CMD=python -m compileall src scripts`. Ambos en 0.
- No invocar `claude`, `gh` ni la API de Anthropic.

## Tickets relacionados

- Relacionado: HANK-ADR-039, HANK-ADR-029 (patrón `../`), HANK-TECH-174, HANK-TECH-176.
- Bloquea: HANK-TECH-177.

## Precisiones de la revisión

Revisado el 2026-09-15 (fork headless de la sesión `20260915-V25_github_agrobot_hank`).

- **Verificado:** existen todos los paths del manifest (`app.py`, `.streamlit/config.toml`,
  `pyproject.toml`, `requirements.txt`, `.env.example`, los 8 tests de producto, las 5 docs,
  `docs/presentaciones/` con 3 archivos, `docs/00-primeras_aproximaciones.md`, el golden set con
  68 entradas y los diagramas `product_flow.{mmd,svg,png}`). `export/` todavía no existe (es
  salida de HANK-TECH-176), por eso el overlay ausente no aborta.
- **Verificado:** los 8 tests de producto solo importan `chatbot`, `pytest`, `pandas`,
  `matplotlib`, `pathlib` y `unittest.mock`; el único que toca un archivo real
  (`test_charts_filtros.py`, `data/tapalqueii.csv`) hace `pytest.skip` si falta. `pyproject.toml`
  ya trae `pythonpath = ["src"]`, así que `pytest` corre en el clon sin config extra. `app.py`
  importa solo `chatbot.*`; `ui_theme.py` menciona `knowledge/estilos/README.md` únicamente en un
  docstring.
- **Cambiado:** se quita `docs/arquitectura_sistema.md` del manifest — su primer párrafo lo
  define como descripción de "la capa agéntica" (18 referencias a `.claude/`, `scripts/`,
  `run-*.sh`); no describe el chatbot.
- **Cambiado:** la lista de ADR de producto queda explícita (18 archivos) a partir de
  `02-System/decisions.json`. Criterio: entra lo que decide sobre el chatbot como producto
  (entorno, tools vs codegen, Streamlit, SDK, dominio forrajero 006–010, UI 021–022, refinamiento
  032–038). Quedan fuera: 005 (docs autogeneradas), 011–013 (RAG: decidido pero nunca
  implementado — HANK-TECH-061 `blocked`, no hay código RAG en `src/chatbot/`; publicarlas
  describiría capacidades inexistentes), 014–015 (EDA), 016/039 (GitHub), 017–020 y 023–025
  (jurado/auditoría/validación: instrumentos del toolkit), 026–031 (`chatbot_template`; incluye
  031 aunque el overlay use su generador).
- **Cambiado:** la semántica pasa de "borrar y recopiar" a **sync por diff** con raíces
  gestionadas: así `--dry-run` es informativo (reporta qué cambiaría) y la idempotencia es
  verificable (`0/0/0`), en vez de listar siempre copias.
- **Cambiado:** `FORBIDDEN` se define sobre las fuentes del manifest y exceptúa
  `02-System/decisions/` (de ahí salen las ADR); `data/**` queda prohibido en el manifest porque
  el único dato publicado es el `data/sample.csv` del overlay.
- **Nota para Main (no bloquea):** antes de HANK-TECH-177 conviene regenerar
  `docs/api_src_chatbot.md`/`docs/flujo_producto.md` con `./run-docs.sh` (acción Main-only
  según CLAUDE.md; no cabe en una ola de `run-parallel.sh`), porque las versiones actuales
  (2026-09-08) citan `charts.py` monolítico. Si no se regeneran, se publican igual.

