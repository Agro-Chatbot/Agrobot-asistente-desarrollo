---
domain: tech
type: tech-ticket
discovered_from: HANK-TECH-142
---

# HANK-TECH-147 — `evaluacion/scripts/*.py` del template rompe bajo Python < 3.10 (bloquea portabilidad de HANK-TECH-142)

## Objetivo

Hacer que `evaluacion/run-auditoria.sh --dry-run` del template (`chatbot_template`) funcione o
falle con un mensaje claro cuando su fallback resuelve un intérprete `python3` del sistema
anterior a 3.10, en lugar de romper con un `TypeError` opaco por sintaxis PEP 604 sin
`from __future__ import annotations`.

## Contexto

Detectado durante la ejecución de HANK-TECH-142 al correr su secuencia de verificación de portabilidad
exacta (`rsync --exclude .git --exclude .venv` a `/tmp/ct_check` para simular un clon limpio sin
`.venv` propio, seguido de bootstrap + init + `pytest -q`).

`evaluacion/run-auditoria.sh` resuelve el intérprete así (línea ~55):

```bash
if [[ -x "$PROJECT_ROOT/.venv/bin/python" ]]; then PY="$PROJECT_ROOT/.venv/bin/python"; else PY="python3"; fi
```

En un clon recién bootstrapeado sin `.venv` local (el escenario que la verificación de
portabilidad de HANK-TECH-142 ejercita a propósito), cae al `python3` del sistema. En la máquina de
desarrollo ese `python3` es 3.8.8, por debajo del `requires-python = ">=3.10"` declarado por el
proyecto.

`evaluacion/scripts/preguntas_io.py` (línea 31, `def parse(path: str | Path) -> list[dict]:`, y
otras anotaciones `str | None` / `dict | None` en el mismo archivo) y
`evaluacion/scripts/run_modelo.py` (línea 136, `def _resolve_corrida(args_corrida: str | None,
...)`) usan sintaxis PEP 604 sin `from __future__ import annotations`. Bajo Python 3.8 esto
levanta `TypeError: unsupported operand type(s) for |: 'type' and 'type'` al importar el módulo,
y se propaga a `preguntas_modelo.py` (que importa `preguntas_io`), rompiendo
`run-auditoria.sh --dry-run` bajo ese fallback.

Efecto observado en la verificación de portabilidad de HANK-TECH-142: `pytest -q` da
**147 passed, 2 failed, 3 skipped** (exit 1) — fallan
`tests/test_evaluacion.py::test_run_auditoria_dry_run_exit_0_sin_claude_ni_api` y
`::test_run_auditoria_dry_run_todo_lista_las_tres_etapas` —, cortando la cadena antes del paso
`python -m chatbot tools`.

No es una regresión de HANK-TECH-142: corriendo `.venv/bin/python -m pytest -q` directamente dentro de
`chatbot_template` (con su propio `.venv` de Python 3.11) da 152 passed, exit 0. El bug solo se
manifiesta en la combinación "clon limpio sin `.venv` propio + `python3` de sistema < 3.10", que
es exactamente el escenario de la verificación de portabilidad end-to-end.

`preguntas_modelo.py` y `auditoria_preguntas.py` no tienen sintaxis PEP 604 propia, pero
`preguntas_modelo.py` importa `preguntas_io` y hereda la ruptura en el import.

- **Origen:** ejecución de HANK-TECH-142 (verificación de portabilidad), 2026-09-14.
- **`writes`:** `../chatbot_template/evaluacion/scripts/preguntas_io.py`,
  `../chatbot_template/evaluacion/scripts/run_modelo.py`,
  `../chatbot_template/evaluacion/run-auditoria.sh`,
  `../chatbot_template/tests/test_evaluacion.py`, `../chatbot_template/CHANGELOG.md`,
  `CHANGELOG.md`.

## Prioridad

`P1 — Necesario para MVP` (bloquea el criterio de aceptación "el comando de portabilidad sale 0"
de HANK-TECH-142, que es P1).

## Dependencias

