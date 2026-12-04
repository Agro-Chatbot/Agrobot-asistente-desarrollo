---
domain: tech
type: tech-ticket
discovered_from: sanity-2026-09-03
---

# HANK-TECH-022 — `.gitignore`: verificar exclusión de `output/`, `*.egg-info/`, `__pycache__/`

## Objetivo

Confirmar que los artefactos generados (`output/`, `*.egg-info/`, `__pycache__/`) están
correctamente excluidos del tracking de git, y remover del índice cualquiera que ya estuviera
trackeado.

## Contexto

Al capturar este ticket, estas entradas **ya estaban presentes** en `.gitignore` (líneas 2-3
y la sección del bloque estándar). Sin embargo, el ticket surge porque:

1. La presencia en `.gitignore` no garantiza que no estén ya trackeados (un archivo trackeado
   antes de agregar la entrada al `.gitignore` sigue apareciendo en `git status`).
2. El estado actual del repo (verificado al refinar este ticket) no muestra ninguno de estos
   paths trackeado.

En consecuencia, la tarea principal es verificar que el estado es correcto y cerrar el ticket.
Si en el futuro se agrega algún artefacto de esos tipos antes de que el `.gitignore` estuviera
activo, la tarea de `git rm -r --cached` aplica.

## Prioridad

`P3 — Mejora futura`

## Dependencias

- Ninguna.

## Alcance

Solo verificación del índice de git. Sin modificaciones a `.gitignore` (las entradas ya
existen). Sin modificaciones a código de producción.

## Tareas

- [ ] Correr `git ls-files | grep -E '(output/|\.egg-info/|__pycache__/)'` y confirmar que
      el resultado está vacío.
- [ ] Si hay archivos listados, ejecutar `git rm -r --cached <path>` para cada uno y
      confirmar con un nuevo `git status`.
- [ ] Si el resultado ya está vacío, el ticket se cierra sin cambios.

## Criterios de aceptación

- `git ls-files | grep -E '(output/|\.egg-info/|__pycache__/)'` no retorna ninguna línea.
- `git status` no lista `output/`, `*.egg-info/` ni `__pycache__/` como untracked o
  modificados (porque están correctamente ignorados).

## Validación esperada

```bash
git ls-files | grep -E '(output/|\.egg-info/|__pycache__/)'
# resultado esperado: vacío
```

## Fuera de alcance

- Reescritura del historial de git para purgar artefactos ya commiteados (ver HANK-TECH-029).
- Modificaciones al `.gitignore` — las entradas ya existen.
