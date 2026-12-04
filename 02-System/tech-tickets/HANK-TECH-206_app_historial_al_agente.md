---
domain: tech
type: tech-ticket
---

# HANK-TECH-206 — El chat Streamlit pasa el historial al agente; actualizar alcance en CLAUDE.md

## Objetivo

Que cada consulta del chat llegue al agente con los turnos previos de la sesión del navegador, y que `CLAUDE.md` refleje el nuevo alcance.

## Contexto

`app.py` guarda el historial en `st.session_state.history` solo para mostrarlo. HANK-TECH-204 cambia `answer()` para aceptar `history` y devolver `(fig, text, tool_call)`. HANK-ADR-046 habilita el multi-turno básico, que `CLAUDE.md` hoy lista como fuera de alcance ("memoria conversacional avanzada"). Plan: HANK-PLAN-004.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- HANK-TECH-204 (nueva firma y retorno de `answer`).

## Tareas

- [ ] En `app.py`: `fig, text, tool_call = answer(query, df, schema, history=st.session_state.history)`.
- [ ] Guardar `tool_call` en cada item que se agrega al historial (con y sin gráfico).
- [ ] Turnos fallidos siguen sin agregarse (los pares quedan alternados).
- [ ] `CLAUDE.md` → "Objetivo del proyecto": agregar en Alcance (MVP) "Multi-turno dentro de la sesión del navegador (últimos 5 turnos, HANK-ADR-046)" y aclarar en "Fuera de alcance" que se excluye la persistencia del historial entre sesiones.
- [ ] Entrada en CHANGELOG.md → [Sin publicar] → ### Added

## Criterios de aceptación

- Una segunda pregunta en el chat ("¿y solo para 2023?") se envía al agente con el turno previo (verificable con mock de `answer` o manualmente).
- Los items de `st.session_state.history` incluyen `tool_call`.
- `CLAUDE.md` refleja el alcance citando HANK-ADR-046.
- `python -m pytest -q` pasa.

## Precisiones de la revisión

- Verificado en `app.py`: import de `answer` en la línea 9; init del historial en la 38; la llamada `fig, text = answer(query, df, schema)` en la 72; los dos `append` al historial en la 85 (sin gráfico) y en la 95 (con gráfico). Los turnos con error no hacen `append`, así que los pares quedan alternados sin cambios extra.
- `history=st.session_state.history` se pasa en la línea 72, antes del `append` del turno actual: la consulta en curso no se duplica en el historial. No copiar ni filtrar la lista en `app.py`; el truncado a 5 turnos y el descarte de `img_bytes` los hace `answer()` (HANK-TECH-204).
- Formato del item: `{"query", "img_bytes", "text", "tool_call"}`, con `tool_call` tal como lo devuelve `answer()` (`{"name", "input"}` o `None`). El render del historial (líneas 40-46) no usa `tool_call`, así que no cambia.
- No hay tests de `app.py` (ningún `AppTest` ni import de `app` en `tests/`). El primer criterio se verifica a mano (ver "Verificación" de HANK-PLAN-004); este ticket no agrega un test de UI.
- `CLAUDE.md`: el bloque a editar es "Alcance (MVP)" (líneas 20-25) y "Fuera de alcance por ahora" (líneas 27-28), que hoy dice "memoria conversacional avanzada". Reemplazarlo por "persistencia del historial entre sesiones / memoria conversacional avanzada". No tocar el resto del bloque: la línea "Un solo archivo CSV" y "múltiples datasets" quedaron desactualizadas por HANK-PLAN-002, pero eso está fuera de alcance de este ticket.
- Ventana de rotura (ver HANK-TECH-204): mientras este ticket no cierre, `app.py:72` falla por el tercer valor de retorno. Por eso es la ola 2 inmediata.

## Fuera de alcance

- Persistir el historial entre recargas; botón "nueva conversación".
- Actualizar en `CLAUDE.md` la mención a un solo CSV o a múltiples datasets (desfase de HANK-PLAN-002).

## Tickets relacionados

- Depende de: HANK-TECH-204
- Relacionado: HANK-TECH-205, HANK-TECH-026, HANK-ADR-046, HANK-PLAN-004
