---
domain: tech
type: decision
status: done
---

# HANK-PLAN-001 — Ronda 3 de preguntas sobre `tasas_crecimiento_tapalqueii`

## Contexto

El usuario reemplazó el dataset: `data/tapalqueii.csv` pasó a `data/deprecated/` y la fuente nueva es
`data/tasas_crecimiento_tapalqueii.xlsx` (hoja `datos`, 176.121 filas, 2019-01-05..2026-08-21,
columnas `Fecha, Campo, Lote, Recurso, Kg MS ha/día, Superficie ha`; sin `CREA`). Los 32 campos
fueron renombrados a los nombres que usan los productores (Il Garda, Banchero, Bunge, Mis Hijos...),
así que las preguntas literales ahora apuntan a entidades reales. Las preguntas nuevas están en
`docs/preguntas/02-preguntas/Preguntas.docx`.

Objetivo: responder la ronda 3 con el agente real (una corrida aislada por pregunta), guardar las
respuestas con la estructura de `01-preguntas/`, generar un `.docx` con texto + gráfico de cada una,
auditar esa misma corrida con `auditor-respuestas` y dejar documentado el flujo
preguntas → respuestas → auditoría.

Decisiones cerradas con el usuario:
- **Set:** 40 preguntas (posiciones 1-48 del docx sin los títulos de categoría; 34 y 49 también son
  títulos). IDs `P01..P40`; `P01..P24` coinciden textualmente con `01-preguntas`.
- **Solo variante literal** (no normalizada): los campos ya existen con su nombre.
- **Una sola corrida + import:** las respuestas de `run_pregunta.py` se reutilizan para la auditoría
  (sin segunda tanda de API). Además, `.docx` con todas las respuestas y sus gráficos.
- **S-57** ("Evaluación de agente de las tandas").
- El agente es `src/chatbot` (idéntico funcionalmente a `../AgroBot-Hank_solution/src`: solo
  difieren prefijos de IDs en comentarios). Cada pregunta = un proceso `run_pregunta.py` propio, sin
  historial compartido.

## Gap

- No hay CSV del dataset nuevo (el venv no tiene `openpyxl`; se convierte con stdlib `zipfile`+XML).
- `run_pregunta.py` / `build_respuestas.py` están cableados a `01-preguntas`.
- `answer_trace` cierra la figura: no queda PNG. Se re-renderiza determinísticamente re-ejecutando
  la tool call registrada en el fragmento (`run_tool`, sin API, sin tocar el agente).
- El golden set (`preguntas_modelo.py build`) solo conoce ronda 1 y 2; la auditoría lee de
  `docs/preguntas/modelo/_fragmentos/<corrida>/M*.json`.

## Tickets

