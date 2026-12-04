---
domain: tech
type: tech-ticket
---

# HANK-TECH-068 — EDA del dataset Tapalqué II

## Objetivo

Correr el EDA sobre `data/tapalqueii.csv` con la skill `/eda` y redactar
`docs/eda/eda_tapalqueii.md`: el primer análisis exploratorio del dataset que sostiene todas las
respuestas del chatbot.

## Contexto

El chatbot responde 14 de las 20 preguntas de `docs/preguntas_ejemplo.md` sobre 176.121 filas cuya
calidad nunca se verificó. Lo único que el sistema sabe del dataset es lo que `data.schema_summary()`
resume para el system prompt: min, max, media y valores frecuentes por columna.

Ese resumen no dice si la cadencia de medición es uniforme, si `Superficie ha` es estable por lote,
o si `agg="sum"` sobre una tasa diaria significa algo. Cada una de esas incógnitas puede estar
haciendo que el agente responda con seguridad sobre datos que no la sostienen. Este ticket es
también material del entregable del TP: el EDA es lo que justifica las decisiones de diseño del
dataset frente al evaluador.

Columnas: `Fecha`, `CREA`, `Campo`, `Lote`, `Recurso`, `Kg MS ha/día`, `Superficie ha`, más las
derivadas `Anio` y `Estacion` que agrega `data.enrich_temporal` (HANK-ADR-006, HANK-ADR-007, HANK-ADR-008).

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- HANK-TECH-065 (perfilador), HANK-TECH-066 (skill), HANK-TECH-067 (agente).

## Preguntas que el informe debe responder

Cada una tiene consecuencia directa sobre las respuestas del chatbot:

1. **Cadencia.** ¿Cada cuánto se mide cada lote y qué tan uniforme es? Una cadencia irregular
   rompe cualquier promedio simple entre lotes.
2. **Estabilidad de `Superficie ha`.** ¿Un lote conserva su superficie a lo largo del tiempo? Si
   no, `soporte_animal` y todo total de MS calculado como tasa × superficie quedan comprometidos.
3. **Rotación de `Recurso`.** ¿Un `Lote` mantiene el mismo recurso o rota entre campañas? Afecta
   todo `groupby` por lote y toda comparación entre campañas.
4. **Cobertura por campaña.** ¿Qué cobertura tiene cada año 2019-2026? ¿Alguna campaña es
   demasiado pobre como para compararla con las demás sin aclararlo?
5. **Semántica de `agg="sum"`.** Dada la cadencia real, ¿sumar `Kg MS ha/día` (una tasa diaria)
   en `bar_chart` y `pie_chart` produce un número interpretable, o hay que acumular por período?
6. **Distribución y outliers.** ¿Cómo se distribuye `Kg MS/ha/día` por `Recurso` y dónde están los
   valores extremos? ¿Son errores de medición o realidad agronómica?
7. **Estacionalidad.** ¿El perfil estacional observado es coherente con el mapeo de HANK-ADR-007
   (hemisferio sur), o los datos sugieren otro corte?

## Tareas

- [ ] Correr `/eda data/tapalqueii.csv --out docs/eda` (delegando en `data-analyst`).
- [ ] Verificar que el JSON del perfilador cubre las siete preguntas; los cortes que falten,
      hacerlos con pandas vía Bash y dejarlos registrados en el informe.
- [ ] Redactar `docs/eda/eda_tapalqueii.md` con el esqueleto de la skill más una sección final
      **Implicancias para el chatbot** que mapee cada hallazgo a las preguntas de
      `docs/preguntas_ejemplo.md` que sostiene o debilita.
- [ ] Contrastar los hallazgos contra `docs/preguntas_respondidas.md`: si una campaña tiene
      cobertura pobre, las respuestas del agente sobre esa campaña deberían leerse distinto.
- [ ] Capturar al backlog el trabajo derivado que aparezca (bugs, ajustes al system prompt,
      tools faltantes) sin implementarlo acá.
- [ ] Verificar `.gitignore`: `data/*.csv` está ignorado, pero `docs/eda/` y sus figuras deben
      quedar versionadas — el informe es entregable del TP.

## Criterios de aceptación

- `docs/eda/eda_tapalqueii.md` existe y responde las siete preguntas, cada una con el número que
  la respalda.
- `docs/eda/eda_tapalqueii.json` y `docs/eda/figuras/*.png` están generados y versionados.
- Los hallazgos están priorizados en tres categorías: invalida / matiza / anecdótico.
- La sección **Implicancias para el chatbot** nombra preguntas concretas de
  `docs/preguntas_ejemplo.md`, no generalidades.
- El trabajo derivado quedó capturado como ticket, no como comentario en el informe.

## Validación esperada

```bash
/eda data/tapalqueii.csv --out docs/eda
ls docs/eda/ docs/eda/figuras/
```

## Fuera de alcance

- Modificar `src/chatbot/**` o `app.py` a partir de los hallazgos (eso es HANK-TECH-069 o tickets
  nuevos).
- Reescribir `docs/preguntas_ejemplo.md`.
- Modelado predictivo, detección automática de anomalías o cualquier cosa que exceda lo
  exploratorio.

## Tickets relacionados

- Depende de: HANK-TECH-065, HANK-TECH-066, HANK-TECH-067. Bloquea: HANK-TECH-069.
- Relacionado: HANK-TECH-010 (`schema_summary`), HANK-TECH-049 (preguntas de ejemplo), HANK-TECH-052
  (`soporte_animal`).
- Decisiones: HANK-ADR-006, HANK-ADR-007, HANK-ADR-010, HANK-ADR-014.
