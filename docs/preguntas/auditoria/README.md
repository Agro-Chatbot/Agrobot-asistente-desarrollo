# Workflow de auditoría de completitud (HANK-ADR-023, HANK-ADR-025)

Este documento es el punto de entrada único al workflow de auditoría de completitud sobre el
golden set de preguntas modelo: cómo correrlo, cómo agregar preguntas nuevas, cómo curar
`respuesta_esperada`, y cómo leer `FALTANTES.md`. Complementa (no reemplaza) el propio jurado de
utilidad de dominio (HANK-ADR-017) — ver "Relación con el jurado y `validacion.json`" más abajo.

## Flujo end-to-end

Flujo completo de una ronda de preguntas (fuente → respuestas → .docx → auditoría): `docs/preguntas/FLUJO.md`.

```
scripts/preguntas_modelo.py build            (consolida fuentes -> preguntas_modelo.json)
scripts/preguntas_modelo.py agregar           (opcional: suma preguntas nuevas, dedup por hash_texto)
              |
              v
./run-auditoria.sh --correr [--pendientes | --todas | --pregunta M007 ...]
              |   corre preguntas contra el chatbot (scripts/run_modelo.py) -> fragmentos en
              |   docs/preguntas/modelo/_fragmentos/<corrida>/<id>.json
              v
./run-auditoria.sh --auditar
              |   invoca al agente auditor-respuestas (una vez por pregunta auditable), extrae
              |   la boleta y la registra en auditoria.json
              v
./run-auditoria.sh --reporte
              |   sync (auditoria.json <- golden set + fragmentos) + faltantes (agrega faltantes
              |   por (tipo, clave) en FALTANTES.md) + render (AUDITORIA.md)
              v
./run-auditoria.sh --capturar        (opt-in, HANK-TECH-130 / HANK-ADR-025 — nunca dentro de --todo)
    brief de faltantes sin ticket -> agente backlog-manager -> mapeo clave->ticket persistido
    en mapeo_tickets, luego re-genera faltantes/render
```

`./run-auditoria.sh --todo` encadena `--correr` + `--auditar` + `--reporte` en una sola
invocación. `--dry-run` combinado con cualquiera de las etapas anteriores lista qué correría o
auditaría, sin invocar `claude` ni la API. `--capturar` es siempre una etapa explícita separada:
no se activa dentro de `--todo`.

## Artefactos: fuente de verdad vs. derivado

| Artefacto | Rol | Quién lo escribe |
|---|---|---|
| `docs/preguntas/modelo/preguntas_modelo.json` | Fuente de verdad del golden set (HANK-ADR-024) | `scripts/preguntas_modelo.py build` / `agregar` |
| `docs/preguntas/modelo/PREGUNTAS_MODELO.md` | Derivado (render legible) | `scripts/preguntas_modelo.py render` — no editar a mano |
| `docs/preguntas/modelo/_fragmentos/<corrida>/<id>.json` | Fuente de verdad de una corrida (respuesta del chatbot + trace) | `scripts/run_modelo.py` (vía `run-auditoria.sh --correr`) |
| `docs/preguntas/auditoria/auditoria.json` | Fuente de verdad de la auditoría: campos derivados (recalculados en cada `sync`) + campos curados (`boleta`, `revision_manual`, `mapeo_tickets`) | `scripts/auditoria_preguntas.py sync` / `registrar` / `mapear-ticket` / `aplicar-mapeo` |
| `docs/preguntas/auditoria/AUDITORIA.md` | Derivado (render legible de `auditoria.json`) | `scripts/auditoria_preguntas.py render` — no editar a mano |
| `docs/preguntas/auditoria/FALTANTES.md` | Derivado (faltantes agregados por `(tipo, clave)`) | `scripts/auditoria_preguntas.py faltantes` — no editar a mano |
| `history/auditoria/<corrida>/` | Log de una corrida de `run-auditoria.sh` (incluye el brief de `--capturar`) | `run-auditoria.sh` — no versionado (`history/` en `.gitignore`) |

Regla general: los archivos `.md` de este árbol siempre son derivados de un `.json` hermano y
nunca se editan a mano — si hace falta corregir algo, se corrige el `.json` (vía los subcomandos
de curación) y se vuelve a renderizar.

## Ciclo de curación de `respuesta_esperada`

Cada entrada del golden set tiene un campo `estado_curacion` con cuatro valores posibles:

1. **`sin_curar`** — entrada consolidada por `build` desde una fuente sin rúbrica de respuesta
   esperada todavía. Es el estado por defecto.
