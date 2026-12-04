# HANK-PLAN-007 — Semántica de agregación de superficie: `dedup_by` + guardas de suma

Proyecto: chatbot (`04-Proyectos/Chatbot-Hank_agro`) · Sesión: `20261130-V01_dedup_suma_superficie` (S-230)

## Contexto

`Superficie ha` es un atributo del lote, pero el dataset tiene una fila por medición, así que el valor se repite unas 283 veces por lote. Sumarlo fila a fila infla el resultado unas 322 veces: da 8.772.736,92 ha. Hay una respuesta ya publicada con un error de este tipo (P20: 72,5% de Campo natural). HANK-TECH-070 lo encara. HANK-TECH-080, su dependencia, ya está done, así que hay línea de base del jurado.

**Gap respecto del ticket original (escrito antes de ADR-044/047/050):**
- `charts.py` ya es un paquete. Los cambios van en `src/chatbot/charts/aggregate.py` (`_aggregate` en las líneas 54-68 y `_aggregate_group_by` en las 71-119) y en `charts/basic.py`: `bar_chart` (139), `line_chart` (174), `pie_chart` (241) y los schemas `BAR_CHART_SCHEMA` (343) y `PIE_CHART_SCHEMA` (416).
- `_system_prompt` ya solo delega. El texto sobre gráficos vive en `src/chatbot/prompt/graficos.py`; en las líneas 42-43 recomienda `bar_chart` sobre `Superficie ha` sin indicar `agg`.
- **La UI siempre responde por `_sql_loop`** (`agent.py:296`). Ahí la única guarda es `_SUM_TASA` (`agent.py:47-52`). Nada bloquea `SUM("Superficie ha")`.
- **El criterio 27.217,16 ha estaba mal.** Sale de hacer MAX agrupando solo por `Lote`, lo que fusiona 61 lotes homónimos de campos distintos. Agrupando por (Campo, Lote), la superficie física da **30.271,32 ha**.
- Los lotes rotan de recurso. Por eso, agrupando por (Campo, Lote, Recurso) el total da 32.064,97 ha y Campo natural queda en 48,3%. Ese desglose por recurso cuenta dos veces los lotes que rotaron, y hay que avisarlo.

## Estrategia (decisiones cerradas con el usuario → HANK-ADR-052)

- **Las tools se vuelven explícitas.** No se infiere por el nombre de la columna ni se prohíbe `sum` en general. Todo queda en una sola ADR, HANK-ADR-052 "Semántica de agregación de atributos de entidad", que también cubre a HANK-TECH-072.
- **`dedup_by`** recibe un string o una lista de columnas. Antes de agregar se colapsa a una fila por (`dedup_by` + clave de grupo), tomando `max(y)`. Aplica en `bar_chart`, `line_chart` y `pie_chart`, por las dos rutas: `_aggregate` y `_aggregate_group_by`.
- **La guarda de los gráficos depende de los datos, no solo del nombre de la columna.** Levanta `ChartError` cuando:
  - `agg="sum"` y `y`/`value` es `"Superficie ha"`,
  - no se pasó `dedup_by`,
  - y el df tiene filas repetidas por (`Campo`, `Lote`), o por `Lote` si no existe `Campo`.

  Así no hay falso positivo cuando se grafica un resultado SQL que ya viene deduplicado. El mensaje sugiere `dedup_by=["Campo","Lote"]`.
- **Aviso de rotación en el summary.** Si después de deduplicar un mismo (Campo, Lote) aparece en más de un grupo, el summary agrega: "N lotes aparecen en más de un grupo (rotación): el total supera la superficie física". Esto cubre la salvedad que pedía la auditoría (M020).
- **La guarda de SQL va en un ticket aparte y paralelo.** Un regex `_SUM_SUPERFICIE` bloquea `SUM("Superficie ha")` directo. El error explica el patrón correcto, `SUM(sup) FROM (SELECT MAX("Superficie ha") AS sup ... GROUP BY "Campo","Lote")`. `prompt/sql.py:29-30` se alinea con la ADR: la superficie física va por Campo+Lote, y el desglose por Recurso advierte la rotación.
- Cuando HANK-TECH-071 agregue `Lote_id`, alcanzará con `dedup_by="Lote_id"`. En este plan no se toca 071.

