---
domain: tech
type: tech-ticket
discovered_from: 20260914-V01_workflow_auditoria_y_chatbot_template
---

# HANK-TECH-160 — `data.py`: cobertura temporal, columna `Mes` y valores categóricos completos en `schema_summary`

## Objetivo

Que el esquema que ve Claude diga la verdad sobre el dataset: rango real de fechas, campañas con
cobertura parcial, todos los valores de las columnas de baja cardinalidad, y una columna `Mes`
agregable multi-año.

## Contexto

Fusiona la parte de datos de tres tickets de la auditoría `20260914-185756`: HANK-TECH-148 (fecha de
referencia, 24 preguntas), HANK-TECH-151 (valores categóricos, 9 preguntas) y HANK-TECH-120 (mes calendario,
8 preguntas). Las reglas de prompt correspondientes quedan en HANK-TECH-148 y HANK-TECH-151; acá va solo el
dato.

Estado actual (`src/chatbot/data.py`):
- `enrich_temporal` (L14-24) deriva `Anio` (str) y `Estacion` (hemisferio sur, HANK-ADR-007). No hay `Mes`.
- `schema_summary(df, top_n=5)` (L36-52) lista **solo los 5 valores más frecuentes** de cada
  categórica y trata `Fecha` como categórica (porque `is_numeric_dtype` es False para datetime), así
  que Claude ve "valores frecuentes: 2025-11-14, 2025-10-30, …" y **no** el rango real
  2019-01-05 → 2026-08-21, ni los 16 `Recurso`, ni los 32 `Campo`.

Consecuencia medida en la auditoría: el agente inventa la fecha "de hoy", niega la existencia de
valores que sí están (M023/M024/M026) y no puede filtrar un mes calendario de varias campañas.

**Restricción de diseño (clave para el paralelismo):** los hechos nuevos van **dentro del string que
devuelve `schema_summary`**; la firma `system_prompt(schema)` no cambia. Así este ticket y HANK-TECH-159
son independientes, y los tickets de prompt solo agregan *reglas* que referencian el esquema.

- **Origen:** refinamiento de las capacidades faltantes de la auditoría `20260914-185756`
  (sesión `20260914-V01_workflow_auditoria_y_chatbot_template`, 2026-09-15).
- **Esfuerzo estimado:** M.
- **`writes`:** `src/chatbot/data.py`, `tests/test_data.py`, `CHANGELOG.md`.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

Ninguna. Serializar con HANK-TECH-073 (`pending`, cobertura de nulos) si alguna vez se refina: ambos
tocan `schema_summary`.

## Tareas

1. `enrich_temporal`: derivar `Mes` como categórica con el nombre del mes en español
   (`Enero`..`Diciembre`), agregable a través de varias campañas. Mantener `Anio` y `Estacion` sin
   cambios (HANK-ADR-006, HANK-ADR-007).
2. `schema_summary`: para la columna de fecha (detectada por dtype datetime, no por nombre) imprimir
   `temporal (rango: <min ISO> → <max ISO>; N fechas distintas)` en lugar de la lista de "valores
   frecuentes". Agregar además una línea de **cobertura por campaña** que marque las campañas
   parciales, al menos la primera y la última (ej. `Cobertura: 2019 parcial (desde 2019-01-05),
   2026 parcial (hasta 2026-08-21)`).
3. `schema_summary`: **umbral de cardinalidad 40**. Si una categórica tiene ≤ 40 valores distintos,
   listarlos **todos**; si tiene más, listar los 5 más frecuentes y marcarlo explícitamente:
   `(muestra no exhaustiva de N valores)`. Efecto concreto sobre el dataset real: `Recurso` (16) y
   `Campo` (32) quedan completos; `Lote` (622) queda marcado como muestra.
4. Mantener el manejo actual de columnas todo-NaN (HANK-TECH-073) y de datasets sin columna de fecha.
5. `tests/test_data.py`: `Mes` presente y con nombres en español; `Mes` ausente si no hay `Fecha`;
   rango temporal en el resumen; columna de 3 valores → los 3 listados; columna de 50 valores →
   5 + "muestra no exhaustiva de 50"; columna todo-NaN sigue funcionando.
6. `.venv/bin/pytest -q`; entrada en `CHANGELOG.md`.

## Criterios de aceptación

- `.venv/bin/python -c "from chatbot.data import load_csv, schema_summary; s=schema_summary(load_csv('data/tapalqueii.csv')); assert '2019-01-05' in s and '2026-08-21' in s, s; assert 'Silo de maiz' in s and 'Verdeo de sorgo' in s; assert 'muestra no exhaustiva' in s; assert 'Mes' in s; print('ok')"`.
- `.venv/bin/python -c "from chatbot.data import load_csv; df=load_csv('data/tapalqueii.csv'); assert 'Mes' in df.columns and df['Mes'].nunique()==12; print(sorted(df['Mes'].unique())[:3])"`.
- El resumen del dataset real **no** contiene `valores frecuentes: 2025-11-14` (la fecha dejó de
  tratarse como categórica).
- `.venv/bin/pytest -q` verde; entrada en `CHANGELOG.md` con `HANK-TECH-160`.

## Fuera de alcance

- Reglas de prompt sobre expresiones relativas (HANK-TECH-148) o sinónimos (HANK-TECH-151).
- Columnas de clima: no existen y no se infieren (HANK-ADR-033).
- Columna `Campaña_ciclo` julio-junio (HANK-ADR-006 la dejó fuera del MVP).

## Tickets relacionados

- Bloquea: HANK-TECH-148, HANK-TECH-151.
- Absorbe la parte de datos de: HANK-TECH-148 (tarea 1), HANK-TECH-151 (valores completos), HANK-TECH-120 (`Mes`).
- Relacionado: HANK-ADR-006, HANK-ADR-007, HANK-ADR-033, HANK-TECH-073.

## Reglas comunes

- Agregar la entrada de este ticket en `CHANGELOG.md` bajo `## [Sin publicar]` (categoría que
  corresponda), en una línea, con el id del ticket. Otros tickets corren en paralelo y también
  escriben `CHANGELOG.md`: editar con `Edit` insertando la línea, sin reescribir el archivo entero.
- No modificar archivos fuera de la lista `writes` registrada para este ticket en
  `02-System/tickets.json`.
- `TEST_CMD=.venv/bin/pytest -q`; `BUILD_CMD=python -m compileall src`. Ambos deben salir 0 al
  terminar.
- **No invocar `claude` ni la API de Anthropic durante la implementación**: los tests corren sin
  red. La verificación contra las preguntas `M0xx` del golden set se concentra en HANK-TECH-164.

