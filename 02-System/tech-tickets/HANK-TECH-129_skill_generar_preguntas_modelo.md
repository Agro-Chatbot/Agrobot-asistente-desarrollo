---
domain: tech
type: tech-ticket
discovered_from: 20260914-V01_workflow_auditoria_y_chatbot_template
---

# HANK-TECH-129 — Skill `generar-preguntas-modelo`: de preguntas del usuario a entradas del golden set

## Objetivo

Primera skill de proyecto (`.claude/skills/`) que, a partir de una o más preguntas específicas que da
el usuario, genera preguntas modelo (variantes por categoría) y las agrega al golden set con dedup,
sin editar el JSON a mano.

## Contexto

HANK-ADR-024 (formato del golden set y `agregar`), HANK-ADR-019 (variantes literal/normalizada). Formato
estándar de skill de Claude Code: `.claude/skills/<nombre>/SKILL.md` con frontmatter `name`,
`description` + clasificación `domain: skills`, `type: skill` (`.claude/rules/frontmatter-rule.md`).

Reglas de variantes tomadas de HANK-ADR-019 y `docs/preguntas/01-preguntas/01-preguntas_normalizadas.md`:
`literal` (texto del usuario tal cual), `normalizada` (campos ficticios → reales de
`data/tapalqueii.csv`; fechas relativas resueltas contra la fecha de referencia del dataset
`2026-08-21`), `simplificada` (una sola dimensión, respondible con una tool). Catálogo de categorías:
`python3 scripts/preguntas_modelo.py listar --categorias`. Persistencia **exclusivamente** vía
`python3 scripts/preguntas_modelo.py agregar` con JSON por stdin (leer su `--help` antes).

- **Origen:** sesión `20260914-V01_workflow_auditoria_y_chatbot_template` (plan aprobado 2026-09-14).
- **Esfuerzo estimado:** S.
- **`writes`:** `.claude/skills/generar-preguntas-modelo/SKILL.md`, `CHANGELOG.md`.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- HANK-TECH-124 — **funcional** (subcomandos `agregar`, `listar --categorias`, `render`).

## Tareas

1. Escribir `.claude/skills/generar-preguntas-modelo/SKILL.md` con: cuándo usarla (activadores:
   "agregá estas preguntas al golden set", "generá preguntas modelo a partir de…"); pasos:
   (1) leer categorías existentes; (2) por cada pregunta del usuario producir 2-4 variantes con
   `categoria`, `variante`, un `grupo` común `G###` sugerido (siguiente libre según `listar`),
   hipótesis `tool_esperada` según el dict `TOOLS` de `src/chatbot/charts.py` (o `null` con motivo),
   borrador de `respuesta_esperada` (rúbrica) y `estado_curacion: propuesta`; (3) mostrar el JSON al
   usuario y pedir confirmación; (4) `agregar`; (5) `render`; (6) reportar `N nuevas, K duplicadas`
   y sugerir `./run-auditoria.sh --todo --pregunta <ids>`.
2. Sección `## Reglas de variantes (dominio — reemplazar por proyecto)` con las reglas de arriba.
3. Verificación sin API: ejecutar los pasos 4-5 sobre una copia (`--registro /tmp/pm.json`) con un
   JSON de prueba de 2 variantes y comprobar `2 nuevas`; no tocar el golden set real.
4. Entrada en `CHANGELOG.md`.

## Criterios de aceptación

- `head -8 .claude/skills/generar-preguntas-modelo/SKILL.md` muestra `name:`, `description:`, `domain: skills`, `type: skill`.
- `grep -c "preguntas_modelo.py agregar" .claude/skills/generar-preguntas-modelo/SKILL.md` ≥ 1.
- `grep -c "reemplazar por proyecto" .claude/skills/generar-preguntas-modelo/SKILL.md` ≥ 1.
- `python3 -c "t=open('.claude/skills/generar-preguntas-modelo/SKILL.md').read();assert t.startswith('---');print('ok')"`.
- `.venv/bin/pytest -q` sigue verde; entrada en `CHANGELOG.md` con `HANK-TECH-129`.

## Fuera de alcance

- El agente auditor; `.claude/commands/`; curación humana; correr preguntas.

## Clasificación de archivos

- `.claude/skills/generar-preguntas-modelo/SKILL.md` — GENÉRICO con bloque de dominio (sección de
  reglas de variantes).

## Tickets relacionados

- Depende de: HANK-TECH-124.
- Relacionado: HANK-ADR-019, HANK-ADR-024, HANK-TECH-055.

## Precisiones de la revisión (2026-09-14)

Estas precisiones tienen precedencia sobre el texto anterior del ticket.

- `description` del frontmatter en una sola línea (el criterio usa `head -8`).
- Siguiente `G###` libre: `python3 scripts/preguntas_modelo.py listar --variante generada | cut -f2 | sort | tail -1`
  (si no hay generadas, `G001`).
- Si `listar --categorias` no existiera, usar `python3 -c` sobre el JSON.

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

