---
domain: tech
type: decision
---

# HANK-ADR-012 — Motor de retrieval híbrido: BM25 + embeddings locales

## Estado

`Aceptada`

(El estado vive en `02-System/decisions.json`; acá se refleja para lectura.)

## Fecha

2026-09-09

## Contexto

Aceptada HANK-ADR-011, hay que elegir cómo se recuperan los fragmentos del corpus. El corpus objetivo es
chico (~30-38 documentos, del orden de 1000 chunks) y está en español, con jerga y siglas de
dominio muy marcadas: EV, MS, `kg MS/ha/día`, "promoción de raigrás", "campo natural", nombres de
lotes y de recursos. Esa jerga es **léxica**: un retriever puramente semántico tiende a confundir
términos técnicos que se parecen entre sí, mientras que BM25 los acierta por coincidencia exacta.

Restricción práctica: Anthropic no expone un endpoint de embeddings, así que la vía "por API"
implica dar de alta otro proveedor. Restricción de contexto: el proyecto es un entregable académico,
así que la reproducibilidad offline de la evaluación pesa más que en un producto comercial.

## Opciones consideradas

### Opción A — Híbrido: BM25 + embeddings locales, fusión RRF

`rank-bm25` para el retriever léxico, `sentence-transformers` con un modelo multilingüe (familia
e5 / bge) para el denso, fusionados con Reciprocal Rank Fusion.

- Pros: no requiere API key ni proveedor nuevo; reproducible offline, que es lo que permite correr
  la evaluación cuantas veces haga falta sin costo; permite comparar tres configuraciones
  (BM25 solo, denso solo, híbrido) y justificar empíricamente la elección; BM25 cubre la jerga
  léxica, el denso cubre las reformulaciones del usuario rural.
- Contras: `sentence-transformers` arrastra `torch` (~2 GB en el `.venv`); primera corrida lenta
  por la descarga del modelo; hay que mantener dos índices.

### Opción B — BM25 solo + rerank con Claude

BM25 recupera k=20 y Claude reordena a 5.

- Pros: cero dependencias pesadas; sin embeddings que construir ni persistir; más simple de
  instalar y explicar.
- Contras: la evaluación del retrieval queda con un solo método, sin contraste — justo la parte que
  la consigna califica; el rerank suma latencia y costo en **cada** consulta, no solo al indexar.

### Opción C — Embeddings vía API (Voyage)

- Pros: mejor calidad en español; sin `torch` en el entorno; indexación rápida.
- Contras: agrega proveedor, clave en el `.env` y costo por indexación y por consulta; la
  evaluación deja de ser reproducible sin gastar; una dependencia externa más para un entregable.

## Decisión

Opción A. El criterio decisivo es la evaluación: es la única opción que produce un contraste de
tres configuraciones sobre el mismo golden set sin costo por corrida, y ese contraste es el
entregable que la consigna pide. El peso de `torch` en el `.venv` es un costo local aceptable a
cambio de eso.

## Consecuencias

- Positivas: retrieval reproducible y gratuito de correr; la elección del motor queda respaldada
  por números propios, no por preferencia; BM25 protege el caso de la jerga técnica, donde un
  retriever denso solo fallaría en silencio.
- Deuda / costo asumido: `.venv` pesado; el índice (`data/index/`) queda fuera de git y hay que
  reconstruirlo con `scripts/build_index.py` en cada entorno; dos retrievers que mantener.
- Habilita a futuro: cambiar el modelo de embeddings es un parámetro de config (`EMBED_MODEL`), y
  migrar a un proveedor por API más adelante solo toca la función que produce los vectores. Con
  ~1000 chunks, similitud coseno con `numpy` alcanza: no se introduce FAISS ni base vectorial.

## Relacionadas

- Relacionada con: HANK-ADR-011 (incorporar el RAG), HANK-ADR-013 (frontera estructurado/corpus).
- Tickets: HANK-TECH-062 (implementación del índice y el retrieval), HANK-TECH-064 (la evaluación que
  justifica esta decisión).
