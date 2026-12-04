---
alias: 20261121-V15_local_command_caveat_the_command
session_id: cd729dd9-c058-4704-a0e4-393fc0f2e15e
fecha_fin: 2026-11-21 18:35 ART
estado: cerrada
descripcion: Prueba local de la app Streamlit; bloqueada por API key inválida (401) en .env
origen: interactiva
domain: sessions
type: session
---

## Retomar

```bash
cd ~/Asistente/04-Proyectos/Chatbot-Hank_agro
claude --resume cd729dd9-c058-4704-a0e4-393fc0f2e15e
```

## Objetivo

Probar la solución en local (`streamlit run app.py`) con una API key de Anthropic válida.

> Bitácora autogenerada automáticamente (sesión en curso).

## Decisiones principales

## Trabajo realizado

- Entorno verificado — `.venv` importa streamlit/anthropic/duckdb; `.env` tiene `ANTHROPIC_API_KEY`, `LLM_MODEL`, `CSV_PATH`; repos `~/.claude` y `~/Asistente` al día (`pull --ff-only`).
- Diagnóstico del 401 `invalid x-api-key` de la app — chequeo de la key con `messages.count_tokens` (no gasta crédito) leyendo `.env` vía `dotenv_values`, sin variable de shell que la pise (`config.py` hace `load_dotenv` de `.env` del proyecto).
- Causa identificada — la key cargada empieza con `sk-ant-usr-` (token de usuario/sesión, 424 chars tras el cambio de las 17:51), no una API key de Console (`sk-ant-api03-`, ~108 chars).
- Comando entregado para cargar la key sin exponerla en la conversación — `read -s` + `sed -i ''` sobre la línea `ANTHROPIC_API_KEY=` del `.env`, con chequeo de prefijo.

## Pendientes al cerrar

- App sin probar end-to-end: falta key válida.
- 3 procesos `streamlit run` quedaron corriendo (PIDs 1756, 3236, 4205).

## Próximos pasos

- Crear key en https://console.anthropic.com/settings/keys (prefijo `sk-ant-api03-`), cargarla en `.env`, verificar con `count_tokens`, `pkill -f "streamlit run"` y relanzar `.venv/bin/streamlit run app.py`.

## Archivos relevantes

## Tickets relacionados

## Blockers

- API key inválida en `.env` (tipo `sk-ant-usr-`, no aceptada por la API).
