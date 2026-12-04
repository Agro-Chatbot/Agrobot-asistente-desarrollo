# Agrobot-asistente-desarrollo

Proceso de construcción de **AgroBot-Hank**, un chatbot de análisis forrajero/ganadero
(Trabajo Práctico Integrador de IA Agéntica, Maestría en Explotación de Datos, UBA).

Este repo **no contiene la solución** (código, tests ni datos). Contiene el sistema de agentes y
el registro del trabajo con el que se construyó: cómo se planificó, qué se decidió y por qué, y
cómo se ejecutó cada ticket con un loop de agentes coder ↔ reviewer sobre Claude Code.

## Cómo leerlo

| Ruta | Qué muestra |
|---|---|
| `CLAUDE.md` | Objetivo, entidades, stack, restricciones y overrides del proyecto |
| `.claude/agents/` | Agentes: planner, coordinator, coder, code-reviewer, architect, evaluador-dominio, auditor-respuestas, etc. |
| `.claude/rules/` | Reglas de conducta: routing de agentes, backlog, changelog, ADR, sesiones, ejecución por olas |
| `.claude/hooks/`, `.claude/settings.json` | Hooks de cierre de sesión y extracción de consumo |
| `02-System/tech-tickets/` + `tickets.json` | Backlog técnico (`HANK-TECH-NNN`) y su estado |
| `02-System/decisions/` + `decisions.json` | Decisiones de arquitectura (`HANK-ADR-NNN`) |
| `02-System/plans/` | Planes del agente planner |
| `docs/sessions/` + `sessions.md` | Bitácora de cada conversación de trabajo |
| `docs/preguntas/` | Preguntas modelo, jurado de agentes y auditoría contra golden set |
| `docs/` (resto) | Arquitectura, flujo de producto, presentaciones |
| `run-*.sh`, `scripts/` | Loop de tickets, ejecución en paralelo, jurado, auditoría, sanity check |
| `CHANGELOG.md` | Historia de cambios |

## Qué se excluyó

`src/`, `app.py`, `tests/`, `data/`, `knowledge/`, el EDA del dataset (`docs/eda/`), configuración de empaquetado y artefactos de
ejecución (MLflow, historial de corridas). Las referencias a esos archivos dentro de tickets, ADR
y docs quedan como registro histórico.
