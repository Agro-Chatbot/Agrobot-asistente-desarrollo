---
alias: 20261121-V08_analisis_fork_agrobot_sql
session_id: 4d63dab7-2747-44b8-b01c-844d1c4c11c0
fecha_inicio: 2026-11-21 16:17 ART
fecha_fin: 2026-11-21 17:02 ART
estado: cerrada
descripcion: Análisis del fork de Daniel (AgroBot-Hank); modo SQL solo SELECT como complemento y export del multi-turno (/construir)
domain: sessions
type: session
---

## Retomar

```bash
cd ~/Asistente/04-Proyectos/Chatbot-Hank_agro
claude --resume 4d63dab7-2747-44b8-b01c-844d1c4c11c0
```

## Objetivo

- **Objetivo:** Evaluar los aportes del fork `danielkolod/AgroBot-Hank` e incorporar el modo SQL (solo SELECT) como complemento de las tools; exportar el multi-turno al repo publicado.
- **Entregable:** Plan HANK-PLAN-005, HANK-ADR-047, tickets HANK-TECH-059/208/209 ejecutados y validados; AgroBot-Hank publicado con el multi-turno.
- **Fuera de alcance:** El resto de los aportes del fork (proveedores LLM, UI, service.py, observabilidad, script de evaluación).

## Decisiones principales

- La carga de datos al arrancar se mantiene: DuckDB necesita los datos adentro (sandbox sin acceso a archivos), el prompt necesita el esquema y las tools sin SQL usan los DataFrames.
- Del fork `danielkolod/AgroBot-Hank` se adopta solo el modo SQL, como complemento de las tools; el resto (proveedores LLM, UI, service.py, observabilidad, script de evaluación) no. "Optimizar preguntas" descartado por el usuario.
- HANK-ADR-047 supersede HANK-ADR-002: el único código generado por el LLM que se ejecuta es un SELECT sobre un DuckDB aislado.
- Multi-turno exportado al repo publicado antes de validar HANK-TECH-207 (decisión del usuario).

## Trabajo realizado

- Análisis del fork — `gh repo view` + `compare` contra `LichiReinoso/AgroBot-Hank` (25 commits sobre `627797d`), clonado en el scratchpad; lectura de `warehouse.py`, `sql_agent.py` y `prompt/sql.py`. Hallazgos: nosotros tampoco mandamos tablas al prompt (esquema de unos 1.400 caracteres); el aporte real es SQL libre = HANK-TECH-059.
- Chequeo del multi-turno — implementado en el toolkit, pero el clon publicado seguía en `a02255a`.
- Export — `scripts/export_agrobot.py` + commit `f5590bb` en `../AgroBot-Hank_solution`, push a `origin` y `org` con el credential helper de gh (ruta absoluta `/Users/mac/.local/bin/gh`). Bug corregido de paso: el export borraba la ADR-006 por comparar NFC contra NFD (se normaliza con `unicodedata`).
- Paso 1 — HANK-PLAN-005, HANK-ADR-047 (+ ADR-002 superseded en `decisions.json`), HANK-TECH-059 reescrito y 208/209 nuevos (`register_ticket.py` + `writes`/`depends_on`/`origen` en `tickets.json`), CHANGELOG, CLAUDE.md (alcance y restricciones).
- Paso 2 — `refine_loop.sh` sobre los 3 tickets: los 3 READY, USD 1.34.
- Paso 3 — `run-parallel.sh --auto` con IDs explícitos: ola 1 059+208 done (USD 1.80), ola 2 209 done (USD 0.74). Log `history/parallel/auto_20261121-162809.log`.
- Paso 4 — `pytest -q`: 369 pasan / 3 fallan (previos, HANK-TECH-189). Validación manual diferida por el usuario: se amplió HANK-TECH-207 con las 4 pruebas del modo SQL.
- Export del modo SQL — `MANIFEST` + README del overlay (`export/AgroBot-Hank/README.md`), `export_agrobot.py`, tests del clon con `PYTHONPATH=src` y el venv del toolkit (199 pasan; el `.venv` del clon apunta a `/Users/lreinoso`), commit `cfe89c2` en `origin` y `org`.
- Arquitectura del modo SQL documentada — `docs/arquitectura_modo_sql.md` escrito a mano (no lo pisa `run-docs.sh`), con números verificados contra el código, y entidad "Almacén SQL" en `CLAUDE.md` que apunta a él (opción elegida por el usuario frente a regenerar con `run-docs.sh`).
- Consultas de arquitectura respondidas — las tablas se cargan una vez al arrancar la app en DuckDB (unos 8 s, 21 MB, medido), no en el contexto; al LLM llegan el esquema, como mucho 60 filas por consulta y 5 turnos. Carga diferida y `.duckdb` pre-armado evaluados y no adoptados.

## Pendientes al cerrar

- Validación manual (HANK-TECH-207: multi-turno + modo SQL).
- Paso 5 (dashboards).

## Próximos pasos

- Validar con `.venv/bin/streamlit run app.py` siguiendo HANK-TECH-207; después `/construir 5` (dashboards). Opcional: sumar `docs/arquitectura_modo_sql.md` al MANIFEST del export.

## Archivos relevantes

- `src/chatbot/warehouse.py`, `src/chatbot/prompt/sql.py`, `src/chatbot/agent.py`, `app.py`, `scripts/export_agrobot.py`
- `02-System/plans/HANK-PLAN-005_modo_sql_select.md`, `02-System/decisions/HANK-ADR-047_sql_select_generado_por_llm.md`

## Tickets relacionados

- HANK-TECH-059, HANK-TECH-208, HANK-TECH-209 (done) · HANK-TECH-207 (pending, ampliado)

## Blockers

- Ninguno.
