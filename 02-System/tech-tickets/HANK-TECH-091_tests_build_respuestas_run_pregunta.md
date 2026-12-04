---
domain: tech
type: tech-ticket
discovered_from: HANK-TECH-083
---

# HANK-TECH-091 — Tests para el path de errores de `build_respuestas.py` y `run_pregunta.py`

## Objetivo

Cubrir con tests automatizados el path de validación de fragmentos de
`scripts/build_respuestas.py` y el path de excepción-a-fragmento-de-error de
`scripts/run_pregunta.py`, hoy solo verificados por reproducción manual.

## Contexto

Hallazgo del code-reviewer al cerrar HANK-TECH-083 (APPROVE, no bloqueante, `P3`):

> No automated test exercises `scripts/build_respuestas.py`'s fragment-validation path
> (truncated JSON, out-of-enum `status`, id/variant mismatch) or the full 24-question assembly
> invariant (24 `###` headings, no spurious headings). Currently validated only by manual
> reproduction.
>
> No automated test exercises `scripts/run_pregunta.py`'s exception-to-`status:"error"`-fragment
> path (mocking `answer_trace` to raise) or the atomic-write behavior under a simulated failure.

`scripts/build_respuestas.py` y `scripts/run_pregunta.py` son nuevos, creados en HANK-TECH-083
(`02-System/tech-tickets/HANK-TECH-083_runner_y_ensamblador_preguntas.md`). El único test existente
relacionado (`tests/test_preguntas_io.py`) cubre `preguntas_io.py`, no estos dos scripts. El
criterio de aceptación de HANK-TECH-083 sobre "24 IDs únicos e idénticos entre ambos docs" tampoco
cubre el path de validación de fragmentos corruptos ni el path de excepción de `run_pregunta.py`
— son casos distintos, no superpuestos.

No bloquea HANK-TECH-084 (que puede seguir usando estos scripts tal como están): la lógica ya fue
validada manualmente por el reviewer durante HANK-TECH-083.

## Prioridad

`P3 — Mejora futura`

Nota para refinamiento del planner: se sugiere P3 (no P2) porque sigue la convención existente
del proyecto de que los CLI scripts en `scripts/` generalmente no tienen tests dedicados, y la
lógica ya fue validada manualmente por el reviewer al cerrar HANK-TECH-083. Reevaluar si
`scripts/run_pregunta.py` o `scripts/build_respuestas.py` pasan a ejecutarse de forma no
supervisada (p. ej. como parte de un pipeline automatizado) — en ese caso el path de errores
dejaría de ser P3.

## Dependencias

Ninguna. HANK-TECH-083 ya está `done`; este ticket solo agrega cobertura de tests sobre código
existente.

## Tareas

- [ ] `tests/test_build_respuestas.py`:
      - `_load_fragment()` contra un fragmento con JSON truncado → falla nombrando el ID.
      - `_load_fragment()` contra un fragmento con `status` fuera del enum (`ok`, `ok_sin_texto`,
        `no_tool`, `failed`, `error`) → falla nombrando el ID.
      - `_load_fragment()` contra un fragmento con `id`/`variant` que no coincide con el nombre
        de archivo/directorio → falla nombrando el ID.
      - `build()` contra un directorio de fragmentos sintéticos (vía `tmp_path`) que cubra las 24
        preguntas × 2 variantes → el markdown ensamblado tiene exactamente 24 headings `###` y
        ningún heading espurio (reutilizar el payload adversario de `run_pregunta.py --dry-run`
        como fixture, ver HANK-TECH-083).
      - `build()` con fragmentos faltantes/corruptos → falla listando los IDs faltantes/corruptos,
        no los deja pasar en silencio.
- [ ] `tests/test_run_pregunta.py` (o extender uno existente si aplica):
      - mockear `answer_trace` para que lance una excepción → el script escribe un fragmento con
        `status: "error"` y la traza, con exit code apropiado, en vez de no escribir nada.
      - verificar el escritura atómica (`.tmp` + `os.replace`): simular una falla a mitad de
        escritura y confirmar que no queda un fragmento parcial/corrupto en la ruta final.
- [ ] Entrada en `CHANGELOG.md` bajo `## [Sin publicar]`.

## Criterios de aceptación

- `tests/test_build_respuestas.py` y `tests/test_run_pregunta.py` existen y pasan.
- Los tests usan fragmentos sintéticos vía `tmp_path`, no llaman a la API real ni dependen de
  fragmentos reales en `docs/preguntas/`.
- La suite existente (`.venv/bin/python -m pytest -q`) sigue pasando.

## Fuera de alcance

- Cambiar el comportamiento de `build_respuestas.py` o `run_pregunta.py` — este ticket solo
  agrega tests sobre el comportamiento existente, ya validado manualmente.
- Tests de `demo_preguntas.py` u otros scripts no tocados por HANK-TECH-083.

## Tickets relacionados

- discovered_from: HANK-TECH-083 (hallazgo no bloqueante del code-reviewer al cerrar, APPROVE).
