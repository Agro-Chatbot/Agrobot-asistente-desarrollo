---
alias: 20261204-V01_comparar_agrobot_vs_repo_daniel
session_id: a9da1480-85cf-4f57-aa14-c97d87d6e50b
fecha_inicio: 2026-12-04 14:25 ART
fecha_fin: (activa)
estado: activa
descripcion: S-242 — comparación con el fork de Daniel, tickets HANK-TECH-219..222 y publicación de la solución (README, .env.example, datos anonimizados, limpieza del tooling)
domain: sessions
type: session
---

## Retomar

```bash
cd ~/Asistente/01-Coordinador-Charls_firstclass
claude --resume a9da1480-85cf-4f57-aa14-c97d87d6e50b
```

## Objetivo

- **Objetivo:** comparar `04-Proyectos/AgroBot-Hank_solution` con https://github.com/danielkolod/AgroBot-Hank (deploy: https://agro-bot-hank--danielkolod.replit.app).
- **Entregable:** informe de diferencias (funcionalidad, arquitectura, datos/RAG, evaluación) y qué conviene adoptar.

## Decisiones principales

- No traer la lectura robusta de archivos del fork: `data.py` ya la tiene.
- El sanity/agentes del toolkit no se publican en la solución: salen del repo (`git rm --cached`) y quedan ignorados en disco.
- Se publican los datasets reales en los repos privados (`origin` y `org`), aclarando en el README que están anonimizados con nombres de campo ficticios.
- `.env.example` con rutas relativas (no `/Users/mac/...`) para que funcione en cualquier clon.

## Trabajo realizado

- Comparación solution vs fork `danielkolod/AgroBot-Hank` — `git clone --depth 1` al scratchpad, `comm` sobre `git ls-files` de ambos y `diff` de firmas (`def`/`class`) en `agent.py`, `service.py`, `warehouse.py`, `llm.py`; lectura de su `docs/informe_evolucion_y_evaluacion.md`. Mismo origen, convergen en SQL sobre DuckDB; el fork suma tabla `campos`, `sql_agent.py` con barreras, `tracing.py` propio, benchmark con referencia SQL (33/46 y 21/27) y deploy en Replit.
- Tickets HANK-TECH-219 (benchmark con corrector, P2), 220 (tabla `campos`, P2, blocked por falta de `Tabla_campos_latlon`), 221 (barreras del modo SQL, P2, par de HANK-TECH-072) y 222 (mensajes de error del proveedor, P3) — Markdown en `02-System/tech-tickets/` + `scripts/register_ticket.py`; asociados a S-242 con `sesiones.py set S-242 tickets=...`.
- Fix de rutas vacías — `config.py`: `os.getenv("CSV_PATH") or default` (ídem `PRECIP_CSV_PATH`); antes `CSV_PATH=` vacío resolvía a la raíz y la carga fallaba. Test `tests/test_config.py` (reload del módulo con `monkeypatch`).
- `.env.example` — `LLM_PROVIDER=gemini`, `GEMINI_API_KEY=`, `CSV_PATH=data/tasas_crecimiento_tapalqueii.csv`, `PRECIP_CSV_PATH=data/Campo_precipitaciones_2018-2026.csv`, `MLFLOW_TRACKING_URI=http://localhost:5001`; igual en este proyecto y en la solución.
- README de la solución con la estructura del fork — editado en el overlay `export/AgroBot-Hank/README.md` y copiado al clon: Setup (antes de Cómo empezar), Elegir el LLM (tabla con los defaults de `config.py`), Datos (anonimizados), Precipitaciones, Observabilidad (`mlflow ui --port 5001`), estructura con `service.py`/`llm_openai.py`; se quitó `docs/arquitectura_sistema.md` (no existe).
- `requirements.txt` — `-e .[proveedores,observabilidad]` + `pytest`; un solo `pip install -r requirements.txt` (verificado en el `.venv` del clon).
- Limpieza del repo publicado — `git rm --cached` de `.claude/agents/`, `SANITY.md`, `monitoring/`, `run-sanity.sh`, `scripts/{sanity_report,append_run_manifest}.py` + `.gitignore` (también `mlflow.db`, `mlartifacts/`); CHANGELOG del clon con párrafo "Versionado" corregido.
- Datos en el repo — copia de los dos CSV a `../AgroBot-Hank_solution/data/` y se quitó `data/*.csv` del `.gitignore`.
- Commits en el clon `c9c6bbd`, `5b7c8a8`, `0318353`, `7836398`, pusheados a `origin` (LichiReinoso) y `org` (Agro-Chatbot) con `-c credential.helper='!gh auth git-credential'` y `-c http.postBuffer=524288000` para el pack de 14 MB.
- Verificación — suite del clon 251 passed con `MLFLOW_TRACKING_URI=` vacío; aquí 453 passed + 3 fallos previos en `test_auditoria_preguntas.py` (esperan `TECH-119` sin prefijo `HANK-`).

## Pendientes al cerrar

- Los 3 fallos previos de `tests/test_auditoria_preguntas.py` (prefijo `HANK-` en los IDs) siguen sin ticket propio.
- Con `MLFLOW_TRACKING_URI` definido y sin `mlflow ui` levantado, app y tests se cuelgan al importar `llm.py` (no capturado como ticket).
- `GITHUB_TOKEN` del `.env` del clon vencido.

## Próximos pasos

- Pedirle a Daniel `Tabla_campos_latlon` para destrabar HANK-TECH-220.
- Refinar/ejecutar HANK-TECH-219 (benchmark) antes que 221, para medir las barreras.

## Archivos relevantes

- `export/AgroBot-Hank/README.md`, `.env.example`, `requirements.txt`, `src/chatbot/config.py`, `tests/test_config.py`
- `../AgroBot-Hank_solution/` (README, `.gitignore`, `data/`, CHANGELOG)

## Tickets relacionados

- HANK-TECH-219, HANK-TECH-220, HANK-TECH-221, HANK-TECH-222 (nuevos); HANK-TECH-072, HANK-TECH-086 (relacionados)

## Blockers

- HANK-TECH-220: falta el archivo `Tabla_campos_latlon`.
