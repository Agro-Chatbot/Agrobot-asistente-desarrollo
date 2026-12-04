---
domain: tech
type: tech-ticket
discovered_from: sanity-2026-09-03
---

# HANK-TECH-003 — Reparar el entorno `.venv` (shebang con ruta incorrecta impide correr pytest)

## Objetivo

Dejar el `.venv` del proyecto funcional para que `pytest` y las demás herramientas del
entorno se ejecuten sin error.

## Contexto

El shebang de `.venv/bin/pytest` apunta a
`/Users/lreinoso/Asistente/2026Q3_Chatbot/.venv/...` (sin el segmento `04-Proyectos/`),
por lo que el intérprete referenciado no existe y `pytest` no arranca. El `.venv` quedó
apuntando a una ruta previa al mover el proyecto dentro de `04-Proyectos/`. Esto bloquea
correr toda la suite de tests.

Relacionado con HANK-TECH-002 (consolidación del entorno Python, ya `done`): allí se decidió el
intérprete; acá se repara la regresión de rutas introducida al reubicar el proyecto.

Descubierto por el sanity-auditor el 2026-09-03.

## Prioridad

`P0 — Bloqueante`

## Dependencias

- Ninguna.

## Tareas

- [ ] Recrear el venv dentro del directorio del proyecto:
      `python3.11 -m venv .venv`.
- [ ] Instalar dependencias: `pip install -e ".[dev]"` (o `-r requirements.txt`).
- [ ] Verificar que los shebangs de `.venv/bin/*` apunten a la ruta real del proyecto.

## Criterios de aceptación

- `.venv/bin/pytest --version` se ejecuta sin error.
- Los ejecutables de `.venv/bin/` apuntan al intérprete existente del proyecto.

## Fuera de alcance

- Configuración de `pythonpath` de pytest (ver HANK-TECH-004).

## Tickets relacionados

- discovered_from: sanity-2026-09-03
- Bloquea: HANK-TECH-004 (config pytest), HANK-TECH-009 (tests de agent.py) y en general la ejecución
  de la suite de tests.
- Relacionado: HANK-TECH-002 (entorno Python).
