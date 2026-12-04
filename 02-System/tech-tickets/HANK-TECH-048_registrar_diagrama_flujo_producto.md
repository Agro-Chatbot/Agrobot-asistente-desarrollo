---
domain: tech
type: tech-ticket
---

# HANK-TECH-048 — Registrar el diagrama/doc de flujo del producto en el sistema

## Objetivo

Hacer visible y consistente el nuevo artefacto de flujo del producto: actualizar el routing de
`run-docs.sh` en `CLAUDE.md`, enlazar el diagrama/narrativa desde los docs autogenerados (vía el
prompt del architect) y registrar el cambio en el changelog.

## Contexto

Una vez que `run-docs.sh` emite el diagrama de flujo + narrativa del producto (HANK-TECH-047), el
sistema debe reconocer el nuevo alcance del proceso. Sigue la convención de routing y la
"Protección contra ejecución implícita" de `CLAUDE.md`, y la `changelog-rule.md`. Análogo a
HANK-TECH-045, que registró el proceso de docs original.

Detalle importante del cross-reference: `docs/api_src_chatbot.md` y `docs/arquitectura_sistema.md`
se **regeneran** en cada corrida de `run-docs.sh`. Por eso el enlace al nuevo diagrama/narrativa
debe emitirse **desde el prompt del architect** en `run-docs.sh`, no como una edición manual que
la siguiente regeneración pisaría.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- HANK-TECH-047 (el artefacto de flujo debe existir para registrarlo y enlazarlo).

## Tareas

- [ ] **Routing en `CLAUDE.md`:** ajustar la fila/regla "Documentación autogenerada (Main →
  run-docs.sh)" para reflejar que el proceso ahora también emite el diagrama de flujo +
  narrativa del producto (`docs/flujo_producto.md` + `docs/diagrams/product_flow.*`). Opcional:
  mencionar `docs/flujo_producto.md` en "Entidades principales".
- [ ] **Cross-reference:** hacer que `docs/api_src_chatbot.md` (y/o `docs/arquitectura_sistema.md`)
  referencie el nuevo diagrama/narrativa. El enlace debe salir del **prompt del architect** en
  `run-docs.sh` (esos archivos se regeneran), no de una edición manual.
- [ ] **Changelog:** agregar una entrada bajo `## [Sin publicar]` → `### Added` en `CHANGELOG.md`.

## Criterios de aceptación

- `CLAUDE.md` documenta que `run-docs.sh` también genera el diagrama/narrativa de flujo del
  producto (tabla de routing + regla por tipo).
- El/los docs autogenerados referencian el diagrama de flujo, y ese enlace se produce vía el
  prompt del architect (sobrevive a la regeneración).
- `CHANGELOG.md` tiene la entrada correspondiente bajo `## [Sin publicar]` → Added.

## Fuera de alcance

- Implementar la generación del artefacto (HANK-TECH-047).
- Cambios en la UI (Streamlit ya existe, HANK-ADR-003).
- Nueva ADR (es ampliación de HANK-ADR-005).

## Tickets relacionados

- Depende de: HANK-TECH-047.
- Relacionado: HANK-TECH-045 (registro del proceso de docs original), HANK-ADR-005.
