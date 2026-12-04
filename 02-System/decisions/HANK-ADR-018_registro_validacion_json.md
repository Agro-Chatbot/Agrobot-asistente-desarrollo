---
domain: tech
type: decision
---

# HANK-ADR-018 — Registro de validación: JSON fuente de verdad, tabla derivada, campos curados preservados

## Estado

`Aceptada`

(El estado vive en `02-System/decisions.json`; acá se refleja para lectura.)

## Fecha

2026-09-10

## Contexto

Las preguntas y respuestas del chatbot viven en Markdown (`docs/preguntas/`), y su evaluación
—errores detectados, validación manual, votos del jurado— necesita un lugar donde acumularse.

La tensión: las respuestas se **regeneran** (`scripts/demo_preguntas.py` las vuelve a producir cada
vez que cambia el código), mientras que la evaluación es **cara de producir** — una corrida del
jurado son 60 invocaciones, y la validación manual es tiempo de una persona. Si el registro se
reconstruye desde cero en cada sincronización, se pierde exactamente lo que costó.

## Opciones consideradas

### Opción A — JSON fuente de verdad + tabla derivada, con campos derivados y curados separados

Un `validacion.json` con una entrada por pregunta. Los campos que se leen de los `.md` (`id`,
`numero`, `pregunta`, `categoria`, `respondida`, `tool_call`) se regeneran en cada `sync`; los que
cuestan producir (`validacion_manual`, `errores_detectados`, `votos`, `veredicto_final`) se
preservan intactos. `VALIDACION.md` se renderiza desde el JSON y nunca se edita a mano.

- Pros: la evaluación sobrevive a cualquier regeneración de respuestas; el JSON es consultable por
  script y por agente ("¿la 7 está validada?"); la tabla se mantiene sola y no puede divergir del
  dato; una pregunta que desaparece del `.md` se marca `huerfana` en vez de borrarse, así que su
  historia de votos no se pierde.
- Contras: dos artefactos que mantener sincronizados; hay que ser disciplinado sobre qué campo es
  derivado y cuál curado, porque equivocarse en esa clasificación pisa trabajo humano.

### Opción B — Todo en Markdown

Una tabla en `VALIDACION.md` editada a mano, sin JSON.

- Pros: un solo archivo, legible sin herramientas.
- Contras: no es consultable por script; los votos (una lista anidada por pregunta, con agente,
  score y motivo) no entran en una celda de tabla sin volverse ilegibles; se desactualiza en
  silencio apenas cambian las preguntas.

### Opción C — Todo manual, sin script

- Pros: cero código.
- Contras: 20 preguntas × 3 votos por corrida mantenidos a mano es trabajo que no se va a hacer;
  el registro queda desactualizado a la primera regeneración.

## Decisión

Se elige **Opción A**. El criterio decisivo es la asimetría de costos: lo derivado es barato de
recalcular y lo curado es caro de producir, así que la única política sostenible es regenerar lo
primero y no tocar lo segundo. La separación explícita de campos derivados vs curados es la parte
que hace al registro sobrevivir, no un detalle de implementación.

Sigue el patrón que el toolkit ya usa —`system_map.py`, `sanity_report.py`, `tickets.json` +
Markdown— donde el JSON es la fuente de verdad y el Markdown la vista.

El `id` es `<archivo-sin-extensión>:<número a 2 dígitos>` (`00-preguntas_ejemplo:07`), con la ruta
completa en un campo aparte: estable frente a renombres de directorio y legible en una tabla.

## Consecuencias

- Positivas: la evaluación se acumula en vez de reiniciarse; se puede comparar el estado antes y
  después de un fix; la tabla resumen siempre refleja el JSON.
- Deuda / costo asumido: agregar un campo nuevo exige decidir de qué lado de la línea cae; las
  entradas huérfanas se acumulan y en algún momento habrá que podarlas a mano.
- Habilita: HANK-TECH-076, HANK-TECH-077, HANK-TECH-080 y la comparación antes/después de HANK-TECH-074.

## Relacionadas

- HANK-ADR-017 (jurado que produce los votos que este registro persiste)
- HANK-ADR-014 (mismo patrón: script determinista mide, artefacto legible se deriva)
- HANK-TECH-076 (origen de esta decisión)
