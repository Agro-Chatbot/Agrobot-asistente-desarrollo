---
domain: tech
type: tech-ticket
---

# HANK-TECH-039 — Logging de preguntas del usuario + armar 20 FAQ

## Objetivo

Registrar (tipo logs) las preguntas que hace el usuario y, a partir de ellas, construir un set de
20 FAQ representativas del dominio.

## Contexto

`docs/00-primeras_aproximaciones.md` lo marca explícitamente como próximo paso: "registrar tipo
logs las preguntas hechas por el usuario y armar las 20 FAQ". Sirve tanto para entender el uso real
como para armar una batería de evaluación (ver HANK-TECH-040) y para observabilidad (traza de uso).

## Prioridad

`P3 — Mejora futura`

## Dependencias

- Ninguna.

## Tareas

- [ ] Registrar cada consulta del usuario en un log (timestamp + texto), sin exponer datos
  sensibles.
- [ ] A partir de los logs (o del anteproyecto), consolidar un set de 20 FAQ del dominio
  forrajero/ganadero.
- [ ] Documentar dónde viven los logs y las FAQ (ej. `docs/faq.md`).

## Criterios de aceptación

- Las consultas del usuario quedan registradas de forma consultable.
- Existe un documento con 20 FAQ del dominio.

## Fuera de alcance

- Dashboards de observabilidad o análisis avanzado de los logs.

## Tickets relacionados

- Deriva de `docs/00-primeras_aproximaciones.md`.
- Relacionado: HANK-TECH-040 (evaluación con batería de preguntas).
