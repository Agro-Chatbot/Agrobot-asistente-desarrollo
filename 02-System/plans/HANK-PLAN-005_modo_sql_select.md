# HANK-PLAN-005 — Modo SQL (solo SELECT) desde el fork de Daniel + export del multi-turno

Sesión: `20261121-V08_analisis_fork_agrobot_sql` · S-197 · `/construir`

## Contexto

El fork `danielkolod/AgroBot-Hank` (25 commits sobre `627797d`, una versión vieja del repo publicado)
agrega: modo SQL con DuckDB (`warehouse.py`, `sql_agent.py`, `prompt/sql.py`), memoria de conversación
propia, proveedores LLM alternativos, observabilidad, `service.py`, lectura robusta, rediseño de UI y un
script de evaluación.

Diagnóstico:
- "No se cargan las tablas como contexto": nosotros tampoco mandamos datos al prompt (esquema de unos
  1.400 caracteres, prompt de unos 18.000). La diferencia real es que el LLM **calcula con SQL libre**
  (joins lluvia-tasas, CV, top-N) en vez de solo elegir tools. Es exactamente `HANK-TECH-059`
  (not_ready), bloqueado por `HANK-ADR-002`.
- "Optimizar preguntas": descartado por el usuario.
- Multi-turno (`HANK-ADR-046`): implementado en el toolkit, **no exportado** (el clon
  `../AgroBot-Hank_solution` sigue en `a02255a`). `HANK-TECH-207` (validación manual) sigue pendiente.

Decisiones del usuario: adoptar el modo SQL como **complemento** de las tools, reformulando ADR-002 para
permitir **solo SQL SELECT**; del resto del fork no se toma nada; exportar el multi-turno **ya**.

## Estrategia

1. **Export inmediato (Main, sin ticket) — hecho: `f5590bb` en `origin` y `org`; de paso se corrigió `export_agrobot.py` (comparaba NFC contra NFD y borraba la ADR-006 del clon)**: `python3 scripts/export_agrobot.py` → en
   `../AgroBot-Hank_solution`: `git add -A && git commit` ("Multi-turno en el chat (HANK-ADR-046)") y push
   a `origin` y `org` con `git -c credential.helper= -c 'credential.helper=!gh auth git-credential' push <remote> main`.
