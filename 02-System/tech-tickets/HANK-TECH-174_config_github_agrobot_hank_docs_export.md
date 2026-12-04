---
domain: tech
type: tech-ticket
discovered_from: 20260915-V25_github_agrobot_hank
---

# HANK-TECH-174 — Reapuntar la config GitHub a `AgroBot-Hank` y documentar el flujo de export

## Objetivo

Que la configuración y la documentación del toolkit reflejen la decisión de HANK-ADR-039: el repo
publicado es `LichiReinoso/AgroBot-Hank` (privado), alimentado por un export de lista blanca hacia
el clon hermano `../AgroBot-Hank/`; el repo del toolkit no tiene remote.

## Contexto

HANK-ADR-016 (ahora supersedida por HANK-ADR-039) dejó `GITHUB_REPO=LichiReinoso/chatbot-agro` en
`.claude/settings.json` y `.claude/toolkit-manifest.json`, y `CLAUDE.md` (sección "Restricciones y
decisiones específicas") afirma que `GITHUB_ENABLED` quedó habilitado "tras completarse HANK-TECH-035",
que en realidad fue cancelado. `VARIABLES.md` todavía dice que `GITHUB_ENABLED` "permanece en
`false` hasta completar HANK-TECH-035".

- **Origen:** sesión `20260915-V25_github_agrobot_hank`, HANK-ADR-039.
- **Esfuerzo estimado:** S.
- **`writes`:** `.claude/settings.json`, `.claude/toolkit-manifest.json`, `CLAUDE.md`,
  `VARIABLES.md`, `CHANGELOG.md`.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

Ninguna (corre en paralelo con HANK-TECH-175 y HANK-TECH-176; HANK-TECH-177 depende de este).

## Tareas

1. `GITHUB_REPO` → `LichiReinoso/AgroBot-Hank` en el bloque `env` de `.claude/settings.json`
   (línea ~10) y en la clave de primer nivel de `.claude/toolkit-manifest.json` (línea ~6; el
   manifest es un JSON plano, sin bloque `env`). Las tres variables GitHub deben quedar con el
   mismo valor en ambos archivos. `GITHUB_ENABLED` sigue `true`; `GIT_DEFAULT_BRANCH` sigue
   `main`. Editar con `Edit` (reemplazo de la cadena `LichiReinoso/chatbot-agro`), sin
   reserializar el JSON, para no alterar el orden/indentación que lee `run-ticket.sh`.
2. `CLAUDE.md`, sección "Restricciones y decisiones específicas": reemplazar el bullet sobre GitHub
   por uno que diga (a) lo que se publica es la solución, no el toolkit (HANK-ADR-039); (b) el repo es
   `LichiReinoso/AgroBot-Hank`, privado; (c) el flujo: `python3 scripts/export_agrobot.py` copia la
   lista blanca + overlay `export/AgroBot-Hank/` a `../AgroBot-Hank/`, y desde ese clon se hace
   `git add -A && git commit && git push` a mano; (d) el repo del toolkit **no tiene remote** a
   propósito (para que `run-ticket.sh` no empuje ramas `ticket/*`), por lo que el mensaje
   "GitHub: push falló." al cierre de cada ticket es esperado; (e) `GITHUB_REPO` nombra el repo
   publicado: el agente `github-sync` (PRs, issues, push) opera sobre el clon `../AgroBot-Hank/`,
   no sobre el toolkit. Mantener el bullet en 6-9 líneas, mismo tono que el resto de la sección;
   la referencia a HANK-TECH-035 se elimina (ticket cancelado).
3. `VARIABLES.md`, tabla "Variables de integración GitHub": corregir las descripciones de
   `GITHUB_ENABLED` y `GITHUB_REPO` (ya no dependen de HANK-TECH-035; `GITHUB_REPO` apunta al repo
   publicado por export, no a un remote del toolkit).
4. Entrada en `CHANGELOG.md`.

## Criterios de aceptación

- `python3 -c "import json; print(json.load(open('.claude/settings.json'))['env']['GITHUB_REPO'])"`
  y `python3 -c "import json; print(json.load(open('.claude/toolkit-manifest.json'))['GITHUB_REPO'])"`
  imprimen `LichiReinoso/AgroBot-Hank`.
- `grep -rn "chatbot-agro" .claude/settings.json .claude/toolkit-manifest.json CLAUDE.md VARIABLES.md`
  vacío.
- `grep -c "AgroBot-Hank" CLAUDE.md` ≥ 1, `grep -c "export_agrobot" CLAUDE.md` ≥ 1,
  `grep -c "HANK-ADR-039" CLAUDE.md` ≥ 1; `grep -c "tras completarse HANK-TECH-035" CLAUDE.md` = 0.
- `grep -c "HANK-TECH-035" VARIABLES.md` = 0; `grep -c "AgroBot-Hank" VARIABLES.md` ≥ 1.
- `bash -c 'source <(sed -n "/^read_setting()/,/^}/p" run-ticket.sh); SETTINGS=.claude/settings.json; read_setting GITHUB_REPO'`
  imprime `LichiReinoso/AgroBot-Hank` (el helper de `run-ticket.sh` sigue leyendo el JSON).
- `python3 -m json.tool .claude/settings.json >/dev/null && python3 -m json.tool .claude/toolkit-manifest.json >/dev/null`
  (ambos JSON válidos).

## Fuera de alcance

- Tocar `.claude/agents/github-sync.md`, `run-ticket.sh` o `run-parallel.sh`.
- Escribir el script de export (HANK-TECH-175), el overlay (HANK-TECH-176) o publicar (HANK-TECH-177).
- Agregar un remote al repo del toolkit.

## Reglas comunes

- Agregar la entrada de este ticket en `CHANGELOG.md` bajo `## [Sin publicar]` en una línea con el
  id del ticket, insertando con `Edit` (otros tickets escriben el archivo en paralelo).
- No modificar archivos fuera de la lista `writes` registrada en `02-System/tickets.json`.
- No invocar `claude`, `gh` ni la API de Anthropic.

## Tickets relacionados

- Relacionado: HANK-ADR-039 (supersede HANK-ADR-016), HANK-TECH-035 (cancelado), HANK-TECH-175, HANK-TECH-176.
- Bloquea: HANK-TECH-177.

## Precisiones de la revisión

Revisión del 2026-09-15 (fork headless de la sesión `20260915-V25_github_agrobot_hank`).

- Verificado: `.claude/settings.json` tiene las variables GitHub dentro de `env` (líneas 9-11);
  `.claude/toolkit-manifest.json` es un JSON **plano** (las mismas claves en primer nivel, líneas
  5-7). El criterio de aceptación original asumía `['env']` en ambos: corregido para el manifest.
- Verificado: `GITHUB_REPO` solo lo leen `run-ticket.sh` (línea 72, vía `read_setting`, y solo en
  la rama sin `gh`) y `.claude/agents/github-sync.md` (línea 31). Ningún script del toolkit
  reserializa esos JSON; se agregó la instrucción de editar por reemplazo de cadena y un criterio
  que ejercita `read_setting`.
- Verificado: la cadena `chatbot-agro` aparece únicamente en los dos JSON de config; `HANK-TECH-035`
  en `CLAUDE.md` solo en las líneas 54-55 y en `VARIABLES.md` solo en la fila 31. Los criterios
  `grep -c ... = 0` son alcanzables sin tocar otras secciones.
- Verificado: `VARIABLES.md` no lo regenera ningún script (`scripts/init.py` no lo escribe; solo lo
  citan las reglas), así que la edición manual persiste.
- Verificado: HANK-ADR-039 existe y está `Aceptada` en `decisions.json`; HANK-ADR-016 quedó `Supersedida por
  HANK-ADR-039`; HANK-TECH-035 está `cancelled` con nota. El mensaje "GitHub: push falló." existe textual en
  `run-ticket.sh:66`.
- Agregado el punto (e) a la tarea 2: `GITHUB_REPO` nombra el repo publicado y `github-sync`
  opera sobre `../AgroBot-Hank/`; sin esto, la fila de routing "Operaciones GitHub" de `CLAUDE.md`
  (línea 100) quedaría ambigua sobre qué repo se opera. No se toca `github-sync.md` (fuera de
  alcance): es solo documentación en `CLAUDE.md`.
- `writes` y `depends_on` en `tickets.json` no cambian.

