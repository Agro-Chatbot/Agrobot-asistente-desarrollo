---
domain: tech
type: tech-ticket
discovered_from: sanity-2026-09-03
---

# HANK-TECH-014 — Consolidar dependencias: eliminar duplicación entre `pyproject.toml` y `requirements.txt`

## Objetivo

Tener una única fuente de verdad de dependencias, evitando que `pyproject.toml` y
`requirements.txt` se desincronicen.

## Contexto

Las dependencias están duplicadas entre `pyproject.toml` y `requirements.txt` sin mecanismo
de sincronización, lo que lleva a deriva entre ambos.

Descubierto por el sanity-auditor el 2026-09-03.

## Prioridad

`P3 — Mejora futura`

## Dependencias

- Ninguna.

## Tareas

- [ ] Reducir `requirements.txt` a `-e .` más los extras de desarrollo (ej. `pytest>=7.0`),
      delegando el resto a `pyproject.toml`.

## Criterios de aceptación

- `pip install -r requirements.txt` instala todo el stack transitivamente vía `pyproject.toml`.

## Fuera de alcance

- Actualización de versiones de librerías.

## Tickets relacionados

- discovered_from: sanity-2026-09-03
- Relacionado: HANK-TECH-002 (entorno Python), HANK-TECH-004 (pytest pythonpath / editable install).
