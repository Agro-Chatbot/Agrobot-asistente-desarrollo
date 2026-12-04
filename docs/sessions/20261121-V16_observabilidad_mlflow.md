---
alias: 20261121-V16_observabilidad_mlflow
session_id: 80fbdadf-a9ca-4c58-b2f9-cb6a9931c7e7
fecha_fin: 2026-11-21 19:09 ART
estado: cerrada
descripcion: Observabilidad del chat con MLflow (autolog de Anthropic opcional por .env)
origen: interactiva
domain: sessions
type: session
---

## Retomar

```bash
cd "/Users/lreinoso/Asistente/2026Q3_Chatbot"
claude --resume 80fbdadf-a9ca-4c58-b2f9-cb6a9931c7e7
```

## Objetivo

- **Objetivo:** Instrumentar el chat con trazas de MLflow (`mlflow.anthropic.autolog()`).
- **Entregable:** trazas visibles en `mlflow ui`; HANK-ADR-048, HANK-TECH-210 y CHANGELOG.

> Bitácora autogenerada automáticamente (sesión en curso).

## Decisiones principales

- HANK-ADR-048: trazas con `mlflow.anthropic.autolog()` (no `openai`, como traía el snippet del equipo: el proyecto usa el SDK de Anthropic), activado solo si `.env` define `MLFLOW_TRACKING_URI`; opción B (spans por consulta/tool) diferida.
- Puerto fijo de Streamlit en 8501 (opción B pedida por el usuario): las trazas no dependen del puerto, todas las instancias reportan al MLflow de :5000.

## Trabajo realizado

- Arranque — `git pull` de `~/.claude` y del monorepo + `/project-status Chatbot-Hank_agro`; la conversación quedó en V16 (no V15) y se renombró a `20261121-V16_observabilidad_mlflow` en el archivo y en `docs/sessions.md`.
- mlflow 3.18 en `.venv` — `pip install --only-binary=cryptography "cryptography>=43,<51" mlflow` (cryptography 50 no trae wheel para macOS 13 x86_64 y falla compilando con Rust).
- Tracing opcional — `config.py` (`MLFLOW_TRACKING_URI`, `MLFLOW_EXPERIMENT`=`Trace_AgroBot`), `llm.py` (`set_tracking_uri` + `set_experiment` + `mlflow.anthropic.autolog()` bajo `if`), extra `observabilidad` en `pyproject.toml`, `.env.example` documentado.
- Verificación — `mlflow ui --port 5000` en background + `messages.create` real: traza `tr-b98eb872…` (span `Messages.create`, ERROR por 401 de la key en ese momento). Suite: 369 ok, 3 fallos preexistentes en `test_auditoria_preguntas.py` (iguales con `git stash`).
- Registro — HANK-ADR-048 + `decisions.json`; HANK-TECH-210 (done) vía `register_ticket.py` con `writes`/`origen`; entrada en CHANGELOG.
- Export a la solución — `export_agrobot.py` (4 archivos) + tests del clon (199 ok) + commit `c296970` pusheado a `origin` y `org` con el credential helper de `gh`.
- Puertos — cerrado Streamlit de 8503 y 8504 (`kill`, el primero con `-9`); `.streamlit/config.toml` suma `[server] port = 8501`; `.env` con `MLFLOW_TRACKING_URI` (quedó duplicada porque el usuario la agregó a la vez; se borró la copia); `.gitignore` suma `mlflow.db` y `mlartifacts/`.

## Pendientes al cerrar

- Siguen abiertas 4 instancias de Streamlit (8501 17:22, 8502 17:45, 8503 18:11, 8505 18:20): cerrarlas y lanzar una sola (queda en 8501 con trazas). Quedó la pregunta sin responder.
- `mlflow.db` ya está trackeado en git (commit `d377a37`): falta `git rm --cached mlflow.db` para que el `.gitignore` tenga efecto; quedó sin commitear su modificación.
- `.streamlit/config.toml` (puerto) no se exportó a la solución.
- HANK-ADR-048 no está en la lista blanca del export.
- El `mlflow ui` lanzado por el asistente muere con la conversación: correr `mlflow ui` en una terminal propia.

## Próximos pasos

- Cerrar las instancias de Streamlit, `git rm --cached mlflow.db`, lanzar `mlflow ui` + `.venv/bin/streamlit run app.py` y confirmar que una consulta del chat aparece en el experimento `Trace_AgroBot`.

## Archivos relevantes

## Tickets relacionados

- HANK-TECH-210 (done), HANK-ADR-048.

## Blockers
