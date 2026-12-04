---
domain: tech
type: tech-ticket
discovered_from: sanity-2026-09-03
---

# HANK-TECH-023 — Restringir `CSV_PATH` a un directorio permitido (path traversal)

## Objetivo

Evitar que `CSV_PATH` apunte a archivos arbitrarios del filesystem, validando que el path
resuelto quede dentro de un directorio permitido (`PROJECT_ROOT/data`).

## Contexto

> **Fuera de scope MVP actual; relevante solo ante despliegue en servidor / multi-usuario.**
> El MVP excluye explícitamente despliegue, multi-usuario y autenticación. Este endurecimiento
> aplica solo a un futuro despliegue; no debe leerse como trabajo inmediato.

`config.py:13-16` resuelve `CSV_PATH` sin validar que quede dentro de `PROJECT_ROOT/data`. En
un despliegue con input de path no confiable, esto permitiría leer archivos arbitrarios
(path traversal).

Descubierto por el sanity-auditor el 2026-09-03.

## Prioridad

`P3 — Mejora futura`

## Dependencias

- Ninguna.

## Tareas

- [ ] Resolver `CSV_PATH` de forma absoluta y validar que quede bajo `PROJECT_ROOT/data`.
- [ ] Rechazar con error claro si el path escapa del directorio permitido.

## Criterios de aceptación

- Un `CSV_PATH` que apunta fuera de `PROJECT_ROOT/data` es rechazado.

## Fuera de alcance

- Cambios de comportamiento en el MVP actual (single-user local).

## Tickets relacionados

- discovered_from: sanity-2026-09-03
- Relacionado: HANK-TECH-024 (prompt injection vía dataset).
