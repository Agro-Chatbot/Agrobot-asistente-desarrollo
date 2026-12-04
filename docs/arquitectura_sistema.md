<!-- Generado por run-docs.sh el 2026-09-08 04:23 -->
# Arquitectura del sistema agéntico

Este proyecto envuelve el chatbot forrajero (`src/chatbot/`, `app.py`) en un toolkit de
orquestación agéntica basado en subagentes de Claude Code, scripts de orquestación headless,
reglas de conducta continuas y un registro versionado de tickets y decisiones. El presente
documento describe esa capa agéntica: quién ejecuta qué, con qué herramientas y bajo qué
reglas.

## Agentes (.claude/agents/)

| Nombre | Descripción | Herramientas | Modelo |
|---|---|---|---|
| architect | Analista de estructura/arquitectura; mapea módulos, entrypoints y dependencias. Read-only: produce informe estructural (y la documentación autogenerada), no modifica código. | Read, Grep, Glob, Bash | inherit |
| backlog-manager | Mantiene el backlog: captura trabajo accionable descubierto, deduplica contra tickets existentes, actualiza relaciones/prioridades/estado. No implementa producto. | Read, Grep, Glob, Bash, Edit, Write | inherit |
| code-reviewer | Revisa los cambios de un ticket antes de darlo por hecho: bugs, regresiones, seguridad, tests faltantes, código muerto. Reporta; no corrige. | Read, Grep, Glob, Bash | inherit |
| coder | Implementa tickets bien definidos y cambios de código según spec o plan. Corre los tests acotados de su cambio. | Read, Glob, Grep, Edit, Write, Bash | sonnet |
| coordinator | Entrypoint durable de los loops del proyecto; sostiene el loop, delega en subagentes y ejecuta tickets según el playbook `workflow_orchestrator`. Coordina; no escribe código. | Agent, Read, Bash | sonnet |
| diagram-designer | Genera diagramas (ERD, flujos, stack) desde specs textuales con Mermaid; produce `.mmd` y renderiza a PNG/SVG. No analiza arquitectura ni toca producto. | Read, Grep, Glob, Write, Edit, Bash | sonnet |
| github-sync | Helper de operaciones GitHub (branches, commits, PRs, issues, push) para proyectos con la integración habilitada. Opt-in: rehúsa si está deshabilitada. | Read, Grep, Glob, Bash | inherit |
| planner | Especialista de planificación: toma un objetivo y produce análisis, plan y tickets listos para ejecutar. Investiga el repo antes de planificar. No implementa código. | Read, Glob, Grep, Bash, Write, Edit | sonnet |
| sanity-auditor | Orquesta el sanity-check multiagente (arquitectura, seguridad, code sanity, tests, backlog), consolida `sanity.json`/`SANITY.md` y propone mejoras como tickets. Casi read-only. | Agent, Read, Bash | sonnet |
| security-reviewer | Auditoría de seguridad dedicada: autorización de datos, auth, secrets, PII, validación de input. Read-only: reporta hallazgos con severidad, no corrige. | Read, Grep, Glob, Bash | inherit |
| test-writer | Escribe y amplía suites de tests para comportamiento existente o solicitado. Escribe tests, no features de producción. | Read, Glob, Grep, Edit, Write, Bash | sonnet |
| workflow_orchestrator | Playbook del ciclo de un ticket (implement → review → fix → re-review → done). No es un agente invocable ni spawnea subagentes; es la definición de workflow que el coordinator lee y ejecuta. | Read, Bash | sonnet |

## Scripts de orquestación (run-*.sh)

- **run-ticket.sh** — Ejecuta un único ticket a través del loop agéntico. Invoca al
  **coordinator** (que aplica el playbook `workflow_orchestrator`: coder ↔ code-reviewer).
  Outputs: cambios de código del ticket, actualización de estado en `02-System/tickets.json`,
  y (opt-in si `GITHUB_ENABLED=true`) branch-por-ticket + PR.
- **run-parallel.sh** — Ejecuta tickets en paralelo por olas respetando el grafo `depends_on`.
  Invoca **run-ticket.sh** como unidad atómica (que a su vez llama al coordinator). Outputs:
  ejecución ordenada por olas, reconcile de config compartida (`SHARED_FILES`) y estados
  actualizados en el registro; con `--dry-run` solo imprime la ola calculada.
- **run-sanity.sh** — Corre el sanity-check de ingeniería headless. Invoca al **coordinator**,
  que delega en el **sanity-auditor** (y este spawnea architect/security-reviewer/etc.).
  Outputs: `monitoring/sanity/sanity.json`, `SANITY.md`, copia en `history/sanity/` y mejoras
  propuestas como tickets (sin crearlas).
