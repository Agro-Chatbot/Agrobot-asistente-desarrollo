---
domain: tech
type: tech-ticket
---

# HANK-TECH-079 — Orquestación del jurado: `run-jurado.sh`

## Objetivo

Implementar `run-jurado.sh`: el script headless que, por cada pregunta respondida, invoca a los
tres jurados, recoge sus boletas, calcula el veredicto por mayoría y lo persiste en el registro.

## Contexto

HANK-ADR-017 define el jurado (`data-analyst`, `code-reviewer`, `evaluador-dominio`) y la boleta;
HANK-ADR-018 define dónde se persisten los votos. Falta la pieza que los conecta y la hace repetible:
la evaluación tiene que poder volver a correrse cada vez que se regeneran las respuestas, o el
registro se convierte en una foto vieja.

Sigue el patrón de los scripts headless del proyecto (`run-sanity.sh`, `run-docs.sh`): invoca a
Claude en modo no interactivo, parsea el resultado y escribe artefactos acotados.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- HANK-TECH-076 (el registro donde persistir).
- HANK-TECH-078 (el tercer jurado tiene que existir).

## Tareas

- [ ] Crear `run-jurado.sh` con la interfaz:
  - sin argumentos: vota todas las preguntas con `respondida: true` y sin votos.
  - `--pregunta <id>`: vota solo esa (ej. `00-preguntas_ejemplo:20`).
  - `--todas`: revota todas, incluidas las que ya tienen votos.
  - `--dry-run`: lista qué preguntas se votarían y con qué jurados, sin invocar nada.
- [ ] Por cada pregunta, armar el contexto que reciben los tres jurados: enunciado, `tool_call` y
      el bloque de respuesta correspondiente de `00-preguntas_respondidas.md`. Los tres reciben lo
      mismo — la diferencia está en su criterio, no en su información.
- [ ] Invocar los tres jurados y parsear su boleta JSON (`veredicto`, `score`, `dimension`,
      `motivo`). Boleta ilegible o agente que falla: registrar el voto como `error` con el motivo,
      no abortar la corrida entera — el mismo criterio que ya se aplicó en `answer_trace`
      (HANK-TECH-053) para no perder un batch por un paso que falla.
- [ ] Calcular `veredicto_final` por mayoría simple. Empate o tres veredictos distintos →
      `sin_consenso`. Registrar el conteo (`"2-1"`) y la fecha.
- [ ] Persistir vía `scripts/validacion_preguntas.py` (no escribir el JSON a mano desde bash).
      **Idempotente**: revotar una pregunta reemplaza sus votos, no los acumula duplicados.
- [ ] Regenerar `VALIDACION.md` al terminar.
- [ ] Registrar el script en el routing de `CLAUDE.md` con sus activadores.
- [ ] Guardar el resultado crudo de cada corrida en `history/` siguiendo la convención de
      `run-ticket.sh`, para poder auditar una boleta después.

## Criterios de aceptación

- `./run-jurado.sh --dry-run` lista las preguntas a votar sin invocar ningún agente ni escribir
  nada.
- `./run-jurado.sh --pregunta 00-preguntas_ejemplo:20` deja tres votos en esa pregunta y no toca
  ninguna otra.
- Revotar la misma pregunta reemplaza los tres votos; no quedan seis.
- Un jurado que devuelve una boleta ilegible queda registrado como voto `error` y la corrida sigue.
- `VALIDACION.md` refleja los veredictos tras la corrida.

## Validación esperada

```bash
./run-jurado.sh --dry-run
./run-jurado.sh --pregunta 00-preguntas_ejemplo:20
python3 -c "
import json; d=json.load(open('docs/preguntas/validacion/validacion.json'))
p = [x for x in d['preguntas'] if x['numero']==20][0]
print(len(p['votos']), 'votos'); print(p['veredicto_final'])
"
./run-jurado.sh --pregunta 00-preguntas_ejemplo:20   # idempotencia: sigue habiendo 3 votos
```

## Fuera de alcance

- La corrida completa sobre las 20 preguntas (HANK-TECH-080).
- Corregir lo que el jurado rechace: el jurado vota, no corrige (HANK-ADR-017).
- Modificar los agentes jurados (HANK-TECH-078 crea el que falta).

## Tickets relacionados

- Depende de: HANK-TECH-076, HANK-TECH-078. Bloquea: HANK-TECH-080. Padre: HANK-TECH-069.
- Decisiones: HANK-ADR-017, HANK-ADR-018.
