#!/usr/bin/env bash
# run-auditoria.sh — orquesta el workflow end-to-end de auditoría de completitud (HANK-ADR-023,
# HANK-ADR-025) sobre el golden set de preguntas modelo: correr preguntas → auditar cada respuesta
# con el agente auditor-respuestas → sincronizar/agregar faltantes/renderizar.
#
# Uso:
#   ./run-auditoria.sh --correr --pendientes            # etapa 1: corre preguntas pendientes
#   ./run-auditoria.sh --correr --todas --corrida C      # etapa 1: corre todas, corrida puntual
#   ./run-auditoria.sh --correr --pregunta M007          # etapa 1: solo esa(s) pregunta(s)
#   ./run-auditoria.sh --auditar                         # etapa 2: audita la última corrida
#   ./run-auditoria.sh --reporte                         # etapa 3: sync + faltantes + render
#   ./run-auditoria.sh --todo                            # etapas 1+2+3 encadenadas
#   ./run-auditoria.sh --dry-run --todo                  # lista qué correría/auditaría, sin invocar nada
#   ./run-auditoria.sh --capturar                        # etapa 4 (opt-in): brief -> backlog-manager -> mapeo
#   ./run-auditoria.sh --dry-run --capturar              # imprime el brief, no invoca a backlog-manager
#
# Flags de selección de la etapa 1 (--correr): --todas | --pendientes | --pregunta <id>
# (repetible), combinables con --variante <V> y --categoria <X>. Se mapean 1:1 a
# scripts/run_modelo.py (HANK-TECH-127): --pregunta -> --id (repetible), el resto tal cual. Si no
# se pasa ninguna de las tres, se asume --pendientes.
#
# --corrida <STAMP>: corrida a usar en las etapas 2/3/4 (default: la última). `--correr` sin
# --corrida crea una corrida nueva (timestamp de esta invocación) y la propaga a las etapas
# siguientes dentro de la misma corrida de este script.
#
# El registro (docs/preguntas/auditoria/auditoria.json) y AUDITORIA.md/FALTANTES.md los
# mantiene exclusivamente scripts/auditoria_preguntas.py (HANK-ADR-023) — este script nunca escribe
# esos archivos a mano.
#
# Un error por pregunta en la etapa de auditoría queda contado como omitida, y la corrida
# sigue con las demás preguntas (mismo criterio que HANK-TECH-053/HANK-TECH-079/run-jurado.sh).
#
# --capturar (HANK-TECH-130, HANK-ADR-025): etapa explícita y opt-in — nunca se activa dentro de
# --todo. Genera el brief de faltantes sin ticket (`auditoria_preguntas.py brief-backlog`),
# invoca al agente `backlog-manager` para que cree/vincule tickets con dedup semántica, y
# persiste el mapeo resultante en `mapeo_tickets` (`extraer-mapeo` + `aplicar-mapeo`) antes de
# regenerar `faltantes`/`render`. Sin faltantes pendientes, no invoca al agente.
#
# Patrón: espejo estructural de run-jurado.sh (bash orquesta, invoca `claude` en modo no
# interactivo por pregunta, parsea el JSON de salida) — la extracción de boleta y el
# persistido se delegan a scripts/auditoria_preguntas.py en vez de un heredoc Python en bash.

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# Intérprete: los scripts del workflow necesitan Python >= 3.10 y las deps del venv
# (pandas/anthropic en run_modelo.py); el python3 del sistema puede ser más viejo.
PY="${PYTHON:-}"
if [[ -z "$PY" ]]; then
  if [[ -x "$REPO_ROOT/.venv/bin/python" ]]; then PY="$REPO_ROOT/.venv/bin/python"; else PY="python3"; fi
fi
cd "$REPO_ROOT"

AP="$REPO_ROOT/scripts/auditoria_preguntas.py"
PM="$REPO_ROOT/scripts/preguntas_modelo.py"
RM="$REPO_ROOT/scripts/run_modelo.py"
FRAGMENTOS_DIR="$REPO_ROOT/docs/preguntas/modelo/_fragmentos"
HISTORY_DIR="$REPO_ROOT/history/auditoria"
STAMP="$(date +%Y%m%d-%H%M%S)"

AGENTE_AUDITOR="auditor-respuestas"
AGENTE_BACKLOG="backlog-manager"

# --- Parseo de argumentos ----------------------------------------------------

