---
domain: tech
type: tech-ticket
---

# HANK-TECH-063 — Integrar el contexto recuperado al agente con citations

## Objetivo

Que el agente use el corpus al explicar un gráfico y **cite** las fuentes, sin alterar el loop de
tool use existente.

## Contexto

Implementa la parte de generación de HANK-ADR-011, respetando la frontera de HANK-ADR-013 (el cálculo sigue
saliendo del CSV y de las tablas; el corpus aporta interpretación y cita).

**Decisión de diseño: la recuperación es determinista en el paso de explicación, no una tool más.**

Razón concreta: `agent.answer()` (`src/chatbot/agent.py:47`) usa `tool_choice={"type": "any"}` y
toma el primer bloque `tool_use`, asumiendo que `run_tool` devuelve `(fig, summary)`. Una tool de
retrieval no devuelve figura, así que agregarla al dict `TOOLS` obligaría a reescribir el loop para
distinguir tools que continúan el ciclo de las que lo cierran — y lo mismo en `answer_trace`.
Recuperar antes de explicar consigue el mismo efecto sin tocar esa maquinaria.

La API de Anthropic soporta citations de forma nativa: `citations: {"enabled": true}` en cada bloque
`document`. La respuesta llega partida en varios bloques `text`, y los citados traen un array
`citations` con `cited_text`, `document_title` y `char_location`. Es GA, sin beta header. No es
compatible con `output_config.format`, que acá no se usa.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- HANK-TECH-062 (provee `search()` y el índice).

## Tareas

- [ ] En `_explain` (`src/chatbot/agent.py:206`), antes de la llamada al LLM:
  - llamar `search(query, k=config.RAG_TOP_K)`;
  - adjuntar cada chunk como bloque `document` con `citations: {"enabled": True}`, título =
    título del documento y el texto del chunk como contenido;
  - ubicar los `document` blocks **antes** del bloque de texto de la instrucción.
- [ ] Recolectar las citas de la respuesta: recorrer los bloques `text` y juntar los `citations`
      con `cited_text`, `document_title` y ubicación.
- [ ] Actualizar `_system_prompt` (`src/chatbot/agent.py:14`) con una sección de contexto
      recuperado: citar cuando se use, y **decir explícitamente cuándo el corpus no cubre la
      pregunta** en vez de completar de memoria.
- [ ] Extender el valor de retorno: `answer()` pasa de `(fig, texto)` a `(fig, texto, fuentes)`.
      Actualizar `app.py` para mostrar las fuentes debajo de la explicación, y `answer_trace` para
      incluirlas en el dict que devuelve (clave `fuentes`).
- [ ] **Degradación obligatoria**: si `data/index/` no existe, `_explain` sigue funcionando
      exactamente como hoy, sin contexto y sin fuentes. El RAG no puede ser requisito duro para que
      la app arranque.
- [ ] Actualizar los llamadores de `answer()`/`answer_trace()`: `app.py`, `scripts/demo_preguntas.py`
      y los tests existentes en `tests/test_agent.py`.
- [ ] Tests:
  - `_explain` con índice presente → el request incluye bloques `document` con citations habilitadas;
  - `_explain` sin índice → mismo comportamiento que antes del ticket, sin romper;
  - las citas de la respuesta se propagan al valor de retorno;
  - la respuesta sin citas devuelve `fuentes` vacío, no `None`.

## Criterios de aceptación

- Preguntar "¿es buena la tasa de crecimiento del lote X en invierno?" produce gráfico + explicación
  que cita al menos un documento del corpus, con la fuente visible en la UI.
- Con `data/index/` ausente, la app arranca y responde como antes, sin error.
- Una pregunta que el corpus no cubre produce una explicación que lo dice, en vez de inventar.
- `pytest tests/` pasa completo (no solo los tests nuevos).

## Validación esperada

```bash
pytest tests/ -v

# Integración manual:
streamlit run app.py
#   "¿Es buena la tasa de crecimiento del campo natural en invierno?"   → debe citar
#   "¿Cuál es el lote con mayor superficie?"                            → no necesita citar
#
# Degradación:
mv data/index /tmp/index_bak && streamlit run app.py   # debe funcionar sin fuentes
mv /tmp/index_bak data/index
```

## Fuera de alcance

- Convertir el retrieval en una tool que el agente elija (requiere reescribir el loop de `answer`;
  se captura aparte si la evaluación muestra que hace falta).
- Preguntas sin gráfico: `answer()` sigue lanzando si Claude no elige tool. Limitación preexistente.
- Medir la calidad del retrieval o de la generación (HANK-TECH-064).

## Tickets relacionados

- Padre: HANK-TECH-060. Depende de: HANK-TECH-062.
- Decisiones: HANK-ADR-011, HANK-ADR-013.
- Relacionados: HANK-TECH-057 y HANK-TECH-058 (`pending`), que también tocan el loop de `answer`/`_explain`
  — coordinar el orden para evitar conflictos de edición sobre `agent.py`.
