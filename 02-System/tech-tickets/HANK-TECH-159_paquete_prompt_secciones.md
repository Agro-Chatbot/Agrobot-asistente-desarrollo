---
domain: tech
type: tech-ticket
discovered_from: 20260914-V01_workflow_auditoria_y_chatbot_template
---

# HANK-TECH-159 — Paquete `src/chatbot/prompt/`: extraer `_system_prompt` en secciones por archivo

## Objetivo

Convertir el system prompt de un string monolítico en `src/chatbot/agent.py` a un paquete
`src/chatbot/prompt/` con un módulo por sección, **sin cambiar el texto resultante**, para que los
tickets de refinamiento puedan editar secciones distintas en paralelo.

## Contexto

Decisión: **HANK-ADR-032** (`02-System/decisions/HANK-ADR-032_prompt_paquete_secciones.md`). Hoy
`agent._system_prompt(schema)` (líneas 13-42 de `src/chatbot/agent.py`) es una f-string de ~40
líneas con cuatro bloques: rol + esquema, "Columnas derivadas disponibles", "## Parámetros de
filtrado disponibles en todas las tools" y "## Tool soporte_animal". Dieciséis tickets del backlog
necesitan ampliarla; como archivo único, `run-parallel.sh` los serializa y dos coders concurrentes
se pisan.

Es un **refactor sin cambio de comportamiento**: el string que produce `_system_prompt(schema)` al
terminar debe ser equivalente al actual (mismo contenido y mismo orden; se toleran diferencias de
espaciado entre bloques si los tests lo reflejan).

- **Origen:** refinamiento de las capacidades faltantes de la auditoría `20260914-185756`
  (sesión `20260914-V01_workflow_auditoria_y_chatbot_template`, 2026-09-15).
- **Esfuerzo estimado:** M.
- **`writes`:** `src/chatbot/prompt/__init__.py`, `src/chatbot/prompt/base.py`, `src/chatbot/prompt/temporal.py`, `src/chatbot/prompt/valores.py`, `src/chatbot/prompt/filtros.py`, `src/chatbot/prompt/recursos.py`, `src/chatbot/prompt/graficos.py`, `src/chatbot/prompt/soporte.py`, `src/chatbot/prompt/ganaderia.py`, `src/chatbot/prompt/clima.py`, `src/chatbot/prompt/limites.py`, `src/chatbot/agent.py`, `tests/test_prompt.py`, `CHANGELOG.md`.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

Ninguna (HANK-ADR-032 ya aceptada).

## Tareas

1. Crear `src/chatbot/prompt/` con once módulos. Cada módulo de sección expone una constante
   `SECCION: str` (vacía `""` si todavía no tiene contenido):
   - `base.py` — rol del asistente + el bloque del esquema (recibe el `schema`; ver punto 2).
   - `temporal.py` — el bloque actual "Columnas derivadas disponibles" (`Anio`, `Estacion`).
   - `filtros.py` — el bloque actual "## Parámetros de filtrado disponibles en todas las tools".
   - `soporte.py` — el bloque actual "## Tool soporte_animal".
   - `valores.py`, `recursos.py`, `graficos.py`, `ganaderia.py`, `clima.py`, `limites.py` — creados
     con `SECCION = ""` y un comentario que nombre al ticket que los va a llenar
     (HANK-TECH-151, HANK-TECH-123, HANK-TECH-153/119/122, HANK-TECH-155, HANK-TECH-150, HANK-TECH-149 respectivamente).
2. `prompt/__init__.py` expone `system_prompt(schema: str) -> str`: arma el texto concatenando, en
   **orden fijo**, `base` (que interpola el `schema`), `temporal`, `valores`, `filtros`, `recursos`,
   `graficos`, `soporte`, `ganaderia`, `clima`, `limites`, omitiendo las secciones vacías y
   separando con una línea en blanco. Exponer también `SECCIONES` (tupla con los nombres en orden)
   para que el test de contrato la use.
3. `agent._system_prompt(schema)` pasa a ser un delegador de una línea
   (`return prompt.system_prompt(schema)`); no cambian `answer`, `answer_trace` ni `_explain`.
4. `tests/test_prompt.py` nuevo: (a) `system_prompt("MI_ESQUEMA")` contiene `MI_ESQUEMA`,
   "Columnas derivadas", "Parámetros de filtrado" y "soporte_animal"; (b) el orden de aparición de
   las secciones no vacías coincide con `SECCIONES`; (c) una sección vacía no deja líneas en blanco
   de más (assert de que no hay tres saltos de línea seguidos); (d) `agent._system_prompt` y
   `prompt.system_prompt` devuelven exactamente lo mismo.
5. `.venv/bin/pytest -q` y `python -m compileall src`; entrada en `CHANGELOG.md`.

## Criterios de aceptación

- `ls src/chatbot/prompt/*.py | wc -l` = 11.
- `.venv/bin/python -c "from chatbot.agent import _system_prompt; s=_system_prompt('X'); assert 'X' in s and 'Columnas derivadas' in s and 'soporte_animal' in s and 'Parámetros de filtrado' in s; print('ok')"`.
- `grep -c "def _system_prompt" src/chatbot/agent.py` = 1 y su cuerpo tiene **como máximo 2 líneas**
  (`grep -A3 "def _system_prompt" src/chatbot/agent.py`).
- `.venv/bin/python -c "from chatbot.prompt import SECCIONES; assert SECCIONES[0]=='base' and 'limites' in SECCIONES; print(len(SECCIONES))"` → `10`.
- `.venv/bin/pytest -q` verde; `python -m compileall src` en 0; entrada en `CHANGELOG.md` con `HANK-TECH-159`.

## Fuera de alcance

- Agregar contenido nuevo al prompt (lo hacen HANK-TECH-148/149/150/151/153/155/123).
- Tocar `answer`, `answer_trace`, `_explain`, `charts.py` o `data.py`.
- Cargar las secciones desde archivos de texto o configuración: son módulos Python.

## Tickets relacionados

- Bloquea: HANK-TECH-148, HANK-TECH-149, HANK-TECH-150, HANK-TECH-151, HANK-TECH-155, HANK-TECH-123, HANK-TECH-162.
- Relacionado: HANK-ADR-032.

## Reglas comunes

- Agregar la entrada de este ticket en `CHANGELOG.md` bajo `## [Sin publicar]` (categoría que
  corresponda), en una línea, con el id del ticket. Otros tickets corren en paralelo y también
  escriben `CHANGELOG.md`: editar con `Edit` insertando la línea, sin reescribir el archivo entero.
- No modificar archivos fuera de la lista `writes` registrada para este ticket en
  `02-System/tickets.json`.
- `TEST_CMD=.venv/bin/pytest -q`; `BUILD_CMD=python -m compileall src`. Ambos deben salir 0 al
  terminar.
- **No invocar `claude` ni la API de Anthropic durante la implementación**: los tests corren sin
  red. La verificación contra las preguntas `M0xx` del golden set se concentra en HANK-TECH-164.

