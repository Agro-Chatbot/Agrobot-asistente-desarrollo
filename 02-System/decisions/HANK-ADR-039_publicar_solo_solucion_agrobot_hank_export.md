---
domain: tech
type: decision
---

# HANK-ADR-039 — Publicar solo la solución como `AgroBot-Hank` vía export a un clon hermano

## Estado

`Aceptada`

(El estado vive en `02-System/decisions.json`; acá se refleja para lectura.)

## Fecha

2026-09-15

## Contexto

HANK-ADR-016 decidió publicar **todo** el repo `2026Q3_Chatbot` en GitHub como
`LichiReinoso/chatbot-agro`, con su historia de commits. Nunca se ejecutó (HANK-TECH-035 quedó
`blocked`; el repo sigue sin remote) y, entre tanto, el repo creció como un toolkit de desarrollo
agéntico: `.claude/` (14 agentes, hooks, reglas), `02-System/` (173 tickets, 38 ADR), `scripts/`
del workflow de auditoría, `run-*.sh`, `monitoring/`, `docs/sessions/` (250+ archivos), etc. La
solución evaluable del TP —el chatbot forrajero— es una fracción: `src/chatbot/`, `app.py`,
`tests/` de producto, `pyproject.toml` y las docs de producto/académicas.

El usuario decidió que lo que se comparte es **la solución particular**, con el nombre
`AgroBot-Hank`, en un repo **privado**. Dos fuerzas: (a) el repo publicado tiene que ser clonable y
ejecutable por un tercero sin el toolkit; (b) el toolkit sigue evolucionando y `run-ticket.sh`
hace `git add -A` + `git push -u origin ticket/…` en cada ticket cuando `GITHUB_ENABLED=true` — si
el toolkit recibiera un remote, empujaría sus ramas al repo publicado.

Además, la verificación en la que se apoyó HANK-ADR-016 ("`history/` no existe en ningún commit") es
falsa: `02d6f46` contiene dos archivos triviales de `history/`. Con historia nueva el punto
desaparece.

## Opciones consideradas

### Opción A — Script de export por lista blanca a un clon hermano, push manual (elegida)

`scripts/export_agrobot.py` copia una lista blanca de paths (más un overlay
`export/AgroBot-Hank/` con README, `.gitignore`, LICENSE y dataset sintético) a
`../AgroBot-Hank/`, clon local de `LichiReinoso/AgroBot-Hank`. Desde ahí se commitea y pushea a
mano. Historia limpia desde cero; el toolkit no recibe remote.

- Pros: separación total toolkit/solución; re-export idempotente y a demanda; sin reescritura de
  historia ni herramientas extra; mismo patrón `../` ya usado para `chatbot_template` (HANK-ADR-029);
  el README publicado se escribe para el lector externo, sin heredar el del toolkit.
- Contras: la historia del repo publicado no refleja la evolución real del código; hay que
  acordarse de re-exportar; dos árboles que mantener alineados (mitigado por `--dry-run`).

### Opción B — `git subtree split` / `filter-branch` conservando historia

- Pros: historia fiel de los paths del chatbot.
- Contras: `subtree split` opera sobre **un** prefijo y la solución está repartida entre la raíz
  (`app.py`, `pyproject.toml`), `src/`, `tests/` y `docs/`; `filter-repo` no está instalado y
  `filter-branch` es frágil; los mensajes de commit hablan de tickets del toolkit; los paths
  quedan rígidos para siempre.

### Opción C — Publicar todo el repo (HANK-ADR-016 tal cual)

- Pros: cero trabajo de separación.
- Contras: expone 1 MB de sesiones y todo el toolkit como "solución"; el evaluador no encuentra
  el chatbot; el nombre `chatbot-agro` ya no aplica; el flujo `run-ticket.sh` pushearía ramas
  `ticket/*` al repo público.

### Opción D — Publicar el `chatbot_template` hermano

- Contras: es un template genérico con plugin `Domain`, no el AgroBot forrajero entregable; su
  core es un fork desacoplado sin las capacidades HANK-TECH-118..162.

## Decisión

Opción A. El criterio decisivo es que el repo publicado debe contener exactamente la solución
evaluable y nada más, y que el toolkit debe seguir operando sin remote. Supersede a HANK-ADR-016.

Detalles fijados:

- Repo: `LichiReinoso/AgroBot-Hank`, privado. `GITHUB_REPO` pasa a ese valor en
  `.claude/settings.json` y `.claude/toolkit-manifest.json`; `GITHUB_ENABLED` sigue `true` (el
  flujo `ticket/*` → `origin` del toolkit falla sin ruido por falta de remote, como hoy).
- Clon local: `~/Asistente/04-Proyectos/AgroBot-Hank/` (hermano, prefijo `../`).
- Contenido exportado: código (`src/chatbot/`, `app.py`, `.streamlit/`, `pyproject.toml`,
  `requirements.txt`, `.env.example`), tests de producto, docs técnicas del producto, contexto
  académico (`docs/presentaciones/`, `docs/00-primeras_aproximaciones.md`), golden set y preguntas
  ejemplo, y las ADR de producto como `docs/decisiones/`. Nunca: `.env`, `data/*.csv` reales,
  `history/`, `.claude/`, `02-System/`, sesiones.
- El overlay aporta un `data/sample.csv` sintético con el esquema real (generado con
  `../chatbot_template/scripts/make_sample_data.py`, HANK-ADR-031) para que el repo corra sin el
  dataset confidencial.

## Consecuencias

- Positivas: entregable limpio y clonable; toolkit intacto; re-export reproducible y testeable.
- Deuda / costo asumido: sincronización manual (export + commit + push) tras cada cambio del
  producto; la lista blanca hay que mantenerla cuando aparezcan módulos nuevos.
- Habilita: HANK-TECH-174..177. Cancela HANK-TECH-035 (su alcance —publicar todo— ya no aplica).

## Relacionadas

- Supersede: HANK-ADR-016.
- Relacionada con: HANK-ADR-029 (patrón `../` para escribir fuera del repo), HANK-ADR-031 (dataset
  sintético), HANK-TECH-035 (cancelado), HANK-TECH-174, HANK-TECH-175, HANK-TECH-176, HANK-TECH-177.
- Sesión: `docs/sessions/20260915-V25_github_agrobot_hank.md`.
