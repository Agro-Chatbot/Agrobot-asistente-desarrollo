#!/usr/bin/env python3
"""Compara dos rondas de preguntas (variante literal) pregunta por pregunta (HANK-TECH-200).

Lee `ROUNDS[r]["dir"]/_fragmentos/literal/Pxx.json` y escribe un Markdown con status, tool y
dataset de cada P en ambas rondas. Sin API.

Uso:
    .venv/bin/python scripts/comparar_rondas.py --base 02 --nueva 03 [--output FILE]
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import preguntas_io  # noqa: E402

NONE = "—"


def _last_ok_call(frag: dict) -> dict | None:
    for call in reversed(frag.get("calls") or []):
        if not call.get("error"):
            return call
    return None


def _resumen(frag: dict) -> dict:
    call = _last_ok_call(frag)
    return {
        "categoria": frag.get("categoria") or NONE,
        "status": frag.get("status") or NONE,
        "tool": call["name"] if call else NONE,
        "dataset": ((call.get("input") or {}).get("dataset") or "tasas") if call else NONE,
    }


def load_ronda(ronda: str) -> dict[str, dict]:
    d = preguntas_io.ROUNDS[ronda]["dir"] / "_fragmentos" / "literal"
    out = {}
    for path in d.glob("P*.json"):
        if preguntas_io._ID_NUM_RE.match(path.stem):
            out[path.stem] = _resumen(json.loads(path.read_text(encoding="utf-8")))
    return out


def _num(pid: str) -> int:
    return int(preguntas_io._ID_NUM_RE.match(pid).group(1))


def render(base: str, nueva: str, rb: dict, rn: dict) -> str:
    comunes = sorted(rb.keys() & rn.keys(), key=_num)
    totales = Counter()
    por_cat: dict[str, Counter] = {}
    filas = []
    for pid in comunes:
        b, n = rb[pid], rn[pid]
        cambios = []
        if b["status"] != n["status"]:
            cambios.append("status")
        if b["tool"] != n["tool"]:
            cambios.append("tool")
        if b["dataset"] != n["dataset"]:
            cambios.append("dataset")
        cat = n["categoria"]
        c = por_cat.setdefault(cat, Counter())
        c["total"] += 1
        if cambios:
            c["cambió"] += 1
        if b["status"] == "no_tool" and n["status"] == "ok":
            totales["no_tool→ok"] += 1
        if b["status"] == "ok" and n["status"] == "no_tool":
            totales["ok→no_tool"] += 1
        if b["tool"] != n["tool"]:
            totales["cambio de tool"] += 1
        if b["dataset"] != n["dataset"]:
            totales["cambio de dataset"] += 1
        filas.append(
            f"| {pid} | {cat} | {b['status']} | {n['status']} | {b['tool']} | {n['tool']} "
            f"| {b['dataset']} | {n['dataset']} | {', '.join(cambios) or 'no'} |"
        )

    L = [f"# Comparación ronda {base} vs ronda {nueva} (variante literal)", ""]
    L += [f"Preguntas comparadas: {len(comunes)}.", ""]
    L += ["## Totales", "", "| Métrica | Cantidad |", "|---|---|"]
    for k in ("no_tool→ok", "ok→no_tool", "cambio de tool", "cambio de dataset"):
        L.append(f"| {k} | {totales[k]} |")
    L += ["", "## Resumen por categoría", "", "| Categoría | Preguntas | Cambiaron |", "|---|---|---|"]
    for cat, c in por_cat.items():
        L.append(f"| {cat} | {c['total']} | {c['cambió']} |")
    L += ["", "## Detalle por pregunta", ""]
    L += [
        f"| P | Categoría | Status {base} | Status {nueva} | Tool {base} | Tool {nueva} "
        f"| Dataset {base} | Dataset {nueva} | Cambió |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    L += filas
    solo_b = sorted(rb.keys() - rn.keys(), key=_num)
    solo_n = sorted(rn.keys() - rb.keys(), key=_num)
    L += ["", "## Preguntas presentes en una sola ronda", ""]
    L.append(f"- Solo en {base}: {', '.join(solo_b) or 'ninguna'}")
    L.append(f"- Solo en {nueva}: {', '.join(solo_n) or 'ninguna'}")
    return "\n".join(L) + "\n"


def main(argv: list[str] | None = None) -> int:
    rounds = tuple(preguntas_io.ROUNDS)
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--base", required=True, choices=rounds)
    ap.add_argument("--nueva", required=True, choices=rounds)
    ap.add_argument("--output", type=Path, default=None)
    args = ap.parse_args(argv)

    out = args.output or (
        preguntas_io.ROUNDS[args.nueva]["dir"] / f"{args.nueva}-comparacion_vs_{args.base}.md"
    )
    md = render(args.base, args.nueva, load_ronda(args.base), load_ronda(args.nueva))
    out.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=out.parent, suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(md)
    os.replace(tmp, out)
    print(f"Escrito {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
