---
domain: tech
type: tech-ticket
---

# HANK-TECH-042 — Consistencia menor de CLAUDE.md y referencias

## Objetivo

Pulir inconsistencias menores de `CLAUDE.md` y referencias asociadas detectadas en la auditoría,
para que la documentación refleje el estado real del proyecto.

## Contexto

Tras el reencuadre del dominio (HANK-TECH-031) y la corrección de rutas (HANK-TECH-041), quedan ítems
cosméticos/de coherencia de baja severidad que conviene cerrar para consistencia.

## Prioridad

`P3 — Mejora futura`

## Dependencias

- Ninguna (se puede hacer después de HANK-TECH-041).

## Tareas

- [ ] Blockquote inicial (~L3-5): actualizar el texto ("cuatro secciones… normalmente no necesita
  cambios") para reflejar que la zona de dominio fue reencuadrada (dominio forrajero/ganadero).
- [ ] Restricción GitHub (~L53-54): aclarar que `GITHUB_ENABLED` permanece en `false` hasta
  completar HANK-TECH-035 (evitar la lectura de que GitHub ya está operativo).
- [ ] Sección "Agregar un ticket nuevo al registro" (~L420): mencionar `scripts/register_ticket.py`
  como el helper de alta (hoy solo describe edición manual de `tickets.json`).
- [ ] Referencia a `VARIABLES.md`: no existe el archivo (lo referencia `changelog-rule.md` y el
  flujo GitHub). Resolver con el mínimo cambio: crear un `VARIABLES.md` breve que documente las env
  vars del toolkit (`GITHUB_ENABLED`, `GITHUB_REPO`, `GIT_DEFAULT_BRANCH`, `PROJECT_SLUG`, etc.),
  o ajustar la referencia si se prefiere no crear el archivo.

## Criterios de aceptación

- El blockquote refleja el reencuadre y no afirma que el dominio "no necesita cambios".
- La restricción GitHub deja claro el estado `false` hasta HANK-TECH-035.
- Se menciona `register_ticket.py` en el alta de tickets.
- No quedan referencias a `VARIABLES.md` sin archivo (o el archivo existe).

## Fuera de alcance

- Habilitar GitHub o el setup del repo (eso es HANK-TECH-035).

## Tickets relacionados

- Relacionado: HANK-TECH-041 (referencias rotas), HANK-TECH-031 (reencuadre de dominio), HANK-TECH-035 (GitHub).
