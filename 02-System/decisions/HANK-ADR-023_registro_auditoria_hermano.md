---
domain: tech
type: decision
---

# HANK-ADR-023 — Registro de auditoría hermano de `validacion.json`, indexado por (pregunta modelo, corrida)

## Estado

`Aceptada`

(El estado vive en `02-System/decisions.json`; acá se refleja para lectura.)

## Fecha

2026-09-14

## Contexto

`validacion.json` (HANK-ADR-018) está indexado por los `.md`/fragmentos de cada ronda y su ciclo de vida es
"sync desde los .md + votos del jurado" (HANK-ADR-017). El workflow de auditoría (sesión
`20260914-V01_workflow_auditoria_y_chatbot_template`) necesita otro eje: se indexa por el **golden set**
(HANK-ADR-024) y por **corrida** (comparar antes/después de un fix), y acumula `faltantes` que hay que agregar
entre preguntas y mapear a tickets. Mezclar los dos ejes en un solo JSON obliga a tocar `sync`, `render`,
`compute_counters` y `run-jurado.sh`, todos `done` y con tests.

## Opciones consideradas

### Opción A — Registro hermano `docs/preguntas/auditoria/auditoria.json`

- Pros: una entrada por `(id_modelo, corrida)`; mismo patrón derivados/curados de HANK-ADR-018; `run-jurado.sh`,
  `validacion_preguntas.py` y HANK-ADR-017/018 quedan intactos; exportable al template sin arrastrar la historia
  de rondas; campo curado `mapeo_tickets` (clave de faltante → ticket) sobrevive a regeneraciones.
- Contras: dos registros con dos scripts gemelos (`validacion_preguntas.py` / `auditoria_preguntas.py`).

### Opción B — Extender `validacion.json` con `auditorias: []` por entrada

- Pros: un solo registro.
- Contras: las preguntas generadas por la skill (HANK-ADR-024) no tienen `.md` de origen y `sync` las marcaría
  huérfanas; no hay eje de corrida; hay que modificar código en `done` con tests.

### Opción C — Sin registro, solo logs en `history/auditoria/`

- Pros: cero código nuevo.
- Contras: no consultable ni comparable entre corridas; `history/` no se versiona.

## Decisión

Opción A. Criterio decisivo: el eje de indexación es distinto (golden set × corrida) y no vale la pena
desestabilizar el registro del jurado para compartir un archivo. Vínculo entre ambos vía
`origen.id_origen` de cada pregunta modelo (= id de `validacion.json`).

## Consecuencias

- Positivas: `AUDITORIA.md` y `FALTANTES.md` derivados; comparación entre corridas; `mapeo_tickets` como
  pre-dedup determinista contra el backlog.
- Deuda / costo asumido: duplicación de patrón entre los dos scripts (mitigada copiando literalmente
  `load/write_registry`, `contexto`, `listar-*`, `registrar`, `render`).
- Habilita: exportar el registro vacío al `chatbot_template` (HANK-ADR-030).

## Relacionadas

- Relacionada con: HANK-ADR-017, HANK-ADR-018, HANK-ADR-024, HANK-ADR-025; HANK-TECH-126, HANK-TECH-128, HANK-TECH-130, HANK-TECH-132.
