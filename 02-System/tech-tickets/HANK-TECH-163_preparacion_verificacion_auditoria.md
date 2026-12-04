---
domain: tech
type: tech-ticket
discovered_from: 20260914-V01_workflow_auditoria_y_chatbot_template
---

# HANK-TECH-163 — Preparar la corrida de verificación post-refinamiento (sin API)

## Objetivo

Dejar todo listo y falsable para la corrida de verificación de HANK-TECH-164: validar el pipeline sin
gastar API y escribir el documento de comparación con la línea de base y las hipótesis **antes** de
medir.

## Contexto

La línea de base es la corrida `20260914-185756` (HANK-TECH-132), registrada en
`docs/preguntas/auditoria/auditoria.json` y resumida en `AUDITORIA.md`: 68 auditorías con boleta,
**1 aprueba · 31 aprueba_con_reservas · 35 rechaza · 1 error**, **17 tool = esperada · 30 tool ≠
esperada**; `FALTANTES.md` con 106 filas. Este ticket **no invoca la API ni `claude`**.

- **Origen:** refinamiento de las capacidades faltantes de la auditoría `20260914-185756`
  (sesión `20260914-V01_workflow_auditoria_y_chatbot_template`, 2026-09-15).
- **Esfuerzo estimado:** S.
- **`writes`:** `docs/preguntas/auditoria/COMPARATIVA_20260915.md`, `CHANGELOG.md`.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- HANK-TECH-118, HANK-TECH-119, HANK-TECH-121, HANK-TECH-122, HANK-TECH-123, HANK-TECH-148, HANK-TECH-149, HANK-TECH-150, HANK-TECH-151,
  HANK-TECH-153, HANK-TECH-155, HANK-TECH-162 — **funcionales** (todo el refinamiento debe estar implementado).

## Tareas

1. Verificar el árbol: `.venv/bin/pytest -q` y `python -m compileall src` en 0.
2. `./run-auditoria.sh --dry-run --todo` → confirmar que lista 68 ids del golden set.
3. `.venv/bin/python scripts/run_modelo.py --dry-run --todas --corrida dryrun-verif` → 68 fragmentos
   sintéticos; borrar después `docs/preguntas/modelo/_fragmentos/dryrun-verif/` (no commitear).
4. Escribir `docs/preguntas/auditoria/COMPARATIVA_20260915.md` con:
   - la **línea de base leída de `auditoria.json`** (no copiada a mano): conteo por veredicto,
     `tool = esperada` vs `≠`, y el top-10 de claves de `FALTANTES.md` con su `n`;
   - una tabla comparativa **vacía** (línea de base | corrida nueva | delta) lista para completar;
   - las **hipótesis falsables** de abajo;
   - el comando exacto que debe correr Main (las tres etapas de HANK-TECH-164).
5. Hipótesis a registrar antes de medir:
   - `fecha-referencia-dataset` (24) → ≤ 5;
   - `filtro-compuesto-campo-lote` (16) → 0;
   - `ranking-top-n` (10) → 0;
   - `multiples-tool-calls` (11) → ≤ 3;
   - `columna-lluvia` (19) → **se transforma**: esas preguntas pasan a `status no_tool` con la
     ausencia declarada (HANK-ADR-033), no a `aprueba`;
   - `tool ≠ esperada` 30 → ≤ 20; `rechaza` 35 → ≤ 20;
   - **contra-hipótesis explícita:** `tool_choice=auto` (HANK-ADR-037) puede hacer caer `tool = esperada`
     en preguntas graficables. Si aparece `no_tool` en preguntas que **no** son de clima ni de
     placeholders, es una regresión y abre ticket.
6. Entrada en `CHANGELOG.md`.

## Criterios de aceptación

- `./run-auditoria.sh --dry-run --todo 2>&1 | grep -c "^  M0"` = 68.
- `grep -c "20260914-185756" docs/preguntas/auditoria/COMPARATIVA_20260915.md` ≥ 1 y el documento
  contiene las siete hipótesis más la contra-hipótesis.
- `test ! -d docs/preguntas/modelo/_fragmentos/dryrun-verif` (se borró el dry-run).
- `.venv/bin/pytest -q` verde; entrada en `CHANGELOG.md` con `HANK-TECH-163`.

## Fuera de alcance

- Correr las etapas reales (HANK-TECH-164) ni `--capturar`.
- Modificar el golden set o el agente auditor (HANK-TECH-158).

## Tickets relacionados

- Bloquea: HANK-TECH-164.
- Relacionado: HANK-TECH-132 (línea de base), HANK-ADR-033, HANK-ADR-037.

## Reglas comunes

- Agregar la entrada de este ticket en `CHANGELOG.md` bajo `## [Sin publicar]` (categoría que
  corresponda), en una línea, con el id del ticket. Otros tickets corren en paralelo y también
  escriben `CHANGELOG.md`: editar con `Edit` insertando la línea, sin reescribir el archivo entero.
- No modificar archivos fuera de la lista `writes` registrada para este ticket en
  `02-System/tickets.json`.
- `TEST_CMD=.venv/bin/pytest -q`; `BUILD_CMD=python -m compileall src`. Ambos deben salir 0 al
  terminar.
- **No invocar `claude` ni la API de Anthropic durante la implementación**: los tests corren sin
  red. La verificación contra las preguntas `M0xx` del golden set se concentra en HANK-TECH-164.

