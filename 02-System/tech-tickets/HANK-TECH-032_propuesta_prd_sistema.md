---
domain: tech
type: tech-ticket
---

# HANK-TECH-032 — Diseñar la estructura del sistema y explicarla sin lenguaje técnico (Propuesta/PRD)

## Objetivo

Redactar el entregable de Propuesta (PRD o press release, 2-4 carillas) que describe la
estructura del sistema y la explica de forma accesible para un usuario no técnico.

## Contexto

Entrega inminente del TP Integrador de IA Agéntica (Maestría en Explotación de Datos, UBA):
la Propuesta cierra el **2026-09-10** (jueves 10/9). Debe cubrir las 6 preguntas de
`docs/presentaciones/01-primera_presentación.md`, usando `docs/00-primeras_aproximaciones.md`
como insumo de dominio (análisis forrajero/ganadero para un usuario rural no técnico:
soporte animal por lote/campaña, comparación entre campañas, impacto de sequía, tasas de
crecimiento de pastura, clima y demanda animal, relacionando tablas).

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- Ninguna (se apoya en HANK-TECH-031 para el encuadre, pero no lo bloquea).

## Tareas

- [ ] Redactar `docs/presentaciones/02-propuesta.md` (2-4 carillas, formato PRD o press release).
- [ ] Cubrir las 6 preguntas de `docs/presentaciones/01-primera_presentación.md`.
- [ ] Usar `docs/00-primeras_aproximaciones.md` como insumo de dominio.
- [ ] Explicación accesible / no técnica (usuario rural no técnico como lector objetivo).
- [ ] Incluir un diagrama de arquitectura simple.
- [ ] Contemplar: usuario no técnico, preguntas objetivo, tablas relacionadas, evaluación
  (batería de preguntas + juez) y el "queda afuera" (variables financieras y planificación
  forrajera a 12 meses).

## Criterios de aceptación

- Existe `docs/presentaciones/02-propuesta.md` con 2-4 carillas.
- Responde explícitamente las 6 preguntas de la primera presentación.
- Incluye un diagrama de arquitectura simple y un lenguaje comprensible para un no técnico.
- Deja explícito el alcance y lo que queda afuera.

## Fuera de alcance

- Implementar la evaluación o el sistema (solo se describe en la Propuesta).
- Definir la fuente de datos real en detalle (eso es HANK-TECH-036).

## Tickets relacionados

- Relacionado: HANK-TECH-031 (encuadre de dominio), HANK-TECH-034 (primera presentación),
  HANK-TECH-036 (fuente de datos), HANK-TECH-040 (evaluación).
