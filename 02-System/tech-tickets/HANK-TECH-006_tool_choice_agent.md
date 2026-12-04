---
domain: tech
type: tech-ticket
discovered_from: sanity-2026-09-03
---

# HANK-TECH-006 — Quitar `tools=` de la llamada de `_explain` en `agent.py`

## Objetivo

Eliminar el argumento `tools=tool_schemas()` de la llamada al SDK dentro de `_explain`,
ya que con `tool_choice={"type": "none"}` ese parámetro infla el prompt sin aportar nada
y hace más costosa cada explicación.

## Contexto

`src/chatbot/agent.py:88` llama a `client.messages.create(...)` con `tools=tool_schemas()`
y `tool_choice={"type": "none"}`. Con `tool_choice="none"` el modelo nunca puede emitir
`tool_use`, así que enviar el esquema de tools es ruido puro: aumenta el token count del
prompt de explicación sin ningún beneficio.

La parte de `tool_choice={"type": "any"}` en `answer()` fue implementada en una iteración
anterior y está correcta. Solo resta limpiar `_explain`.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- Ninguna.

## Alcance

Modificar únicamente la llamada en `_explain` (`src/chatbot/agent.py`, líneas 84-91):
eliminar el argumento `tools=tool_schemas()`. Sin cambios en `answer()`, `charts.py` ni
ningún otro módulo.

## Tareas

- [ ] En `src/chatbot/agent.py`, en la función `_explain`, eliminar `tools=tool_schemas()`
      de la llamada a `client.messages.create` (línea 88).
- [ ] Confirmar que `_explain` sigue importando correctamente (si `tool_schemas` quedara
      sin usarse, el import puede simplificarse, pero solo si no hay otro uso en el módulo).
- [ ] Correr los tests existentes (`pytest -q`) para verificar que no hay regresiones.

## Criterios de aceptación

- `src/chatbot/agent.py` ya no pasa `tools=` en la llamada de `_explain`.
- `_explain` devuelve texto no vacío ante una respuesta normal del SDK (comportamiento
  existente no cambia).
- `pytest -q` pasa sin nuevas fallas.

## Validación esperada

```bash
grep "tools=tool_schemas" src/chatbot/agent.py
# debe retornar una sola línea (la de answer()), no dos
```

## Fuera de alcance

- Cambios en la selección o definición de las tools de graficado.
- El comportamiento de `tool_choice` en `answer()` (ya correcto).
- Tests nuevos para esta función (ver HANK-TECH-011).
