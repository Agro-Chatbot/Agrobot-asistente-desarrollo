---
domain: tech
type: tech-ticket
discovered_from: auditoria:20260914-185756
---

# HANK-TECH-155 — Guía de dominio ganadero en el system prompt: salvedades, equivalencias EV/raciones y ruteo de tools

## Objetivo

Ampliar la guía de dominio de `_system_prompt` (`src/chatbot/agent.py`) con las salvedades y
equivalencias que un productor necesita para no sobreinterpretar una tasa de crecimiento, y
con reglas de ruteo de tool/agregación para preguntas frecuentes (producción total de MS,
"tasa máxima", comparación de dos períodos).

## Contexto

El prompt ya menciona que `soporte_animal` es una "capacidad potencial máxima" y cómo calcular
la demanda inversa, pero la auditoría de completitud (corrida `20260914-185756`) muestra
faltantes de dominio que la explicación no cubre:

Salvedades (`tipo=conocimiento_dominio`):
- `salvedad-capacidad-maxima` (M017, M023): kg MS/día total presentado sin aclarar que es
  oferta potencial (sin pisoteo/rechazo/calidad) y que la tasa media anual oculta la
  estacionalidad; elegir un lote para el rodeo de ordeñe solo por tasa.
- `descanso-requiere-datos-manejo` (M067), `umbral-descanso-lote` (M068): "crece por debajo
  del promedio" no implica "necesita descanso" (depende de carga, remanente, historial,
  estación — datos que el CSV no tiene).
- `salvedad-tasa-no-decide-reserva` (M066): destino a reserva requiere superficie, `n` y
  distinguir perennes (diferir/henificar) de verdeos anuales (silaje).
- `salvedad-valor-extremo-histograma` (M004): max 275,6 vs P75 27,3 presentado como tasa
  esperable, con atribución a "primaveras" o "sequías" sin dato.

Equivalencias (`tipo=conocimiento_dominio` / `prompt`):
- `equivalencia-categoria-ev` (M018): tabla categoría animal → EV (vaca de cría, novillo,
  vaquillona, ternero) para traducir "N animales" antes de calcular (HANK-ADR-010).
- `equivalencia-raciones-ev` (M042): "raciones" = kg MS disponible / ración (8 kg MS/día/EV,
  HANK-ADR-010), declarando la fecha de referencia.
- `proyeccion-raciones-por-dias` (M062): para un cierre de N días, raciones acumuladas = EV
  soportados × N; el agente volvió a dividir por la ración y produjo una magnitud
  inconsistente.

Ruteo de tool/agregación (`tipo=prompt`):
- `ruteo-produccion-ms-soporte-animal` (M017): producción total de MS de un lote →
  `soporte_animal` con `filter_col='Lote'` (incorpora superficie), no `bar_chart` de tasa; sin
  lote concreto, pedirlo antes de graficar 622 barras.
- `agg-max-para-tasa-maxima` (M053): "máxima/pico" → `agg=max`, "mínima" → `agg=min`.
- `comparacion-periodos-line-chart` (M051): comparar dos períodos → `line_chart` con
  `x=Fecha` y rango que cubra ambos, cuantificando la diferencia en el texto.

Evidencia: `docs/preguntas/auditoria/FALTANTES.md` y
`docs/preguntas/modelo/_fragmentos/20260914-185756/M###.json` de los ids listados.

## Decisión resuelta (refinamiento 2026-09-15)

> **Precedencia:** esta sección tiene prioridad sobre `## Objetivo`, `## Tareas`,
> `## Criterios de aceptación` y `## Fuera de alcance` de abajo, que reflejan el estado del ticket
> antes del refinamiento. Ante contradicción, vale lo de acá.

- **Decisión:** la tabla de equivalencias queda fijada por **HANK-ADR-038**
  (`02-System/decisions/HANK-ADR-038_equivalencias_ev_categoria.md`, valores confirmados por el usuario):
  vaca de cría **1,0** · vaquillona **0,7** · novillo **0,8** · ternero/a **0,5** · toro **1,3** EV,
  con la salvedad obligatoria de que son promedios de referencia y el productor ajusta por peso vivo
  real. Extiende HANK-ADR-010 sin supersederla (ración 8 kg MS/día y modelo de cálculo siguen vigentes).
