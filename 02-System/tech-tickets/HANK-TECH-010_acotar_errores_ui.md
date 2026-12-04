---
domain: tech
type: tech-ticket
discovered_from: sanity-2026-09-03
---

# HANK-TECH-010 — Acotar la exposición de errores internos en la UI de Streamlit

## Objetivo

Mostrar mensajes de error controlados en la UI, sin exponer rutas absolutas ni detalles
internos del SDK.

## Contexto

En `app.py`, el patrón `except Exception: st.error(str(e))` expone rutas absolutas del
servidor y detalles del SDK de Anthropic al usuario final.

Descubierto por el sanity-auditor el 2026-09-03.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- Ninguna.

## Tareas

- [ ] Capturar `ChartError`/`RuntimeError` con mensajes controlados.
- [ ] Para el resto de excepciones, loguear a `stderr` y mostrar un mensaje genérico al
      usuario.

## Criterios de aceptación

- Un `FileNotFoundError` en `load_csv` no expone la ruta del servidor en la UI.

## Fuera de alcance

- Validación del input del usuario (ver HANK-TECH-009).

## Tickets relacionados

- discovered_from: sanity-2026-09-03
- Relacionado: HANK-TECH-009 (validación de input).
