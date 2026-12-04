---
domain: tech
type: tech-ticket
---

# HANK-TECH-069 — Consolidar hallazgos del EDA en el chatbot

## Objetivo

Llevar los hallazgos del EDA (HANK-TECH-068) al comportamiento del chatbot: system prompt,
`schema_summary`, documentación de preguntas y tickets nuevos donde el EDA revele bugs.

## Contexto

El EDA produce conocimiento sobre el dataset que hoy el agente no tiene. Si resulta que la
cadencia de medición es irregular, que `Superficie ha` cambia por lote, o que `agg="sum"` sobre una
tasa diaria no significa nada, el chatbot debería saberlo antes de responder — y ese conocimiento
tiene que llegarle por el system prompt o por las tools, no quedarse en un informe que nadie lee.

**Este ticket queda `not_ready` a propósito.** Su alcance real depende de qué encuentre HANK-TECH-068;
refinarlo antes es inventar. El planner lo convierte en tareas concretas —posiblemente en varios
tickets independientes— con el informe en la mano.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- HANK-TECH-068 (sin el informe no hay hallazgos que consolidar).

## Tareas

Pendientes de refinamiento por el planner. Frentes previstos:

- [ ] Enriquecer el system prompt del agente con las advertencias de calidad de datos que el EDA
      justifique (qué campañas tienen cobertura pobre, qué agregaciones no son válidas).
- [ ] Evaluar si `data.schema_summary()` debe incluir señales de calidad además de min/max/media.
- [ ] Actualizar `docs/preguntas/00-preguntas_ejemplo.md` si alguna pregunta marcada ✅ resulta no estar
      sostenida por los datos.
- [ ] Abrir tickets separados por cada bug o capacidad faltante que el EDA revele.

## Criterios de aceptación

Pendientes de refinamiento. Como mínimo: ningún hallazgo clasificado como "invalida un análisis" en
HANK-TECH-068 queda sin una acción asociada (implementada, ticketeada o descartada con motivo escrito).

## Fuera de alcance

Pendiente de refinamiento.

## Tickets relacionados

- Depende de: HANK-TECH-068.
- Decisiones: HANK-ADR-014.
