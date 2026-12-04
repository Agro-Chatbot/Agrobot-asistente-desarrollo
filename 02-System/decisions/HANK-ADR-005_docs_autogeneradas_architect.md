---
domain: tech
type: decision
---

# HANK-ADR-005 — Proceso de documentación autogenerada por el architect

## Estado

`Aceptada`

(El estado vive en `02-System/decisions.json`; acá se refleja para lectura.)

## Fecha

2026-09-08

## Contexto

El proyecto tiene dos mecanismos de documentación del sistema con naturaleza distinta:

- `scripts/system_map.py`: determinista; lee el filesystem y produce `docs/diagrams/system_map.{mmd,json,html}` sin llamar al LLM. Su contrato es estable y no debe modificarse.
- Prosa de arquitectura (`docs/arquitectura_sistema.md`) y de API (`docs/api_src_chatbot.md`): requieren razonamiento sobre el código, lo que implica invocar al LLM (agente `architect`) y tiene costo de tokens y API key on-demand.

La necesidad es generar esos dos archivos de prosa de forma reproducible, sin acoplar la lógica LLM al mapa determinista ni introducir un nuevo agente permanente.

Restricción adicional: el agente `architect` es read-only por diseño (tools: Read, Grep, Glob, Bash; sin Write), lo que impide que persista archivos por sí mismo.

## Opciones consideradas

### Eje 1: dónde vive la generación

#### Opción A — Integrar en `system_map.py`

- Pros: un solo punto de entrada para toda la documentación del sistema.
- Contras: rompe el contrato determinista del script; mezcla llamadas LLM con lógica de filesystem; dificulta el testing; aumenta la complejidad del script.

#### Opción B — Wrapper acoplado al mapa (extensión de `system_map.py`)

- Pros: reutiliza el mismo entrypoint.
- Contras: sigue acoplando generación LLM al mapa determinista; añade una dependencia implícita (API key) a un script que hoy puede correr offline.

#### Opción C — Proceso separado con activador propio (elegida)

- Pros: preserva el contrato de `system_map.py`; la API key es un requisito explícito solo del proceso de docs; activación bajo demanda; fácil de iterar de forma independiente.
- Contras: otro script a mantener; la frescura de los docs depende de que el usuario lo corra manualmente.

### Eje 2: quién persiste el archivo Markdown

#### Opción A — Darle `Write` al architect

- Pros: el propio agente persiste sin intermediario.
- Contras: rompe el principio de que el architect es read-only; introduce efectos secundarios difíciles de auditar y revertir.

#### Opción B — Agente nuevo dedicado con Write

- Pros: separación de responsabilidades clara.
- Contras: overhead de mantener un agente adicional para una tarea acotada; la complejidad no justifica la separación.

#### Opción C — Architect read-only + wrapper bash persiste el Markdown (elegida)

- Pros: respeta el diseño read-only del architect; sigue el precedente de `run-sanity.sh` (invoca `claude --agent architect --output-format json -p "..."`, captura el campo `result` del JSON y el wrapper lo escribe en disco); simple y auditable.
- Contras: el wrapper asume el formato de salida del architect; un cambio en ese formato requiere actualizar el wrapper.

## Decisión

Proceso separado (`run-docs.sh`) que invoca al agente `architect` en modo headless (`--output-format json`) y persiste los Markdown resultantes. El architect permanece read-only; el wrapper es responsable de escribir a disco. Patrón tomado de `run-sanity.sh`.

## Consecuencias

- Positivas: `system_map.py` mantiene su contrato determinista sin cambios; el architect no adquiere permisos de escritura; el proceso es invocable bajo demanda desde cualquier contexto con API key disponible.
- Deuda / costo asumido: cada ejecución consume tokens (costo on-demand de la API de Anthropic); la frescura de los docs es manual — no hay regeneración automática ante cambios en el código fuente.
- Archivos generados: `docs/arquitectura_sistema.md` y `docs/api_src_chatbot.md` (dos invocaciones separadas al architect).
- Habilita: HANK-TECH-044 (implementación de `run-docs.sh`); HANK-TECH-046 (política de frescura de los docs autogenerados).
- No bloquea: el routing del sistema (HANK-TECH-045) puede documentarse de forma independiente.

## Relacionadas

- Origina: HANK-TECH-043 (registro de esta ADR)
- Relacionada con: HANK-TECH-044 (implementación de `run-docs.sh`), HANK-TECH-045, HANK-TECH-046
- Sesión de origen: `FIRST_CLASS-HANk_V01-adding_definitions`
- Precedente de patrón: `run-sanity.sh`
