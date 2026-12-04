---
domain: tech
type: tech-ticket
discovered_from: HANK-TECH-177
---

# HANK-TECH-179 — Sanitizar HANK-ADR-021/HANK-ADR-022: quitar ruta absoluta local y referencias colgantes a "Sue"

## Objetivo

Que `HANK-ADR-021_superficie_visual_streamlit.md` y `HANK-ADR-022_adopcion_estilo_minimalista_ui.md`
—publicadas en `LichiReinoso/AgroBot-Hank` como parte de las 18 ADR de producto whitelisteadas—
no expongan una ruta absoluta del filesystem local del usuario ni referencias a archivos/tickets
de un proyecto interno ajeno ("Sue") que no existen en el repo publicado.

## Contexto

Hallazgo del `code-reviewer` durante HANK-TECH-177 (publicación de AgroBot-Hank), fuera de su scope
porque ese ticket prohíbe tocar archivos del toolkit fuera de `CHANGELOG.md`. El contenido es
preexistente a HANK-TECH-177 (no fue creado por ese ticket); HANK-TECH-177 solo lo hizo visible al
publicarlo.

`02-System/decisions/HANK-ADR-021_superficie_visual_streamlit.md` y
`02-System/decisions/HANK-ADR-022_adopcion_estilo_minimalista_ui.md` están en el `MANIFEST` de
`scripts/export_agrobot.py` (HANK-TECH-175) y se publican tal cual en
`docs/decisiones/HANK-ADR-021_...md` / `HANK-ADR-022_...md` del repo `LichiReinoso/AgroBot-Hank`.
Contienen:

- una ruta absoluta del filesystem local del usuario:
  `/Users/lreinoso/Asistente/04-Proyectos/gen_web-Sue_template/knowledge/`
  (HANK-ADR-021, línea ~24) — expone el username del sistema operativo y el layout de carpetas
  personales del autor;
- referencias a archivos/tickets de un proyecto interno totalmente ajeno ("Sue"):
  `docs/diseno/consolidado.md`, `HANK-TECH-097..HANK-TECH-107`, `HANK-ADR-003/004/005 de Sue`
  (HANK-ADR-021 líneas ~31, ~93, ~98-99; HANK-ADR-022 líneas ~22-23, ~37, ~79, ~88-90) — ninguno de esos
  artefactos existe en el repo publicado, así que quedan como referencias colgantes para un
  lector externo.

Este repo es el entregable académico evaluado (TP Integrador IA Agéntica, Maestría en
Explotación de Datos, UBA). Aunque es privado, filtra información de entorno personal y mezcla
contenido de un proyecto no relacionado.

- **Origen:** revisión de HANK-TECH-177, sesión `20260915-V25_github_agrobot_hank`.
- **`writes`:** `02-System/decisions/HANK-ADR-021_superficie_visual_streamlit.md`,
  `02-System/decisions/HANK-ADR-022_adopcion_estilo_minimalista_ui.md` (en el toolkit) y, al
  re-exportar, `docs/decisiones/HANK-ADR-021_...md` / `HANK-ADR-022_...md` en `../AgroBot-Hank_solution/` (fuera
  del repo).

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

Ninguna (HANK-TECH-174/175/176/177 ya están `done`).

## Tareas

1. En ambas ADR, reemplazar la ruta absoluta
   `/Users/lreinoso/Asistente/04-Proyectos/gen_web-Sue_template/knowledge/` por una
   referencia neutra que preserve el sentido de la decisión sin exponer el filesystem local
   (p. ej. describir la fuente como "un catálogo interno de estilos visuales" sin la ruta, o
   una ruta relativa/genérica si aporta valor).
2. Resolver las referencias colgantes a "Sue" (`docs/diseno/consolidado.md`, `HANK-TECH-097..107`,
   `HANK-ADR-003/004/005 de Sue`) de una de estas formas, según el caso:
   - si la referencia es prescindible para entender la decisión, quitarla;
   - si aporta contexto necesario, reescribirla sin nombrar tickets/archivos externos
     inexistentes en el repo publicado (p. ej. "una comparación previa contra un catálogo de
     estilos visuales" en vez de citar `HANK-TECH-097..107`).
   No renombrar ni falsificar el origen real de la decisión — solo evitar la referencia
   colgante.
3. Revisar que ninguna de las dos ADR quede con afirmaciones no verificables por el nuevo
   texto (coherencia interna tras el reemplazo).
4. Propagar el fix al repo ya publicado:
   `.venv/bin/python scripts/export_agrobot.py --dest ../AgroBot-Hank_solution`, revisar el diff
   generado (debe tocar solo `docs/decisiones/HANK-ADR-021_...md` y `HANK-ADR-022_...md`), y hacer
   commit/push en `../AgroBot-Hank_solution/` (fuera del toolkit; puede delegarse a `github-sync` si
   `GITHUB_ENABLED=true`).
5. Actualizar `CHANGELOG.md` del toolkit con la corrección.

## Criterios de aceptación

- Ni HANK-ADR-021 ni HANK-ADR-022 contienen rutas absolutas del filesystem local del usuario.
- Ni HANK-ADR-021 ni HANK-ADR-022 referencian archivos o tickets de "Sue" que no existen en el repo
  publicado.
- Ambas ADR siguen siendo legibles y coherentes tras el reemplazo (no quedan huecos de
  contexto ni afirmaciones que dependan de la referencia quitada).
- El repo publicado `LichiReinoso/AgroBot-Hank` refleja el fix (ADR actualizadas en `main`).

## Fuera de alcance

- Reabrir o cambiar la decisión de fondo de HANK-ADR-021/HANK-ADR-022 (elección de estilo visual):
  solo se sanea la redacción, no la decisión.
- Cualquier otra ADR del MANIFEST no mencionada en este ticket.
- El link roto del README de export (ver HANK-TECH-178).

## Tickets relacionados

- `discovered_from`: HANK-TECH-177.
- Relacionado: HANK-TECH-175 (script de export, `MANIFEST`), HANK-TECH-178 (fix del link roto en el
  README de export del mismo repo publicado).
