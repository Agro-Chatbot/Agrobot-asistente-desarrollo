---
domain: tech
type: tech-ticket
---

# HANK-TECH-065 — Perfilador determinista de datasets (`eda_profile.py`)

## Objetivo

Implementar `~/.claude/scripts/eda_profile.py`: un perfilador que toma cualquier CSV/XLSX/Parquet
y produce un JSON de métricas más un set de figuras PNG. No interpreta ni narra — solo mide.

## Contexto

Primer eslabón de la capacidad de EDA (HANK-ADR-014). El toolkit ya usa este patrón: un script
determinista produce los números (`system_map.py`, `sanity_report.py`, `projects_status.py`) y el
modelo los lee y los interpreta. El perfilador es la
mitad reproducible del EDA: mismo dataset, mismo JSON, siempre.

Vive a nivel usuario (`~/.claude/scripts/`) porque la skill `/eda` es genérica y se usa desde
cualquier proyecto del toolkit, no solo desde el chatbot.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

Ninguna.

## Tareas

- [ ] Crear `~/.claude/scripts/eda_profile.py` con CLI:
      `python3 eda_profile.py <ruta-dataset> [--out DIR] [--top-n N] [--no-figures]`.
      `--out` por defecto: `docs/eda/` relativo al directorio actual.
- [ ] Carga: CSV (`read_csv`), XLSX (`read_excel`, `openpyxl`) y Parquet (`read_parquet`) según
      extensión. Error legible en español si el formato no está soportado o el archivo no existe.
- [ ] Detección tentativa de columnas de fecha: intentar `to_datetime` sobre columnas `object`;
      si falla, dejarla como categórica. No romper nunca por esto.
- [ ] Secciones del JSON de salida:
  - `meta`: ruta, formato, tamaño en disco, `generated_at`, versión del script.
  - `schema`: filas, columnas, dtypes, memoria, 5 filas de muestra.
  - `missing`: nulos y % por columna; filas completamente vacías.
  - `duplicados`: duplicados exactos (cantidad y %); duplicados por cada clave candidata.
  - `claves_candidatas`: combinaciones de hasta 3 columnas que identifican unívocamente la fila
    (cortar la búsqueda si el producto de cardinalidades la hace inviable).
  - `numericas`: `describe` + p1/p5/p95/p99, skew, ceros, negativos, outliers por IQR y por MAD
    (z robusto); el mismo bloque desagregado por cada categórica de baja cardinalidad (≤ 30).
  - `categoricas`: cardinalidad, top-N con frecuencia y %, columnas constantes o cuasi-constantes
    (> 99% un solo valor), y jerarquía detectada (pares A→B donde cada valor de A mapea a un solo
    valor de B).
  - `temporal`: rango de fechas, cadencia entre observaciones consecutivas por grupo (mediana,
    p90, máximo), gaps, cobertura por año y por mes, grupos con series más cortas que un umbral.
  - `correlaciones`: Pearson y Spearman entre numéricas, solo si hay ≥ 2. Spearman vía
    `DataFrame.corr(method="spearman")` de pandas — **no usar scipy**, no está instalado.
- [ ] Figuras en `<out>/figuras/` (matplotlib, backend `Agg`, sin estilos exóticos):
      histograma + boxplot por numérica, boxplot de la numérica principal segmentado por la
      categórica de menor cardinalidad, serie temporal agregada, heatmap de cobertura temporal,
      barra de nulos por columna. Omitir la figura —sin fallar— cuando no hay datos para dibujarla.
- [ ] Salida por stdout: un resumen de una decena de líneas (filas, columnas, rango temporal,
      % de nulos, cantidad de figuras) y la ruta del JSON.
- [ ] Robustez: dataset de 10 filas y dataset de 176k filas; columna toda nula; columna constante;
      dataset sin ninguna columna de fecha; dataset sin ninguna columna numérica. Ninguno de esos
      casos puede lanzar excepción ni dividir por cero.

## Criterios de aceptación

- `python3 ~/.claude/scripts/eda_profile.py data/sample.csv --out /tmp/eda_smoke` corre sin error y
  genera JSON + figuras.
- `python3 ~/.claude/scripts/eda_profile.py data/tapalqueii.csv --out /tmp/eda_full` corre en
  menos de 60 segundos sobre las 176.121 filas.
- El JSON contiene las nueve secciones listadas, todas pobladas para el dataset real.
- Dos corridas seguidas sobre el mismo archivo producen JSONs idénticos salvo `meta.generated_at`.
- Un CSV sintético de borde (columna toda nula + columna constante + sin fecha + sin numéricas)
  se perfila sin excepción.

## Validación esperada

```bash
python3 ~/.claude/scripts/eda_profile.py data/sample.csv --out /tmp/eda_a
python3 ~/.claude/scripts/eda_profile.py data/sample.csv --out /tmp/eda_b
diff <(jq 'del(.meta.generated_at)' /tmp/eda_a/*.json) <(jq 'del(.meta.generated_at)' /tmp/eda_b/*.json)

time python3 ~/.claude/scripts/eda_profile.py data/tapalqueii.csv --out /tmp/eda_full
ls /tmp/eda_full/figuras/
```

## Fuera de alcance

- Redactar el informe en Markdown (HANK-TECH-066: eso lo hace el modelo leyendo este JSON).
- Interpretar los números o sacar conclusiones de dominio.
- Tests con `pytest`: el script es user-level y vive fuera del repo, no entra en la suite del
  proyecto. La validación son las corridas de arriba más el CSV sintético de borde.
- Tocar `src/chatbot/**` o `app.py`.

## Tickets relacionados

- Bloquea: HANK-TECH-066, HANK-TECH-068.
- Decisiones: HANK-ADR-014.
