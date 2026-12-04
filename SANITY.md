# Sanity check del proyecto

- **Última corrida:** 2026-10-01 21:57
- **Frescura:** fresco (hace 0 días)

| Check | Estado | Hallazgos | Última corrida | Resumen |
|---|---|---|---|---|
| Arquitectura | warn | 5 | 2026-10-01 21:57 | Arquitectura de producto sana; .bak y sesiones basura sin ignorar, RAG (HANK-ADR-011..013) sin modulo en src, decisiones sin ADR |
| Seguridad | warn | 3 | 2026-10-01 21:57 | Solo P3: token en URL de push (run-ticket.sh), PNG compartido, sin auth/rate limit (aceptable en MVP local) |
| Code sanity | warn | 4 | 2026-10-01 21:57 | Loop duplicado y politica de fallo distinta entre answer y answer_trace (P2); wrapper/var sin uso (P3) |
| Tests | ok | 0 | 2026-10-01 21:57 | 284 tests pasan |
| Changelog/docs drift | warn | 4 | 2026-10-01 21:57 | Categorias duplicadas en CHANGELOG, CLAUDE.md/README citan charts.py inexistente, docs autogeneradas con 1 mes de atraso, ruta absoluta en HANK-ADR-021 (HANK-TECH-168/178/179/180 ya cubren) |
| Tickets (ready / pending / blocked) | — | 5 / 42 / 9 | 2026-10-01 21:57 | done: 117 |

## Mejoras propuestas

| Título | Prioridad | Check origen | Motivo |
|---|---|---|---|
| Unificar loop agentico de answer y answer_trace (helper comun, politica de fallo de _explain) | P2 | Code sanity | Duplicacion literal del reintento ChartError y divergencia de status: la auditoria puede no reflejar lo que ve el usuario |
| Evitar sesiones basura generadas por close_session.py en corridas headless | P2 | Arquitectura | docs/sessions/20261001-V01..V05 con nombres tipo tu_unica_en_esta_corrida ensucian docs/sessions.md |
| Limpiar o ignorar archivos .bak y eda_tapalqueii_adhoc.py | P3 | Arquitectura | run-parallel.sh.bak, scripts/*.bak sin ignorar en el arbol |
| Documentar como ADR: particion de charts.py en paquete charts/ con registry | P3 | Arquitectura | Decision estructural sin ADR; registrar contexto, opciones y consecuencias en 02-System/decisions/ |
| Documentar como ADR: mecanismo de olas run-parallel (depends_on/writes) | P3 | Arquitectura | documentar como ADR; hoy solo existe en execution-rule.md |
| Aclarar alcance de RAG (HANK-ADR-011..013) vs codigo en src/ y knowledge/ | P3 | Arquitectura | Posible drift ADR/codigo: solo existe scripts/kb_search.py |
| Reemplazar token en URL de git push por GIT_ASKPASS/credential helper en run-ticket.sh | P3 | Seguridad | Token visible en ps durante el push |
| Auth, rate limiting y tope de gasto antes de exponer la app Streamlit | P3 | Seguridad | Cualquiera con acceso consume ANTHROPIC_API_KEY; relevante solo si se despliega |
| Quitar wrapper _system_prompt y variable attempt sin uso en agent.py | P3 | Code sanity | Codigo muerto menor |

> Generado por `scripts/sanity_report.py`. Fuente de verdad: `monitoring/sanity/sanity.json`. Las mejoras propuestas NO se crean como tickets automáticamente (regla de backlog).
