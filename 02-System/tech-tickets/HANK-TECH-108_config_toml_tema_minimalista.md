---
domain: tech
type: tech-ticket
discovered_from: docs/diseno/consolidado.md
cambio: CAMBIO-01
---

# HANK-TECH-108 — Crear `.streamlit/config.toml` con el tema minimalista

## Objetivo

Adoptar un tema claro propio (base `minimalista`) vía las 6 claves de `[theme]` habilitadas por HANK-ADR-021, reemplazando el rojo de marca default de Streamlit (`#FF4B4B`, sin relación con el dominio forrajero/ganadero) por la paleta casi monocroma elegida.

## Contexto

Decisiones de arquitectura: **HANK-ADR-021** (`02-System/decisions/HANK-ADR-021_superficie_visual_streamlit.md`,
superficie de personalización visual permitida: (1) `.streamlit/config.toml` `[theme]`; (2) un único
bloque CSS inyectado desde `src/chatbot/ui_theme.py` con las 56 custom properties del contrato de Sue
más reglas acotadas sobre selectores estables; (3) layout/widgets de `app.py`; (4) parámetros visuales
de matplotlib en `src/chatbot/charts.py` sin cambiar firmas, validaciones ni `summary` de las tools) y
**HANK-ADR-022** (`02-System/decisions/HANK-ADR-022_adopcion_estilo_minimalista_ui.md`: estilo base único
`minimalista`, sin overrides de otro estilo; tipo de página de referencia `app-interactiva`).

Fuente del cambio: bloque **CAMBIO-01** de `## Lista final de cambios` en `docs/diseno/consolidado.md`
(HANK-TECH-106). Los valores concretos (6 claves de `[theme]` y las 56 custom properties con sus valores
para `minimalista`) están en `## Anexo: config.toml y bloque CSS propuestos` del mismo documento;
usarlos tal cual, sin inventar tonos nuevos. Hoy no existe `.streamlit/` en el repo: la app usa el tema claro por defecto de Streamlit. Es el primer cambio de la serie; CAMBIO-02 (HANK-TECH-109) depende de él.

Selectores `data-testid` de Streamlit **1.63.0** verificados en `docs/diseno/00-estado-actual.md`; al
tocar uno, anotar en un comentario del CSS que puede cambiar entre versiones de Streamlit (HANK-ADR-021).

- **Origen:** REC-minimalista-01 (grupo G-07: REC-tecnologico-01, REC-empresarial-01, REC-empresarial-02, REC-editorial-01, REC-editorial-02, REC-elegante-01, REC-creativo-01, REC-brutalista-01).
- **Esfuerzo estimado:** S.
- **`writes`:** `.streamlit/config.toml`, `CHANGELOG.md`.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- Ninguna funcional ni de serialización: puede entrar en la primera ola.

## Tareas

1. Crear el directorio `.streamlit/` en la raíz del repo y el archivo `config.toml` con exactamente el bloque `[theme]` del Anexo de `consolidado.md` (6 claves: `base`, `primaryColor`, `backgroundColor`, `secondaryBackgroundColor`, `textColor`, `font`), sin otras secciones.
2. Verificar que `.streamlit/config.toml` no queda excluido por `.gitignore` (debe versionarse; solo `.env` y secretos quedan fuera).
3. Si es posible en el entorno, levantar `streamlit run app.py` y comprobar visualmente que el color primario ya no es el rojo `#FF4B4B`.
4. Correr `.venv/bin/pytest -q` y agregar la entrada en `CHANGELOG.md`.

## Reglas comunes

- Agregar la entrada de este ticket en `CHANGELOG.md` bajo `## [Sin publicar]` (categoría que
  corresponda), en una línea, con el id del ticket. Otros tickets corren en paralelo y también
  escriben `CHANGELOG.md`: editar con `Edit` insertando la línea, sin reescribir el archivo entero.
- No modificar archivos fuera de la lista `writes` registrada para este ticket en
  `02-System/tickets.json`.
- `TEST_CMD=.venv/bin/pytest -q`; `BUILD_CMD=python -m compileall src`. Ambos deben salir 0 al
  terminar.

## Criterios de aceptación

Copiados literalmente del bloque `CAMBIO-01` de `docs/diseno/consolidado.md`:

- `grep -c "^\[theme\]" .streamlit/config.toml` = 1; `grep -c "^primaryColor" .streamlit/config.toml` = 1; los 6 valores coinciden con el bloque `toml` del Anexo de este documento; `.venv/bin/pytest -q` sigue en verde (el archivo no afecta lógica de negocio).

Además:

- Entrada en `CHANGELOG.md` con `HANK-TECH-108`.

## Fuera de alcance

- Crear `src/chatbot/ui_theme.py` o tocar `app.py` (eso es CAMBIO-02 / HANK-TECH-109).
- Tocar `src/chatbot/agent.py`, `src/chatbot/llm.py` o `src/chatbot/data.py`.
- Cambiar firmas, validaciones o `summary` de las tools de graficado.
- Reemplazar Streamlit o agregar dependencias nuevas.

## Tickets relacionados

- Descubierto desde: HANK-TECH-107 (paso 2; `discovered_from: docs/diseno/consolidado.md`, bloque `CAMBIO-01`).
- Relacionado: HANK-ADR-021, HANK-ADR-022; HANK-TECH-106 (`consolidado.md`).
