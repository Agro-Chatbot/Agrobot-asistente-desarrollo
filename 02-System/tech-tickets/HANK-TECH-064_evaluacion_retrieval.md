---
domain: tech
type: tech-ticket
---

# HANK-TECH-064 — Evaluación del retrieval separada de la generación

## Objetivo

Medir la calidad del retrieval de forma independiente de la generación, comparando las tres
configuraciones (BM25, denso, híbrido RRF) sobre un golden set anotado, y medir aparte la fidelidad
de las respuestas al contexto recuperado.

## Contexto

Es **la parte que la consigna califica**, no un extra: el TP pide "retrieval evaluado por separado
de la generación" (`docs/presentaciones/00-consignas_del_trabajo.md`, l. 26), y HANK-ADR-011 aceptó
incorporar el RAG **condicionado** a que esta evaluación se haga. Además es lo que justifica
empíricamente la elección de motor de HANK-ADR-012: sin el contraste de las tres configuraciones, el
híbrido es una preferencia, no una decisión respaldada.

**Estado `not_ready`:** el golden set requiere anotación humana (qué chunk responde a qué pregunta).
Misma situación que HANK-TECH-054. Pasa a `ready` cuando el golden set esté anotado o cuando se acuerde
un procedimiento de anotación asistida.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- HANK-TECH-062 (los tres `method` de `search()` que se comparan).
- Insumo humano: golden set anotado. **Bloqueante para pasar a `ready`.**
- Relacionado: HANK-TECH-054 (preguntas reales de usuarios) y `docs/preguntas/00-preguntas_ejemplo.md` como semilla.

## Tareas

- [ ] Definir el formato del golden set en `docs/eval/retrieval_goldenset.jsonl`, un objeto por línea:
      `{"id", "pregunta", "chunk_ids_relevantes": [...], "grupo", "origen"}`.
- [ ] Sembrar ~50 preguntas a partir de `docs/preguntas/00-preguntas_ejemplo.md`, de los siete grupos del corpus
      y de HANK-TECH-054 cuando destrabe. Cubrir los tres tipos: jerga literal (donde BM25 debería ganar),
      paráfrasis del usuario rural (donde el denso debería ganar), y preguntas mixtas.
- [ ] **Anotación humana** de los `chunk_ids_relevantes` de cada pregunta.
- [ ] Implementar `scripts/eval_retrieval.py`:
  - corre las 50 preguntas contra `search(method=...)` para `bm25`, `dense` y `hybrid`;
  - calcula `recall@k` (k = 1, 3, 5, 10), `MRR` y `nDCG@10`;
  - emite una tabla comparativa (Markdown) y un JSON con los números crudos;
  - reporta también las preguntas donde **todas** las configuraciones fallan: son las que indican
    huecos del corpus, no del retriever.
- [ ] Implementar la evaluación de generación, **separada**: sobre contexto fijo (los chunks ya
      recuperados), un juez LLM con rúbrica mide fidelidad (¿la respuesta se deriva de los chunks
      citados?) y utilidad. Calibrar la rúbrica contra evaluación humana de un subconjunto,
      apoyándose en HANK-TECH-056.
- [ ] Escribir `docs/eval/retrieval_resultados.md`: tabla comparativa, fecha de corrida, modelo de
      embeddings usado, tamaño del corpus, y la lectura de los resultados (qué configuración gana,
      en qué tipo de pregunta, y qué huecos del corpus aparecieron).
- [ ] Registrar el costo de la corrida del juez LLM en el ledger (agente `cost-monitor`).

## Criterios de aceptación

- `python3 scripts/eval_retrieval.py` corre end-to-end y produce la tabla comparativa.
- `docs/eval/retrieval_resultados.md` reporta recall@k, MRR y nDCG para las tres configuraciones,
  con fecha de corrida.
- La evaluación de generación reporta fidelidad sobre contexto fijo, con el acuerdo juez-humano
  medido sobre el subconjunto calibrado.
- El documento concluye explícitamente si el híbrido de HANK-ADR-012 se justifica o si conviene revisarla
  — un resultado que contradiga la ADR es un resultado válido y se registra como nueva ADR.

## Validación esperada

```bash
python3 scripts/eval_retrieval.py --out docs/eval/retrieval_resultados.md
cat docs/eval/retrieval_resultados.md
```

## Fuera de alcance

- Optimizar el retriever a partir de los resultados: si la evaluación muestra que hace falta rerank
  o un chunking distinto, se captura como ticket nuevo. Este ticket **mide**, no ajusta.
- Evaluar las tools de graficado (HANK-TECH-056 cubre el QA manual de las respuestas end-to-end).

## Tickets relacionados

- Padre: HANK-TECH-060. Depende de: HANK-TECH-062, y de un insumo humano (golden set).
- Decisiones: HANK-ADR-011 (que condiciona su aceptación a este ticket), HANK-ADR-012 (que este ticket
  justifica o refuta).
- Relacionados: HANK-TECH-054, HANK-TECH-055, HANK-TECH-056.
