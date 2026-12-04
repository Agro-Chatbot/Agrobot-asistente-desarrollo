---
domain: tech
type: tech-ticket
---

# HANK-TECH-078 — Agente `evaluador-dominio` + registro en el routing

## Objetivo

Crear el tercer jurado: un agente que evalúe cada respuesta del chatbot desde el criterio de un
productor rural — si el número es accionable, si las unidades son las que él usa, si una salvedad
ausente lo puede llevar a una decisión de manejo equivocada.

## Contexto

HANK-ADR-017 define un jurado de tres criterios ortogonales. Dos ya existen: `data-analyst` (¿el número
se sostiene en los datos?) y `code-reviewer` (¿la tool call fue la correcta según el schema?).
Falta el que mira lo que ninguno de los dos mira: **si la respuesta le sirve a quien la va a usar**.

Es el criterio que más importa en este proyecto y el que no tiene dueño: una respuesta puede ser
numéricamente correcta y aun así inútil o peligrosa para un productor —por ejemplo, dar capacidad
de carga sin aclarar que es potencial máxima y no descuenta pisoteo, que es exactamente la nota que
`soporte_animal` sí incluye y que un evaluador de dominio debería exigir.

Va a nivel proyecto (`.claude/agents/`), no user-level: el criterio es forrajero/ganadero, no
genérico.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

Ninguna.

## Tareas

- [ ] Crear `.claude/agents/evaluador-dominio.md` con frontmatter según `frontmatter-rule.md`:
      `name`, `description`, `model: inherit`, `tools: Read, Grep, Glob`, `maxTurns: 20`,
      `domain: agents`, `type: agent`. Read-only: su producto es una boleta, no un archivo.
- [ ] Cuerpo del agente:
  - **Rol**: evaluador de utilidad de dominio. Recibe una pregunta, la tool call que el agente
    eligió y la respuesta que dio; juzga si le sirve a un productor rural de la Cuenca del Salado.
  - **Criterios explícitos**: ¿el número está en las unidades que el productor usa (kg MS/ha/día,
    EV, ha, raciones)? ¿es accionable o es una curiosidad? ¿faltan salvedades sin las cuales una
    decisión de manejo sale mal? ¿la respuesta afirma más de lo que el dato sostiene?
  - **Contexto de dominio**: referenciar `CLAUDE.md` (casos de uso), `docs/00-primeras_aproximaciones.md`
    y las ADR de dominio (HANK-ADR-006 campaña, HANK-ADR-007 estaciones, HANK-ADR-010 soporte animal).
  - **Formato de salida obligatorio**: un JSON con `veredicto`
    (`aprueba` / `aprueba_con_reservas` / `rechaza`), `score` 1-5, `dimension` y `motivo` en una
    línea. Nada más — el orquestador lo persiste tal cual.
  - **Qué NO hace**: no corrige la respuesta, no propone código, no evalúa si la tool call es
    válida según el schema (eso es del `code-reviewer`) ni si el número se sostiene en los datos
    (eso es del `data-analyst`). Si detecta algo fuera de su criterio, lo dice en el motivo y
    vota igual.
- [ ] Registrar en `CLAUDE.md`: fila en la tabla de routing y sección propia en "Reglas por tipo",
      con las fronteras vs `code-reviewer` y vs `data-analyst`, y los activadores
      ("evaluá esta respuesta", "¿esto le sirve a un productor?", `./run-jurado.sh`).
- [ ] Regenerar el mapa del sistema para que el agente aparezca en él.

## Criterios de aceptación

- El agente aparece en la lista de agentes disponibles de una sesión nueva.
- Delegarle la pregunta 14 (soporte animal) con su respuesta devuelve una boleta JSON válida con
  los cuatro campos.
- El cuerpo del agente deja escrito qué NO evalúa, para que el jurado no colapse en tres opiniones
  sobre lo mismo.
- `docs/diagrams/system_map.json` incluye `evaluador-dominio` tras regenerar el mapa.

## Fuera de alcance

- Orquestar la votación (HANK-TECH-079).
- Persistir votos en el registro (HANK-TECH-079/080).
- Cualquier cambio en código de producto.

## Tickets relacionados

- Bloquea: HANK-TECH-079. Padre: HANK-TECH-069.
- Decisiones: HANK-ADR-017.
