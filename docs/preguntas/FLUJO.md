---
domain: tech
type: tech-ticket
---

# Flujo preguntas → respuestas → auditoría (HANK-TECH-186)

Cómo una ronda de preguntas pasa de la fuente cruda a respuestas, documento con gráficos y
auditoría de completitud. Ejemplo con la **ronda 3**, que en los flags se llama `--ronda 02`
(carpeta `02-preguntas/`, solo variante `literal`, HANK-ADR-042). La ronda 1 es `01`. Diagrama:
`docs/diagrams/flujo_preguntas.mmd`. Detalle de la auditoría: `docs/preguntas/auditoria/README.md`.

Los scripts de Python requieren 3.10+: usar `.venv/bin/python` (el `python3` del sistema puede ser
más viejo y falla al importar).

## Ronda 03 y comparación (HANK-TECH-200)

La ronda `03` (`03-preguntas/`, HANK-ADR-045) re-corre las 40 preguntas de la ronda `02` sobre dos
datasets (`tasas` y `precipitaciones`, HANK-ADR-044) para ver qué cambió con la lluvia. Sin crédito
de API se puede responder con `scripts/simular_pregunta.py` (mismos flags que `run_pregunta.py`,
`claude -p` por suscripción, HANK-ADR-043) en lugar de `run_pregunta.py` en la etapa 3. Después de
correrla, comparar pregunta por pregunta (status, tool, dataset; sin API):
```
.venv/bin/python scripts/comparar_rondas.py --base 02 --nueva 03 [--output FILE]
```
Default de salida: `03-preguntas/03-comparacion_vs_02.md`. Solo compara la variante `literal`.

## Etapas

1. **Fuente.** `Preguntas.docx` → `02-preguntas_fuente.txt` (texto crudo, conversión manual) →
   `02-preguntas.md` (curado: `- **P07** — <texto>` bajo `## Categoría`, P01..P40).
2. **Pre-registro.** `02-preregistro.md`: expectativa por pregunta escrita **antes** de correr.
   Append-only; las discrepancias se agregan al final en `## Hallazgos posteriores al pre-registro`.
3. **Correr una pregunta** (proceso aislado por pregunta; escribe el fragmento aunque la API falle).
   Cada proceso carga los dos datasets (`tasas` y `precipitaciones`) con `load_datasets()` al
   inicio (HANK-ADR-020, HANK-ADR-044):
   ```
   .venv/bin/python scripts/run_pregunta.py --ronda 02 --id P01 --variant literal [--dry-run] [--out-dir DIR]
   ```
   `--dry-run` no llama a la API (fragmento sintético). `--variant` acepta `literal|normalizada|both`;
   en ronda 02 `both` se reduce a `literal` y `normalizada` es error.
4. **Ensamblar respuestas** (sin API):
   ```
   .venv/bin/python scripts/build_respuestas.py --ronda 02 [--only P01 P02] [--output FILE] [--fragmentos-dir DIR]
   ```
   Si falta o está corrupto algún fragmento pedido, no escribe y sale con exit 1.
5. **Gráficos y .docx** (sin API):
   ```
   .venv/bin/python scripts/graficos_respuestas.py --ronda 02 [--solo-png] [--csv CSV] [--out-dir DIR]
   ```
   El PNG **no sale del agente**: se re-ejecuta la última call sin `error` de cada fragmento con
   `run_tool` (`src/chatbot/charts/registry.py`), determinista sobre el mismo CSV. El `.docx` lo arma
   `pandoc` desde un markdown intermedio (`02-respuestas_docx.md`); sin `pandoc` queda el markdown y
   sale con exit 2.
6. **Golden set:**
   ```
   .venv/bin/python scripts/preguntas_modelo.py build
   ```
7. **Importar fragmentos a una corrida de auditoría** (sin API):
   ```
   .venv/bin/python scripts/importar_fragmentos_ronda.py --ronda 02 --corrida 20261027-120000 [--dry-run]
   ```
   Escribe `docs/preguntas/modelo/_fragmentos/<corrida>/<Mxxx>.json`. Si algún P no resuelve a un M,
   no escribe nada y sale con exit != 0. Probar primero con `--dry-run`.
8. **Auditar y reportar:**
   ```
   ./run-auditoria.sh --auditar --corrida 20261027-120000
   ./run-auditoria.sh --reporte --corrida 20261027-120000
   ```
   Ver los auditables antes: `.venv/bin/python scripts/auditoria_preguntas.py listar-auditables --corrida <STAMP>`.
   `--dry-run` lista sin invocar `claude`. Resultado: `AUDITORIA.md` y `FALTANTES.md`.
9. **Hallazgos al pre-registro.** Lo que contradiga una expectativa se agrega como hallazgo fechado
   en `02-preregistro.md`. Los faltantes accionables van al backlog con `./run-auditoria.sh --capturar`
   (opt-in, nunca dentro de `--todo`).

## Reglas de dedup P → M (HANK-TECH-184)

- `P01..P24` de ronda 3 tienen el mismo texto que ronda 2: `preguntas_modelo.py build` **no** los
  agrega de nuevo (dedup por `hash_texto`); quedan representados por el M de ronda 2 literal, con su
  `origen` original, para comparar corridas directamente.
- `P25..P40` son texto nuevo y entran como M nuevos con `origen.tipo = "ronda3"`.
- `importar_fragmentos_ronda.py` resuelve P → M por `hash_texto`, **prefiriendo** `variante == "literal"`.

## Fuente de verdad vs derivado

| Fuente de verdad | Derivado (regenerable) |
|---|---|
| `Preguntas.docx`, `02-preguntas.md`, `02-preregistro.md` | `02-preguntas_fuente.txt` |
| `_fragmentos/literal/Pxx.json` (lo único que cuesta API) | `02-respuestas.md`, `_graficos/*.png`, `02-respuestas.docx`, `02-respuestas_docx.md` |
| `preguntas_modelo.json` (curado, HANK-ADR-024) | `PREGUNTAS_MODELO.md` |
| `modelo/_fragmentos/<corrida>/`, `auditoria.json` (solo lo escribe `auditoria_preguntas.py`) | `AUDITORIA.md`, `FALTANTES.md` |

## Costo esperado por etapa

| Etapa | Costo |
|---|---|
| 1, 2, 6 | Sin API (edición manual / determinista) |
| 3 `run_pregunta.py` | **API**: una pregunta por invocación; es la única etapa de la ronda que llama a la API (`--dry-run` = gratis) |
| 3 `simular_pregunta.py` | Suscripción (`claude -p`), **sin crédito de API** (HANK-ADR-043) |
| `comparar_rondas.py` | Sin API (lee fragmentos) |
| 4, 5, 7 | Sin API (leen fragmentos; 5 solo usa matplotlib y `pandoc`) |
| 8 `--auditar` | **API**: 1 voto del `auditor-respuestas` por pregunta auditable (más barato que el jurado de 3 votos; referencia de orden de magnitud en el README de auditoría, el costo real de una corrida completa está pendiente de medir) |
| 8 `--reporte` | Sin API |
