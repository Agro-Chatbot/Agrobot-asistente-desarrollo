---
domain: tech
type: tech-ticket
discovered_from: sanity-2026-09-03
---

# HANK-TECH-025 — Aislar `output/` por sesión o trabajar solo en memoria

## Objetivo

Evitar que el archivo de salida global `output/ultimo_grafico.png` filtre gráficos entre
sesiones en un escenario multi-usuario.

## Contexto

> **Fuera de scope MVP actual; relevante solo ante despliegue en servidor / multi-usuario.**
> El MVP excluye despliegue y multi-usuario. Aplica solo a un futuro despliegue; no debe
> leerse como trabajo inmediato.

`app.py:69-70` sobreescribe `output/ultimo_grafico.png` global en cada consulta. En
multi-usuario, un usuario podría ver el render de otro. Ya existe el buffer `io.BytesIO` en
memoria (HANK-TECH-008), que hace innecesario el archivo global.

Descubierto por el sanity-auditor el 2026-09-03.

## Prioridad

`P3 — Mejora futura`

## Dependencias

- Ninguna.

## Tareas

- [ ] Trabajar solo con el buffer en memoria (`io.BytesIO`) y no escribir el PNG global, o
- [ ] Aislar el archivo de salida por sesión (nombre único por `session_id`).

## Criterios de aceptación

- Dos sesiones concurrentes no comparten el mismo archivo de salida.

## Fuera de alcance

- Persistencia de gráficos generados (fuera del MVP).

## Tickets relacionados

- discovered_from: sanity-2026-09-03
- Relacionado: HANK-TECH-008 (buffer en memoria), HANK-TECH-026 (límite de historial).