- **Alcance recortado:** la regla de ruteo "producción total de MS por lote → `soporte_animal`" se
  escribe en **HANK-TECH-121** (dueño de `prompt/soporte.py`), para que este ticket **no dependa de
  código** y pueda correr en la ola 2.
- **Reglas a escribir en `src/chatbot/prompt/ganaderia.py`:**
  1. tabla EV de HANK-ADR-038 + salvedad de peso vivo;
  2. **raciones acumuladas = EV soportados × N días** (caso M062, donde el agente volvió a dividir
     por la ración);
  3. la estimación de `soporte_animal` es **capacidad potencial máxima**: no descuenta pisoteo,
     rechazo ni calidad (HANK-ADR-010);
  4. la tasa de crecimiento no decide por sí sola descanso ni reserva: eso requiere datos de manejo
     que el dataset no tiene;
  5. un valor extremo aislado en un histograma no es representativo del lote;
  6. perennes y verdeos anuales no son comparables sin aclarar el ciclo.
- **`writes` (autoritativo):** `src/chatbot/prompt/ganaderia.py`, `tests/test_prompt.py`, `CHANGELOG.md`.
- **Criterios de aceptación (reemplazan a los de abajo):** assert de la tabla EV completa
  (5 categorías + salvedad), de "raciones acumuladas" y de las 5 salvedades; `.venv/bin/pytest -q` verde.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- Ninguna bloqueante. Toca `_system_prompt` como HANK-TECH-148/149/150/151 — serializar.
- Relacionado: HANK-TECH-156 (el summary de `soporte_animal` debe exponer `tasa_media`/`superficie`
  para que las equivalencias no requieran inferir datos), HANK-ADR-010.

## Tareas

- [ ] Redactar la sección "Guía de dominio" del prompt con las salvedades listadas (capacidad
  potencial, tasa ≠ disponibilidad ni calidad, descanso/reserva requieren datos de manejo no
  presentes, valores extremos aislados, perennes vs. verdeos anuales).
- [ ] Incorporar la tabla categoría → EV y las reglas de raciones (ración default, raciones
  acumuladas = EV × días); validar los valores con HANK-ADR-010 (extenderla si hace falta).
- [ ] Incorporar las reglas de ruteo (`soporte_animal` para producción total por lote;
  `agg=max/min` para pico/mínimo; `line_chart` para comparar períodos).
- [ ] Verificación manual contra M017, M018, M042, M053, M062, M067.

## Criterios de aceptación

- Ante "¿qué lote uso para el rodeo de ordeñe?", la explicación aclara que la tasa es un
  indicador parcial y que la decisión requiere recorrida a campo.
- Ante "raciones para un cierre de 30 días", la cifra es EV soportados × 30, consistente con
  el summary.
- Ante "tasa máxima que alcanzó X", la tool call usa `agg=max`.
- `pytest` pasa completo.

## Fuera de alcance

- Cambios en `soporte_animal` (HANK-TECH-156, HANK-TECH-121).
- Reglas climáticas (HANK-TECH-154).
- Transparencia de límites de las tools (HANK-TECH-149).

## Tickets relacionados

- Descubierto en: auditoría `20260914-185756` (HANK-TECH-132).
- Relacionado: HANK-TECH-156, HANK-TECH-149, HANK-TECH-154, HANK-ADR-010.

## Reglas comunes

- Agregar la entrada de este ticket en `CHANGELOG.md` bajo `## [Sin publicar]` (categoría que
  corresponda), en una línea, con el id del ticket. Otros tickets corren en paralelo y también
  escriben `CHANGELOG.md`: editar con `Edit` insertando la línea, sin reescribir el archivo entero.
- No modificar archivos fuera de la lista `writes` registrada para este ticket en
  `02-System/tickets.json`.
- `TEST_CMD=.venv/bin/pytest -q`; `BUILD_CMD=python -m compileall src`. Ambos deben salir 0.
- **No invocar `claude` ni la API de Anthropic durante la implementación**: los tests corren sin red.
  La verificación contra las preguntas `M0xx` del golden set **no se hace en este ticket**: se
  concentra en HANK-TECH-164.
