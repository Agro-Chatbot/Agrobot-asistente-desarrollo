---
domain: tech
type: tech-ticket
---

# HANK-TECH-053 — Bug: `answer_trace` no captura excepción de `_explain` y viola su contrato

## Objetivo

Corregir el bloque `try/finally` de `answer_trace` en `src/chatbot/agent.py` para que las
excepciones lanzadas por `_explain` sean capturadas y devuelvan `{"status": "failed", ...}`
en lugar de propagarse al llamador, cumpliendo así el contrato documentado en la docstring.

## Contexto

`answer_trace` promete en su docstring: "No lanza en los casos borde para no abortar un
batch por una sola pregunta." Sin embargo, el bloque en las líneas ~157–161 usa `try/finally`
en lugar de `try/except`:

```python
try:
    explanation = _explain(client, system, messages, resp.content, tool_use, summary)
finally:
    if fig is not None:
        plt.close(fig)
```

Cuando `_explain` lanza `RuntimeError("Claude no devolvió texto en la explicación.")`, la
figura se cierra correctamente en el `finally`, pero la excepción se propaga hacia afuera de
`answer_trace`. El contrato documentado se viola y un proceso batch que llame a `answer_trace`
en un loop puede abortar por una sola pregunta.

El path de loop agotado (líneas ~171–177) ya tiene la forma correcta del dict de retorno
`{"status": "failed", ...}`; basta replicarlo en el manejo de la excepción de `_explain`.

Bug descubierto durante la revisión de código de HANK-TECH-052.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- Ninguna (el fix es autocontenido en `src/chatbot/agent.py`)

## Tareas

- [ ] En `answer_trace`, cambiar el bloque `try/finally` de `_explain` por `try/except Exception`:
  - cerrar la figura en el bloque `except` (equivalente al `finally` actual);
  - retornar `{"query": query, "calls": calls, "summary": None, "explanation": "", "status": "failed"}`.
- [ ] Agregar un test en `tests/test_agent.py` que mockee `_explain` para lanzar `RuntimeError`
  y verifique que `answer_trace` retorna `{"status": "failed", ...}` sin propagar la excepción.

## Criterios de aceptación

- `answer_trace` nunca propaga excepciones lanzadas por `_explain`; siempre devuelve un dict.
- El dict de retorno en ese path tiene `"status": "failed"` y `"explanation": ""`.
- La figura matplotlib se cierra correctamente incluso cuando `_explain` lanza.
- El test en `tests/test_agent.py` pasa con `_explain` mockeada para lanzar.
- El comportamiento del path normal (sin excepción) no cambia.

## Fuera de alcance

- No modificar `answer` ni `_explain`.
- No cambiar el contrato de `answer_trace` para ningún otro path.
- No agregar retries sobre `_explain`.

## Tickets relacionados

- Descubierto durante revisión de: HANK-TECH-052
- Relacionado: HANK-TECH-018 (fix previo de cierre de figura en path de error de `answer`)
