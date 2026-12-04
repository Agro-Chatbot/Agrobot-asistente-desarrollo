#!/usr/bin/env bash
# run-parallel.sh — ejecuta tickets en paralelo por olas, respetando el grafo de
# dependencias (campo depends_on en el registro) y serializando los escritos a
# config compartida (no hay git → sin aislamiento por worktree).
#
# Uso:
#   ./run-parallel.sh TECH-007 TECH-008 US-07   # lista explícita (una ola; con TICKET_PREFIX: COORD-TECH-007 ...)
#   ./run-parallel.sh --wave                    # computa y corre la ola actual
#   ./run-parallel.sh --auto                    # corre olas sucesivas hasta agotar
#   ./run-parallel.sh --auto <PREF>-TECH-a <PREF>-TECH-b   # universo explícito
#   ./run-parallel.sh --wave <PREF>-TECH-a      # ola acotada a esos IDs
#   ./run-parallel.sh --dry-run --wave          # muestra la ola sin lanzar nada
#   ./run-parallel.sh --dry-run US-08           # valida readiness de tickets puntuales
#
# Un ticket es "ejecutable" si status == ready y TODOS sus depends_on están done.
# Reutiliza run-ticket.sh como unidad de ejecución (coordinator → coder → reviewer).
#
# Config compartida: si el proyecto tiene archivos que varios tickets modifican
# (ej. .env, pyproject.toml), listalos vía la env var SHARED_FILES (lista separada
# por espacios) para el reconcile post-ola:
#   SHARED_FILES=".env pyproject.toml" ./run-parallel.sh --auto

set -euo pipefail
# Sin esto, el harness mata los subagentes en background a los 600 s (TECH-051).
export CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS="${CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS:-0}"

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REGISTRY="$REPO_ROOT/02-System/tickets.json"
MAX_PARALLEL="${MAX_PARALLEL:-5}"

export CONFIG_LOCK="$REPO_ROOT/.locks/config.lock"

# Archivos de config compartida vigilados por el reconcile post-ola. Vacío por
# default; se puede poblar por env (lista separada por espacios), relativos a REPO_ROOT.
if [[ -n "${SHARED_FILES:-}" ]]; then
  # shellcheck disable=SC2206
  SHARED_FILES=(${SHARED_FILES})
else
  SHARED_FILES=()
fi

# --- parseo de argumentos --------------------------------------------------
DRY_RUN=0
MODE="explicit"     # explicit | wave | auto
EXPLICIT=()
for arg in "$@"; do
  case "$arg" in
    --dry-run) DRY_RUN=1 ;;
    --wave)    MODE="wave" ;;
    --auto)    MODE="auto" ;;
    -h|--help)
      sed -n '2,22p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'
      exit 0 ;;
    -*)
      echo "Flag desconocido: $arg" >&2; exit 1 ;;
    *) EXPLICIT+=("$arg") ;;
  esac
done

