---
domain: tech
type: tech-ticket
---

# HANK-TECH-052 — Soporte animal y demanda como cálculo derivado

## Objetivo

Agregar una tool nueva `soporte_animal` que estima la capacidad de carga (EV soportados y
EV/ha) a partir de la tasa de crecimiento y la superficie del CSV, con ración configurable,
para responder preguntas de cuántos animales sostiene un lote/conjunto en un período.

## Contexto

Descubierto durante HANK-TECH-049. El CSV contiene `Kg MS ha/día` (tasa de crecimiento de materia
seca) y `Superficie ha` pero no tiene stock animal. El soporte animal se puede estimar como
capacidad potencial máxima a partir de la producción de MS.

**Decisiones resueltas:**

- HANK-ADR-010: modelo de cálculo estándar INTA/CREA:
  ```
  MS disponible (kg/día) = media(Kg MS ha/día) × Superficie ha total del subconjunto
  EV soportados          = MS disponible ÷ racion_kg_dia
  EV/ha                  = EV soportados ÷ Superficie ha total
  ```
  Para demanda inversa:
  ```
  Superficie necesaria (ha) = N_animales × racion_kg_dia ÷ media(Kg MS ha/día)
  ```
  Ración default: **8.0 kg MS/día por EV** (vaca de 400 kg a mantenimiento, 2% PV/día).
  Parámetro opcional `racion_kg_dia` permite al usuario especificar otro valor.

- HANK-ADR-009: los filtros por `filter_col`/`filter_val` y `date_from`/`date_to` se implementan
  en HANK-TECH-051 (dependencia de este ticket) y se reusan aquí para acotar por lote/campo/recurso
  y período.

- Unidad de salida: EV soportados (cabezas equivalentes) y EV/ha (carga animal).
  El system prompt debe aclarar que es una estimación de capacidad potencial máxima (no
  descuenta pérdidas por pisoteo ni calidad nutritiva).

Esta capacidad habilita las preguntas D (14–16) y E (17–18) de `docs/preguntas_ejemplo.md`.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- HANK-TECH-050 (columnas `Anio`/`Estacion` para filtrar por período temporal en el cálculo).
- HANK-TECH-051 (función `_apply_filters` y parámetros `filter_col`/`filter_val`/`date_from`/`date_to`
  que esta tool reutiliza para acotar el subconjunto de lotes).

## Tareas

- [ ] En `src/chatbot/charts.py`, agregar la función `soporte_animal`:
  ```python
  def soporte_animal(df, filter_col=None, filter_val=None,
                     date_from=None, date_to=None, racion_kg_dia=8.0):
  ```
  1. Aplicar `_apply_filters` (ya implementada en HANK-TECH-051).
  2. Validar que `Kg MS ha/día` y `Superficie ha` existen y son numéricas (`ChartError`
     si faltan o son no numéricas).
  3. Calcular por lote (agrupar por `Lote`):
     - `tasa_media = mean(Kg MS ha/día)` (ignorar NaN con `skipna=True`).
     - `superficie = max(Superficie ha)` (la superficie del lote es constante; usar max
       para obtener el valor representativo ante posibles variaciones menores).
     - `ms_disponible_kg_dia = tasa_media × superficie`.
     - `ev_soportados = ms_disponible_kg_dia ÷ racion_kg_dia`.
     - `ev_por_ha = ev_soportados ÷ superficie`.
  4. Si el subconjunto resultante está vacío: `ChartError` con mensaje legible.
  5. Generar un `bar_chart` de `ev_soportados` por `Lote` (eje Y: "EV soportados",
     eje X: "Lote").
  6. Devolver `(fig, resumen_texto)` donde el resumen incluye totales: EV total del
     conjunto, EV/ha promedio ponderado, y la ración usada.

- [ ] Para la demanda inversa (preguntas E-18: "¿qué superficie necesito para N animales?"),
  el agente puede responderla con texto si Claude recibe los datos del resumen y hace el
  cálculo aritmético simple; no requiere una tool separada para MVP.

