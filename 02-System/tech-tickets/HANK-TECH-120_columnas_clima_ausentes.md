---
domain: tech
type: tech-ticket
discovered_from: HANK-TECH-085
---

# HANK-TECH-120 — Columnas de clima (lluvia/temperatura) y mes calendario agregable multi-año ausentes en el dataset

## Objetivo

Identificar e incorporar (o documentar la imposibilidad de incorporar) datos de
precipitación, temperatura y una agregación de mes calendario comparable entre campañas, que
hoy faltan estructuralmente en `data/tapalqueii.csv` y bloquean preguntas reales sobre
impacto de sequía/clima.

## Contexto

La ronda 2 del jurado (HANK-TECH-085) confirmó que varias preguntas reales de productores —sobre
impacto de sequía, clima y comparación de un mismo mes calendario entre distintos años— no se
pueden responder porque el dataset actual no tiene columnas de lluvia/precipitación,
temperatura, ni una columna de mes calendario agregable multi-año (evidencia:
`docs/preguntas/validacion/validacion.json`,
`docs/preguntas/01-preguntas/01-preregistro.md` sección "Hallazgos posteriores al
pre-registro" 2026-09-12, `docs/preguntas/validacion/VALIDACION.md` sección "Ronda 2").

Esto no es una limitación de las tools: es una limitación de los datos disponibles. El caso de
uso "impacto de sequía/clima en el crecimiento del recurso forrajero" es uno de los **cinco
casos de uso principales** declarados en `CLAUDE.md` ("Objetivo del proyecto"), y hoy está
estructuralmente bloqueado para las preguntas que requieren series de lluvia/temperatura.

Relacionado con trabajo existente: HANK-TECH-036 (identificar y documentar la fuente de datos
real) ya menciona precipitaciones como parte de la fuente a identificar, pero desde el ángulo
de reemplazar `sample.csv` en general (ese reemplazo ya ocurrió de facto — `CSV_PATH` apunta a
`data/tapalqueii.csv` — sin que HANK-TECH-036 se haya cerrado ni documentado formalmente). HANK-TECH-037
(tablas relacionadas) cubre la integración arquitectónica multi-tabla para varias fuentes
auxiliares (equivalencias ganaderas, demanda por animal, precipitaciones), con prioridad P3 y
alcance más amplio que solo clima. Este ticket es más acotado: enfocarse específicamente en
qué columnas de clima/calendario faltan y cómo conseguirlas o generarlas, dado que es la pieza
que bloquea un caso de uso principal del proyecto — se abre como ticket separado en lugar de
ampliar el alcance de HANK-TECH-036/HANK-TECH-037 sin autorización del planner.

## Decisión resuelta (refinamiento 2026-09-15)

> **Precedencia:** esta sección tiene prioridad sobre `## Objetivo`, `## Tareas`,
> `## Criterios de aceptación` y `## Fuera de alcance` de abajo, que reflejan el estado del ticket
> antes del refinamiento. Ante contradicción, vale lo de acá.

- **Decisión: este ticket queda `cancelled`.** Su contenido se redistribuye sin pérdida:
  - **columna `Mes` calendario** (8 preguntas: `mes-calendario-multianio`) → **HANK-TECH-160**;
  - **clima (lluvia/temperatura, 21 preguntas)** → **HANK-ADR-033**
    (`02-System/decisions/HANK-ADR-033_sin_datos_climaticos_mvp.md`): el MVP no tiene datos climáticos,
    no los infiere y no atribuye causas; decisión del usuario, sin proxy;
  - **comportamiento del agente ante preguntas climáticas** → **HANK-TECH-150**.
- Las 21 preguntas de `columna-lluvia`/`columna-temperatura` quedan cubiertas como **límite
  declarado**, no como respuesta. El archivo se conserva para trazabilidad.

## Prioridad

`P1 — Necesario para MVP`

Se eleva de la sugerencia base P2: bloquea de forma estructural uno de los cinco casos de uso
principales declarados en `CLAUDE.md`, no una mejora incremental sobre un caso ya cubierto.

## Dependencias

- Ninguna conocida. Relacionado (no bloqueante): HANK-TECH-036, HANK-TECH-037.

## Tareas

- [ ] Relevar si existe una fuente de precipitación/temperatura para la zona/período de
  `data/tapalqueii.csv` (estación meteorológica cercana, servicio público, u otra fuente
  documentable con licencia clara).
- [ ] Si existe: definir cómo se incorpora (columna adicional en el CSV vs. tabla auxiliar
  cruzada por fecha — coordinar con el enfoque de HANK-TECH-037 si aplica) y su granularidad
  temporal.
- [ ] Definir y agregar una columna de mes calendario agregable multi-año (ej. "Enero"
  independiente del año) junto a las columnas ya derivadas (`Anio`, `Estacion`, ver HANK-TECH-050).
- [ ] Si no existe fuente viable en el plazo del proyecto: documentar explícitamente la
  limitación y su impacto en las preguntas de sequía/clima, para que quede como decisión
  consciente y no como bloqueo silencioso.
- [ ] Actualizar `schema_summary`/system prompt si se agregan columnas nuevas.

## Criterios de aceptación

- Existe una decisión documentada (columnas agregadas, o limitación explícita si no hay
  fuente viable) sobre precipitación, temperatura y mes calendario agregable.
- Si se agregan columnas: al menos una pregunta real de sequía/clima de la ronda 2 pasa a ser
  respondible con gráfico.
- Si no se agregan: la limitación queda documentada y referenciada desde donde el agente/UI
  comunica sus límites (o desde la ADR correspondiente).

## Fuera de alcance

- Integración arquitectónica multi-tabla genérica para *todas* las fuentes auxiliares
  (equivalencias ganaderas, demanda por animal) — eso sigue siendo HANK-TECH-037.
- Rediseñar el pipeline de carga de datos más allá de lo necesario para clima/calendario.

## Tickets relacionados

- Descubierto en: HANK-TECH-085.
- Relacionado: HANK-TECH-036 (fuente de datos real), HANK-TECH-037 (tablas relacionadas, precipitaciones
  como parte de su alcance más amplio), HANK-TECH-050 (columnas derivadas `Anio`/`Estacion`).
