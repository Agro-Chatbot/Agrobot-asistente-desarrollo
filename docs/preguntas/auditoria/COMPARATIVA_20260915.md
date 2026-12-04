# Comparativa de auditoría — línea de base `20260914-185756` vs. corrida de verificación (HANK-TECH-164)

> Preparado por HANK-TECH-163 (sin invocar la API), antes de medir. Fija la línea de base leída de
> `auditoria.json`, la tabla comparativa a completar por HANK-TECH-164 y las hipótesis falsables
> registradas de antemano — para que la comparación no se redacte a posteriori con el resultado ya
> conocido.

## Línea de base (`20260914-185756`), leída de `auditoria.json`

Fuente: `docs/preguntas/auditoria/auditoria.json`, 68 auditorías con boleta de la corrida
`20260914-185756` (HANK-TECH-132). Los conteos de esta sección se derivan directamente del JSON (campo
`boleta.veredicto`, `boleta.coincide_tool_esperada`, `boleta.faltantes[].clave`), no se transcriben
a mano.

### Distribución de veredictos

| veredicto | n |
|---|---|
| aprueba | 1 |
| aprueba_con_reservas | 31 |
| rechaza | 35 |
| error | 1 |
| **total** | **68** |

### `tool_esperada` vs. tool usada

| coincide_tool_esperada | n |
|---|---|
| esperada (`true`) | 17 |
| ≠ esperada (`false`) | 30 |
| n/a (`tool_esperada` no definida, valor `None`/`"ninguna"`) | 21 |

### Top-10 claves de `FALTANTES.md` (agregado por `clave`, sumando `tipo` cuando la misma clave
aparece bajo más de uno — p. ej. `fecha-referencia-dataset` y `columna-lluvia` aparecen tanto en
`prompt`/`dato` como en `conocimiento_dominio`)

| # | clave | n | tipo(s) | ticket(s) asociados |
|---|---|---|---|---|
| 1 | `fecha-referencia-dataset` | 24 | prompt (21) + conocimiento_dominio (3) | HANK-TECH-148 |
| 2 | `columna-lluvia` | 19 | dato (18) + conocimiento_dominio (1) | HANK-TECH-120 |
| 3 | `filtro-compuesto-campo-lote` | 16 | tool | HANK-TECH-118 |
| 4 | `multiples-tool-calls` | 11 | tool | HANK-TECH-122 |
| 5 | `ranking-top-n` | 10 | tool | HANK-TECH-119 |
| 6 | `aclarar-filtro-no-aplicado` | 8 | prompt | HANK-TECH-149 |
| 6 | `mes-calendario-multianio` | 8 | dato (5) + tool (3) | HANK-TECH-120 |
| 8 | `soporte-animal-por-campo` | 5 | tool | HANK-TECH-121 |
| 9 | `definicion-anio-seco` | 3 | conocimiento_dominio | HANK-TECH-154 |
| 10 | `bucketing-pasturas-implantadas` | 2 | tool | HANK-TECH-123 |

Nota: la posición 10 está empatada en `n=2` con varias claves más (`columna-temperatura`,
`declarar-filtro-no-aplicado`, `filtro-multivalor-categoria`, `lote-ambiguo-entre-campos`,
`no-prometer-capacidad-inexistente`, `salvedad-capacidad-maxima`, `soporte-animal-por-recurso`);
se listó la primera en orden alfabético. `FALTANTES.md` agrega por `(tipo, clave)` — el desglose
por tipo de cada fila anterior está en ese archivo.

`n_faltantes_total` (suma de todas las filas de `faltantes[]` sobre las 68 auditorías): **205**.
`FALTANTES.md` (agregado por `(tipo, clave)`, no por `clave` sola) tiene 106 filas.

## Tabla comparativa (vacía — la completa HANK-TECH-164 tras `--reporte`)

| Métrica | Línea de base (`20260914-185756`) | Corrida nueva (`<STAMP>`) | Delta |
|---|---|---|---|
| Total auditorías con boleta | 68 | | |
| `aprueba` | 1 | | |
| `aprueba_con_reservas` | 31 | | |
| `rechaza` | 35 | | |
| `error` | 1 | | |
| Tool = esperada | 17 | | |
| Tool ≠ esperada | 30 | | |
| Tool n/a (sin `tool_esperada`) | 21 | | |
| `fecha-referencia-dataset` (n) | 24 | | |
| `columna-lluvia` (n) | 19 | | |
| `filtro-compuesto-campo-lote` (n) | 16 | | |
| `multiples-tool-calls` (n) | 11 | | |
| `ranking-top-n` (n) | 10 | | |
| `no_tool` fuera de clima/placeholders (contra-hipótesis) | 0 (no existía el estado `no_tool`) | | |

