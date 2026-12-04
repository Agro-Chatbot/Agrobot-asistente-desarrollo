---
domain: tech
type: tech-ticket
discovered_from: sanity-2026-09-03
---

# HANK-TECH-004 — Configurar el `pythonpath` de pytest para resolver el import del paquete `chatbot`

## Objetivo

Que pytest resuelva `import chatbot` sin depender de una instalación previa, corriendo la
suite sin `ModuleNotFoundError`.

## Contexto

pytest no importa `chatbot` porque `src/` no está en el `PYTHONPATH`
(`ModuleNotFoundError`). El código vive en `src/chatbot/`. Falta declarar `src` como raíz de
imports o instalar el paquete en modo editable.

Descubierto por el sanity-auditor el 2026-09-03.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- HANK-TECH-003 (el `.venv` debe estar reparado para poder correr pytest y verificar el criterio).

## Tareas

- [ ] Agregar en `pyproject.toml` bajo `[tool.pytest.ini_options]`:
      `pythonpath = ["src"]`.
- [ ] Correr `pytest -q` y confirmar que no hay `ModuleNotFoundError`.

## Criterios de aceptación

- `pytest -q` corre sin `ModuleNotFoundError` para `chatbot`.

## Fuera de alcance

- Reparación del `.venv` (ver HANK-TECH-003).

## Tickets relacionados

- discovered_from: sanity-2026-09-03
- Depende de: HANK-TECH-003.
