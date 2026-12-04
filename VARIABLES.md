# VARIABLES.md — Variables de configuración del toolkit

Este archivo documenta las variables de configuración que el toolkit de Claude Code
utiliza para operar: rutas de proyecto, integraciones opcionales y parámetros de
comportamiento de los agentes.

Las variables se configuran en dos lugares:
- `.claude/settings.json` — inyectadas como env vars en cada sesión de Claude Code.
- `.claude/toolkit-manifest.json` — leídas directamente por scripts del toolkit.

Las variables de la aplicación (API keys, modelo LLM, ruta del CSV) viven en `.env`
y no se documentan aquí; `.env` nunca se versiona.

---

## Variables del proyecto

| Variable | Ubicación | Descripción | Editable por el usuario |
|---|---|---|---|
| `PROJECT_SLUG` | settings.json, toolkit-manifest.json | Identificador corto del proyecto; se usa en nombres de archivos de history y logs. | Sí, al renombrar el proyecto. |
| `PROJECT_ROOT` | settings.json, toolkit-manifest.json | Ruta absoluta a la raíz del proyecto. Actualizar si el directorio se mueve. | Sí, al mover el proyecto. |
| `SESSIONS_DIR` | settings.json, toolkit-manifest.json | Ruta relativa al directorio de archivos de sesión (`.md` por sesión). | Solo si se cambia la estructura de `docs/`. |
| `SESSIONS_INDEX` | settings.json, toolkit-manifest.json | Ruta relativa al índice de sesiones (tabla resumen). | Solo si se cambia la estructura de `docs/`. |
| `TZ_OFFSET_HOURS` | settings.json, toolkit-manifest.json | Offset UTC de la zona horaria del proyecto (ART = `-3`). Usado para fecha/hora en nombres de sesión. | Sí, si el proyecto opera en otra zona horaria. |
| `TZ_LABEL` | settings.json, toolkit-manifest.json | Etiqueta legible de la zona horaria (ej. `ART`). | Sí, coherente con `TZ_OFFSET_HOURS`. |

## Variables de integración GitHub

| Variable | Ubicación | Descripción | Editable por el usuario |
|---|---|---|---|
| `GITHUB_ENABLED` | settings.json, toolkit-manifest.json | Habilita el agente `github-sync`. En `true` (HANK-ADR-039): se publica solo la solución, vía export a un clon hermano. | Sí, si se deshabilita la integración. |
| `GITHUB_REPO` | settings.json, toolkit-manifest.json | Repositorio publicado en formato `owner/repo` (`LichiReinoso/AgroBot-Hank`, privado). No es un remote del toolkit: `github-sync` opera sobre el clon hermano `../AgroBot-Hank/` que alimenta `scripts/export_agrobot.py`. | Sí, al cambiar de repo publicado. |
| `GIT_DEFAULT_BRANCH` | settings.json, toolkit-manifest.json | Rama principal del repositorio (default: `main`). | Sí, si el repo usa otra rama base. |

## Variables de comportamiento del toolkit

Estas variables son leídas por scripts internos y agentes. Cambiarlas solo si se
reestructura el proyecto.

| Variable | Ubicación | Descripción |
|---|---|---|
| `BUILD_CMD` | toolkit-manifest.json | Comando de compilación/verificación estática (`python -m compileall src`). |
| `TEST_CMD` | toolkit-manifest.json | Comando de test (`.venv/bin/pytest -q`). |
| `HISTORY_DIR` | toolkit-manifest.json | Directorio donde `run-ticket.sh` guarda los JSON de history de ejecución. |
| `REGISTRY` | toolkit-manifest.json | Ruta al registro de tickets (`02-System/tickets.json`). |
| `TECH_DIRS` | toolkit-manifest.json | Directorio de tech-tickets (`02-System/tech-tickets`). |
| `STORY_DIRS` | toolkit-manifest.json | Directorio de user stories (`01-Stories`). |
| `DECISIONS_REGISTRY` | toolkit-manifest.json | Ruta al registro de ADR (`02-System/decisions.json`). |
| `COORDINATOR_AGENT_NAME` | toolkit-manifest.json | Nombre del agente coordinator (usado por `run-ticket.sh`). |
| `MAX_REVIEW_ITERATIONS` | toolkit-manifest.json | Máximo de iteraciones en el loop coordinator → coder → reviewer antes de declarar BLOCKED. |
