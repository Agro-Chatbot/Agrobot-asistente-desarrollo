---
domain: tech
type: decision
---

# HANK-ADR-019 — Correr las preguntas reales en dos variantes, con el mapeo anclado en los lotes

## Estado

`Aceptada`

(El estado vive en `02-System/decisions.json`; acá se refleja para lectura.)

## Fecha

2026-09-10

## Contexto

Las 24 preguntas reales recopiladas para la segunda ronda (HANK-TECH-081) nombran 16
establecimientos —Il Garda, Bunge, Mis Hijos, La Familia…— y **ninguno existe** en
`data/tapalqueii.csv`, que tiene otros 32. Varias piden además milímetros de lluvia, que no es
una columna del dataset, y diez usan "hoy" o "este mes", cuando el último dato es del
2026-08-21.

Corrirlas tal cual produce 24 respuestas donde el agente no encuentra el campo: mide robustez,
pero no dice nada sobre su capacidad analítica. Reescribirlas para que apunten a entidades
reales mide la capacidad, pero pierde la señal de qué pasa cuando una pregunta real llega tal
como la formula un productor — que es precisamente el escenario del proyecto.

Hay un dato que cambia el cálculo: los **lotes sí existen** (`4`, `8`, `3c`, `4b`, `20b`, `8a`,
`14agropiro`) y los recursos también. Solo los nombres de campo son ajenos al dataset.

## Opciones consideradas

### Opción A — Solo la variante literal

- Pros: máxima fidelidad al insumo; una sola corrida; mide honestamente el comportamiento ante
  preguntas fuera de cobertura.
- Contras: no distingue "el agente no sabe analizar" de "el dato no está"; casi todas las
  preguntas fallarían por la misma causa y el ejercicio no discriminaría nada.

### Opción B — Solo la variante normalizada

- Pros: mide capacidad analítica pura; todas las preguntas tienen chance de responderse.
- Contras: descarta el hallazgo más relevante para el producto —qué hace el agente cuando le
  preguntan por un campo que no tiene—; y la reescritura la hacemos nosotros, con lo cual el set
  deja de ser "preguntas reales".

### Opción C — Las dos variantes, con mapeo anclado en los lotes

- Pros: la comparación por pregunta separa las dos causas de fallo; el mapeo no es arbitrario
  porque los lotes mencionados anclan qué campo real corresponde: los tres lotes
  `20b`/`8a`/`14agropiro` solo conviven en Shaw, y los pares `4`/`8` y `3c`/`4b` conviven en más
  de un campo pero concentran su volumen en Montenegro (564/569 filas contra 135/135 en El
  Fortín) y en Capandeguy (569/570 contra 54/127 en Miramonte) respectivamente.
- Contras: duplica el costo de API y el volumen del documento resultante.

## Decisión

Opción C. El criterio decisivo es que la comparación entre variantes es la única forma de
atribuir cada fallo a su causa, y el anclaje por lotes vuelve el mapeo verificable contra el CSV
en lugar de una asignación inventada.

Tres consecuencias operativas de la decisión:

- El mapeo se **congela** en el repo. `answer_trace` ya es no determinista; regenerarlo por LLM
  en cada corrida agregaría una segunda fuente de varianza y volvería incomparables dos corridas
  de la misma pregunta.
- El mapeo es de **pares `(Campo, Lote)`**, no de dos sustituciones independientes: `Lote` no es
  una clave (el lote `4` aparece en 4 campos), así que sustituir por separado genera
  combinaciones inexistentes.
- La variante normalizada fija **fecha de referencia = 2026-08-21**. "hoy" y "este mes" no son
  irreducibles: son lo más reducible que hay, y si no se traducen caen en el
  `ChartError("El filtro aplicado no devuelve datos")` de `_apply_filters` y la pregunta no mide
  nada.

Lo que no tiene traducción posible —lluvia en milímetros, fertilización— se marca como tal y se
corre igual: ver cómo reacciona el agente ante un pedido sin respaldo en el dato es parte de lo
que la ronda quiere medir.

## Consecuencias

- Positivas: cada fallo queda atribuido a una causa (dato ausente, toolset insuficiente, o
  agente); el mapeo es auditable contra el CSV; las corridas son comparables entre sí.
- Deuda / costo asumido: el doble de llamadas a la API; un documento de respuestas el doble de
  largo; y un mapeo que es nuestro, no del dominio — mientras el usuario no aporte la
  correspondencia real (HANK-TECH-086), la variante normalizada tiene sentido técnico pero no
  agronómico.
- Habilita comparar la ronda 2 con la ronda 1 curada, y alimentar `preguntas_ejemplo_v2`
  (HANK-TECH-055) con evidencia en vez de intuición.

## Relacionadas

- Relacionada con: HANK-ADR-006 (campaña = año calendario), HANK-ADR-007 (estaciones), HANK-ADR-008 (columnas
  derivadas), HANK-ADR-020 (mecánica de la corrida).
- Tickets: HANK-TECH-081, HANK-TECH-082, HANK-TECH-084, HANK-TECH-086.
