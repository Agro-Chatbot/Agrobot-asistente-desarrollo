---
domain: tech
type: tech-ticket
---

# HANK-TECH-215 — UI nueva "AgroBot": portada, accesos rápidos, FAQ y tema del fork

## Objetivo

Llevar la interfaz Streamlit al diseño del fork: portada con marca "AgroBot" y foto con degradé, caja de
preguntas blanca, accesos rápidos 2x2, preguntas frecuentes en un `st.popover`, avatares, cabecera
compacta y caja de preguntas fija una vez empezada la conversación, tablas anchas con scroll y expander
"Sobre los datos" con el aviso de que responde una IA.

## Contexto

Commits del fork `1965f21`, `f445d76`, `7d4ddd2`, `e65b953`, `ed5399a`, `2af419f`, `6a11040`;
código en `app.py`, `src/chatbot/ui_theme.py` (370 líneas: `THEME_CSS`, `fondo_css`, `brand_html`,
`headline_html`), `.streamlit/config.toml`, `static/` (`fondo.jpg`, `LEEME.md`) y `tests/test_app_ui.py`,
referencia en `/private/tmp/claude-501/-Users-mac-Asistente-04-Proyectos-Chatbot-Hank-agro/ee6f2568-232e-4e41-82f0-236a0b38faaf/scratchpad/fork/repo` (si no está: `gh repo clone danielkolod/AgroBot-Hank` en un directorio temporal). Construye sobre `service.py` (HANK-TECH-211). Plan HANK-PLAN-006.
Origen de `fondo.jpg`: el `LEEME.md` del fork pide una foto propia o con licencia libre, pero no dice de
dónde salió esta. Si no se confirma, no se copia: la app usa el degradé verde y `static/LEEME.md`
explica cómo poner una foto.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- HANK-TECH-211 (la UI se apoya en `service.ask`/`Reply`/`Dataset.caption`)

## Tareas

- [ ] `ui_theme.py`: portar tema, `fondo_css` (detecta `static/fondo.*`, si no hay foto usa el degradé),
      `brand_html`, `headline_html`.
- [ ] `app.py`: portada/chat como el fork; los ejemplos y accesos se adaptan a preguntas que nuestros
      datasets responden (tasas + precipitaciones); un click en un ejemplo o acceso lanza la pregunta.
- [ ] `.streamlit/config.toml` con el tema del fork (sin `port 5000` de Replit).
- [ ] `static/LEEME.md`; `fondo.jpg` solo si se confirma la licencia.
- [ ] `tests/test_app_ui.py` con `streamlit.testing.v1.AppTest` y `service` mockeado: portada sin
      historial, click en un acceso dispara `ask`, la caja de preguntas sigue después de la 1ra respuesta.
- [ ] Entrada en CHANGELOG.md → [Sin publicar] → ### Changed

## Criterios de aceptación

- `pytest -q tests/test_app_ui.py` pasa; la suite no suma fallos a los 3 previos.
- `streamlit run app.py` arranca sin errores con y sin `static/fondo.jpg`.
- `app.py` sigue sin importar `agent`/`charts`/`matplotlib` (HANK-TECH-211).

## Fuera de alcance

- Estilo de los gráficos (HANK-TECH-212). Despliegue (`.replit`, `iniciar.bat`).

## Tickets relacionados

- Depende de: HANK-TECH-211. Relacionado: HANK-TECH-212, HANK-ADR-021/022 (superficie visual y estilo).

## Precisiones de la revisión

- **Referencia del fork:** el clon del scratchpad de la sesión V17 puede no estar disponible para el coder.
  Si no está, `gh repo clone danielkolod/AgroBot-Hank <dir temporal>` (HEAD `e5f5240`). Archivos a
  portar: `src/chatbot/ui_theme.py` (370 líneas: `STATIC_DIR`, `FONDO_EXTENSIONES`, `THEME_CSS` con unos
  39 selectores `data-testid`/`st-key-*`, `fondo_css(oscuro)`, `_LOGO_SVG`, `brand_html(compact)`,
  `headline_html()`), `app.py` (156 líneas), `.streamlit/config.toml`, `static/LEEME.md` y
  `tests/test_app_ui.py` (4 tests).
- **Lo que hay hoy en el toolkit:** `ui_theme.py` tiene solo `THEME_CSS` (122 líneas, estilo
  minimalista de HANK-ADR-022). No existen `static/` ni `tests/test_app_ui.py`. `.streamlit/config.toml`
  tiene tema light y `[server] port = 8501`.
- **`config.toml`:** se toma el `[theme]` del fork (dark, `#1A3F2E`/`#235239`/`#E3A32E`) y
  `[server] enableStaticServing = true`, que hace falta para servir `/app/static/fondo.*`. Se conserva
  `port = 8501` con su comentario.
- **Foto de fondo:** la agregó Daniel en `e65b953` sin indicar origen ni licencia, así que **no se
  copia** y `static/fondo.jpg` no está en `writes`. `fondo_css()` ya devuelve `""` sin foto, y en ese caso
  se ve el degradé y el fondo `#1A3F2E` del tema. Se porta `static/LEEME.md` tal cual.
- **Adaptación a HANK-TECH-211:**
  - El fork bifurca por `dataset.mode == "sql"` (con `EJEMPLOS_SQL` y `EJEMPLOS_CSV`); nosotros no
    tenemos modo, así que va un solo set de ejemplos y accesos, siempre visibles.
  - El fork arma el historial como `[(q, reply.text)]`; acá se usa el formato que define HANK-TECH-211
    (dicts con `query`/`text`/`tool_call`, más `img_bytes` para redibujar).
  - El fork llama a `service.ask(query, dataset, history=...)`; se respeta la firma que deje 211.
  - `Dataset` va con `st.cache_resource`.
  - El render del `Reply` sigue la lógica del fork: `invalid` → `st.warning`, `error` → `st.error`, si
    hay `image_png` → `st.image` + texto.
- **Accesos rápidos:** las 4 preguntas del fork ("Balance forrajero", "Lluvias y clima",
  "Requerimientos", "Mis lotes") se responden con `tasas` + `precipitaciones`, así que se conservan. En
  PC el CSS del fork los oculta (`@media (min-width: 641px) .st-key-accesos {display:none}`); se
  mantiene así.
- **Tests:** Streamlit del `.venv` es 1.67.0, con `st.popover` y `streamlit.testing.v1.AppTest`
  disponibles. En `tests/test_app_ui.py` se mockean `service.ask` **y** `service.load_dataset`, porque la
  carga real tarda unos 8 s. Se portan los 4 tests del fork y se suma uno de acceso rápido: un click
  setea `pending_query` y dispara `ask`.
- **Decisión de arquitectura (para Main, no para el coder):** esta UI reemplaza el estilo minimalista
  de HANK-ADR-022 por una identidad de marca (que la ADR-022 explícitamente "bloquea"). Main registra
  una ADR que supersede a HANK-ADR-022 al cerrar el ticket. No es decisión del usuario: ya la tomó al
  aprobar HANK-PLAN-006.
