---
domain: tech
type: tech-ticket
---

# HANK-TECH-185 — Gráficos PNG desde la tool call + `02-respuestas.docx`

## Objetivo

Un documento Word con todas las respuestas de la ronda 3, cada una con su gráfico y explicación.

## Contexto

`answer_trace` (`src/chatbot/agent.py`) cierra la figura y el fragmento solo guarda las `calls`.
Las tools son deterministas: re-ejecutar la última call sin `error` del fragmento con `run_tool`
(ver `src/chatbot/charts`) sobre el mismo CSV reproduce el gráfico sin API y sin tocar el agente
(HANK-ADR-042). `pandoc` está instalado (`/opt/anaconda3/bin/pandoc`) y `python-docx` no: armar un
markdown intermedio con imágenes y convertirlo con `pandoc -o .docx` (sin dependencias nuevas).

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- HANK-TECH-183 (rutas y lectura de fragmentos de la ronda 02)

## Tareas

- [ ] `scripts/graficos_respuestas.py --ronda 02 [--solo-png] [--csv <path>]`:
      por cada fragmento con call exitosa → `02-preguntas/_graficos/Pxx.png` (dpi razonable, `plt.close`);
      sin call exitosa → sin PNG y nota "sin gráfico (status)".
- [ ] Ensamblar `02-respuestas_docx.md` (temporal o versionado) por categoría: pregunta, gráfico,
      explicación (reusar `preguntas_io.sanitize_explanation`), tool call resumida; y convertir a
      `02-preguntas/02-respuestas.docx` con pandoc (`--resource-path` al dir de gráficos).
- [ ] Si `pandoc` no está, generar el md y avisar (exit != 0 claro).
- [ ] `tests/test_graficos_respuestas.py`: con 2 fragmentos sintéticos y un CSV mini, genera PNG para el ok y omite el fallido; el md intermedio referencia las imágenes (pandoc mockeado o skip si no está).
- [ ] Entrada en CHANGELOG.md → [Sin publicar] → ### Added

## Precisiones de la revisión

- `run_tool(name, df, params)` vive en `src/chatbot/charts/registry.py` (exportado por `src/chatbot/charts/__init__.py`, igual que lo importa `agent.py`) y devuelve `(fig, summary)`; el agente le pasa `dict(tool_use.input)` sin transformar, que es exactamente `calls[i]["input"]` del fragmento → re-ejecutar es fiel.
- Call a re-ejecutar: la **última** de `calls` sin clave `error` (un `ChartError` deja `error` en la call). `status` posibles (`build_respuestas.STATUS_ENUM`): `ok`, `ok_sin_texto`, `no_tool`, `failed`, `error`; solo `ok`/`ok_sin_texto` tienen call exitosa.
- Backend `Agg` ya lo fija `src/chatbot/charts/style.py`; importar `chatbot.charts` antes de pyplot. Cerrar cada figura (`plt.close(fig)`).
- CSV por default: `chatbot.config.CSV_PATH` (lee `CSV_PATH` de `.env`; relativo a la raíz); `--csv` lo pisa. Cargar con `chatbot.data.load_csv`, una sola vez.
- `pandoc` 2.12 en `/opt/anaconda3/bin/pandoc`; localizarlo con `shutil.which("pandoc")`. Rutas de fragmentos/dir de la ronda: reusar lo que deje HANK-TECH-183 (`--ronda 02` → `docs/preguntas/02-preguntas/_fragmentos/literal/`), no duplicar constantes. Orden y categorías: `preguntas_io.parse(<02-preguntas.md>)`; explicación vía `preguntas_io.sanitize_explanation`.
- Salidas por default (las produce HANK-TECH-187 al correr, no este ticket): `docs/preguntas/02-preguntas/_graficos/Pxx.png`, `02-respuestas_docx.md` (intermedio) y `02-respuestas.docx`; el script acepta `--out-dir` para que los tests escriban en `tmp_path`.

## Criterios de aceptación

- Con fragmentos dry-run de ronda 02 el script corre punta a punta y genera un `.docx` que abre.
- `python3 -m pytest -q` verde. Ninguna llamada a la API.

## Fuera de alcance

Modificar `src/chatbot/**`; estilos Word a medida.

## Tickets relacionados

- Plan: `02-System/plans/HANK-PLAN-001_ronda3_preguntas_tasas_crecimiento.md` (origen: sesion:20261027-V01_ronda3_preguntas_tasas_crecimiento)
- ADR: HANK-ADR-041, HANK-ADR-042
- Depende de: HANK-TECH-183. Bloquea: HANK-TECH-186, HANK-TECH-187
