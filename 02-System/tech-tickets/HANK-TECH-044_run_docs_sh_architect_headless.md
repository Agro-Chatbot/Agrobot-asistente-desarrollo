---
domain: tech
type: tech-ticket
---

# HANK-TECH-044 — Script run-docs.sh: genera los dos MD vía architect headless

## Objetivo

Crear `run-docs.sh` en la raíz que, invocando al `architect` en headless, genere dos archivos
de documentación Markdown y los persista en `docs/`, sin alterar el contrato read-only del
architect.

## Contexto

Implementa la decisión de HANK-ADR-005 (HANK-TECH-043): la documentación de prosa se genera en un
proceso separado. El wrapper sigue el patrón de `run-sanity.sh` / `run-ticket.sh`: invoca
`claude --agent architect --output-format json -p "<prompt>"`, parsea el JSON, extrae el
`result` y **el wrapper** escribe el Markdown en disco. El architect permanece read-only
(sin `Write`).

Los dos archivos objetivo:
1. `docs/arquitectura_sistema.md` — sistema agéntico completo (12 agentes, `run-*.sh`,
   `.claude/rules/`, `02-System/`, `scripts/`).
2. `docs/api_src_chatbot.md` — código de producto `src/chatbot/` (config, llm, data, charts,
   agent) + `app.py`, función por función (firma + propósito + params + errores como
   `ChartError`).

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- HANK-TECH-043 (HANK-ADR-005 debe registrar la decisión antes de implementar el wrapper).

## Tareas

- [ ] Crear `run-docs.sh` en la raíz, espejo estructural de `run-sanity.sh`.
- [ ] Dos invocaciones `claude --agent architect --name "docs:<stamp>" --output-format json -p
  "<prompt>"`, una por archivo.
- [ ] Prompts que exijan **devolver solo Markdown** (sin preámbulo) con esquema fijo:
  - Doc 1 recorre `.claude/agents/*.md`, `run-*.sh`, `.claude/rules/`, `02-System/`,
    `scripts/`.
  - Doc 2 recorre `src/chatbot/*.py` + `app.py`, documentando cada función/clase pública
    (firma, propósito, params, errores como `ChartError`).
- [ ] Parsear el JSON con Python inline (patrón `run-sanity.sh` / `run-ticket.sh`): extraer
  `result`, detectar `is_error` / `terminal_reason`.
- [ ] Ante error: **no** sobrescribir el MD previo y salir con código ≠ 0 informando el motivo.
- [ ] Escribir cada `result` a su archivo en `docs/` con encabezado de fecha.

## Criterios de aceptación

- `./run-docs.sh` produce `docs/arquitectura_sistema.md` y `docs/api_src_chatbot.md` con
  contenido generado por el architect.
- Ante fallo de infraestructura (sin API key / sin crédito / corte de API) el script falla
  limpio (código ≠ 0) sin corromper ni truncar los archivos previos.
- El architect sigue siendo read-only: no se le agrega `Write`.

## Fuera de alcance

- Routing en `CLAUDE.md` y registro en `system_map.py` (HANK-TECH-045).
- Chequeo de frescura / `docs/docs.json` (HANK-TECH-046).

## Tickets relacionados

- Depende de: HANK-TECH-043 (HANK-ADR-005).
- Bloquea / precede a: HANK-TECH-045, HANK-TECH-046.
