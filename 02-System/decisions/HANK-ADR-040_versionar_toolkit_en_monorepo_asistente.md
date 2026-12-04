---
domain: tech
type: decision
---

# HANK-ADR-040 — Versionar el toolkit en el monorepo `~/Asistente`, con `GITHUB_ENABLED=false`

## Estado

`Aceptada`

(El estado vive en `02-System/decisions.json`; acá se refleja para lectura.)

## Fecha

2026-10-15

## Contexto

Tras HANK-ADR-039 este proyecto (el toolkit/agente que construyó la solución) quedó con un `.git`
propio sin remote: no viajaba entre Mac y Windows, así que desde Windows se perdían el backlog
(`02-System/tickets.json`, p.ej. HANK-TECH-168/180), las sesiones y las ADR. La solución publicada
(`AgroBot-Hank_solution`, repo `LichiReinoso/AgroBot-Hank`) es otro proyecto y sigue aparte.

El resto de los proyectos de `~/Asistente` se sincronizan vía el monorepo (COORD-ADR-028 del
coordinador, `.gitignore` en lista blanca).

## Opciones consideradas

### Opción A — Repo privado propio (`LichiReinoso/Chatbot-Hank_agro`)

- Pros: conserva los 105 commits del `.git` local.
- Contras: un repo más para clonar/sincronizar a mano; con `GITHUB_ENABLED=true` y remote,
  `run-ticket.sh` empezaría a empujar ramas `ticket/*`.

### Opción B — Sumarlo a la whitelist del monorepo y quitar su `.git` (elegida)

- Pros: viaja con el `pull`/`push` que ya hacen `SessionStart` y `/salir`, igual que el resto.
- Contras: se pierde el historial de commits (los archivos quedan; backup en
  `~/Asistente-backups/Chatbot-Hank_agro-git-20261015.tar.gz`). Obliga a `GITHUB_ENABLED=false`:
  con `true`, `run-ticket.sh` haría `checkout -B ticket/*` y `git add -A` sobre todo el monorepo.

## Decisión

Opción B: el proyecto se versiona dentro de `~/Asistente` y `GITHUB_ENABLED` pasa a `false` en
`.claude/settings.json` y `.claude/toolkit-manifest.json`. Criterio decisivo: un único mecanismo
de sincronización entre máquinas.

## Consecuencias

- Positivas: backlog, sesiones y ADR disponibles en ambas máquinas.
- `run-ticket.sh` deja de crear ramas/commits/push por ticket; el `CHANGELOG.md` sigue siendo el
  historial de cambios.
- La publicación de la solución no cambia: `scripts/export_agrobot.py` copia a
  `../AgroBot-Hank_solution` y el push de ese repo sigue siendo manual (HANK-ADR-039).
- `GITHUB_REPO` queda en `LichiReinoso/AgroBot-Hank` como referencia; sin efecto con la
  integración deshabilitada.

## Relacionadas

- Modifica HANK-ADR-039 en el punto "`GITHUB_ENABLED` sigue `true`"; el resto de HANK-ADR-039 sigue vigente.
- Sesión planificada S-126 (coordinador).
