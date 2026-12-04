---
domain: tech
type: tech-ticket
discovered_from: demo-loop-agentico
---

# HANK-TECH-058 — `answer()` rompe la UI cuando `_explain` no devuelve texto

## Objetivo

Hacer que `answer()` / `_explain()` en `src/chatbot/agent.py` sean resilientes cuando el LLM
responde sin texto en el paso de explicación, en lugar de lanzar
`RuntimeError("Claude no devolvió texto en la explicación.")` y romper la UI de Streamlit
pese a que el gráfico se generó correctamente.

## Contexto

`_explain` (`src/chatbot/agent.py` línea ~217) lanza
`RuntimeError("Claude no devolvió texto en la explicación.")` cuando la respuesta del LLM no
trae bloque de texto. `answer()` (línea ~90) llama a `_explain` y propaga esa excepción, así
que la UI muestra un error aunque `run_tool` haya generado el gráfico y un `summary` válido.

Observado de forma intermitente/reproducible con preguntas como "¿cuánta materia seca produce
por día el campo natural?" (la tool `bar_chart` corrió OK, `summary` válido, pero la
explicación devolvió texto vacío).

`answer_trace` ya mitigó este caso: conserva la tool call + datos y devuelve un texto de
respaldo con `status="ok_sin_texto"` en lugar de romper (líneas ~167–170). El fix propuesto
para producción es análogo: hacer `answer()`/`_explain()` resiliente — reintentar la
explicación una vez y/o devolver un texto de respaldo derivado del `summary` en lugar de
lanzar. El planner debe decidir la variante concreta (retry, fallback, o ambos) al refinar.

Descubierto durante el trabajo de demo del loop agéntico
(`scripts/demo_preguntas.py` / `docs/preguntas/00-preguntas_respondidas.md`). No bloquea ese trabajo: ya
está mitigado en `answer_trace`.

**Evidencia adicional (auditoría de completitud `20260914-185756`, HANK-TECH-132):** 16 de 68
preguntas del golden set terminaron en `status ok_sin_texto` (gráfico sin explicación): M011,
M012, M013, M025, M034, M038, M044, M046, M050, M051, M052, M053, M057, M059, M060, M068
(claves `explicacion-obligatoria-comparacion`, `explicacion-obligatoria-tras-grafico`,
`explicacion-texto-ausente`, `explicacion-texto-obligatoria`, `explicacion-vacia-sin-texto`,
`explicacion-vacia-tool-ok`, y parte de `aclarar-filtro-no-aplicado`). Para un usuario rural no
técnico un gráfico de 146 puntos sin lectura no responde la pregunta. Las propuestas del auditor
coinciden con el fix planteado acá: (a) reforzar en `_system_prompt` que toda respuesta lleve
explicación con valores, unidades y período, y (b) tratar la ausencia de texto como error a
reintentar en `answer()`/`_explain()` (reintento + fallback derivado del `summary`). Nota para
el planner: por la frecuencia observada (≈24 % de las preguntas), evaluar elevar a `P1`. Qué
debe decir la explicación cuando el resultado es parcial es HANK-TECH-149. Evidencia: docs/preguntas/auditoria/FALTANTES.md; fragmentos en `docs/preguntas/modelo/_fragmentos/20260914-185756/`.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- Ninguna (fix autocontenido en `src/chatbot/agent.py`).

## Tareas

- [ ] Definir la estrategia de resiliencia para el texto vacío de `_explain` (a refinar por
      el planner): reintentar la explicación una vez, y/o devolver un texto de respaldo
      derivado del `summary` en vez de lanzar.
- [ ] Implementar en `answer()`/`_explain()` de forma que un gráfico válido nunca resulte en
      un error de UI por falta de texto.
- [ ] Agregar un test en `tests/test_agent.py` que mockee `_explain`/el SDK para devolver
      texto vacío y verifique que `answer()` retorna gráfico + texto de respaldo (no lanza).
- [ ] Correr `pytest -q` para confirmar que no hay regresiones.

## Criterios de aceptación

- Cuando el LLM no devuelve texto en la explicación pero el gráfico se generó, `answer()`
  retorna `(fig, explanation)` con un texto de respaldo no vacío (no propaga excepción).
- La UI de Streamlit muestra el gráfico + el texto de respaldo, sin mensaje de error.
- El happy path (explicación con texto) no cambia.
- `pytest -q` pasa, incluyendo el test nuevo.

## Fuera de alcance

- El caso `tool_use is None` (ver HANK-TECH-021).
- El cierre de figura en el path de error de `answer()` (ya cubierto por HANK-TECH-018).
- El manejo de la excepción de `_explain` en `answer_trace` (ya cubierto por HANK-TECH-053).
- BUG de `tool_use` en paralelo (ver HANK-TECH-057).

## Tickets relacionados

- Descubierto durante: trabajo de demo del loop agéntico.
- Relacionado: HANK-TECH-018, HANK-TECH-053 (mismo `RuntimeError` de `_explain`, otros paths).
