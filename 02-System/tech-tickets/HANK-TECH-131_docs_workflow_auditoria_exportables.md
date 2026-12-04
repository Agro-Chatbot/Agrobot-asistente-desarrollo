---
domain: tech
type: tech-ticket
discovered_from: 20260914-V01_workflow_auditoria_y_chatbot_template
---

# HANK-TECH-131 — Documentación del workflow de auditoría e inventario de exportables (README + CLAUDE.md)

## Objetivo

Dejar el workflow explicado en un solo lugar (comandos, ciclo de curación, cómo agregar preguntas,
cómo leer `FALTANTES.md`) y un inventario explícito de qué archivos son genéricos, cuáles tienen
bloque de dominio y cuáles son datos del proyecto — insumo directo de HANK-TECH-141 (`evaluacion/` del
`chatbot_template`).

## Contexto

HANK-ADR-023, HANK-ADR-024, HANK-ADR-025, HANK-ADR-030 (frontera genérico/dominio para exportar). Todos los tickets
HANK-TECH-124..130 traen una sección "Clasificación de archivos": consolidarla acá y verificarla contra los
archivos reales con `grep`.

- **Origen:** sesión `20260914-V01_workflow_auditoria_y_chatbot_template` (plan aprobado 2026-09-14).
- **Esfuerzo estimado:** S.
- **`writes`:** `docs/preguntas/auditoria/README.md`, `CLAUDE.md`, `CHANGELOG.md`.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- HANK-TECH-129 — **funcional** (documenta la skill).
- HANK-TECH-130 — **funcional** (documenta `--capturar`; transitivamente HANK-TECH-124..128).

## Tareas

1. `docs/preguntas/auditoria/README.md`: diagrama de flujo en texto
   (`preguntas_modelo.py build/agregar` → `run-auditoria.sh --correr` → `--auditar` → `--reporte` →
   `--capturar`), tabla de artefactos (fuente de verdad vs derivado), ciclo de curación de
   `respuesta_esperada` (`sin_curar → migrada → propuesta → curada`; una persona confirma `propuesta`
   editando el JSON o vía `mostrar`), relación con el jurado (HANK-ADR-025) y con `validacion.json`
   (HANK-ADR-023), costo aproximado por corrida (referencia: HANK-TECH-085 ≈ USD 9.66 por 48×3 votos).
2. Sección `## Exportables (chatbot_template)`: tabla `archivo | clasificación (GENÉRICO / GENÉRICO
   con bloque de dominio / DOMINIO) | marcador en el archivo | notas`, cubriendo
   `scripts/preguntas_modelo.py`, `scripts/auditoria_preguntas.py`, `scripts/run_modelo.py`,
   `run-auditoria.sh`, `.claude/agents/auditor-respuestas.md`,
   `.claude/skills/generar-preguntas-modelo/SKILL.md`, los 5 tests, `docs/preguntas/modelo/*`,
   `docs/preguntas/auditoria/*`, `history/auditoria/`. Verificar cada fila "bloque de dominio" con
   `grep -q "DOMINIO\|reemplazar por proyecto" <archivo>`.
3. `CLAUDE.md`: agregar con `Edit` (sin reescribir el archivo) una fila en la tabla de routing
   (`| Auditoría de completitud de respuestas | Main → Auditor de Respuestas | "auditá las respuestas",
   ./run-auditoria.sh |`, mismo estilo de nombre que `Main → Evaluador de Dominio`; el slug
   `auditor-respuestas` va en el párrafo de la subsección) y una subsección `### Auditoría de completitud (Main → Auditor de
   respuestas)` junto a la del evaluador de dominio, apuntando al README.
4. Entrada en `CHANGELOG.md`.

## Criterios de aceptación

- `grep -c "GENÉRICO" docs/preguntas/auditoria/README.md` ≥ 10.
- `for f in scripts/preguntas_modelo.py scripts/run_modelo.py .claude/agents/auditor-respuestas.md .claude/skills/generar-preguntas-modelo/SKILL.md; do grep -q "DOMINIO\|reemplazar por proyecto" "$f" && echo "ok $f"; done` imprime 4 `ok`.
- `grep -c "auditor-respuestas" CLAUDE.md` ≥ 2; `grep -c "run-auditoria.sh" CLAUDE.md` ≥ 1.
- `.venv/bin/pytest -q` verde; entrada en `CHANGELOG.md` con `HANK-TECH-131`.

## Fuera de alcance

- Copiar nada al template (HANK-TECH-141); cerrar/renombrar tickets.

## Clasificación de archivos

- `docs/preguntas/auditoria/README.md` — GENÉRICO con bloque de dominio (costos, categorías).
- `CLAUDE.md` — DOMINIO.

## Tickets relacionados

- Depende de: HANK-TECH-129, HANK-TECH-130. Bloquea: HANK-TECH-132, HANK-TECH-141.
- Relacionado: HANK-ADR-030.

## Precisiones de la revisión (2026-09-14)

Estas precisiones tienen precedencia sobre el texto anterior del ticket.

- "Los 5 tests" son: `tests/test_preguntas_modelo.py`, `tests/test_auditor_respuestas_agente.py`,
  `tests/test_auditoria_preguntas.py`, `tests/test_run_modelo.py`, `tests/test_run_auditoria.py`.

## Reglas comunes

- Agregar la entrada de este ticket en `CHANGELOG.md` bajo `## [Sin publicar]` (categoría que
  corresponda), en una línea, con el id del ticket. Otros tickets corren en paralelo y también
  escriben `CHANGELOG.md`: editar con `Edit` insertando la línea, sin reescribir el archivo entero.
- No modificar archivos fuera de la lista `writes` registrada para este ticket en
  `02-System/tickets.json`.
- `TEST_CMD=.venv/bin/pytest -q`; `BUILD_CMD=python -m compileall src`. Ambos deben salir 0 al
  terminar.
- No invocar `claude` ni la API de Anthropic durante la implementación salvo que el ticket lo pida
  explícitamente (los tests deben correr sin red).

## Frontera genérico / dominio

Este workflow se exporta al `chatbot_template` (HANK-ADR-030). Cada archivo escrito se clasifica en el
ticket como:

- `GENÉRICO`: copiable tal cual a otro proyecto de chatbot.
- `GENÉRICO con bloque de dominio`: el conocimiento del proyecto vive en una sección delimitada por
  comentarios `# --- DOMINIO: <qué> ---` / `# --- FIN DOMINIO ---` (código) o bajo un heading que
  termina en `(reemplazar por proyecto)` (Markdown).
- `DOMINIO`: datos del proyecto, no se copia.

