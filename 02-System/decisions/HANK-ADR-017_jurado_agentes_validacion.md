---
domain: tech
type: decision
---

# HANK-ADR-017 — Validación de respuestas por jurado heterogéneo de agentes

## Estado

`Aceptada`

(El estado vive en `02-System/decisions.json`; acá se refleja para lectura.)

## Fecha

2026-09-10

## Contexto

El EDA de HANK-TECH-068 encontró que respuestas ya publicadas del chatbot están mal (la pregunta 20
reporta 72,5% de superficie para campo natural cuando el valor real es 47,5%). Ese hallazgo salió
de un análisis puntual, no de un mecanismo: hoy no hay forma sistemática de saber si una respuesta
del agente es confiable, y menos de saberlo cada vez que las respuestas se regeneran.

Hace falta un mecanismo de evaluación repetible. La pregunta de diseño es **quién juzga**: un juez
LLM único es el patrón más difundido, pero también el más ciego a sus propios sesgos — un modelo
que produjo la respuesta tiende a validarla.

Contexto académico: el TP de IA Agéntica pide poder mostrar un esquema de evaluación; un jurado de
agentes con criterios distintos es un artefacto más demostrable que un score suelto.

## Opciones consideradas

### Opción A — Jurado heterogéneo de tres agentes

`data-analyst` (¿el número se sostiene en los datos?), `code-reviewer` (¿la tool call fue la
correcta según el schema?) y un `evaluador-dominio` nuevo (¿le sirve a un productor rural o lo
induce a error?). Cada uno emite una boleta y el veredicto sale por mayoría simple.

- Pros: los tres criterios son ortogonales y detectan fallas distintas — el error de la pregunta
  20 es invisible para quien solo mira el schema de la tool call, y el de una respuesta correcta
  pero inaccionable es invisible para quien solo mira los datos; dos de los tres agentes ya
  existen; el desacuerdo entre jurados es en sí mismo información sobre la respuesta.
- Contras: hay que construir y calibrar un agente nuevo; tres invocaciones por pregunta cuestan
  más que una; un jurado puede quedar sistemáticamente en minoría y volverse decorativo.

### Opción B — N corridas del mismo agente evaluador

Un evaluador único corre 3 o 5 veces y se registran los N votos.

- Pros: barato de construir, una sola definición de agente que calibrar; mide dispersión del
  juicio.
- Contras: mide **consistencia**, no correctitud — los N votos del mismo modelo con el mismo
  prompt correlacionan fuerte entre sí, así que un error sistemático de criterio se repite N veces
  y sale "validado por unanimidad". Es precisamente el modo de falla que este mecanismo existe
  para evitar.

### Opción C — Voto libre, sin jurado fijo

Cualquier agente que pase por la respuesta puede dejar su voto.

- Pros: cero orquestación.
- Contras: ninguna pregunta tiene garantía de cobertura; los conteos no son comparables entre
  preguntas; no hay corrida reproducible.

## Decisión

Se elige **Opción A — jurado heterogéneo**. El criterio decisivo: la Opción B mide la consistencia
de un criterio en vez de contrastar criterios, y el error que originó todo esto (sumar un atributo
de lote una vez por medición) solo lo ve quien mira los datos, no quien mira el código ni quien
mira la utilidad.

Boleta: `veredicto` (`aprueba` / `aprueba_con_reservas` / `rechaza`), `score` 1-5, `dimension` y
`motivo` de una línea. Veredicto final por **mayoría simple**; empate o dispersión total queda como
`sin_consenso` — que es un resultado informativo, no un fallo de la corrida.

El jurado **vota, no corrige**: un voto negativo no autoriza a nadie a cambiar código. El trabajo
derivado se captura como ticket (`backlog-rule.md`).

## Consecuencias

- Positivas: cada respuesta queda con una evaluación trazable y reproducible; el desacuerdo entre
  criterios queda registrado en vez de promediarse hasta desaparecer; el mecanismo se puede
  revotar después de un fix y comparar contra la línea de base.
- Deuda / costo asumido: tres invocaciones por pregunta (20 preguntas × 3 agentes por corrida
  completa); el `evaluador-dominio` hay que calibrarlo — si sus motivos terminan siendo los mismos
  que los del `data-analyst`, el jurado tiene dos jurados y no tres, y hay que revisar los prompts.
- Habilita: HANK-TECH-078, HANK-TECH-079, HANK-TECH-080; y la comparación antes/después de HANK-TECH-074.

## Relacionadas

- HANK-ADR-018 (registro donde se persisten los votos, complementaria)
- HANK-ADR-015 (frontera del `data-analyst`: analiza y vota, no implementa)
- HANK-TECH-079, HANK-TECH-080 (origen de esta decisión)
