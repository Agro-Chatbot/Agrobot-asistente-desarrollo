---
domain: tech
type: tech-ticket
discovered_from: 20260914-V01_workflow_auditoria_y_chatbot_template
---

# HANK-TECH-132 — Primera corrida del workflow sobre el golden set: línea de base y primer reporte de faltantes

## Objetivo

Convertir el mecanismo en dato: correr las 68 entradas del golden set contra el chatbot, auditarlas
con `auditor-respuestas`, producir `FALTANTES.md`, capturar al backlog con dedup contra HANK-TECH-118..123
y dejar registrada la línea de base para comparar tras cada fix.

## Contexto

Patrón de HANK-TECH-080 / HANK-TECH-085 (primera votación del jurado). **Consume API**: ~68 respuestas del
chatbot (≈ 140-200 llamadas al modelo) + 68 invocaciones del auditor + 1 de `backlog-manager`.
Referencia de costo: HANK-TECH-085 ≈ USD 9.66 por 48×3 votos. Requiere `ANTHROPIC_API_KEY` en `.env`,
`CSV_PATH=data/tapalqueii.csv` y la CLI `claude` en el `PATH`. Último de la cadena: todo lo demás
debe estar `done`.

- **Origen:** sesión `20260914-V01_workflow_auditoria_y_chatbot_template` (plan aprobado 2026-09-14).
- **Esfuerzo estimado:** L (consume API).
- **`writes`:** `docs/preguntas/modelo/_fragmentos/`, `docs/preguntas/auditoria/auditoria.json`, `docs/preguntas/auditoria/AUDITORIA.md`, `docs/preguntas/auditoria/FALTANTES.md`, `history/auditoria/`, `02-System/tech-tickets/`, `02-System/tickets.json`, `CHANGELOG.md`.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- HANK-TECH-131 — **funcional** (y transitivamente HANK-TECH-124..130).
- HANK-TECH-142, HANK-TECH-143 — **serialización**: este ticket escribe `02-System/tickets.json` vía
  `backlog-manager` (`register_ticket.py`, read-modify-write sin lock) y su commit `git add -A`
  barre el working tree; debe correr **solo**, como último ticket del batch, sin otros en su ola.

## Tareas

1. `./run-auditoria.sh --dry-run --todo` → confirmar 68 ids.
2. `./run-auditoria.sh --correr --todas` (anotar `corrida=<C>`). Si se decide acotar costo, correr
   `--variante normalizada` + `--variante unica` (44) y documentar la decisión en las notas.
3. `./run-auditoria.sh --auditar --corrida <C>`; luego `./run-auditoria.sh --reporte --corrida <C>`.
4. Chequeos de calidad del auditor (no solo de las respuestas): tasa de boletas `error` (< 15 %; si
   no, hallazgo tipo HANK-TECH-093), distribución de veredictos, `coincide_tool_esperada` vs
   `tool_esperada` migrada (contrastar con el "28 coincide / 4 discrepa" de HANK-TECH-085), que las claves
   de `faltantes` converjan (≤ 25 claves distintas para 68 preguntas; si explotan, el auditor no
   reutiliza claves → ticket aparte para ajustar los ejemplos del agente), y que las 8 claves
   sembradas en `mapeo_tickets` aparezcan (si el auditor las nombra distinto, `mapear-ticket` antes
   de capturar).
5. `./run-auditoria.sh --capturar --corrida <C>`; revisar los tickets creados (deben ser
   `not_ready`, con `discovered_from: auditoria:<C>`) y que ninguno duplique HANK-TECH-118..123.
6. Escribir la sección `## Notas de la corrida` al final de este ticket: corrida, costos observados
   (de `history/auditoria/<C>/*.json`, campo `total_cost_usd`), distribución de veredictos, top-10
   faltantes, tickets nuevos/vinculados, hallazgos sobre el auditor (estabilidad, claves, utilidad de
   `propuesta_respuesta_esperada`).
7. Entrada en `CHANGELOG.md`; `.venv/bin/pytest -q`.

## Criterios de aceptación

- `python3 -c "import json;d=json.load(open('docs/preguntas/auditoria/auditoria.json'));a=[x for x in d['auditorias'] if x['boleta']];print(len(a), len(d['auditorias']))"` → boletas ≥ 58 de 68 (85 %).
- `python3 -c "import json;from collections import Counter;d=json.load(open('docs/preguntas/auditoria/auditoria.json'));print(Counter(x['boleta']['veredicto'] for x in d['auditorias'] if x['boleta']))"` sin `error` mayoritario.
- `grep -c "^| " docs/preguntas/auditoria/FALTANTES.md` ≥ 6; cada fila con `ticket` `HANK-TECH-118..123` o un `HANK-TECH-1NN` nuevo.
- `python3 -c "import json;d=json.load(open('02-System/tickets.json'));print([t['ticket_id'] for t in d['tickets'] if t['status']=='not_ready'])"` incluye los nuevos y la sección de notas los lista.
- `AUDITORIA.md` regenerado con contadores que coinciden con el JSON; `.venv/bin/pytest -q` verde; entrada en `CHANGELOG.md` con `HANK-TECH-132`.

## Fuera de alcance

- Implementar ningún faltante; recalibrar el agente a mitad de corrida (si hace falta, se documenta y
  se repite la corrida entera con otro `--corrida`); curar `respuesta_esperada` (queda `propuesta`).

## Clasificación de archivos

- Todo DOMINIO (datos de la corrida).

