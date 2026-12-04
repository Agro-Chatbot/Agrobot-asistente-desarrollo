---
domain: tech
type: tech-ticket
discovered_from: HANK-TECH-081
---

# HANK-TECH-083 — Runner por pregunta y ensamblador de respuestas

## Objetivo

Construir las dos herramientas de la ronda: un CLI que corre **una** pregunta contra el agente
y deja su resultado como fragmento JSON, y un ensamblador que junta los fragmentos en
`01-respuestas.md` de forma determinista.

## Contexto

`scripts/demo_preguntas.py` es el precedente: corre un batch de preguntas con `answer_trace` y
renderiza `00-preguntas_respondidas.md`. Pero es secuencial, tiene las preguntas hardcodeadas
en su constante `QUESTIONS` y escribe un único markdown de una sola pasada — no sirve cuando
cada pregunta la corre un proceso distinto.

Separar **correr** de **renderizar** es lo que hace viable la ronda: las llamadas a la API son
lo caro, el markdown es gratis. Con los fragmentos en JSON, cambiar el formato del documento no
obliga a volver a gastar la corrida entera.

Tres detalles del código actual que condicionan el diseño:

- **`answer_trace` sí lanza.** Su docstring dice que no, pero el primer
  `client.messages.create` (`src/chatbot/agent.py:116`) no está protegido: un 429 que agota los
  reintentos del SDK, un `overloaded_error` o un fallo de auth propagan. El runner captura
  amplio y **igual escribe el fragmento**, con `status: "error"` y la traza, para que "falta el
  fragmento" signifique siempre "el proceso murió" y nunca "la API falló".
- **`status` tiene cuatro valores**, no los tres de la docstring: `ok`, `ok_sin_texto`,
  `no_tool`, `failed`. El renderer de `demo_preguntas.py:82` ya los contempla los cuatro.
- **`explanation` es texto libre del modelo** y va sin fencear al markdown final: si emite un
  `---` suelto, un `## ` o un bloque con tres backticks, corrompe la estructura del documento.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- HANK-TECH-081 (el parser necesita el markdown con IDs).

## Tareas

- [ ] `scripts/preguntas_io.py`:
      - `parse(path) -> list[dict]` con `{id, categoria, texto}` leyendo el formato de
        HANK-TECH-081; falla ruidosamente si hay IDs duplicados o faltantes.
      - los renderers extraídos de `scripts/demo_preguntas.py:59-105` (`_render_call`,
        `_render_result`), con **sanitizado** del texto del modelo: degradar headings, neutralizar
        `---` sueltos y usar una valla de backticks más larga que la más larga del contenido.
      - `demo_preguntas.py` pasa a importarlos en vez de definirlos, y se le corrige el default
        de `--output` (hoy apunta a `docs/preguntas_respondidas.md`, ruta que ya no existe).
- [ ] `scripts/run_pregunta.py`:
      - `--id P07`, `--variant literal|normalizada|both`, `--out-dir`, `--dry-run`.
      - carga el CSV una vez, corre `answer_trace` por variante y escribe
        `docs/preguntas/01-preguntas/_fragmentos/<variante>/P07.json` de forma **atómica**
        (`.tmp` + `os.replace`).
      - el fragmento incluye `schema_version`, `id`, `variant`, `model` (de
        `config.LLM_MODEL`), `csv_rows`, `timestamp`, `duration_s` y el dict completo de
        `answer_trace` — incluidos los `calls[].error`, que son la evidencia de si el agente
        corrigió solo o se apoyó en la lista de valores válidos que le devuelve el `ChartError`.
      - `--dry-run` escribe un fragmento sintético **sin llamar a la API**, cuya `explanation`
        sea un payload adversario (un `## heading`, un `---` suelto y un bloque de backticks),
        para poder probar el ensamblado a costo cero.
      - exit code ≠ 0 solo si no pudo escribir el fragmento.
- [ ] `scripts/build_respuestas.py`:
      - lee los fragmentos, **valida** cada uno (`json.loads`, claves requeridas, `status` en el
        enum) — no alcanza con que el archivo exista, un JSON truncado también existe;
      - ordena por ID y escribe `docs/preguntas/01-preguntas/01-respuestas.md` con las dos
        variantes bajo cada pregunta (`#### P07 — literal` / `#### P07 — normalizada`);
      - falla listando los IDs faltantes o corruptos; `--only PNN` para probar con pocos.
- [ ] Test en `tests/` que parsee los dos docs de preguntas y verifique 24 IDs únicos e
      idénticos entre ambos.
- [ ] Entrada en `CHANGELOG.md` bajo `## [Sin publicar]`.

## Criterios de aceptación

- `run_pregunta.py --dry-run` escribe fragmentos válidos sin tocar la API.
- Un fragmento con JSON truncado o `status` fuera del enum hace fallar a `build_respuestas.py`
  con el ID nombrado, no lo deja pasar.
- El payload adversario del dry-run no rompe la estructura del markdown ensamblado: sigue
  habiendo 24 `###` de pregunta y ningún heading espurio.
- Una excepción de la API produce un fragmento con `status: "error"` y traza, no la ausencia
  del archivo.
- `demo_preguntas.py` sigue corriendo y ya no duplica los renderers.
- La suite existente pasa.

## Validación esperada

```bash
# Camino completo a costo cero
.venv/bin/python scripts/run_pregunta.py --id P01 --variant both --dry-run
.venv/bin/python scripts/build_respuestas.py --only P01
.venv/bin/python -m pytest -q
```

## Fuera de alcance

- La corrida real contra la API y su orquestación con subagentes (HANK-TECH-084).
- Cambiar el contrato de las tools de graficado (HANK-TECH-071, `Lote_id`).

## Tickets relacionados

- Depende de: HANK-TECH-081.
- Bloquea: HANK-TECH-084.
- Relacionado: HANK-TECH-087 (la corrección del `--output` de `demo_preguntas.py` se hace acá).
- Decisiones: HANK-ADR-020.
