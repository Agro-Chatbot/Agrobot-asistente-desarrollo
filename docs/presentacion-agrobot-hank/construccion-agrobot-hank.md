---
domain: tech
type: doc
---

# Cómo se construyó AgroBot-Hank, paso a paso

> Material de la sesión **S-40** (milestone M-02 — presentación del sistema a Magu). Explica
> cómo se construyó la **primera solución** del chatbot **AgroBot-Hank** usando un **sistema de
> desarrollo agéntico**, y deja en evidencia la distinción entre *el asistente* (con qué se
> construyó) y *la solución* (qué se entregó). Incluye un análisis de costo y un EDA sobre los
> tickets.

---

## 1. Qué es AgroBot-Hank (la solución)

AgroBot-Hank es un **chatbot de análisis de datos forrajeros/ganaderos** para un usuario rural
no técnico. Recibe una consulta en lenguaje natural sobre un CSV de tasas de crecimiento de
pasturas y responde con **un gráfico + un texto que lo explica**. Es el Trabajo Práctico
Integrador de la materia **IA Agéntica** (Maestría en Explotación de Datos, UBA).

Casos de uso que cubre: tasas de crecimiento de pasturas por lote/campaña/período, soporte
animal (cuántos animales sostiene un lote), comparación entre campañas, y demanda animal /
raciones.

### Cómo funciona (el flujo)

```
Consulta NL  →  Claude elige una TOOL de graficado (tool use, con parámetros validados)
             →  pandas + Matplotlib renderizan el gráfico
             →  Claude explica los datos agregados
             →  Streamlit muestra gráfico + texto
```

El modelo **nunca ejecuta código que él mismo genera**: siempre pasa por una tool predefinida con
su schema y su validación. Es una decisión de seguridad/predecibilidad del MVP (ver HANK-ADR-002).

### Componentes (cómo lo inicio y qué tiene)

```
src/chatbot/
  config.py   carga .env (API key, modelo, ruta del CSV)
  llm.py      cliente Anthropic (singleton)
  data.py     carga del CSV + resumen de esquema (schema_summary)
  charts/     tools predefinidas (bar, line, scatter, histogram, pie) + validación (ChartError)
  prompt/     system prompt como paquete de secciones (HANK-ADR-032)
  agent.py    orquestación: query → tool_use → render → explicación (1 reintento)
app.py        UI Streamlit (chat: gráfico + texto + historial)
```

Para levantarlo (resumen; detalle en el `README.md`):

```bash
pyenv install 3.11.13
~/.pyenv/versions/3.11.13/bin/python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt && pip install -e .
cp .env.example .env         # completar ANTHROPIC_API_KEY
streamlit run app.py
```

Stack: Python 3.11, `anthropic` (SDK), `pandas`, `matplotlib`, `streamlit`, `python-dotenv`.
Modelo por defecto: `claude-sonnet-4-6`.

---

## 2. El asistente vs la solución (la distinción)

Esta es la idea central. Hay **dos cosas distintas**, y conviven en el mismo repositorio de
trabajo (`Chatbot-Hank_agro`):

| | **El asistente** (con qué se construyó) | **La solución** (qué se entregó) |
|---|---|---|
| Qué es | Un **sistema de desarrollo agéntico**: un toolkit de agentes + reglas + registros que lleva el trabajo de idea a código. | El **producto** AgroBot-Hank: el chatbot que responde con gráfico + texto. |
| Dónde vive | `Chatbot-Hank_agro/` (`.claude/`, `02-System/`, `scripts/`, `docs/sessions/`…). | El código evaluable: `src/chatbot/`, `app.py`, `tests/`, `pyproject.toml`, docs de producto. |
| Piezas | `CLAUDE.md`, 39 ADRs, 180 tickets, loop coder↔reviewer, hooks, sesiones. | 5 módulos Python + UI + system prompt + golden set. |
| Se publica | **No.** El toolkit se queda en local, sin remote. | **Sí.** Repo privado `LichiReinoso/AgroBot-Hank`. |

La **solución es una fracción** del repositorio de trabajo. El resto es el **asistente**: la
maquinaria con la que se la construyó. Esto no es una interpretación: está decidido y
cuantificado en **HANK-ADR-039**, que resolvió publicar *solo la solución*:

> "El repo creció como un toolkit de desarrollo agéntico: `.claude/` (14 agentes, hooks, reglas),
> `02-System/` (173 tickets, 38 ADR), `scripts/` del workflow de auditoría, `run-*.sh`,
> `monitoring/`, `docs/sessions/` (250+ archivos)… La solución evaluable del TP —el chatbot
> forrajero— es una fracción: `src/chatbot/`, `app.py`, `tests/`, `pyproject.toml` y las docs."
> — HANK-ADR-039

El mecanismo que materializa el corte es `scripts/export_agrobot.py`: copia una **lista blanca**
de paths (la solución) a un clon hermano `../AgroBot-Hank_solution/`, desde donde se publica. El
asistente construyó la solución y luego **la exportó limpia**, sin arrastrar su propia maquinaria.

---

## 3. El asistente: sus elementos principales (con evidencia)

El asistente se apoya en tres piezas que dejan rastro auditable de **cómo** se tomó cada paso.

### 3.1 `CLAUDE.md` — las reglas del juego

Es el documento que define el objetivo del proyecto, el **routing de agentes** (quién hace qué y
con qué activador explícito) y las reglas de conducta (captura de backlog, changelog, decisiones).
Fija, por ejemplo, que la publicación es *de la solución, no del toolkit*:

> "Se publica **la solución**, no el toolkit (HANK-ADR-039): el repo publicado es
> `LichiReinoso/AgroBot-Hank`, privado. El flujo es `python3 scripts/export_agrobot.py`…"
> — `CLAUDE.md`, Restricciones y decisiones específicas