- [ ] Registrar la tool en el dict `TOOLS` de `charts.py` con su schema JSON:
  ```json
  {
    "name": "soporte_animal",
    "description": "Estima la capacidad de carga (EV soportados y EV/ha) para un subconjunto
      de lotes en un período, usando tasa de crecimiento de MS y superficie del CSV.
      Ración default: 8 kg MS/día por EV (vaca 400 kg). Resultado: estimación de capacidad
      potencial máxima (no descuenta pérdidas por pisoteo ni calidad nutritiva).",
    "input_schema": {
      "type": "object",
      "properties": {
        "filter_col":    {"type": "string", "description": "Columna para filtrar (ej. Campo, Recurso)."},
        "filter_val":    {"type": "string", "description": "Valor exacto de filter_col."},
        "date_from":     {"type": "string", "description": "Fecha inicio ISO 8601 (ej. 2023-01-01)."},
        "date_to":       {"type": "string", "description": "Fecha fin ISO 8601 (ej. 2023-12-31)."},
        "racion_kg_dia": {"type": "number", "description": "Consumo diario por EV en kg MS/día (default 8.0)."}
      },
      "required": []
    }
  }
  ```

- [ ] Actualizar el system prompt en `agent.py` con:
  - Descripción de la tool y cuándo usarla.
  - Aclaración de que el resultado es capacidad potencial máxima.
  - Valor default de ración (8 kg MS/día por EV) y referencia a INTA/CREA.

- [ ] Actualizar `schema_summary` si es necesario para reflejar las métricas derivadas (EV).
  Si `schema_summary` solo lista columnas del DataFrame, agregar una nota en el system prompt
  sobre las métricas que la tool puede calcular (no requiere columnas adicionales en el DF).

- [ ] Agregar tests unitarios para `soporte_animal`:
  - DataFrame con 2 lotes conocidos → verificar EV soportados y EV/ha calculados manualmente.
  - DataFrame vacío tras filtro → `ChartError`.
  - Columna `Kg MS ha/día` ausente → `ChartError`.
  - Ración customizada (ej. 10 kg) → EV correctos.

- [ ] Verificar manualmente con el agente al menos las preguntas D-14 ("¿cuántos animales puede
  soportar el lote X en este período?") y D-16 ("¿cuál es la carga animal soportable por campo?").

## Criterios de aceptación

- `soporte_animal(df, filter_col="Campo", filter_val="<campo_existente>")` devuelve un gráfico
  de barras de EV soportados por Lote y un resumen con EV total, EV/ha promedio y ración usada.
- La ración default de 8.0 kg MS/día se aplica cuando `racion_kg_dia` no se especifica.
- Un `racion_kg_dia` customizado produce EV inversamente proporcional.
- DataFrame vacío tras filtro → `ChartError` con mensaje legible.
- Los tests de `soporte_animal` pasan (`pytest tests/`).
- El agente responde a "¿cuántos animales puede soportar el lote X?" con un gráfico y
  menciona explícitamente que es una estimación de capacidad potencial máxima.
- Las preguntas D (14–16) y E (17–18) de `docs/preguntas_ejemplo.md` son respondibles.

## Validación esperada

```bash
pytest tests/ -v -k "soporte_animal"

# Prueba de integración manual:
# Ejecutar streamlit run app.py y preguntar:
# "¿Cuántos animales puede soportar el campo Fulano en 2023?"
# "¿Cuál es la carga animal promedio por lote del recurso campo natural?"
```

## Fuera de alcance

- Múltiples categorías de animales (ternero, vaca lechera, etc.) — no requerido para MVP.
- Descuento de pérdidas por pisoteo o calidad nutritiva — la estimación es capacidad máxima.
- Integración con stock animal externo o tabla de rodeo — fuera del alcance del dataset actual.
- Binning temporal (HANK-TECH-050) y filtros (HANK-TECH-051): son dependencias, no parte de este ticket.

## Tickets relacionados

- Descubierto en: HANK-TECH-049.
- Decisiones: HANK-ADR-010, HANK-ADR-009.
- Dependencias: HANK-TECH-050, HANK-TECH-051.
