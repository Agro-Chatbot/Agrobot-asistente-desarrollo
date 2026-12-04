---
domain: tech
type: reference
proyecto: chatbot
---

# Captura y ejecución de los cambios visuales de `consolidado.md`

Trazabilidad de HANK-TECH-107: cada `CAMBIO-NN` de `docs/diseno/consolidado.md` → ticket → estado.
Estilo base adoptado: `minimalista` (HANK-ADR-022); superficie permitida: HANK-ADR-021.

| CAMBIO | Ticket | Título | Prioridad | depends_on | Status |
|---|---|---|---|---|---|
| CAMBIO-01 | HANK-TECH-108 | Crear `.streamlit/config.toml` con el tema minimalista | P1 | — | done |
| CAMBIO-02 | HANK-TECH-109 | Crear `src/chatbot/ui_theme.py` con las 56 variables del contrato e inyectarlo desde `app.py` | P1 | HANK-TECH-108 | done |
| CAMBIO-03 | HANK-TECH-110 | Paleta de gráficos accesible en `charts.py` (reemplazar `tab10`) | P1 | — | done |
| CAMBIO-04 | HANK-TECH-111 | Anillo de foco visible en el input del chat | P2 | HANK-TECH-109 | done |
| CAMBIO-05 | HANK-TECH-112 | Diferenciación visual entre turnos del historial de chat | P2 | HANK-TECH-109, HANK-TECH-111 | done |
| CAMBIO-06 | HANK-TECH-113 | Colores de aviso/error alineados a AA en `stAlert` | P1 | HANK-TECH-109, HANK-TECH-112 | done |
| CAMBIO-07 | HANK-TECH-114 | Jerarquía tipográfica del título del gráfico | P2 | HANK-TECH-110 | done |
| CAMBIO-08 | HANK-TECH-115 | Gráfico responsive (`use_container_width`) y `page_icon` del dominio | P2 | HANK-TECH-109 | done |
| CAMBIO-09 | HANK-TECH-116 | Tipografía monoespaciada acotada al caption del dataset | P3 | HANK-TECH-109, HANK-TECH-113 | done |

## Cómo se ejecutó

1. HANK-ADR-022 (`02-System/decisions/HANK-ADR-022_adopcion_estilo_minimalista_ui.md`) registrada antes de
   promover el primer ticket a `ready`.
2. `backlog-manager` capturó los 9 CAMBIO como HANK-TECH-108..116 (`discovered_from:
   docs/diseno/consolidado.md`, `cambio: CAMBIO-NN`, criterios copiados literalmente, `writes`
   acotado a los archivos de cada bloque + `CHANGELOG.md`).
3. Refinamiento a `ready` por Main. A las dependencias funcionales del consolidado se sumaron
   dependencias de **serialización de escritura**, para que ningún par de tickets de una misma
   ola tocara el mismo archivo: `app.py` (HANK-TECH-115 tras HANK-TECH-109), `ui_theme.py` (cadena
   HANK-TECH-109 → 111 → 112 → 113 → 116), `charts.py` (HANK-TECH-114 tras HANK-TECH-110). La única duda abierta
   (selector de warning/error en `stAlert`) se resolvió inspeccionando el paquete instalado:
   `data-testid="stAlertContent{Warning|Error}"`, construido en runtime.
4. `SHARED_FILES="CHANGELOG.md" ./run-parallel.sh --auto`: 6 olas — {108, 110}, {109, 114},
   {111, 115}, {112}, {113}, {116}. 9/9 `done` a la primera, sin `blocked`. Costo LLM
   ≈ USD 7.4 (history/HANK-TECH-108..116). Un commit por ticket (`77798fe`..`8ed1a28`).

## Verificación

- `.venv/bin/pytest -q`: 104 passed.
- `python -m compileall src`: OK.
- `.streamlit/config.toml` (6 claves `[theme]`, tema `minimalista`) y `src/chatbot/ui_theme.py`
  (56 custom properties + reglas de HANK-TECH-111/112/113/116) existen; `app.py` importa
  `ui_theme`, inyecta `THEME_CSS` tras `set_page_config`, usa `page_icon` y
  `use_container_width=True`.
- Gráficos renderizados directo con las tools (`bar_chart` por `Estacion`, `line_chart` por
  `Fecha`): paleta propia (sin `tab10`), fondo blanco, título "Promedio de … por …" en negrita
  y mayor tamaño que los ejes.
- `CHANGELOG.md`: una entrada por ticket (HANK-TECH-108..116) bajo `## [Sin publicar]`; el reconcile
  post-ola no pisó ninguna.
- Revisión visual en Streamlit (`streamlit run app.py`, `http://localhost:8501`): la app levanta
  (`/_stcore/health` = ok) con el tema aplicado. La inspección con una pregunta de ejemplo
  contra la API queda a cargo del usuario (sin navegador disponible desde el agente en esta
  sesión).

## Pendiente conocido

- Los selectores `data-testid` del CSS inyectado están verificados para Streamlit 1.63.0; una
  actualización del paquete puede romperlos (documentado en cada regla de `ui_theme.py`).
- La etiqueta del eje Y sigue siendo `mean(Kg MS ha/día)` (formato de `summary`/label fuera del
  alcance de CAMBIO-07, que solo tocó el título).
- Lo descartado en `consolidado.md` (`## Descartado`) no se capturó; `G-12` (mantener los
  ejemplos visibles tras la primera pregunta) es candidato a ticket futuro si se prioriza.
- Brecha del catálogo de Sue (sin tipo `chat`): capturada en el backlog de Sue como `HANK-TECH-065`
  (`sue_generadora_de_paginas_web/02-System/tech-tickets/HANK-TECH-065_tipo_chat.md`, `not_ready`:
  decisión abierta sobre el starter).
