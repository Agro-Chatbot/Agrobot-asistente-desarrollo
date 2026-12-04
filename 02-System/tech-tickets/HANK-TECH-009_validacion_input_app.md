---
domain: tech
type: tech-ticket
discovered_from: sanity-2026-09-03
---

# HANK-TECH-009 — Agregar límite de longitud y validación básica al input del usuario en `app.py`

## Objetivo

Validar el query del usuario antes de llamar a la API, rechazando inputs vacíos o
excesivamente largos.

## Contexto

En `app.py`, el query de `st.chat_input()` llega a la API sin validación. Un input de varios
MB agota la context window y genera costos innecesarios.

Descubierto por el sanity-auditor el 2026-09-03.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- Ninguna.

## Tareas

- [ ] En `app.py`, validar `len(query.strip()) == 0` y `len(query) > 2000` mostrando
      `st.warning(...)` sin llamar a la API.

## Criterios de aceptación

- Un input de 10.000 caracteres muestra una advertencia y no llama a la API.
- Un input vacío/solo espacios no llama a la API.

## Fuera de alcance

- Sanitización semántica del contenido del prompt.

## Tickets relacionados

- discovered_from: sanity-2026-09-03
- Relacionado: HANK-TECH-010 (manejo de errores en la UI).
