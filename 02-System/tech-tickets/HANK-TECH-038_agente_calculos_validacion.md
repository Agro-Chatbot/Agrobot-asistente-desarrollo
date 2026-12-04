---
domain: tech
type: tech-ticket
---

# HANK-TECH-038 — Agente/tool de cálculos con validación de datos

## Objetivo

Incorporar una capacidad de cálculo (soporte animal, raciones por lote) con validación de datos,
complementando la tool de graficado existente.

## Contexto

En `docs/00-primeras_aproximaciones.md` se identifican varios "agentes" deseados: uno que sepa
hacer cálculos (con formas de validación de datos), el que hace gráficos (ya existe), y tools para
conectarse con tablas externas. Este ticket cubre el de cálculos: convertir demanda animal y
equivalencias en respuestas cuantitativas (ej. cuántas raciones/animales soporta un lote), con
validación explícita de los datos de entrada.

## Prioridad

`P3 — Mejora futura`

## Dependencias

- HANK-TECH-037 (tablas relacionadas) — los cálculos de soporte animal dependen de las tablas de demanda
  y equivalencias.

## Tareas

- [ ] Definir las fórmulas de dominio (demanda de pasto vs. equivalencias animales → raciones/soporte).
- [ ] Implementar una tool/función de cálculo con validación de entradas (levantando errores
  legibles, estilo `ChartError`, que el agente pueda corregir).
- [ ] Integrarla al flujo del agente junto a las tools de graficado.

## Criterios de aceptación

- El agente puede responder una pregunta de cálculo (ej. soporte animal de un lote) con validación
  de datos y error legible ante entradas inválidas.

## Fuera de alcance

- Ejecutar código generado por el LLM (se mantiene la decisión de tools predefinidas, HANK-ADR-002).

## Tickets relacionados

- Deriva de `docs/00-primeras_aproximaciones.md`.
- Depende de HANK-TECH-037. Relacionado: HANK-TECH-032 (propuesta).