Ninguna funcional para implementar el fix. Bloquea el cierre de HANK-TECH-142 (ver "Tickets
relacionados").

## Tareas

1. Agregar `from __future__ import annotations` como primera línea de código (tras el docstring
   del módulo, si lo tiene) a `evaluacion/scripts/preguntas_io.py` y
   `evaluacion/scripts/run_modelo.py`. Revisar el resto de `evaluacion/scripts/*.py` por si hay
   otra sintaxis PEP 604 no cubierta por este grep puntual.
2. En `evaluacion/run-auditoria.sh`, tras resolver `PY` en el fallback a `python3` del sistema,
   validar la versión del intérprete resuelto (`"$PY" -c 'import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)'`
   o equivalente) y, si es `< 3.10`, salir con un mensaje claro (p. ej. "python3 del sistema es
   <versión>; se requiere ≥ 3.10 o un .venv local") en lugar de dejar que reviente con un
   `TypeError` de importación.
3. Test de regresión en `tests/test_evaluacion.py` (o donde corresponda) que ejercite el `parse`
   de `preguntas_io.py` importado sin `from __future__ import annotations` ya no aplica como tal
   (el fix es agregar la línea) — en su lugar, agregar/ajustar un test que cubra el mensaje de
   error claro del punto 2 cuando se fuerza un intérprete simulado `< 3.10` (mock o intérprete de
   prueba), sin depender de que la máquina de CI tenga instalado un Python viejo real.
4. Correr la secuencia completa de verificación de portabilidad de HANK-TECH-142 (`rm -rf /tmp/ct_check
   && rsync -a --exclude .git --exclude .venv "$TEMPLATE_ROOT/" /tmp/ct_check/ && cd /tmp/ct_check
   && python3 scripts/bootstrap.py && python3 scripts/init.py --project-name demo --domain
   forrajero --csv-path data/sample_forrajero.csv && "$TEMPLATE_ROOT/.venv/bin/python" -m pytest -q
   && "$TEMPLATE_ROOT/.venv/bin/python" -m chatbot tools --domain forrajero`) y confirmar exit 0.
5. Entradas en ambos `CHANGELOG.md` (`chatbot_template` y este repo).

## Criterios de aceptación

- `import preguntas_io` y `import run_modelo` no levantan `TypeError` bajo Python 3.8 (verificar
  con el `python3` del sistema de la máquina de desarrollo, sin `.venv`).
- Con un intérprete `< 3.10` forzado en el fallback de `run-auditoria.sh`, el script sale con un
  mensaje explícito sobre la versión requerida, no con un `TypeError` de importación.
- La secuencia de verificación de portabilidad de HANK-TECH-142 sale 0 end-to-end, incluyendo
  `.venv/bin/python -m pytest -q` en el árbol recién instanciado (`/tmp/ct_check`) o, si el test
  de regresión de este ticket corre contra el `.venv` propio de `chatbot_template` (que ya tiene
  Python ≥3.10), que quede validado explícitamente el comportamiento del fallback simulando una
  versión vieja.
- `pytest -q` de `chatbot_template` sigue en 152 passed / exit 0.
- Entrada en ambos `CHANGELOG.md` con `HANK-TECH-147`.

## Fuera de alcance

- Reinterpretar o relajar el criterio de aceptación de HANK-TECH-142 (eso lo decide el planner/humano
  si prefiere esa vía en lugar de este fix).
- Subir el mínimo de Python declarado por el proyecto o cambiar `requires-python`.
- Cualquier otro hallazgo de portabilidad no relacionado con esta ruptura puntual de PEP 604.

## Tickets relacionados

- `discovered_from`: HANK-TECH-142 (hallazgo durante la ejecución de su verificación de portabilidad).
- Bloquea: HANK-TECH-142 (criterio de aceptación "el comando de portabilidad sale 0"; HANK-TECH-142 no
  puede cerrarse en `done` con este bug sin resolver o sin que un humano reinterprete
  explícitamente ese criterio).
- Relacionado: HANK-TECH-133, HANK-TECH-140, HANK-TECH-141 (construyeron `chatbot_template` y su capa de
  evaluación).

## Reglas comunes

- `PROJECT_ROOT` es la raíz de este repo (`2026Q3_Chatbot`);
  `TEMPLATE_ROOT="$(dirname "$PROJECT_ROOT")/chatbot_template"`
  (= `/Users/lreinoso/Asistente/04-Proyectos/chatbot_template`). Todo path de `writes` con prefijo
  `../chatbot_template/` es relativo a `PROJECT_ROOT` (HANK-ADR-029).
- **NO tocar** `src/`, `app.py`, `tests/`, `scripts/` ni `.claude/` de `2026Q3_Chatbot` (solo lectura
  para copiar). Único archivo local escribible: `CHANGELOG.md` (una línea bajo `## [Sin publicar]`,
  insertada con `Edit`, con el id del ticket; otros tickets lo editan en paralelo).
- También agregar la entrada del ticket en `$TEMPLATE_ROOT/CHANGELOG.md` (`## [Sin publicar]`).
- Verificación obligatoria al terminar (ambos con exit 0):
  `cd "$TEMPLATE_ROOT" && .venv/bin/python -m pytest -q` y
  `cd "$TEMPLATE_ROOT" && .venv/bin/python -m compileall -q src`.
  Fallback si `$TEMPLATE_ROOT/.venv` no existe o está roto:
  `cd "$TEMPLATE_ROOT" && "$PROJECT_ROOT/.venv/bin/python" -m pytest -q` (el `pythonpath=["src"]`
  de pytest tiene precedencia sobre el editable de este repo).
- **NO correr `git add` / `git commit` dentro de `$TEMPLATE_ROOT`** (lo hace Main al cierre de cada
  ola, HANK-ADR-029). Excepción única: HANK-TECH-133 hace `git init` + commit inicial.
- `TEST_CMD=.venv/bin/pytest -q` de este repo sigue corriendo y debe seguir en verde (no cambia
  nada acá). El code-reviewer debe revisar los archivos bajo `$TEMPLATE_ROOT`, no el árbol local.
- No invocar la API de Anthropic durante la implementación; los tests corren sin red.
