---
domain: tech
type: tech-ticket
discovered_from: sesion:20261204-V01_comparar_agrobot_vs_repo_daniel
---

# HANK-TECH-219 — Benchmark con corrector (referencia SQL + veredictos)

## Objetivo

Medir la calidad del agente contra respuestas de referencia calculadas con SQL directo, con
veredicto por pregunta y costo en tokens, para comparar versiones con números y no a ojo.

## Contexto

El golden set actual (`docs/preguntas/modelo/preguntas_modelo.json`) no tiene una referencia
calculada ni veredicto automático. El fork de Daniel ya tiene el circuito completo y lo usó
para elegir entre variantes (`docs/informe_evolucion_y_evaluacion.md` de su repo: 33/46
coincidencias del modo SQL contra 13/46 del prototipo con tools fijas).
Referencia de implementación: https://github.com/danielkolod/AgroBot-Hank (fork que ya lo resolvió): `scripts/eval/referencia_claude.py`, `scripts/eval/comparar_benchmark.py`,
`scripts/eval/preguntas.txt`, `scripts/eval_preguntas.py`.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- Ninguna.

## Tareas

- [ ] Portar las 46 preguntas (`preguntas.txt`) y el cálculo de referencia por SQL directo.
- [ ] Runner que corra el agente actual sobre las preguntas y guarde SQL ejecutado, respuesta,
      gráfico y tokens por pregunta en `output/eval/<corrida>/`.
- [ ] Comparador: veredicto `Coincide | Parcial | Difiere` por pregunta, columna vacía para la
      verificación de la agrónoma, `informe_comparado.md` + CSV + Excel.
- [ ] Entrada en `CHANGELOG.md`.

## Criterios de aceptación

- Una corrida completa sobre el agente actual genera el informe con veredicto y tokens por pregunta.
- El cálculo de referencia no llama al LLM.

## Fuera de alcance

- Las variantes V1/V2/V3 del fork y el router mixto.
- Los veredictos de la agrónoma (se cargan a mano en la columna).

## Tickets relacionados

- Relacionado: HANK-TECH-221 (las barreras se validan con este benchmark).