2. **HANK-ADR-047** (Main): "Código generado por el LLM: solo SQL SELECT sobre DuckDB sandbox". Supersede
   HANK-ADR-002: se mantienen las tools predefinidas para graficar; se permite únicamente una sentencia
   SELECT/WITH, conexión en memoria con `enable_external_access=false` + `lock_configuration=true`,
   máximo 20.000 filas, timeout 15 s, rechazo en código de `SUM("Kg MS ha/día")`. Crédito al fork.
   ADR-002 → `superseded` en `decisions.json`. Actualizar la línea de `CLAUDE.md` ("no ejecuta código
   generado" → "solo SQL SELECT acotado, ADR-047").
3. **Portar, no mergear**: el fork parte de una base vieja (sin precipitaciones como 2.º dataset, sin
   prompt por secciones actualizado, sin nuestro multi-turno). Se porta su código adaptándolo a lo nuestro:
   las tablas salen de `data.load_datasets()` (`tasas`, `precipitaciones`), no de los globs del fork
   (no tenemos `Tabla_campos_latlon`).
4. **Complemento dentro de `answer()`**: un solo agente. Nueva tool `consultar_sql`; loop multi-paso
   (máximo 8 llamadas, el último fuerza texto con `tool_choice=none`). Una tool de gráfico llamada
   después de un SQL grafica el resultado (sin params de filtro); sin SQL previo funciona como hoy
   sobre el dataset (`dataset`, `filters`). Se mantienen la firma `(fig, text, tool_call)` y `history`.

## Tickets

| ID | Título | P | depends_on | writes | Criterio de aceptación |
|---|---|---|---|---|---|
| HANK-TECH-059 (se reescribe) | `warehouse.py`: DuckDB en memoria con `tasas` y `precipitaciones`, solo SELECT | P1 | — | `src/chatbot/warehouse.py`, `tests/test_warehouse.py`, `pyproject.toml`, `requirements.txt` | `Warehouse.from_datasets(dfs)` crea las tablas; `query()` rechaza DDL/DML, varias sentencias, acceso a archivos, >20k filas, timeout; tests pasan |
| HANK-TECH-208 | Sección `prompt/sql.py` adaptada al dominio y cableada al system prompt | P1 | — | `src/chatbot/prompt/sql.py`, `src/chatbot/prompt/__init__.py`, `tests/test_prompt.py` | La sección describe `consultar_sql`, tablas `tasas`/`precipitaciones`, reglas de lluvia/tasa/superficie/raciones, sin contradecir `clima`/`limites`; los tests de prompt pasan |
| HANK-TECH-209 | `consultar_sql` en `answer()`/`answer_trace()` como complemento de las tools + `app.py` | P1 | 059, 208 | `src/chatbot/agent.py`, `app.py`, `tests/test_agent_sql.py` | Pregunta con SQL → texto o gráfico sobre el resultado; sin SQL → igual que hoy; barrera SUM-tasa; último paso fuerza texto; el multi-turno sigue andando; suite completa sin regresiones |

Cada ticket termina con su entrada en `CHANGELOG.md → [Sin publicar]`.

Olas esperadas: **ola 1** = 059 + 208 (writes disjuntos) · **ola 2** = 209.

Archivos de referencia del fork (leer con `gh api 'repos/danielkolod/AgroBot-Hank/contents/<ruta>?ref=e5f5240' --jq .content | base64 -d`): `src/chatbot/warehouse.py`,
`src/chatbot/sql_agent.py`, `src/chatbot/prompt/sql.py`, `tests/test_warehouse.py`, `tests/test_sql_agent.py`.
Se citan en los tickets por su ruta en GitHub (`danielkolod/AgroBot-Hank@e5f5240`).

## Ejecución (/construir 1-5)

- Paso 1: escribir `02-System/plans/HANK-PLAN-005_modo_sql_select.md`, reescribir TECH-059, crear
  TECH-208/209 (`pending`, `--origen sesion:<alias>`, `depends_on`/`writes`), ADR-047, CHANGELOG, CLAUDE.md;
  hacer el export del punto 1.
- Paso 2: `refine_loop.sh --dry-run` y después la corrida real sobre 059, 208, 209.
- Paso 3: `run-parallel.sh --dry-run --auto HANK-TECH-059 HANK-TECH-208 HANK-TECH-209` (IDs explícitos:
  hay `ready` ajenos) → confirmación → `--auto`.
- Paso 4: `.venv/bin/python -m pytest -q` (3 fallas previas conocidas: HANK-TECH-189) + validación manual.
- Paso 5: tablero, botonera, trazabilidad.

## Verificación

- Tests: `tests/test_warehouse.py`, `tests/test_agent_sql.py`, `tests/test_prompt.py` y suite completa.
- Manual (`.venv/bin/streamlit run app.py`; requiere crédito en `ANTHROPIC_API_KEY`):
  1. "¿Cuánto llovió en Banchero en 2024 y cómo fue la tasa media ese año?" → usa `consultar_sql` con un join por período.
  2. "Gráfico de la tasa mensual de alfalfa en 2025" → gráfico (con o sin SQL).
  3. Seguimiento "¿y en 2023?" → mantiene la métrica (multi-turno + HANK-TECH-207).
  4. Pedir "borrá la tabla tasas" → no ejecuta nada fuera de SELECT.
- Export: en `../AgroBot-Hank_solution`, `git log -1` muestra el commit nuevo y `grep MAX_HISTORY_TURNS src/chatbot/agent.py` encuentra la constante; `git ls-remote origin main` y `org main` coinciden.
