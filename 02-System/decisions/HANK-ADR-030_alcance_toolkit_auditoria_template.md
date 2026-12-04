---
domain: tech
type: decision
---

# HANK-ADR-030 — Alcance del toolkit y de la auditoría dentro del `chatbot_template`

## Estado

`Aceptada`

(El estado vive en `02-System/decisions.json`; acá se refleja para lectura.)

## Fecha

2026-09-14

## Contexto

El template debe exportar el workflow de testeo de preguntas ("skill o lo que se haya creado") a otros
proyectos de chatbot. Hay que decidir cuánto del toolkit agéntico viaja con él y cómo entra el dominio.

## Opciones consideradas

### Opción A — Sin toolkit (solo código de producto)

- Pros: repo mínimo.
- Contras: el auditor necesita `.claude/agents/` y el patrón `claude -p`.

### Opción B — Toolkit completo como `cyclops-template` (sanity, system_map, telemetría, jurado de 3)

- Pros: paridad con el molde.
- Contras: sanity/system_map/telemetría son user-level o accesorios; el jurado de 3 (HANK-ADR-017) es
  específico del TP.

### Opción C — Núcleo de ejecución + un solo agente `auditor` con frontera genérico/dominio

- Pros: agentes, reglas, hooks, registros, `bootstrap/init`, `run-ticket/run-parallel` + `evaluacion/`
  con golden set template, agente auditor y `run-auditoria.sh`; el dominio entra por
  `evaluacion/DOMINIO.md` generado por `init.py` desde `Domain.audit_context`.
- Contras: el jurado de 3 no se exporta.

## Decisión

Opción C. El golden set forrajero queda como ejemplo en `evaluacion/golden/ejemplos/`; el agente
`auditor.md` del template reemplaza su "Contexto de dominio" por "Leé `evaluacion/DOMINIO.md`". Los
archivos del workflow en 2026Q3_Chatbot se clasifican GENÉRICO / GENÉRICO con bloque de dominio /
DOMINIO (inventario en HANK-TECH-131) para copiarse con esa frontera.

## Consecuencias

- Positivas: el workflow viaja con cada chatbot nuevo; el dominio se instancia con `init.py --domain`.
- Deuda / costo asumido: dos copias del workflow (proyecto y template) hasta que se unifiquen.
- Habilita: crear chatbots nuevos con auditoría desde el día uno.

## Relacionadas

- Relacionada con: HANK-ADR-017, HANK-ADR-025, HANK-ADR-027, HANK-ADR-028; HANK-TECH-131, HANK-TECH-139, HANK-TECH-141, HANK-TECH-142.
