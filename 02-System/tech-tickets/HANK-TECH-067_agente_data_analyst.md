---
domain: tech
type: tech-ticket
---

# HANK-TECH-067 — Agente `data-analyst` + registro en el routing

## Objetivo

Crear el agente `data-analyst` (user-level, `~/.claude/agents/data-analyst.md`) con mandato de
análisis exploratorio y escritura acotada a artefactos de análisis, y registrarlo en el routing de
`CLAUDE.md`.

## Contexto

Hoy ningún agente del toolkit tiene mandato analítico. El `coder` implementa features de producto,
el `architect` es read-only sobre estructura, el `test-writer` solo escribe tests. Un EDA es
iterativo por naturaleza —correr un corte, mirarlo, decidir el siguiente— y hacerlo desde el agente
principal llena el contexto de la conversación con salidas de pandas.

HANK-ADR-015 define la frontera: el agente escribe artefactos de análisis, nunca código de producto. Si
un hallazgo exige tocar `src/chatbot/**`, se detiene y lo reporta para capturarlo como ticket
(`backlog-rule.md`).

Se ubica a nivel usuario, como `cost-monitor`, porque la capacidad de EDA es del toolkit y no de
este proyecto.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

Ninguna. (Se beneficia de HANK-TECH-065/066, pero puede crearse en paralelo.)

## Tareas

- [ ] Crear `~/.claude/agents/data-analyst.md` con frontmatter según la convención del proyecto
      (`frontmatter-rule.md`): `name`, `description`, `model: inherit`, `tools: Read, Glob, Grep,
      Bash, Write, Edit`, `maxTurns: 40`, `domain: agents`, `type: agent`.
- [ ] Cuerpo del agente:
  - **Rol**: especialista en análisis exploratorio de datos con pandas/matplotlib.
  - **Método**: cuantificar antes de afirmar; distinguir hallazgo de anécdota; traducir cada
    hallazgo a su consecuencia para quien consume los datos; preferir el perfilador determinista
    (HANK-TECH-065) antes que cortes ad hoc.
  - **Frontera de escritura**, explícita: escribe `docs/eda/**` y los scripts de
    análisis (`eda*.py`, tanto del proyecto como user-level); **no toca** el código de producto
    (`src/chatbot`, `app.py`), la suite de tests, ni tickets o ADRs.
  - **Al terminar**: informe con hallazgos priorizados; si hay trabajo derivado, reportarlo para
    que Main lo capture al backlog, sin crearlo por su cuenta.
- [ ] Registrar en `CLAUDE.md`: fila en la tabla de routing y sección propia en "Reglas por tipo",
      con la frontera vs `coder` y vs `architect`, y los activadores explícitos:
      "hacé un EDA de", "analizá el dataset", "perfilá el CSV", `/eda`.
- [ ] Regenerar el mapa del sistema (`system_map.py`) para que el agente aparezca en él.

## Criterios de aceptación

- El agente aparece en la lista de agentes disponibles de una sesión nueva.
- Delegarle una consigna de prueba sobre un CSV chico devuelve un análisis, no un cambio de
  código.
- La frontera de escritura está escrita tanto en el cuerpo del agente como en `CLAUDE.md`.
- `docs/diagrams/system_map.json` incluye `data-analyst` tras regenerar el mapa.

## Validación esperada

```bash
grep -n "data-analyst" ~/.claude/agents/data-analyst.md CLAUDE.md
python3 "${PROJECT_ROOT}"/scripts/system_map.py
grep -c "data-analyst" docs/diagrams/system_map.json
```

## Fuera de alcance

- Implementar el perfilador (HANK-TECH-065) o la skill (HANK-TECH-066).
- Correr el EDA del dataset (HANK-TECH-068).
- Cualquier cambio en código de producto.

## Tickets relacionados

- Bloquea: HANK-TECH-068. Relacionado: HANK-TECH-066.
- Decisiones: HANK-ADR-015.
- Reutilización posterior prevista: HANK-TECH-064 (evaluación del retrieval), HANK-TECH-056 (evaluación
  manual de QA).
