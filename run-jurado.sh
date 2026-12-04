#!/usr/bin/env bash
# run-jurado.sh — orquesta el jurado heterogéneo (HANK-ADR-017) sobre las preguntas ya
# respondidas del chatbot: invoca a data-analyst, code-reviewer y evaluador-dominio,
# recoge sus boletas, calcula el veredicto por mayoría y lo persiste en el registro.
#
# Uso:
#   ./run-jurado.sh                          # vota todas las respondidas y sin votos
#   ./run-jurado.sh --pregunta <id>          # vota (o revota) solo esa pregunta
#   ./run-jurado.sh --todas                  # revota todas las respondidas
#   ./run-jurado.sh --dry-run                # lista qué se votaría, sin invocar nada
#
# <id> tiene el formato <archivo-sin-extensión>:<número a 2 dígitos> (HANK-ADR-018), ej.
# 00-preguntas_ejemplo:20.
#
# El registro (docs/preguntas/validacion/validacion.json) y VALIDACION.md los mantiene
# exclusivamente scripts/validacion_preguntas.py (HANK-ADR-018) — este script nunca escribe el
# JSON a mano. Revotar una pregunta reemplaza sus tres votos, no los acumula.
#
# Un jurado que falla o devuelve una boleta ilegible queda registrado como voto "error" con
# el motivo, y la corrida sigue con los demás jurados/preguntas (mismo criterio que HANK-TECH-053).
#
# Patrón: espejo estructural de run-docs.sh (bash orquesta, invoca `claude` en modo no
# interactivo por agente, parsea el JSON de salida).

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$REPO_ROOT"

VP="$REPO_ROOT/scripts/validacion_preguntas.py"
HISTORY_DIR="$REPO_ROOT/history/jurado"
STAMP="$(date +%Y%m%d-%H%M%S)"

JUDGE_AGENTS=(data-analyst code-reviewer evaluador-dominio)

# --- Parseo de argumentos ----------------------------------------------------

PREGUNTA_ID=""
TODAS=false
DRY_RUN=false

while [[ $# -gt 0 ]]; do
  case "$1" in
    --pregunta)
      PREGUNTA_ID="${2:-}"
      if [[ -z "$PREGUNTA_ID" ]]; then
        echo "Error: --pregunta requiere un id, ej. --pregunta 00-preguntas_ejemplo:20" >&2
        exit 1
      fi
      shift 2
      ;;
    --todas)
      TODAS=true
      shift
      ;;
    --dry-run)
      DRY_RUN=true
      shift
      ;;
    -h|--help)
      sed -n '2,20p' "$0"
      exit 0
      ;;
    *)
      echo "Error: argumento desconocido: $1" >&2
      exit 1
      ;;
  esac
done

if [[ -n "$PREGUNTA_ID" && "$TODAS" == true ]]; then
  echo "Error: --pregunta y --todas son mutuamente excluyentes." >&2
  exit 1
fi

# --- Selección de preguntas a votar (delegada a validacion_preguntas.py) ----
# Portable: sin mapfile/readarray (bash 3.2 en macOS no los tiene, ver run-parallel.sh).

read_ids() {
  IDS=()
  while IFS= read -r _line; do
    [[ -n "$_line" ]] && IDS+=("$_line")
  done < <("$@")
}

IDS=()
if [[ -n "$PREGUNTA_ID" ]]; then
  if ! LISTADO="$(python3 "$VP" listar-votables --id "$PREGUNTA_ID" 2>&1)"; then
    echo "Error: $LISTADO" >&2
    exit 1
  fi
  IDS=("$LISTADO")
elif [[ "$TODAS" == true ]]; then
  read_ids python3 "$VP" listar-votables --todas
else
  read_ids python3 "$VP" listar-votables
fi

