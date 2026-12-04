---
domain: tech
type: tech-ticket
discovered_from: 20260914-V01_workflow_auditoria_y_chatbot_template
---

# HANK-TECH-171 — Instrumentar el consumo pay-per-token del chatbot

## Objetivo

Que el gasto real de la API del chatbot (pay-per-token con `ANTHROPIC_API_KEY`) quede registrado:
hoy es completamente invisible en el repo y en la telemetría.

## Contexto

Investigación del 2026-09-15, tras el corte de la corrida `20260915-124948` por crédito agotado:

- Los fragmentos de `docs/preguntas/modelo/_fragmentos/**` guardan `duration_s` y `model`, pero
  **ningún dato de tokens ni de costo**.
- `~/.claude/metrics/usage.csv` lo alimentan los hooks `extract_usage.py`, que leen el
  `transcript_path` de Claude Code: **por diseño no pueden ver** las llamadas del SDK Python. Hay un
  hueco de telemetría entre 15:50 y 16:01 UTC del 2026-09-15 que coincide exactamente con la corrida
  del SDK.
- `~/.claude/metrics/cost_ledger.csv` tiene **una sola fila** (de otro proyecto): nunca se alimentó
  para `2026Q3_Chatbot`.
- Consecuencia práctica: una corrida del golden set son 68 preguntas × ~2 llamadas y no hay forma de
  saber cuánto costó sin abrir la consola de Anthropic.

El SDK ya devuelve el dato: cada `client.messages.create(...)` trae `resp.usage` con
`input_tokens`, `output_tokens` y los de caché. `answer_trace` (`src/chatbot/agent.py`) hace dos
llamadas por pregunta (tool call + `_explain`) y hoy descarta ese objeto.

## Decisión pendiente (bloquea el pase a `ready`)

Cómo se convierte tokens → USD:

1. **Tabla de precios en el repo** (p. ej. `02-System/pricing.json`) que el script lee — simple,
   pero hay que mantenerla cuando cambien los precios.
2. **Solo tokens en el fragmento**, y que el agente `cost-monitor` (user-level, ya existe y es el
   dueño del ledger) haga la valuación — no duplica la tabla de precios, pero exige invocarlo.
3. **Ambas**: tokens siempre en el fragmento, valuación opcional vía `cost-monitor`.

Recomendación: opción 2 — el `cost-monitor` ya es el dueño canónico del ledger en todos los
proyectos, y `cost_ledger.csv` tiene columnas (`valuation_status`, `financial_class`) pensadas para
eso.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

Ninguna. Serializar con HANK-TECH-173 (mismo archivo `scripts/run_modelo.py`).

## Tareas

1. `answer_trace` acumula el `usage` de **las dos** llamadas y lo devuelve como
   `{"usage": {"input_tokens", "output_tokens", "cache_read_input_tokens",
   "cache_creation_input_tokens", "n_llamadas"}}`. `answer` no cambia (la UI no lo necesita).
2. `run_modelo.py` persiste `usage` en el fragmento (campo nuevo del contrato; actualizar
   `CONTRATO_CLAVES` en `tests/test_run_modelo.py` y el consumidor en `auditoria_preguntas.py`, que
   valida las claves del fragmento).
3. Subcomando `scripts/auditoria_preguntas.py costo --corrida <C>`: suma los tokens de los
   fragmentos de esa corrida y los imprime agrupados por modelo, listo para pasarle a `cost-monitor`.
4. Documentar en `docs/preguntas/auditoria/README.md` cómo registrar la corrida en el ledger.

## Criterios de aceptación

- Un fragmento de una corrida real trae `usage.input_tokens > 0` y `usage.n_llamadas` en {1, 2}.
- `scripts/auditoria_preguntas.py costo --corrida <C>` imprime el total de tokens de la corrida.
- Los fragmentos de `--dry-run` traen `usage: null` sin romper el contrato.
- `.venv/bin/pytest -q` verde.

## Fuera de alcance

- Cambiar la autenticación del chatbot: HANK-ADR-004 sigue vigente, una app no puede usar la suscripción
  de Claude Code.
- Instrumentar el consumo de Claude Code (ya lo hace `extract_usage.py`).

## Tickets relacionados

- Relacionado: HANK-TECH-173, HANK-ADR-004, HANK-ADR-020, HANK-ADR-023; agente `cost-monitor`.