Regla de oro del routing: **los subagentes nunca se invocan automáticamente**. Cada paso de
implementación requiere intención explícita; discutir un ticket no lo ejecuta.

### 3.2 Los ADRs — por qué se decidió cada cosa

**39 Architecture Decision Records** (`02-System/decisions/`) registran el *porqué* de cada
decisión costosa o difícil de revertir: contexto, opciones con pros/cons, decisión y
consecuencias. No se editan: una decisión que cambia se *supersede* con una nueva (así HANK-ADR-039
supersedió a HANK-ADR-016).

Decisiones representativas:

- **HANK-ADR-002 — Tools predefinidas vs código generado por el LLM.** Se eligió exponer 5 tools de
  graficado con tool use del SDK en lugar de ejecutar código Python generado por Claude. Criterio
  decisivo: *seguridad y predecibilidad*. "No ejecutar código generado por el LLM elimina la clase
  de riesgo más significativa."
- **HANK-ADR-001 — Entorno Python** (pyenv 3.11 standalone, no el del sistema ni conda).
- **HANK-ADR-003 / HANK-ADR-004** — Streamlit como UI; acoplamiento directo al SDK de Anthropic sin capa de
  abstracción (evitar abstracción prematura).
- **HANK-ADR-006 / HANK-ADR-007 / HANK-ADR-010 / HANK-ADR-038** — reglas del **dominio agronómico**: qué es una
  "campaña forrajera", mapeo de meses a estaciones (hemisferio sur), modelo de soporte animal y
  demanda, equivalencias EV por categoría animal.
- **HANK-ADR-017 — Jurado heterogéneo de agentes** para validar las respuestas del bot (la base de la
  fase más cara; ver §5).
- **HANK-ADR-011 / HANK-ADR-012 / HANK-ADR-013** — RAG sobre corpus agronómico (alcance futuro).
- **HANK-ADR-039 — Publicar solo la solución** vía export a un clon hermano (la decisión que define el
  corte asistente/solución).

### 3.3 El sistema de tickets — cómo se ejecutó el trabajo

Toda unidad de trabajo es un **ticket** (`TECH-NNN`). El registro `02-System/tickets.json` es la
fuente de verdad: `ticket_id`, `title`, `status`, `priority`, `path` y, opcionalmente, `depends_on`.

- **Estados**: `done`, `ready`, `not_ready`, `blocked`, `pending`, `cancelled`.
- **Prioridades**: P0 (bloqueante) → P3 (mejora futura).
- **El loop de ejecución**: el *coordinator* toma un ticket y corre el ciclo
  **coder → code-reviewer → fix → re-review → done** (hasta 3 iteraciones de review; si no se
  resuelve, queda `blocked`). Por defecto los tickets de un plan se ejecutan en **batch paralelo
  por olas** (`run-parallel.sh`), respetando `depends_on`.
- **Trazabilidad**: cada corrida deja un registro en `history/TECH-*.json` con el costo
  (`total_cost_usd`), los tokens y la duración. Eso es exactamente lo que alimenta el análisis de
  §5 — el proceso agéntico **se mide a sí mismo**.

En total: **180 tickets** y **39 ADRs** construyeron (y siguen manteniendo) la solución.

---

## 4. Paso a paso: cómo se construyó, por fases

El trabajo se puede leer como una secuencia de fases (derivadas de los 180 tickets). No fue
estrictamente lineal —hubo ida y vuelta—, pero el orden lógico es este:

1. **Entorno/Setup.** Fijar el intérprete (pyenv 3.11, HANK-ADR-001), reparar el `.venv`, configurar
   `pytest`/`pythonpath`, `.gitignore`. *(p.ej. HANK-TECH-002, HANK-TECH-003, HANK-TECH-004)*
2. **Datos/CSV.** Carga del CSV, `schema_summary`, binning temporal (campaña/estación), filtros
   por fecha y categoría. *(HANK-TECH-050, HANK-TECH-051, HANK-ADR-006/007/008)*
3. **Gráficos/Tools.** Las 5 tools predefinidas con validación y `ChartError`, paleta accesible,
   ranking top/bottom-N. *(HANK-ADR-002; HANK-TECH-110, HANK-TECH-119)*
4. **Agente/LLM.** La orquestación `answer`: query → tool_use → render → explicación, con 1
   reintento ante parámetros inválidos; system prompt como paquete de secciones (HANK-ADR-032),
   respuestas sin tool call (HANK-ADR-037). *(HANK-TECH-037, HANK-ADR-004/032/037)*
5. **Lógica de dominio.** Soporte animal y demanda como cálculo derivado, acumulación de materia
   seca, comparación de dos series en una sola tool call. *(HANK-ADR-010/036/038; HANK-TECH-052, HANK-TECH-122)*
6. **UI Streamlit.** El chat: historial, diferenciación visual de turnos, foco accesible, estilo
   minimalista. *(HANK-ADR-003/021/022; HANK-TECH-111, HANK-TECH-112)*
7. **Evaluación/Golden set.** La más grande: golden set de preguntas, runner por pregunta,
   **jurado de agentes** que vota la calidad de cada respuesta, y un **auditor** de completitud.
   *(HANK-ADR-017/023/024/025; HANK-TECH-079..HANK-TECH-095, HANK-TECH-124..HANK-TECH-132)*
8. **Docs/Presentación.** Documentación autogenerada por el architect, diagramas de flujo,
   consignas y propuesta del TP. *(HANK-ADR-005; HANK-TECH-044..HANK-TECH-048)*
