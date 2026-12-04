#!/usr/bin/env bash
# run-ticket.sh — ejecuta un ticket a través del agentic loop coordinator → coder → code-reviewer
#
# Uso:
#   ./run-ticket.sh TECH-010           # con TICKET_PREFIX=COORD: COORD-TECH-010
#   ./run-ticket.sh US-04
#   ./run-ticket.sh 04_explorar_materias
#
# El script busca el archivo del ticket en el repositorio y lo pasa al coordinator, que
# ejecuta el ciclo siguiendo el playbook de workflow_orchestrator (coder ↔ code-reviewer).
#
# Manifiesto de corridas (history/runs.jsonl): cada corrida headless (esta, o cada
# ticket lanzado por run-parallel.sh, o run-sanity.sh) agrega una línea JSON con su costo y
# modo de ejecución, vía scripts/append_run_manifest.py. Escritura serializada con flock sobre
# .locks/runs.lock (varias corridas en paralelo pueden terminar a la vez). Schema:
#
#   {
#     "run_id": "20260911-120000-1234",        // CLAUDE_RUN_ID si vino por env, si no autogenerado
#     "ticket_id": "TECH-034",                  // null para run-sanity.sh
#     "session_id": "…",                        // session_id del JSON crudo de claude
#     "mode": "ticket" | "parallel" | "sanity",
#     "wave_id": "20260911-120000",             // "" si no corrió dentro de una ola
#     "project": "mi-proyecto",
#     "project_root": "/ruta/al/proyecto",
#     "started_at": "2026-09-11T12:00:00-0300", // ISO 8601 con zona
#     "ended_at": "2026-09-11T12:08:56-0300",
#     "status": "done" | "blocked" | "unknown",
#     "is_error": false,
#     "terminal_reason": "…",
#     "total_cost_usd": 1.2402,
#     "num_turns": 13,
#     "duration_ms": 536000,
#     "duration_api_ms": 412000,
#     "model_usage": {
#       "claude-sonnet-5": {"input": 12000, "output": 3400, "cache_read": 8000,
#                            "cache_write": 500, "cost_usd": 1.2402}
#     },
#     "subagent_stats": {"spawned": 5, "completed": 5, "failed": 0,
#                         "by_type": {"coder": 3, "code-reviewer": 2}},
#     "history_file": "history/TECH-034_20260911-120000.json"
#   }

set -euo pipefail
# Sin esto, el harness mata los subagentes en background a los 600 s (TECH-051).
export CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS="${CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS:-0}"

TICKET_ID="${1:-}"

if [[ -z "$TICKET_ID" ]]; then
  echo "Uso: ./run-ticket.sh <ticket-id>"
  echo "Ejemplos: ./run-ticket.sh TECH-010  |  ./run-ticket.sh US-04  (con TICKET_PREFIX: COORD-TECH-010)"
  exit 1
fi

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REGISTRY="$REPO_ROOT/02-System/tickets.json"

# --- Integración GitHub (opt-in): branch-por-ticket + PR al completar ---
# GITHUB_ENABLED / GITHUB_REPO / GIT_DEFAULT_BRANCH salen del env de .claude/settings.json
# (los escribe init.py). Todo lo de GitHub es no-op si GITHUB_ENABLED != true.
SETTINGS="$REPO_ROOT/.claude/settings.json"
read_setting() {  # read_setting KEY  → valor de env.KEY en settings.json ('' si falta)
  python3 -c "import json,sys; print(json.load(open(sys.argv[1])).get('env',{}).get(sys.argv[2],''))" \
    "$SETTINGS" "$1" 2>/dev/null || true
}
GITHUB_ENABLED="$(read_setting GITHUB_ENABLED)"
GIT_DEFAULT_BRANCH="$(read_setting GIT_DEFAULT_BRANCH)"; GIT_DEFAULT_BRANCH="${GIT_DEFAULT_BRANCH:-main}"

