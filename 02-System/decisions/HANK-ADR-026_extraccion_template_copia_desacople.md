---
domain: tech
type: decision
---

# HANK-ADR-026 — Estrategia de extracción del `chatbot_template`: copia + desacople en repo hermano, sin paquete compartido

## Estado

`Aceptada`

(El estado vive en `02-System/decisions.json`; acá se refleja para lectura.)

## Fecha

2026-09-14

## Contexto

Se quiere un `chatbot_template` exportable como repo (carpeta hermana
`~/Asistente/04-Proyectos/chatbot_template`, precedente `cyclops-template`) con el core agnóstico de UI.
El core actual (`src/chatbot/`, ~840 líneas) no importa Streamlit pero mezcla dominio forrajero
(`_system_prompt`, `soporte_animal`, `enrich_temporal`) y lleva `ui_theme.py` adentro. El proyecto
2026Q3_Chatbot está en evaluación activa (jurado, golden set) y otro plan escribe en él en paralelo.

## Opciones consideradas

### Opción A — Paquete `chatbot-core` compartido instalado en ambos repos

- Pros: una sola fuente.
- Contras: versionado de un paquete para dos consumidores; acopla el entregable del TP al template.

### Opción B — Copiar el core al template y desacoplarlo ahí; 2026Q3_Chatbot intacto

- Pros: el chatbot entregable no se re-valida; los tickets del template no colisionan con los del
  workflow de auditoría; el desacople se hace con libertad.
- Contras: duplicación temporal del core (~800 líneas).

### Opción C — Refactor in-place del proyecto actual y luego copiar

- Pros: sin duplicación.
- Contras: obliga a re-validar el chatbot entregable en medio de la evaluación; colisiona con
  `src/chatbot/agent.py` que el otro plan puede tocar.

## Decisión

Opción B. La unificación `answer`/`answer_trace` en `run()` se hace **solo en el template**; se ofrece
como backport opcional (HANK-TECH-144) cuando ambos planes cierren; HANK-TECH-143 verifica paridad numérica de
`summary` entre template y proyecto sobre `sample_forrajero.csv`.

## Consecuencias

- Positivas: aislamiento total entre los dos planes; el template puede evolucionar su API.
- Deuda / costo asumido: dos copias del core hasta el backport; divergencia posible.
- Habilita: HANK-ADR-027 (plugin de dominio) y HANK-ADR-028 (layout).

## Relacionadas

- Relacionada con: HANK-ADR-002, HANK-ADR-004, HANK-ADR-027, HANK-ADR-028, HANK-ADR-029; HANK-TECH-133, HANK-TECH-135, HANK-TECH-143, HANK-TECH-144.
