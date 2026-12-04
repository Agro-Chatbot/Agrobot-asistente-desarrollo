---
domain: tech
type: tech-ticket
discovered_from: sesion:20261204-V01_comparar_agrobot_vs_repo_daniel
---

# HANK-TECH-221 — Barreras del agente en modo SQL

## Objetivo

Cerrar cuatro modos de falla del loop SQL de `agent.py` (`_sql_loop`).

## Contexto

Referencia de implementación: https://github.com/danielkolod/AgroBot-Hank (fork que ya lo resolvió): `src/chatbot/sql_agent.py` (`_without_filters`, el paso final forzado a texto, el
reintento de `_explain`) y la validación de SQL en `warehouse.py`.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- Ninguna.

## Tareas

- [ ] Rechazar el SQL que suma `"Kg MS ha/día"` con un mensaje que explique que es una tasa y guíe
      a `AVG` (par en modo SQL de la guarda pandas de HANK-TECH-072).
- [ ] En modo SQL, las tools de gráfico no exponen parámetros de filtro (el filtro ya va en la consulta).
- [ ] El último paso (`MAX_STEPS`) fuerza respuesta en texto (sin tools).
- [ ] Si la explicación llega vacía, reintentar una vez.
- [ ] Entrada en `CHANGELOG.md`.

## Criterios de aceptación

- Un test por barrera (mock del cliente).
- `pytest` completo pasa.

## Fuera de alcance

- La guarda de `_aggregate` en modo pandas (HANK-TECH-072).

## Tickets relacionados

- Relacionado: HANK-TECH-072, HANK-TECH-219.