## Tickets

| ID | Título | P | depends_on | writes | Criterio de aceptación |
|---|---|---|---|---|---|
| HANK-TECH-070 (existente, se reescribe) | `dedup_by` y guarda de suma sobre atributos de entidad (gráficos) | P1 | HANK-TECH-080 (done) | `src/chatbot/charts/aggregate.py`, `src/chatbot/charts/basic.py`, `src/chatbot/prompt/graficos.py`, `tests/test_charts.py`, `CHANGELOG.md` | Sobre `data/deprecated/tapalqueii_20261027.csv`, `pie_chart(category="Recurso", value="Superficie ha", agg="sum", dedup_by=["Campo","Lote"])` da 32.064,97 ha (Campo natural 48,3%) y avisa la rotación. `bar_chart(x="Campo", y="Superficie ha", agg="sum", dedup_by=["Campo","Lote"])` totaliza 30.271,32 ha. Sin `dedup_by`, `ChartError` con la sugerencia. Un df ya deduplicado no dispara la guarda. `pytest -q` en verde. |
| HANK-TECH-216 (nuevo) | Guarda SQL contra `SUM("Superficie ha")` en `_sql_loop` | P1 | — | `src/chatbot/agent.py`, `src/chatbot/prompt/sql.py`, `tests/test_agent_sql.py`, `CHANGELOG.md` | `SUM("Superficie ha")` directo devuelve `SqlError` con el patrón de subconsulta. `SUM(sup)` sobre una subconsulta con MAX pasa. `prompt/sql.py` dice Campo+Lote y menciona la rotación. Si `test_prompt.py` fija ese texto, se ajusta dentro del ticket. `pytest -q` en verde. |

`CHANGELOG.md` es compartido; lo maneja `SHARED_FILES`. Fuera de los dos tickets queda: HANK-TECH-071 (`Lote_id`), HANK-TECH-072 (guarda de tasas en los gráficos, que sí se apoya en HANK-ADR-052) y HANK-TECH-074 (regenerar respuestas y revotar).

**Olas esperadas:** una sola ola, con 070 y 216 en paralelo (sus `writes` son disjuntos sin contar el CHANGELOG). Las olas se lanzan con IDs explícitos porque hay 5 tickets `ready` de otros trabajos (062, 063, 158, 172, 180).

## Al aprobar (paso 1 de `/construir`)

1. `02-System/plans/HANK-PLAN-007_semantica_agregacion_superficie.md` con este plan.
2. Reescribir el cuerpo de `HANK-TECH-070_dedup_suma_atributos_entidad.md`: paths actuales, `dedup_by` como lista, criterios con las cifras corregidas y referencia a HANK-ADR-052. La "Decisión pendiente" pasa a resuelta. Su `note` en `tickets.json` se actualiza para que no diga "requiere ADR"; queda `pending`.
3. Crear `HANK-TECH-216_guarda_sql_suma_superficie.md` desde `_TEMPLATE.md` y registrarlo con `register_ticket.py ... pending --origen sesion:20261130-V01_dedup_suma_superficie --origen ticket:HANK-TECH-070`, más su `writes`. Agregar `writes` también a 070.
4. HANK-ADR-052 desde `_TEMPLATE.md`, con su fila en `decisions.json` (estado "Aceptada", igual que las demás).
5. `CHANGELOG.md` → `[Sin publicar]` → `### Added`: plan, ticket y ADR.

## Verificación (paso 4)

- `pytest -q` en la raíz del chatbot.
- Un script de una sola corrida carga el CSV real con `load_csv("data/deprecated/tapalqueii_20261027.csv")` y llama a `run_tool("pie_chart", …)` y `run_tool("bar_chart", …)` con y sin `dedup_by`. Se comparan las cifras de arriba y el mensaje de error.
- La guarda SQL se prueba con `Warehouse` sobre el mismo CSV: la consulta directa se bloquea y la subconsulta con MAX da 30.271,32.
- Validación manual tuya: preguntar en la UI "¿qué porcentaje de la superficie es campo natural?" y revisar que la respuesta no infle la superficie.
