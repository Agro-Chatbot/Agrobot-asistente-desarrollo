---
domain: tech
type: decision
---

# HANK-ADR-046 — Multi-turno básico en el chat: historial de sesión como texto + tool usada, ventana de 5 turnos

## Estado

`Aceptada`

(El estado vive en `02-System/decisions.json`; acá se refleja para lectura.)

## Fecha

2026-11-21

## Contexto

Cada consulta del chat llegaba sola al LLM; el historial de `st.session_state` era solo visual. El usuario quiere que las preguntas de seguimiento ("¿y en 2023?") mantengan el contexto. `CLAUDE.md` listaba "memoria conversacional avanzada" fuera del alcance del MVP. Fuerzas: simplicidad, costo por consulta, no reenviar bloques `tool_use` con IDs de otros turnos.

## Opciones consideradas

### Opción A — Multi-turno en sesión, texto + línea de tool, ventana de 5

- Pros: resuelve seguimientos con precisión (el agente ve tool y parámetros previos); costo acotado; sin estado nuevo fuera de `session_state`.
- Contras: cambia el retorno de `answer()` a `(fig, text, tool_call)`.

### Opción B — Multi-turno en sesión, solo texto

- Pros: no toca la firma de `answer()`.
- Contras: el agente infiere filtros/columnas desde la explicación y puede errar.

### Opción C — Persistir el historial en disco y restaurarlo al reabrir

- Pros: continuidad entre recargas.
- Contras: estado en disco, aislamiento por usuario, más alcance; el usuario lo descartó.

### Opción D — Reenviar los bloques completos `tool_use`/`tool_result`

- Pros: fidelidad total.
- Contras: más tokens; IDs y resultados de otros turnos complican el loop de reintento.

## Decisión

Opción A: el historial de la sesión del navegador se manda como pares user/assistant de texto plano, con la línea `[Gráfico generado: <tool> · params]` en el assistant, truncado a los últimos 5 turnos (`MAX_HISTORY_TURNS`). Más una sección de prompt sobre seguimientos.

## Consecuencias

- Positivas: seguimientos encadenados funcionan; el multi-turno básico entra al alcance del MVP.
- Deuda / costo asumido: cada consulta lleva hasta 5 pares extra de tokens; `answer_trace` y las corridas de preguntas siguen siendo de un solo turno (no evalúan seguimientos).
- A futuro: la persistencia entre sesiones (Opción C) sigue fuera de alcance; HANK-TECH-026 (cap del historial visual) queda independiente.

## Relacionadas

- Relacionada con: HANK-ADR-032 (prompt por secciones), HANK-PLAN-004, HANK-TECH-204, HANK-TECH-205, HANK-TECH-206, S-196
