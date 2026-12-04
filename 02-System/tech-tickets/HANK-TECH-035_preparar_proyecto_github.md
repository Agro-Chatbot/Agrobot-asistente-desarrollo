---
domain: tech
type: tech-ticket
---

# HANK-TECH-035 — Subir la solución chatbot-agro a GitHub

## Objetivo

Publicar la solución del chatbot-agro en un repositorio de GitHub con historia distribuida:
habilitar git y `GITHUB_ENABLED`, revisar que no se filtren secretos ni datasets, y dejar el
repo clonable y ejecutable por un tercero siguiendo el README.

## Contexto

La "Entrega final" del TP Integrador de IA Agéntica requiere versionar y compartir el proyecto
por GitHub con historia distribuida. Hoy el proyecto opera en modo no-git (`GITHUB_ENABLED=false`).
Este ticket habilita ese flujo y realiza la publicación efectiva del repo (chatbot-agro).

Consideración de orden: `history/` (transcripciones de sesión) fue sacado del tracking en
HANK-TECH-007 y está en `.gitignore`, pero puede seguir presente en commits anteriores. HANK-TECH-029
reescribe la historia para purgarlo. **Decidir antes de publicar** si se corre HANK-TECH-029 primero
(repo limpio) o se publica la historia actual. Ver "Dependencias".

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- HANK-TECH-031 (encuadre de dominio/GitHub en CLAUDE.md) — `done`.
- HANK-TECH-029 (reescribir historia para eliminar `history/`) — **recomendado antes de publicar**
  si no se quiere versionar transcripciones previas. No se marca como bloqueo duro: es una
  decisión del usuario sobre el estado de la historia a publicar.

## Tareas

- [ ] Verificar que el README es ejecutable (setup + corrida) y que los artefactos relevantes
  (skills, reglas, agentes) están incluidos para replicabilidad.
- [ ] Revisar el `.gitignore`: sin secretos (`.env`), sin datasets reales (`data/*.csv`,
  `data/*.xlsx`), sin `history/` ni `output/`.
- [ ] Confirmar que no hay secretos ni datasets ya trackeados; si los hay, resolver (coordinar
  con HANK-TECH-029 si requiere reescribir historia).
- [ ] Decidir el estado de la historia a publicar (correr HANK-TECH-029 primero o no).
- [ ] Habilitar git y setear `GITHUB_ENABLED=true` + `GITHUB_REPO=<owner>/chatbot-agro` (ver
  `VARIABLES.md`).
- [ ] Crear el repositorio remoto en GitHub y publicar (push) con la historia elegida, vía el
  agente `github-sync`.

## Criterios de aceptación

- El repo `chatbot-agro` existe en GitHub y está publicado con historia.
- Un tercero puede clonarlo y levantar el proyecto siguiendo el README.
- No hay secretos (`.env`) ni datasets reales versionados en el repo publicado.

## Fuera de alcance

- Automatizar CI/CD.
- Merge/automerge de PRs o flujos de colaboración (este ticket solo publica la solución).

## Tickets relacionados

- Relacionado: HANK-TECH-031 (`done`), HANK-TECH-029 (reescritura de historia — coordinar el orden).
