---
domain: tech
type: decision
---

# HANK-ADR-014 — EDA como skill genérica con perfilado determinista y narrativa agéntica

## Estado

`Aceptada`

(El estado vive en `02-System/decisions.json`; acá se refleja para lectura.)

## Fecha

2026-09-10

## Contexto

El chatbot responde sobre un dataset de 176.121 filas del que nunca se hizo un análisis
exploratorio. Hace falta la capacidad de hacer EDA, y la pregunta de diseño es dónde vive la
inteligencia del análisis: en código reproducible o en el modelo.

Las fuerzas en juego: el informe es entregable del TP y sus números tienen que ser auditables; pero
los hallazgos que importan (que `agg="sum"` sobre una tasa diaria no significa nada, por ejemplo)
son de dominio y ningún script los va a formular solo. Además, el toolkit tiene otros proyectos que
van a necesitar lo mismo, así que la capacidad no debería quedar cableada a este dataset.

## Opciones consideradas

### Opción A — Híbrido: script determinista + narrativa agéntica

`~/.claude/scripts/eda_profile.py` produce métricas y figuras; la skill `/eda` y el agente leen ese
JSON, hacen cortes de confirmación y redactan el informe.

- Pros: los números son reproducibles y auditables (misma entrada → mismo JSON); el modelo aporta
  la interpretación de dominio que el script no puede; el patrón ya existe en el toolkit
  (`system_map.py`, `sanity_report.py`, `projects_status.py`), así que no hay convención nueva que
  aprender; el modelo lee un JSON y no 176k filas, lo que acota el contexto.
- Contras: dos piezas que mantener en sincronía; si el JSON no cubre un corte, hay que ampliarlo o
  salir a pandas ad hoc.

### Opción B — Agéntico puro

El agente explora con pandas vía Bash y decide los cortes sobre la marcha.

- Pros: máxima flexibilidad; encuentra cosas que nadie anticipó al escribir el script.
- Contras: no reproducible — volver a correrlo da otro informe; los números no son auditables
  contra una fuente; consume mucho contexto en salidas intermedias; caro por corrida.

### Opción C — Determinista puro

Un script genera el informe Markdown completo por plantilla.

- Pros: totalmente reproducible, barato, corre en CI.
- Contras: sin interpretación de dominio; produce un volcado de estadísticas donde hacía falta un
  juicio sobre qué invalida qué; los hallazgos valiosos del caso forrajero son exactamente los que
  una plantilla no formula.

### Opción D — Notebook manual

- Pros: control total, formato familiar.
- Contras: fuera del toolkit; no reutilizable por agentes; el trabajo no queda como capacidad sino
  como artefacto único.

## Decisión

Se elige **Opción A — híbrido**. El criterio decisivo: el informe necesita ser auditable *y*
necesita juicio de dominio, y ninguna de las opciones puras da las dos cosas. La división es
explícita — el script mide, el modelo interpreta — y el informe marca qué es medición y qué es
interpretación.

La skill es **genérica y user-level** (`~/.claude/commands/eda.md`, `~/.claude/scripts/eda_profile.py`):
recibe el dataset por argumento y sirve a cualquier proyecto del toolkit. El dataset forrajero es
el primer caso de uso, no el único.

## Consecuencias

- Positivas: los números del EDA se pueden regenerar y diffear; la capacidad queda disponible en
  todos los proyectos del toolkit; el modelo trabaja sobre un JSON acotado en vez del dataset
  entero.
- Deuda / costo asumido: el perfilador vive fuera del repo del proyecto, así que no entra en
  `pytest` — su validación es manual (corridas sobre dataset chico, real y sintético de borde).
  La interpretación no es reproducible y hay que marcarla como tal en el informe.
- Habilita: HANK-TECH-065..068. El mismo perfilador sirve después para la evaluación del retrieval
  (HANK-TECH-064) y la evaluación manual de QA (HANK-TECH-056).

## Relacionadas

- HANK-ADR-015 (agente `data-analyst`, complementaria)
- HANK-ADR-005 (docs autogeneradas por el architect: mismo patrón de script + narrativa)
- HANK-TECH-065, HANK-TECH-066, HANK-TECH-068 (origen de esta decisión)
