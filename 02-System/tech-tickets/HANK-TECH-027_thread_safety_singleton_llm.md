---
domain: tech
type: tech-ticket
discovered_from: sanity-2026-09-03
---

# HANK-TECH-027 — Thread-safety del singleton en `llm.py` (o documentar la limitación)

## Objetivo

Evitar una condición de carrera en la inicialización lazy del cliente Anthropic si el proyecto
llega a correr con concurrencia, o dejar documentada la limitación.

## Contexto

> **Fuera de scope MVP actual; relevante solo ante despliegue en servidor / multi-usuario.**
> El MVP excluye despliegue y multi-usuario. Aplica solo a un futuro despliegue; no debe
> leerse como trabajo inmediato.

`llm.py` (`get_client`) hace inicialización lazy del singleton sin lock. En Streamlit
single-proceso es aceptable; ante concurrencia (múltiples threads/procesos) hay riesgo de
carrera en la construcción del cliente.

Descubierto por el sanity-auditor el 2026-09-03.

## Prioridad

`P3 — Mejora futura`

## Dependencias

- Ninguna.

## Tareas

- [ ] Proteger la inicialización lazy con un lock, o
- [ ] Documentar explícitamente que el singleton asume ejecución single-proceso.

## Criterios de aceptación

- La inicialización del cliente es segura ante concurrencia, o la limitación queda documentada.

## Fuera de alcance

- Rediseñar la gestión del cliente para un modelo multi-proceso.

## Tickets relacionados

- discovered_from: sanity-2026-09-03
