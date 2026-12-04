---
domain: tech
type: tech-ticket
---

# HANK-TECH-190 — Marcar obsoletas las preguntas normalizadas de ronda 2 del golden set

## Objetivo

Evitar que una corrida `--todas` del golden set ejecute preguntas que nombran campos inexistentes en el dataset actual.

## Contexto

Con HANK-ADR-041 el dataset pasó a `tasas_crecimiento_tapalqueii.csv` y los campos de la ronda 2 normalizada (`M022`, `M024`, ... — Montenegro, etc.) ya no existen. `run-auditoria.sh --correr --todas` las correría y todas fallarían por dato ausente, contaminando FALTANTES.

Origen: discovered_from: HANK-TECH-187 (sesion:20261027-V01_ronda3_preguntas_tasas_crecimiento).

## Prioridad

`P3 — Mejora futura`

## Dependencias

Ninguna

## Tareas

- [ ] Mecanismo existente para excluirlas (tag / `huerfana` / estado) en `preguntas_modelo.py` sin borrar la historia.
- [ ] `run_modelo.py --todas` las omite.
- [ ] Entrada en CHANGELOG.md → [Sin publicar] → ### Fixed

## Criterios de aceptación

- Las entradas normalizadas de ronda 2 quedan excluidas de `--todas` y `--pendientes`; sus auditorías históricas se conservan.

## Fuera de alcance

Re-correr auditorías o preguntas.
