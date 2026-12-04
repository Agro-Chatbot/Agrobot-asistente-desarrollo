---
domain: tech
type: tech-ticket
---

# HANK-TECH-076 — Esquema del registro de validación + script de sincronización

## Objetivo

Crear `docs/preguntas/validacion/validacion.json` (fuente de verdad de la evaluación de cada
pregunta) y `scripts/validacion_preguntas.py`, el script que lo sincroniza con los archivos de
preguntas y renderiza la tabla resumen `docs/preguntas/validacion/VALIDACION.md`.

## Contexto

Primer eslabón del registro de validación (HANK-ADR-018). Hoy el conocimiento sobre qué respuestas del
chatbot son confiables vive en un informe de 21 KB (`docs/eda/eda_tapalqueii.md`) que hay que leer
entero para saber si una respuesta puntual sirve.

La tensión que resuelve el diseño: las respuestas se **regeneran** (`scripts/demo_preguntas.py` las
vuelve a producir cada vez que cambia el código), pero la evaluación es **cara** — una corrida del
jurado son 60 invocaciones. Por eso el script distingue campos derivados (se pisan) de campos
curados (se preservan). Equivocarse en esa clasificación pisa trabajo humano.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

Ninguna.

## Esquema de una entrada

```json
{
  "id": "00-preguntas_ejemplo:07",
  "numero": 7,
  "archivo": "docs/preguntas/00-preguntas_ejemplo.md",
  "categoria": "B. Comparación entre campañas",
  "pregunta": "¿Qué campaña tuvo la mayor producción de materia seca acumulada?",
  "respondida": true,
  "archivo_respuesta": "docs/preguntas/00-preguntas_respondidas.md",
  "tool_call": {"tool": "bar_chart", "params": {"x": "Anio", "y": "Kg MS ha/día", "agg": "sum"}},
  "huerfana": false,

  "validacion_manual": {"hecha": false, "fecha": null, "por": null, "veredicto": null, "notas": null},
  "errores_detectados": [],
  "votos": [],
  "veredicto_final": null
}
```

- **Campos derivados** (se regeneran en cada `sync`, se pisan sin preguntar): `id`, `numero`,
  `archivo`, `categoria`, `pregunta`, `respondida`, `archivo_respuesta`, `tool_call`, `huerfana`.
- **Campos curados** (se preservan intactos, nunca se tocan en `sync`): `validacion_manual`,
  `errores_detectados`, `votos`, `veredicto_final`.

El `id` es `<archivo-sin-extensión>:<número a 2 dígitos>` (HANK-ADR-018).

## Tareas

- [ ] Crear `scripts/validacion_preguntas.py` con dos subcomandos:
  - `sync`: lee `docs/preguntas/00-preguntas_ejemplo.md` y
    `docs/preguntas/00-preguntas_respondidas.md`, crea entradas nuevas, actualiza los campos
    derivados de las existentes, y marca `huerfana: true` (sin borrar) las que ya no aparecen en
    los `.md`. Reporta por stdout: cuántas nuevas, cuántas actualizadas, cuántas huérfanas.
  - `render`: regenera `VALIDACION.md` desde el JSON. Nunca lee los `.md` de preguntas.
- [ ] Parseo:
  - `00-preguntas_ejemplo.md`: líneas `N. ✅ <pregunta>` / `N. ⏳ <pregunta>` bajo encabezados
    `## <categoría>`. El emoji determina `respondida`.
  - `00-preguntas_respondidas.md`: encabezados `### N. <pregunta>` y el bloque de tool call que
    los sigue, del que se extrae `tool` y `params` para el campo `tool_call`.
  - Si una pregunta figura en el archivo de ejemplo pero no en el de respuestas,
    `archivo_respuesta` y `tool_call` quedan en `null`.
- [ ] Escritura atómica del JSON (temp file + `os.replace`), mismo criterio que `run-docs.sh`: un
      error a mitad de escritura no puede truncar un registro con votos cargados.
- [ ] `VALIDACION.md`: encabezado con fecha de última sincronización y contadores (total,
      respondidas, con validación manual, con errores detectados, votadas, rechazadas por el
      jurado, sin consenso), más una fila por pregunta con `id`, pregunta truncada, validación
      manual, cantidad de errores, votos `A/R/AR` y veredicto final.
- [ ] Tests en `tests/test_validacion_preguntas.py`:
  - un `sync` sobre un registro con votos y validación manual cargados **no los pierde**;
  - una pregunta nueva en el `.md` aparece en el JSON;
  - una pregunta eliminada del `.md` queda `huerfana: true` y conserva sus votos;
  - `sync` dos veces seguidas es idempotente (mismo JSON salvo `updated_at`);
  - `render` produce una tabla con una fila por pregunta no huérfana.

## Criterios de aceptación

- `python3 scripts/validacion_preguntas.py sync` crea el registro con las 20 preguntas de
  `00-preguntas_ejemplo.md`, con `respondida` correcto según el emoji.
- `python3 scripts/validacion_preguntas.py render` produce `VALIDACION.md` consistente con el JSON.
- Correr `sync` dos veces no altera ningún campo curado.
- `pytest tests/test_validacion_preguntas.py` pasa.

## Validación esperada

```bash
python3 scripts/validacion_preguntas.py sync
python3 scripts/validacion_preguntas.py render
python3 -c "
import json; d=json.load(open('docs/preguntas/validacion/validacion.json'))
print(len(d['preguntas']), 'preguntas')
print(sum(1 for p in d['preguntas'] if p['respondida']), 'respondidas')
"
pytest tests/test_validacion_preguntas.py -v
```

## Fuera de alcance

- Cargar los errores del EDA (HANK-TECH-077).
- Correr el jurado o producir votos (HANK-TECH-079, HANK-TECH-080).
- Editar los `.md` de preguntas: el registro los lee, no los modifica.
- Incluir las preguntas de `docs/preguntas/01-preguntas/` (no están numeradas ni respondidas).

## Tickets relacionados

- Bloquea: HANK-TECH-077, HANK-TECH-079. Padre: HANK-TECH-069.
- Decisiones: HANK-ADR-018.
