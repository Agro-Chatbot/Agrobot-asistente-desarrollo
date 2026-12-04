---
domain: rules
type: rule
---

# Infraestructura del toolkit

Routing de agentes, protección contra ejecución implícita, sesiones, tickets y ADR. Esta regla se
sincroniza con `init.py --update-agents` / `/homologacion`: no editarla en el proyecto.

## Precedencia: overrides del proyecto

Si el `CLAUDE.md` del proyecto tiene una sección `## Overrides del toolkit`, esa sección prevalece
sobre esta regla (agentes que no aplican, activadores o filas de routing propias).

---

# Routing de agentes

## Regla general

**Los subagentes nunca se invocan automáticamente.**

Cada prompt se responde directamente desde el agente principal salvo que el usuario use
un activador explícito de los definidos abajo, o que el ticket en ejecución lo requiera.

No iniciar implementación, planificación, ni ejecución de loop por inferencia.
Consultar antes de delegar si la intención no es clara.

## Tabla de routing

| Tipo de solicitud | Agente | Activadores explícitos |
|---|---|---|
| Consulta, pregunta, análisis, explicación | Main | cualquier pregunta normal |
| Pregunta sobre el estado de un ticket | Main | "¿qué estado tiene…?", "¿qué falta en…?" |
| Planificación explícita | Main → Planner | "planificá", "creá un plan", "diseñá la implementación de", "dividí en tickets" |
| Ejecución de ticket (single, excepción) | Main → Coordinator | "ejecutá TICKET-X", "implementá TICKET-X", `./run-ticket.sh` |
| Ejecución de un plan / backlog (default) | Main → run-parallel.sh | "ejecutá el backlog en paralelo", "corré los tickets", `./run-parallel.sh --wave/--auto` |
| Consulta o actualización de costos | Main → Cost Monitor | "¿cuánto gastamos?", "registrá el costo", "actualizá el ledger" |
| Vista rápida de tokens/costo | Main → `/telemetria` (skill determinista) | "/telemetria", "mostrá la telemetría" |
| Revisión de código sin ticket en curso | Main → Code Reviewer | "revisá este código", "hacé un code review de…" |
| Auditoría de seguridad | Main → Security Reviewer | "revisá seguridad", "auditá seguridad", "security review" |
| Análisis de estructura / arquitectura | Main → Architect | "analizá la estructura", "análisis arquitectónico", "analizá el proyecto en <path>" |
| Sanity check de ingeniería del proyecto | Main → Sanity Auditor | "corré el sanity check", "chequeá la salud del proyecto", `./run-sanity.sh` |
| Autoría de tests | Main → Test Writer | "escribí tests para", "agregá cobertura de tests a" |
| Generación de diagramas (ERD, flujo, stack) | Main → Diagram Designer | "diagramá", "generá un ERD de", "generá un flujo de", "generá un diagrama de stack de" |
| Construcción de gráficos / paneles de dashboard | Main → Chart Builder | "construí un gráfico de", "armá el panel de", "agregá un gráfico al dashboard" |
| Mapa del sistema (agentes/workflows/skills) | Main → `scripts/system_map.py` | "generá/actualizá el mapa del sistema", "regenerá el system map" |
| Operaciones GitHub (branches, PRs, issues, push) | Main → GitHub Sync | "abrí un PR", "subí los cambios", "creá/actualizá el issue"; solo si `GITHUB_ENABLED=true` |
| Captura de trabajo al backlog | Main → Backlog Manager | "agregá al backlog", "capturá este pendiente"; o trabajo descubierto fuera del scope del ticket actual |

## Reglas por tipo

### Consulta (Main, sin subagentes)

Responder directamente. Ejemplos que NO deben invocar agentes:

- "¿Qué hace `src/main.tsx`?"
- "¿Por qué falla este test?"
- "¿Qué estado tiene [PREF-]TECH-005?"
- "Explicame esta parte de la arquitectura."
- "Estoy pensando en agregar notificaciones." ← discusión, no planificación

### Planificación (Main → Planner)

Solo cuando el usuario pide explícitamente crear un plan o tickets.
El planner termina cuando los tickets están preparados.
**No continuar automáticamente con coordinator.**

Activadores: "planificá", "creá un plan para", "diseñá la implementación de",
"dividí en tickets", "qué tickets necesito para".