| ID | Título | P | depends_on | writes | Criterio |
|---|---|---|---|---|---|
| HANK-TECH-181 | Convertir xlsx a `data/tasas_crecimiento_tapalqueii.csv` y repuntar referencias | P1 | — | `scripts/xlsx_a_csv.py`, `tests/test_charts_filtros.py`, `scripts/eda_tapalqueii_adhoc.py` | CSV con 176.121 filas y 6 columnas; `load_csv`+`schema_summary` OK; `.env` `CSV_PATH` actualizado (local); tests verdes |
| HANK-TECH-182 | Estructura `02-preguntas/`: fuente, preguntas literales y pre-registro | P1 | 181 | `docs/preguntas/02-preguntas/02-preguntas_fuente.txt`, `02-preguntas.md`, `02-preregistro.md` | 40 IDs parseables por `preguntas_io`; cobertura contra el CSV nuevo; pre-registro escrito antes de la corrida |
| HANK-TECH-183 | Parametrizar `run_pregunta.py`/`build_respuestas.py` por ronda (`--ronda 01\|02`) | P1 | — | `scripts/run_pregunta.py`, `scripts/build_respuestas.py`, `scripts/preguntas_io.py`, `tests/test_preguntas_io.py` | Default `01` sin cambios; `--ronda 02` usa `02-preguntas/` y solo `literal`; `--dry-run` de ronda 02 funciona |
| HANK-TECH-184 | Ronda 3 en el golden set + import de fragmentos a una corrida de auditoría | P1 | 183 | `scripts/preguntas_modelo.py`, `scripts/importar_fragmentos_ronda.py`, `tests/test_preguntas_modelo.py` | `build` suma ronda 3 con dedup por hash (P01-P24 reusan los M de ronda 2 literal); el import genera `modelo/_fragmentos/<corrida>/M*.json` válidos para `listar-auditables` |
| HANK-TECH-185 | Gráficos PNG desde la tool call + `02-respuestas.docx` | P1 | 183 | `scripts/graficos_respuestas.py`, `tests/test_graficos_respuestas.py` | PNG por pregunta con tool call `ok` en `02-preguntas/_graficos/`; `.docx` vía `pandoc` (ya instalado) con pregunta, gráfico y explicación; sin deps nuevas |
| HANK-TECH-186 | Documentar el flujo preguntas → respuestas → auditoría | P2 | 183, 184, 185 | `docs/preguntas/FLUJO.md`, `docs/diagrams/flujo_preguntas.mmd` | Comandos reales por etapa + diagrama Mermaid; enlazado desde `auditoria/README.md` |
| HANK-TECH-187 | Corrida ronda 3: 40 respuestas, docx y auditoría | P1 | 181-186 | `docs/preguntas/02-preguntas/**`, `docs/preguntas/modelo/_fragmentos/<corrida>/`, `docs/preguntas/auditoria/*` | 40 fragmentos (1 proceso por pregunta); `02-respuestas.md` + `.docx`; 40 auditorías en `auditoria.json`; `AUDITORIA.md`/`FALTANTES.md` regenerados; hallazgos vs pre-registro anexados |

Cada ticket termina con su entrada en `CHANGELOG.md → [Sin publicar]`.

HANK-TECH-187 lo ejecuta **Main** (`--main-ids`): son ~40 llamadas al agente + ~40 `claude -p` del
auditor, con costo y duración que conviene supervisar; no es trabajo de coder.

## Olas

- Ola 1: 181, 183
- Ola 2: 182, 184, 185
- Ola 3: 186
- Main: 187 (después del paso 3, con confirmación de costo)

## ADRs

- **HANK-ADR-041** — Dataset `tasas_crecimiento_tapalqueii` reemplaza a `tapalqueii.csv` (campos renombrados, sin `CREA`; conversión stdlib).
- **HANK-ADR-042** — Ronda 3: solo literal, corrida única reutilizada por la auditoría vía import, gráficos re-renderizados desde la tool call.

## Arranque (al salir de plan mode)

- `git pull --ff-only --autostash` en `~/.claude` y `~/Asistente` (no se pudo en plan mode).
- Sesión `20261027-V01_ronda3_preguntas_tasas_crecimiento` (archivo + fila en índice) y
  `sesiones.py vincular S-57`.

## Backlog a capturar (fuera de alcance)

- Las entradas normalizadas de ronda 2 del golden set (`M022`, `M024`, ...) nombran campos que ya no
  existen; un `--todas` futuro las correría rotas. Ticket P3 para marcarlas obsoletas/huérfanas.

## Verificación

- `python3 -m pytest -q` (tests de 181/183/184/185).
- `run_pregunta.py --ronda 02 --id P01 --dry-run` y `build_respuestas.py --ronda 02`.
- Tras 187: 40 fragmentos en `02-preguntas/_fragmentos/literal/`, `02-respuestas.docx` abre con
  gráficos, `auditoria.json` con la corrida nueva y `AUDITORIA.md`/`FALTANTES.md` actualizados.
- Paso 5: tablero, botonera, trazabilidad.


Origen: sesion:20261027-V01_ronda3_preguntas_tasas_crecimiento (/construir 1-5), aprobado 2026-10-27.
