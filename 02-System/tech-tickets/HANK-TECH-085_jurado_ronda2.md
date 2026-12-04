---
domain: tech
type: tech-ticket
discovered_from: HANK-TECH-084
---

# HANK-TECH-085 — Extender la votación del jurado a las 24 preguntas de la ronda 2

## Objetivo

Hacer que el jurado de validación —el mismo mecanismo que vota las 20 preguntas curadas— evalúe
las 24 preguntas reales de la ronda 2 en sus dos variantes, y consolidar el resultado.

## Contexto

HANK-ADR-017 define un jurado de tres criterios ortogonales (`data-analyst`, `code-reviewer`,
`evaluador-dominio`) y HANK-ADR-018 el registro de validación (`validacion.json` como fuente de verdad,
`VALIDACION.md` derivada, campos curados preservados). HANK-TECH-076..080 construyen ese mecanismo y
lo estrenan sobre las 20 preguntas de `00-preguntas_ejemplo.md`.

La ronda 2 aporta un set distinto y más exigente: preguntas formuladas por un productor real, no
curadas para el toolset, y con **dos variantes por pregunta**. Evaluarlas con el mismo jurado es
lo que vuelve comparables las dos rondas — y evita construir un segundo criterio de veredicto en
paralelo al que ya existe.

Lo específico de este set, que el jurado no contempla hoy:

- **Dos variantes por pregunta.** El veredicto interesante no es el de cada una por separado sino
  la comparación: si la literal falla y la normalizada acierta, el problema es de cobertura del
  dato; si fallan las dos, es del toolset o del agente.
- **La expectativa pre-registrada** (HANK-TECH-084, en `01-preregistro.md`) se migra a campos
  curados del registro como primera tarea de este ticket: el jurado
  debe poder contrastar su veredicto contra ella, y marcar los casos donde el agente "acertó"
  después de recibir la lista de valores válidos en el `ChartError`.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- HANK-TECH-084 (las respuestas a evaluar).
- HANK-TECH-080 (la primera votación, que fija la línea de base y valida que el jurado funciona).

## Tareas

- [x] Extender el esquema de `validacion.json` para admitir una entrada por `(pregunta, variante)`
      del set `01-preguntas`, sin romper las entradas existentes del set `00-`.
- [x] Migrar el pre-registro de expectativas de `01-preregistro.md` (HANK-TECH-084) a campos
      **curados** del registro, para que el jurado pueda contrastar contra él sin que la
      sincronización lo pise.
- [x] Extender `scripts/validacion_preguntas.py` y `run-jurado.sh` para sincronizar y votar el
      nuevo set, respetando la distinción entre campos derivados y curados.
- [x] Correr el jurado sobre las 48 respuestas. Verificar antes con `--dry-run`. (48/48 votadas;
      `P19/normalizada` es un caso particular — excepción no capturada por HANK-TECH-096 — pero sí
      recibió los tres votos, unánimemente `rechaza`.)
- [x] Consolidar `VALIDACION.md` con una vista que compare literal vs normalizada por pregunta.
- [x] Contrastar los veredictos contra la expectativa pre-registrada y reportar dónde el jurado y
      el pre-registro discrepan (es un hallazgo sobre el jurado tanto como sobre el chatbot).
      Ver `docs/preguntas/01-preguntas/01-preregistro.md`, sección "Hallazgos posteriores al
      pre-registro" (2026-09-12).
- [x] Pronunciarse sobre las dos hipótesis de HANK-TECH-084 (multi-filtro y hoja de respuestas). Ver
      la misma sección de hallazgos.
- [ ] Capturar al backlog las capacidades faltantes que el veredicto confirme. **No hecho por
      este agente** (fuera de su alcance): reportado en el resultado de la ejecución para que el
      coordinator invoque `backlog-manager` con la lista de capacidades candidatas.
- [x] Entrada en `CHANGELOG.md` bajo `## [Sin publicar]`.

## Criterios de aceptación

- Las 48 respuestas (24 preguntas × 2 variantes) tienen veredicto de los tres jurados.
- `VALIDACION.md` muestra la comparación literal vs normalizada por pregunta.
- Está reportado en cuántas preguntas el jurado coincide con la expectativa pre-registrada.
- Las entradas del set `00-` no fueron pisadas ni perdieron sus campos curados.

## Fuera de alcance

- Implementar los fixes que el veredicto revele.
- Cambiar los criterios de los tres jurados (eso es de HANK-TECH-078 y su ADR).

## Tickets relacionados

- Depende de: HANK-TECH-084, HANK-TECH-080.
- Alimenta: HANK-TECH-055, HANK-TECH-056.
- Relacionado: HANK-TECH-076, HANK-TECH-079.
- Decisiones: HANK-ADR-017, HANK-ADR-018.

## Nota de re-ejecución (2026-09-12)

La corrida anterior terminó `BLOCKED` por un falso positivo: el coordinator interpretó como
"ejecución concurrente del mismo ticket" a su propio proceso `claude --name ticket:HANK-TECH-085` /
al `run-parallel.sh` de otro proyecto (Sue) que corre en esta máquina. **No hay otro
coordinator sobre HANK-TECH-085**: ver procesos con otro `--name ticket:HANK-TECH-085` o `run-jurado.sh`
del chatbot no es motivo de bloqueo salvo que su PID sea distinto del propio y esté escribiendo
`validacion.json`.

Estado al re-ejecutar: `validacion.json` ya tiene 68 entradas (20 del set `00-` + 48 del set
`01-`, con `expectativa_preregistrada` migrada) y 13/48 del set `01-` con los tres votos.
Continuar desde ahí — no rehacer los votos ya emitidos.