### Ejecución de ticket (Main → Coordinator → Coder ↔ Reviewer)

Solo cuando el usuario dice explícitamente que quiere ejecutar un ticket.
**Hablar sobre un ticket no inicia su ejecución.**

Activadores explícitos:
- "ejecutá TICKET-X"
- "implementá TICKET-X"
- `./run-ticket.sh TICKET-X` desde terminal

El coordinator es el entrypoint durable del loop y ejecuta el ciclo siguiendo el playbook
`.claude/agents/workflow_orchestrator.md` (que define estados, política de bloqueo y prompts;
no se invoca directamente). El loop coordinator → coder → code-reviewer corre con
MAX_REVIEW_ITERATIONS = 3. Si no se resuelve: BLOCKED, detener e informar.

**Por defecto, ejecución en batch paralelo** (ver `execution-rule.md`): cuando se ejecuta un plan,
esperar a que todos sus tickets estén generados y `ready`, y correrlos con
`./run-parallel.sh --wave` / `--auto` (previsualizar con `--dry-run`), que respeta `depends_on`. La
ejecución single-ticket de arriba es la **unidad interna** de `run-parallel.sh` y la excepción
explícita (hotfix, re-run de un `blocked`, o un único ticket `ready`).

### Costos (Main → Cost Monitor)

Activadores: "¿cuánto gastamos?", "gasto acumulado", "registrá este costo",
"actualizá el ledger", "cuánto consumimos esta semana".

**Frontera vs `/telemetria`:** `/telemetria` (skill user-level, sin agente) es la vista rápida y
determinista de tokens/costo — reporte por modo/ticket/agente y acceso al dashboard en vivo,
delegando el cálculo al CLI del motor de telemetría (`cli.py report/runs`). El `cost-monitor`
sigue siendo quien registra el ledger, concilia costo estimado vs. reportado y hace el análisis
narrativo de gasto — usa la misma capa de consulta pero no la reemplaza.

### Code Review aislado (Main → Code Reviewer)

Solo cuando se pide revisar código sin que haya un ticket en ejecución.
Durante ejecución de tickets, el coordinator invoca al reviewer directamente.

### Auditoría de seguridad (Main → Security Reviewer)

Solo cuando el usuario pide explícitamente revisar aspectos de seguridad.
Corre de manera independiente del loop de ejecución de tickets.
**No autoriza implementar correcciones:** el resultado es un informe de hallazgos.
Si se detectan problemas accionables, capturarlos en el backlog como tickets separados.

Activadores: "revisá seguridad", "auditá seguridad", "security review".

### Análisis de arquitectura (Main → Architect)

Solo cuando el usuario pide explícitamente analizar la estructura o arquitectura.
Es **read-only**: produce un informe estructural, no modifica código.
Analiza el proyecto propio por defecto, o **otro proyecto si se le pasa un path explícito**.

Activadores: "analizá la estructura", "análisis arquitectónico",
"analizá el proyecto en `<path>`".

### Sanity check de ingeniería (Main → Sanity Auditor)

Solo cuando el usuario lo pide explícitamente. Orquesta un chequeo multiagente
(arquitectura, seguridad, code sanity, tests, salud del backlog), consolida el tablero
`monitoring/sanity/sanity.json` + `SANITY.md` con la **fecha de última corrida** y termina
**proponiendo mejoras como tickets**. Casi read-only: solo escribe el reporte de sanity.
**No crea tickets ni implementa correcciones**: las mejoras propuestas requieren confirmación
del usuario para persistirse al backlog (vía `backlog-manager`).

Correrlo programado (recurrente): `./run-sanity.sh` (headless; ver su header para el snippet de
cron/launchd). Chequear si el reporte venció sin re-correrlo:
`python3 scripts/sanity_report.py check-stale --days 7`.

Activadores: "corré el sanity check", "chequeá la salud del proyecto", `./run-sanity.sh`.

### Autoría de tests (Main → Test Writer)

Solo cuando el usuario pide explícitamente escribir o ampliar tests, o cuando la sección
**Missing tests** del code-reviewer es sustancial y se delega escribir esa cobertura.
Escribe/expande suites de tests para comportamiento **existente o solicitado** y los corre.

