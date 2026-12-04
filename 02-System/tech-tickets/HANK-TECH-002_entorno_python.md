---
domain: tech
type: tech-ticket
---

# HANK-TECH-002 — Decidir y consolidar el entorno Python

## Objetivo

Desacoplar el `.venv` del env conda `elans` recreándolo con un Python 3.11 standalone
(pyenv o python.org), manteniendo la convención `.venv` del resto de los proyectos.

## Contexto

El `python3` del sistema es 3.7, incompatible con el stack (streamlit, pandas 2.x,
matplotlib 3.7, y sintaxis 3.10+ del código). El `.venv` actual se creó con el intérprete
Python 3.11 del env conda `elans` (`/opt/anaconda3/envs/elans/bin/python`). Funciona, pero
si se borra o modifica `elans`, el `.venv` se rompe (acoplamiento no deseado).

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- Ninguna.

## Decisión

**Opción B — Python 3.11+ standalone + `.venv`.** Mantiene la convención `.venv` del resto
de los proyectos y desacopla de conda. Ver `HANK-ADR-001`.

## Tareas

- [ ] Instalar Python 3.11+ standalone (`pyenv install 3.11.x` o instalador de python.org).
- [ ] Borrar el `.venv` actual y recrearlo con ese intérprete (`python3.11 -m venv .venv`).
- [ ] `source .venv/bin/activate && pip install -r requirements.txt && pip install -e .` y
      correr `pytest -q`.
- [ ] Actualizar `README.md` con el comando de setup definitivo.

## Opciones evaluadas

- **A — Env conda dedicado**: `conda create -n chatbot python=3.11`. Autónomo, desacoplado
  de `elans`; cambia el flujo de activación (`conda activate chatbot`) vs la convención
  `.venv` del resto de los proyectos.
- **B — Instalar Python 3.11+ standalone** (pyenv/python.org) y recrear `.venv` con él.
  Mantiene la convención `.venv`, desacopla de conda. ← **elegida**
- **C — Dejar como está** (acoplado a `elans`), asumiendo el riesgo. Cero trabajo.

## Criterios de aceptación

- El entorno no depende del env conda `elans`, o la decisión de mantenerlo está registrada
  explícitamente.
- `pytest -q` pasa en el entorno definitivo.
- `README.md` refleja el setup real.

## Fuera de alcance

- Cambios de dependencias o versiones de librerías.

## Tickets relacionados

- Relacionado: HANK-TECH-001 (validación end-to-end).
- Decisión: HANK-ADR-001 (entorno Python).