CORRER=false
AUDITAR=false
REPORTE=false
CAPTURAR=false
DRY_RUN=false
CORRIDA=""
TODAS=false
PENDIENTES=false
PREGUNTA_IDS=()
VARIANTE=""
CATEGORIA=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --correr)
      CORRER=true
      shift
      ;;
    --auditar)
      AUDITAR=true
      shift
      ;;
    --reporte)
      REPORTE=true
      shift
      ;;
    --capturar)
      CAPTURAR=true
      shift
      ;;
    --todo)
      CORRER=true
      AUDITAR=true
      REPORTE=true
      shift
      ;;
    --corrida)
      CORRIDA="${2:-}"
      if [[ -z "$CORRIDA" ]]; then
        echo "Error: --corrida requiere un valor, ej. --corrida 20260914-161208" >&2
        exit 1
      fi
      shift 2
      ;;
    --pregunta)
      if [[ -z "${2:-}" ]]; then
        echo "Error: --pregunta requiere un id, ej. --pregunta M007" >&2
        exit 1
      fi
      PREGUNTA_IDS+=("$2")
      shift 2
      ;;
    --todas)
      TODAS=true
      shift
      ;;
    --pendientes)
      PENDIENTES=true
      shift
      ;;
    --variante)
      VARIANTE="${2:-}"
      if [[ -z "$VARIANTE" ]]; then
        echo "Error: --variante requiere un valor." >&2
        exit 1
      fi
      shift 2
      ;;
    --categoria)
      CATEGORIA="${2:-}"
      if [[ -z "$CATEGORIA" ]]; then
        echo "Error: --categoria requiere un valor." >&2
        exit 1
      fi
      shift 2
      ;;
    --dry-run)
      DRY_RUN=true
      shift
      ;;
    -h|--help)
      sed -n '2,42p' "$0"
      exit 0
      ;;
    *)
      echo "Error: argumento desconocido: $1" >&2
      exit 1
      ;;
  esac
done

