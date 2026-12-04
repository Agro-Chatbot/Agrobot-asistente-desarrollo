#!/usr/bin/env python3
"""Importa los fragmentos de una ronda de preguntas (`<ronda>-preguntas/_fragmentos/literal/Pxx.json`,
generados por `run_pregunta.py`) a una corrida de auditoría
`docs/preguntas/modelo/_fragmentos/<corrida>/<Mxxx>.json`, sin llamar a la API (HANK-TECH-184).

P -> M se resuelve por `hash_texto` del texto de Pxx contra el golden set, prefiriendo
`variante == "literal"`. Si algún P no resuelve, no escribe nada y sale con exit != 0.

Uso:
    python3 scripts/importar_fragmentos_ronda.py --ronda 02 [--corrida YYYYMMDD-HHMMSS] [--dry-run]
"""

import argparse
import json
import os
import re
import sys
import tempfile
from datetime import datetime
from pathlib import Path

_SCRIPTS_DIR = str(Path(__file__).resolve().parent)
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

import preguntas_io as pio  # noqa: E402
import preguntas_modelo as pm  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parent.parent
MODELO_PATH = pm.REGISTRY_PATH
FRAGMENTOS_DIR = REPO_ROOT / "docs/preguntas/modelo/_fragmentos"
CORRIDA_RE = re.compile(r"^\d{8}-\d{6}$")
SCHEMA_VERSION = 1
TRACE_KEYS = ("calls", "summary", "explanation", "status", "model", "csv_rows", "traceback", "error_fatal", "modo")


def _rel(path):
    try:
        return str(Path(path).resolve().relative_to(REPO_ROOT))
    except ValueError:
        return str(path)


def resolver_mapeo(preguntas_p, golden):
    """Devuelve `({Pxx: entrada_M}, [Pxx sin resolver])`."""
    por_hash = {}
    for e in golden:
        previa = por_hash.get(e["hash_texto"])
        if previa is None or (previa["variante"] != "literal" and e["variante"] == "literal"):
            por_hash[e["hash_texto"]] = e
    mapeo, sin_resolver = {}, []
    for p in preguntas_p:
        entrada = por_hash.get(pm.hash_texto(p["texto"]))
        if entrada is None:
            sin_resolver.append(p["id"])
        else:
            mapeo[p["id"]] = entrada
    return mapeo, sin_resolver


def construir_fragmento(entrada, frag_p, corrida, importado_de):
    fragmento = {
        "schema_version": SCHEMA_VERSION,
        "id": entrada["id"],
        "grupo": entrada["grupo"],
        "variante": entrada["variante"],
        "corrida": corrida,
        "categoria": entrada["categoria"],
        "timestamp": frag_p.get("timestamp"),
        "duration_s": frag_p.get("duration_s"),
        "dry_run": frag_p.get("dry_run", False),
        "query": frag_p.get("query") or entrada["pregunta"],
    }
    for k in TRACE_KEYS:
        if k in frag_p:
            fragmento[k] = frag_p[k]
    fragmento["importado_de"] = importado_de
    return fragmento


def _write_fragment(fragmento, corrida_dir):
    corrida_dir.mkdir(parents=True, exist_ok=True)
    final_path = corrida_dir / f"{fragmento['id']}.json"
    fd, tmp_path = tempfile.mkstemp(prefix=f".{fragmento['id']}.", suffix=".tmp", dir=corrida_dir)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(fragmento, f, ensure_ascii=False, indent=2)
            f.write("\n")
        os.replace(tmp_path, final_path)
    except BaseException:
        Path(tmp_path).unlink(missing_ok=True)
        raise
    return final_path


def importar(ronda, corrida, dry_run=False, modelo_path=MODELO_PATH, fragmentos_dir=FRAGMENTOS_DIR, ronda_dir=None):
    cfg = pio.ROUNDS[ronda]
    ronda_dir = Path(ronda_dir) if ronda_dir else cfg["dir"]
    preguntas_p = pio.parse(ronda_dir / cfg["sources"]["literal"])
    golden = json.loads(Path(modelo_path).read_text(encoding="utf-8"))["preguntas"]
    mapeo, sin_resolver = resolver_mapeo(preguntas_p, golden)
    if sin_resolver:
        print(f"ERROR: sin M en el golden set para: {', '.join(sin_resolver)} (correr preguntas_modelo.py build).",
              file=sys.stderr)
        return 1

    frags_dir = ronda_dir / "_fragmentos" / "literal"
    faltan = [pid for pid in mapeo if not (frags_dir / f"{pid}.json").exists()]
    if faltan:
        print(f"ERROR: faltan fragmentos en {frags_dir}: {', '.join(faltan)}", file=sys.stderr)
        return 1

    fragmentos = []
    for pid, entrada in mapeo.items():
        path_p = frags_dir / f"{pid}.json"
        frag_p = json.loads(path_p.read_text(encoding="utf-8"))
        fragmentos.append(construir_fragmento(entrada, frag_p, corrida, _rel(path_p)))

    for f in fragmentos:
        origen = f["importado_de"]
        print(f"{Path(origen).stem} -> {f['id']}")
    if dry_run:
        print(f"dry-run: {len(fragmentos)} fragmentos, no se escribió nada.")
        return 0
    corrida_dir = Path(fragmentos_dir) / corrida
    for f in fragmentos:
        _write_fragment(f, corrida_dir)
    print(f"importados {len(fragmentos)} fragmentos en {corrida_dir}")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--ronda", required=True, choices=tuple(pio.ROUNDS))
    parser.add_argument("--corrida", default=None, help="YYYYMMDD-HHMMSS (default: ahora).")
    parser.add_argument("--dry-run", action="store_true", help="Lista el mapeo P->M sin escribir.")
    args = parser.parse_args()
    corrida = args.corrida or datetime.now().strftime("%Y%m%d-%H%M%S")
    if not CORRIDA_RE.match(corrida):
        parser.error(f"--corrida debe matchear ^\\d{{8}}-\\d{{6}}$, recibí {corrida!r}")
    sys.exit(importar(args.ronda, corrida, dry_run=args.dry_run))


if __name__ == "__main__":
    main()