## Hipótesis falsables (registradas antes de medir)

Cada hipótesis fija el `n` de línea de base y el umbral objetivo. HANK-TECH-164 marca cada una como
**cumplida**, **no cumplida** o **se transformó**, con el número que la respalda.

1. **`fecha-referencia-dataset`** (HANK-TECH-148): línea de base **24** → objetivo **≤ 5**.
2. **`filtro-compuesto-campo-lote`** (HANK-TECH-118): línea de base **16** → objetivo **0**.
3. **`ranking-top-n`** (HANK-TECH-119): línea de base **10** → objetivo **0**.
4. **`multiples-tool-calls`** (HANK-TECH-122): línea de base **11** → objetivo **≤ 3**.
5. **`columna-lluvia`** (HANK-TECH-120, HANK-ADR-033): línea de base **19** → **se transforma**, no se
   "resuelve" a `aprueba`. Las preguntas que dependen de un dato climático inexistente deben pasar
   a `status: no_tool` con la ausencia declarada explícitamente en la explicación (HANK-ADR-033), no a
   un veredicto `aprueba`/`aprueba_con_reservas` que ignore la limitación. El criterio de éxito no
   es "la clave desaparece de `FALTANTES.md`" sino "las preguntas de esa clave migran a
   `no_tool` con la declaración de ausencia, en vez de seguir generando un gráfico con una
   atribución causal no sostenida por los datos".
6. **`tool ≠ esperada`**: línea de base **30** → objetivo **≤ 20**.
   **`rechaza`**: línea de base **35** → objetivo **≤ 20**.
7. **Contra-hipótesis explícita** (`tool_choice=auto`, HANK-ADR-037): `tool_choice=auto` puede hacer
   caer `tool = esperada` en preguntas que sí eran graficables, porque el modelo ahora puede
   optar por no llamar a ninguna tool. Umbral de alarma: **si aparece `status: no_tool` en alguna
   pregunta que no es de clima (`columna-lluvia`/`columna-temperatura`) ni de placeholders sin
   resolver (`placeholder-antes-de-tool-call`, `aclarar-placeholders-antes-tool`), es una
   regresión** — no una mejora — y debe abrirse un ticket nuevo (vía `backlog-manager`) en vez de
   contarse como progreso. No se revierte HANK-ADR-037 dentro de HANK-TECH-164; solo se documenta el
   hallazgo.

## Comando exacto para HANK-TECH-164 (Main, en primer plano, una etapa por turno)

```bash
# Etapa 1 — correr las 68 preguntas del golden set contra el chatbot actualizado (~20-35 min)
./run-auditoria.sh --correr --todas --corrida <STAMP>

# Etapa 2 — auditar la corrida con el agente auditor-respuestas (~25-40 min, ~USD 28)
./run-auditoria.sh --auditar --corrida <STAMP>

# Etapa 3 — sync + faltantes + render (segundos)
./run-auditoria.sh --reporte --corrida <STAMP>
```

`<STAMP>` es el timestamp de la corrida nueva (anotado en la etapa 1; formato
`YYYYMMDD-HHMMSS`, mismo criterio que `20260914-185756`). Las tres etapas son reanudables: si se
corta a mitad de camino, `--correr --pendientes --corrida <STAMP>` retoma sin reprocesar lo ya
escrito. No usar `--capturar` en esta corrida (ver HANK-TECH-164, fuera de alcance).

## Verificación del pipeline (HANK-TECH-163, sin API)

- `.venv/bin/pytest -q` → 267 passed.
- `python -m compileall src` → exit 0.
- `./run-auditoria.sh --dry-run --todo` → lista los 68 ids del golden set en la etapa 1
  (`grep -cE '^M[0-9]{3}' salida` = 68) y resuelve la corrida más reciente (`20260914-185756`)
  para las etapas 2/3 sin invocar `claude` ni la API.
- `.venv/bin/python scripts/run_modelo.py --dry-run --todas --corrida dryrun-verif` → 68
  fragmentos sintéticos (`ok=68 error=0`), luego borrados
  (`docs/preguntas/modelo/_fragmentos/dryrun-verif/` no queda en el árbol).
