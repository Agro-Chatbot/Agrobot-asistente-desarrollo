---
domain: tech
type: tech-ticket
---

# HANK-TECH-198 — Ronda `03` en `preguntas_io.ROUNDS` + `03-preguntas.md` + título por ronda

## Objetivo

Dejar la ronda `03` (carpeta `docs/preguntas/03-preguntas/`) operable por los scripts del flujo con las mismas 40 preguntas literales de la ronda 02.

## Contexto

HANK-ADR-045. La ronda 03 re-corre P01..P40 de `docs/preguntas/02-preguntas/02-preguntas.md` (texto idéntico, para que `importar_fragmentos_ronda.py` resuelva cada P al mismo M por `hash_texto`) sobre los dos datasets (HANK-ADR-044). `scripts/preguntas_io.py:29` define `ROUNDS` ("01" con 2 variantes, "02" solo `literal`); `run_pregunta.py`, `build_respuestas.py`, `graficos_respuestas.py` e `importar_fragmentos_ronda.py` toman `choices=tuple(ROUNDS)`. `build_respuestas.py:170` tiene fijo "# Respuestas — tercera ronda de preguntas" en la rama no-01.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

Ninguna

## Tareas

- [ ] `preguntas_io.ROUNDS["03"]`: `dir=_PREGUNTAS_ROOT/"03-preguntas"`, `variants=("literal",)`, `sources={"literal": "03-preguntas.md"}`, `output="03-respuestas.md"`; agregar clave `titulo` a las tres rondas ("primera/segunda ronda" según el header actual de 01, "tercera ronda" para 02, "ronda 03 — re-corrida sobre tasas + precipitaciones" para 03).
- [ ] `build_respuestas.py`: el header de la rama no-01 usa `cfg["titulo"]` (salida de 01 y 02 byte-idéntica a la actual).
- [ ] `docs/preguntas/03-preguntas/03-preguntas.md`: copiar categorías y líneas `- **Pxx** — ...` de `02-preguntas.md` **sin alterar el texto**; reemplazar `### Procedencia` (re-corrida de ronda 02, fecha 2026-11-03, motivo: validar HANK-PLAN-002, modo simulado HANK-ADR-043, mismos M por hash) y omitir/actualizar la tabla de cobertura para nombrar los dos datasets. Frontmatter igual que `02-preguntas.md`.
- [ ] `tests/test_preguntas_io.py`: `ROUNDS["03"]` existe con solo `literal`; `parse` de `03-preguntas.md` devuelve 40 ids cuyos textos son iguales a los de `02-preguntas.md`.
- [ ] Verificar `.venv/bin/python scripts/run_pregunta.py --ronda 03 --id P01 --variant literal --dry-run --out-dir <tmp>` y `build_respuestas.py --ronda 03 --fragmentos-dir <tmp> --output <tmp>/x.md` (no dejar fragmentos dry-run en `03-preguntas/_fragmentos/`).
- [ ] Entrada en CHANGELOG.md → [Sin publicar] → ### Added

## Criterios de aceptación

- `--ronda 03` aceptado por los cuatro scripts; 01/02 sin cambios observables.
- 40 preguntas con texto idéntico a la ronda 02.
- `.venv/bin/python -m pytest -q` sin fallos nuevos (los 3 de `test_auditoria_preguntas.py` son previos, HANK-TECH-189).

## Fuera de alcance

Pre-registro (HANK-TECH-199), comparación (HANK-TECH-200), la corrida (HANK-TECH-201), `preguntas_modelo.py` (no necesita cambios: dedup por hash).

## Tickets relacionados

- Plan: `02-System/plans/HANK-PLAN-003_ronda03_preguntas_dos_datasets.md` (origen: sesion:20261103-V01_agregar_csv_precipitaciones)
- ADR: HANK-ADR-045, HANK-ADR-044, HANK-ADR-043, HANK-ADR-042
- Bloquea: HANK-TECH-201

## Precisiones de la revisión

- Verificado: `scripts/preguntas_io.py:29` (`ROUNDS`, claves `01`/`02` en 30/39); `--ronda` con `choices=tuple(ROUNDS)` en `run_pregunta.py:184`, `build_respuestas.py:125`, `graficos_respuestas.py:108` e `importar_fragmentos_ronda.py:134`: agregar `"03"` alcanza para los cuatro. `graficos_respuestas.py` ya titula con `f"Respuestas — ronda {args.ronda}"` (línea 135): no se toca.
- `build_respuestas.py`: el header 01 está en la línea 153 ("segunda ronda", texto actual a preservar) y el de la rama no-01 en la 170. Además la línea 179 fija `` `--ronda 02` `` en "Regenerar": parametrizarla con `args.ronda`. El bloque de modo simulado (`_hay_modo`, línea 184) ya es genérico y aplica a la ronda 03.
- Con `titulo` en `ROUNDS`, la salida de 01 y 02 debe seguir byte-idéntica: `tests/test_preguntas_io.py:297-298` exige que la ronda 02 empiece con "# Respuestas — tercera ronda de preguntas" y contenga `--ronda 02`. `test_tabla_de_rondas_01_intacta_y_02_solo_literal` (línea 243) compara claves sueltas, no el dict entero: agregar `titulo` no lo rompe.
- `run_pregunta.py:195-199`: el error de variante ya es genérico por ronda; `--variant normalizada` con `--ronda 03` falla igual que con 02 (agregar ese caso al test).
- `02-preguntas.md` tiene 40 líneas `- **Pxx**` bajo 9 categorías (`## ` en 37..97), más `### Procedencia` (8), `### Intención por categoría` (25), `### Tabla de correspondencia` (104) y `### Cobertura contra ...` (149). En `03-preguntas.md`: conservar categorías, preguntas e "Intención"; reemplazar Procedencia; la tabla de correspondencia se reduce a "P01..P40 = mismos P de `02-preguntas.md`"; la cobertura nombra los dos datasets (precipitaciones: 19.968 filas, 32 campos, 2018-01-01..2026-08-26, `Precipitación mm` por péntada). Título: "# Preguntas — ronda 03 (re-corrida sobre tasas + precipitaciones)".
- `docs/preguntas/03-preguntas/` no existe: se crea en este ticket. No dejar fragmentos dry-run dentro (usar `--out-dir` de `run_pregunta.py:186` y `--fragmentos-dir`/`--output` de `build_respuestas.py:126-128` hacia un tmp).
