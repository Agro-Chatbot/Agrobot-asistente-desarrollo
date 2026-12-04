---
domain: tech
type: tech-ticket
discovered_from: sanity-2026-09-03
---

# HANK-TECH-008 — Corregir fuga de memoria: serializar figuras matplotlib a bytes y cerrarlas

## Objetivo

Evitar la acumulación de figuras matplotlib abiertas en el historial de sesión, cerrándolas
tras renderizarlas.

## Contexto

En `app.py` las figuras se acumulan en `st.session_state.history` sin `plt.close(fig)`, lo
que dispara `RuntimeWarning` de matplotlib a partir de ~20 figuras y consume memoria.

Descubierto por el sanity-auditor el 2026-09-03.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- Ninguna.

## Tareas

- [ ] En `app.py`, serializar cada figura a PNG en un `BytesIO`.
- [ ] Guardar el `buf` en el historial (en vez del objeto figura), y llamar `plt.close(fig)`.
- [ ] Renderizar con `st.image(buf)`.

## Criterios de aceptación

- Una sesión de 30 consultas no emite `RuntimeWarning` de matplotlib por figuras abiertas.

## Fuera de alcance

- Cambios en la generación de gráficos (tools de `charts.py`).

## Tickets relacionados

- discovered_from: sanity-2026-09-03
