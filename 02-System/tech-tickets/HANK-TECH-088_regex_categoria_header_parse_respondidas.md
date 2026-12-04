---
domain: tech
type: tech-ticket
discovered_from: HANK-TECH-076
---

# HANK-TECH-088 — Acotar `CATEGORIA_HEADER_RE` en `parse_respondidas`

## Objetivo

Evitar que `parse_respondidas` (en `scripts/validacion_preguntas.py`) corte la sección de una
pregunta prematuramente cuando el texto de la respuesta contiene un encabezado `##` que no es un
encabezado de categoría real.

## Contexto

Hallazgo del code-reviewer durante el ciclo de HANK-TECH-076 (no bloqueante). `CATEGORIA_HEADER_RE =
re.compile(r"^## ")` es más amplia que un encabezado de categoría real y se usa para detectar el
fin de la sección de una pregunta al parsear `docs/preguntas/00-preguntas_respondidas.md`. Ese
archivo contiene encabezados `##` inline dentro del texto libre de la respuesta del agente (p. ej.
"## 🌿 Tasa de crecimiento promedio por tipo de recurso forrajero"), que hoy cortarían la sección
antes de tiempo.

Actualmente no produce output incorrecto: la correctitud depende de que `demo_preguntas.py`
siempre emita el bloque JSON de `tool_call` ANTES del texto libre de la respuesta, un orden
implícito de un script no relacionado, no una garantía del parser. Si ese orden cambiara,
`tool_call` quedaría `null` silenciosamente (falso negativo, sin error visible).

## Prioridad

`P3 — Mejora futura`

## Dependencias

- HANK-TECH-076 (el script y el registro tienen que existir; ya está `done`).

## Tareas

- [ ] En `scripts/validacion_preguntas.py`, acotar `CATEGORIA_HEADER_RE` al mismo patrón que usa
      `parse_ejemplo` (`^## [A-Z]\.\s`), de modo que solo encabezados de categoría reales
      (`## A. ...`) cierren una sección en `parse_respondidas`.
- [ ] Agregar un caso de test en `tests/test_validacion_preguntas.py` que incluya un `##` inline
      dentro del texto de una respuesta y verifique que `tool_call` se sigue parseando
      correctamente incluso si ese `##` apareciera antes del bloque de tool call.

## Criterios de aceptación

- `parse_respondidas` no corta una sección de pregunta ante un `##` que no matchee
  `^## [A-Z]\.\s`.
- `pytest tests/test_validacion_preguntas.py` sigue pasando.

## Fuera de alcance

- Cambiar el formato de `docs/preguntas/00-preguntas_respondidas.md` o el orden en que
  `demo_preguntas.py` emite el bloque de tool call.

## Tickets relacionados

- discovered_from: HANK-TECH-076 (hallazgo de code review, no bloqueante).
