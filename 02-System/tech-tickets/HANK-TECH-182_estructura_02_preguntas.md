---
domain: tech
type: tech-ticket
---

# HANK-TECH-182 — Estructura `02-preguntas/`: fuente, preguntas literales y pre-registro

## Objetivo

Replicar la partición de `docs/preguntas/01-preguntas/` para la ronda 3, solo variante literal.

## Contexto

Fuente: `docs/preguntas/02-preguntas/Preguntas.docx` (`textutil -convert txt -stdout` lo extrae).
El docx es una lista numerada donde los títulos de categoría también ocupan posición. El set acordado
son **40 preguntas**: las posiciones 1-48 sin títulos (títulos en 6, 12, 18, 24, 29, 34, 38, 44; 49
es título y queda afuera). Se numeran `P01..P40` en orden; `P01..P24` son textualmente las de
`01-preguntas`. Categorías incluidas (9): las 5 de 01-preguntas + Comparaciones Cruzadas Avanzadas
(4), Cálculo de Raciones y Dinámica de Carga (3), Monitoreo y Comparativa de Tasa de Crecimiento (5),
Interacción con el Clima y Precipitaciones (4). El resto del docx queda fuera de esta corrida.
Modelo de formato: `01-preguntas/01-preguntas.md` (frontmatter, Procedencia, Intención por
categoría, `## <Categoría>` + `- **Pxx** — <texto>`, sección de cobertura) y
`01-preguntas/01-preregistro.md` (append-only, escrito antes de correr).

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- HANK-TECH-181 (la cobertura y el pre-registro se evalúan contra el CSV nuevo)

## Tareas

- [ ] `02-preguntas_fuente.txt`: texto plano completo del docx tal cual (incluye las preguntas fuera de la corrida).
- [ ] `02-preguntas.md`: 40 preguntas con el formato exacto que parsea `scripts/preguntas_io.py`
      (`_CATEGORIA_RE`, `_PREGUNTA_RE`); texto literal sin comillas exteriores; Procedencia
      (fecha 2026-10-27, fuente cruda), Intención por categoría, tabla de correspondencia
      `Pxx ↔ posición en el docx ↔ P de 01-preguntas` y sección "Cobertura contra
      `data/tasas_crecimiento_tapalqueii.csv`" (por pregunta: entidades que existen / faltan — p.ej.
      no hay columna de lluvia ni temperatura; "Lote 14agropiro" en Mis Hijos, etc.).
- [ ] `02-preregistro.md`: expectativa por pregunta (tool probable, respondible / parcial / no
      respondible y por qué) leyendo `src/chatbot/charts`, `src/chatbot/agent.py` y el prompt; fecha de
      referencia del dataset 2026-08-21. Append-only, sin llamar a la API.
- [ ] Verificar: `preguntas_io.parse("docs/preguntas/02-preguntas/02-preguntas.md")` devuelve 40 IDs consecutivos.
- [ ] Entrada en CHANGELOG.md → [Sin publicar] → ### Added

## Criterios de aceptación

- Los tres archivos existen con frontmatter (`domain: tech`, `type: tech-ticket`, como en 01).
- `parse` devuelve P01..P40 con 9 categorías.
- Ninguna llamada a la API.

## Fuera de alcance

Variante normalizada; correr preguntas; modificar scripts.

## Precisiones de la revisión

- Numeración verificada contra el docx (`/usr/bin/textutil -convert txt -stdout`, ítems con `•`):
  las posiciones 1-49 tienen títulos de categoría en 6, 12, 18, 24, 29, 34, 38, 44 y 49; quedan
  exactamente 40 preguntas, la última es la posición 48 ("Si el pronóstico da 50 mm para este mes...").
- P01..P24: 23 de 24 coinciden byte a byte con el `texto` que devuelve
  `preguntas_io.parse("docs/preguntas/01-preguntas/01-preguntas.md")`. La excepción es **P12**
  (posición 14): el docx trae comillas internas mezcladas (`‘Bunge' contra 'Don Julio'`) y 01 las
  quitó (`Bunge contra Don Julio`). Para P01..P24 usar **exactamente** el texto de 01 (así el dedup por
  `hash_texto` de HANK-TECH-184 / HANK-ADR-042 reusa los M de ronda 2 literal) y dejar asentada la
  diferencia de P12 en la tabla de correspondencia. P25..P40: texto del docx sin las comillas
  exteriores `"..."`.
- Formato que exige `scripts/preguntas_io.py`: categorías con `^##(?!#)` (exactamente dos `#`) y
  preguntas `- **Pxx** — texto` (em dash). Como **todo** `## ` es categoría, Procedencia, Intención,
  tabla de correspondencia y Cobertura van con `###` (como en 01) o antes de la primera categoría sin
  líneas `- **Pxx**`. `parse` junta al texto cualquier línea no vacía que siga a una pregunta: dejar
  una línea en blanco después de la última pregunta de cada bloque.
- `02-preregistro.md`: en 01 el detalle por pregunta usa `### Pxx — ...` (no lo matchea
  `_PREGUNTA_RE`, correcto). Terminar con una sección vacía `## Hallazgos posteriores al pre-registro`
  donde HANK-TECH-187 anexa resultados.
- Entidades verificadas en el xlsx (`xl/sharedStrings.xml`): existen los lotes `14agropiro`, `20b`
  y `8a`; el dataset tiene 6 columnas (`Fecha, Campo, Lote, Recurso, Kg MS ha/día, Superficie ha`):
  sin lluvia ni temperatura. La cobertura se calcula contra el CSV de HANK-TECH-181 (todavía no
  existe: por eso la dependencia).

## Tickets relacionados

- Plan: `02-System/plans/HANK-PLAN-001_ronda3_preguntas_tasas_crecimiento.md` (origen: sesion:20261027-V01_ronda3_preguntas_tasas_crecimiento)
- ADR: HANK-ADR-041, HANK-ADR-042
- Bloquea: HANK-TECH-187
