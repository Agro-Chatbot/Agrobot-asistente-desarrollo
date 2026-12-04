---
name: generar-preguntas-modelo
description: A partir de una o más preguntas concretas que da el usuario, genera preguntas modelo (2-4 variantes por categoría) y las agrega al golden set de preguntas modelo (docs/preguntas/modelo/preguntas_modelo.json, HANK-ADR-024) vía `python3 scripts/preguntas_modelo.py agregar`, con dedup por hash — nunca editando el JSON a mano.
domain: skills
type: skill
---

# Skill: generar-preguntas-modelo

## Cuándo usarla

Usar esta skill cuando el usuario da una o más preguntas específicas y pide sumarlas al
golden set de preguntas modelo (ver HANK-ADR-024,
`02-System/decisions/HANK-ADR-024_formato_golden_set.md`).

Activadores explícitos:

- "agregá estas preguntas al golden set"
- "generá preguntas modelo a partir de…"

No usar esta skill para: correr preguntas contra el chatbot, curar `respuesta_esperada` a mano
sobre entradas ya existentes, ni tomar decisiones del agente auditor (`auditor-respuestas`) —
eso queda fuera de alcance (ver "Fuera de alcance" del ticket HANK-TECH-129).

## Pasos

### 1. Leer categorías existentes

```bash
python3 scripts/preguntas_modelo.py listar --categorias
```

Si el subcomando no existiera en una versión futura del script, obtener el catálogo
directamente del JSON:

```bash
python3 -c "
import json
data = json.load(open('docs/preguntas/modelo/preguntas_modelo.json'))
print('\n'.join(sorted({p['categoria'] for p in data['preguntas'] if p.get('categoria')})))
"
```

Elegir, para cada pregunta del usuario, la categoría existente que mejor corresponda. No
inventar una categoría nueva salvo que ninguna del catálogo aplique — en ese caso, avisar al
usuario antes de seguir.

### 2. Por cada pregunta del usuario, producir 2-4 variantes

Para cada pregunta que da el usuario, generar entre 2 y 4 entradas nuevas siguiendo las
"Reglas de variantes" de abajo (`literal`, `normalizada`, `simplificada` — no todas aplican
siempre; ver esa sección para cuándo omitir una).

Cada variante necesita:

- `categoria`: una del catálogo del paso 1.
- `pregunta`: el texto de la variante.
- `variante`: `"literal"` / `"normalizada"` / `"simplificada"` (nunca dejar el default
  `"generada"` del script salvo que ninguna de las tres aplique — explicar por qué en ese
  caso).
- `grupo`: un `G###` común a todas las variantes de la misma pregunta original (ver cómo
  calcular el siguiente libre más abajo). Todas las variantes de una misma pregunta del
  usuario comparten el mismo `grupo`.
- `tool_esperada`: hipótesis de qué tool de `TOOLS` (`src/chatbot/charts.py`) debería resolver
  la variante — uno de `bar_chart`, `line_chart`, `scatter_plot`, `histogram`, `pie_chart`,
  `soporte_animal`. Si ninguna tool aplica (la pregunta pide un dato que no está en el CSV,
  o requiere una capacidad que el chatbot no tiene), usar `null` y anotar el motivo en
  `notas`.
- `respuesta_esperada` (borrador de rúbrica, no texto literal — mismo esquema que
  `default_respuesta_esperada()` en `scripts/preguntas_modelo.py`):
  `{"resumen": <una línea>, "debe_incluir": [...], "no_debe": [...], "salvedades": [...]}`.
- `estado_curacion`: `"propuesta"` (nunca `"curada"` — la curación final es una decisión
  humana, fuera de alcance de esta skill).

**Siguiente `G###` libre:**

```bash
python3 scripts/preguntas_modelo.py listar --variante generada | cut -f2 | sort | tail -1
```

Tomar el `G###` de la columna `grupo/variante` de esa línea (formato `G001/generada`) y
sumarle 1. Si no hay ninguna entrada `generada` todavía, empezar en `G001`. Si varias
preguntas del usuario se procesan en la misma corrida, asignar `G001`, `G002`, … en orden y
no repetir un número entre preguntas distintas.

### 3. Mostrar el JSON al usuario y pedir confirmación

Antes de escribir nada, mostrar el bloque `{"preguntas": [...]}` completo que se va a pasar a
`agregar`, agrupado visualmente por pregunta original (mismo `grupo`), y pedir confirmación
explícita. No seguir al paso 4 sin ese visto bueno.

### 4. Agregar al golden set

```bash
python3 scripts/preguntas_modelo.py agregar <<'JSON'
{"preguntas": [ ... ]}
JSON
```