github_on() {  # 0 si la integración está activa y hay repo git; !=0 si no
  [[ "$GITHUB_ENABLED" == "true" ]] && command -v git >/dev/null 2>&1 \
    && git -C "$REPO_ROOT" rev-parse --git-dir >/dev/null 2>&1     && [[ "$(cd "$(git -C "$REPO_ROOT" rev-parse --show-toplevel)" && pwd -P)" == "$(cd "$REPO_ROOT" && pwd -P)" ]]
  # Dentro del monorepo ~/Asistente (ADR-028) no hay branch/PR por ticket: un checkout cambiaría
  # la rama de todos los proyectos y los TECH-NNN se repiten entre proyectos. Commitea /salir.
}

open_pr_for_ticket() {  # commitea los cambios del loop en la branch del ticket y abre el PR
  github_on || return 0
  local branch title body repo token
  branch="${TICKET_BRANCH:-ticket/${TICKET_ID}}"
  title="$(sed -n 's/^# *//p' "$TICKET_PATH" | head -1)"
  [[ -z "$title" ]] && title="$TICKET_ID"

  git -C "$REPO_ROOT" add -A || return 0
  if git -C "$REPO_ROOT" diff --cached --quiet; then
    echo "GitHub: sin cambios para commitear; no se abre PR."
    return 0
  fi
  if git -C "$REPO_ROOT" config user.email >/dev/null 2>&1; then
    git -C "$REPO_ROOT" commit -m "$TICKET_ID: $title" >/dev/null 2>&1 \
      && echo "GitHub: commit en $branch" || { echo "GitHub: commit falló."; return 0; }
  else
    git -C "$REPO_ROOT" -c user.email=toolkit@local -c user.name="Toolkit Runner" \
      commit -m "$TICKET_ID: $title" >/dev/null 2>&1 \
      && echo "GitHub: commit en $branch" || { echo "GitHub: commit falló."; return 0; }
  fi

  body="PR automático para $TICKET_ID.

$(sed -n '1,40p' "$TICKET_PATH")"
  # Variables locales (.env, no versionado): GITHUB_TOKEN, etc. Se cargan recién acá —
  # perezosas, justo antes del push — para acotar la ventana en la que quedan exportadas
  # al entorno solo a este bloque, en vez de a todo el script (incluida la sesión larga
  # del loop agéntico que corrió antes). El token nunca se versiona ni se imprime.
  if [[ -f "$REPO_ROOT/.env" ]]; then
    set -a
    # shellcheck disable=SC1091
    . "$REPO_ROOT/.env"
    set +a
  fi
  # Nombre de la env var que guarda el token (GITHUB_TOKEN_VAR en settings.json; default GITHUB_TOKEN)
  local _tv _tok
  _tv="$(read_setting GITHUB_TOKEN_VAR)"; _tv="${_tv:-GITHUB_TOKEN}"
  if [[ ! "$_tv" =~ ^[A-Za-z_][A-Za-z0-9_]*$ ]]; then
    echo "GitHub: GITHUB_TOKEN_VAR inválido; se usa GITHUB_TOKEN."
    _tv="GITHUB_TOKEN"
  fi
  _tok="${!_tv:-}"
  [[ -z "$_tok" ]] && _tok="${GITHUB_TOKEN:-}"
  if command -v gh >/dev/null 2>&1; then
    # Token propio del repo (github_setup / ADR-025): gh y su credential helper priorizan
    # GH_TOKEN sobre el login global del keyring.
    [[ -n "$_tok" ]] && export GH_TOKEN="$_tok"
    git -C "$REPO_ROOT" push -u origin "$branch" >/dev/null 2>&1 || { echo "GitHub: push falló."; return 0; }
    gh pr create --head "$branch" --base "$GIT_DEFAULT_BRANCH" \
        --title "$TICKET_ID: $title" --body "$body" >/dev/null 2>&1 \
      && echo "GitHub: PR abierto para $TICKET_ID ($branch → $GIT_DEFAULT_BRANCH)" \
      || echo "GitHub: no se pudo abrir el PR (gh); la branch quedó pusheada."
  else
    repo="$(read_setting GITHUB_REPO)"; token="$_tok"
    if [[ -n "$repo" && -n "$token" ]]; then
      _askpass=$(mktemp)
      trap 'rm -f "$_askpass"' EXIT INT TERM
      chmod 700 "$_askpass"
      # El script GIT_ASKPASS lee el token resuelto de su entorno heredado (_GIT_PUSH_TOKEN; no va a disco)
      printf '#!/bin/sh\ncase "$1" in\n  Username*) echo "x-access-token" ;;\n  Password*) printf "%%s" "$_GIT_PUSH_TOKEN" ;;\nesac\n' > "$_askpass"
      _GIT_PUSH_TOKEN="$_tok" GIT_ASKPASS="$_askpass" \
        git -C "$REPO_ROOT" push -u "https://github.com/${repo}.git" "$branch" >/dev/null 2>&1 \
        && _exit=0 || _exit=$?
      rm -f "$_askpass"
      trap - EXIT INT TERM
      if [[ $_exit -eq 0 ]]; then
        echo "GitHub: push hecho (token). Abrí el PR manualmente ($branch → $GIT_DEFAULT_BRANCH)."
      else
        echo "GitHub: push falló (token)."
      fi
    else
      echo "GitHub: sin gh CLI ni $_tv — no se pushea ni se abre PR."
    fi
  fi
}

