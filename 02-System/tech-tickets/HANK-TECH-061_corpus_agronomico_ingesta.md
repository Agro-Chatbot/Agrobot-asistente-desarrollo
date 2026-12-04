---
domain: tech
type: tech-ticket
---

# HANK-TECH-061 — Corpus agronómico y pipeline de ingesta

## Objetivo

Reunir y curar el corpus agronómico (~30-38 documentos de acceso público) e implementar el pipeline
que lo convierte en chunks con metadata, listos para indexar.

## Contexto

Primer eslabón de HANK-TECH-060 (HANK-ADR-011). El corpus es lo que permite pasar de "el lote 14 CN promedió
20,6 kg MS/ha/día" a "eso está en el rango alto para campo natural en verano, y acá está la fuente".

Criterio de inclusión, que es lo que decide si el RAG vale la pena: **ningún grupo del corpus puede
ser reemplazable por una columna del CSV.** Si el corpus se llena de material que ya está en el
dataset, el retrieval no aporta nada y el RAG queda decorativo.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

Ninguna.

## Corpus objetivo — siete grupos

| # | Grupo | Docs | Qué habilita que el CSV no puede |
|---|---|---|---|
| 1 | Fichas por recurso forrajero (una por valor de `Recurso`: raigrás, promoción de raigrás, campo natural, alfalfa, avena, agropiro, festuca, verdeos, sorgo) | 10-12 | Interpretar si un valor de `Kg MS ha/día` es alto o bajo para ese recurso y esa estación |
| 2 | Manejo de pastoreo y carga animal (rotativo vs continuo, asignación de forraje, período de descanso, altura de entrada/salida, eficiencia de cosecha, pisoteo) | 5-6 | Matizar el "potencial máximo" de `soporte_animal` con las pérdidas reales |
| 3 | Requerimientos nutricionales por categoría (INTA/CREA: vaca de cría, vaquillona, novillo, ternero de recría; mantenimiento / gestación / lactancia) | 4-5 | Fundamentar y citar los coeficientes de la tabla de equivalencias |
| 4 | Clima y sequía en la Pampa Húmeda (Niño/Niña, efecto sobre producción de MS, balance hídrico, emergencia forrajera) | 4-5 | El caso de uso "impacto de sequía" declarado en `CLAUDE.md`, hoy sin respaldo |
| 5 | Suelos y ambiente — Cuenca del Salado / Tapalqué (alcalinidad, anegamiento, ambientes por lote, aptitud forrajera) | 3-4 | Por qué dos lotes del mismo campo rinden distinto |
| 6 | Metodología de medición de tasa de crecimiento (cortes, jaulas de exclusión, regla, estimación visual; márgenes de error) | 2-3 | "¿Cuánta confianza tiene este número?" |
| 7 | Boletines e informes de campaña regionales (INTA/CREA de la zona) | 3-5 | Referencias comparativas de la zona |

Fuentes candidatas: INTA (EEA Balcarce, Cuenca del Salado, Producir XXI), produccion-animal.com.ar,
revistas CREA, apuntes de cátedra de Agronomía. **Solo material de acceso público**, guardado local,
con fuente y licencia registradas.

## Tareas

- [ ] Armar la lista de documentos candidatos con URL, grupo y justificación, y presentarla al
      usuario **antes** de descargar en masa. El riesgo a evitar es material de otra región o de
      otro sistema productivo contaminando las respuestas.
- [ ] Descargar los documentos validados a `data/corpus/` (fuera de git; agregar a `.gitignore`).
- [ ] Escribir `docs/corpus_fuentes.md`: un renglón por documento con título, fuente, URL, grupo,
      fecha de publicación y licencia.
- [ ] Generar `data/corpus/manifest.json` con la misma información en forma parseable
      (`doc_id`, `titulo`, `fuente`, `url`, `grupo`, `archivo`, `sha256`).
- [ ] Implementar `src/chatbot/corpus.py`:
  - `load_documents(corpus_dir) -> list[Document]`: parseo PDF→texto con `pypdf`, limpieza de
    headers/footers repetidos y de saltos de línea espurios.
  - `chunk(document) -> list[Chunk]`: ~500 tokens con solapamiento ~15%, **respetando límites de
    sección y de párrafo**. El chunking mal hecho es la causa principal de un RAG malo: partir por
    estructura, no por conteo ciego de caracteres.
  - Metadata por chunk: `chunk_id`, `doc_id`, `titulo`, `fuente`, `grupo`, `pagina`, `seccion`.
  - Error legible ante PDF vacío, ilegible o sin texto extraíble, siguiendo el patrón de
    `ChartError` en `charts.py` (excepción propia del módulo con mensaje en español).
- [ ] Agregar `pypdf` a `pyproject.toml`.
- [ ] Tests en `tests/test_corpus.py`:
  - chunking determinista (misma entrada → mismos `chunk_id`);
  - solapamiento efectivo entre chunks consecutivos;
  - metadata completa en todos los chunks;
  - PDF sin texto extraíble → excepción legible;
  - un documento más corto que un chunk produce exactamente un chunk.

## Criterios de aceptación

- `data/corpus/` contiene entre 25 y 40 documentos validados por el usuario, todos registrados en
  `docs/corpus_fuentes.md` y en `manifest.json`.
- Los siete grupos están representados, ninguno vacío.
- `corpus.load_documents()` + `corpus.chunk()` producen del orden de 800-1300 chunks con metadata
  completa.
- `pytest tests/test_corpus.py` pasa.

## Validación esperada

```bash
pytest tests/test_corpus.py -v

python3 -c "
from chatbot import corpus
docs = corpus.load_documents('data/corpus')
chunks = [c for d in docs for c in corpus.chunk(d)]
print(f'{len(docs)} docs, {len(chunks)} chunks')
print(chunks[0])
"
```

## Fuera de alcance

- Construir el índice o buscar (HANK-TECH-062).
- Tocar `agent.py` o `app.py` (HANK-TECH-063).
- El golden set de evaluación (HANK-TECH-064).
- OCR de PDFs escaneados: si un documento no tiene texto extraíble, se descarta del corpus y se
  registra el motivo en `docs/corpus_fuentes.md`.

## Tickets relacionados

- Padre: HANK-TECH-060. Bloquea: HANK-TECH-062.
- Decisiones: HANK-ADR-011, HANK-ADR-013.
