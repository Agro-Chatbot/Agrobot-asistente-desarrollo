---
domain: tech
type: tech-ticket
---

# HANK-TECH-205 — Sección de prompt para interpretar seguimientos

## Objetivo

Que el system prompt le indique al agente cómo usar los turnos previos de la conversación para resolver preguntas de seguimiento.

## Contexto

Con multi-turno (HANK-TECH-204, HANK-ADR-046) el agente recibe turnos previos como texto con una línea `[Gráfico generado: <tool> · params]`. Sin instrucción explícita puede ignorarlos o arrastrar filtros que el usuario ya cambió. El prompt está armado por secciones en `src/chatbot/prompt/` (HANK-ADR-032). Plan: HANK-PLAN-004.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- Ninguna.

## Tareas

- [ ] Crear `src/chatbot/prompt/conversacion.py` con `SECCION` (mismo patrón que `limites.py`), título `## Preguntas de seguimiento`, con reglas:
  - los mensajes previos son turnos anteriores de la misma conversación; la línea `[Gráfico generado: ...]` indica la tool y parámetros usados;
  - ante referencias ("eso", "y en 2023", "ahora por lote", "lo mismo pero..."), partir de los parámetros del último gráfico y cambiar solo lo que el usuario cambia;
  - si la pregunta es nueva e independiente, no arrastrar filtros previos;
  - si la referencia es ambigua, pedir aclaración sin llamar a ninguna tool;
  - los datos siempre salen de una tool call nueva, nunca de números de turnos previos.
- [ ] Sumarla en `system_prompt()` de `src/chatbot/prompt/__init__.py` (antes de `limites`) y en cualquier lista de secciones que use el test de orden.
- [ ] Test en `tests/test_prompt.py`: el texto incluye "Preguntas de seguimiento"; actualizar el test de orden de secciones si corresponde.
- [ ] Entrada en CHANGELOG.md → [Sin publicar] → ### Added

## Criterios de aceptación

- `prompt.system_prompt(schema)` contiene la sección de seguimientos.
- `python -m pytest -q tests/test_prompt.py` pasa.

## Fuera de alcance

- Cambios en `agent.py` o `app.py`.

## Tickets relacionados

- Relacionado: HANK-TECH-204, HANK-TECH-206, HANK-ADR-046, HANK-PLAN-004

## Precisiones de la revisión

- `src/chatbot/prompt/__init__.py` tiene tres puntos a tocar, no uno: el `from . import (...)` (agregar `conversacion` en orden alfabético), la tupla `SECCIONES` (agregar `"conversacion"` entre `"clima"` y `"limites"`) y la lista `partes` de `system_prompt()` (agregar `conversacion.SECCION` entre `clima.SECCION` y `limites.SECCION`). Las tres deben quedar en el mismo orden.
- `tests/test_prompt.py::test_orden_de_secciones_no_vacias_coincide_con_secciones` indexa `marcador_por_seccion[nombre]` para cada nombre de `prompt.SECCIONES`: si no se agrega la clave `"conversacion": "## Preguntas de seguimiento"` al dict, el test falla con `KeyError`. Agregarla (con marcador, no `None`, para que el orden quede verificado).
- Test nuevo sugerido: `test_conversacion_incluye_seccion_de_seguimientos` que verifique `"Preguntas de seguimiento"` y `"[Gráfico generado:"` en `prompt.system_prompt("MI_ESQUEMA")`, para que el formato de la línea de tool que arma HANK-TECH-204 quede nombrado en el prompt.
- `limites.py` confirmado como patrón (constante `SECCION`, docstring con el ticket de origen); `conversacion.py` no existe todavía. `test_secciones_vacias_no_dejan_lineas_en_blanco_de_mas` sigue aplicando: la `SECCION` no debe terminar en `\n`.
- Sin dependencia real con HANK-TECH-204 (solo comparte el formato literal `[Gráfico generado: <tool> · k=v, ...]`, fijado en HANK-ADR-046); `writes` y `depends_on` del registro quedan como estaban.
