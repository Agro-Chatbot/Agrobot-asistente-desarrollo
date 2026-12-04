---
domain: tech
type: decision
---

# HANK-ADR-016 — Publicar el repo en GitHub habilitando `GITHUB_ENABLED` con la historia actual

## Estado

`Supersedida por HANK-ADR-039`

(El estado vive en `02-System/decisions.json`; acá se refleja para lectura.)

## Fecha

2026-09-10

## Contexto

HANK-TECH-035 requiere publicar la solución chatbot-agro en un repositorio de GitHub con historia
distribuida, como parte de la entrega final del TP Integrador de IA Agéntica. El proyecto
operaba en modo no-git (`GITHUB_ENABLED=false`, `GITHUB_REPO=""`).

El propio ticket planteaba una decisión de orden: `history/` (transcripciones de sesión) fue
sacado del tracking en HANK-TECH-007 y está en `.gitignore`, pero HANK-TECH-029 existe para reescribir la
historia por si `history/` hubiera quedado en algún commit previo. Antes de publicar había que
confirmar si hacía falta correr HANK-TECH-029 primero (purgar historia) o si se podía publicar la
historia actual tal cual.

Se verificó con `git log --all -- history/` que el árbol de commits actual no contiene `history/`
en ningún commit — el `.gitignore` lo excluyó desde antes de que se generara contenido versionado
en esa carpeta. Tampoco hay `.env` ni datasets reales (`.csv`/`.xlsx`) trackeados; el único CSV
versionado es `data/sample.csv`, la excepción intencional.

## Opciones consideradas

### Opción A — Publicar ahora con la historia actual, sin reescribirla

- Pros: no hay nada que purgar (confirmado por `git log --all -- history/` vacío); evita el riesgo
  y la complejidad de una reescritura de historia (`git filter-repo`/`filter-branch`) sobre un
  repo que se va a compartir; HANK-TECH-029 queda sin trabajo real que hacer para este objetivo.
- Contras: ninguno relevante, dado que la condición que motivaba HANK-TECH-029 (purgar `history/` de
  commits pasados) no se da en este árbol.

### Opción B — Correr HANK-TECH-029 primero (reescribir historia) y publicar después

- Pros: hubiera sido la opción correcta si `history/` hubiese aparecido en algún commit anterior.
- Contras: reescribir historia es una operación destructiva e innecesaria cuando no hay nada que
  purgar; añade riesgo (reescritura de SHAs, necesidad de force-push) sin beneficio.

## Decisión

Se elige **Opción A**: habilitar `GITHUB_ENABLED=true` y `GITHUB_REPO=LichiReinoso/chatbot-agro`
en `.claude/settings.json` y `.claude/toolkit-manifest.json`, y publicar el repo con la historia
de commits actual sin reescribirla. El criterio decisivo es la verificación directa de que
`history/` no existe en ningún commit del historial (`git log --all -- history/` vacío), lo que
elimina la única razón documentada para ejecutar HANK-TECH-029 antes de publicar.

## Consecuencias

- Positivas: publicación más simple y sin riesgo de reescritura de historia; HANK-TECH-029 queda sin
  bloqueo real sobre HANK-TECH-035.
- Deuda / costo asumido: ninguna nueva; se mantiene el `.gitignore` reforzado (`data/*.xlsx`
  sumado a `data/*.csv`) como resguardo para que futuros `git add` no filtren datasets reales.
- Habilita: la publicación efectiva del repo `chatbot-agro` vía el agente `github-sync`, paso
  posterior de HANK-TECH-035.

## Relacionadas

- HANK-TECH-035 (origen de esta decisión), HANK-TECH-029 (reescritura de historia — se determina que no es
  necesaria para este objetivo), HANK-TECH-031 (encuadre de dominio/GitHub en `CLAUDE.md`).
