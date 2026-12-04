---
domain: tech
type: tech-ticket
discovered_from: 20260915-V25_github_agrobot_hank
---

# HANK-TECH-176 — Overlay `export/AgroBot-Hank/`: README, `.gitignore`, LICENSE y dataset sintético

## Objetivo

Los archivos que existen solo en el repo publicado, listos para que `scripts/export_agrobot.py`
(HANK-TECH-175) los copie encima del export: un README escrito para un tercero que clona
`AgroBot-Hank`, un `.gitignore` propio, la licencia y un `data/sample.csv` sintético con el
esquema real del dataset forrajero.

## Contexto

HANK-ADR-039. El `README.md` del toolkit describe `charts.py` monolítico (hoy son los paquetes
`src/chatbot/prompt/` y `src/chatbot/charts/`) y termina con una sección del toolkit que no
aplica al repo publicado. El `data/sample.csv` versionado tiene un esquema genérico de ventas
(`fecha,categoria,region,unidades,ventas,margen`) y no sirve para correr el chatbot forrajero; el
dataset real (`data/tapalqueii.csv`) es confidencial y no se publica.
El generador del template (`../chatbot_template/scripts/make_sample_data.py`, HANK-ADR-031) produce el
esquema real `Fecha,CREA,Campo,Lote,Recurso,Kg MS ha/día,Superficie ha`, pero con valores de
`Recurso` fuera del vocabulario que el prompt de este chatbot da por real (ver "Precisiones de la
revisión"), así que el dataset se genera con un script propio de este repo.

- **Origen:** sesión `20260915-V25_github_agrobot_hank`, HANK-ADR-039.
- **Esfuerzo estimado:** M.
- **`writes`:** `scripts/make_agrobot_sample.py`, `export/AgroBot-Hank/README.md`,
  `export/AgroBot-Hank/.gitignore`, `export/AgroBot-Hank/LICENSE`,
  `export/AgroBot-Hank/data/sample.csv`, `CHANGELOG.md`.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

Ninguna (corre en paralelo con HANK-TECH-174 y HANK-TECH-175).

## Tareas

1. `export/AgroBot-Hank/README.md` — para el lector externo, en español:
   - Qué es AgroBot-Hank (chatbot de análisis forrajero/ganadero: consulta en lenguaje natural →
     gráfico + explicación; Claude elige una tool predefinida con parámetros validados, no
     ejecuta código generado) y el contexto académico (TP Integrador de IA Agéntica, Maestría en
     Explotación de Datos, UBA).
   - Setup: Python 3.11 (pyenv), venv, `pip install -r requirements.txt && pip install -e .`,
     `cp .env.example .env` y completar `ANTHROPIC_API_KEY` (aclarar que el uso de la API es pay
     per token).
   - Datos: el repo incluye `data/sample.csv` **sintético** con el esquema real; cómo apuntar
     `CSV_PATH` a un CSV propio con columnas equivalentes.
   - Uso: `streamlit run app.py`; 4-6 preguntas ejemplo tomadas de
     `docs/preguntas/00-preguntas_ejemplo.md`; `pytest` para los tests.
   - Estructura actual de `src/chatbot/` (`agent.py`, `data.py`, `llm.py`, `config.py`,
     `ui_theme.py`, paquete `prompt/` por secciones, paquete `charts/` con las tools
     `bar_chart`, `line_chart`, `scatter_plot`, `histogram`, `pie_chart`, `soporte_animal`).
   - Índice de `docs/`: arquitectura, API, flujo del producto, presentaciones, golden set,
     `decisiones/` (ADR de producto).
   - Nota de que el repo se genera por export desde el toolkit de desarrollo (sin detallar el
     toolkit) — una línea.
2. `export/AgroBot-Hank/.gitignore`: `.env`, `.env.*` con `!.env.example`, `.venv/`,
   `__pycache__/`, `*.pyc`, `output/`, `.DS_Store`, `data/*.csv` con `!data/sample.csv`,
   `data/*.xlsx`, `.streamlit/secrets.toml`.
3. `export/AgroBot-Hank/LICENSE`: MIT, mismo texto que `../chatbot_template/LICENSE`, titular
   `Lisandro Reinoso`, año 2026.
4. `scripts/make_agrobot_sample.py` (stdlib + `numpy`/`pandas`, ya en el `.venv`): generador
   determinista adaptado de `../chatbot_template/scripts/make_sample_data.py` (copiar la lógica;
   no importar del template — el toolkit no debe depender de esa carpeta). Especificación:
   - CLI `--out <csv> --seed 42` (default 42); misma semilla → mismo archivo byte a byte.
   - Columnas exactas `Fecha,CREA,Campo,Lote,Recurso,Kg MS ha/día,Superficie ha`, `Fecha` en
     `YYYY-MM-DD`, frecuencia mensual **2021-01-01 → 2024-06-01** (última campaña parcial, así
     el esquema muestra la línea "Cobertura: 2024 parcial").
   - `CREA` = un valor ficticio (p.ej. `CREA Sintético`); 3 `Campo` ficticios; 4 lotes por campo
     con **nombres únicos en todo el dataset** (p.ej. `EP-1`, `LA-3`): `soporte_animal` agrupa por
     `Lote` sin mirar `Campo`, y nombres repetidos entre campos fusionarían lotes distintos.
   - `Recurso` tomado **solo** del vocabulario literal de `src/chatbot/prompt/recursos.py`,
     cubriendo cada bucket: `Campo natural`, `Pastura consociada`, `Pastura de festuca`,
     `Pastura base alfalfa`, `Verdeo de invierno`, `Verdeo de avena`, `Promocion de raigras`
     (tasas base distintas por recurso, estacionalidad con pico en primavera austral, ruido
     lognormal, ~2 % de `NaN` en `Kg MS ha/día`, valores en 0–80).
   - Sin `Superficie ha` nula; una superficie fija por lote.
   Generar `export/AgroBot-Hank/data/sample.csv` con
   `.venv/bin/python scripts/make_agrobot_sample.py --out export/AgroBot-Hank/data/sample.csv`
   y verificar con el código de este repo (snippet en `.venv`): `chatbot.data.load_csv` carga y
   `schema_summary` lista los 7 valores de `Recurso` y la cobertura parcial de 2024;
   `bar_chart(df, x="Recurso", y="Kg MS ha/día", agg="mean")`, `line_chart(df, x="Mes",
   y="Kg MS ha/día", agg="mean", group_by="Recurso")` y `soporte_animal(df, group_by="Campo")`
   devuelven figura sin `ChartError`; `set(df["Recurso"])` ⊆ valores citados en `recursos.py`.
   Documentar en el README que es sintético (semilla 42) y cómo regenerarlo.
5. Entrada en `CHANGELOG.md`.

## Criterios de aceptación

- Los cuatro archivos existen bajo `export/AgroBot-Hank/`; `git check-ignore
  export/AgroBot-Hank/data/sample.csv` no lo ignora (el patrón `data/*.csv` del toolkit es
  relativo a la raíz).
- `grep -c "toolkit\|run-ticket\|02-System\|\.claude" export/AgroBot-Hank/README.md` ≤ 1 (solo
  la nota de una línea).
- `grep -c "charts.py" export/AgroBot-Hank/README.md` = 0; `grep -c "prompt/" ...` ≥ 1.
- `.venv/bin/python scripts/make_agrobot_sample.py --out /tmp/x.csv && cmp /tmp/x.csv
  export/AgroBot-Hank/data/sample.csv` sin diferencias (determinismo).
- Snippet de verificación del dataset (tarea 4) corrido en `.venv` sin excepciones; el comando de
  generación queda en el README (sección Datos).
- `python3 -c "import re,pandas as pd; v=set(pd.read_csv('export/AgroBot-Hank/data/sample.csv')['Recurso']); t=open('src/chatbot/prompt/recursos.py').read(); assert all(x in t for x in v), v"`
  sin error.

## Fuera de alcance

- Cambiar el `README.md` o el `data/sample.csv` del toolkit.
- Escribir o correr el script de export (HANK-TECH-175) o publicar (HANK-TECH-177).
- Ajustar `src/chatbot/prompt/recursos.py` u otro código de producto.
- Modificar `../chatbot_template/` (su generador sigue siendo el del template).

## Reglas comunes

- Agregar la entrada de este ticket en `CHANGELOG.md` bajo `## [Sin publicar]` en una línea con el
  id del ticket, insertando con `Edit` (otros tickets escriben el archivo en paralelo).
- No modificar archivos fuera de la lista `writes` registrada en `02-System/tickets.json`.
- No invocar `claude`, `gh` ni la API de Anthropic.

## Tickets relacionados

- Relacionado: HANK-ADR-039, HANK-ADR-031 (dataset sintético), HANK-TECH-174, HANK-TECH-175.
- Bloquea: HANK-TECH-177.

## Precisiones de la revisión

Revisión del 2026-09-15 (fork headless de la sesión `20260915-V25_github_agrobot_hank`):

- **Verificado contra el repo:** `src/chatbot/` contiene `agent.py`, `config.py`, `data.py`,
  `llm.py`, `ui_theme.py` y los paquetes `prompt/` (10 secciones) y `charts/` (tools
  `bar_chart`, `line_chart`, `scatter_plot`, `histogram`, `pie_chart`, `soporte_animal`, dict
  `TOOLS`); `.streamlit/config.toml` existe; `data.py` expone `load_csv` y `enrich_temporal`
  (agrega `Anio`, `Estacion`, `Mes`); `../chatbot_template/LICENSE` es MIT "Copyright (c) 2026
  Lisandro Reinoso"; `git check-ignore export/AgroBot-Hank/data/sample.csv` no lo ignora (el
  patrón `data/*.csv` es relativo a la raíz); el `.venv` tiene Python 3.11.13, numpy 2.4.6,
  pandas 3.0.5.
