---
domain: tech
type: tech-ticket
---

# HANK-TECH-194 — System prompt para dos datasets (`base.py` + reescritura de `clima.py`)

## Objetivo

Que el system prompt describa los dos datasets, enseñe a elegir `dataset` y a agregar la lluvia correctamente, y reemplace la regla "no hay datos de lluvia" de HANK-ADR-033.

## Contexto

HANK-ADR-044 supersede HANK-ADR-033. `prompt/base.py` dice "un único dataset" e interpola `schema`; el schema pasará a venir con encabezados `### Dataset \`tasas\`` / `### Dataset \`precipitaciones\`` (HANK-TECH-192). `prompt/clima.py` hoy prohíbe tool calls ante preguntas de lluvia. Datos: precipitaciones = mm acumulados por péntada (~5 días), 32 campos (mismos nombres que tasas), 2018-01-01..2026-08-26 (2026 parcial); tasas arranca 2019-01-05.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

Ninguna (el texto no depende del código de 192/193; solo de los nombres acordados: `dataset`, `tasas`, `precipitaciones`, `Precipitación mm`).

## Tareas

- [ ] `base.py`: dos datasets (`tasas`: tasas de crecimiento de pasturas; `precipitaciones`: lluvia por campo y péntada); toda tool genérica lleva `dataset` (default `tasas`), las columnas se toman del esquema del dataset elegido; `soporte_animal` solo tasas.
- [ ] `clima.py` reescrito: lluvia disponible en `precipitaciones` (`Precipitación mm`, acumulado por péntada) → `agg="sum"` para "cuánto llovió" en un mes/campaña/período, `mean` solo si piden lluvia promedio por péntada; comparar años completos (2026 parcial hasta 2026-08-26; tasas no tiene 2018); temperatura **sigue ausente** (mantener la regla de responder sin tool call y sin proxy para temperatura); "año seco" se responde con mm totales del año vs los otros años del campo, sin inferirlo de la tasa; no atribuir causalidad lluvia→tasa ni cruzarlas en una sola tool call (no hay tool de cruce: ofrecer los dos gráficos por separado); atribución de terceros sigue sin ser hallazgo de datos salvo que los mm la muestren.
- [ ] `tests/test_prompt.py`: reemplazar los 5 tests de clima de ADR-033 por tests de la regla nueva (lluvia en `precipitaciones`, `agg="sum"`, temperatura ausente, sin causalidad); ajustar el docstring del módulo `clima.py`. `test_esquema_real_...` sigue usando `load_csv` (no tocar callers).
- [ ] Nota en `## Tickets relacionados`: entradas del golden set que esperan `no_tool` ante lluvia → HANK-TECH-197.
- [ ] Entrada en CHANGELOG.md → [Sin publicar] → ### Changed

## Criterios de aceptación

- `prompt.system_prompt(schema)` nombra los datasets `tasas` y `precipitaciones`, la regla `agg="sum"` para mm, la cobertura 2026 parcial, temperatura ausente y la prohibición de atribución causal.
- Ya no contiene "no tiene** columnas de lluvia".
- `.venv/bin/python -m pytest -q` verde.

## Fuera de alcance

Código de tools/carga/callers; curar el golden set (HANK-TECH-197); tool de cruce (HANK-TECH-196).

## Tickets relacionados

- Plan: `02-System/plans/HANK-PLAN-002_dataset_precipitaciones.md` (origen: sesion:20261103-V01_agregar_csv_precipitaciones)
- ADR: HANK-ADR-044 (supersede HANK-ADR-033)
- Relacionado: HANK-TECH-197 (golden set de lluvia obsoleto)
- Nota: las entradas del golden set que esperan `no_tool` ante preguntas de lluvia quedan obsoletas con este prompt; se curan en HANK-TECH-197.

## Precisiones de la revisión

- Verificado: `src/chatbot/prompt/base.py:7` dice "sobre un único dataset" y `:10` interpola `f"Esquema del dataset:\n{schema}"`. Pasa a "Esquema de los datasets:"; el `schema` llega ya con los encabezados `### Dataset \`tasas\`` / `### Dataset \`precipitaciones\`` (HANK-TECH-192), así que `base.py` no los arma.
- Verificado: `src/chatbot/prompt/clima.py` (23 líneas, `SECCION` con el título `## Variables climáticas ausentes`), docstring en la línea 1 que cita HANK-ADR-033. El título pasa a algo como `## Lluvia y variables climáticas`, y el docstring cita HANK-ADR-044 (supersede 033). `prompt/__init__.py` no cambia: el nombre de sección `clima` y su orden quedan iguales.
- Verificado: los 5 tests de clima a reemplazar son `tests/test_prompt.py:172-202` (`test_clima_nombra_variables_climaticas_ausentes`, `..._ordena_responder_sin_tool_call_con_alternativa`, `..._prohibe_grafico_sustituto_no_pedido`, `..._anio_seco_no_determinable`, `..._atribucion_de_terceros_no_es_hallazgo_de_datos`). Hay que conservar, en su versión nueva: la regla de responder sin tool call y sin proxy para **temperatura**, y la de que la atribución de terceros no es un hallazgo de los datos. Opcional: poner un marcador estable para `"clima"` en `marcador_por_seccion` (línea 30, hoy `None`).
- Agregado a las tareas de `clima.py`: con dos datasets, "la última fecha con datos" de `temporal.py:12` (máximo de `Fecha`) cambia según el dataset. Tasas termina el 2026-08-21 y precipitaciones el 2026-08-26. `clima.py` debe aclarar que las expresiones relativas ("este año", "el último mes") se resuelven contra el rango del dataset elegido. No se toca `temporal.py`.
- Verificado: `test_esquema_real_incluye_todos_los_valores_de_recurso_y_campo` (`tests/test_prompt.py:257`) usa `data.load_csv(config.CSV_PATH)` y sigue válido sin cambios. `ganaderia.py:25` menciona "sequía" como causa no atribuible a un extremo del histograma de tasas: es coherente con la regla nueva, no se toca.
- Detectado fuera de alcance (no es de este ticket): `scripts/export_agrobot.py:137-138` exporta HANK-ADR-033 al repo publicado y no incluye HANK-ADR-044. Main debería capturarlo al backlog al cierre del ciclo.
