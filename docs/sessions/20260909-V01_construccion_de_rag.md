---
alias: 20260909-V01_construccion_de_rag
session_id: b310fb64-63cd-445f-85f9-a1f372d50bc9
fecha_inicio: 2026-09-09
fecha_fin: 2026-09-09 (cierre retroactivo; el hook SessionEnd no llegó a cerrarla)
estado: cerrada
descripcion: Diseño e incorporación de un RAG sobre corpus agronómico propio, con retrieval evaluado por separado de la generación. Se registran HANK-ADR-011..013 y el backlog HANK-TECH-060..064.
domain: sessions
type: session
---

## Retomar

```bash
cd "/Users/lreinoso/Asistente/04-Proyectos/2026Q3_Chatbot"
claude --resume b310fb64-63cd-445f-85f9-a1f372d50bc9
```

## Objetivo

Diseñar e incorporar un RAG sobre un corpus agronómico propio (~30-38 documentos de dominio
forrajero/ganadero), con el retrieval evaluado por separado de la generación, para que el agente
pueda interpretar y fundamentar los números del CSV en vez de solo graficarlos.

Motivación doble: cubrir casos de uso ya declarados en `CLAUDE.md` que hoy no tienen respaldo
(impacto de sequía, demanda animal) y cubrir el área 1 de las consignas del TP ("Recuperación de
información y context engineering sobre un corpus propio").

## Decisiones principales

- **HANK-ADR-011** — Incorporar RAG sobre corpus agronómico propio al alcance del MVP. Se descartó
  el RAG sobre el esquema del dataset (con 7 columnas el esquema entra entero en el prompt).
  Condición explícita: el RAG solo cumple el objetivo si la evaluación del retrieval se hace.
- **HANK-ADR-012** — Motor de retrieval híbrido: BM25 (`rank-bm25`) + embeddings locales
  (`sentence-transformers` multilingüe), fusionados con RRF. Sin API key nueva, reproducible
  offline, y permite comparar tres configuraciones en la evaluación. Anthropic no expone
  endpoint de embeddings, por eso la alternativa API era Voyage.
- **HANK-ADR-013** — Frontera entre conocimiento estructurado y corpus indexado: los coeficientes que
  entran a un cálculo (EV, raciones, eficiencias) viven en CSV validados y se consumen como
  parámetros de tool; el corpus indexado aporta interpretación y cita. **Se calcula con la tabla,
  se cita con el RAG.**
- **Integración sin tocar el loop de tools**: la recuperación es determinista en el paso
  `_explain`, no una tool más. Agregar una tool de retrieval a `TOOLS` obligaría a reescribir
  `answer()`, que hoy asume que todo `tool_use` devuelve `(fig, summary)`.

## Trabajo realizado

- Sesión creada y registrada en el índice.
- HANK-ADR-011, HANK-ADR-012 y HANK-ADR-013 registradas en `02-System/decisions/` y `decisions.json`.
- Backlog creado: HANK-TECH-060 (épico) y HANK-TECH-061..064, con `depends_on` para las olas de
  `run-parallel.sh`.
- Especificación del corpus objetivo en siete grupos temáticos dentro de HANK-TECH-061.
- Tablas de equivalencias en blanco dentro de HANK-TECH-060, a completar por el usuario.

## Pendientes al cerrar

- Las cuatro tablas de equivalencias de HANK-TECH-060 están en blanco: las aporta el usuario.
- El golden set de HANK-TECH-064 requiere anotación humana (por eso el ticket arranca `not_ready`).

## Próximos pasos

Ejecutar HANK-TECH-061 (`./run-parallel.sh --wave`, previsualizando con `--dry-run`): armar la lista
de documentos candidatos con URLs, descargarlos a `data/corpus/` y esperar la validación del
usuario antes de indexar.

## Archivos relevantes

- `02-System/decisions/HANK-ADR-011_rag_corpus_agronomico.md`
- `02-System/decisions/HANK-ADR-012_retrieval_hibrido_bm25_denso.md`
- `02-System/decisions/HANK-ADR-013_frontera_conocimiento_estructurado_corpus.md`
- `02-System/tech-tickets/HANK-TECH-060_rag_corpus_agronomico.md` (tablas de equivalencias en blanco)
- `02-System/tech-tickets/HANK-TECH-061..064_*.md`
- `src/chatbot/agent.py` — `_explain` y `_system_prompt` son los puntos de integración (HANK-TECH-063).

## Tickets relacionados

- Nuevos: HANK-TECH-060, HANK-TECH-061, HANK-TECH-062, HANK-TECH-063, HANK-TECH-064.
- Relacionados: HANK-TECH-052 y HANK-ADR-010 (soporte animal, que el corpus fundamenta), HANK-TECH-056
  (evaluación manual QA, base del juez LLM), HANK-TECH-054 (preguntas reales, semilla del golden set).
- Sin relación de dependencia: HANK-TECH-059 (motor SQL) sigue `not_ready` por su propia ADR pendiente.

## Blockers

Ninguno para arrancar HANK-TECH-061. HANK-TECH-064 espera insumo humano (golden set anotado).
