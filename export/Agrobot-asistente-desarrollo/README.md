# Agrobot-asistente-desarrollo

Proceso de construcción de **AgroBot-Hank**, un chatbot de análisis forrajero/ganadero
(Trabajo Práctico Integrador de IA Agéntica, Maestría en Explotación de Datos, UBA).

Este repo **no contiene la solución** (código, tests ni datos), que está publicada en
[`Agro-Chatbot/AgroBot-Hank`](https://github.com/Agro-Chatbot/AgroBot-Hank). Lo que hay acá es el
sistema de agentes y el registro del trabajo con el que se construyó: cómo se planificó, qué se
decidió y por qué, y cómo se ejecutó cada ticket con un loop de agentes coder ↔ reviewer sobre
Claude Code.

## Estructura de la carpeta

```
.
├── CLAUDE.md                 Instrucciones del proyecto para Claude Code: objetivo, entidades,
│                             stack, restricciones y routing propio de agentes
├── CHANGELOG.md              Historia de cambios (Keep a Changelog, por fecha)
├── SANITY.md                 Último reporte del sanity check de ingeniería
├── VARIABLES.md              Variables del molde con el que se generó el proyecto
├── .env.example              Variables de entorno de la solución (sin valores)
├── run-*.sh                  Entrypoints de los loops agénticos (ver abajo)
│
├── .claude/
│   ├── agents/               Definición de cada agente (prompt, tools, modelo)
│   ├── rules/                Reglas de conducta que aplican todos los agentes
│   ├── skills/               Skills propias del proyecto
│   ├── hooks/                Hooks de Claude Code (cierre de sesión, consumo de tokens)
│   ├── settings.json         Variables del toolkit y registro de hooks
│   └── toolkit-manifest.json Valores con los que se instanció el molde
│
├── 01-Stories/               Plantilla de historias de usuario (no se usaron)
├── 02-System/
│   ├── tickets.json          Registro de tickets: estado, dependencias, origen, path
│   ├── tech-tickets/         Un .md por ticket técnico (HANK-TECH-NNN)
│   ├── decisions.json        Registro de decisiones de arquitectura y su estado
│   ├── decisions/            Un .md por decisión (HANK-ADR-NNN)
│   ├── plans/                Planes del agente planner (HANK-PLAN-NNN)
│   └── id_map.json           Mapeo de IDs viejos sin prefijo a IDs con prefijo HANK-
│
├── docs/
│   ├── sessions.md           Índice de todas las conversaciones de trabajo
│   ├── sessions/             Bitácora de cada conversación (objetivo, trabajo realizado,
│   │                         próximos pasos)
│   ├── MEMORY.md             Memoria de largo plazo entre sesiones
│   ├── preguntas/            Preguntas modelo, rondas de respuestas, jurado y auditoría
│   ├── diagrams/             Mapa del sistema de agentes y flujo del producto (Mermaid, SVG, PNG)
│   ├── arquitectura_*.md, api_src_chatbot.md, flujo_producto.md
│   │                         Documentación autogenerada por run-docs.sh
│   ├── diseno/               Exploración de estilos visuales de la UI
│   ├── presentaciones/       Consignas del TP y propuesta inicial
│   ├── presentacion-agrobot-hank/, presentacion_final/, evaluacion-agrobot-hank/
│   │                         Presentaciones y evaluación del proyecto (incluye costo por ticket)
│   └── 00-primeras_aproximaciones.md   Contexto de dominio y anteproyecto
│
├── scripts/                  Scripts de soporte (genéricos del toolkit y propios, ver abajo)
├── monitoring/sanity/        Datos del sanity check (sanity.json)
└── export/                   Lista de exclusión y README con los que se genera este repo
```

## El toolkit: qué es genérico y qué es propio

El proyecto se generó desde un **molde** reutilizable que trae los agentes, las reglas y los
scripts genéricos del loop de desarrollo. Sobre ese molde se agregaron piezas propias de AgroBot,
sobre todo para **evaluar la calidad de las respuestas** del chatbot.

### Genérico (viene del molde)

| Pieza | Qué hace |
|---|---|
| `run-ticket.sh` | Ejecuta un ticket: el `coordinator` sigue el playbook `workflow_orchestrator` y alterna `coder` ↔ `code-reviewer` hasta 3 iteraciones. Si no converge, el ticket queda `blocked` |
| `run-parallel.sh` | Ejecuta en paralelo, por olas, los tickets `ready`, respetando `depends_on` (`--wave`, `--auto`, `--dry-run`) |
| `run-sanity.sh` | Sanity check de ingeniería en modo headless: arquitectura, seguridad, calidad, tests y backlog. Escribe `SANITY.md` |
| Agentes `planner`, `coordinator`, `coder`, `code-reviewer`, `architect`, `backlog-manager`, `sanity-auditor`, `security-reviewer`, `test-writer`, `diagram-designer`, `github-sync` | Roles del loop de desarrollo (ver `.claude/rules/toolkit-rule.md`) |
| `register_ticket.py`, `update_ticket_status.py` | Alta y cambio de estado de tickets en `02-System/tickets.json` |
| `list_sessions.py`, `sanity_report.py`, `system_map.py`, `kb_search.py`, `append_run_manifest.py`, `test_flock_concurrent.py` | Listado de sesiones, reporte de sanity, mapa del sistema, búsqueda en la base de conocimiento, manifiesto de corridas y test de locks |

### Propio de AgroBot

**Entrypoints**

| Archivo | Qué hace |
|---|---|
| `run-jurado.sh` | **Jurado heterogéneo** (HANK-ADR-017/018). Para cada pregunta que el chatbot ya respondió, pide una boleta a tres agentes: `evaluador-dominio` (¿le sirve a un productor?), `data-analyst` (¿el número se sostiene en los datos?) y `code-reviewer` (¿la tool call fue la correcta?). El veredicto sale por mayoría de 2 sobre 3 y queda en `docs/preguntas/validacion/validacion.json`. El jurado vota pero no corrige. Opciones: `--pregunta <id>`, `--todas`, `--dry-run` |
| `run-auditoria.sh` | **Auditoría de completitud** contra un golden set (HANK-ADR-023/024/025), en tres etapas. `--correr` ejecuta las preguntas modelo contra el chatbot. `--auditar` le pasa cada respuesta al agente `auditor-respuestas`, que la contrasta con la `respuesta_esperada` y lista lo que falta: cada faltante se clasifica como `dato`, `conocimiento_dominio`, `tool` o `prompt`. `--reporte` consolida y renderiza. Con `--capturar`, los faltantes van al backlog a través de `backlog-manager` |
| `run-docs.sh` | Corre el agente `architect` en modo headless para regenerar `docs/arquitectura_sistema.md`, `docs/api_src_chatbot.md` y `docs/flujo_producto.md` (con su diagrama Mermaid). No toca código |

**Agentes y skill**

| Archivo | Qué hace |
|---|---|
| `.claude/agents/evaluador-dominio.md` | Juez de utilidad de dominio: evalúa si una respuesta es útil y segura para un productor ganadero de la Cuenca del Salado |
| `.claude/agents/auditor-respuestas.md` | Auditor de completitud: compara una respuesta con su entrada del golden set y devuelve los faltantes clasificados por tipo |
| `.claude/skills/generar-preguntas-modelo/` | A partir de una pregunta concreta, genera variantes por categoría y las agrega al golden set (`docs/preguntas/modelo/preguntas_modelo.json`), sin duplicados (dedup por hash) |

**Scripts de evaluación (`scripts/`)**

| Script | Qué hace |
|---|---|
| `run_pregunta.py` | Corre una pregunta de una ronda contra el agente y guarda la respuesta como fragmento JSON |
| `simular_pregunta.py` | Igual que `run_pregunta.py`, pero las llamadas al modelo las atiende `claude -p` en lugar de la API (HANK-ADR-043) |
| `run_modelo.py` | Corre en batch las preguntas del golden set contra el agente |
| `build_respuestas.py` | Arma el Markdown de una ronda a partir de los fragmentos JSON |
| `importar_fragmentos_ronda.py` | Importa los fragmentos de una ronda |
| `graficos_respuestas.py` | Regenera los gráficos de una ronda desde las tool calls guardadas, sin llamar a la API |
| `comparar_rondas.py` | Compara dos rondas pregunta por pregunta |
| `preguntas_io.py` | Parser y renderers compartidos del Markdown de preguntas |
| `preguntas_modelo.py` | Mantiene el golden set de preguntas modelo: consolidar, agregar y deduplicar |
| `validacion_preguntas.py` | Sincroniza el registro del jurado (`validacion.json`) con los `.md` de las rondas |
| `auditoria_preguntas.py` | Sincroniza el registro de auditoría (`auditoria.json`) con el golden set |
| `demo_preguntas.py` | Demo del loop: recorre con el agente real las preguntas que hoy se pueden responder |

**Scripts de datos y publicación**

| Script | Qué hace |
|---|---|
| `export_agrobot.py` | Publica la solución: copia una lista blanca de paths al clon de `AgroBot-Hank` (HANK-ADR-039) |
| `make_agrobot_sample.py` | Genera un dataset sintético determinista para el repo publicado |
| `xlsx_a_csv.py` | Convierte una hoja de un `.xlsx` a CSV usando solo la stdlib |
| `eda_tapalqueii_adhoc.py` | Cortes ad hoc de EDA sobre el dataset de tasas de crecimiento |
| `render_mmd.py` | Renderiza archivos `.mmd` a SVG/PNG con `mermaid-cli` |

## Cómo seguir el proceso

1. **Qué se quería construir:** `docs/presentaciones/` y `CLAUDE.md`.
2. **Cómo se organiza el trabajo:** `.claude/rules/toolkit-rule.md` (routing de agentes) y el resto
   de `.claude/rules/`.
3. **Qué se decidió:** `02-System/decisions.json`. El contexto, las opciones y las consecuencias de
   cada decisión están en `02-System/decisions/`.
4. **Qué se ejecutó:** `02-System/tickets.json`, cada ticket en `02-System/tech-tickets/` y los
   planes que los originaron en `02-System/plans/`.
5. **Cómo se trabajó día a día:** `docs/sessions.md` y las bitácoras de `docs/sessions/`.
6. **Cómo se evaluó el chatbot:** `docs/preguntas/FLUJO.md`, el jurado en
   `docs/preguntas/validacion/` y la auditoría en `docs/preguntas/auditoria/`.

## Qué se excluyó

`src/`, `app.py`, `tests/`, `data/`, `knowledge/`, el EDA del dataset (`docs/eda/`), la
configuración de empaquetado y los artefactos de ejecución (MLflow, historial de corridas). Las
referencias a esos archivos dentro de tickets, ADR y docs quedan como registro histórico.