# Buscar el path, el status y el executor del ticket en el registro JSON centralizado
TICKET_PATH=""
TICKET_STATUS=""
TICKET_EXECUTOR=""
if [[ -f "$REGISTRY" ]]; then
  REGISTRY_OUTPUT=$(python3 -c "
import json, sys
reg = json.load(open(sys.argv[1]))
tid = sys.argv[2].upper()
t = next((t for t in reg['tickets'] if t['ticket_id'] == tid), None)
if t is None:
    # ID viejo sin prefijo: traducir vía id_map.json (ADR-035)
    import os
    mp = os.path.join(os.path.dirname(sys.argv[1]), 'id_map.json')
    if os.path.isfile(mp):
        tid = json.load(open(mp)).get(tid, tid)
        t = next((t for t in reg['tickets'] if t['ticket_id'] == tid), None)
if t:
    print(t['ticket_id'])
    print(t['path'])
    print(t.get('status', ''))
    print(t.get('executor', ''))
" "$REGISTRY" "$TICKET_ID" 2>/dev/null || true)
  RESOLVED_ID=$(echo "$REGISTRY_OUTPUT" | sed -n '1p' | tr -d '\r')
  if [[ -n "$RESOLVED_ID" && "$RESOLVED_ID" != "$(printf '%s' "$TICKET_ID" | tr a-z A-Z)" ]]; then
    echo "aviso: $TICKET_ID -> $RESOLVED_ID"
    TICKET_ID="$RESOLVED_ID"
  fi
  TICKET_PATH=$(echo "$REGISTRY_OUTPUT" | sed -n '2p')
  TICKET_STATUS=$(echo "$REGISTRY_OUTPUT" | sed -n '3p')
  TICKET_EXECUTOR=$(echo "$REGISTRY_OUTPUT" | sed -n '4p')
  if [[ -n "$TICKET_PATH" ]]; then
    TICKET_PATH="$REPO_ROOT/$TICKET_PATH"
    if [[ ! -f "$TICKET_PATH" ]]; then
      echo "Advertencia: path en registro no existe: $TICKET_PATH — buscando en filesystem..."
      TICKET_PATH=""
    fi
  fi
fi

# Fallback: buscar en el filesystem (mantiene compatibilidad con tickets no registrados)
# 1) por nombre de archivo
if [[ -z "$TICKET_PATH" ]]; then
  TICKET_PATH=$(find "$REPO_ROOT" \
    -not -path "*/node_modules/*" \
    -not -path "*/.git/*" \
    -name "*.md" \
    | grep -i "$TICKET_ID" \
    | head -1 || true)
fi

# 2) por encabezado del ticket (necesario para user stories sin prefijo US- en el nombre)
if [[ -z "$TICKET_PATH" ]]; then
  TICKET_PATH=$(grep -rli "^# ${TICKET_ID}" \
    "$REPO_ROOT/01-Stories" "$REPO_ROOT/02-System/tech-tickets" \
    --include="*.md" 2>/dev/null | head -1 || true)
fi

if [[ -z "$TICKET_PATH" ]]; then
  echo "Error: no se encontró un ticket que coincida con '$TICKET_ID'"
  echo "Tickets disponibles:"
  python3 -c "
import json, sys
reg = json.load(open(sys.argv[1]))
for t in reg['tickets']:
    print(f\"  {t['ticket_id']:12} [{t['status']:10}] {t['title']}\")
" "$REGISTRY" 2>/dev/null || find "$REPO_ROOT/01-Stories" "$REPO_ROOT/02-System/tech-tickets" \
    -name "*.md" -not -path "*/node_modules/*" \
    | sed "s|$REPO_ROOT/||" | sort
  exit 1
fi

echo "Ticket encontrado: $TICKET_PATH"

# Prehook: no arrancar el loop si el ticket ya está done o quedó blocked —
# en ese caso alguien debe revisar antes de reintentar.
if [[ "$TICKET_STATUS" == "done" || "$TICKET_STATUS" == "blocked" ]]; then
  echo "Error: $TICKET_ID tiene status '$TICKET_STATUS' en el registro — no se ejecuta."
  echo "Si corresponde reintentarlo, corregí el estado primero, por ejemplo:"
  echo "  python3 scripts/update_ticket_status.py $TICKET_ID pending"
  exit 1
fi

# Branch por ticket (opt-in). No-op si GitHub está deshabilitado o no hay repo git.
if github_on; then
  TICKET_BRANCH="ticket/${TICKET_ID}"
  if git -C "$REPO_ROOT" checkout -B "$TICKET_BRANCH" >/dev/null 2>&1; then
    echo "Branch de trabajo: $TICKET_BRANCH"
  else
    echo "Advertencia: no se pudo crear/cambiar a la branch $TICKET_BRANCH."
  fi
fi

echo "Iniciando agentic loop..."
echo ""

HISTORY_DIR="$REPO_ROOT/history"
mkdir -p "$HISTORY_DIR"
HISTORY_FILE="$HISTORY_DIR/${TICKET_ID}_$(date +%Y%m%d-%H%M%S).json"

# Modo de corrida para el manifiesto (history/runs.jsonl, ver cabecera). Si vinieron por
# env (lanzado desde run-parallel.sh) se respetan; si no, es una corrida de ticket suelto.
RUN_ID="${CLAUDE_RUN_ID:-$(date +%Y%m%d-%H%M%S)-$$}"
RUN_MODE="${CLAUDE_RUN_MODE:-ticket}"
WAVE_ID="${CLAUDE_WAVE_ID:-}"
STARTED_AT="$(date +%Y-%m-%dT%H:%M:%S%z)"

# Ejecutar el coordinator con el contenido del ticket.
# --name etiqueta la sesión con el ticket ID — aparece en el selector /resume
# y en el campo session de la telemetría de tokens.
# El output crudo (--output-format json) queda persistido en history/ además
# de imprimirse en la terminal.
# CLAUDE_HEADLESS_TICKET: lo lee .claude/hooks/close_session.py para no autoregistrar
# esta corrida como sesión en docs/sessions/ (el registro de la corrida es history/).
# CLAUDE_RUN_ID / CLAUDE_RUN_MODE / CLAUDE_WAVE_ID: quedan en el env del proceso claude para
# que los hooks (y el módulo de ingesta de telemetría) puedan etiquetar telemetría en vivo con
# el modo y la ola de esta corrida.
CLAUDE_HEADLESS_TICKET="$TICKET_ID" \
CLAUDE_RUN_ID="$RUN_ID" \
CLAUDE_RUN_MODE="$RUN_MODE" \
CLAUDE_WAVE_ID="$WAVE_ID" \
  claude \
  --agent coordinator \
  --name "ticket:${TICKET_ID}" \
  --output-format json \
  -p "Ejecutá este ticket siguiendo el playbook de workflow_orchestrator (implement → review → fix → done). Sostené el loop hasta DONE o BLOCKED.

$(if [[ -n "$TICKET_EXECUTOR" ]]; then echo "Executor: $TICKET_EXECUTOR"; echo ""; fi)$(cat "$TICKET_PATH")" \
  2> >(tee "${HISTORY_FILE%.json}.err" >&2) | tee "$HISTORY_FILE" || true

ENDED_AT="$(date +%Y-%m-%dT%H:%M:%S%z)"

echo ""
echo "Output guardado en: $HISTORY_FILE"

# Actualizar estado en el registro según el resultado del coordinator.
# Si la sesión se cortó por un error de infraestructura (is_error: true en el
# JSON de --output-format json, ej. corte de API o falta de crédito), el texto
# de "result" no contiene "DONE"/"BLOCKED" — se marca "blocked" con el motivo
# igual, en vez de dejar el registro desactualizado.
if [[ -f "$HISTORY_FILE" ]]; then
  STATUS_OUTPUT=$(python3 -c "
import json, sys, re, os
# Corte por el techo de espera en background: el aviso sale por stderr (TECH-051).
cut = 'Background tasks still running after'
err_path = sys.argv[2]
err = open(err_path, errors='replace').read() if os.path.exists(err_path) else ''
raw = open(sys.argv[1], errors='replace').read() if os.path.exists(sys.argv[1]) else ''
if cut in err or cut in raw:
    print('blocked')
    print('corte por techo de espera en background (TECH-051)')
    sys.exit(0)
try:
    d = json.load(open(sys.argv[1]))
    result = str(d.get('result', '') or '')
    if d.get('is_error'):
        parts = [
            str(d.get('terminal_reason', '') or ''),
            (f\"status {d['api_error_status']}\" if d.get('api_error_status') else ''),
            result,
        ]
        reason = ' — '.join(p for p in parts if p) or 'error desconocido'
        print('blocked')
        print(reason)
    else:
        matches = re.findall(r'(?im)^\s*\*\*(?:Status|Estado):\*\*\s*([A-Za-z_]+)', result)
        if matches:
            verdict = matches[-1].strip().lower()
            if verdict == 'done':
                print('done')
            elif verdict == 'blocked':
                print('blocked')
            else:
                print('unknown')
        else:
            print('unknown')
            print('Advertencia: no se encontró línea **Status:** en result', file=sys.stderr)
except Exception:
    print('unknown')
" "$HISTORY_FILE" "${HISTORY_FILE%.json}.err" 2>/dev/null)

  RESULT_STATUS=$(echo "$STATUS_OUTPUT" | sed -n '1p')
  REASON=$(echo "$STATUS_OUTPUT" | sed -n '2,$p')

  if [[ "$RESULT_STATUS" == "done" ]]; then
    python3 "$REPO_ROOT/scripts/update_ticket_status.py" "$TICKET_ID" "done" \
      && echo "Registro actualizado: $TICKET_ID → done" \
      || echo "Advertencia: no se pudo actualizar el registro JSON."
    open_pr_for_ticket  # opt-in: commit + PR si GITHUB_ENABLED; no-op si no
  elif [[ "$RESULT_STATUS" == "blocked" ]]; then
    if [[ -n "$REASON" ]]; then
      python3 "$REPO_ROOT/scripts/update_ticket_status.py" "$TICKET_ID" "blocked" "$REASON" \
        && echo "Registro actualizado: $TICKET_ID → blocked ($REASON)" \
        || echo "Advertencia: no se pudo actualizar el registro JSON."
    else
      python3 "$REPO_ROOT/scripts/update_ticket_status.py" "$TICKET_ID" "blocked" \
        && echo "Registro actualizado: $TICKET_ID → blocked" \
        || echo "Advertencia: no se pudo actualizar el registro JSON."
    fi
  else
    echo "Estado del coordinator no determinado — registro no modificado."
  fi

  # Manifiesto de corridas (history/runs.jsonl, ver cabecera del script) — costo, tokens por
  # modelo, turnos, duración y resultado de esta corrida. No bloquea el resultado del ticket si
  # falla: es telemetría, no el registro de estado del ticket.
  python3 "$REPO_ROOT/scripts/append_run_manifest.py" \
    --repo-root "$REPO_ROOT" \
    --history-file "$HISTORY_FILE" \
    --run-id "$RUN_ID" \
    --ticket-id "$TICKET_ID" \
    --mode "$RUN_MODE" \
    --wave-id "$WAVE_ID" \
    --started-at "$STARTED_AT" \
    --ended-at "$ENDED_AT" \
    --status "$RESULT_STATUS" \
    || echo "Advertencia: no se pudo actualizar el manifiesto de corridas (history/runs.jsonl)."
fi
