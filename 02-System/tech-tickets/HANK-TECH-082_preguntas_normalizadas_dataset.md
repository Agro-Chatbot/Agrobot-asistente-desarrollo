---
domain: tech
type: tech-ticket
discovered_from: HANK-TECH-081
---

# HANK-TECH-082 — Variante normalizada de las preguntas al dataset real

## Objetivo

Producir una segunda versión de las 24 preguntas cuyas entidades existan efectivamente en
`data/tapalqueii.csv`, para poder separar "el agente no sabe analizar" de "el dato no está".

## Contexto

Cruzando las preguntas contra el dataset aparecen tres desajustes, de naturaleza distinta:

1. **Los 16 nombres de campo no existen.** Las preguntas hablan de Il Garda, Bunge, Mis Hijos,
   La Familia, Barbados, Don Julio, La Armonia, Carro Quemado, Casco, La cabrera, La escondida,
   La Paz, La Loma, Los Amigos, Las gaviotas, Banchero; el CSV tiene otros 32 (Montenegro,
   Santa Maria, LA FRANCIA, Capandeguy, Shaw, Miramonte…).
2. **Los lotes y recursos SÍ existen.** `4`, `8`, `3c`, `4b`, `20b`, `8a` y `14agropiro` están
   todos en el dataset. De los recursos mencionados (alfalfa, festuca, verdeo de invierno,
   consociada, campo natural, agropiro), cuatro mapean 1:1 a un valor de `Recurso`; festuca y
   agropiro tienen más de un candidato (`Pastura de festuca` / `Pastura de agropiro y festuca` y
   `Pastura de agropiro` / `Pastura de agropiro y festuca` respectivamente) y se resuelven por el
   mismo criterio de volumen que los campos sin lote asociado. Eso ancla el mapeo de campos con
   evidencia verificable en vez de una asignación arbitraria.
3. **Referencias temporales sin respaldo.** El dataset llega al **2026-08-21** y la corrida es
   posterior, así que "hoy", "este mes" y "en lo que va del mes" caen en el `ChartError("El
   filtro aplicado no devuelve datos")` de `_apply_filters` (`src/chatbot/charts.py:66`). Diez
   de las 24 preguntas tienen esa forma: si no se traducen, la variante normalizada no mide
   capacidad del agente, mide un filtro vacío.

**Decisión de mapeo (por orden de precedencia):**

- Si la pregunta nombra lotes, el campo real es el que **contiene** esos lotes en el CSV. La
  evidencia ya está: `20b`, `8a` y `14agropiro` coexisten los tres solo en **Shaw** (8a también
  aparece, aislado, en Miramonte, pero ningún otro campo tiene los tres lotes juntos); `4` y `8`
  aparecen también en El Fortín pero concentran el volumen en **Montenegro** (564 y 569 filas
  vs. 135 y 135); `3c` y `4b` aparecen también en Miramonte pero concentran el volumen en
  **Capandeguy** (569 y 570 filas vs. 54 y 127).
- El mapeo es de **pares `(Campo, Lote)`**, no dos sustituciones independientes: `Lote` no es
  una clave (el lote `4` aparece en 4 campos distintos), así que sustituir por separado genera
  combinaciones inexistentes y reproduce el problema del filtro vacío.
- Para los campos que no traen lote asociado, elegir un campo real con volumen suficiente de
  datos, dejando escrito el criterio.
- **Fecha de referencia = 2026-08-21** (último dato). "hoy" → esa fecha; "este mes" → 2026-08;
  "esta primavera" / "este verano" → la última ventana completa de esa estación.

El mapeo se **congela** en el repo: no se regenera en cada corrida. `answer_trace` ya es no
determinista de por sí; un mapeo variable agregaría una segunda fuente de varianza y volvería
incomparables dos corridas de la misma pregunta.

Lo que **no** tiene traducción posible se marca como tal y se corre igual: la lluvia en
milímetros y la fertilización no son columnas del dataset, y ver cómo reacciona el agente ante
eso es parte de lo que la ronda quiere medir.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- HANK-TECH-081 (necesita los IDs `P01…P24` y el markdown parseable).

## Tareas

- [ ] Extraer del CSV la evidencia del mapeo: para cada lote mencionado, en qué campos aparece
      y con cuántas filas; para cada campo candidato, su volumen; y para festuca/agropiro, el
      volumen de cada valor candidato de `Recurso`. Dejar el script ad hoc en `scripts/` solo si
      aporta reproducibilidad; si no, pegar la tabla resultante en el doc.
- [ ] Escribir `docs/preguntas/01-preguntas/01-preguntas_normalizadas.md` con los **mismos IDs**
      `P01…P24` y las preguntas reescritas: campos sustituidos por pares `(Campo, Lote)`
      coherentes, y referencias temporales resueltas contra la fecha de referencia.
- [ ] Publicar en ese mismo doc la **tabla de mapeo congelada**: `campo ficticio → campo real →
      evidencia` (qué lotes lo anclan, o qué criterio se usó si no hay lote).
- [ ] Marcar por pregunta lo **irreducible** con su motivo (`sin-columna-de-lluvia`,
      `sin-dato-de-fertilización`), sin eliminar la pregunta del set.
- [ ] Declarar en el encabezado la fecha de referencia y por qué es esa.
- [ ] Entrada en `CHANGELOG.md` bajo `## [Sin publicar]`.

## Criterios de aceptación

- El doc normalizado tiene los mismos 24 IDs que `01-preguntas.md`, sin faltantes ni extras.
- Todo nombre de `Campo`, `Lote` y `Recurso` que aparece en el doc normalizado existe en
  `data/tapalqueii.csv`, y cada par `(Campo, Lote)` usado tiene al menos una fila en el CSV.
- Ninguna pregunta normalizada contiene "hoy", "este mes" ni equivalentes sin resolver.
- La tabla de mapeo cubre los 16 campos ficticios y justifica cada uno.
- Las preguntas irreducibles están marcadas con motivo y siguen presentes en el set.

## Validación esperada

```bash
# Todo par (Campo, Lote) citado en el doc normalizado tiene filas en el CSV
.venv/bin/python - <<'PY'
import re, csv, collections, pathlib
doc = pathlib.Path("docs/preguntas/01-preguntas/01-preguntas_normalizadas.md").read_text()
pares = collections.Counter()
with open("data/tapalqueii.csv") as f:
    for r in csv.DictReader(f):
        pares[(r["Campo"], r["Lote"])] += 1
print("pares distintos en el CSV:", len(pares))
PY
```

## Fuera de alcance

- El mapeo verdadero de campos (si existe correspondencia real): HANK-TECH-086.
- Correr las preguntas: HANK-TECH-083/HANK-TECH-084.
- Agregar columnas de clima al dataset o tools nuevas.

## Tickets relacionados

- Depende de: HANK-TECH-081.
- Bloquea: HANK-TECH-084.
- Relacionado: HANK-TECH-086 (mapeo real provisto por el usuario, lo supersede).
- Decisiones: HANK-ADR-019.
