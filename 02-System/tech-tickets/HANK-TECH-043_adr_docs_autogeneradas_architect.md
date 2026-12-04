---
domain: tech
type: tech-ticket
---

# HANK-TECH-043 — ADR: proceso de documentación autogenerada por el architect

## Objetivo

Registrar la decisión de arquitectura que define un proceso separado de documentación
autogenerada, escrita por el agente `architect` en modo headless, como HANK-ADR-005.

## Contexto

Se aprobó una feature que genera dos archivos Markdown de documentación de prosa (sistema
agéntico completo y API del código de producto). `scripts/system_map.py` ya produce un mapa
determinista y gratis (solo lee el filesystem, no llama al LLM) y alimenta el freshness check
del mapa; se decidió **no** tocarlo. La documentación de prosa requiere un LLM, por lo que va
en un **proceso separado con su propio activador**. Además, el `architect` es read-only (tools
`Read`, `Grep`, `Glob`, `Bash`; sin `Write`); el precedente `run-sanity.sh` muestra el patrón
correcto: un wrapper bash invoca `claude --agent architect --output-format json -p "..."` en
headless, captura el `result` y **el wrapper** persiste el Markdown en disco, preservando el
contrato read-only del architect.

Esta ADR deja asentado el porqué antes de implementar el wrapper (HANK-TECH-044), según
`.claude/rules/decisiones-rule.md`.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- Ninguna.

## Tareas

- [ ] Copiar `02-System/decisions/_TEMPLATE.md` a
  `02-System/decisions/HANK-ADR-005_docs_autogeneradas_architect.md` (siguiente número disponible;
  inspeccionar `02-System/decisions/` antes de asignar).
- [ ] Documentar **Contexto**: mapa determinista (`system_map.py`) vs. la necesidad de prosa
  generada por LLM; costo asociado.
- [ ] Documentar **Opciones consideradas** con pros/cons:
  - Dónde vive la generación: integrar en `system_map.py` / wrapper acoplado al mapa /
    **proceso separado con activador propio [elegida]**.
  - Quién escribe el archivo: darle `Write` al architect / agente nuevo dedicado /
    **architect read-only + el wrapper persiste el Markdown [elegida]** (precedente
    `run-sanity.sh`).
- [ ] Documentar **Decisión** y **Consecuencias**: costo de tokens y API key on-demand, dos
  archivos generados (`docs/arquitectura_sistema.md` y `docs/api_src_chatbot.md`), frescura
  manual (no automática).
- [ ] Referenciar HANK-TECH-044 (implementación del wrapper) y la sesión actual.
- [ ] Agregar la fila correspondiente en `02-System/decisions.json` con `status: accepted`.

## Criterios de aceptación

- Existe `02-System/decisions/HANK-ADR-005_docs_autogeneradas_architect.md` con contexto, opciones
  con trade-offs, decisión y consecuencias según se detalla arriba.
- El ADR referencia a HANK-TECH-044 y a la sesión actual.
- `02-System/decisions.json` tiene la fila de HANK-ADR-005 con `status: accepted`.

## Fuera de alcance

- Implementar `run-docs.sh` o cualquier generación de documentación (eso es HANK-TECH-044).
- Modificar `system_map.py` o el contrato del architect.

## Tickets relacionados

- Bloquea / precede a: HANK-TECH-044 (implementación del wrapper).
- Relacionado: HANK-TECH-045, HANK-TECH-046.
