---
domain: tech
type: tech-ticket
---

# HANK-TECH-049 — 20 preguntas de ejemplo para el dataset Tapalque II

## Objetivo

Curar un set de **20 preguntas de ejemplo específicas** del dataset real forrajero
(`data/tapalqueii.csv`), organizadas según las categorías de casos de uso del dominio, y
publicarlas como doc del proyecto (`docs/preguntas_ejemplo.md`) además de reemplazar los
ejemplos genéricos del `README.md` y sumar sugerencias en la UI Streamlit.

## Contexto

Se cargó `data/tapalqueii.csv` (176.121 filas, 2019→2026, 32 campos, 622 lotes, 16 recursos;
métrica clave `Kg MS ha/día`, más `Superficie ha`). Los ejemplos actuales del `README.md`
(`README.md:47-51`) son genéricos de ventas heredados del scaffolding y no reflejan el dominio
forrajero/ganadero (reencuadre HANK-TECH-031).

**Restricción de feasibility (importante):** las 5 tools de graficado (`src/chatbot/charts.py`)
solo agregan `sum/mean/count` por **una** dimensión. No soportan binning temporal
(año/campaña/estación), filtros por rango de fecha o por valor de categoría, ni columnas
derivadas (soporte animal = `Kg MS × Superficie ÷ ración`). Por eso, de las 4 categorías del
esqueleto pedido, **solo "tasas"** es plenamente respondible hoy. Decisión: incluir la visión
completa del dominio en las 20 preguntas **marcando** respondibles hoy (✅) vs. las que requieren
capacidades futuras (⏳), y capturar esas capacidades como tickets de backlog (HANK-TECH-050…052).

### Las 20 preguntas (contenido a publicar)

Leyenda: ✅ respondible con las tools actuales · ⏳ requiere capacidad futura.

**A. Exclusivamente sobre tasas de crecimiento**
1. ✅ ¿Cuál es la tasa de crecimiento promedio (Kg MS/ha/día) por tipo de recurso forrajero? *(bar/pie, mean, x=Recurso)*
2. ✅ ¿Qué lotes tienen las mayores tasas de crecimiento promedio? *(bar, mean, x=Lote)*
3. ✅ ¿Cómo evolucionó la tasa de crecimiento promedio a lo largo del tiempo? *(line, mean, x=Fecha)*
4. ✅ ¿Cómo se distribuyen las tasas de crecimiento en todo el establecimiento? *(histogram, Kg MS ha/día)*
5. ✅ ¿Qué campo tiene el mejor rendimiento forrajero promedio? *(bar, mean, x=Campo)*

**B. Comparación entre campañas**
6. ⏳ ¿Cómo se comparan las tasas de crecimiento promedio entre campañas (2019…2026)?
7. ⏳ ¿Qué campaña tuvo la mayor producción de materia seca acumulada?
8. ⏳ ¿El campo natural rindió mejor en la campaña 2023 que en la 2024?
9. ⏳ Comparar el rendimiento de las pasturas consociadas entre campañas.

**C. Impacto de sequía en el crecimiento del recurso**
10. ⏳ ¿En qué períodos cayó marcadamente la tasa de crecimiento (posibles sequías)?
11. ⏳ ¿Cómo impactó la sequía de 2022/2023 en el crecimiento del campo natural?
12. ⏳ Comparar la tasa de crecimiento de un año seco contra un año normal.
13. ⏳ ¿Qué recursos fueron más resistentes a la caída de crecimiento en años secos?

**D. Soporte animal (cantidad de animales que soporta un conjunto de lotes/campaña)**
14. ⏳ ¿Cuántos animales puede soportar el lote X en este período?
15. ⏳ ¿Cuántos animales soporta el conjunto de lotes de campo natural en un período dado?
16. ⏳ ¿Cuál es la carga animal soportable (EV/ha) promedio por campo?

**E. Demanda animal y raciones**
17. ⏳ ¿Cuánta materia seca produce por día el lote X para alimentar al rodeo? *(Kg MS × Superficie)*
18. ⏳ ¿Qué superficie de este recurso necesito para sostener N animales?

**F. Estacionalidad y composición del recurso**
19. ⏳ ¿Cómo varía la tasa de crecimiento según la estación del año?
20. ✅ ¿Qué proporción de la superficie total corresponde a cada tipo de recurso? *(pie, sum, category=Recurso, value=Superficie ha)*

Feasibility: 6 respondibles hoy (1–5, 20); 14 requieren capacidades futuras.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- Ninguna. (Reemplazar los ejemplos del README y agregar sugerencias en la UI no depende de
  las capacidades ⏳; el doc marca explícitamente cuáles aún no se pueden responder.)

## Tareas

- [ ] Crear `docs/preguntas_ejemplo.md` con las 20 preguntas categorizadas (A–F) y la leyenda
  ✅/⏳ de arriba. Frontmatter de clasificación según `frontmatter-rule.md` (`domain: tech`);
  omitir `status`/`owner` si no aplican.
- [ ] Al pie del doc, nota breve sobre el límite actual de las tools (agregación por una sola
  dimensión, sin binning temporal/filtros/derivadas) y enlace a los tickets de capacidad
  HANK-TECH-050…052.
- [ ] Reemplazar en `README.md` (sección "Uso", `README.md:47-51`) las 4 consultas genéricas de
  ventas por un subconjunto de las respondibles hoy (p. ej. 1, 3, 4, 5) + enlace a
  `docs/preguntas_ejemplo.md`.
- [ ] Sumar en `app.py` (bajo el `st.chat_input`, `app.py:48`) 3–4 preguntas de ejemplo
  respondibles hoy como ayuda/sugerencias. Sin lógica nueva de tools; texto o botones simples.
- [ ] Confirmar/ajustar `CSV_PATH=data/tapalqueii.csv` en `.env` para que los ejemplos operen
  contra este dataset.
- [ ] Entrada en `CHANGELOG.md` (`## [Sin publicar]`, Added).

## Criterios de aceptación

- Existe `docs/preguntas_ejemplo.md` con 20 preguntas categorizadas y la leyenda ✅/⏳.
- `README.md` ya no menciona ventas/categoría/margen/unidades y enlaza al doc.
- `streamlit run app.py` (con `CSV_PATH=data/tapalqueii.csv`) muestra las sugerencias y
  responde correctamente al menos a las preguntas ✅ (1, 3, 4, 5, 20).
- Las preguntas ⏳ quedan enlazadas a los tickets de capacidad HANK-TECH-050…052 en el doc.

## Fuera de alcance

- Implementar las capacidades faltantes (binning temporal, filtros, soporte animal/demanda):
  son HANK-TECH-050, HANK-TECH-051 y HANK-TECH-052.
- Cambios en las tools de graficado o en la orquestación del agente.
- Nueva ADR (no cambia una decisión de arquitectura; es contenido/UX).

## Tickets relacionados

- Relacionado: HANK-TECH-031 (reencuadre de dominio), HANK-ADR-003 (UI Streamlit).
- Habilita las preguntas ⏳ mediante: HANK-TECH-050 (binning temporal), HANK-TECH-051 (filtros),
  HANK-TECH-052 (soporte animal / demanda derivada).
