---
alias: 20260910-V01_skill_eda_y_eda_dataset
session_id: e9fa8e99-466d-4929-b6e7-ebf5d6dc7400
fecha_inicio: 2026-09-10
fecha_fin: 2026-09-10 18:36 ART
estado: cerrada
descripcion: Construcción de la capacidad de EDA del toolkit (skill /eda genérica, perfilador determinista, agente data-analyst) y EDA del dataset Tapalqué II. Se registran HANK-ADR-014/015 y el backlog HANK-TECH-065..069.
domain: sessions
type: session
---

## Retomar

```bash
cd "/Users/lreinoso/Asistente/04-Proyectos/2026Q3_Chatbot"
claude --resume e9fa8e99-466d-4929-b6e7-ebf5d6dc7400
```

## Objetivo

Construir la capacidad de análisis exploratorio del toolkit y ejercerla sobre el dataset del
chatbot: una skill `/eda` genérica y reutilizable, un perfilador determinista detrás de ella, un
agente `data-analyst` con mandato técnico, y el EDA real de `data/tapalqueii.csv`.

El disparador: el chatbot responde 14 de las 20 preguntas de `docs/preguntas_ejemplo.md` sobre un
dataset de 176.121 filas del que nunca se verificó la calidad. Lo único que el sistema sabe de él
es el `schema_summary` que va al system prompt (min, max, media, valores frecuentes). Quedan sin
verificar la cadencia de medición, la estabilidad de `Superficie ha` por lote, la validez semántica
de `agg="sum"` sobre una tasa diaria, y la cobertura real de cada campaña.

## Decisiones principales

- **HANK-ADR-014** — EDA híbrido: perfilador determinista (números reproducibles) + narrativa agéntica
  (interpretación de dominio). Skill genérica user-level, reutilizable en todos los proyectos.
- **HANK-ADR-015** — Agente `data-analyst` con escritura acotada: escribe artefactos de análisis
  (`docs/eda/**`, `scripts/eda*.py`), nunca código de producto (`src/chatbot/**`, `app.py`).
- **HANK-ADR-017** — Validación de respuestas por jurado heterogéneo de tres agentes con criterios
  ortogonales, no N corridas de un mismo juez: los votos de un solo modelo correlacionan entre
  sí y miden consistencia, no correctitud.
- **HANK-ADR-018** — Registro de validación con JSON como fuente de verdad y tabla derivada, con
  separación explícita entre campos derivados (se regeneran) y curados (se preservan).

## Trabajo realizado

- Sesión creada y registrada en el índice.
- Backlog de la capacidad de EDA: HANK-TECH-065..069.
- HANK-ADR-014 y HANK-ADR-015 registradas.
- EDA del dataset corrido (HANK-TECH-068): tres hallazgos etiquetados INVALIDA sobre respuestas ya
  publicadas — suma de `Superficie ha` inflada 322,3x, `groupby("Lote")` que mezcla lotes
  homónimos (9,81%), y suma de una tasa diaria como si fuera acumulado (~5x).
- Backlog del registro de validación con jurado de agentes (HANK-TECH-076..080) y de los fixes del
  EDA (HANK-TECH-070..075), con HANK-ADR-017 y HANK-ADR-018.

## Pendientes al cerrar

- Ejecutar el backlog HANK-TECH-065..068 (HANK-TECH-069 se refina después del EDA).

## Próximos pasos

Ejecutar el backlog del registro de validación con `./run-parallel.sh --auto`: ola 1 = HANK-TECH-076
(registro + script) y HANK-TECH-078 (agente `evaluador-dominio`), ola 2 = HANK-TECH-077 (sembrar errores)
y HANK-TECH-079 (`run-jurado.sh`), ola 3 = HANK-TECH-080 (primera votación). Después de eso, pasar los
fixes HANK-TECH-070..074 a `ready` —registrando antes sus dos ADR— y correrlos.

## Archivos relevantes

- `~/.claude/scripts/eda_profile.py` — perfilador determinista (a crear, HANK-TECH-065)
- `~/.claude/commands/eda.md` — skill `/eda` (a crear, HANK-TECH-066)
- `~/.claude/agents/data-analyst.md` — agente de análisis (a crear, HANK-TECH-067)
- `docs/eda/eda_tapalqueii.md` — informe del EDA (a generar, HANK-TECH-068)
- `data/tapalqueii.csv` — 176.121 filas; `Fecha`, `CREA`, `Campo`, `Lote`, `Recurso`,
  `Kg MS ha/día`, `Superficie ha`

## Tickets relacionados

- HANK-TECH-065 — Perfilador determinista de datasets (`eda_profile.py`)
- HANK-TECH-066 — Skill `/eda`: orquestación de perfilado + informe
- HANK-TECH-067 — Agente `data-analyst` + registro en el routing
- HANK-TECH-068 — EDA del dataset Tapalqué II
- HANK-TECH-069 — Consolidar hallazgos del EDA en el chatbot (`not_ready`)

## Blockers

Ninguno.
