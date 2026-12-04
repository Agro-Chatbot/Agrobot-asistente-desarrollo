---
domain: tech
type: decision
---

# HANK-ADR-011 — Incorporar RAG sobre corpus agronómico propio al alcance del MVP

## Estado

`Aceptada`

(El estado vive en `02-System/decisions.json`; acá se refleja para lectura.)

## Fecha

2026-09-09

## Contexto

El chatbot responde únicamente con lo que está en el CSV (`Fecha, CREA, Campo, Lote, Recurso,
Kg MS ha/día, Superficie ha`): elige una tool de graficado, la ejecuta y explica el gráfico
resultante. Puede afirmar que un lote promedió 20,6 kg MS/ha/día, pero no puede decir si ese valor
es alto o bajo para ese recurso en esa estación, ni por qué, ni qué implica para el manejo.

Dos fuerzas empujan a cerrar esa brecha:

- **Producto**: casos de uso ya declarados en `CLAUDE.md` — impacto de sequía sobre el recurso
  forrajero, demanda animal y raciones — no tienen respaldo en las columnas del dataset. La tool
  `soporte_animal` (HANK-ADR-010) declara que su resultado es "capacidad potencial máxima" sin poder
  explicar por qué el número real es menor.
- **Entregable**: las consignas del TP piden profundizar de forma sustantiva en al menos 2 de 4
  áreas. Function calling y orquestación ya están cubiertas por el diseño actual; "Recuperación de
  información y context engineering sobre un corpus propio, con el retrieval evaluado por separado
  de la generación" es la tercera área disponible, y el requisito de evaluación separada es lo que
  distingue un aporte real de un agregado decorativo.

La fuerza en contra es el costo: curar un corpus y anotar un golden set es trabajo humano real, y
abre un segundo frente grande mientras HANK-TECH-059 (motor SQL) sigue esperando su propia ADR.

## Opciones consideradas

### Opción A — Sin RAG: ampliar solo el conocimiento estructurado

Agregar categorías animales y coeficientes como datos validados, y enriquecer las tools existentes.

- Pros: barato; determinista; totalmente coherente con HANK-ADR-002 (tools predefinidas) y HANK-ADR-010;
  no agrega dependencias ni corpus que mantener.
- Contras: no aporta un área nueva al TP, donde tool use y orquestación ya están cubiertas; deja
  sin respaldo los casos de uso de sequía y de interpretación agronómica.

### Opción B — RAG sobre un corpus agronómico curado (~30-38 documentos)

El agente recupera fragmentos de manuales INTA/CREA, fichas de recursos forrajeros, material de
manejo de pastoreo, clima y suelos de la zona, y los cita al explicar.

- Pros: cubre el área 1 de la consigna de forma sustantiva y con retrieval evaluable por separado;
  se combina naturalmente con el flujo existente (datos → gráfico → explicación fundamentada);
  habilita los casos de uso declarados que hoy no tienen sustento.
- Contras: conseguir y curar el corpus es trabajo real; requiere construir un set de evaluación
  anotado; sube el costo por consulta y agrega dependencias al `.venv`.

### Opción C — RAG sobre el propio dataset (asistencia a text-to-SQL)

Recuperar esquema y ejemplos de consultas para guiar el SQL de HANK-TECH-059.

- Pros: sinergia directa con HANK-TECH-059.
- Contras: no es RAG sobre corpus propio en el sentido de la consigna; con 7 columnas el esquema
  entra entero en el prompt, así que el retrieval no aporta nada. Descartada.

## Decisión

Opción B. El criterio decisivo es que es la única que aporta simultáneamente valor de producto
(interpretar y fundamentar, no solo graficar) y profundidad en un área del TP todavía no cubierta.

La decisión se acepta **condicionada**: el RAG solo cumple su objetivo si la evaluación del
retrieval se hace de verdad (HANK-TECH-064). Un RAG sin medición es exactamente el "agregado decorativo"
que la consigna penaliza, y en ese caso hubiera convenido la Opción A.

## Consecuencias

- Positivas: el agente puede citar fuentes verificables; los casos de uso de sequía e
  interpretación agronómica pasan a ser respondibles; el proyecto gana un eje evaluable con
  métricas propias (recall@k, MRR, nDCG).
- Deuda / costo asumido: curación del corpus con validación humana; anotación de un golden set de
  ~50 preguntas; dependencias nuevas en el `.venv`; costo y latencia adicionales por consulta.
- Habilita a futuro: multi-documento, citación en la UI, y un eje de comparación para el informe
  final. No bloquea HANK-TECH-059: son frentes independientes.

## Relacionadas

- Relacionada con: HANK-ADR-002 (tools predefinidas vs codegen), HANK-ADR-010 (modelo de soporte animal),
  HANK-ADR-012 (motor de retrieval), HANK-ADR-013 (frontera estructurado/corpus).
- Tickets: HANK-TECH-060 (épico), HANK-TECH-061, HANK-TECH-062, HANK-TECH-063, HANK-TECH-064.
