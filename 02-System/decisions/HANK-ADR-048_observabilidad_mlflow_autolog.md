---
domain: tech
type: decision
---

# HANK-ADR-048 — Observabilidad del agente con MLflow (autolog de Anthropic, opcional por `.env`)

## Estado

`Aceptada`

(El estado vive en `02-System/decisions.json`; acá se refleja para lectura.)

## Fecha

2026-11-21

## Contexto

El chat no deja registro inspeccionable de cada llamada al LLM (prompt, tools, respuesta, tokens,
latencia). El equipo propuso MLflow con `mlflow.openai.autolog()`, pero el proyecto usa el SDK de
Anthropic (`src/chatbot/llm.py`): el autolog de OpenAI no trazaría nada. La app y los tests no
deben depender de que haya un servidor MLflow corriendo.

## Opciones consideradas

### Opción A — `mlflow.anthropic.autolog()` activado por `MLFLOW_TRACKING_URI`

- Pros: ~10 líneas en `llm.py`/`config.py`; traza cada `messages.create` sin tocar el loop de
  `agent.py`; sin la variable, mlflow ni se importa (app y tests sin cambios).
- Contras: cada llamada es un span suelto; no agrupa los pasos de una misma consulta.

### Opción B — A más spans propios (`@mlflow.trace` en `answer` y en cada tool)

- Pros: una traza por consulta con el árbol LLM → tool → LLM.
- Contras: toca el loop de `agent.py`, que tiene abierto un hallazgo de duplicación
  `answer`/`answer_trace`.

## Decisión

Opción A: es lo mínimo que cumple el pedido y es reversible. B queda para cuando haga falta ver
el árbol por consulta.

## Consecuencias

- Positivas: con `mlflow ui` y `MLFLOW_TRACKING_URI=http://localhost:5000` en `.env`, cada
  llamada queda trazada en el experimento `MLFLOW_EXPERIMENT` (default `Trace_AgroBot`), incluidas
  las fallidas (estado ERROR).
- Deuda / costo asumido: `mlflow` es dependencia opcional (`pip install -e .[observabilidad]`); en
  macOS 13 x86_64 `cryptography` 50 no trae wheel y hay que instalar con
  `--only-binary=cryptography` (queda 48.x).
- Habilita: spans por consulta (opción B) y evaluación de trazas en MLflow.

## Relacionadas

- Relacionada con: HANK-TECH-210, sesión `20261121-V16_observabilidad_mlflow`.