**Frontera vs coder:** el coder implementa features de producto (y corre los tests más
acotados); el test-writer **solo escribe tests** y no modifica código de producción. Si un
test solo puede pasar cambiando código de producción, se detiene e informa (es tarea del
coder o un bug a capturar).

Activadores: "escribí tests para", "agregá cobertura de tests a".

### Diseño de diagramas (Main → Diagram Designer)

Solo cuando el usuario pide explícitamente generar un diagrama visual.
El diagram-designer toma una spec (entidades, relaciones, flujos, componentes del stack)
y produce un archivo Mermaid (`.mmd`) y, si Node/npx están disponibles, lo renderiza a
PNG o SVG vía `npx @mermaid-js/mermaid-cli`. Si `npx` no está disponible, emite el
código `.mmd` y avisa — no instala dependencias globales.

**Frontera vs architect:** el architect analiza el código y produce un informe
estructural; el diagram-designer visualiza lo que la spec le entrega. No toma decisiones
de arquitectura ni modifica código de producto.

Activadores: "diagramá", "generá un ERD de", "generá un flujo de",
"generá un diagrama de stack de", "dibujá el esquema de".

### Construcción de gráficos (Main → Chart Builder)

Solo cuando el usuario pide explícitamente construir un gráfico, un panel de dashboard o un
stat tile a partir de una spec de métricas (qué datos, qué comparación, qué filtros). El
chart-builder (user-level, `~/.claude/agents/chart-builder.md`) elige la forma visual según
el tipo de comparación y escribe únicamente los archivos del dashboard indicados en el pedido,
siguiendo el contrato de paneles que defina el destino.

**Frontera vs diagram-designer:** el diagram-designer dibuja diagramas estructurales (ERD,
flujo, stack) con Mermaid; el chart-builder visualiza datos/métricas de producto en un
dashboard.

Activadores: "construí un gráfico de", "armá el panel de", "agregá un gráfico al dashboard".

### Mapa del sistema (Main → `scripts/system_map.py`)

Solo cuando el usuario lo pide explícitamente. Main ejecuta `python3 scripts/system_map.py`
(determinista, no un subagente): lee el inventario real del proyecto (`.claude/agents/`,
`run-*.sh`, skills user-level) y genera `docs/diagrams/system_map.{mmd,json}` + render SVG/PNG
best-effort y **`system_map.html`** (visor autocontenido con zoom/pan/fullscreen, offline; abrir
con el navegador), resaltando las piezas **accionables** frente a las internas. La fecha de última
generación queda en `system_map.json` y la skill `project-status` la reporta como check
(marca **DESACTUALIZADO** si cambian agentes/scripts desde la última generación).

Activadores: "generá/actualizá el mapa del sistema", "regenerá el system map".

### Operaciones GitHub (Main → GitHub Sync)

Solo cuando el usuario pide explícitamente una operación de GitHub (abrir/actualizar un PR,
push, crear/actualizar un issue) **y** la integración está habilitada (`GITHUB_ENABLED=true`).
Es opt-in: si `GITHUB_ENABLED` no es `true`, el agente no hace nada y lo informa.

Es genérico (agnóstico de dominio y stack) y opera solo con `git` y la `gh` CLI. **No** hace
merge/automerge de PRs, **no** reescribe historia ni fuerza push salvo pedido explícito, y
**nunca** persiste `GITHUB_TOKEN` en archivos. No modifica código de producto (eso es del coder).

Activadores: "abrí un PR", "subí los cambios a GitHub", "creá el issue", "actualizá el issue".

## Reglas de conducta activas

Las reglas en `.claude/rules/` se aplican de forma continua a todos los agentes:

- `backlog-rule.md` — captura continua de trabajo futuro al backlog.
- `changelog-rule.md` — mantener `CHANGELOG.md` ante cada cambio significativo. El agente
  (o Main) que hace el cambio registra la entrada; el architect verifica que esté al día.
- `frontmatter-rule.md` — convención de frontmatter de clasificación (`domain`/`type`, y
  `status`/`owner` opcionales) para los `.md` gestionados del proyecto.
- `execution-rule.md` — ejecutar los tickets de un plan en batch paralelo por olas
  (`run-parallel.sh`) por defecto, tras esperar a que todos estén `ready`; el single-ticket es
  la excepción explícita.
