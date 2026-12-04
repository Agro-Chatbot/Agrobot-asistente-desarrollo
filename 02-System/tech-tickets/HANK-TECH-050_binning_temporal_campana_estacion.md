---
domain: tech
type: tech-ticket
---

# HANK-TECH-050 — Binning temporal: campaña, año y estación

## Objetivo

Agregar columnas derivadas `Anio` y `Estacion` al DataFrame en el momento de carga, para que
las tools de graficado existentes puedan agrupar datos por período temporal sin ningún cambio
en sus interfaces.

## Contexto

Descubierto durante HANK-TECH-049. Las tools de `src/chatbot/charts.py` agrupan por el valor exacto
de `Fecha` (diario) y no tienen noción de "campaña" ni de estación. Esto bloquea las preguntas
B (comparación entre campañas, preguntas 6–9) y F (estacionalidad, pregunta 19) de
`docs/preguntas_ejemplo.md`.

**Decisiones resueltas:**
- HANK-ADR-006: "campaña" = año calendario (ene–dic). Columna `Anio` (`int`, ej: 2023).
  Alias en el system prompt: "campaña 2023" = año 2023.
- HANK-ADR-007: estaciones meteorológicas hemisferio sur: Verano (dic/ene/feb), Otoño (mar/abr/may),
  Invierno (jun/jul/ago), Primavera (sep/oct/nov). Columna `Estacion` (`str`, 4 valores fijos).
- HANK-ADR-008: las columnas derivadas se pre-computan en `data.py` (no se modifica `charts.py`);
  Claude las usa como `x`/`category` en las tools existentes igual que cualquier columna
  categórica.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- Ninguna técnica dura. HANK-TECH-051 (filtros) se beneficia de estas columnas pero no las requiere
  para implementarse; sin embargo, el orden de olas recomendado es HANK-TECH-050 primero (ver plan).

## Tareas

- [ ] En `src/chatbot/data.py`, crear la función `enrich_temporal(df: pd.DataFrame) -> pd.DataFrame`
  que agrega dos columnas al DataFrame:
  - `Anio`: `df['Fecha'].dt.year` (requiere que `Fecha` sea `datetime64`; convertir si es `object`).
  - `Estacion`: mapeo del mes a string según la tabla de HANK-ADR-007:
    `{12: "Verano", 1: "Verano", 2: "Verano", 3: "Otoño", 4: "Otoño", 5: "Otoño",`
    ` 6: "Invierno", 7: "Invierno", 8: "Invierno", 9: "Primavera", 10: "Primavera", 11: "Primavera"}`.
- [ ] Invocar `enrich_temporal` en `load_csv` o en el punto de entrada de `app.py` donde se
  carga el DataFrame (el que resulte más claro; `load_csv` es preferible para consistencia).
- [ ] Verificar que `schema_summary` refleje las nuevas columnas como categóricas con sus valores
  frecuentes (debería funcionar sin cambios; confirmar con un print o test).
- [ ] Actualizar el system prompt en `agent.py` con una nota: "La columna `Anio` es el año
  calendario (ene–dic); úsala como 'campaña'. La columna `Estacion` tiene 4 valores:
  Verano, Otoño, Invierno, Primavera (hemisferio sur)."
- [ ] Agregar tests unitarios en `tests/` para `enrich_temporal`: verificar que los meses 12/1/2
  dan "Verano", 3–5 dan "Otoño", etc.; verificar que `Anio` coincide con el año de la fecha.
- [ ] Verificar manualmente con el agente que responde correctamente a "tasa promedio por campaña"
  y "tasa promedio por estación" usando las tools `bar_chart` y `line_chart`.

## Criterios de aceptación

- `load_csv("data/tapalqueii.csv")` devuelve un DataFrame con columnas `Anio` (int, valores
  2019–2026) y `Estacion` (str, valores exactamente: "Verano", "Otoño", "Invierno", "Primavera").
- `schema_summary(df)` incluye `Anio` y `Estacion` como columnas categóricas con sus valores
  frecuentes listados.
- El agente responde a "¿cómo se comparan las tasas de crecimiento entre campañas?" con un
  `bar_chart` usando `x="Anio"` y a "¿cómo varía la tasa según la estación?" con `x="Estacion"`.
- Los tests de `enrich_temporal` pasan (`pytest tests/`).
- Preguntas B (6–9) y F (19) de `docs/preguntas_ejemplo.md` son respondibles con gráfico.

## Validación esperada

```bash
python3 -c "
from src.chatbot.data import load_csv
df = load_csv('data/tapalqueii.csv')
print(df[['Fecha','Anio','Estacion']].head(10))
print('Valores Estacion:', df['Estacion'].unique())
print('Valores Anio:', sorted(df['Anio'].unique()))
"
pytest tests/ -v -k "temporal or estacion or anio"
```

## Fuera de alcance

- Filtros por rango de fecha o por valor de categoría (HANK-TECH-051).
- Cálculo de soporte animal / demanda (HANK-TECH-052).
- Ciclo productivo jul–jun (descartado en HANK-ADR-006 para MVP).
- Granularidad mensual o semanal (no requerida por las preguntas actuales).

## Tickets relacionados

- Descubierto en: HANK-TECH-049.
- Decisiones: HANK-ADR-006, HANK-ADR-007, HANK-ADR-008.
- Relacionado: HANK-TECH-051 (se beneficia de `Anio`/`Estacion` como filtros), HANK-TECH-052.
