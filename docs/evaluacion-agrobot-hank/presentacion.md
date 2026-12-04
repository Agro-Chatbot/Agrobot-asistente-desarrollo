# AgroBot-Hank: evaluación integral (guion de la presentación)

Este documento acompaña a `evaluacion-agrobot-hank.pptx` y lo explica slide por slide. Para cada
una dice qué muestra, de dónde salen los números y qué hay que decir en voz alta. El desarrollo
completo de cada punto, con fuentes y salvedades, está en
[`evaluacion-extendida.md`](evaluacion-extendida.md).

- **Corte de datos:** 30-nov-2026. Cubre el repo de desarrollo `Chatbot-Hank_agro` y el export
  público `AgroBot-Hank_solution`.
- **Cómo se armó:** 8 agentes leyeron el repo en paralelo y en modo solo lectura, uno por eje:
  problema, diseño, evolución, progreso, observabilidad, costos, IAA (wiki de Cerebro) e IAA
  (clases y consigna). Ninguna cifra se inventó: todas salen de `02-System/tickets.json`,
  `decisions.json`, `history/*.json`, `mlflow.db`, `docs/preguntas/auditoria/` y `validacion/`.
- **Regenerar:** `charts.py` (gráficos, con el `.venv` del proyecto) y `build_pptx.py` (deck,
  requiere `python-pptx`). Los dos leen `costos_por_ticket.csv`, que tiene 218 filas, una por
  ticket.

---

## 1. Portada: "Dónde está, cuánto costó y qué le falta"

Hay que presentar los siete ejes que recorre la evaluación: problema, diseño, evolución,
observabilidad, costo por ticket, límites y contraste con la materia. El mensaje de entrada es que
todas las cifras son verificables en el repo. Eso responde a la clase del 20-ago: "no presentar
PPTs con números inventados".

## 2. Resumen en una slide

Son cuatro KPI que condensan el estado:

| KPI | Qué significa |
|---|---|
| **147 / 218** tickets done | 67% del backlog cerrado en tres meses, con 52 ADRs y 445 tests en verde |
| **USD 253** | lo que costó el loop agéntico de desarrollo (155 runs). Es un piso: con conversaciones y refinamiento, el piso verificable sube a ~USD 297 |
| **51% → 22%** | rechazos del auditor de completitud. Mejoró, pero el set y el modo de respuesta cambiaron entre corridas |
| **0 / 148** | auditorías con revisión humana. El juez nunca se calibró |

Veredicto en cuatro líneas. El diseño es sólido. La evaluación es abundante pero no tiene ancla
(ni baseline, ni humano, ni corrida del sistema actual). Validar costó más que construir. Lo que
falta para la nota es medir, no construir.

## 3. El problema

La frase central es "no faltan datos: el productor no puede usarlos solo". El productor tiene las
tasas de crecimiento de pasturas por lote, campaña y recurso, pero leerlas exige un técnico o
manejar planillas. AgroBot-Hank recibe una pregunta con palabras del campo y devuelve un gráfico
con 2 a 4 frases que lo explican.

La tabla muestra qué decisiones habilita: carga animal (EV y EV/ha), comparación de campañas y
lotes, sequía y lluvia, raciones y cruces no previstos vía SQL. Cada una se ata a su ADR.

**Por qué un agente y no un dashboard:** con menús el usuario tiene que saber qué columna, filtro y
agregación elegir. El LLM traduce la intención coloquial a esa consulta. El cálculo nunca lo hace
el modelo.

## 4. Usuario y alcance

- **176.121 filas reales** del dataset de tasas (2019–2026, 32 campos), más precipitaciones por
  campo 2018–2026.
- **24 + 40 preguntas reales:** las primeras de un productor (ronda 2) y las segundas del docx de
  la ronda 3.
- **504 filas sintéticas** en `sample.csv` para el repo público, porque los datos reales son
  privados.
- **80%:** la meta de respuestas correctas de la propuesta, que todavía no se alcanzó.

La columna "Dentro / Fuera" deja claro que el sistema **describe, no recomienda**. Tampoco tiene
temperatura ni finanzas. El plan B de la propuesta (confirmar la interpretación antes de graficar)
nunca se implementó.

## 5. Diseño actual

El flujo tiene cinco pasos. Streamlit dibuja. `service.py` valida la entrada (vacía o de más de
2000 caracteres). `agent.py` corre un loop de hasta 8 pasos con una tool por turno. La tool o el
SQL se validan y al final una segunda llamada al LLM explica el gráfico en 2 a 4 frases.

Lo que hay que remarcar de la tabla:
- **7 tools:** 5 gráficos genéricos, `soporte_animal` y `consultar_sql`.
- **Sandbox SQL:** DuckDB en memoria, un único `SELECT`, sin acceso externo, configuración
  bloqueada, 15 s y 20.000 filas. El modelo ve hasta 60 filas.
