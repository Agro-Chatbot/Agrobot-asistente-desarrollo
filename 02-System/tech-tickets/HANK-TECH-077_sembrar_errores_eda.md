---
domain: tech
type: tech-ticket
---

# HANK-TECH-077 — Sembrar el registro con los errores detectados por el EDA

## Objetivo

Cargar en `errores_detectados` de `validacion.json` los hallazgos del EDA (HANK-TECH-068) que afectan a
preguntas concretas, para que el registro nazca sabiendo qué respuestas están comprometidas.

## Contexto

`docs/eda/eda_tapalqueii.md` sección 8 ("Implicancias para el chatbot") ya hace el trabajo difícil:
mapea cada hallazgo a las preguntas de `docs/preguntas/00-preguntas_ejemplo.md` que sostiene o
debilita. Este ticket transcribe ese mapeo al registro, sin reinterpretarlo.

Es la línea de base: se siembra **antes** de correr los fixes (HANK-TECH-070..074), para que después se
pueda comparar qué cambió.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- HANK-TECH-076 (el registro y su esquema tienen que existir).

## Mapeo a transcribir

Tal como está en la sección 8 del informe. No inventar mapeos que el informe no haga.

| Hallazgo | Etiqueta | Preguntas afectadas | Ticket que lo corrige |
|---|---|---|---|
| 1 — `sum` de `Superficie ha` infla 322,3x | `invalida` | 20 | HANK-TECH-070 |
| 2 — `groupby("Lote")` mezcla lotes homónimos (9,81%) | `invalida` | 2, 14, 15 | HANK-TECH-071 |
| 3 — `sum` de tasa diaria no es acumulado (~5x) | `invalida` | 6, 7, 8, 9, 11, 12 | HANK-TECH-072 |
| 4 — cobertura por campaña creció 3,16x | `matiza` | 6, 7, 8, 9, 11, 12 | HANK-TECH-073 |
| 5 — 33,14% de nulos en `Kg MS ha/día` | `matiza` | 1, 4, 19 | HANK-TECH-073 |
| 6 — `Lote → Recurso` no es fijo (14,63%) | `matiza` | 9 | HANK-TECH-071 |
| 7 — `Superficie ha` cambia en 15,27% de los lotes | `matiza` | 14, 15, 17 | HANK-TECH-071 |
| 8 — Verano cruza el límite de campaña | `matiza` | 19 | — (deuda de HANK-ADR-007) |

Cada entrada con la forma:

```json
{"origen": "EDA HANK-TECH-068", "hallazgo": 3, "etiqueta": "invalida",
 "detalle": "<una línea, tomada del informe>", "ticket": "HANK-TECH-072"}
```

## Tareas

- [ ] Releer la sección 8 de `docs/eda/eda_tapalqueii.md` y verificar el mapeo de la tabla de
      arriba contra el texto, antes de cargar nada. Si el informe dice algo distinto, manda el
      informe.
- [ ] Cargar las entradas en `errores_detectados` de cada pregunta del registro.
- [ ] Correr `python3 scripts/validacion_preguntas.py sync` después de cargar y verificar que las
      entradas sobreviven (es la prueba real de que el campo es curado y no derivado).
- [ ] Regenerar `VALIDACION.md` con `render`.

## Criterios de aceptación

- 14 de las 20 preguntas tienen al menos un error registrado; las 6 restantes (3, 5, 10, 13, 16,
  18) quedan con `errores_detectados: []`, coherente con el informe, que dice explícitamente que
  no encontró hallazgos específicos para ellas.
- La pregunta 20 tiene el hallazgo 1 con etiqueta `invalida`.
- Las preguntas 7 y 9 tienen más de un error registrado.
- Un `sync` posterior no borra ninguna entrada.

## Validación esperada

```bash
python3 scripts/validacion_preguntas.py sync
python3 -c "
import json; d=json.load(open('docs/preguntas/validacion/validacion.json'))
con = [(p['numero'], len(p['errores_detectados'])) for p in d['preguntas'] if p['errores_detectados']]
print(len(con), 'preguntas con errores:', con)
"
```

## Fuera de alcance

- Corregir los errores (HANK-TECH-070..074).
- Votar las respuestas (HANK-TECH-080).
- Editar el informe del EDA: es evidencia, se lee y no se toca.

## Tickets relacionados

- Depende de: HANK-TECH-076. Bloquea: HANK-TECH-080. Padre: HANK-TECH-069.
- Origen del contenido: HANK-TECH-068.