if [[ ${#IDS[@]} -eq 0 ]]; then
  echo "No hay preguntas para votar (nada respondida-y-sin-votos, o el filtro no matcheó nada)."
  exit 0
fi

if [[ "$DRY_RUN" == true ]]; then
  echo "Se votarían ${#IDS[@]} pregunta(s):"
  for id in "${IDS[@]}"; do
    echo "  $id → ${JUDGE_AGENTS[*]}"
  done
  echo ""
  echo "(dry-run: no se invocó ningún agente ni se escribió nada)"
  exit 0
fi

if ! command -v claude >/dev/null 2>&1; then
  echo "Error: no se encontró la CLI 'claude' en PATH — no se puede invocar a los jurados." >&2
  echo "Podés validar la selección con --dry-run sin la CLI." >&2
  exit 1
fi

mkdir -p "$HISTORY_DIR"

# --- Extracción de la boleta del output crudo de un juez ---------------------
#
# Boleta HANK-ADR-017: {"veredicto", "score", "dimension", "motivo"}. Si el output no es JSON
# válido, el agente reportó is_error, o la boleta tiene campos inválidos/ausentes, se
# devuelve un voto "error" con el motivo — nunca se aborta la corrida por esto.
extraer_boleta() {
  local raw_path="$1" agente="$2"
  python3 - "$raw_path" "$agente" <<'PYEOF'
import json
import re
import sys

raw_path, agente = sys.argv[1], sys.argv[2]


def error(motivo):
    print(json.dumps(
        {"agente": agente, "veredicto": "error", "score": None, "dimension": "error", "motivo": motivo[:300]},
        ensure_ascii=False,
    ))


try:
    content = open(raw_path, encoding="utf-8").read().strip()
except OSError as e:
    error(f"no se pudo leer el output crudo: {e}")
    sys.exit(0)

if not content:
    error("output vacío del agente")
    sys.exit(0)

try:
    data = json.loads(content)
except json.JSONDecodeError as e:
    error(f"output no es JSON válido (se esperaba --output-format json): {e}")
    sys.exit(0)

if data.get("is_error"):
    reason = data.get("terminal_reason") or (data.get("error") or {}).get("message") or "error de infraestructura"
    error(str(reason))
    sys.exit(0)

result = (data.get("result") or "").strip()
m = re.search(r"\{.*\}", result, re.DOTALL)
if not m:
    error("no se encontró una boleta JSON en la respuesta del agente")
    sys.exit(0)

try:
    boleta = json.loads(m.group(0))
except json.JSONDecodeError as e:
    error(f"boleta con JSON inválido: {e}")
    sys.exit(0)

veredicto = boleta.get("veredicto")
score = boleta.get("score")
dimension = boleta.get("dimension")
motivo = boleta.get("motivo")

if veredicto not in ("aprueba", "aprueba_con_reservas", "rechaza"):
    error(f"veredicto inválido o ausente en la boleta: {boleta!r}")
    sys.exit(0)
if not isinstance(score, int) or isinstance(score, bool) or not (1 <= score <= 5):
    error(f"score inválido o ausente en la boleta: {boleta!r}")
    sys.exit(0)
if not dimension or not motivo:
    error(f"dimension/motivo ausente en la boleta: {boleta!r}")
    sys.exit(0)

print(json.dumps(
    {"agente": agente, "veredicto": veredicto, "score": score, "dimension": dimension, "motivo": motivo},
    ensure_ascii=False,
))
PYEOF
}

# --- Loop principal: una pregunta a la vez ------------------------------------

VOTADAS=0
OMITIDAS=0

for id in "${IDS[@]}"; do
  echo "Votando $id ..."

  CTX="$(python3 "$VP" contexto "$id" 2>&1)" || {
    echo "  ERROR: no se pudo obtener el contexto de $id — se omite. ($CTX)" >&2
    OMITIDAS=$((OMITIDAS + 1))
    continue
  }

  PREGUNTA="$(python3 -c "import json,sys; print(json.loads(sys.argv[1])['pregunta'])" "$CTX")" || true
  TOOL_CALL_JSON="$(python3 -c "import json,sys; print(json.dumps(json.loads(sys.argv[1])['tool_call'], ensure_ascii=False, indent=2))" "$CTX")" || true
  RESPUESTA_TEXTO="$(python3 -c "import json,sys; print(json.loads(sys.argv[1])['respuesta_texto'] or '')" "$CTX")" || true

  if [[ -z "$RESPUESTA_TEXTO" ]]; then
    echo "  ERROR: $id no tiene una sección de respuesta en 00-preguntas_respondidas.md — se omite." >&2
    OMITIDAS=$((OMITIDAS + 1))
    continue
  fi

  # Contexto común a los tres jurados — reciben lo mismo, difieren en criterio (ver ticket).
  CONTEXTO_COMUN="Sos parte del jurado heterogéneo que define HANK-ADR-017 (02-System/decisions/HANK-ADR-017_jurado_agentes_validacion.md) para validar una respuesta que el chatbot forrajero/ganadero de este proyecto ya generó. No corregís nada, no generás una respuesta nueva y no modificás ningún archivo del proyecto: tu única tarea en esta invocación es emitir tu voto.

Pregunta que un usuario le hizo al chatbot:
$PREGUNTA

Tool call que el agente eligió para responder:
$TOOL_CALL_JSON

Sección completa de la respuesta (de docs/preguntas/00-preguntas_respondidas.md, incluye la tool call y el texto que el agente le devolvió al usuario):
---
$RESPUESTA_TEXTO
---"

  PROMPT_DATA_ANALYST="$CONTEXTO_COMUN

Tu criterio en este voto (dimension \"correctitud_datos\"): ¿el número o resultado que presenta la respuesta se sostiene en los datos? Evaluá si el cálculo/agregación es correcto para la tool y los parámetros elegidos, si hay error de doble conteo o de agregación, y si la muestra usada es representativa. No evalúes si la tool call es la más apropiada para la pregunta (eso lo vota otro jurado) ni si la respuesta le sirve a un productor (eso lo vota otro jurado) — solo si el número se sostiene estadísticamente. Si te ayuda, podés leer el dataset (data/) y src/chatbot/charts.py para entender cómo se calculó el resultado, pero no escribas ni edites ningún archivo en esta tarea: tu único producto es la boleta.

Formato de salida obligatorio: tu respuesta completa debe ser UNICAMENTE este JSON, sin texto antes ni después, sin bloques de código ni comillas invertidas alrededor:
{\"veredicto\": \"aprueba | aprueba_con_reservas | rechaza\", \"score\": 1, \"dimension\": \"correctitud_datos\", \"motivo\": \"una línea, concreta\"}"

  PROMPT_CODE_REVIEWER="$CONTEXTO_COMUN

Tu criterio en este voto (dimension \"validez_tool_call\"): ¿la tool call elegida (nombre + parámetros) es válida y apropiada según el schema de las tools disponibles en src/chatbot/charts.py (dict TOOLS), dado lo que pregunta el usuario? No evalúes si el número se sostiene en los datos (eso lo vota otro jurado) ni si la respuesta le sirve a un productor (eso lo vota otro jurado) — solo si la tool call fue la correcta. No modifiques ningún archivo en esta tarea: tu único producto es la boleta.

Formato de salida obligatorio: tu respuesta completa debe ser UNICAMENTE este JSON, sin texto antes ni después, sin bloques de código ni comillas invertidas alrededor:
{\"veredicto\": \"aprueba | aprueba_con_reservas | rechaza\", \"score\": 1, \"dimension\": \"validez_tool_call\", \"motivo\": \"una línea, concreta\"}"

  # evaluador-dominio ya define su propio formato de boleta y método en su agente — recibe
  # exactamente los tres elementos que su definición espera (pregunta, tool call, respuesta).
  PROMPT_EVALUADOR_DOMINIO="Pregunta que un usuario le hizo al chatbot:
$PREGUNTA

Tool call que el agente eligió para responder:
$TOOL_CALL_JSON

Respuesta del agente (sección completa de docs/preguntas/00-preguntas_respondidas.md):
$RESPUESTA_TEXTO"

  id_safe="${id//:/_}"
  RAW_DA="$(mktemp)"
  RAW_CR="$(mktemp)"
  RAW_ED="$(mktemp)"

  echo "  Invocando data-analyst, code-reviewer, evaluador-dominio ..."

  claude --agent data-analyst --name "jurado:${id}:data-analyst:${STAMP}" \
    --output-format json -p "$PROMPT_DATA_ANALYST" > "$RAW_DA" 2>&1 || true
  claude --agent code-reviewer --name "jurado:${id}:code-reviewer:${STAMP}" \
    --output-format json -p "$PROMPT_CODE_REVIEWER" > "$RAW_CR" 2>&1 || true
  claude --agent evaluador-dominio --name "jurado:${id}:evaluador-dominio:${STAMP}" \
    --output-format json -p "$PROMPT_EVALUADOR_DOMINIO" > "$RAW_ED" 2>&1 || true

  cp "$RAW_DA" "$HISTORY_DIR/${id_safe}_data-analyst_${STAMP}.json"
  cp "$RAW_CR" "$HISTORY_DIR/${id_safe}_code-reviewer_${STAMP}.json"
  cp "$RAW_ED" "$HISTORY_DIR/${id_safe}_evaluador-dominio_${STAMP}.json"

  BOLETA_DA="$(extraer_boleta "$RAW_DA" "data-analyst")"
  BOLETA_CR="$(extraer_boleta "$RAW_CR" "code-reviewer")"
  BOLETA_ED="$(extraer_boleta "$RAW_ED" "evaluador-dominio")"
  rm -f "$RAW_DA" "$RAW_CR" "$RAW_ED"

  PAYLOAD="$(python3 - "$BOLETA_DA" "$BOLETA_CR" "$BOLETA_ED" <<'PYEOF'
import json
import sys
from collections import Counter
from datetime import date

votos = [json.loads(x) for x in sys.argv[1:4]]

VEREDICTOS_REALES = {"aprueba", "aprueba_con_reservas", "rechaza"}

conteo = Counter(v["veredicto"] for v in votos)
errores = conteo.get("error", 0)
conteo_real = Counter(v["veredicto"] for v in votos if v["veredicto"] in VEREDICTOS_REALES)
top_real = max(conteo_real.values()) if conteo_real else 0
ganadores_real = [v for v, c in conteo_real.items() if c == top_real]
# La mayoría se calcula solo sobre votos reales (aprueba/aprueba_con_reservas/rechaza),
# nunca sobre "error" (HANK-TECH-079 iteración 1, hallazgo P2): un jurado que falla no puede
# ganar la votación. 3 votos reales solo admiten 3-0-0 (unánime), 2-1-0 (mayoría) o 1-1-1
# (empate a tres); con menos de 3 votos reales (uno o más jurados en error), además exigimos
# que los errores no igualen ni superen al veredicto real más votado — si lo hacen, el
# jurado quedó incompleto y no hay consenso real, así que se persiste "sin_consenso" (se
# reusa esa categoría ya soportada por compute_counters/_formato_veredicto_final en vez de
# dejar un estado nuevo invisible en los contadores).
if top_real >= 2 and len(ganadores_real) == 1 and errores < top_real:
    veredicto_final = ganadores_real[0]
else:
    veredicto_final = "sin_consenso"
conteo_str = "-".join(str(c) for c in sorted(conteo.values(), reverse=True))

payload = {
    "votos": votos,
    "veredicto_final": {
        # Clave "valor" (no "veredicto"): el script de "Validación esperada" de HANK-TECH-080
        # (02-System/tech-tickets/HANK-TECH-080_primera_votacion_jurado.md) ya indexa
        # p['veredicto_final']['valor'] literalmente. HANK-TECH-080 todavía no se ejecutó, pero
        # su texto es el contrato — mantener la clave en sync con él.
        "valor": veredicto_final,
        "conteo": conteo_str,
        "fecha": date.today().isoformat(),
    },
}
print(json.dumps(payload, ensure_ascii=False))
PYEOF
  )" || true

  if [[ -z "$PAYLOAD" ]]; then
    echo "  ERROR: no se pudo calcular el veredicto final para $id — voto no persistido." >&2
    OMITIDAS=$((OMITIDAS + 1))
    continue
  fi

  if echo "$PAYLOAD" | python3 "$VP" votar "$id"; then
    VOTADAS=$((VOTADAS + 1))
  else
    echo "  ERROR: no se pudo persistir el voto de $id." >&2
    OMITIDAS=$((OMITIDAS + 1))
  fi
done

echo ""
echo "Jurado: $VOTADAS pregunta(s) votada(s), $OMITIDAS omitida(s) por error."
echo "Outputs crudos en: $HISTORY_DIR/"

echo ""
echo "Regenerando VALIDACION.md ..."
python3 "$VP" render