- **Smoke test real** del generador del template contra este código: `load_csv` +
  `bar_chart` + `soporte_animal` + `schema_summary` funcionan con el esquema (288 filas). Pero
  sus valores de `Recurso` son `Campo natural`, `Pastura implantada`, `Verdeo de invierno`, y
  **`Pastura implantada` no existe en el vocabulario literal de `prompt/recursos.py`** (el bucket
  "pasturas implantadas" se traduce a `Pastura consociada`, `Pastura de festuca`, `Pastura de
  agropiro`, `Pastura de agropiro y festuca`, `Pastura base alfalfa`). Con ese CSV, una pregunta
  por "pasturas implantadas" filtraría a cero filas. Además sus lotes se llaman `Lote 1..4` en
  ambos campos, y `soporte_animal` agrupa por `Lote` sin distinguir `Campo`.
- **Decisión:** el dataset se genera con un script propio, `scripts/make_agrobot_sample.py`
  (agregado a `writes`), con `Recurso` restringido al vocabulario real (cubriendo cada bucket) y
  lotes únicos. Motivos: (a) evitar la dependencia del toolkit en la carpeta hermana
  `chatbot_template` (que puede no existir en otra máquina); (b) el ticket prohíbe tocar el
  prompt, así que el CSV es el que se adapta; (c) determinismo verificable con `cmp`.
- **Verificado que el prompt no hardcodea nada más del dataset real:** el esquema (rango de
  fechas, cobertura, valores categóricos) se interpola dinámicamente desde `schema_summary`; la
  única lista literal es la de `recursos.py`. Rango 2021-01 → 2024-06 para ejercitar la
  "campaña parcial".
- Criterios ajustados: determinismo (`cmp`), vocabulario de `Recurso` ⊆ `recursos.py`, y el
  comando de generación documentado en el README en vez del CHANGELOG.
- `depends_on` sin cambios (ninguna); no depende de HANK-TECH-175 porque el overlay se escribe en
  `export/AgroBot-Hank/` con independencia del script de export.

