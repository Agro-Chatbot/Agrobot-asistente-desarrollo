---
domain: tech
type: tech-ticket
---

# HANK-TECH-197 — Curar el golden set: preguntas de lluvia que esperan `no_tool`

## Objetivo

Actualizar las entradas del golden set (`docs/preguntas/modelo/preguntas_modelo.json`) y su auditoría cuya expectativa depende de que no hubiera datos de lluvia (HANK-ADR-033, ahora supersedida por HANK-ADR-044).

## Contexto

Detectado en HANK-PLAN-002. Hay ~38 menciones de lluvia/precipitación/mm en el golden set y la clave `columna-lluvia` en la auditoría. Con el dataset de precipitaciones esas preguntas pasan a tener tool call esperada.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- HANK-TECH-194
- HANK-TECH-195

## Tareas

- [ ] Listar las entradas afectadas (`tool_esperada`/`expectativa_preregistrada`/`respuesta_esperada`) vía `scripts/preguntas_modelo.py`, sin editar el JSON a mano.
- [ ] Proponer al usuario la expectativa nueva por entrada.
- [ ] Entrada en CHANGELOG.md → [Sin publicar] → ### Changed

## Criterios de aceptación

A definir en el refinamiento.

## Fuera de alcance

Re-correr rondas completas.

## Tickets relacionados

- Plan: `02-System/plans/HANK-PLAN-002_dataset_precipitaciones.md` (origen: sesion:20261103-V01_agregar_csv_precipitaciones)
- ADR: HANK-ADR-044 (supersede HANK-ADR-033)
- discovered_from: HANK-PLAN-002
