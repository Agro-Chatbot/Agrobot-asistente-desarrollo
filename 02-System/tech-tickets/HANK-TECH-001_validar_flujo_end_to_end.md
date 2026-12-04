---
domain: tech
type: tech-ticket
---

# HANK-TECH-001 — Validar el flujo end-to-end con la API real de Claude

## Objetivo

Confirmar que el chatbot funciona de punta a punta contra la API real: consulta en
lenguaje natural → Claude elige una tool de graficado → Matplotlib rendea → Claude explica
→ Streamlit muestra gráfico + texto.

## Contexto

El código está implementado y los 12 tests de `data.py` y `charts.py` pasan, pero esos
tests no ejercitan la llamada a Claude (`agent.answer`) porque requieren `ANTHROPIC_API_KEY`.
Falta validar el camino completo con una key real. Ver `CLAUDE.md` y `README.md`.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- Ninguna (más allá de disponer de una `ANTHROPIC_API_KEY` válida).

## Tareas

- [ ] `cp .env.example .env` y completar `ANTHROPIC_API_KEY`.
- [ ] `source .venv/bin/activate && streamlit run app.py`.
- [ ] Probar 3-4 consultas sobre `data/sample.csv`: barras (ventas por categoría), línea
      (tendencia por fecha), histograma (distribución de margen), dispersión (unidades vs
      ventas).
- [ ] Verificar que cada respuesta muestre gráfico + texto coherente y que se guarde el PNG
      en `output/`.
- [ ] Anotar en el CHANGELOG cualquier ajuste necesario (ej. prompts, selección de tool).

## Criterios de aceptación

- Las 4 consultas devuelven el tipo de gráfico esperado con columnas correctas.
- El texto explicativo referencia los datos reales del gráfico (no genérico).
- No hay excepciones sin manejar en la UI.

## Fuera de alcance

- Mejoras de prompt o nuevas tools de graficado (se capturan como tickets aparte si surgen).
- Soporte multi-CSV o memoria conversacional.

## Tickets relacionados

- Relacionado: HANK-TECH-002 (entorno Python).
