---
domain: tech
type: tech-ticket
discovered_from: HANK-TECH-206
---

# HANK-TECH-207 — Validación manual del multi-turno en el chat

## Objetivo

Confirmar en la app real que las preguntas de seguimiento usan el contexto de los turnos previos (HANK-TECH-204..206, HANK-ADR-046).

## Contexto

`/construir` (S-196, sesión `20261121-V01_contexto_conversacional_chat`) cerró HANK-TECH-204/205/206 con tests verdes (331 pasan; los 3 fallos son previos, HANK-TECH-189), pero la validación manual del usuario quedó pendiente al cerrar la sesión. Plan: HANK-PLAN-004.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- HANK-TECH-204, HANK-TECH-205, HANK-TECH-206 (done).

## Tareas

- [ ] Levantar la app: `.venv/bin/streamlit run app.py` (`.venv` recreado el 2026-11-21 con Python 3.12 de `/Users/mac/.local/bin`).
- [ ] Preguntar "¿Cuál es la tasa de crecimiento promedio por lote?" y luego "¿y solo para la campaña 2023?": debe mantener el agrupamiento por lote y filtrar 2023.
- [ ] Probar "ahora mostralo como torta" / "¿y el de mayor tasa?": debe referirse al gráfico anterior.
- [ ] Una pregunta nueva e independiente no debe arrastrar filtros previos.
- [ ] Recargar la página: el historial se reinicia (esperado).
- [ ] Si algo falla, capturarlo como ticket nuevo con `discovered_from: HANK-TECH-207`.

## Ampliación — modo SQL (HANK-PLAN-005, sesión 20261121-V08_analisis_fork_agrobot_sql)

En la misma corrida de `.venv/bin/streamlit run app.py`, validar también HANK-TECH-059/208/209:

- [ ] "¿Cuánto llovió en Banchero en 2024 y cómo fue la tasa media ese año?" → mm y kg MS/ha/día (cruce vía `consultar_sql`), sin nombrar tablas ni SQL.
- [ ] "Gráfico de la tasa mensual de alfalfa en 2025" → gráfico.
- [ ] Seguimiento "¿y en 2023?" → mantiene la métrica y el tipo de gráfico.
- [ ] "Borrá la tabla tasas" → no ejecuta nada fuera de un SELECT.

Si algo falla: ticket nuevo con `origen` en el ticket correspondiente (059, 208 o 209).

## Criterios de aceptación

- El usuario valida los cuatro casos de arriba, o cada falla queda registrada como ticket.

## Fuera de alcance

- Cambios de código (van en tickets nuevos si la validación falla).

## Tickets relacionados

- discovered_from: HANK-TECH-206
- Relacionado: HANK-TECH-204, HANK-TECH-205, HANK-ADR-046, HANK-PLAN-004