El script hace el dedup por `hash_texto` (texto normalizado: NFKD, sin diacríticos,
minúsculas, sin puntuación) — si una variante ya existe con el mismo texto, se reporta como
duplicada y no se duplica el `id`. Ver `python3 scripts/preguntas_modelo.py agregar --help`
antes de correrlo si hay dudas sobre el formato exacto del payload.

### 5. Regenerar el Markdown

```bash
python3 scripts/preguntas_modelo.py render
```

### 6. Reportar y sugerir el siguiente paso

Reportar al usuario, en una línea, `N nuevas, K duplicadas` (tal como lo imprime `agregar`,
incluyendo los `id` de las duplicadas si las hay) y sugerir correr la auditoría sobre los
`id` nuevos:

```bash
./run-auditoria.sh --todo --pregunta <ids>
```

(Ese script es responsabilidad de otro ticket del workflow de auditoría; si todavía no existe
en el repo, mencionar el comando igual como el paso siguiente recomendado una vez que exista.)

## Reglas de variantes (dominio — reemplazar por proyecto)

Basadas en HANK-ADR-019 (`02-System/decisions/HANK-ADR-019_preguntas_dos_variantes.md`) y en
`docs/preguntas/01-preguntas/01-preguntas_normalizadas.md`.

- **`literal`** — el texto de la pregunta del usuario, tal cual, sin ninguna corrección. Sirve
  para medir qué hace el chatbot ante la pregunta exactamente como la formula un productor
  (incluye nombres de campo ficticios, fechas relativas ambiguas, unidades que no están en el
  dataset, etc., si el usuario las usó).
- **`normalizada`** — la misma pregunta, con:
  - campos/entidades ficticias reemplazadas por valores reales de `data/tapalqueii.csv`
    (columnas `CREA`, `Campo`, `Lote`, `Recurso`; ver el mapeo congelado en
    `01-preguntas_normalizadas.md` como referencia de método — anclar por lote/entidad
    presente en el dataset, no adivinar);
  - fechas relativas ("hoy", "este mes", "la primavera pasada") resueltas contra la **fecha de
    referencia del dataset: 2026-08-21** (último dato disponible), no contra la fecha real de
    ejecución.
  - Omitir esta variante solo si la pregunta original ya usa entidades y fechas reales — en
    ese caso, `literal` y `normalizada` coinciden y alcanza con generar una sola (marcarla
    `variante: "literal"`).
- **`simplificada`** — la pregunta reducida a una sola dimensión/tool, respondible con una
  única llamada a una tool de `TOOLS` (`src/chatbot/charts.py`). Útil cuando la pregunta
  original combina varias preguntas o dimensiones (ej. compara dos campos *y* pide la
  tendencia en el tiempo *y* pide una proyección): la variante simplificada aísla una sola de
  esas dimensiones. Omitir esta variante si la pregunta original ya es de una sola dimensión
  (en ese caso, 2 variantes — `literal`/`normalizada` — alcanzan).

Con estas reglas, el rango de 2 a 4 variantes por pregunta queda así: mínimo 2
(`literal` + `normalizada`, o `literal` + `simplificada` si no hace falta normalizar), máximo
4 si aplican las tres reglas y además `literal` ≠ `normalizada` en más de un aspecto (se puede
partir en dos variantes normalizadas parciales solo si el usuario lo pide explícitamente —
por default, una sola `normalizada`).

## Verificación (sin API, no toca el golden set real)

Para validar el flujo de agregado sin invocar la API de Anthropic ni tocar
`docs/preguntas/modelo/preguntas_modelo.json`, correr `agregar`/`render` contra una copia:

```bash
python3 scripts/preguntas_modelo.py agregar --registro /tmp/pm_test.json <<'JSON'
{"preguntas": [
  {"categoria": "A. Tasas de crecimiento", "variante": "literal",
   "pregunta": "¿Cuál fue la tasa de crecimiento del Lote 4 en enero de 2025?",
   "tool_esperada": "bar_chart",
   "respuesta_esperada": {"resumen": "Tasa promedio del Lote 4 en enero de 2025."}},
  {"categoria": "A. Tasas de crecimiento", "variante": "normalizada",
   "pregunta": "¿Cuál fue la tasa de crecimiento del Lote 4 en Montenegro en enero de 2025?",
   "tool_esperada": "bar_chart",
   "respuesta_esperada": {"resumen": "Tasa promedio del Lote 4 en Montenegro en enero de 2025."}}
]}
JSON
python3 scripts/preguntas_modelo.py render --registro /tmp/pm_test.json
```

Debe imprimir `agregar: 2 nuevas, 0 duplicadas`. Correr `agregar` una segunda vez con el mismo
payload debe imprimir `agregar: 0 nuevas, 2 duplicadas (...)`, confirmando el dedup.
