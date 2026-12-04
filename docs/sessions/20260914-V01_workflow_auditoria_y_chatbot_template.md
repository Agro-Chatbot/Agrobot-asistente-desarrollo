---
alias: 20260914-V01_workflow_auditoria_y_chatbot_template
session_id: f0c5ceaf-b49a-42d7-b881-5724688736c1
fecha_fin: 2026-09-15 15:03 ART
estado: cerrada
descripcion: Workflow de auditoría de preguntas y chatbot_template exportable (HANK-TECH-124..147); refinamiento y ejecución de las capacidades faltantes (HANK-TECH-118..164); investigación de facturación pay-per-token vs. suscripción.
origen: interactiva
domain: sessions
type: session
---

## Retomar

```bash
cd "/Users/lreinoso/Asistente/04-Proyectos/2026Q3_Chatbot"
claude --resume f0c5ceaf-b49a-42d7-b881-5724688736c1
```

## Objetivo

- **Objetivo:** crear el workflow de auditoría de preguntas (golden set + agente `auditor-respuestas` + registro `auditoria.json` + captura de faltantes al backlog) y el `chatbot_template` exportable (carpeta hermana, core agnóstico de UI con Streamlit y CLI como ejemplos), con los tickets ejecutados en batch.
- **Entregable:** HANK-TECH-124..144 registrados y refinados a `ready` (revisión con forks); HANK-ADR-023..031; `run-parallel.sh --auto` lanzado y monitoreado; `~/Asistente/04-Proyectos/chatbot_template/` con tests verdes.
- **Fuera de alcance:** implementar las capacidades faltantes (HANK-TECH-118..123); publicar el template en GitHub.

## Decisiones principales

- HANK-ADR-023..025: registro de auditoría hermano de `validacion.json`; golden set JSON con 68 entradas planas (`M###`, `grupo`+`variante`, `hash_texto`); `auditor-respuestas` como agente único de completitud con `faltantes[]` y captura opt-in al backlog.
- HANK-ADR-026..031: `chatbot_template` por copia + desacople en carpeta hermana; plugin `Domain` (dataclass + `load_domain`); layout core sin UI + `examples/{streamlit,cli}`; `writes` con prefijo `../chatbot_template/` y commits del template por ola; toolkit acotado + un auditor; dataset forrajero sintético.
- HANK-TECH-132 corre solo al final del batch (escribe `tickets.json` vía backlog-manager).
- Fast-forward de `main` a `ticket/HANK-TECH-116` antes del batch; se acepta el riesgo HANK-TECH-090.
- HANK-ADR-032..038 (refinamiento 2026-09-15): system prompt como paquete de secciones; **sin datos climáticos en el MVP, con limitación declarada y sin proxy** (decisión del usuario); filtros `filters` compuestos y multivalor; buckets de `Recurso` por mapeo en el prompt (promoción de raigrás como categoría propia); comparación de series vía `group_by` en una sola tool call; respuestas sin tool call con `tool_choice=auto`; tabla de equivalencias EV que extiende HANK-ADR-010.
- Los dos refactors enabler (`src/chatbot/prompt/`, `src/chatbot/charts/`) se aceptan para habilitar paralelismo real: 16 de 17 tickets escribían en `_system_prompt`.
- HANK-TECH-158 (convergencia de claves del auditor) se difiere hasta después de la corrida de verificación: el auditor es el instrumento de medición.

## Trabajo realizado

