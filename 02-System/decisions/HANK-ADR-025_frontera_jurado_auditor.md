---
domain: tech
type: decision
---

# HANK-ADR-025 — Frontera entre el jurado (HANK-ADR-017) y el agente `auditor-respuestas`

## Estado

`Aceptada`

(El estado vive en `02-System/decisions.json`; acá se refleja para lectura.)

## Fecha

2026-09-14

## Contexto

El jurado responde "¿esta respuesta es correcta y útil?" con tres criterios ortogonales y mayoría
2-de-3, sin referencia. Se necesita responder otra pregunta: "¿qué le falta al sistema para responder
completo?", contra la expectativa del golden set (HANK-ADR-024), y convertir esas faltas en backlog.

## Opciones consideradas

### Opción A — Un agente `auditor-respuestas` separado, sin mayoría, con `faltantes[]`

- Pros: pregunta distinta, agente distinto; taxonomía cerrada de faltantes agregable entre preguntas;
  no altera la mayoría 2-de-3 del jurado.
- Contras: un solo voto tiene la inestabilidad ya observada en HANK-TECH-095.

### Opción B — Sumar el auditor como cuarto jurado

- Pros: una sola orquestación.
- Contras: rompe la mayoría 2-de-3; mezcla "calidad" con "gap analysis".

### Opción C — Crear tickets automáticamente desde el script

- Pros: cero intervención.
- Contras: sin juicio de dedup semántica; genera ruido en el backlog.

## Decisión

Opción A. `auditor-respuestas` es un solo agente project-level, read-only, dimensión `completitud`,
que compara la respuesta contra la entrada del golden set y produce `faltantes[]` con taxonomía cerrada
`tipo ∈ {dato, conocimiento_dominio, tool, prompt}` más una `clave` slug para agregación. Reusa el
vocabulario `aprueba | aprueba_con_reservas | rechaza` y `score 1-5`. No vota en el jurado;
`run-jurado.sh` no lo invoca. La captura al backlog es una etapa explícita y opt-in
(`run-auditoria.sh --capturar`) que delega la dedup semántica a `backlog-manager`, con pre-dedup
determinista por `mapeo_tickets` sembrado con HANK-TECH-118..123.

## Consecuencias

- Positivas: el producto principal son los faltantes agregados sobre 68 preguntas, no el veredicto
  individual; el backlog recibe evidencia estructurada.
- Deuda / costo asumido: inestabilidad de un solo voto (HANK-TECH-095); si en HANK-TECH-132 la varianza resulta alta
  se abre ticket de repetición/moda.
- Habilita: `run-auditoria.sh` (HANK-TECH-128/130) y la exportación del auditor al template (HANK-ADR-030).

## Relacionadas

- Relacionada con: HANK-ADR-017, HANK-ADR-023, HANK-ADR-024; HANK-TECH-125, HANK-TECH-128, HANK-TECH-130, HANK-TECH-093, HANK-TECH-095.
