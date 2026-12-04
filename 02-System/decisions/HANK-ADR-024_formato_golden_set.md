---
domain: tech
type: decision
---

# HANK-ADR-024 — Formato del golden set: JSON fuente de verdad, entradas planas por texto, ids `M###` append-only

## Estado

`Aceptada`

(El estado vive en `02-System/decisions.json`; acá se refleja para lectura.)

## Fecha

2026-09-14

## Contexto

Hay 44 preguntas en tres `.md` con dos formatos de parser (`1. ✅ texto` en `00-preguntas_ejemplo.md` y
`- **Pxx** — texto` en `01-preguntas/*.md`), 24 de ellas en dos variantes (literal/normalizada, HANK-ADR-019) =
68 textos, sin respuesta esperada (solo el pre-registro con `tool_esperada` y `veredicto_esperado`). La
skill `generar-preguntas-modelo` va a agregar preguntas nuevas sin `.md` de origen, y el auditor
(HANK-ADR-025) necesita una expectativa por pregunta contra la cual juzgar completitud.

## Opciones consideradas

### Opción A — Una entrada por texto (68 iniciales), `grupo` + `variante` enlazan variantes

- Pros: relación 1:1:1 pregunta modelo ↔ fragmento ↔ entrada de auditoría, sin sufijos; scripts iteran
  un solo nivel; ids nuevos para preguntas generadas sin depender de `validacion.json`.
- Contras: 68 respuestas + 68 auditorías en la primera corrida (acotable por `--variante`).

### Opción B — 44 entradas con `variantes[]` anidadas

- Pros: más fiel a HANK-ADR-019.
- Contras: cada script itera dos niveles; ids de fragmento/auditoría necesitan sufijo.

### Opción C — Reusar los ids de `validacion.json`

- Pros: sin tabla de correspondencia.
- Contras: no sirve para preguntas generadas; ata el golden set a la historia de rondas.

## Decisión

Opción A. `docs/preguntas/modelo/preguntas_modelo.json` es la fuente de verdad; `PREGUNTAS_MODELO.md` se
renderiza. `id` secuencial `M001..` nunca reusado; `grupo` (`E01..E20` ronda 1, `P01..P24` ronda 2,
`G###` generadas) + `variante ∈ {unica, literal, normalizada, generada}`; `hash_texto` (NFKD, minúsculas,
sin puntuación, sha1[:12]) es la clave de dedup en `agregar` y `build`. Campos derivados por `build`
(`origen`, `categoria`, `pregunta`, `expectativa_preregistrada`, `tags`) vs curados (`tool_esperada` una
vez `estado_curacion != sin_curar`, `respuesta_esperada`, `estado_curacion`, `notas`).
`respuesta_esperada` es una rúbrica `{resumen, debe_incluir[], no_debe[], salvedades[]}`, no texto
literal a comparar. `estado_curacion ∈ {sin_curar, migrada, propuesta, curada}`. Las categorías
originales se preservan como string.

## Consecuencias

- Positivas: dedup determinista; trazabilidad a `validacion.json` por `origen.id_origen`; el auditor
  puede proponer `respuesta_esperada` (`estado_curacion: propuesta`) que una persona confirma.
- Deuda / costo asumido: `respuesta_esperada` arranca vacía en las 68 entradas; la curación es manual.
- Habilita: la skill de generación (HANK-TECH-129) y el runner batch (HANK-TECH-127).

## Relacionadas

- Relacionada con: HANK-ADR-018, HANK-ADR-019, HANK-ADR-023, HANK-ADR-025; HANK-TECH-124, HANK-TECH-127, HANK-TECH-129.
