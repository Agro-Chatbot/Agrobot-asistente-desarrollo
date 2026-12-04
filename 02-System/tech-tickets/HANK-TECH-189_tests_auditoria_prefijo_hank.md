---
domain: tech
type: tech-ticket
---

# HANK-TECH-189 — Tests de auditoria_preguntas esperan IDs sin prefijo HANK-

## Objetivo

Que `tests/test_auditoria_preguntas.py` vuelva a pasar tras el renombre de prefijos.

## Contexto

Desde el renombre de IDs por proyecto (2026-10-15, sesión 20261015-V59_prefijo_ids_por_proyecto) fallan 3 tests: `test_faltantes_agrupa_por_clave_y_resuelve_ticket`, `test_registro_nuevo_siembra_ocho_claves` y `test_aplicar_mapeo_agrega_sin_pisar_seed` (`assert 'HANK-TECH-119' == 'TECH-119'`). El código ya devuelve el ID con prefijo; los tests quedaron con el literal viejo.

Origen: discovered_from: HANK-TECH-187 (sesion:20261027-V01_ronda3_preguntas_tasas_crecimiento).

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

Ninguna

## Tareas

- [ ] Actualizar los literales esperados a `HANK-TECH-NNN` (o derivarlos del seed).
- [ ] Entrada en CHANGELOG.md → [Sin publicar] → ### Fixed

## Criterios de aceptación

- `python3 -m pytest -q` sin fallos.

## Fuera de alcance

Re-correr auditorías o preguntas.
