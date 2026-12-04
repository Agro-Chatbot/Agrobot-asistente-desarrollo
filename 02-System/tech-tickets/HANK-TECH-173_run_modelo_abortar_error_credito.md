---
domain: tech
type: tech-ticket
discovered_from: 20260914-V01_workflow_auditoria_y_chatbot_template
---

# HANK-TECH-173 — `run_modelo.py`: abortar la corrida ante error de crédito o autenticación

## Objetivo

Que un fallo de **cuenta** (crédito agotado, credenciales inválidas, permiso denegado) corte la
corrida del golden set en la pregunta que falló, en vez de marcar como `status: "error"` a todas las
preguntas restantes.

## Contexto

En la corrida `20260915-124948` (HANK-TECH-164, etapa 1) la API se quedó sin crédito en la pregunta 65.
`run_modelo.py` siguió adelante y disparó las cuatro llamadas restantes en 0,5 segundos: M065..M068
quedaron con `status: "error"` y el traceback del 400, como si fueran fallos de esas preguntas. El
problema era de la cuenta, no del chatbot ni de las preguntas.

HANK-ADR-020 exige que el fragmento se escriba **siempre**, también ante excepción; eso no cambia. Lo que
se agrega es distinguir el fallo de la pregunta del fallo de la corrida.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

Ninguna.

## Tareas

1. `motivo_fatal(exc)` en el bloque `# --- DOMINIO ---` de `scripts/run_modelo.py`: devuelve un
   motivo corto para `anthropic.AuthenticationError` (401), `anthropic.PermissionDeniedError` (403) y
   `anthropic.BadRequestError` cuyo mensaje contenga `credit balance`; `None` en cualquier otro caso.
2. `_build_fragment`: ante excepción fatal, agregar `error_fatal: "<motivo>"` al trace (el fragmento
   se escribe igual, HANK-ADR-020).
3. Loop de `main`: tras escribir un fragmento con `error_fatal`, imprimir por stderr
   `ABORTADA: <motivo>. Las N preguntas restantes NO se corrieron; retomar con --pendientes
   --corrida <corrida> cuando se resuelva.`, cortar el loop y salir con código ≠ 0. El resumen
   `corrida=<stamp> ok=… error=…` se sigue imprimiendo.
4. Dos tests en `tests/test_run_modelo.py`: uno que verifica el corte ante crédito agotado (2
   fragmentos escritos de 3, `error_fatal` presente, exit 1, mensaje en stderr) y otro que verifica
   que un `ValueError` común **no** corta la corrida (3 fragmentos, exit 0, sin `error_fatal`).

## Criterios de aceptación

- `.venv/bin/pytest -q tests/test_run_modelo.py` verde con los dos tests nuevos.
- `grep -c "error_fatal" scripts/run_modelo.py` ≥ 3.
- `.venv/bin/python scripts/run_modelo.py --dry-run --id M001 --corrida dryrun-fatal` sigue saliendo 0.
- `.venv/bin/pytest -q` verde completo.

## Fuera de alcance

- Reintentos automáticos ante 429/5xx (el fallo transitorio sigue siendo por pregunta).
- Instrumentar tokens o costo (HANK-TECH-171).

## Tickets relacionados

- Origen: corte de la corrida `20260915-124948` (HANK-TECH-164). Relacionado: HANK-TECH-171, HANK-ADR-020.
