---
alias: 20261027-V01_ronda3_preguntas_tasas_crecimiento
session_id: 77ac0500-b6de-4b16-8c3c-df92d929da36
fecha_inicio: 2026-10-27 16:58 ART
fecha_fin: 2026-10-29 19:21 ART
estado: cerrada
descripcion: Ronda 3 de preguntas (02-preguntas, P01-P40 literal) sobre tasas_crecimiento_tapalqueii, respuestas + docx con gráficos + auditoría (/construir 1-5, HANK-PLAN-001)
domain: sessions
type: session
---

## Retomar

```bash
cd "$HOME/Asistente/04-Proyectos/Chatbot-Hank_agro"
claude --resume 77ac0500-b6de-4b16-8c3c-df92d929da36
```

## Objetivo

- **Objetivo:** responder la ronda 3 de preguntas (40 literales de `02-preguntas/Preguntas.docx`) con el agente real sobre `data/tasas_crecimiento_tapalqueii.csv` y auditarla.
- **Entregable:** `02-preguntas/` con fuente, preguntas, pre-registro, fragmentos, `02-respuestas.md` y `.docx` con gráficos; corrida nueva en `auditoria.json` + `AUDITORIA.md`/`FALTANTES.md`; `docs/preguntas/FLUJO.md`.
- **Fuera de alcance:** variante normalizada; re-correr rondas anteriores.

## Decisiones principales

- Set de 40 preguntas literales (posiciones 1-48 del docx sin títulos; 34 y 49 también eran títulos) — HANK-ADR-042.
- Solo variante literal; una corrida reutilizada por la auditoría vía import; gráficos re-renderizados desde la tool call — HANK-ADR-042.
- Dataset `tasas_crecimiento_tapalqueii.csv` reemplaza a `tapalqueii.csv` (campos renombrados, sin `CREA`) — HANK-ADR-041.
- Sin crédito de API: simular la solución con `claude -p` sobre la suscripción inyectado en `answer_trace`, con limitaciones registradas — HANK-ADR-043.

## Trabajo realizado

- Plan y tickets — `/construir 1-5`: HANK-PLAN-001, HANK-TECH-181..188 (done), HANK-TECH-189..191 (pending); HANK-ADR-041..043 (+188 al aparecer el bloqueo de crédito); refine con forks de la sesión (`refine_loop.sh`, USD 2.54) y ejecución por olas (`run-parallel.sh --auto <IDs>`, USD 6.58).
- CSV del dataset nuevo — `scripts/xlsx_a_csv.py` (stdlib zipfile + iterparse, sin openpyxl); `.env` `CSV_PATH` repuntado.
- Estructura `02-preguntas/` — fuente txt, `02-preguntas.md` (P01..P40) y `02-preregistro.md` escrito antes de correr; `run_pregunta.py`/`build_respuestas.py` con `--ronda 02`.
- Simulador — `scripts/simular_pregunta.py`: reemplaza `chatbot.agent.get_client` por un cliente respaldado por `claude -p --system-prompt ... --tools "" --strict-mcp-config --setting-sources local --no-session-persistence`, cwd vacío; aislamiento verificado (solo queda prefijo del harness + recordatorio de entorno con fecha).
- Corrida `20261029-100710` — 40 procesos aislados (27 ok, 13 no_tool) → `02-respuestas.md` + `02-respuestas.docx` (pandoc, 27 PNG vía `graficos_respuestas.py` re-ejecutando `run_tool`).
- Auditoría — `preguntas_modelo.py build` (84 preguntas, M069-M084 nuevas; el build faltaba en HANK-TECH-184), `importar_fragmentos_ronda.py`, `run-auditoria.sh --auditar/--reporte`: 1 aprueba, 30 con reservas, 9 rechaza; hallazgos anexados al pre-registro.
- Flujo documentado — `docs/preguntas/FLUJO.md` + `docs/diagrams/flujo_preguntas.mmd`.
- Key y crédito — `.env` con key vieja (401) y luego sin crédito (400); registrado en `docs/MEMORY.md`.

## Pendientes al cerrar

- Tablero de sesiones desactualizado (S-57 → hecha); republicar en la próxima sesión del Coordinador.
- `data/deprecated/tapalqueii_20261027.csv` y `tapalqueii.xlsx` quedaron versionados en el monorepo (commit `4fef27c`, `.gitignore` no cubre `data/deprecated/`); el usuario decidió dejarlo así (repo privado).

## Próximos pasos

- Republicar el tablero de sesiones (omitido a pedido): `run-propuestas.sh --en-sesion` → `03-Sesiones/tablero/build.py`.
- Backlog: HANK-TECH-189 (tests con prefijo), 190 (normalizadas ronda 2 obsoletas), 191 (corrida `{S}`); opcional `./run-auditoria.sh --capturar --corrida 20261029-100710`.
- Con crédito de API, correr la ronda real (`run_pregunta.py --ronda 02`) para comparar contra la simulada.

## Archivos relevantes

## Tickets relacionados

HANK-PLAN-001, HANK-TECH-181..188 (done), HANK-TECH-189..191 (pending); HANK-ADR-041..043

## Blockers

- HANK-TECH-187: 2026-10-27 `401 invalid x-api-key` (key del `.env` vieja, el usuario la reemplazó); 2026-10-28 `400 credit balance is too low` — recargar crédito de la API y relanzar (`run187.sh`: P01 primero, luego P01..P40 + build + docx + import + `run-auditoria.sh --auditar/--reporte`).