- Sesión espuria del hook renombrada; objetivo/entregable fijados.
- 9 ADR escritas (`02-System/decisions/HANK-ADR-023..031`) y registradas en `decisions.json`; HANK-TECH-040 → `cancelled`.
- 21 tickets creados (HANK-TECH-124..132 workflow de auditoría; HANK-TECH-133..144 `chatbot_template`), registrados con `depends_on`/`writes`, revisados con 4 forks (uno por ola) y refinados con sección "Precisiones de la revisión"; 19 en `ready`, HANK-TECH-141/144 `not_ready`.
- Batch lanzado: `SHARED_FILES="CHANGELOG.md ../chatbot_template/CHANGELOG.md" ./run-parallel.sh --auto` → `history/parallel/auto_20260914*.log`.
- Batch ejecutado en tres tandas de `run-parallel.sh --auto` (+ un `run-ticket.sh HANK-TECH-132` x2): **21/21 tickets `done`** (HANK-TECH-124..143 + HANK-TECH-147 hotfix); HANK-TECH-144 queda `not_ready` (backport opcional).
- Hotfixes de Main durante el batch: `run-auditoria.sh` usa el intérprete del venv (el `python3` del sistema es 3.8) y `from __future__ import annotations` en `preguntas_io.py`/`run_modelo.py` (HANK-TECH-147, destrababa la portabilidad de HANK-TECH-142).
- HANK-TECH-132: el coordinator headless no sostiene procesos largos (lanzó `--correr` y `--auditar` en background y cerró el turno); Main esperó cada etapa y relanzó el ticket con una nota de estado. Corrida `20260914-185756`: 68 respuestas (36 ok / 17 ok_sin_texto / 14 no_tool / 1 error), 68/68 boletas ({'aprueba_con_reservas': 31, 'rechaza': 35, 'aprueba': 1, 'error': 1}), `FALTANTES.md` con todas las claves mapeadas a tickets (HANK-TECH-118..123 sembrados + HANK-TECH-148..158 nuevos vía backlog-manager).
- `chatbot_template/`: 6 commits por ola, 152 tests verdes, verificación de portabilidad en verde (`docs/portability.md`); CLI `python -m chatbot`, `examples/streamlit`, `evaluacion/` con auditor y golden set de ejemplo.
- 73 sesiones espurias del hook (`20260914-V02..V74`) eliminadas con sus filas del índice.

### Refinamiento y ejecución de faltantes (2026-09-15)

- 7 ADR (032..038) y refinamiento de los 17 tickets de capacidades faltantes: 11 a `ready` con sección "Decisión resuelta" y `writes`/`depends_on`; HANK-TECH-151 subido a P1; **5 cancelados** (HANK-TECH-120/152/154/156/157) con su contenido redistribuido sin pérdida; 6 tickets nuevos (HANK-TECH-159..164).
- Batch `run-parallel.sh --auto` en 6 olas: **18 tickets `done`**. Enablers (`prompt/` de 10 secciones, `charts/` de 8 módulos, `data.py` con rango temporal real + columna `Mes` + valores categóricos completos) y capacidades (`filters`, `top_n`/`order`/`reference_line`, `group_by`, `soporte_animal` con `group_by`/`n_ev`/insumos, flujo sin tool call). 269 tests verdes.
- Dos incidentes sin pérdida de trabajo: HANK-TECH-148 se relanzó porque el coordinator cerró en prosa sin la línea `**Status:** DONE` que parsea `run-ticket.sh`; HANK-TECH-121 quedó `blocked` por lo que el coordinator leyó como corrupción de git y era el `git add -A` ya documentado en HANK-TECH-090 (re-corrido solo, pasó review).
- 6 tickets `blocked` capturados para otra sesión: HANK-TECH-165..170.
- HANK-TECH-164 etapa 1: corrida `20260915-124948` con las 68 preguntas (29 `ok`, 35 `no_tool`, 4 `error`). **Etapa 2 bloqueada por crédito de API agotado.**

### Investigación de facturación (2026-09-15)

- El consumo pay-per-token proviene del **chatbot** (`src/chatbot/llm.py` con `ANTHROPIC_API_KEY`, HANK-ADR-004), no de Claude Code, que usa la suscripción. Prueba: el traceback pasa por el SDK Python, `grep "credit balance"` en `history/` da 0, y dos minutos después del corte la auditoría corrió normal con Opus 5.
- El `total_cost_usd` de los `history/*.json` trae `costBasis: "list"`: es costo **nocional**, no un cargo.
- HANK-TECH-173 (`done`): `run_modelo.py` aborta la corrida ante fallo de cuenta en vez de marcar como `error` las preguntas restantes. HANK-TECH-171 (`not_ready`) y HANK-TECH-172 (`ready`) capturados.
- Limpiada la aprobación latente de API key en `~/.claude.json` (`customApiKeyResponses.approved`, backup en `~/.claude.json.bak-20260915`).

