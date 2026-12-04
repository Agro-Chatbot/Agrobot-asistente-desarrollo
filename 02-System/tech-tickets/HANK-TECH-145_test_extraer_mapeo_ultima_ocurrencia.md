---
domain: tech
type: tech-ticket
discovered_from: HANK-TECH-130
---

# HANK-TECH-145 — Test de regresión real para "última ocurrencia" en `extraer_mapeo`

## Objetivo

Reemplazar/ampliar `test_extraer_mapeo_toma_el_ultimo_bloque_json` para que ejercite realmente la
selección "último vs. primero" bloque `{"mapeo": [...]}`, de forma que falle si `extraer_json`
retrocediera a `buscar="first"`.

## Contexto

Hallazgo del code review de HANK-TECH-130 (no bloqueante, APPROVE). El test actual
(`tests/test_auditoria_preguntas.py::test_extraer_mapeo_toma_el_ultimo_bloque_json`) solo incluye un
bloque decoy `{"otro": "dato"}` que no matchea `PATRON_MAPEO` (no tiene la clave `"mapeo"`), por lo
que el test pasaría igual con `buscar="first"` o `"last"` en `extraer_json`. El reviewer verificó
manualmente que la implementación (`extraer_mapeo` usa `buscar="last"`) es correcta, pero falta el
test que lo demuestre por sí solo.

## Prioridad

`P3 — Mejora futura`

## Dependencias

Ninguna.

## Tareas

1. En `tests/test_auditoria_preguntas.py`, ajustar (o agregar junto a)
   `test_extraer_mapeo_toma_el_ultimo_bloque_json` un caso con **dos** bloques `{"mapeo": [...]}`
   válidos y distintos en el `result` simulado del agente (p. ej. un bloque "borrador" temprano en
   el texto, antes de un `## Backlog`, y el bloque final después) y assertear que `extraer_mapeo`
   devuelve el contenido del **segundo** bloque.
2. Confirmar que, si se revirtiera `extraer_json`/`extraer_mapeo` a `buscar="first"`, este test
   nuevo falla (verificación manual durante la implementación, no queda como parte del código).
3. `.venv/bin/pytest -q tests/test_auditoria_preguntas.py`.
4. Entrada en `CHANGELOG.md`.

## Criterios de aceptación

- El nuevo caso de test contiene al menos dos objetos `{"mapeo": [...]}` distintos en el texto
  simulado y assertea que gana el último.
- `.venv/bin/pytest -q` verde.
- Entrada en `CHANGELOG.md` con `HANK-TECH-145`.

## Fuera de alcance

- Cambios a la implementación de `extraer_json`/`extraer_mapeo` en `scripts/auditoria_preguntas.py`
  (ya son correctos; esto es solo cobertura de test).

## Tickets relacionados

- `discovered_from`: HANK-TECH-130 (hallazgo de code review, no bloqueante).

## Clasificación de archivos

- `tests/test_auditoria_preguntas.py` — GENÉRICO.