9. **Deploy/Export.** Export por lista blanca al repo privado `AgroBot-Hank` (HANK-ADR-039). *(HANK-TECH-174..HANK-TECH-177)*

Transversal a todo: **Infra agéntica** (tickets, ADRs, sanity checks, hooks, registros, el
template hermano) y **RAG/Corpus** como alcance futuro.

---

## 5. Análisis de costo + EDA sobre los tickets

Los 130 runs registrados en `history/` permiten medir **cuánto costó construir AgroBot-Hank** con
el asistente. (Fuente y reproducibilidad: `docs/eda/tickets_agrobot_hank/`.)

**Números grandes:**

- **Costo total: USD 233.89** — en **130 runs** sobre **103 tickets ejecutados** (de 180).
- **16.9 horas** de ejecución agéntica acumulada; **65.2 M tokens** (de los cuales **59.2 M son
  cache-read** — por eso el costo es bajo para ese volumen: el prompt caching abarata la mayor
  parte del contexto repetido).
- **Media por ticket: USD 2.27**; **mediana: USD 1.55** (la media sube por la cola larga de la
  evaluación).

**La fase que domina:** validar la calidad costó más que construir el bot.

- **Evaluación/Golden set = 40.7 % del costo** (USD 95.11). El jurado de agentes (HANK-ADR-017), que
  corre varios subagentes por pregunta y vota, es intrínsecamente caro.
- Para contraste, **UI + Lógica de dominio + Datos ≈ 24 %** del total.

**Reintentos = plata:** 18 tickets con 2+ runs concentran el **42 % del costo** (USD 98.18), casi
todos del jurado (re-votaciones, rondas sucesivas).

**Pareto:** **57 tickets (31.7 %)** concentran el **80 %** del gasto. Un solo costo hundido claro:
HANK-TECH-061 (`blocked`, USD 7.16). 16 tickets `done` no tienen costo registrado (se hicieron fuera
del loop agéntico).

### Costo por fase

| Fase | Tickets | Ejec. | USD | % |
|---|---:|---:|---:|---:|
| Evaluación/Golden set | 38 | 20 | 95.11 | 40.7 |
| Infra agéntica | 29 | 20 | 38.20 | 16.3 |
| UI Streamlit | 18 | 15 | 19.22 | 8.2 |
| Datos/CSV | 14 | 8 | 15.41 | 6.6 |
| Docs/Presentación | 10 | 8 | 11.98 | 5.1 |
| Gráficos/Tools | 12 | 8 | 11.74 | 5.0 |
| Lógica de dominio | 14 | 6 | 11.13 | 4.8 |
| Deploy/Export | 11 | 7 | 10.60 | 4.5 |
| RAG/Corpus (futuro) | 5 | 1 | 7.16 | 3.1 |
| Agente/LLM | 12 | 3 | 6.31 | 2.7 |
| Tests/Fixes | 6 | 3 | 3.34 | 1.4 |
| Entorno/Setup | 5 | 3 | 2.34 | 1.0 |
| Otros | 6 | 1 | 1.33 | 0.6 |
| **Total** | **180** | **103** | **233.89** | **100** |

### Top-5 tickets más caros

| Ticket | Título | Fase | USD | Runs |
|---|---|---|---:|---:|
| HANK-TECH-085 | Extender la votación del jurado a las 24 preguntas | Evaluación/Golden set | 15.72 | 3 |
| HANK-TECH-080 | Primera votación del jurado sobre las 20 preguntas | Evaluación/Golden set | 10.44 | 3 |
| HANK-TECH-084 | Corrida de la ronda 2 (subagente por pregunta) | Evaluación/Golden set | 9.68 | 3 |
| HANK-TECH-079 | Orquestación del jurado: run-jurado.sh | Evaluación/Golden set | 9.09 | 2 |
| HANK-TECH-141 | Workflow de auditoría de preguntas | Evaluación/Golden set | 7.64 | 1 |

### Gráficos

![Costo por fase](../eda/tickets_agrobot_hank/charts/costo_por_fase.png)

![Top-15 tickets más caros](../eda/tickets_agrobot_hank/charts/top_tickets.png)

![Costo acumulado en el tiempo](../eda/tickets_agrobot_hank/charts/costo_en_el_tiempo.png)

![Costo por estado](../eda/tickets_agrobot_hank/charts/costo_por_status.png)

![Costo por prioridad](../eda/tickets_agrobot_hank/charts/costo_por_prioridad.png)

> El reporte completo del EDA (tablas de status/prioridad, serie temporal y observaciones) está en
> [`docs/eda/tickets_agrobot_hank/EDA.md`](../eda/tickets_agrobot_hank/EDA.md). El dataset
> (`tickets_dataset.csv`) y los scripts (`build_dataset.py`, `eda_tickets.py`) regeneran todo.

---

## 6. Los 180 tickets, por fase (para repaso)

A continuación, **todos** los tickets agrupados por fase (orden de fases por costo desc; dentro de
cada fase, por número). Estado, prioridad, costo (USD) y nº de runs por ticket. Es la tabla para
repasar uno por uno.

## Evaluación/Golden set — 38 tickets (22 done) · USD 95.11