- **Guardas de dominio en código:** regex contra `SUM` de la tasa y de la superficie, los dos
  errores que el EDA había encontrado en respuestas publicadas.
- **System prompt:** 12 secciones curadas, unos 21,8k caracteres de reglas de dominio.
- **Memoria:** 5 turnos como texto plano. **Proveedores:** Claude Sonnet 4.6 por defecto, con
  adaptador para Gemini, Groq y OpenRouter.

## 6. Evolución: primera iteración contra hoy

La comparación clave es que **se pasó de "el LLM no ejecuta nada" (ADR-002) a "el LLM escribe
SQL, solo SELECT, en un sandbox" (ADR-047)**. Fue una apertura de autonomía deliberada y acotada:
los cruces lluvia/tasa no entraban en las tools fijas.

Las otras filas cuentan:
- calidad: de `tool_choice=any`, que forzaba siempre un gráfico, a `auto`, que puede abstenerse;
- clima: de inventar causas de sequía a tener un dataset de lluvia;
- evaluación: de un plan de 15–25 preguntas a un jurado, un auditor y un golden set de 84;
- observabilidad: de nada a MLflow;
- costo: de una estimación de USD 0,003 por consulta a ~USD 0,05 observados, entre 15 y 20 veces
  más.

## 7. Línea de tiempo

Siete hitos condensan las doce fases:
1. **MVP** (28-ago al 3-sep).
2. **Modelo de dominio** (8-sep): las preguntas respondibles pasan de 6 a 14 de 20.
3. **EDA y jurado** (10 al 12-sep): el EDA encontró superficie inflada 322 veces y tasas diarias
   sumadas como acumulado.
4. **Auditoría y export público** (14 y 15-sep).
5. **Dataset real y precipitaciones** (27-oct al 3-nov): 7 preguntas pasan de "sin tool" a
   respondidas.
6. **Producto conversacional** (21-nov): multi-turno, SQL, MLflow y multi-proveedor, con los
   aportes del fork de Daniel.
7. **Corrección semántica** (30-nov): la superficie se cuenta una vez por lote y pasa de 27.217 a
   30.271 ha.

## 8. Progreso

La tabla de estados muestra 67% done, 13% pending, 10% not_ready, 4% blocked, 3% cancelled y 2%
ready. Lo que hay que decir:
- septiembre concentró casi todo: 129 de 155 corridas y USD 233 de 253;
- desde octubre se trabaja en ciclos `/construir` de USD 3 a 8 por feature, con un solo run por
  ticket;
- **de 390 sesiones registradas, solo 18 son trabajo humano.** El resto son agentes headless
  (votos del jurado, coordinators, corridas de preguntas). Contar "sesiones" sin filtrar
  sobreestima el trabajo unas 20 veces;
- los tests pasaron de 25 a 445;
- queda abierto: validación manual de SQL y multi-turno, fixes de agregación, el golden set real
  bloqueado por crédito, el RAG y el hardening.

## 9. Observabilidad

Hay dos capas que no se tocan entre sí. Una son las **trazas en vivo con MLflow**: 19 trazas, todas
del 21-nov, con 3,4 s por llamada, 14,4k tokens de entrada y 0% de cache. La otra es la
**evaluación offline con LLM-as-judge**: jurado y auditor, que costaron USD 159.

- **Qué se mide:** cada llamada al LLM, cada pregunta evaluada (veredicto, score, faltantes
  tipados) y el costo de cada juez.
- **Qué no se mide:** la consulta como unidad (cada span es suelto, no hay árbol LLM → tool →
  LLM), el uso real (sin `session_id` ni feedback), el diseño actual y la calibración del juez.

## 10. Calidad medida

El gráfico muestra la evolución de veredictos del auditor:
- rechazos: de 51% a 22%;
- score medio: de 2,48 a 3,34 sobre 5;
- faltantes: de 205 a 104;
- de la ronda 02 a la 03: 7 preguntas pasaron a respondidas, sin regresiones.

**Salvedad que hay que decir en voz alta:** la comparación no es 1:1. Entre corridas cambian el
set (68 → 40 preguntas), el modo (API real → `claude -p` simulado) y el código. Con el criterio de
la propuesta (score de 4 o más), la última ronda da **50%, contra la meta de 80%**. Hubo solo 3
"aprueba" plenos sobre 148.

## 11. Costo de desarrollo

