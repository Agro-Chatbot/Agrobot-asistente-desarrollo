---
domain: tech
type: tech-ticket
discovered_from: sanity-2026-09-03
---

# HANK-TECH-029 — Reescribir el historial de git para eliminar `history/`

## Objetivo

Purgar del historial de git el directorio `history/`, que contiene información sensible que
quedó en el commit inicial.

## Contexto

> **Fuera de scope MVP actual; relevante solo ante despliegue / repo remoto.**
> El MVP no usa git remoto. Solo relevante si se habilita push a un remoto
> (`GITHUB_ENABLED=true`); no debe leerse como trabajo inmediato.

`history/` contiene `session_id`, rutas absolutas del filesystem, costos en USD y comandos
internos. Pese a HANK-TECH-007 (que lo sacó del tracking y lo agregó al `.gitignore`), sigue
presente en el commit inicial del historial de git. Mientras el repo sea local no expone nada;
ante un push a remoto, esa información quedaría publicada.

Fix propuesto: `git filter-repo --path history/ --invert-paths`.

Descubierto por el sanity-auditor el 2026-09-03.

## Prioridad

`P3 — Mejora futura`

## Dependencias

- Ninguna (pero solo ejecutable con decisión previa de habilitar remoto).

## Tareas

- [ ] Confirmar la decisión de habilitar remoto antes de reescribir historia.
- [ ] Ejecutar `git filter-repo --path history/ --invert-paths` (o equivalente).
- [ ] Verificar que `history/` no aparezca en ningún commit del historial resultante.

## Criterios de aceptación

- `git log --all -- history/` no devuelve commits tras la reescritura.

## Fuera de alcance

- El `.gitignore` de `history/` (ya cubierto por HANK-TECH-007).
- Push/automerge a GitHub (lo maneja `github-sync` si se habilita).

## Tickets relacionados

- discovered_from: sanity-2026-09-03
- Complementa: HANK-TECH-007 (sacar `history/` del tracking, done), HANK-TECH-022 (`.gitignore` de artefactos).
