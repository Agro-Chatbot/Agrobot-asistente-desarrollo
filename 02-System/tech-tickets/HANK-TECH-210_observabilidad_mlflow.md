---
domain: tech
type: tech-ticket
---

# HANK-TECH-210 — Trazas de las llamadas al LLM con MLflow

## Objetivo

Registrar cada llamada del agente al LLM en MLflow para inspeccionar prompt, tools, respuesta,
tokens y latencia.

## Contexto

Pedido del equipo (snippet con `mlflow.openai.autolog()`), adaptado al SDK de Anthropic. Decisión
en HANK-ADR-048.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

Ninguna

## Tareas

- [x] `config.py`: `MLFLOW_TRACKING_URI` (vacío = desactivado) y `MLFLOW_EXPERIMENT`.
- [x] `llm.py`: si hay URI, `set_tracking_uri`, `set_experiment` y `mlflow.anthropic.autolog()`.
- [x] `pyproject.toml`: extra `observabilidad = ["mlflow>=3.0"]`; `.env.example` documentado.

## Criterios de aceptación

- Sin `MLFLOW_TRACKING_URI`, la suite pasa igual que antes y mlflow no se importa.
- Con `mlflow ui` corriendo y la variable definida, una llamada a `messages.create` aparece como
  traza en el experimento `Trace_AgroBot` (verificado: `tr-b98eb872…`, span `Messages.create`).

## Fuera de alcance

Spans propios por consulta o por tool (opción B de HANK-ADR-048).

## Tickets relacionados

- HANK-ADR-048
