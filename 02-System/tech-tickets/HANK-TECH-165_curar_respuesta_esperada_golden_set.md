---
domain: tech
type: tech-ticket
discovered_from: 20260914-V01_workflow_auditoria_y_chatbot_template
---

# HANK-TECH-165 — Curar `respuesta_esperada` del golden set (68 entradas)

## Objetivo

Llevar las 68 entradas de `docs/preguntas/modelo/preguntas_modelo.json` de `migrada` (48) /
`sin_curar` (20) a `curada`, partiendo de la `propuesta_respuesta_esperada` que el auditor dejó en
cada boleta de `docs/preguntas/auditoria/auditoria.json`.

## Contexto

`respuesta_esperada` es la rúbrica `{resumen, debe_incluir[], no_debe[], salvedades[]}` definida en
HANK-ADR-024. Hoy **ninguna entrada tiene `resumen`**: el auditor juzgó las 68 preguntas contra la
rúbrica de dominio, no contra una expectativa curada. HANK-TECH-132 registró que las propuestas del
auditor son un buen punto de partida pero **no son aptas para copiar-pegar directo**.

Requiere juicio de dominio pregunta por pregunta (68 ítems): es trabajo humano asistido, no
automatizable.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- HANK-TECH-164 — **bloqueante**: la corrida de verificación debe usar la misma verdad de referencia que
  la línea de base. Recién después se cura.

## Tareas

1. Extraer de `auditoria.json` las `propuesta_respuesta_esperada` no nulas, agrupadas por pregunta.
2. Revisarlas con criterio de dominio y editarlas (unidades del productor, accionabilidad,
   salvedades obligatorias de HANK-ADR-010).
3. Persistir vía `scripts/preguntas_modelo.py` (nunca editando el JSON a mano) y pasar cada entrada
   a `estado_curacion: curada`.
4. Regenerar `PREGUNTAS_MODELO.md` con `render`.

## Criterios de aceptación

- `python3 -c "import json;d=json.load(open('docs/preguntas/modelo/preguntas_modelo.json'));from collections import Counter;print(Counter(p['estado_curacion'] for p in d['preguntas']))"` → `curada: 68`.
- Ninguna entrada con `respuesta_esperada.resumen` vacío.
- `.venv/bin/pytest -q` verde.

## Fuera de alcance

- Cambiar las preguntas del golden set o agregar nuevas (eso es la skill `generar-preguntas-modelo`).
- Re-correr la auditoría.

## Tickets relacionados

- Depende de: HANK-TECH-164. Relacionado: HANK-ADR-024, HANK-TECH-124, HANK-TECH-132.