| Ticket | Título | Estado | Prioridad | USD | Runs |
|---|---|---|---|---:|---:|
| HANK-TECH-039 | Logging de preguntas del usuario + armar 20 FAQ | ⏳ pending | P3 | — | — |
| HANK-TECH-040 | Evaluación: batería de preguntas + juez (experto o LLM) | ✖ cancelled | P2 | — | — |
| HANK-TECH-049 | 20 preguntas de ejemplo para el dataset Tapalque II | ✅ done | P2 | 1.06 | 1 |
| HANK-TECH-053 | Bug: answer_trace no captura excepción de _explain y viola su contrato | ✅ done | P2 | 0.81 | 1 |
| HANK-TECH-054 | Conseguir preguntas reales de usuarios del dominio | ✅ done | P2 | — | — |
| HANK-TECH-055 | Generar docs/preguntas_ejemplo_v2.md a partir de preguntas reales | 🟡 not_ready | P2 | — | — |
| HANK-TECH-056 | Evaluación manual de las preguntas/respuestas corridas | 🟡 not_ready | P2 | — | — |
| HANK-TECH-064 | Evaluación del retrieval separada de la generación | 🟡 not_ready | P2 | — | — |
| HANK-TECH-074 | Regenerar respuestas y revotar el jurado | ⏳ pending | P2 | — | — |
| HANK-TECH-079 | Orquestación del jurado: run-jurado.sh | ✅ done | P1 | 9.09 | 2 |
| HANK-TECH-080 | Primera votación del jurado sobre las 20 preguntas | ✅ done | P1 | 10.44 | 3 |
| HANK-TECH-081 | Estructurar 01-preguntas.md como markdown parseable | ✅ done | P1 | 2.27 | 2 |
| HANK-TECH-082 | Variante normalizada de las preguntas al dataset real | ✅ done | P1 | 4.42 | 2 |
| HANK-TECH-083 | Runner por pregunta y ensamblador de respuestas | ✅ done | P1 | 6.21 | 2 |
| HANK-TECH-084 | Corrida de la ronda 2 con un subagente por pregunta | ✅ done | P1 | 9.68 | 3 |
| HANK-TECH-085 | Extender la votacion del jurado a las 24 preguntas de la ronda 2 | ✅ done | P1 | 15.72 | 3 |
| HANK-TECH-086 | Mapeo real de los campos nombrados en las preguntas | ⛔ blocked | P2 | — | — |
| HANK-TECH-087 | Actualizar las referencias a los docs de preguntas movidos | ✅ done | P2 | 2.81 | 2 |
| HANK-TECH-091 | Tests para el path de errores de build_respuestas.py y run_pregunta.py | 🟡 not_ready | P3 | — | — |
| HANK-TECH-092 | Completar respuestas faltantes de las preguntas 12 y 14 y revotarlas | 🟡 not_ready | P2 | — | — |
| HANK-TECH-093 | Investigar y reducir la tasa de error de boleta del jurado code-reviewer | 🟡 not_ready | P2 | — | — |
| HANK-TECH-094 | Precisar errores_detectados contra el tool_call real de cada pregunta | 🟡 not_ready | P3 | — | — |
| HANK-TECH-095 | Evaluar la estabilidad del veredicto del jurado entre corridas repetidas | 🟡 not_ready | P2 | — | — |
| HANK-TECH-124 | Golden set: `scripts/preguntas_modelo.py` consolida las preguntas existentes en `pregun… | ✅ done | P1 | 3.12 | 1 |
| HANK-TECH-125 | Agente `auditor-respuestas` (project-level, read-only) con boleta de completitud y `fal… | ✅ done | P1 | 1.17 | 1 |
| HANK-TECH-126 | Registro de auditoría: `scripts/auditoria_preguntas.py` + `auditoria.json` / `AUDITORIA… | ✅ done | P1 | 2.83 | 1 |
| HANK-TECH-127 | Runner batch `scripts/run_modelo.py`: corre preguntas del golden set con `answer_trace`… | ✅ done | P1 | 2.29 | 1 |
| HANK-TECH-128 | Orquestador `run-auditoria.sh`: correr → auditar → reportar | ✅ done | P1 | 4.89 | 2 |
| HANK-TECH-129 | Skill `generar-preguntas-modelo`: de preguntas del usuario a entradas del golden set | ✅ done | P2 | 1.04 | 1 |
| HANK-TECH-130 | Captura de faltantes al backlog: `brief-backlog` + `run-auditoria.sh --capturar` | ✅ done | P2 | 3.63 | 1 |
| HANK-TECH-131 | Documentación del workflow de auditoría e inventario de exportables (README + CLAUDE.md) | ✅ done | P2 | 1.35 | 1 |
| HANK-TECH-132 | Primera corrida del workflow sobre el golden set: línea de base y primer reporte de fal… | ✅ done | P1 | 4.63 | 3 |
| HANK-TECH-141 | Workflow de auditoría de preguntas en `evaluacion/` del template con frontera genérico/… | ✅ done | P1 | 7.64 | 1 |
| HANK-TECH-146 | run-auditoria.sh --capturar debe persistir el brief aunque falte claude | 🟡 not_ready | P3 | — | — |
| HANK-TECH-147 | evaluacion/scripts/*.py del template rompe bajo Python < 3.10 (bloquea portabilidad de … | ✅ done | P1 | — | — |
| HANK-TECH-158 | Convergencia de claves de faltantes en auditor-respuestas | 🟢 ready | P2 | — | — |
| HANK-TECH-164 | Corrida de verificación del golden set y comparación contra la línea de base `20260914-… | ⛔ blocked | P1 | — | — |
| HANK-TECH-165 | Curar `respuesta_esperada` del golden set (68 entradas) | ⛔ blocked | P1 | — | — |

## Infra agéntica — 29 tickets (21 done) · USD 38.20

