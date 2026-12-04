---
domain: tech
type: tech-ticket
discovered_from: HANK-TECH-081
---

# HANK-TECH-084 — Corrida de la ronda 2 con un subagente por pregunta

## Objetivo

Correr las 24 preguntas reales en sus dos variantes contra el agente —una sesión por pregunta,
en paralelo— y consolidar el resultado en `01-respuestas.md` con su evidencia cruda.

## Contexto

La ronda mide dos cosas distintas con el mismo set de preguntas: la variante **literal** muestra
qué hace el agente cuando la pregunta llega tal como la formula un productor (¿avisa que no tiene
ese campo, o inventa?), y la **normalizada** mide capacidad analítica sobre entidades que sí
existen. Comparar las dos por pregunta es lo que separa "el agente no sabe" de "el dato no está".

**Un subagente por pregunta**, corriendo sus dos variantes (`--variant both`): mantiene el
aislamiento real —cada subagente es un proceso aparte, así que ni el singleton sin lock de
`llm.py` ni la no-thread-safety de `pyplot` entran en juego— y evita 24 sesiones extra que solo
verificarían un exit code. El subagente no interpreta ni reescribe nada: corre el comando,
verifica el fragmento y reporta.

Olas de **3 concurrentes**: cada pregunta dispara 2-3 requests por variante, así que una ola son
~18 requests en vuelo. El SDK ya hace backoff ante 429, pero `MAX_RETRIES = 1` en `agent.py:10`
da un solo intento de corrección — si un 429 se lo come, la pregunta muere. Conviene medir la
primera ola antes de lanzar el resto.

El límite de 3 no es por la API sino por **memoria**: un primer intento de esta corrida
(2026-09-10) con olas de 6 fue matado por el sistema por falta de RAM. Cada subagente es una
sesión de Claude Code más un proceso Python que carga el CSV completo (176k filas, ~22 MB en
pandas más el intérprete), y en esa máquina convivía con otros runs. Si la ola de 3 vuelve a
apretar la memoria, bajar a 2 antes que perder la corrida entera.

**Este ticket produce respuestas, no veredictos.** La evaluación la hace el jurado ya definido en
HANK-ADR-017/HANK-ADR-018 (HANK-TECH-076..080); extenderlo a estas 24 preguntas es HANK-TECH-085. Lo que sí hace acá
es **declarar la expectativa antes de correr**: si el criterio de "respuesta correcta" se define
después de ver las respuestas, no mide nada.

Dos hipótesis a dejar escritas antes de la corrida, porque el resultado se lee distinto según se
hayan anticipado o no:

1. **Las 5 preguntas del bloque "Comparación entre Lotes" no son expresables hoy.**
   `_apply_filters` (`charts.py:31`) acepta un solo `filter_col`, y `Lote` no es una clave (el
   lote `4` está en 4 campos). Filtrar `Campo` **y** `Lote` no se puede — hasta que exista
   `Lote_id` (HANK-TECH-071). No es problema del dato ni del modelo: es el contrato de las tools.
2. **El `ChartError` le da al agente la hoja de respuestas.** Ante un `filter_val` inexistente,
   el error devuelve la lista completa de valores válidos (`charts.py:37-41`): 32 campos, o 622
   lotes. En el reintento el agente puede sustituir por un valor real y "acertar" sin haber
   deducido nada. Por eso el fragmento conserva `calls[].error`.

**El costo se acota por escalones**, y los tres primeros son gratis.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- HANK-TECH-082 (variante normalizada), HANK-TECH-083 (runner y ensamblador).

## Tareas

- [x] Pre-registrar, **antes de correr**, la expectativa por ID `P01…P24` en
      `docs/preguntas/01-preguntas/01-preregistro.md`: qué columnas harían falta, qué tool y
      parámetros serían la respuesta correcta (o `ninguna` si no es expresable) y el veredicto
      esperado, más las dos hipótesis con los IDs que predicen afectados. Va en un archivo
      propio y no en `validacion.json` porque el registro de validación todavía no admite el set
      `01-preguntas` (HANK-TECH-076 lo excluye de su alcance): **HANK-TECH-085 lo migra** a campos curados
      cuando extienda el esquema. Fechado y append-only: si la corrida lo contradice, eso es un
      hallazgo, no un error a corregir hacia atrás.
