---
domain: tech
type: decision
---

# HANK-ADR-013 — Frontera entre conocimiento estructurado y corpus indexado

## Estado

`Aceptada`

(El estado vive en `02-System/decisions.json`; acá se refleja para lectura.)

## Fecha

2026-09-09

## Contexto

Al incorporar el RAG (HANK-ADR-011) aparece una pregunta de diseño que atraviesa todo el sistema: qué
conocimiento de dominio va al índice y qué conocimiento se persiste como dato estructurado.

El caso testigo es la tabla de equivalencias animales. Un Equivalente Vaca son 400 kg a
mantenimiento y consume 8 kg MS/día (HANK-ADR-010); un ternero, una vaquillona o una vaca en lactancia
consumen distinto. Esa tabla es chica, cerrada y **entra a una fórmula**. El material que la
fundamenta —los manuales de INTA y CREA que explican de dónde salen esos coeficientes y cuándo no
aplican— es textual, extenso y abierto.

Tratar a los dos igual rompe el sistema por un lado o por el otro.

## Opciones consideradas

### Opción A — Todo al índice

Indexar también las tablas de coeficientes, y que el agente recupere el valor que necesita.

- Pros: un solo mecanismo de conocimiento; agregar un coeficiente es agregar un documento.
- Contras: vuelve **probabilístico** un dato que debe ser determinista. Si el retrieval no trae la
  fila correcta, `soporte_animal` calcula con una ración equivocada y devuelve un número plausible
  y errado, sin error visible. Es el peor modo de falla posible en una herramienta de cálculo:
  silencioso y creíble.

### Opción B — Todo estructurado

Volcar el conocimiento agronómico a tablas y descartar el corpus.

- Pros: determinista de punta a punta.
- Contras: el matiz agronómico no cabe en celdas. "En años Niña el raigrás anticipa el pico de
  producción" no es una fila; convertirlo en una lo destruye. Además equivale a descartar HANK-ADR-011.

### Opción C — Frontera explícita según el rol del dato

El conocimiento que **entra a un cálculo** se persiste estructurado; el que **aporta interpretación
o justificación** se indexa.

- Pros: cada mecanismo hace lo que hace bien; el cálculo no depende de que el retrieval acierte, y
  la interpretación no se ve forzada a caber en una tabla; un mismo hecho puede vivir en ambos
  lados con roles distintos (el coeficiente calcula, el documento lo justifica y lo cita).
- Contras: dos lugares donde vive conocimiento de dominio, con riesgo de que se desincronicen;
  requiere criterio al clasificar cada dato nuevo.

## Decisión

Opción C. La regla operativa es: **se calcula con la tabla, se cita con el RAG.**

Los coeficientes que alimentan un cálculo viven como CSV validados bajo `data/equivalencias/` y se
consumen como parámetros de tool (mismo patrón que `racion_kg_dia` en HANK-ADR-010). El corpus indexado
aporta interpretación, contexto y la cita de la fuente. Un valor puede aparecer en ambos lados: el
número que calcula es el de la tabla; el documento explica de dónde sale y cuándo no aplica.

## Consecuencias

- Positivas: elimina el modo de falla silencioso de la Opción A; el usuario puede preguntar "¿de
  dónde sale que un EV consume 8 kg?" y recibir una cita, mientras el cálculo sigue siendo
  reproducible; las tablas quedan versionadas y revisables por el usuario del dominio.
- Deuda / costo asumido: hay que clasificar cada dato de dominio nuevo al incorporarlo, y mantener
  la coherencia entre lo que dice la tabla y lo que dice el corpus. Cuando difieran, la tabla es la
  que gobierna el cálculo.
- Habilita a futuro: las categorías animales que HANK-ADR-010 descartó por complejidad de MVP (Opción C
  de esa ADR) pueden entrar ahora como dato aportado, sin lógica nueva ni cambio en el modelo de
  cálculo.

## Relacionadas

- Relacionada con: HANK-ADR-010 (modelo de soporte animal y ración configurable), HANK-ADR-011 (incorporar
  el RAG), HANK-ADR-002 (tools predefinidas con parámetros validados).
- Tickets: HANK-TECH-060 (tablas de equivalencias a aportar), HANK-TECH-061 (qué entra al corpus),
  HANK-TECH-063 (integración al agente).