| Ticket | Título | Estado | Prioridad | USD | Runs |
|---|---|---|---|---:|---:|
| HANK-TECH-015 | Documentar como ADR: tools de graficado predefinidas vs ejecución de código generado po… | ✅ done | P2 | 0.59 | 1 |
| HANK-TECH-016 | Documentar como ADR: Streamlit como UI del chatbot | ✅ done | P3 | 0.63 | 1 |
| HANK-TECH-017 | Documentar como ADR: acoplamiento directo al SDK de Anthropic sin abstracción de LLM | ✅ done | P3 | 0.65 | 1 |
| HANK-TECH-043 | ADR: proceso de documentación autogenerada por el architect | ✅ done | P2 | 1.00 | 1 |
| HANK-TECH-066 | Skill /eda: orquestación de perfilado + informe | ✅ done | P2 | 1.74 | 1 |
| HANK-TECH-067 | Agente data-analyst + registro en el routing | ✅ done | P2 | 1.95 | 1 |
| HANK-TECH-076 | Esquema del registro de validación + script de sincronización | ✅ done | P1 | 2.84 | 1 |
| HANK-TECH-077 | Sembrar el registro con los errores detectados por el EDA | ✅ done | P1 | 2.03 | 2 |
| HANK-TECH-078 | Agente evaluador-dominio + registro en el routing | ✅ done | P1 | 1.93 | 1 |
| HANK-TECH-090 | Acotar el alcance del commit de cada ticket en ejecución paralela | 🟡 not_ready | P1 | — | — |
| HANK-TECH-097 | Relevar el estado visual actual del chatbot y crear el template de comparación | ✅ done | P1 | 4.66 | 2 |
| HANK-TECH-133 | Esqueleto del repo `chatbot_template` con el core copiado verbatim (baseline verde) | ✅ done | P0 | 1.73 | 1 |
| HANK-TECH-134 | Capa de dominio `chatbot.domain` y desacople de `data.py` / `charts.py` en el template | ✅ done | P0 | 3.53 | 1 |
| HANK-TECH-135 | Agente unificado `run()` consumidor de `Domain` en el template (system prompt sin dominio) | ✅ done | P0 | 1.90 | 1 |
| HANK-TECH-136 | Dataset sintético forrajero versionado + script generador determinista en el template | ✅ done | P1 | 1.02 | 1 |
| HANK-TECH-137 | CLI `python -m chatbot` (`ask` / `schema` / `tools`) + `examples/cli/` en el template | ✅ done | P1 | 1.33 | 1 |
| HANK-TECH-138 | Ejemplo Streamlit en `examples/streamlit/` del template (app + ui_theme + config.toml) … | ✅ done | P1 | 1.87 | 1 |
| HANK-TECH-139 | Capa toolkit del template (agentes, hooks, reglas, registros, bootstrap, runners) desde… | ✅ done | P1 | 1.97 | 1 |
| HANK-TECH-140 | `scripts/init.py` del template: instanciación (nombre, dominio, CSV) idempotente | ✅ done | P1 | 1.41 | 1 |
| HANK-TECH-142 | README, CLAUDE.md del template y verificación de portabilidad end-to-end | ✅ done | P1 | 4.15 | 2 |
| HANK-TECH-143 | Pruebas cruzadas: paridad de comportamiento template vs proyecto actual sobre `sample_f… | ✅ done | P2 | 1.26 | 1 |
| HANK-TECH-144 | Backport de `run()` / `AgentResult` del template a `2026Q3_Chatbot` (opcional) | 🟡 not_ready | P3 | — | — |
| HANK-TECH-166 | Correr el sanity check (vencido desde 2026-09-03) | ⛔ blocked | P2 | — | — |
| HANK-TECH-169 | Protocolo de procesos largos en `workflow_orchestrator.md` / `coder.md` | ⛔ blocked | P2 | — | — |
| HANK-TECH-170 | `tickets.json` sin lock en `update_ticket_status.py` / `register_ticket.py` | ⛔ blocked | P2 | — | — |
| HANK-TECH-171 | Instrumentar el consumo pay-per-token del chatbot | 🟡 not_ready | P2 | — | — |
| HANK-TECH-172 | Documentar los dos canales de facturación del proyecto | 🟢 ready | P3 | — | — |
| HANK-TECH-173 | `run_modelo.py`: abortar la corrida ante error de crédito o autenticación | ✅ done | P1 | — | — |
| HANK-TECH-179 | Sanitizar HANK-ADR-021/HANK-ADR-022: quitar ruta absoluta local y referencias colgantes a Sue | 🟡 not_ready | P2 | — | — |

## UI Streamlit — 18 tickets (17 done) · USD 19.22

| Ticket | Título | Estado | Prioridad | USD | Runs |
|---|---|---|---|---:|---:|
| HANK-TECH-009 | Agregar límite de longitud y validación básica al input del usuario en app.py | ✅ done | P2 | 0.81 | 1 |
| HANK-TECH-010 | Acotar la exposición de errores internos en la UI de Streamlit | ✅ done | P2 | 1.41 | 1 |
| HANK-TECH-020 | Separar RuntimeError interno de ChartError en la UI | ✅ done | P2 | — | — |
| HANK-TECH-058 | answer() rompe la UI cuando _explain no devuelve texto | ⏳ pending | P2 | — | — |
| HANK-TECH-098 | Comparar el estilo minimalista de Sue con la UI actual del chatbot | ✅ done | P1 | 1.52 | 1 |
| HANK-TECH-099 | Comparar el estilo tecnologico de Sue con la UI actual del chatbot | ✅ done | P1 | 1.40 | 1 |
| HANK-TECH-100 | Comparar el estilo empresarial de Sue con la UI actual del chatbot | ✅ done | P1 | 1.65 | 1 |
| HANK-TECH-101 | Comparar el estilo editorial de Sue con la UI actual del chatbot | ✅ done | P1 | 1.64 | 1 |
| HANK-TECH-102 | Comparar el estilo elegante de Sue con la UI actual del chatbot | ✅ done | P1 | 1.51 | 1 |
| HANK-TECH-103 | Comparar el estilo creativo de Sue con la UI actual del chatbot | ✅ done | P1 | 1.36 | 1 |
| HANK-TECH-104 | Comparar el estilo brutalista de Sue con la UI actual del chatbot | ✅ done | P1 | 1.45 | 1 |
| HANK-TECH-106 | Consolidar las comparaciones de estilo y tipos y definir la lista final de cambios visu… | ✅ done | P1 | 2.33 | 1 |
| HANK-TECH-107 | Capturar y ejecutar los cambios visuales de consolidado.md | ✅ done | P1 | — | — |
| HANK-TECH-108 | Crear `.streamlit/config.toml` con el tema minimalista | ✅ done | P1 | 0.63 | 1 |
| HANK-TECH-109 | Crear `src/chatbot/ui_theme.py` con las 56 variables del contrato e inyectarlo desde `a… | ✅ done | P1 | 0.77 | 1 |
| HANK-TECH-111 | Anillo de foco visible en el input del chat | ✅ done | P2 | 0.61 | 1 |
| HANK-TECH-112 | Diferenciación visual entre turnos del historial de chat | ✅ done | P2 | 0.68 | 1 |
| HANK-TECH-162 | Flujo sin tool call: `tool_choice=auto`, `answer()` devuelve `(None, texto)` y `app.py`… | ✅ done | P1 | 1.46 | 1 |

