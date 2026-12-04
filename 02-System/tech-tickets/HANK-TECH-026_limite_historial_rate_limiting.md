---
domain: tech
type: tech-ticket
discovered_from: sanity-2026-09-03
---

# HANK-TECH-026 — Límite de tamaño del historial en `st.session_state` (+ rate limiting)

## Objetivo

Acotar el crecimiento del historial en memoria para evitar presión de memoria / DoS en un
despliegue compartido.

## Contexto

> **Fuera de scope MVP actual; relevante solo ante despliegue en servidor / multi-usuario.**
> El MVP excluye despliegue y multi-usuario. Aplica solo a un futuro despliegue; no debe
> leerse como trabajo inmediato.

`app.py:76` acumula `img_bytes` (PNGs completos) en `st.session_state` sin cap. En un
despliegue compartido esto genera presión de memoria y es un vector de DoS.

Descubierto por el sanity-auditor el 2026-09-03.

## Prioridad

`P3 — Mejora futura`

## Dependencias

- Ninguna.

## Tareas

- [ ] Capear el historial a N entradas (descartar las más antiguas al superar el límite).
- [ ] Considerar rate limiting por sesión.

## Criterios de aceptación

- El historial en `session_state` no crece de forma ilimitada; se acota a N entradas.

## Fuera de alcance

- Persistencia del historial entre sesiones.

## Tickets relacionados

- discovered_from: sanity-2026-09-03
- Relacionado: HANK-TECH-025 (aislar `output/`).
