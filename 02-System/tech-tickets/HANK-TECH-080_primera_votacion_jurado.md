---
domain: tech
type: tech-ticket
---

# HANK-TECH-080 — Primera votación del jurado sobre las 20 preguntas

## Objetivo

Correr el jurado completo sobre las 20 preguntas respondidas, consolidar `VALIDACION.md` y dejar
la **línea de base** contra la que se van a comparar los fixes del EDA.

## Contexto

Último eslabón del registro de validación. Es la corrida que convierte el mecanismo en dato: hasta
acá hay un esquema, un script y un jurado, pero ninguna respuesta evaluada.

Corre **antes** de los fixes (HANK-TECH-070..074) a propósito: si se corrigiera primero, no quedaría
registro de qué estaba mal y el antes/después de HANK-TECH-074 no tendría contra qué compararse.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- HANK-TECH-077 (los errores del EDA sembrados).
- HANK-TECH-079 (el orquestador).

## Tareas

- [ ] Correr `./run-jurado.sh --dry-run` y confirmar que va a votar las 20 preguntas respondidas.
- [ ] Correr `./run-jurado.sh` completo. Consume API real: 20 preguntas × 3 jurados.
- [ ] Regenerar `VALIDACION.md` y revisar la distribución de veredictos.
- [ ] **Chequeo de calidad del jurado**, no solo de las respuestas: verificar que los tres jurados
      no estén escribiendo el mismo motivo. Si coinciden sistemáticamente, el jurado tiene un
      criterio y no tres, y hay que revisar los prompts antes de dar la corrida por buena — es el
      modo de falla que HANK-ADR-017 anticipa.
- [ ] Contrastar los veredictos contra los errores ya sembrados: las preguntas 7 y 20 deberían
      salir `rechaza`. Si salen `aprueba`, el jurado no está detectando errores que ya sabemos que
      existen, y eso es un hallazgo sobre el jurado.
- [ ] Reportar: distribución de veredictos, cuántas `sin_consenso`, y en qué preguntas el jurado
      discrepó del EDA (en cualquier dirección).
- [ ] Capturar al backlog el trabajo derivado que aparezca, sin implementarlo.

## Criterios de aceptación

- Las 20 preguntas respondidas tienen tres votos cada una y un `veredicto_final`.
- `VALIDACION.md` está regenerado y sus contadores coinciden con el JSON.
- Las preguntas 7 y 20 tienen `veredicto_final: rechaza`, o el informe explica por qué no.
- El reporte documenta si los tres jurados aportaron criterios distintos o convergieron.

## Validación esperada

```bash
./run-jurado.sh
python3 scripts/validacion_preguntas.py render
python3 -c "
import json; from collections import Counter
d=json.load(open('docs/preguntas/validacion/validacion.json'))
print(Counter(p['veredicto_final']['valor'] for p in d['preguntas'] if p['veredicto_final']))
print(Counter(v['agente'] for p in d['preguntas'] for v in p['votos']))
"
head -25 docs/preguntas/validacion/VALIDACION.md
```

## Fuera de alcance

- Corregir lo que el jurado rechace (HANK-TECH-070..074).
- Regenerar las respuestas (HANK-TECH-074).
- Cambiar los prompts de los jurados a mitad de corrida: si hay que calibrarlos, se documenta y se
  vuelve a correr entero, no se mezclan dos calibraciones en el mismo registro.

## Tickets relacionados

- Depende de: HANK-TECH-077, HANK-TECH-079. Bloquea: HANK-TECH-074. Padre: HANK-TECH-069.
- Decisiones: HANK-ADR-017, HANK-ADR-018.

## Notas de la corrida

Corrida ejecutada el 2026-09-10 contra `docs/preguntas/00-preguntas_ejemplo.md` /
`docs/preguntas/00-preguntas_respondidas.md`. Resultado autoritativo: el que está actualmente
persistido en `docs/preguntas/validacion/validacion.json` (no hace falta re-ejecutar nada para
reproducir estas notas).

**Distribución final de veredictos** (14 de 20 preguntas con los tres votos y
`veredicto_final`; las 6 restantes — #10, #12, #13, #14, #16, #18 — quedan sin votar por gaps
de datos preexistentes, ver HANK-TECH-092):

- `aprueba_con_reservas`: 7 (#01, #05, #06, #08, #11, #15, #19)
- `rechaza`: 3 (#02, #07, #20)
- `sin_consenso`: 4 (#03, #04, #09, #17)

**Contraste contra los errores sembrados (HANK-TECH-077):** las preguntas #07 y #20 dieron
`veredicto_final: rechaza`, como se esperaba — el jurado detectó ambos errores sembrados a
propósito (agregación `sum` de una tasa diaria en #07, `pie_chart` de superficie sobreestimando
Campo natural en #20).

**Análisis de convergencia/divergencia, corregido:** de las 4 preguntas `sin_consenso`, solo
`:03` y `:04` son desacuerdo genuino entre las tres dimensiones (los tres jurados emitieron un
voto real y discreparon: `data-analyst` y `code-reviewer` aprueban, `evaluador-dominio`
rechaza). `:09` y `:17` no son una discrepancia real de tres criterios: cada una tiene solo dos
votos reales en desacuerdo (`data-analyst` vs. `evaluador-dominio`) más un voto `error` de
`code-reviewer` (boleta no parseable), por lo que ninguno de los dos veredictos reales alcanza
mayoría propia. De las 14 preguntas votadas, 6 (43% — `:06`, `:08`, `:09`, `:15`, `:17`, `:19`)
tienen al menos un voto `error` en vez de un veredicto real, concentrados en `code-reviewer`. La
tasa de error de boleta del jurado `code-reviewer` queda para investigación aparte en
**HANK-TECH-093**.

**Inestabilidad entre corridas (no determinismo):** el jurado se corrió más de una vez sobre el
mismo conjunto de preguntas (evidencia en `history/jurado/`, con `session_id` y costos
distintos para las mismas preguntas en cada corrida). Al menos 2 veredictos cambiaron de
categoría solo por re-ejecutarse: `:11` pasó de `sin_consenso (1-1-1)` a `aprueba_con_reservas
(3)`, y `:15` de `sin_consenso (1-1-1)` a `aprueba_con_reservas (2-1)`. La corrida
autoritativa/final es la que quedó persistida en `validacion.json`; no se requiere volver a
correr el jurado para estas notas. La investigación a fondo de esta inestabilidad queda en
**HANK-TECH-095**.

**Trabajo derivado capturado al backlog** (no implementado en este ticket): HANK-TECH-092
(completar respuestas faltantes de #12 y #14 y revotarlas), HANK-TECH-093 (reducir la tasa de error
de boleta del jurado `code-reviewer`), HANK-TECH-094 (precisar `errores_detectados` contra el
`tool_call` real de cada pregunta), HANK-TECH-095 (evaluar la estabilidad del veredicto entre
corridas repetidas).
