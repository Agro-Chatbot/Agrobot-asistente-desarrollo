---
domain: tech
type: tech-ticket
---

# HANK-TECH-041 — Corregir referencias rotas/estancadas en CLAUDE.md

## Objetivo

Arreglar las referencias de `CLAUDE.md` que apuntan a rutas inexistentes y rompen flujos
documentados (recuperación de sesión y hook de cierre).

## Contexto

Auditoría de consistencia de `CLAUDE.md` contra el repo real (el proyecto se movió a
`04-Proyectos/` y los hooks se corrigieron en `settings.json`). Dos referencias quedaron
desactualizadas y son de severidad alta porque un usuario que copie los snippets falla.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- Ninguna.

## Tareas

- [ ] Sección "Recuperación" (~L356): corregir `cd "/Users/lreinoso/Asistente/2026Q3_Chatbot"` →
  `cd "/Users/lreinoso/Asistente/04-Proyectos/2026Q3_Chatbot"`.
- [ ] Sección "Automatización" (~L369): corregir la ruta del hook de cierre
  `~/.claude/hooks/close_session.py` → `.claude/hooks/close_session.py` (ruta de proyecto, tal
  como la invoca `settings.json` vía `$CLAUDE_PROJECT_DIR`).
- [ ] En ese mismo punto, mencionar el segundo hook Stop del proyecto: `.claude/hooks/extract_usage.py`.

## Criterios de aceptación

- `grep -n "Asistente/2026Q3_Chatbot" CLAUDE.md` (sin `04-Proyectos`) no devuelve resultados.
- La referencia al hook de cierre apunta a `.claude/hooks/close_session.py` y se menciona
  `extract_usage.py`.
- No se tocan el routing ni otras secciones no relacionadas.

## Fuera de alcance

- Cambios de consistencia cosméticos/menores (van en HANK-TECH-042).

## Tickets relacionados

- Relacionado: HANK-TECH-042 (consistencia menor de CLAUDE.md).