- [x] Escalón 0 — verificar que el cierre de subagentes concurrentes no rompa nada: los hooks
      `Stop` de `.claude/settings.json` (`close_session.py`, `extract_usage.py`) escriben
      `docs/sessions.md` y archivos de uso. Si se disparan por subagente, seis cierres simultáneos
      son una condición de carrera. Comprobarlo con dos subagentes antes de escalar; si hay
      carrera, capturarla como ticket y serializar la ola mientras tanto.
- [x] Escalón 1 (gratis) — `--dry-run` de los 24 × 2 y ensamblado completo: valida orden, gate de
      fragmentos y sanitizado del markdown.
- [x] Escalón 2 (gratis) — el mismo camino dry a través de **dos subagentes reales**: valida
      spawn, cwd, ruta del `.venv` y exit code.
- [x] Escalón 3 (~4 requests) — una pregunta real en ambas variantes. Medir duración y tokens,
      extrapolar el presupuesto de las 24 y dejarlo escrito antes de seguir.
- [x] Escalón 4 — primera ola de 3 preguntas reales. Verificar los 6 fragmentos, que no haya 429
      y que la memoria libre no se desplome durante la ola.
- [x] Escalón 5 — las 21 restantes en olas de 3. Reintentar individualmente los fragmentos
      faltantes o con `status: "error"`.
- [x] Ensamblar `docs/preguntas/01-preguntas/01-respuestas.md` (24 preguntas × 2 variantes) y
      verificar que la estructura no quedó corrompida por el texto del modelo.
- [x] Capturar al backlog el trabajo que la corrida revele, sin implementarlo acá.
- [x] Entrada en `CHANGELOG.md` bajo `## [Sin publicar]`.

## Criterios de aceptación

- `01-preregistro.md` tiene una entrada por cada uno de los 24 IDs, fechada **antes** de la
  primera corrida real, con tool+parámetros esperados y veredicto esperado.
- Existen los 48 fragmentos válidos en `_fragmentos/` (24 IDs × 2 variantes), ninguno con
  `status: "error"` sin un reintento documentado.
- `01-respuestas.md` tiene las 24 preguntas con sus dos variantes y estructura sana.
- Los fragmentos conservan `calls[].error` donde lo hubo.
- El presupuesto medido en el escalón 3 quedó registrado antes de gastar el resto.

## Validación esperada

```bash
ls docs/preguntas/01-preguntas/_fragmentos/*/P*.json | wc -l        # 48
grep -c '^### P' docs/preguntas/01-preguntas/01-respuestas.md       # 24
```

## Fuera de alcance

- Evaluar las respuestas: eso es el jurado (HANK-TECH-085, sobre el mecanismo de HANK-TECH-076..080).
- Implementar las capacidades faltantes que la corrida confirme (HANK-TECH-071 `Lote_id` ya cubre el
  caso de identidad de lote).
- Generar `preguntas_ejemplo_v2` (HANK-TECH-055).
- Re-correr con el mapeo real de campos (HANK-TECH-086).

## Tickets relacionados

- Depende de: HANK-TECH-082, HANK-TECH-083.
- Bloquea: HANK-TECH-085.
- Alimenta: HANK-TECH-055, HANK-TECH-056.
- Relacionado: HANK-TECH-071 (`Lote_id`, la capacidad que la hipótesis 1 predice necesaria),
  HANK-TECH-076 (registro de validación, al que HANK-TECH-085 migra el pre-registro).
- Decisiones: HANK-ADR-019, HANK-ADR-020, HANK-ADR-017 y HANK-ADR-018 (jurado y registro de validación).
