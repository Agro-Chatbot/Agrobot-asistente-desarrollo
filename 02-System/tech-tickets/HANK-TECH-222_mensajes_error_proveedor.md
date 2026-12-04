---
domain: tech
type: tech-ticket
discovered_from: sesion:20261204-V01_comparar_agrobot_vs_repo_daniel
---

# HANK-TECH-222 — Mensajes propios para errores del proveedor LLM

## Objetivo

Que el usuario vea un mensaje entendible cuando falla el proveedor del LLM, sea cual sea
(`LLM_PROVIDER`), y que el texto con `$` no se renderice como LaTeX.

## Contexto

Referencia de implementación: https://github.com/danielkolod/AgroBot-Hank (fork que ya lo resolvió): `src/chatbot/service.py` (`_provider_error_message`, `clean_text`).

## Prioridad

`P3 — Mejora futura`

## Dependencias

- Ninguna.

## Tareas

- [ ] En `service.ask`, mapear errores HTTP: 401/403 clave inválida, 404 modelo inexistente,
      429 límite de uso, 5xx servicio caído; vale para Anthropic y el adaptador OpenAI-compatible.
- [ ] `clean_text`: quitar `$...$` de la respuesta antes de mostrarla.
- [ ] Entrada en `CHANGELOG.md`.

## Criterios de aceptación

- Tests por código HTTP con el mensaje esperado, para ambos clientes.
- Una respuesta con `$...$` se muestra como texto plano.

## Fuera de alcance

- Reintentos automáticos ante 429/5xx.

## Tickets relacionados

- Ninguno.
