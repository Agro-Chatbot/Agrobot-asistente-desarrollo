---
domain: tech
type: tech-ticket
---

# HANK-TECH-062 — Índice híbrido BM25 + denso y función de retrieval

## Objetivo

Construir el índice del corpus y exponer `search(query, k)`, que recupera los chunks más relevantes
combinando BM25 y embeddings densos mediante Reciprocal Rank Fusion.

## Contexto

Implementa HANK-ADR-012. El híbrido no es sofisticación gratuita: la jerga del dominio (EV, MS,
`kg MS/ha/día`, "promoción de raigrás", nombres de lote) es **léxica**, y un retriever puramente
semántico la confunde; BM25 la acierta por coincidencia exacta. A la inversa, el usuario rural
reformula ("¿cuánto pasto hay?" por "tasa de crecimiento de materia seca") y ahí el denso es el que
salva la consulta.

Escala: ~1000 chunks. Similitud coseno con `numpy` alcanza y sobra — **no** introducir FAISS ni una
base vectorial.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- HANK-TECH-061 (produce los chunks con metadata que este ticket indexa).

## Tareas

- [ ] Agregar a `pyproject.toml`: `rank-bm25`, `sentence-transformers`, `numpy`.
- [ ] Agregar config en `src/chatbot/config.py`, siguiendo el patrón de `CSV_PATH` (ruta relativa
      resuelta contra `PROJECT_ROOT`):
  - `CORPUS_DIR` (default `data/corpus`)
  - `INDEX_DIR` (default `data/index`)
  - `EMBED_MODEL` (default: modelo multilingüe de la familia e5/bge)
  - `RAG_TOP_K` (default 5)
- [ ] Documentar las cuatro variables en `VARIABLES.md`.
- [ ] Implementar `src/chatbot/retrieval.py`:
  - `build_index(chunks, index_dir)`: persiste embeddings en `.npy`, metadata de chunks en `.json`
    y el corpus tokenizado para BM25. Guardar también el nombre del modelo de embeddings usado,
    para detectar índices construidos con otro modelo.
  - `search(query, k=RAG_TOP_K, method="hybrid") -> list[Chunk]`, con `method` en
    `{"bm25", "dense", "hybrid"}` — los tres modos son necesarios para HANK-TECH-064.
  - Fusión RRF: `score(c) = Σ 1 / (60 + rank_i(c))` sobre los rankings de cada retriever.
  - Índice ausente o construido con otro `EMBED_MODEL` → error legible que indique correr
    `scripts/build_index.py`.
- [ ] `scripts/build_index.py`: CLI que corre ingesta (HANK-TECH-061) + `build_index`, reporta cantidad
      de docs y chunks, y es idempotente (reconstruye desde cero).
- [ ] Agregar `data/index/` a `.gitignore`.
- [ ] Tests en `tests/test_retrieval.py`, con un corpus sintético de ~10 chunks y embeddings
      mockeados o un modelo mínimo (los tests no deben descargar modelos grandes):
  - BM25 recupera el chunk que contiene el término exacto;
  - el denso recupera el chunk parafraseado que BM25 no encuentra;
  - RRF fusiona correctamente dos rankings conocidos;
  - `k` limita la cantidad de resultados;
  - índice ausente → error legible;
  - índice con otro modelo de embeddings → error legible.

## Criterios de aceptación

- `python3 scripts/build_index.py` construye `data/index/` desde `data/corpus/` y reporta el conteo.
- `search("cuánto pasto produce el raigrás en invierno")` devuelve chunks del grupo 1 del corpus.
- Los tres `method` funcionan y devuelven rankings distintos entre sí.
- Reconstruir el índice dos veces produce el mismo resultado (determinismo).
- `pytest tests/test_retrieval.py` pasa sin descargar el modelo de embeddings completo.

## Validación esperada

```bash
python3 scripts/build_index.py
pytest tests/test_retrieval.py -v

python3 -c "
from chatbot.retrieval import search
for c in search('cuántos kilos de materia seca consume una vaca por día', k=3):
    print(f\"[{c.fuente}] {c.texto[:120]}...\")
"
```

## Fuera de alcance

- Rerank con cross-encoder o con Claude: si la evaluación de HANK-TECH-064 muestra que hace falta, se
  captura como ticket aparte.
- Integrar al agente (HANK-TECH-063) y medir (HANK-TECH-064).
- Actualización incremental del índice: se reconstruye entero, que a esta escala tarda poco.

## Tickets relacionados

- Padre: HANK-TECH-060. Depende de: HANK-TECH-061. Bloquea: HANK-TECH-063, HANK-TECH-064.
- Decisiones: HANK-ADR-012.