- **run-docs.sh** — Genera la documentación autogenerada del proyecto. Invoca al **architect**
  en modo headless (read-only) y escribe su output. Outputs: `docs/arquitectura_sistema.md`,
  `docs/api_src_chatbot.md`, `docs/flujo_producto.md`, más `docs/diagrams/product_flow.mmd`
  y su render `.svg`/`.png` (best-effort).

## Reglas activas (.claude/rules/)

- **backlog-rule.md** — Captura continua de trabajo futuro: todo trabajo accionable descubierto
  se evalúa contra el backlog y se persiste como ticket (existente o nuevo) sin duplicar ni
  expandir el scope del ticket en curso.
- **changelog-rule.md** — Ante cada cambio que altere comportamiento, estructura o interfaz, se
  agrega/actualiza una entrada en `CHANGELOG.md` bajo `## [Sin publicar]`. El architect verifica
  que esté al día; no la escribe.
- **decisiones-rule.md** — Cada decisión técnica consecuente o difícil de revertir se registra
  como ADR en `02-System/decisions/` (con su fila en `decisions.json`) antes de cerrar la sesión
  o marcar READY el ticket dependiente.
- **execution-rule.md** — La ejecución de un plan es, por defecto, batch paralelo por olas vía
  `run-parallel.sh`, tras esperar a que todos los tickets estén `ready`; el single-ticket es la
  excepción explícita.
- **frontmatter-rule.md** — Todo Markdown gestionado lleva frontmatter de clasificación
  (`domain`/`type`, y `status`/`owner` opcionales); el estado de tickets/ADR no se duplica ahí,
  la fuente de verdad son los registros JSON.

## Estructura de tickets y decisiones (02-System/)

**`tickets.json`** es la fuente de verdad para localizar tickets y su estado. Esquema: raíz con
`version`, `updated_at` y `tickets[]`. Cada ticket tiene `ticket_id`, `title`, `type` (p. ej.
`tech`), `status`, `priority` (`P0…P3`) y `path` al Markdown completo. Campos opcionales:
`depends_on` (lista de tickets que deben estar `done` antes de ejecutarlo, usada por
`run-parallel.sh` para armar las olas), `note` (motivo de un `blocked`) y `github_issue` (número
de issue enlazado cuando la integración GitHub está activa).

**Ciclo de vida de estados:** `pending` (sin estado explícito o no ejecutado) →
`not_ready` (necesita refinamiento del planner) → `ready` (objetivo, scope, criterios y
dependencias claros) → ejecución → `done` (completado) o `blocked` (BLOCKED del coordinator o
error de infraestructura). `cancelled` marca trabajo descartado. `run-ticket.sh` actualiza el
estado automáticamente tras cada corrida (helpers: `register_ticket.py`,
`update_ticket_status.py`).

**`decisions.json`** es el índice y fuente de verdad del estado de cada ADR. Esquema: raíz con
`version`, `updated_at` y `decisions[]`; cada entrada tiene `adr_id`, `title`, `status`, `date`
y `path`. Estados válidos de ADR: `proposed | accepted | rejected | superseded | deprecated`
(en el registro actual figuran como "Aceptada"). Las ADR viven en `02-System/decisions/`
(`ADR-NNN_slug.md` + `_TEMPLATE.md`) y son **append-only**: una decisión que cambia no se edita,
se supersede con una ADR nueva que referencia a la anterior, actualizando su estado en el
registro. Actualmente hay cinco: HANK-ADR-001 (entorno Python), HANK-ADR-002 (tools de graficado
predefinidas vs codegen), HANK-ADR-003 (Streamlit como UI), HANK-ADR-004 (acoplamiento directo al SDK de
Anthropic) y HANK-ADR-005 (documentación autogenerada por el architect).

## Scripts utilitarios (scripts/)

- **kb_search.py** — Búsqueda semántica sobre una base de conocimiento Markdown.
- **list_sessions.py** — Lista las sesiones de trabajo ordenadas por actividad reciente, leyendo
  el frontmatter YAML de `docs/sessions/*.md`.
- **register_ticket.py** — Registra un ticket nuevo en `02-System/tickets.json`.
- **render_mmd.py** — Renderiza archivos Mermaid (`.mmd`) a SVG y PNG vía
  `npx @mermaid-js/mermaid-cli`.
- **sanity_report.py** — Registra y renderiza el sanity-check (`sanity.json` → `SANITY.md`);
  incluye `check-stale` para detectar reportes vencidos.
- **system_map.py** — Genera el "mapa del sistema": diagrama de flujo Mermaid del toolkit de
  agentes (más JSON y render/visor HTML).
- **update_ticket_status.py** — Actualiza el estado (y nota opcional) de un ticket en el registro.

## Ver también
- [Flujo end-to-end del chatbot](flujo_producto.md): narrativa paso a paso y diagrama
  Mermaid del flujo completo, desde la entrada del usuario hasta la respuesta en pantalla.