| KPI | Valor |
|---|---|
| Loop agéntico | USD 253,48, 155 runs, 128 de 218 tickets con dato |
| Tokens | 463 M, de los cuales 91% es cache-read |
| Mediana por ticket | USD 1,40 (media 1,98, máximo 15,72) |
| Sep → oct–nov | la mediana por ticket baja de USD 1,55 a 0,73 |

**El costo oculto son las conversaciones.** El 21-nov, único día con telemetría completa, las
conversaciones interactivas en Opus costaron ~USD 36, 4,6 veces la ejecución de tickets. Por eso
USD 253 es un piso, y el piso verificable es ~USD 297. Además, el EDA anterior subestimaba los
tokens unas 7 veces porque contaba solo el loop del coordinator, sin los subagentes.

## 12. Costo por fase

**Validar costó más que construir.** Evaluación y golden set se llevaron USD 103 (41%). El producto
propiamente dicho (UI, datos, dominio, gráficos y agente) costó USD 74 (29%). La infra agéntica
sumó USD 38 (15%) y quedaron USD 7 hundidos en el RAG bloqueado. La fase se asignó por keywords
del título, así que los porcentajes son aproximados.

## 13. Costo por ticket

De los 10 tickets más caros, 8 son de evaluación. El primero es HANK-TECH-085 (extender la
votación del jurado a 24 preguntas): USD 15,72 en 3 runs.
- **Los reintentos son caros:** 18 tickets con 2 o más runs suman el 39% del costo.
- **Pareto:** 68 tickets concentran el 80%.
- **La segunda iteración** (fork y SQL) fueron 25 tickets por USD 19,58, con un run cada uno.
  Tickets chicos y bien refinados bajaron el costo por ticket a la mitad.

La tabla completa está en `costos_por_ticket.csv`.

## 14. Límites

Son siete frentes, en orden de gravedad:
1. **Evaluación:** lo publicado (SQL y multi-turno, 21-nov) no es lo evaluado (hasta el 3-nov), y
   las últimas rondas son simuladas.
2. **Correctitud:** guardas regex eludibles (HANK-TECH-217/218), lluvia promediada presentada como
   total (202) y afirmaciones sin tool call (203).
3. **Seguridad:** sin auth, rate limit ni tope de gasto; la prompt injection vía valores del CSV
   sigue pendiente (024).
4. **Costo y latencia:** hasta 9 llamadas por pregunta de ~14k tokens cada una, sin prompt caching.
5. **Memoria:** 5 turnos sin datos y sin persistencia; los seguimientos no se evalúan.
6. **Dominio:** sin temperatura, pronóstico ni finanzas.
7. **Repo publicado:** va detrás del desarrollo, sin evaluación, sin Docker y con un solo autor.

## 15. Contraste con IAA: lo bien aplicado

- **Preferir lo determinístico** (clase del 8-oct): gráficos y soporte animal se calculan en
  código, y el LLM solo traduce.
- **Tools = calidad de datos:** están parametrizadas (`dataset`, `filters`, `group_by`) y los
  errores son tipados.
- **ReAct acotado:** 8 pasos, con el último forzado a texto.
- **Transparencia de límites** (19-nov): `prompt/limites.py`.
- **Harness** (20-ago y 1-oct): 52 ADRs, CHANGELOG, hooks, agentes y tests. Es la fortaleza más
  clara del proyecto.

## 16. Contraste con IAA: lo que vería un evaluador

| Criterio | Estado |
|---|---|
| Hipótesis contra baseline, con split dev/test | **No cumple** |
| Juez calibrado contra humano | Bajo (0 de 148) |
| RAG | **No cumple**: ADR aceptada sin código |
| Costo y latencia por tarea | Bajo |
| Prompt injection | Bajo |
| Inferencia local comparada | Bajo |
| Git distribuido | Bajo |

Lo flojo cae en el **25% de "evaluación y costos"** de la consigna. Esa es la parte que más pesa
para mejorar la nota.

## 17. Próximos pasos: "medir lo que existe antes de construir más"

1. **Medir el diseño actual:** golden set con API real en modo SQL y multi-turno, split dev/test
   fijo y baseline zero-shot (HANK-TECH-164, 207).
2. **Anclar el juez:** curar `respuesta_esperada` (HANK-TECH-165), hacer 30 anotaciones humanas,
   medir kappa y sumar un juez de otra familia de modelos.
3. **Costo y freno:** USD y latencia por consulta con MLflow, prompt caching del system prompt y
   tope por pregunta (HANK-TECH-171).
4. **Traza por consulta:** `@mlflow.trace` sobre `answer`, `_sql_loop` y `run_tool` (opción B de
   ADR-048).
5. **Guardrails y RAG:** chequeo determinístico de cifras, delimitar los datos (HANK-TECH-024) y
   arreglar las guardas (217/218). El RAG hay que hacerlo o supersederlo con una ADR.