2. **`migrada`** — entrada consolidada desde el pre-registro de ronda 2, que ya trae
   `tool_esperada` literal (incluido el valor especial `"ninguna"`, que significa "no expresable
   con una sola tool").
3. **`propuesta`** — una pregunta nueva agregada vía `scripts/preguntas_modelo.py agregar` con un
   `respuesta_esperada` propuesto en el payload. Queda marcada como propuesta, no confirmada.
4. **`curada`** — una persona confirmó la rúbrica. La confirmación es manual: se revisa la
   entrada con `scripts/preguntas_modelo.py mostrar <id>` y, si la rúbrica es correcta, se edita
   `preguntas_modelo.json` a mano para pasar `estado_curacion` de `propuesta` (o `sin_curar`) a
   `curada`. No hay comando que haga esa transición automáticamente — es a propósito: la curación
   es un juicio humano, no un cálculo derivado.

`estado_curacion_modelo` es la copia de este campo que `auditoria_preguntas.py sync` refleja en
`auditoria.json` (campo derivado, se recalcula en cada `sync`).

## Cómo agregar preguntas nuevas

- Manualmente: `python3 scripts/preguntas_modelo.py agregar` con un payload `{"preguntas": [...]}`
  por stdin (dedup automático por `hash_texto`).
- Vía skill: la skill `generar-preguntas-modelo` (`.claude/skills/generar-preguntas-modelo/`,
  HANK-TECH-129) genera el payload siguiendo las reglas de variantes del proyecto y lo pasa a
  `agregar`. Ver esa skill para el detalle de cómo generar variantes nuevas de una pregunta
  existente (`grupo` + siguiente `G###` libre).
- Después de agregar, correr `python3 scripts/preguntas_modelo.py render` para refrescar
  `PREGUNTAS_MODELO.md`.

## Cómo leer `FALTANTES.md`

`FALTANTES.md` agrega, entre todas las preguntas auditadas de la corrida más reciente
sincronizada, los `faltantes[]` que reportó el agente `auditor-respuestas` (taxonomía cerrada
`tipo ∈ {dato, conocimiento_dominio, tool, prompt}`, más una `clave` slug de agregación). Cada
fila agrupa por `(tipo, clave)` — el mismo gap reportado en varias preguntas cuenta una sola vez,
con la lista de preguntas donde apareció. La columna de ticket muestra el ticket asociado si
existe uno en `mapeo_tickets` (sembrado con las 8 claves de HANK-TECH-118..123, o completado por
`./run-auditoria.sh --capturar`); si no hay ticket, la fila queda pendiente de captura.

`FALTANTES.md` es siempre derivado — no editarlo a mano. Para corregir un mapeo clave→ticket a
mano (fuera de `--capturar`), usar `scripts/auditoria_preguntas.py mapear-ticket <clave>
<TECH-NNN>` y volver a correr `faltantes`.

## Relación con el jurado y con `validacion.json`

El auditor-respuestas y el jurado (HANK-ADR-017) responden preguntas distintas y son agentes
separados, con registros separados (ver HANK-ADR-025 para la frontera completa):

- El **jurado** (`run-jurado.sh`, `validacion.json`, HANK-ADR-017/HANK-ADR-018) responde "¿esta respuesta
  es correcta y útil?" con tres criterios ortogonales y mayoría 2-de-3, sin una respuesta de
  referencia. Está indexado por los `.md`/fragmentos de cada ronda.
- El **auditor-respuestas** responde "¿qué le falta al sistema para responder completo?" contra
  la expectativa del golden set (`respuesta_esperada`), con un solo voto (no hay mayoría) y
  produce `faltantes[]` en vez de un veredicto de calidad. Está indexado por
  `(pregunta del golden set, corrida)` — eje distinto al del jurado, de ahí que `auditoria.json`
  sea un registro **hermano** de `validacion.json` y no una extensión del mismo archivo
  (HANK-ADR-023).
- `auditor-respuestas` no vota en el jurado; `run-jurado.sh` no lo invoca, y viceversa.
- El vínculo entre ambos registros es `origen.id_origen` de cada pregunta modelo, que enlaza con
  el id correspondiente en `validacion.json` cuando la pregunta viene de una ronda ya votada por
  el jurado.

## Costo aproximado por corrida

El auditor-respuestas invoca un solo voto por pregunta (a diferencia del jurado, que vota 3
veces por pregunta con mayoría 2-de-3). Como referencia de orden de magnitud, HANK-TECH-085 registró
un costo de **≈ USD 9.66** para una corrida completa del jurado sobre 48 preguntas × 3 votos
(144 invocaciones). Una corrida de auditoría sobre el golden set completo (68 preguntas, 1 voto
cada una) es proporcionalmente más barata al tener un tercio de las invocaciones del auditor por
pregunta — el costo real de la primera corrida completa queda pendiente de medir en HANK-TECH-132.

## Exportables (chatbot-hank_template)

Tabla de clasificación de archivos de este workflow para la frontera genérico/dominio de
exportación (HANK-ADR-030), consolidada desde la sección "Clasificación de archivos" de cada ticket
HANK-TECH-124..130 y verificada contra los archivos reales.

- `GENÉRICO`: copiable tal cual a otro proyecto de chatbot.
- `GENÉRICO con bloque de dominio`: el conocimiento del proyecto vive en una sección delimitada
  por comentarios `# --- DOMINIO: <qué> ---` / `# --- FIN DOMINIO ---` (código) o bajo un heading
  que termina en `(reemplazar por proyecto)` (Markdown).
- `DOMINIO`: datos del proyecto, no se copia.

| Archivo | Clasificación | Marcador en el archivo | Notas |
|---|---|---|---|
| `scripts/preguntas_modelo.py` | GENÉRICO con bloque de dominio | `# --- DOMINIO: fuentes de preguntas de este proyecto ---` / `# --- FIN DOMINIO ---` (verificado, líneas 448/567) | La función `build()` que lee las fuentes de este proyecto (ronda 1 + ronda 2) vive en el bloque; el resto (`agregar`, `listar`, `mostrar`, `render`, esquema) es genérico. |
| `scripts/auditoria_preguntas.py` | GENÉRICO | sin marcador (no aplica: no tiene imports de `src/chatbot` ni conocimiento del dominio) | Solo lee/escribe JSON del golden set y de los fragmentos; agnóstico del dataset. |
| `scripts/run_modelo.py` | GENÉRICO con bloque de dominio | `# --- DOMINIO: adaptador al chatbot ---` / `# --- FIN DOMINIO ---` (verificado, líneas 81/102) | El adaptador `responder()` que invoca al chatbot concreto del proyecto vive en el bloque; el resto (runner, `--dry-run`, escritura de fragmentos) es genérico. |
| `run-auditoria.sh` | GENÉRICO | sin marcador (no aplica: no conoce el dominio, solo nombres de scripts y del agente) | Orquestador bash; mismo patrón estructural que `run-jurado.sh`. |
| `.claude/agents/auditor-respuestas.md` | GENÉRICO con bloque de dominio | heading `# Contexto de dominio (reemplazar por proyecto)` (verificado, línea 37) | Lista de ejemplos de `clave` de faltantes específica del dominio forrajero/ganadero. |
| `.claude/skills/generar-preguntas-modelo/SKILL.md` | GENÉRICO con bloque de dominio | heading `## Reglas de variantes (dominio — reemplazar por proyecto)` (verificado, línea 124) | Reglas de generación de variantes de pregunta específicas del dominio. |
| `tests/test_preguntas_modelo.py` | GENÉRICO | test de integración de lectura (`test_build_con_fuentes_reales_genera_68_entradas`) documentado en el docstring del módulo como dependiente de las fuentes reales del proyecto | No lleva el comentario literal `# DOMINIO` (discrepancia menor respecto de lo descrito en HANK-TECH-124; el test es identificable igual por su nombre y docstring). Un proyecto que exporte este test debe adaptar/quitar ese caso puntual. |
| `tests/test_auditor_respuestas_agente.py` | GENÉRICO | referencia el texto `"Contexto de dominio (reemplazar por proyecto)"` (verificado, línea 69) | Verifica que el agente tenga la sección de dominio, sin depender de su contenido. |
| `tests/test_auditoria_preguntas.py` | GENÉRICO | sin marcador (no aplica) | Cubre el registro hermano, agnóstico del dominio. |
| `tests/test_run_modelo.py` | GENÉRICO | sin marcador (no aplica) | Cubre el runner y el contrato del fragmento, agnóstico del dominio. |
| `tests/test_run_auditoria.py` | GENÉRICO | sin marcador (no aplica) | Cubre el orquestador bash, agnóstico del dominio. |
| `docs/preguntas/modelo/preguntas_modelo.json`, `PREGUNTAS_MODELO.md` | DOMINIO | — | Datos del golden set de este proyecto; el template exporta el esquema vacío. |
| `docs/preguntas/modelo/_fragmentos/` | DOMINIO | — | Salida de corridas de este proyecto. |
| `docs/preguntas/auditoria/auditoria.json`, `AUDITORIA.md`, `FALTANTES.md` | DOMINIO | — | El `mapeo_tickets` sembrado es dato del proyecto; el template lo exporta con `mapeo_tickets: {}`. |
| `docs/preguntas/auditoria/README.md` (este archivo) | GENÉRICO con bloque de dominio | tabla de exportables y la sección de costo referencian datos de este proyecto (HANK-TECH-085, HANK-TECH-118..123) | El flujo, los comandos y el ciclo de curación son genéricos; los valores puntuales (costo de referencia, claves sembradas) son de este proyecto. |
| `history/auditoria/` | DOMINIO | — | Salida de corridas; ya ignorado por `.gitignore` vía `history/`. |

Los cuatro archivos con marcador literal verificado (`scripts/preguntas_modelo.py`,
`scripts/run_modelo.py`, `.claude/agents/auditor-respuestas.md`,
`.claude/skills/generar-preguntas-modelo/SKILL.md`) confirman el marcador vía `grep -q
"DOMINIO\|reemplazar por proyecto" <archivo>`. `scripts/auditoria_preguntas.py` y
`run-auditoria.sh` son GENÉRICO sin necesidad de marcador porque no tienen ningún conocimiento
del dominio que delimitar.