## Tickets relacionados

- Depende de: HANK-TECH-131.
- Relacionado: HANK-TECH-080, HANK-TECH-085, HANK-TECH-093, HANK-TECH-095, HANK-TECH-118..123, HANK-ADR-025.

## Precisiones de la revisión (2026-09-14)

Estas precisiones tienen precedencia sobre el texto anterior del ticket.

- Ejecución **en solitario** (excepción explícita de `execution-rule.md`): `run-parallel.sh` lo
  deja para la última ola por `depends_on`; si por cualquier motivo quedara acompañado, Main lo
  corre aparte con `./run-ticket.sh HANK-TECH-132`.
- Costo de la corrida: `python3 -c "import json,glob;print(sum(json.load(open(f)).get('total_cost_usd',0) for f in glob.glob('history/auditoria/<C>/*.json')))"`.
- El hook `close_session.py` creará ~70 sesiones espurias `docs/sessions/20260914-V*` por los
  `claude -p` del auditor (HANK-TECH-117); no se limpian en este ticket.

## Estado de la corrida (Main, 2026-09-14)

Las etapas 1 y 2 **ya se ejecutaron** en corridas anteriores del ticket sobre la corrida
**`20260914-185756`**: 68 fragmentos en `docs/preguntas/modelo/_fragmentos/20260914-185756/` y
68/68 boletas registradas en `docs/preguntas/auditoria/auditoria.json` (veredictos: {'aprueba_con_reservas': 31, 'rechaza': 35, 'aprueba': 1, 'error': 1}).
Logs crudos en `history/auditoria/20260914-185756/`.
**No volver a correr `--correr` ni `--auditar`** (duplicaría el costo). Retomar desde la tarea 3:
`./run-auditoria.sh --reporte --corrida 20260914-185756`, chequeos de calidad de la tarea 4
(`mapear-ticket` si hace falta), `./run-auditoria.sh --capturar --corrida 20260914-185756`, la
sección `## Notas de la corrida` y el `CHANGELOG.md`. Todos los comandos en primer plano (el de
`--capturar` invoca a `backlog-manager` una sola vez y tarda unos minutos); no delegar a
background ni cerrar el turno antes de que termine.

## Notas de la corrida

- **Corrida:** `20260914-185756`.
- **Costos observados:** suma de `total_cost_usd` sobre `history/auditoria/20260914-185756/*.json`
  = **USD 28.16**.
- **Distribución de veredictos** (68/68 boletas): `{'rechaza': 35, 'aprueba_con_reservas': 31,
  'aprueba': 1, 'error': 1}`. Confirmado contra `docs/preguntas/auditoria/auditoria.json`
  actual — coincide con lo registrado en "Estado de la corrida" arriba.
- **Top-10 faltantes por frecuencia de `clave`:**
  1. `fecha-referencia-dataset` — 24
  2. `columna-lluvia` — 19
  3. `filtro-compuesto-campo-lote` — 16
  4. `multiples-tool-calls` — 11
  5. `ranking-top-n` — 10
  6. `aclarar-filtro-no-aplicado` — 8
  7. `mes-calendario-multianio` — 8
  8. `soporte-animal-por-campo` — 5
  9. `definicion-anio-seco` — 3
  10. `lote-ambiguo-entre-campos` — 2
- **Tickets nuevos/vinculados por la captura:** nuevos `not_ready` HANK-TECH-148 a HANK-TECH-157
  (`fecha_referencia_dataset_expresiones_relativas`, `transparencia_limites_tools_explicacion`,
  `abstenerse_tool_variable_ausente_clima`, `resolucion_valores_categoricos_sinonimos`,
  `filter_val_multivalor_comparar_misma_columna`, `respaldo_muestral_por_grupo_summary`,
  `reglas_dominio_climaticas_campana_seca`, `guia_dominio_ganadero_system_prompt`,
  `soporte_animal_summary_tasa_superficie_inverso`,
  `baseline_linea_referencia_anomalia_estacional`); evidencia agregada (sin duplicar) a
  HANK-TECH-058, HANK-TECH-070, HANK-TECH-071, HANK-TECH-072, HANK-TECH-075, HANK-TECH-096, HANK-TECH-118, HANK-TECH-121, HANK-TECH-122 y
  HANK-TECH-123.
- **Hallazgos sobre el auditor:**
  - Tasa de boletas `error`: 1/68 ≈ 1.5 %, muy por debajo del umbral del 15 % (criterio de
    aceptación de la tarea 4 cumplido con margen).
  - Convergencia de claves de `faltantes`: **102 claves distintas** sobre 68 preguntas — muy por
    encima del objetivo `≤ 25` de la tarea 4. El auditor no está reutilizando claves entre
    boletas similares (mucha clave ad-hoc de una sola ocurrencia). Esto no se corrige en este
    ticket (fuera de alcance); queda como hallazgo para un ticket aparte que ajuste los ejemplos
    de `auditor-respuestas` o agregue un catálogo de claves sugeridas para mejorar la
    reutilización.
  - `propuesta_respuesta_esperada`: impresión breve — en general da una plantilla de respuesta
    razonable y concreta (unidades, salvedad esperada), útil como punto de partida para curar
    `respuesta_esperada`, aunque en varias boletas repite casi textualmente el `motivo` del
    faltante en vez de redactar la respuesta ideal completa; requiere revisión humana antes de
    promoverla, no es apta para copiar-pegar directo.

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