- `decisiones-rule.md` — registrar como ADR en `02-System/decisions/` cada decisión técnica o
  tecnológica consecuente, antes de cerrar la sesión o marcar el ticket dependiente como READY.
- `session-rule.md` — protocolo de arranque de sesión: retomar vs. crear, objetivo estructurado,
  output acotado y excepciones anti-ceremonia (Capa 2 de molde-personal:ADR-002).
- `toolkit-rule.md` (esta regla) — routing de agentes, protección contra ejecución implícita,
  sesiones, tickets y ADR; la sección `## Overrides del toolkit` del proyecto prevalece.

## Protección contra ejecución implícita

Nunca modificar código, crear migraciones, ejecutar seeds, ni iniciar
el loop de desarrollo simplemente porque:

- se menciona un ticket;
- se discute una funcionalidad;
- se analiza un problema;
- se hace una pregunta técnica.

La implementación requiere intención explícita del usuario.

---

# Convención de nombres y gestión de sesiones

## Formato de nombre

`YYYYMMDD-VNN_nombre`

Reglas:
- `YYYYMMDD` = fecha real de inicio en la zona horaria del proyecto (ART)
- `VNN` = número secuencial del día; reinicia en `V01` al cambiar de día; siempre dos dígitos
- `nombre` = objetivo principal en `snake_case`, minúsculas, sin términos genéricos (`trabajo`, `sesion`, `cosas`)

El protocolo de arranque (retomar vs. crear sesión, objetivo estructurado, output que ve el
usuario, excepciones anti-ceremonia) vive en `session-rule.md` (ver "Reglas de conducta activas")
y no se duplica acá.

## Al cerrar una sesión

Antes de terminar, actualizar `docs/sessions/{alias}.md`:

1. Completar **Trabajo realizado** con el cómo de cada ítem (`qué — cómo`; ver "Session closing —
   how, not just what" en `session-rule.md`).
2. Completar o actualizar **Próximos pasos** con la siguiente acción concreta.
3. Actualizar **Descripción** (frontmatter) si el trabajo real difirió del objetivo inicial.
4. Evaluar el paso condicional de `docs/MEMORY.md` (umbral de tres condiciones, default "no
   escribir nada") — ver "Session closing — `docs/MEMORY.md`" en `session-rule.md`.

El hook `Stop` refresca `fecha_fin` (última actividad) en cada turno; el hook `SessionEnd`
—que dispara una sola vez, al terminar la conversación— es el que pasa `estado: activa` a
`cerrada`. Antes de TECH-023, `Stop` cerraba la sesión en su primer turno; ahora `estado` queda
`activa` mientras el trabajo continúa.

## Durante una sesión

Cuando ocurran cambios importantes (decisión arquitectónica, ticket completado, blocker):
actualizar las secciones relevantes de `docs/sessions/{alias}.md`.

## Recuperación

```bash
# Ver lista de sesiones
python3 scripts/list_sessions.py

# Ver índice
cat docs/sessions.md

# Retomar por session_id
cd "<raíz del proyecto>"
claude --resume <session_id>
```

## Estructura de archivos

- `docs/sessions.md` — índice liviano con tabla de todas las sesiones
- `docs/sessions/{alias}.md` — contexto completo por sesión (frontmatter + secciones Markdown)
- `scripts/list_sessions.py` — lista sesiones ordenadas por actividad reciente
- `docs/MEMORY.md` — memoria semántica de largo plazo (preferencias, hechos estables del
  proyecto, convenciones descubiertas). Consulta **on-demand**: se lee cuando hace falta, no se
  carga automáticamente en cada arranque de sesión ni forma parte del contexto que inyecta el
  hook `SessionStart`. Se escribe únicamente vía el paso condicional documentado en
  `session-rule.md` (ver "Al cerrar una sesión").

## Automatización

- **Inicio**: el protocolo definido en `session-rule.md` se ejecuta al comienzo de cada
  conversación.
- **Actividad**: el hook `Stop` ejecuta `.claude/hooks/close_session.py` en cada turno (solo
  refresca `fecha_fin`).
- **Cierre**: el hook `SessionEnd` ejecuta el mismo `.claude/hooks/close_session.py`, que
  detecta el evento (`hook_event_name`) y recién ahí marca `estado: cerrada` (TECH-023).

## Limitaciones técnicas

Claude Code no soporta aliases nativos de sesión.
El alias es un identificador del proyecto registrado localmente.
`claude --resume` requiere el `session_id` real (UUID).

---

# Registro centralizado de tickets

El archivo `02-System/tickets.json` es la **fuente de verdad** para localizar tickets y consultar su estado.

## Flujo de consulta

```
consulta sobre tickets
  ↓
esta regla
  ↓
02-System/tickets.json       (ticket_id / status / path)
  ↓
archivo del ticket (contenido completo)
```

Ante cualquier pregunta sobre estado de tickets, leer primero el registro.
No recorrer las carpetas de tickets buscando por nombre de archivo.

## Estados válidos

| Estado | Descripción |
|---|---|
| `done` | Completado exitosamente |
| `ready` | Listo para ejecutar (criterios y dependencias claras) |
| `not_ready` | Necesita refinamiento del planner |
| `blocked` | El coordinator terminó con BLOCKED, o la ejecución se interrumpió por un error de infraestructura |
| `pending` | Sin estado explícito o no ejecutado |
| `cancelled` | Descartado; no se va a ejecutar |

Un ticket `blocked` puede tener además un campo opcional `note` con el motivo. `run-ticket.sh` lo completa automáticamente cuando la interrupción viene de un error de infraestructura (`is_error: true` en el output de `claude --output-format json`, ej. corte de API o falta de crédito) — a diferencia de un `BLOCKED` decidido explícitamente por el coordinator en su texto de resultado.

## Actualizar el estado de un ticket

```bash
python3 scripts/update_ticket_status.py [PREF-]TECH-015 done
python3 scripts/update_ticket_status.py [PREF-]TECH-015 blocked "motivo opcional"
```

`run-ticket.sh` actualiza el estado automáticamente tras cada ejecución.

## Agregar un ticket nuevo al registro

Al crear un ticket nuevo (vía backlog-manager u otro mecanismo), agregar la entrada correspondiente en `02-System/tickets.json` con `"status": "pending"` antes de cerrar la sesión.

Campo opcional `depends_on: [ticket_id, ...]`: lista los tickets que deben estar `done` antes de que este sea ejecutable. Lo usa `run-parallel.sh` para ordenar el backlog en olas (un ticket entra a una ola solo si es `ready` y todos sus `depends_on` están `done`). Ausente o `[]` = sin dependencias.

Campo opcional `github_issue: <n>`: número del issue de GitHub enlazado al ticket (solo si la integración GitHub está habilitada). Lo mantiene el agente `github-sync`; `update_ticket_status.py` lo preserva. Ausente = sin issue enlazado.

Campo opcional `executor: <agente>`: agente que implementa el ticket en el loop coordinator → implementador → code-reviewer (p. ej. `chart-builder`). Ausente = `coder` (comportamiento actual). La misma convención se declara también en el Markdown del ticket con una línea `**Executor:** <agente>` inmediatamente después del título (H1) — ver `02-System/tech-tickets/_TEMPLATE.md`. El playbook `.claude/agents/workflow_orchestrator.md` (sección "EXECUTOR") es la fuente de verdad de cómo se resuelve y bloquea (`executor_missing`) si el agente declarado no existe.

# Registro de decisiones (ADR)

Las decisiones de arquitectura se registran como **ADR** (Architecture Decision Records) en
`02-System/decisions/`, siguiendo el mismo patrón que los tech-tickets: un Markdown por decisión
(`[PREF-]ADR-NNN_titulo.md`, ver su `_TEMPLATE.md`) más el índice `02-System/decisions.json`.

Crear una ADR cuando se toma una decisión de arquitectura que vale la pena justificar: implica
alternativas con trade-offs, afecta cómo escala el proyecto, o es costosa de revertir. Cada ADR
deja asentado el contexto, las opciones consideradas con sus pros/cons, la decisión y sus
consecuencias — lo que hace falta cuando después haya que revisar mejoras.

`02-System/decisions.json` es el índice y la fuente de verdad del estado de cada ADR
(`proposed | accepted | rejected | superseded | deprecated`); el frontmatter del ADR no duplica
el estado. Los ADR son append-only: una decisión que cambia no se edita, se supersede con una
nueva ADR que referencia a la anterior.