## Pendientes al cerrar

- **HANK-TECH-164 etapa 2 y 3**: requiere recargar el crédito de la API. Retomar con
  `./run-auditoria.sh --correr --pendientes --corrida 20260915-124948` (solo M065..M068), luego
  `--auditar` y `--reporte`, y completar `COMPARATIVA_20260915.md`. Instrucciones detalladas en la
  nota del ticket.
- Lectura preliminar a contrastar en esa auditoría: de los 35 `no_tool`, 21 son legítimos
  (clima por HANK-ADR-033, placeholders por HANK-TECH-149) y la mayoría del resto es el agente pidiendo
  aclaración ante campos inexistentes o valores ambiguos. **M015 y M033** venían `ok` en la línea
  de base y ahora piden aclaración: son los candidatos reales de la contra-hipótesis de HANK-TECH-163.
- `ok_sin_texto` desapareció (17 → 0), efecto esperado de HANK-TECH-162.

## Próximos pasos

- **Recargar crédito de la API** y completar HANK-TECH-164 (etapas 2 y 3) para cerrar la comparación
  contra la línea de base `20260914-185756`. Es el próximo paso concreto.
- Según el resultado: HANK-TECH-158 (convergencia de claves del auditor, `ready`, espera a HANK-TECH-164) y
  HANK-TECH-165 (curar `respuesta_esperada` del golden set, `blocked` hasta la corrida).
- Tickets `blocked` de mantenimiento: HANK-TECH-166 (sanity vencido), HANK-TECH-167 (mapa del sistema),
  HANK-TECH-168 (consolidar `## [Sin publicar]`, ya >145 entradas), HANK-TECH-169 (protocolo de procesos
  largos en el loop), HANK-TECH-170 (lock para `tickets.json`).
- HANK-TECH-172 (`ready`, P3): documentar los dos canales de facturación en `CLAUDE.md`/`VARIABLES.md`.
- HANK-TECH-171 (`not_ready`): instrumentar el costo pay-per-token del chatbot; tiene decisión pendiente
  sobre quién valúa tokens → USD (recomendación: delegarlo en `cost-monitor`).
- HANK-TECH-144/145/146 (`not_ready`, menores del batch anterior).

## Archivos relevantes

- `02-System/decisions/HANK-ADR-023..031_*.md`, `02-System/tech-tickets/HANK-TECH-124..144_*.md`, `02-System/tickets.json`.
- Plan aprobado: `~/.claude/plans/quiero-en-esta-sesion-staged-meteor.md`.
- `history/parallel/auto_20260914*.log`, `history/parallel/auto_20260915.log`.
- Refinamiento: `02-System/decisions/HANK-ADR-032..038_*.md`, `02-System/tech-tickets/HANK-TECH-159..173_*.md`.
- Verificación: `docs/preguntas/auditoria/COMPARATIVA_20260915.md`,
  `docs/preguntas/modelo/_fragmentos/20260915-124948/`.

## Tickets relacionados

- Sesión 2026-09-14: HANK-TECH-124..147 (nuevos); HANK-TECH-040 (cancelado); HANK-TECH-090, HANK-TECH-117 (riesgos conocidos).
- Sesión 2026-09-15: HANK-TECH-159..164 y HANK-TECH-171..173 (nuevos); HANK-TECH-118/119/121/122/123/148/149/150/151/153/155 (refinados y `done`); HANK-TECH-120/152/154/156/157 (cancelados, contenido redistribuido); HANK-TECH-158 (`ready`, espera HANK-TECH-164); HANK-TECH-165..170 (`blocked`).

## Blockers

- **Crédito de la API de Anthropic agotado** (2026-09-15 13:02 ART, durante la etapa 1 de HANK-TECH-164).
  Bloquea la etapa de auditoría (~USD 28) y dejó M065..M068 en `error`. No afecta a Claude Code, que
  corre con la suscripción. Desbloquea con una recarga en la consola de Anthropic.