if [[ "$MODE" == "explicit" && ${#EXPLICIT[@]} -eq 0 ]]; then
  echo "Uso: ./run-parallel.sh <IDs...> | --wave [IDs...] | --auto [IDs...]  [--dry-run]" >&2
  exit 1
fi

# --- helper: computa la ola ejecutable -------------------------------------
# Imprime en stdout los ticket IDs ejecutables (uno por línea).
# Imprime en stderr el detalle de skips y conflictos de scope.
# Args: <mode> [ids...]
compute_wave() {
  SHARED_FILES_ENV="${SHARED_FILES[*]:-}" python3 - "$REGISTRY" "$REPO_ROOT" "$1" "${@:2}" <<'PY'
import json, os, sys, re
from pathlib import Path

registry, repo_root, mode = sys.argv[1], sys.argv[2], sys.argv[3]
explicit = [t.upper() for t in sys.argv[4:]]

reg = json.load(open(registry))
by_id = {t["ticket_id"]: t for t in reg["tickets"]}

# IDs viejos sin prefijo: traducir vía id_map.json (ADR-035)
_mp = Path(registry).parent / "id_map.json"
if _mp.is_file():
    _idmap = json.load(open(_mp))
    explicit = [t if t in by_id else _idmap.get(t, t) for t in explicit]

def status(tid):
    t = by_id.get(tid)
    return t["status"] if t else None

# Candidatos segun modo
if mode == "explicit":
    candidates = explicit
else:  # wave / auto → todos los ready
    candidates = [t["ticket_id"] for t in reg["tickets"] if t["status"] == "ready"]
    outside = []
    if explicit:  # universo explícito: solo esos IDs; el resto de ready queda fuera
        universe = set(explicit)
        outside = [c for c in candidates if c not in universe]
        candidates = [c for c in candidates if c in universe]
    else:
        def origin_key(t):
            o = t.get("origen") or []
            ses = tuple(sorted(v for v in o if v.startswith("sesion:")))
            return ses or tuple(sorted(o)) or ("(sin origen)",)
        keys = sorted({origin_key(by_id[c]) for c in candidates})
        if len(keys) > 1:
            print("  aviso: ready de más de un origen: "
                  + "; ".join(", ".join(k) for k in keys)
                  + " (pasá los IDs del objetivo para acotar la corrida)", file=sys.stderr)

runnable, skipped = [], []
for tid in candidates:
    t = by_id.get(tid)
    if t is None:
        skipped.append((tid, "no existe en el registro")); continue
    if t["status"] != "ready":
        skipped.append((tid, f"status '{t['status']}' (no ready)")); continue
    deps = t.get("depends_on", [])
    pend = [d for d in deps if status(d) != "done"]
    if pend:
        skipped.append((tid, "dependencia no done: " + ", ".join(
            f"{d}[{status(d) or '??'}]" for d in pend))); continue
    runnable.append(tid)

# Chequeo best-effort de scope disjunto. Prioriza el campo opcional "writes"
# del registro (declaración autoritativa del ticket: si está presente, es la
# única fuente y no se escanea el cuerpo). Sin esa declaración, cae al escaneo
# heurístico de paths mencionados en el cuerpo del ticket (señal débil: puede
# ser solo una lectura o una cita, no necesariamente una escritura). Se
# ignoran los paths de config compartida (que se serializan vía flock).
# Cada path acumula la lista completa de reclamos (uno por ticket que lo
# toca) para poder comparar todos los pares entre sí, no solo contra el
# primero registrado — así dos declaraciones sobre el mismo path siempre se
# detectan como conflicto declarado sin importar en qué orden se procesen los
# tickets de la ola (TECH-022).
SHARED = set(os.environ.get("SHARED_FILES_ENV", "").split())
path_re = re.compile(r'(?:src|data|tests|scripts)/[\w./-]+\.\w+')
claims = {}  # path -> [(tid, declared), ...]
for tid in runnable:
    writes = by_id[tid].get("writes")
    if writes:
        paths, declared = set(writes), True
    else:
        body = ""
        p = by_id[tid].get("path")
        if p and (Path(repo_root) / p).exists():
            body = (Path(repo_root) / p).read_text(encoding="utf-8", errors="ignore")
        paths, declared = set(path_re.findall(body)), False
    for m in paths:
        if m in SHARED:
            continue
        claims.setdefault(m, []).append((tid, declared))

conflicts = []  # (path, tid_a, tid_b, declared_conflict)
for path, claimants in claims.items():
    for i in range(len(claimants)):
        for j in range(i + 1, len(claimants)):
            tid_a, declared_a = claimants[i]
            tid_b, declared_b = claimants[j]
            conflicts.append((path, tid_a, tid_b, declared_a and declared_b))

if mode != "explicit":
    for tid in outside:
        skipped.append((tid, "fuera del universo de esta corrida"))

for tid, reason in skipped:
    print(f"  skip {tid}: {reason}", file=sys.stderr)
for path, a, b, declared_conflict in conflicts:
    if declared_conflict:
        print(f"  ⚠ conflicto de scope declarado: {a} y {b} declaran {path}", file=sys.stderr)
    else:
        print(f"  ⚠ posible conflicto de scope (coincidencia en texto, no declarada): "
              f"{a} y {b} mencionan {path}", file=sys.stderr)

for tid in runnable:
    print(tid)
PY
}

# --- helper: puebla el array global WAVE (portable, sin mapfile/bash4) ------
# Args: <mode> [ids...] — reenviados a compute_wave.
read_into_wave() {
  WAVE=()
  while IFS= read -r _line; do
    [[ -n "$_line" ]] && WAVE+=("$_line")
  done < <(compute_wave "$@")
}

# --- helper: status de un ticket leído del registro ------------------------
ticket_status() {
  python3 -c "
import json, sys
reg = json.load(open(sys.argv[1]))
t = next((t for t in reg['tickets'] if t['ticket_id'] == sys.argv[2]), None)
print(t['status'] if t else '??')
" "$REGISTRY" "$1" 2>/dev/null || echo "??"
}

# --- helper: hash de un archivo (portable macOS/Linux) ---------------------
hash_file() {
  if [[ -f "$1" ]]; then shasum "$1" 2>/dev/null | awk '{print $1}'; else echo "-"; fi
}

# --- helper: corre una ola -------------------------------------------------
# Args: ticket IDs. Devuelve 0 siempre; el estado real queda en el registro.
run_wave() {
  local tickets=("$@")
  local ts; ts="$(date +%Y%m%d-%H%M%S)"
  local logdir="$REPO_ROOT/history/parallel"
  mkdir -p "$logdir" "$REPO_ROOT/.locks"

  # WAVE_ID identifica esta ola en history/runs.jsonl (mismo id para todos los tickets que la
  # componen). En --auto se le agrega el sufijo -N (número de ronda) vía WAVE_SUFFIX, seteado
  # por el caller antes de invocar run_wave — evita colisiones si dos rondas caen en el mismo
  # segundo.
  local wave_id="${ts}${WAVE_SUFFIX:-}"

  echo ""
  echo "=== Ola: ${tickets[*]} (max $MAX_PARALLEL en paralelo) — wave_id: $wave_id ==="

  # Snapshot de config compartida antes de la ola (reconcile).
  local before=()
  local sf
  for sf in "${SHARED_FILES[@]:-}"; do
    [[ -n "$sf" ]] && before+=("$(hash_file "$REPO_ROOT/$sf")")
  done

  # Lanzar en batches de MAX_PARALLEL (compatible con bash 3.2 de macOS).
  local i=0 total=${#tickets[@]}
  while [[ $i -lt $total ]]; do
    local pids=() ids=()
    local j=0
    while [[ $j -lt $MAX_PARALLEL && $i -lt $total ]]; do
      local tid="${tickets[$i]}"
      local log="$logdir/${tid}_${ts}.log"
      echo "  → lanzando $tid (log: history/parallel/${tid}_${ts}.log)"
      # CLAUDE_RUN_MODE / CLAUDE_WAVE_ID: run-ticket.sh los toma para etiquetar su línea en
      # history/runs.jsonl como parte de esta ola (ver cabecera de run-ticket.sh).
      ( CLAUDE_RUN_MODE="parallel" CLAUDE_WAVE_ID="$wave_id" "$REPO_ROOT/run-ticket.sh" "$tid" ) >"$log" 2>&1 &
      pids+=("$!"); ids+=("$tid")
      i=$((i+1)); j=$((j+1))
    done
    # Esperar el batch actual.
    local k=0
    for pid in "${pids[@]}"; do
      wait "$pid" || echo "  (proc de ${ids[$k]} terminó con código no-cero)"
      k=$((k+1))
    done
  done

  # Reporte de estado final leído del registro (run-ticket.sh ya lo actualizó).
  echo ""
  echo "  Resultado de la ola:"
  for tid in "${tickets[@]}"; do
    echo "    $tid → $(ticket_status "$tid")"
  done

  # Costo total de la ola: suma total_cost_usd de las líneas de history/runs.jsonl con este
  # wave_id (cada run-ticket.sh de la ola ya agregó la suya).
  local runs_manifest="$REPO_ROOT/history/runs.jsonl"
  if [[ -f "$runs_manifest" ]]; then
    python3 -c "
import json, sys
wave_id = sys.argv[1]
total = 0.0
seen = False
for line in open(sys.argv[2], encoding='utf-8'):
    line = line.strip()
    if not line:
        continue
    try:
        entry = json.loads(line)
    except Exception:
        continue
    if entry.get('wave_id') != wave_id:
        continue
    cost = entry.get('total_cost_usd')
    if isinstance(cost, (int, float)):
        total += cost
        seen = True
print(f'  Costo total de la ola: USD {total:.4f}' if seen else '  Costo total de la ola: sin datos de costo')
" "$wave_id" "$runs_manifest"
  fi

  # Reconcile de config compartida (solo si hay SHARED_FILES declarados).
  local n=${#SHARED_FILES[@]} idx=0 changed=()
  while [[ $idx -lt $n ]]; do
    local f="${SHARED_FILES[$idx]}"
    local after; after="$(hash_file "$REPO_ROOT/$f")"
    if [[ "${before[$idx]}" != "$after" ]]; then changed+=("$f"); fi
    idx=$((idx+1))
  done
  if [[ ${#changed[@]} -gt 0 && ${#tickets[@]} -gt 1 ]]; then
    echo ""
    echo "  ⚠ Config compartida modificada durante una ola de ${#tickets[@]} tickets:"
    printf '      - %s\n' "${changed[@]}"
    echo "    Revisá manualmente que los agregados de cada ticket estén todos presentes"
    echo "    y que no se hayan pisado secciones."
  fi
}

# --- main ------------------------------------------------------------------
if [[ "$MODE" == "explicit" ]]; then
  read_into_wave "explicit" "${EXPLICIT[@]}"
  if [[ "$DRY_RUN" == 1 ]]; then
    echo "Ola computada (explicit):"; printf '  %s\n' "${WAVE[@]:-(vacía)}"
    exit 0
  fi
  [[ ${#WAVE[@]} -eq 0 ]] && { echo "Ningún ticket ejecutable en la lista dada."; exit 0; }
  run_wave "${WAVE[@]}"
  exit 0
fi

if [[ "$MODE" == "wave" ]]; then
  read_into_wave "wave" ${EXPLICIT[@]+"${EXPLICIT[@]}"}
  if [[ "$DRY_RUN" == 1 ]]; then
    echo "Ola actual (ready con deps done):"; printf '  %s\n' "${WAVE[@]:-(vacía)}"
    exit 0
  fi
  [[ ${#WAVE[@]} -eq 0 ]] && { echo "No hay tickets ejecutables ahora."; exit 0; }
  run_wave "${WAVE[@]}"
  exit 0
fi

if [[ "$MODE" == "auto" ]]; then
  if [[ "$DRY_RUN" == 1 ]]; then
    echo "En --auto no se simulan olas futuras (dependen de resultados en vivo)."
    read_into_wave "wave" ${EXPLICIT[@]+"${EXPLICIT[@]}"}; echo "Ola actual:"; printf '  %s\n' "${WAVE[@]:-(vacía)}"
    exit 0
  fi
  round=0
  while true; do
    read_into_wave "wave" ${EXPLICIT[@]+"${EXPLICIT[@]}"}
    if [[ ${#WAVE[@]} -eq 0 ]]; then
      echo ""; echo "No quedan tickets ejecutables. Fin de --auto."; break
    fi
    round=$((round+1))
    echo ""; echo "########## AUTO — ola #$round ##########"
    WAVE_SUFFIX="-$round"
    run_wave "${WAVE[@]}"
    # Cortar si la ola no produjo ningún done nuevo (evita loop infinito por blocks).
    progress=0
    for tid in "${WAVE[@]}"; do
      [[ "$(ticket_status "$tid")" == "done" ]] && progress=1
    done
    if [[ $progress -eq 0 ]]; then
      echo ""; echo "La ola no produjo ningún 'done' — corto para evitar loop. Revisá los blocks."; break
    fi
  done
  exit 0
fi
