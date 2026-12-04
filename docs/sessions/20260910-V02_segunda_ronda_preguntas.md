---
alias: 20260910-V02_segunda_ronda_preguntas
session_id: 6fd50f2c-5c13-4be7-a5d3-e5efc3554069
fecha_inicio: 2026-09-10
fecha_fin: 2026-09-10 18:36 ART
estado: cerrada
descripcion: Segunda ronda de preguntas — 24 preguntas reales de un productor estructuradas, corridas en dos variantes con un subagente por pregunta y evaluadas por el jurado. Backlog HANK-TECH-081..087 y HANK-ADR-019/020.
domain: sessions
type: session
---

## Retomar

```bash
cd "/Users/lreinoso/Asistente/04-Proyectos/2026Q3_Chatbot"
claude --resume 6fd50f2c-5c13-4be7-a5d3-e5efc3554069
```

## Objetivo

Montar la segunda ronda de preguntas del chatbot: tomar las 24 preguntas reales que aportó un
productor/asesor del dominio, dejarlas en un formato que un script pueda consumir, correrlas
contra el agente en sesiones independientes y paralelas, y consolidar las respuestas con su
evaluación.

## Decisiones principales

- **HANK-ADR-019** — Correr las preguntas en **dos variantes**: literal (tal como las formula el
  productor) y normalizada al dataset. El mapeo de los 16 campos ficticios se ancla en los lotes
  que sí existen en el CSV, se congela en el repo y usa pares `(Campo, Lote)`. Fecha de
  referencia fija = 2026-08-21 para resolver "hoy" / "este mes".
- **HANK-ADR-020** — La corrida usa **un subagente por pregunta** (con sus dos variantes) y fragmentos
  JSON con ensamblado determinista, en vez de un script con concurrencia interna. Decisión del
  usuario; además aísla por proceso los dos problemas conocidos (`pyplot` no thread-safe y el
  singleton sin lock de `llm.py`) sin tocar código de producción.
- La evaluación **no** estrena mecanismo propio: se apoya en el jurado de HANK-ADR-017 y el registro
  de validación de HANK-ADR-018 (HANK-TECH-076..080), extendiéndolo al set nuevo.

## Trabajo realizado

- Cruce de las 24 preguntas contra `data/tapalqueii.csv`: ninguno de los 16 campos nombrados
  existe (el dataset tiene otros 32), pero **los lotes sí** (los recursos también, con dos
  ambigüedades: `festuca` y `agropiro` tienen dos candidatos cada uno). El trío
  `20b`/`8a`/`14agropiro` solo convive en Shaw; los pares `4`/`8` y `3c`/`4b` aparecen en más de
  un campo pero concentran su volumen en Montenegro y Capandeguy. No hay columna de lluvia, y el
  último dato es del 2026-08-21.
- Backlog HANK-TECH-081..087 creado y registrado, con dependencias y HANK-ADR-019/HANK-ADR-020.
- Se detectó y resolvió una colisión: otra sesión registró HANK-TECH-070..080 en paralelo (fixes del
  EDA + jurado de validación). Dos tickets propios se eliminaron por quedar cubiertos por
  HANK-TECH-071 (`Lote_id`), el veredicto propio se reemplazó por HANK-TECH-085 (extender el jurado
  existente) y el resto se renumeró de HANK-TECH-081 en adelante.

## Pendientes al cerrar

- La revisión de los siete tickets por el `planner` quedó en curso al momento de escribir esto.

## Próximos pasos

Previsualizar la ola con `./run-parallel.sh --dry-run --wave` y ejecutar la ola 1
(HANK-TECH-081 + HANK-TECH-087), que no dependen de nada.

## Archivos relevantes

- `docs/preguntas/01-preguntas/01-preguntas.md` — el insumo crudo (24 preguntas).
- `02-System/tech-tickets/HANK-TECH-081..087` — el backlog de la ronda.
- `02-System/decisions/HANK-ADR-019_preguntas_dos_variantes.md`, `HANK-ADR-020_corrida_subagente_por_pregunta.md`.

## Tickets relacionados

- Nuevos: HANK-TECH-081, HANK-TECH-082, HANK-TECH-083, HANK-TECH-084, HANK-TECH-085, HANK-TECH-086 (`blocked`), HANK-TECH-087.
- Cierra: HANK-TECH-054 (vía HANK-TECH-081). Alimenta: HANK-TECH-055, HANK-TECH-056.
- Se apoya en: HANK-TECH-076..080 (jurado), HANK-TECH-071 (`Lote_id`).

## Blockers

- HANK-TECH-086 espera que el usuario aporte la correspondencia real entre los campos nombrados en
  las preguntas y los del dataset (o confirme que no existe).
