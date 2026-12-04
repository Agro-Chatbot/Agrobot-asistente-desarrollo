---
alias: 20261010-V01_agrobot_hank_construccion
session_id:
fecha_inicio: 2026-10-10
fecha_fin: 2026-10-10
estado: cerrada
descripcion: S-40 — material (ppt + md + EDA de tickets) que explica paso a paso cómo se construyó AgroBot-Hank con el sistema de desarrollo agéntico
domain: sessions
type: session
---

## Retomar

```bash
cd "/Users/lreinoso/Asistente/04-Proyectos/Chatbot-Hank_agro"
claude --resume <session_id>
```

## Objetivo

- **Objetivo**: producir una presentación (`.pptx`) y un documento (`.md`) que expliquen paso a
  paso cómo se construyó la primera solución **AgroBot-Hank** usando el sistema de desarrollo
  agéntico, con un EDA/análisis de costo sobre los tickets.
- **Entregable**: `docs/presentacion-agrobot-hank/{construccion-agrobot-hank.md, agrobot-hank.pptx}`
  + artefactos de EDA en `docs/eda/tickets_agrobot_hank/`.
- **Fuera de alcance**: modificar el producto AgroBot-Hank o re-ejecutar tickets.

## Decisiones principales

- Framing: **asistente** = este proyecto `Chatbot-Hank_agro` (sistema de desarrollo agéntico:
  CLAUDE.md, ADRs, 180 tickets, loop coder/reviewer). **Solución** = `AgroBot-Hank`, el producto
  entregado (TP Integrador IA Agéntica, UBA).
- PPT con enfoque **didáctico del método**.
- Tabla de tickets **agrupada por fase**, listando los 180 bajo su fase en el `.md`.

## Trabajo realizado

- **Dataset tickets+costo** — `docs/eda/tickets_agrobot_hank/build_dataset.py` une los 180 tickets
  de `02-System/tickets.json` con los 137 archivos `history/TECH-*.json` (suma `total_cost_usd`,
  tokens, runs por ticket) y deriva una `fase` por ticket con un clasificador de keywords sobre el
  título (13 fases; "Otros" quedó en 6). Salida: `tickets_dataset.csv`.
- **EDA de costo** — vía agente `data-analyst` (intérprete `/opt/anaconda3/bin/python`, que tiene
  pandas+matplotlib). Produjo `eda_tickets.py`, `EDA.md` y 5 charts en `charts/`. Hallazgos:
  USD 233.89 totales / 130 runs / 16.9h / 65.2M tokens (59.2M cache); Evaluación/Golden set =
  40,7% del costo; 18 tickets con 2+ runs = 42% del gasto; Pareto 57 tickets = 80%.
- **Documento narrativo** — `docs/presentacion-agrobot-hank/construccion-agrobot-hank.md`: solución,
  distinción asistente/solución (con HANK-ADR-039 citado), evidencia de CLAUDE.md/ADRs/tickets, proceso
  por fases, sección de costo con los 5 charts embebidos, y la tabla de los 180 tickets por fase
  (generada por `emit_tabla_fases.py` e insertada en §6).
- **Presentación** — `docs/presentacion-agrobot-hank/agrobot-hank.pptx` (15 slides) generada con
  `build_pptx.py` (python-pptx 1.0.2; pptxgenjs no estaba instalado localmente). Paleta agro,
  charts del EDA embebidos. QA: reabre con python-pptx (integridad OK), 0 formas fuera de lienzo;
  no se pudo renderizar a imagen (sin LibreOffice/pdftoppm local).
- **Cierre** — entrada en `CHANGELOG.md` [Sin publicar].

## Pendientes al cerrar

- Vinculación de S-40 en el índice global quedó bloqueada: `sesiones.py vincular` aborta por un
  chequeo global de integridad que falla en OTRAS sesiones (S-93, S-94, S-145 con refs colgantes),
  ajenas a S-40. El doc de sesión quedó creado; la fila en `sesiones.json` no se escribió.
- QA visual de la `.pptx`: abrir en PowerPoint/Keynote para revisar el render (no se pudo
  renderizar local).

## Próximos pasos

- Revisar la `.pptx` abriéndola y pedir ajustes de contenido/diseño si hace falta.
- Si se quiere la vinculación de S-40 en el tablero, sanear primero las refs colgantes de
  S-93/S-94/S-145 y reintentar `sesiones.py vincular`.

## Archivos relevantes

- `docs/presentacion-agrobot-hank/{construccion-agrobot-hank.md, agrobot-hank.pptx, build_pptx.py}`
- `docs/eda/tickets_agrobot_hank/{build_dataset.py, emit_tabla_fases.py, eda_tickets.py, EDA.md, tickets_dataset.csv, charts/}`

## Tickets relacionados

- Ninguno creado. El material consume el registro existente (180 tickets, 39 ADRs); no modifica
  producto ni tickets.

## Blockers

- `sesiones.py vincular S-40` (ver Pendientes): refs colgantes preexistentes en otras sesiones.
