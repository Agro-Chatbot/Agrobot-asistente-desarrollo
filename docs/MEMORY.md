---
domain: tech
type: reference
---

# MEMORY.md — memoria persistente del proyecto

> Mecanismo definido en molde-personal — `COORD-ADR-004` y `COORD-ADR-007`.

## Umbral de admisión

Una entrada solo entra a este archivo si cumple **las tres** condiciones:

1. Fue declarada o corregida explícitamente por el usuario, o es una convención descubierta
   durante el trabajo con impacto más allá de una sesión puntual.
2. No está ya cubierta por `CLAUDE.md`, una rule de `.claude/rules/`, o una ADR — este archivo
   no es una cuarta copia del mismo contenido.
3. Tiene relevancia futura plausible (importaría en una sesión posterior, no solo en la actual).

Si una entrada no cumple las tres condiciones, no se escribe.

## Frontera con otros mecanismos

- **`docs/sessions/{alias}.md`** — episódico: la narrativa de una sesión puntual (qué se hizo,
  decisiones en curso, próximos pasos de un hilo específico). Si es inherentemente "esto pasó en
  esta fecha", va ahí, no acá.
- **`CLAUDE.md` / `.claude/rules/*` / ADR** — normativo: instrucciones de comportamiento,
  reglas de conducta activas, decisiones de arquitectura ya asentadas. Si el contenido ya vive
  en uno de esos lugares, no se duplica acá.
- **Este archivo (`docs/MEMORY.md`)** — memoria semántica: hechos estables, preferencias
  confirmadas y convenciones descubiertas que deben sobrevivir a la sesión en la que se
  detectaron, y que no tienen ya un hogar canónico. Regla práctica: si seguiría siendo cierto y
  relevante después de borrar todos los `docs/sessions/*.md` anteriores a hoy, es candidato a
  este archivo.

## Formato de entrada

Cada entrada es una línea (o bloque corto) con su fecha de última actualización:

```
- <texto de la entrada> _(actualizado: YYYY-MM-DD)_
```

Corrección/poda: edición directa in place por el agente que detecta que una entrada quedó
obsoleta o resultó equivocada — no requiere versionado append-only (no es una ADR).

---

## Preferencias

_(sin entradas todavía)_

## Hechos estables del proyecto

- Las corridas de preguntas y auditoría (`run_pregunta.py`, `run_modelo.py`, la app) leen `ANTHROPIC_API_KEY` solo de `Chatbot-Hank_agro/.env` (pay-per-token, no la suscripción de Claude Code). Si la key se rota, se actualiza a mano en ese `.env` (la de `../AgroBot-Hank_solution/.env` puede ser más nueva); el asistente no copia ni prueba keys entre archivos. Antes de lanzar una ronda, correr una sola pregunta (`run_pregunta.py --ronda NN --id P01 --variant literal`) y mirar `status`: `401 invalid x-api-key` = key rota (o no es de Console: una key `sk-ant-usr-...` es token de usuario y la API la rechaza; tiene que ser `sk-ant-api03-...`, chequeable sin gastar crédito con `messages.count_tokens`); `400 credit balance is too low` = recargar crédito (pasó el 2026-09-15 y el 2026-10-28). _(actualizado: 2026-11-21)_
- Sin crédito de API, las preguntas se pueden responder con `scripts/simular_pregunta.py` (HANK-TECH-188, HANK-ADR-043): el loop real `answer_trace` con un cliente respaldado por `claude -p` sobre la suscripción. Limitación: el harness agrega un prefijo fijo y un recordatorio con la fecha del día (sesga "hoy"), las tools van como texto y el multi-turno se serializa; los fragmentos llevan `modo: simulado_claude_p` y no se comparan como corrida real sin aclararlo. No usar `--bare` (gasta crédito) ni `--fork-session` (contamina). _(actualizado: 2026-10-29)_
- Push desde `../AgroBot-Hank_solution/`: el credential helper global lee `GITHUB_TOKEN` del `.env` del clon y ese PAT venció ("Invalid username or token"). Hasta rotarlo, pushear con `git -c credential.helper= -c 'credential.helper=!gh auth git-credential' push <origin|org> main` (gh logueado como LichiReinoso, admin de la org Agro-Chatbot; si `!gh` no resuelve, usar la ruta absoluta de gh). Con packs grandes (datos en `data/`) sumar `-c http.postBuffer=524288000` o el push corta con "unexpected disconnect". El README, `.env.example` y `requirements.txt` del clon salen de este proyecto (overlay `export/AgroBot-Hank/` y raíz): editar acá y copiar, o un export los pisa. _(actualizado: 2026-12-04)_
- Con `MLFLOW_TRACKING_URI` en el `.env` y sin `mlflow ui` escuchando en ese puerto, `pytest` y la app se cuelgan al importar `llm.py`: correr los tests con `MLFLOW_TRACKING_URI= pytest -q`. _(actualizado: 2026-12-04)_

- El home de la Mac es `/Users/mac` (antes `/Users/lreinoso`): todo path con `lreinoso` (p.ej. `pyvenv.cfg` del `.venv`, `project_root` en `history/runs.jsonl`, bloque "Retomar" de sesiones viejas) es obsoleto en esta máquina y se regenera, no es "otra máquina". El `.venv` se recreó el 2026-11-21 con `/Users/mac/.local/bin/python3.12`. _(actualizado: 2026-11-21)_

- En Windows (`C:\Users\Usuario`) el `.venv` se creó el 2026-11-30 con `python -m venv .venv` + `pip install -r requirements.txt` (ningún Python global tiene matplotlib); tests con `.venv/Scripts/python -m pytest -q`. Línea de base en esa máquina: 8 fallas preexistentes y ajenas (`test_auditoria_preguntas.py` x3, `test_prompt.py::test_esquema_real_incluye_todos_los_valores_de_recurso_y_campo`, `test_run_auditoria.py` x4 con exit 127): no son regresiones. El CSV real está en `data/deprecated/tapalqueii_20261027.csv` (no hay `.env`; el default `CSV_PATH` es `sample.csv`). _(actualizado: 2026-11-30)_

## Convenciones descubiertas

- Después de `importar_fragmentos_ronda.py --corrida <STAMP>`, hay que correr `auditoria_preguntas.py sync --corrida <STAMP>` antes de `./run-auditoria.sh --auditar --corrida <STAMP>`: sin el `sync`, `listar-auditables` sale vacío y el `--auditar` no audita nada (`FLUJO.md` paso 8 no lo dice). _(actualizado: 2026-11-03)_
