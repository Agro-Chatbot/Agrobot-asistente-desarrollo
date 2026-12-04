---
domain: tech
type: decision
---

# HANK-ADR-015 — Agente `data-analyst` con escritura acotada a artefactos de análisis

## Estado

`Aceptada`

(El estado vive en `02-System/decisions.json`; acá se refleja para lectura.)

## Fecha

2026-09-10

## Contexto

Ningún agente del toolkit tiene mandato analítico: el `coder` implementa features de producto, el
`architect` es read-only sobre estructura, el `test-writer` solo escribe tests. Un EDA es iterativo
—correr un corte, mirarlo, decidir el siguiente— y hacerlo desde el agente principal llena el
contexto de la conversación con salidas de pandas.

La tensión real no es si hace falta un agente, sino cuánto puede escribir. Un agente de análisis
con `Write`/`Edit` sin frontera puede "arreglar" `src/chatbot/` a partir de un hallazgo, que es
exactamente lo que las reglas del proyecto separan: descubrir trabajo no autoriza ejecutarlo
(`backlog-rule.md`).

## Opciones consideradas

### Opción A — Agente con escritura acotada a artefactos de análisis

`tools: Read, Glob, Grep, Bash, Write, Edit`, con la frontera escrita en el cuerpo del agente:
escribe `docs/eda/**`, `scripts/eda*.py` y `~/.claude/scripts/eda_profile.py`; no toca
`src/chatbot/**`, `app.py`, `tests/**`, tickets ni ADRs.

- Pros: el agente persiste su propio informe sin que Main lo reescriba; la frontera es explícita y
  auditable; el mandato técnico queda separado del de producto.
- Contras: la frontera es una instrucción, no una restricción del harness — depende de que el
  agente la respete.

### Opción B — Agente read-only

Solo `Read`, `Grep`, `Glob`, `Bash`; devuelve el informe como texto a Main, que lo persiste.

- Pros: imposible que toque código de producto.
- Contras: obliga a que un informe largo pase entero por el contexto de la conversación principal,
  que es justamente lo que se quería evitar; Main termina de amanuense.

### Opción C — Sin agente: lo hace Main

- Pros: una pieza menos que mantener.
- Contras: contamina el contexto principal con salidas de pandas; sin mandato especializado, el
  análisis tiende a quedarse en lo descriptivo.

## Decisión

Se elige **Opción A — escritura acotada**. El criterio decisivo: el informe es el producto del
agente y tiene que poder escribirlo él; la Opción B paga ese costo en contexto sin ganar seguridad
real, porque los artefactos de análisis no son código ejecutable del producto.

La frontera se escribe dos veces —en el cuerpo del agente y en la tabla de routing de `CLAUDE.md`—
y se complementa con la regla existente: si un hallazgo exige cambiar código de producto, el agente
se detiene y lo reporta para capturarlo como ticket.

El agente vive a nivel usuario (`~/.claude/agents/data-analyst.md`), como `cost-monitor`, porque la
capacidad de EDA es del toolkit y no de este proyecto.

## Consecuencias

- Positivas: el análisis exploratorio deja de ocupar el contexto de la conversación principal;
  queda un agente reutilizable para la evaluación del retrieval (HANK-TECH-064) y la evaluación manual
  de QA (HANK-TECH-056).
- Deuda / costo asumido: la frontera de escritura es instruccional; hay que verificarla en la
  primera corrida real y en los sanity checks siguientes.
- Habilita: HANK-TECH-067, HANK-TECH-068.

## Relacionadas

- HANK-ADR-014 (EDA híbrido, complementaria)
- HANK-TECH-067 (origen de esta decisión), HANK-TECH-068
