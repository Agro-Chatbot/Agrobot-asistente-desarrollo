---
domain: tech
type: decision
---

# HANK-ADR-028 — Layout del template: core sin UI, `examples/{streamlit,cli}`, Streamlit como extra opcional, CLI dentro del paquete

## Estado

`Aceptada`

(El estado vive en `02-System/decisions.json`; acá se refleja para lectura.)

## Fecha

2026-09-14

## Contexto

Hoy `app.py` vive en la raíz, `streamlit` es dependencia obligatoria y `ui_theme.py` (CSS de Streamlit)
está dentro del paquete core. No existe CLI; los scripts de auditoría invocan `answer_trace` a mano.

## Opciones consideradas

### Opción A — `app.py` en raíz y streamlit obligatorio (estado actual)

- Pros: sin cambios.
- Contras: el core arrastra la UI; no es agnóstico.

### Opción B — `src/chatbot/` puro + `examples/streamlit/` + CLI en `src/chatbot/cli.py`

- Pros: la CLI no agrega dependencias y la necesitan los scripts de auditoría; Streamlit pasa a
  `[project.optional-dependencies]`; el ejemplo lleva su `ui_theme.py` y `.streamlit/config.toml`.
- Contras: el ejemplo se corre con `cd examples/streamlit`.

### Opción C — CLI también como script suelto en `examples/`

- Pros: simetría con Streamlit.
- Contras: la CLI es parte del producto, no un ejemplo.

## Decisión

Opción B. `python -m chatbot ask|schema|tools`; `examples/streamlit/{app.py, ui_theme.py,
.streamlit/config.toml}`; `examples/cli/` documental. `init.py` sustituye `{{PROJECT_NAME}}` sin
renombrar el paquete `chatbot`; `config.PROJECT_ROOT = parents[2]` sigue válido.

## Consecuencias

- Positivas: core sin `streamlit`; segundo consumidor real del core.
- Deuda / costo asumido: `pip install -e ".[streamlit]"` para el ejemplo.
- Habilita: `evaluacion/` (HANK-ADR-030) sobre la CLI.

## Relacionadas

- Relacionada con: HANK-ADR-003, HANK-ADR-021, HANK-ADR-022, HANK-ADR-026, HANK-ADR-027; HANK-TECH-133, HANK-TECH-137, HANK-TECH-138, HANK-TECH-140, HANK-TECH-142.