## Datos/CSV — 14 tickets (9 done) · USD 15.41

| Ticket | Título | Estado | Prioridad | USD | Runs |
|---|---|---|---|---:|---:|
| HANK-TECH-012 | Desacoplar tests de data/sample.csv usando DataFrames en memoria como fixtures | ✅ done | P2 | — | — |
| HANK-TECH-024 | Mitigar prompt injection vía valores del dataset | ⏳ pending | P3 | — | — |
| HANK-TECH-036 | Definir y documentar la fuente de datos real (reemplazar sample.csv) | ⏳ pending | P2 | — | — |
| HANK-TECH-051 | Filtros por rango de fecha y por valor de categoría | ✅ done | P2 | 1.77 | 1 |
| HANK-TECH-065 | Perfilador determinista de datasets (eda_profile.py) | ✅ done | P2 | 2.93 | 1 |
| HANK-TECH-068 | EDA del dataset Tapalqué II | ✅ done | P2 | 2.32 | 1 |
| HANK-TECH-069 | Consolidar hallazgos del EDA en el chatbot | 🟡 not_ready | P2 | — | — |
| HANK-TECH-073 | schema_summary expone cobertura de datos (nulos) | ⏳ pending | P1 | — | — |
| HANK-TECH-116 | Tipografía monoespaciada acotada al caption del dataset | ✅ done | P3 | 0.63 | 1 |
| HANK-TECH-118 | Filtro compuesto de dos columnas categóricas simultáneas | ✅ done | P1 | 1.87 | 1 |
| HANK-TECH-148 | Fecha de referencia del dataset y resolución de expresiones temporales relativas | ✅ done | P1 | 2.78 | 3 |
| HANK-TECH-149 | Transparencia sobre límites de las tools en la explicación (filtro no aplicado, sustitu… | ✅ done | P1 | 1.66 | 2 |
| HANK-TECH-152 | filter_val multivalor (lista/isin) y regla para comparar valores de una misma columna | ✖ cancelled | P2 | — | — |
| HANK-TECH-160 | `data.py`: cobertura temporal, columna `Mes` y valores categóricos completos en `schema… | ✅ done | P1 | 1.46 | 1 |

## Docs/Presentación — 10 tickets (9 done) · USD 11.98

| Ticket | Título | Estado | Prioridad | USD | Runs |
|---|---|---|---|---:|---:|
| HANK-TECH-030 | Actualización desde molde: decisiones-rule + system_map + routing de agentes | ✅ done | P2 | — | — |
| HANK-TECH-032 | Diseñar la estructura del sistema y explicarla sin lenguaje técnico (Propuesta/PRD) | ✅ done | P1 | 1.43 | 1 |
| HANK-TECH-033 | Reformatear 00-consignas_del_trabajo.md a markdown pleno sin cambiar palabras | ✅ done | P3 | 1.24 | 1 |
| HANK-TECH-034 | Reformatear 01-primera_presentación.md a markdown pleno sin cambiar palabras | ✅ done | P3 | 0.46 | 1 |
| HANK-TECH-044 | Script run-docs.sh: genera los dos MD vía architect headless | ✅ done | P2 | 1.63 | 1 |
| HANK-TECH-045 | Registrar el proceso de docs en el sistema (routing + system_map) | ✅ done | P2 | 1.17 | 1 |
| HANK-TECH-046 | Chequeo de frescura de los docs autogenerados | ✅ done | P3 | 1.29 | 1 |
| HANK-TECH-047 | run-docs.sh: generar diagrama de flujo + doc narrativa del producto | ✅ done | P2 | 3.21 | 1 |
| HANK-TECH-048 | Registrar el diagrama/doc de flujo del producto en el sistema | ✅ done | P2 | 1.55 | 1 |
| HANK-TECH-167 | Regenerar el mapa del sistema | ⛔ blocked | P3 | — | — |

## Gráficos/Tools — 12 tickets (10 done) · USD 11.74

| Ticket | Título | Estado | Prioridad | USD | Runs |
|---|---|---|---|---:|---:|
| HANK-TECH-008 | Corregir fuga de memoria: serializar figuras matplotlib a bytes y cerrarlas | ✅ done | P2 | 0.74 | 1 |
| HANK-TECH-018 | Cerrar la figura matplotlib cuando _explain lanza (fuga en el path de error) | ✅ done | P1 | — | — |
| HANK-TECH-019 | Endurecer charts.py/data.py: convertir errores de runtime a ChartError | ✅ done | P2 | — | — |
| HANK-TECH-096 | bar_chart lanza excepción no capturada en lugar de ChartError ante rango de fechas date… | 🟡 not_ready | P1 | — | — |
| HANK-TECH-110 | Paleta de gráficos accesible en `charts.py` (reemplazar `tab10`) | ✅ done | P1 | 1.52 | 1 |
| HANK-TECH-114 | Jerarquía tipográfica del título del gráfico | ✅ done | P2 | 1.01 | 1 |
| HANK-TECH-115 | Gráfico responsive (`use_container_width`) y `page_icon` del dominio | ✅ done | P2 | 0.57 | 1 |
| HANK-TECH-119 | Ranking top/bottom-N nativo en las tools de graficado | ✅ done | P2 | 2.40 | 1 |
| HANK-TECH-122 | Soporte para consultas que requieren dos o más series/tool calls | ✅ done | P2 | 2.54 | 1 |
| HANK-TECH-151 | Resolución de valores categóricos: valores completos en schema_summary, sinónimos y no … | ✅ done | P1 | 1.20 | 1 |
| HANK-TECH-161 | Paquete `src/chatbot/charts/`: separar filtros, agregación, tools básicas y soporte | ✅ done | P1 | 1.76 | 1 |
| HANK-TECH-180 | Regenerar las docs autogeneradas y corregir las citas a charts.py en CLAUDE.md | 🟢 ready | P1 | — | — |

## Lógica de dominio — 14 tickets (6 done) · USD 11.13

| Ticket | Título | Estado | Prioridad | USD | Runs |
|---|---|---|---|---:|---:|
| HANK-TECH-050 | Binning temporal: campaña, año y estación | ✅ done | P2 | 2.36 | 1 |
| HANK-TECH-052 | Soporte animal y demanda como cálculo derivado | ✅ done | P2 | 2.30 | 1 |
| HANK-TECH-070 | dedup_by y guarda de suma sobre atributos de entidad | ⏳ pending | P1 | — | — |
| HANK-TECH-071 | Lote_id: identidad física del lote (Campo / Lote) | ⏳ pending | P1 | — | — |
| HANK-TECH-072 | Guarda de sum sobre tasas diarias | ⏳ pending | P1 | — | — |
| HANK-TECH-075 | Acumulación de MS ponderada por intervalo real | 🟡 not_ready | P2 | — | — |
| HANK-TECH-120 | Columnas de clima (lluvia/temperatura) y mes calendario agregable multi-año ausentes | ✖ cancelled | P1 | — | — |
| HANK-TECH-121 | soporte_animal: permitir agrupar por Campo (no solo por Lote) | ✅ done | P2 | 3.39 | 2 |
| HANK-TECH-123 | Bucketing de categorías agregadas no nativas (ej. pasturas implantadas) | ✅ done | P2 | 1.32 | 1 |
| HANK-TECH-150 | Abstenerse de graficar cuando la variable central no está en el dataset (clima) y decla… | ✅ done | P2 | 0.91 | 1 |
| HANK-TECH-154 | Reglas de dominio climáticas: campaña seca/fría, salida del invierno, evento de lluvia … | ✖ cancelled | P2 | — | — |
| HANK-TECH-155 | Guía de dominio ganadero en el system prompt: salvedades, equivalencias EV/raciones y r… | ✅ done | P2 | 0.85 | 1 |
| HANK-TECH-156 | soporte_animal: exponer tasa_media/superficie/ms_disponible en el summary y modo invers… | ✖ cancelled | P2 | — | — |
| HANK-TECH-157 | Comparación contra baseline: línea de referencia en bar_chart y desvío estacional en li… | ✖ cancelled | P2 | — | — |

## Deploy/Export — 11 tickets (8 done) · USD 10.60

| Ticket | Título | Estado | Prioridad | USD | Runs |
|---|---|---|---|---:|---:|
| HANK-TECH-007 | Eliminar history/ del tracking de git y agregarlo al .gitignore | ✅ done | P1 | 0.45 | 1 |
| HANK-TECH-013 | Agregar data/*.csv al .gitignore para prevenir commitear datasets reales | ✅ done | P2 | 0.43 | 1 |
| HANK-TECH-022 | .gitignore: agregar output/, *.egg-info/, __pycache__/ | ✅ done | P3 | — | — |
| HANK-TECH-029 | Reescribir el historial de git para eliminar history/ | ⏳ pending | P3 | — | — |
| HANK-TECH-031 | Actualizar la zona de dominio de CLAUDE.md al dominio real y a GitHub | ✅ done | P1 | — | — |
| HANK-TECH-035 | Subir la solución chatbot-agro a GitHub | ✖ cancelled | P1 | 2.18 | 4 |
| HANK-TECH-168 | Consolidar `## [Sin publicar]` del CHANGELOG en secciones fechadas | ⛔ blocked | P1 | — | — |
| HANK-TECH-174 | Reapuntar la config GitHub a AgroBot-Hank y documentar el flujo de export | ✅ done | P1 | 1.02 | 1 |
| HANK-TECH-175 | scripts/export_agrobot.py: export de la solución por lista blanca + overlay | ✅ done | P1 | 2.36 | 1 |
| HANK-TECH-176 | Overlay export/AgroBot-Hank/: README, .gitignore, LICENSE y dataset sintético | ✅ done | P1 | 2.44 | 1 |
| HANK-TECH-177 | Crear el repo privado LichiReinoso/AgroBot-Hank, exportar, publicar y verificar | ✅ done | P1 | 1.74 | 1 |

## RAG/Corpus (futuro) — 5 tickets (0 done) · USD 7.16

| Ticket | Título | Estado | Prioridad | USD | Runs |
|---|---|---|---|---:|---:|
| HANK-TECH-037 | Soporte de tablas relacionadas / integración multi-tabla | ⏳ pending | P3 | — | — |
| HANK-TECH-059 | Motor SQL bajo demanda + tool execute_sql | 🟡 not_ready | P2 | — | — |
| HANK-TECH-060 | RAG sobre corpus agronómico propio (épico) | ⏳ pending | P2 | — | — |
| HANK-TECH-061 | Corpus agronómico y pipeline de ingesta | ⛔ blocked | P2 | 7.16 | 4 |
| HANK-TECH-062 | Índice híbrido BM25 + denso y función de retrieval | 🟢 ready | P2 | — | — |

## Agente/LLM — 12 tickets (7 done) · USD 6.31

| Ticket | Título | Estado | Prioridad | USD | Runs |
|---|---|---|---|---:|---:|
| HANK-TECH-001 | Validar el flujo end-to-end con la API real de Claude | ⏳ pending | P1 | — | — |
| HANK-TECH-006 | Agregar tool_choice=any en agent.answer y quitar tools de _explain | ✅ done | P1 | 1.84 | 1 |
| HANK-TECH-011 | Agregar tests para agent.py con mocks del SDK de Anthropic | ✅ done | P2 | — | — |
| HANK-TECH-021 | Clarificar el retry cuando tool_use is None | ✅ done | P3 | — | — |
| HANK-TECH-027 | Thread-safety del singleton en llm.py (o documentar la limitación) | ⏳ pending | P3 | — | — |
| HANK-TECH-038 | Agente/tool de cálculos con validación de datos | ⏳ pending | P3 | — | — |
| HANK-TECH-041 | Corregir referencias rotas/estancadas en CLAUDE.md | ✅ done | P1 | — | — |
| HANK-TECH-042 | Consistencia menor de CLAUDE.md y referencias | ✅ done | P3 | — | — |
| HANK-TECH-057 | answer() rompe con HTTP 400 ante tool_use en paralelo | ⏳ pending | P2 | — | — |
| HANK-TECH-063 | Integrar el contexto recuperado al agente con citations | 🟢 ready | P2 | — | — |
| HANK-TECH-153 | Respaldo muestral por grupo (n) en el summary y salvedades de composición en la explica… | ✅ done | P2 | 3.08 | 1 |
| HANK-TECH-159 | Paquete `src/chatbot/prompt/`: extraer `_system_prompt` en secciones por archivo | ✅ done | P1 | 1.40 | 1 |

## Tests/Fixes — 6 tickets (3 done) · USD 3.34

| Ticket | Título | Estado | Prioridad | USD | Runs |
|---|---|---|---|---:|---:|
| HANK-TECH-005 | Corregir bug KeyError en _aggregate cuando y=None y agg!=count | ✅ done | P1 | 0.89 | 1 |
| HANK-TECH-089 | Contadores del header de VALIDACION.md deben excluir huérfanas | 🟡 not_ready | P3 | — | — |
| HANK-TECH-113 | Colores de aviso/error alineados a AA en `stAlert` | ✅ done | P1 | 0.98 | 1 |
| HANK-TECH-145 | Test de regresión real para "última ocurrencia" en extraer_mapeo | 🟡 not_ready | P3 | — | — |
| HANK-TECH-163 | Preparar la corrida de verificación post-refinamiento (sin API) | ✅ done | P1 | 1.47 | 1 |
| HANK-TECH-178 | Corregir link roto a docs/arquitectura_sistema.md en el README publicado de AgroBot-Hank | 🟡 not_ready | P2 | — | — |

## Entorno/Setup — 5 tickets (4 done) · USD 2.34

| Ticket | Título | Estado | Prioridad | USD | Runs |
|---|---|---|---|---:|---:|
| HANK-TECH-002 | Decidir y consolidar el entorno Python | ✅ done | P2 | 0.92 | 1 |
| HANK-TECH-003 | Reparar el entorno .venv (shebang con ruta incorrecta impide correr pytest) | ✅ done | P0 | 0.75 | 1 |
| HANK-TECH-004 | Configurar el pythonpath de pytest para resolver el import del paquete chatbot | ✅ done | P1 | — | — |
| HANK-TECH-014 | Consolidar dependencias: eliminar duplicación entre pyproject.toml y requirements.txt | ✅ done | P3 | 0.67 | 1 |
| HANK-TECH-028 | Upper-bounds en dependencias + lockfile / pip-audit | ⏳ pending | P3 | — | — |

## Otros — 6 tickets (1 done) · USD 1.33

| Ticket | Título | Estado | Prioridad | USD | Runs |
|---|---|---|---|---:|---:|
| HANK-TECH-023 | Restringir CSV_PATH a un directorio permitido (path traversal) | ⏳ pending | P3 | — | — |
| HANK-TECH-025 | Aislar output/ por sesión o trabajar solo en memoria | ⏳ pending | P3 | — | — |
| HANK-TECH-026 | Límite de tamaño del historial en st.session_state (+ rate limiting) | ⏳ pending | P3 | — | — |
| HANK-TECH-088 | Acotar CATEGORIA_HEADER_RE en parse_respondidas | 🟡 not_ready | P3 | — | — |
| HANK-TECH-105 | Evaluar los 7 tipos de página de Sue contra el chatbot y elegir el tipo de referencia | ✅ done | P1 | 1.33 | 1 |
| HANK-TECH-117 | No registrar sesiones para invocaciones headless ni /login, y limpiar las espurias | 🟡 not_ready | P2 | — | — |
