---
domain: tech
type: decision
---

# HANK-ADR-020 — Corrida por subagente y fragmentos JSON con ensamblado determinista

## Estado

`Aceptada`

(El estado vive en `02-System/decisions.json`; acá se refleja para lectura.)

## Fecha

2026-09-10

## Contexto

La segunda ronda de preguntas son 24 preguntas × 2 variantes = 48 corridas del loop agéntico,
cada una con 2-3 llamadas a la API. El precedente del proyecto, `scripts/demo_preguntas.py`, es
secuencial, tiene las preguntas hardcodeadas y escribe el markdown final de una sola pasada.

Correrlas en serie es lento y frágil: una excepción a mitad de camino pierde todo lo anterior.
Y el formato del documento va a cambiar más de una vez, mientras que las llamadas a la API son
lo caro.

## Opciones consideradas

### Opción A — Un script con concurrencia interna (ThreadPoolExecutor)

- Pros: un solo proceso, el CSV se carga una vez para las 48 corridas, reproducible con un
  comando.
- Contras: `matplotlib.pyplot` no es thread-safe y las tools lo usan; `llm.get_client()` es un
  singleton con lazy init sin lock; hay que reordenar los resultados a mano.

### Opción B — Un subagente de Claude Code por pregunta

- Pros: aislamiento real —cada subagente es un proceso aparte, así que los dos problemas de
  concurrencia desaparecen sin tocar el código de producción—; cada corrida falla sola.
- Contras: overhead de sesión por subagente; menos reproducible que un comando; el CSV se carga
  una vez por pregunta.

### Opción C — Markdown directo por corrida, sin fragmento intermedio

- Pros: menos piezas.
- Contras: cambiar el formato obliga a volver a gastar las 48 llamadas; "el archivo existe" no
  es un gate de validez; y clasificar respuestas después es regexear markdown.

## Decisión

Opción B para la ejecución, con fragmentos **JSON** intermedios (descartando C) y un ensamblador
determinista que produce el markdown final.

El criterio decisivo de B fue el aislamiento por proceso: evita tocar `charts.py` y `llm.py` solo
para poder correr un experimento. Se corre **una pregunta por subagente con sus dos variantes**
(24 subagentes, no 48): mismo wall clock, la mitad del overhead de sesión, y el CSV se carga una
vez por pregunta en vez de una por corrida.

El fragmento JSON separa lo caro (las llamadas) de lo barato (el render): cambiar el formato del
documento re-renderiza los 48 sin gastar API. Además es verificable por esquema, y el veredicto
del jurado (HANK-ADR-017) lee estructura en vez de texto.

Tres detalles que la decisión obliga a manejar:

- `answer_trace` **sí lanza** —su docstring dice que no, pero el primer `client.messages.create`
  no está protegido—, así que el runner captura amplio y **igual escribe el fragmento** con
  `status: "error"`. Que falte un fragmento debe significar siempre "el proceso murió", nunca
  "la API falló".
- El fragmento se escribe de forma **atómica** (`.tmp` + `os.replace`) y el ensamblador valida
  contenido, no existencia: un JSON truncado también existe.
- El `explanation` es texto libre del modelo y va sin fencear al documento: se sanitiza
  (headings degradados, `---` sueltos neutralizados, valla de backticks de longitud variable) o
  corrompe la estructura del markdown ensamblado.

## Consecuencias

- Positivas: una corrida fallida no arrastra a las demás; el formato del documento es
  reversible sin costo; la evidencia cruda queda auditable por pregunta.
- Deuda / costo asumido: 24 sesiones de subagente que solo ejecutan un comando; los fragmentos
  ocupan lugar en el repo (van a `docs/preguntas/01-preguntas/_fragmentos/`, no a `output/`,
  que está gitignoreado y perdería la evidencia); y la corrida no se reproduce con un único
  comando, hace falta la orquestación.
- A futuro: si aparece la necesidad de correr sets más grandes, la Opción A sigue disponible
  sobre las mismas piezas —el runner y el ensamblador no dependen de quién los invoque.

## Relacionadas

- Relacionada con: HANK-ADR-017 (jurado de validación, que consume estos fragmentos), HANK-ADR-018
  (registro de validación), HANK-ADR-019 (las dos variantes).
- Tickets: HANK-TECH-083, HANK-TECH-084, HANK-TECH-085.