if [[ ${#PREGUNTA_IDS[@]} -gt 0 && "$TODAS" == true ]]; then
  echo "Error: --pregunta y --todas son mutuamente excluyentes." >&2
  exit 1
fi

if [[ "$CORRER" == false && "$AUDITAR" == false && "$REPORTE" == false && "$CAPTURAR" == false ]]; then
  echo "Error: ninguna etapa seleccionada — usá --correr, --auditar, --reporte, --capturar o --todo." >&2
  exit 1
fi

# --- Resolución de la corrida a usar ------------------------------------------
#
# "Última corrida" = mayor nombre de directorio de docs/preguntas/modelo/_fragmentos/ que
# matchee ^[0-9]{8}-[0-9]{6}$ (mismo criterio que `sync` en scripts/auditoria_preguntas.py).
# `--correr` sin --corrida crea una corrida nueva a partir de STAMP (timestamp de esta
# invocación) y la propaga a las etapas siguientes; STAMP y CORRIDA son variables distintas
# en el resto del script (STAMP nombra los archivos crudos en history/, CORRIDA identifica la
# corrida en el registro).

resolve_corrida_default() {
  [[ -d "$FRAGMENTOS_DIR" ]] || return 1
  local best="" name
  for d in "$FRAGMENTOS_DIR"/*/; do
    [[ -d "$d" ]] || continue
    name="$(basename "$d")"
    [[ "$name" =~ ^[0-9]{8}-[0-9]{6}$ ]] || continue
    if [[ -z "$best" || "$name" > "$best" ]]; then
      best="$name"
    fi
  done
  [[ -n "$best" ]] || return 1
  printf '%s' "$best"
}

if [[ -z "$CORRIDA" ]]; then
  if [[ "$CORRER" == true && "$DRY_RUN" == false ]]; then
    CORRIDA="$STAMP"
  else
    CORRIDA="$(resolve_corrida_default || true)"
  fi
fi

# --- Portable: sin mapfile/readarray (bash 3.2 en macOS, ver run-parallel.sh) -

read_ids() {
  IDS=()
  while IFS= read -r _line; do
    [[ -n "$_line" ]] && IDS+=("$_line")
  done < <("$@")
}

# --- dry-run: solo lista qué se haría, no invoca nada -------------------------

if [[ "$DRY_RUN" == true ]]; then
  if [[ "$CORRER" == true ]]; then
    echo "Etapa 1 (correr) — candidatos del golden set:"
    LISTAR_ARGS=()
    [[ -n "$VARIANTE" ]] && LISTAR_ARGS+=(--variante "$VARIANTE")
    [[ -n "$CATEGORIA" ]] && LISTAR_ARGS+=(--categoria "$CATEGORIA")
    if [[ ${#LISTAR_ARGS[@]} -gt 0 ]]; then
      "$PY" "$PM" listar "${LISTAR_ARGS[@]}"
    else
      "$PY" "$PM" listar
    fi
    echo ""
  fi

  if [[ "$AUDITAR" == true ]]; then
    echo "Etapa 2 (auditar) — preguntas auditables:"
    if [[ -n "$CORRIDA" ]]; then
      "$PY" "$AP" listar-auditables --corrida "$CORRIDA"
    else
      echo "(sin corrida)"
    fi
    echo ""
  fi

  if [[ "$REPORTE" == true ]]; then
    echo "Etapa 3 (reporte) — sync + faltantes + render para corrida=${CORRIDA:-(sin corrida)}"
    echo ""
  fi

  if [[ "$CAPTURAR" == true ]]; then
    echo "Etapa 4 (capturar) — brief de faltantes para backlog-manager:"
    BRIEF_ARGS=()
    [[ -n "$CORRIDA" ]] && BRIEF_ARGS+=(--corrida "$CORRIDA")
    if [[ ${#BRIEF_ARGS[@]} -gt 0 ]]; then
      "$PY" "$AP" brief-backlog "${BRIEF_ARGS[@]}"
    else
      "$PY" "$AP" brief-backlog
    fi
    echo ""
  fi

  echo "(dry-run: no se invocó ningún agente ni se escribió nada)"
  exit 0
fi

# --- Etapa 1: correr --------------------------------------------------------

if [[ "$CORRER" == true ]]; then
  echo "Etapa 1: corriendo preguntas del golden set (corrida=$CORRIDA) ..."
  RUN_ARGS=(--corrida "$CORRIDA")
  if [[ ${#PREGUNTA_IDS[@]} -gt 0 ]]; then
    for id in "${PREGUNTA_IDS[@]}"; do
      RUN_ARGS+=(--id "$id")
    done
  elif [[ "$TODAS" == true ]]; then
    RUN_ARGS+=(--todas)
  elif [[ "$PENDIENTES" == true ]]; then
    RUN_ARGS+=(--pendientes)
  else
    RUN_ARGS+=(--pendientes)
  fi
  [[ -n "$VARIANTE" ]] && RUN_ARGS+=(--variante "$VARIANTE")
  [[ -n "$CATEGORIA" ]] && RUN_ARGS+=(--categoria "$CATEGORIA")

  "$PY" "$RM" "${RUN_ARGS[@]}" || true
  echo ""
fi

# --- Etapa 2: auditar --------------------------------------------------------

AUDITADAS=0
OMITIDAS=0

if [[ "$AUDITAR" == true ]]; then
  if [[ -z "$CORRIDA" ]]; then
    echo "Error: --auditar requiere una corrida y no hay ninguna disponible — corré --correr primero, o pasá --corrida." >&2
    exit 1
  fi

  echo "Etapa 2: sincronizando registro de auditoría para corrida=$CORRIDA ..."
  "$PY" "$AP" sync --corrida "$CORRIDA"

  read_ids "$PY" "$AP" listar-auditables --corrida "$CORRIDA"
  IDS_AUDITAR=()
  if [[ ${#IDS[@]} -gt 0 ]]; then
    IDS_AUDITAR=("${IDS[@]}")
  fi

  if [[ ${#IDS_AUDITAR[@]} -eq 0 ]]; then
    echo "No hay preguntas para auditar en la corrida $CORRIDA."
  else
    if ! command -v claude >/dev/null 2>&1; then
      echo "Error: no se encontró la CLI 'claude' en PATH — no se puede invocar al auditor." >&2
      echo "Podés validar la selección con --dry-run sin la CLI." >&2
      exit 1
    fi

    mkdir -p "$HISTORY_DIR/$CORRIDA"

    for id in "${IDS_AUDITAR[@]}"; do
      echo "Auditando $id ..."

      CTX="$("$PY" "$AP" contexto "$id" --corrida "$CORRIDA" 2>&1)" || {
        echo "  ERROR: no se pudo obtener el contexto de $id — se omite. ($CTX)" >&2
        OMITIDAS=$((OMITIDAS + 1))
        continue
      }

      PROMPT="$("$PY" -c "import json,sys; d=json.loads(sys.argv[1]); print('## Pregunta modelo'); print(json.dumps(d['pregunta_modelo'], ensure_ascii=False, indent=2)); print(); print('## Respuesta del chatbot'); print(json.dumps(d['respuesta'], ensure_ascii=False, indent=2))" "$CTX")" || {
        echo "  ERROR: no se pudo armar el prompt de $id — se omite." >&2
        OMITIDAS=$((OMITIDAS + 1))
        continue
      }

      RAW="$(mktemp)"
      claude --agent "$AGENTE_AUDITOR" --name "auditoria:${id}:${STAMP}" \
        --output-format json -p "$PROMPT" > "$RAW" 2>&1 || true

      cp "$RAW" "$HISTORY_DIR/$CORRIDA/${id}_auditor-respuestas_${STAMP}.json"

      BOLETA_JSON="$("$PY" "$AP" extraer-boleta "$RAW" --agente "$AGENTE_AUDITOR")"
      rm -f "$RAW"

      if echo "$BOLETA_JSON" | "$PY" "$AP" registrar "$id" --corrida "$CORRIDA"; then
        AUDITADAS=$((AUDITADAS + 1))
      else
        echo "  ERROR: no se pudo registrar la boleta de $id." >&2
        OMITIDAS=$((OMITIDAS + 1))
      fi
    done
  fi
  echo ""
fi

# --- Etapa 3: reporte (sync + faltantes + render) ----------------------------

if [[ "$REPORTE" == true ]]; then
  echo "Etapa 3: regenerando el registro de auditoría y los reportes ..."
  SYNC_ARGS=()
  [[ -n "$CORRIDA" ]] && SYNC_ARGS+=(--corrida "$CORRIDA")
  if [[ ${#SYNC_ARGS[@]} -gt 0 ]]; then
    "$PY" "$AP" sync "${SYNC_ARGS[@]}"
  else
    "$PY" "$AP" sync
  fi
  "$PY" "$AP" faltantes
  "$PY" "$AP" render
  echo ""
fi

# --- Etapa 4: capturar (opt-in, HANK-ADR-025) --------------------------------------
#
# Nunca se activa dentro de --todo (ver el case de --todo más arriba). Brief -> agente
# backlog-manager (crea/vincula tickets con dedup semántica) -> mapeo persistido en
# mapeo_tickets -> faltantes/render regenerados con los tickets recién vinculados.

CAPTURADAS=0

if [[ "$CAPTURAR" == true ]]; then
  echo "Etapa 4: generando el brief de faltantes para backlog-manager (corrida=${CORRIDA:-(sin corrida)}) ..."

  BRIEF_ARGS=()
  [[ -n "$CORRIDA" ]] && BRIEF_ARGS+=(--corrida "$CORRIDA")
  if [[ ${#BRIEF_ARGS[@]} -gt 0 ]]; then
    BRIEF="$("$PY" "$AP" brief-backlog "${BRIEF_ARGS[@]}")"
  else
    BRIEF="$("$PY" "$AP" brief-backlog)"
  fi

  if [[ "$BRIEF" == "sin faltantes pendientes" ]]; then
    echo "$BRIEF"
  else
    if ! command -v claude >/dev/null 2>&1; then
      echo "Error: no se encontró la CLI 'claude' en PATH — no se puede invocar a backlog-manager." >&2
      echo "Podés revisar el brief con --dry-run sin la CLI." >&2
      exit 1
    fi

    CORRIDA_CAPTURA="${CORRIDA:-sin-corrida}"
    mkdir -p "$HISTORY_DIR/$CORRIDA_CAPTURA"
    printf '%s\n' "$BRIEF" > "$HISTORY_DIR/$CORRIDA_CAPTURA/brief_${STAMP}.md"

    RAW="$(mktemp)"
    claude --agent "$AGENTE_BACKLOG" --name "auditoria:capturar:${STAMP}" \
      --output-format json -p "$BRIEF" > "$RAW" 2>&1 || true

    cp "$RAW" "$HISTORY_DIR/$CORRIDA_CAPTURA/capturar_${STAMP}.json"

    MAPEO_JSON="$("$PY" "$AP" extraer-mapeo "$RAW")"
    rm -f "$RAW"

    APLICAR_ARGS=()
    [[ -n "$CORRIDA" ]] && APLICAR_ARGS+=(--corrida "$CORRIDA")

    if [[ ${#APLICAR_ARGS[@]} -gt 0 ]]; then
      APLICAR_OK=0; echo "$MAPEO_JSON" | "$PY" "$AP" aplicar-mapeo "${APLICAR_ARGS[@]}" || APLICAR_OK=1
    else
      APLICAR_OK=0; echo "$MAPEO_JSON" | "$PY" "$AP" aplicar-mapeo || APLICAR_OK=1
    fi
    if [[ "$APLICAR_OK" -eq 0 ]]; then
      CAPTURADAS=1
    else
      echo "  ERROR: no se pudo aplicar el mapeo devuelto por backlog-manager." >&2
    fi

    "$PY" "$AP" faltantes
    "$PY" "$AP" render
  fi
  echo ""
fi

# --- Resumen final -------------------------------------------------------------

CORRIDA_MOSTRADA="${CORRIDA:-(sin corrida)}"
echo "Auditoría: $AUDITADAS auditada(s), $OMITIDAS omitida(s), corrida=$CORRIDA_MOSTRADA; ver docs/preguntas/auditoria/AUDITORIA.md y FALTANTES.md"
