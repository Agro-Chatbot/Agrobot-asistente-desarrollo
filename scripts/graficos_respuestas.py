#!/usr/bin/env python3
"""Regenera los gráficos de una ronda desde las tool calls de los fragmentos (sin API) y arma
`<ronda>-respuestas.docx` con pandoc (HANK-TECH-185, HANK-ADR-042).

Las tools de `chatbot.charts` son deterministas: re-ejecutar la última call sin `error` de cada
fragmento `ok`/`ok_sin_texto` sobre el mismo CSV reproduce el gráfico del agente.

Uso:
    .venv/bin/python scripts/graficos_respuestas.py --ronda 02
    .venv/bin/python scripts/graficos_respuestas.py --ronda 02 --solo-png
    .venv/bin/python scripts/graficos_respuestas.py --ronda 02 --csv data/otro.csv --out-dir /tmp/x

Si falta `pandoc` deja el markdown intermedio y termina con exit code 2.
"""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import preguntas_io  # noqa: E402
from build_respuestas import FragmentError, _load_fragment  # noqa: E402
from chatbot import config  # noqa: E402
from chatbot.charts import run_tool  # noqa: E402  (antes de pyplot: fija el backend Agg)
from chatbot.data import load_datasets  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

ROUNDS = preguntas_io.ROUNDS
VARIANT = "literal"
GRAFICOS_DIR = "_graficos"


def last_ok_call(frag: dict) -> dict | None:
    if frag["status"] not in ("ok", "ok_sin_texto"):
        return None
    for call in reversed(frag["calls"]):
        if not call.get("error"):
            return call
    return None


def render_png(df, call: dict, path: Path, dpi: int = 110) -> None:
    fig, _ = run_tool(call["name"], df, dict(call["input"]))
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(path, dpi=dpi, bbox_inches="tight")
    finally:
        plt.close(fig)


def build_png(preguntas, fragmentos_dir: Path, df, graficos_dir: Path) -> dict:
    """Devuelve {id: (fragmento|None, nota|None)}; escribe Pxx.png para cada call exitosa."""
    result = {}
    for p in preguntas:
        pid = p["id"]
        try:
            frag = _load_fragment(pid, VARIANT, fragmentos_dir)
        except FragmentError as e:
            result[pid] = (None, f"sin gráfico (fragmento no disponible: {e})")
            continue
        call = last_ok_call(frag)
        if call is None:
            result[pid] = (frag, f"sin gráfico ({frag['status']})")
            continue
        try:
            render_png(df, call, graficos_dir / f"{pid}.png")
        except Exception as e:  # ChartError u otro: no frena el resto de la ronda
            result[pid] = (frag, f"sin gráfico (falló la re-ejecución: {e})")
            continue
        result[pid] = (frag, None)
    return result

def build_markdown(preguntas, results: dict, title: str) -> str:
    lines = [f"# {title}", ""]
    if any(frag is not None and frag.get("modo") for frag, _ in results.values()):
        lines += ["> Respuestas simuladas con `claude -p` (HANK-ADR-043): no son una corrida "
                  "real contra la API.", ""]
    categoria = None
    for p in preguntas:
        pid = p["id"]
        frag, nota = results[pid]
        if p["categoria"] != categoria:
            categoria = p["categoria"]
            lines += [f"## {categoria}", ""]
        lines += [f"### {pid} — {p['texto']}", ""]
        if nota:
            lines += [f"_{nota}_", ""]
        else:
            lines += [f"![{pid}]({GRAFICOS_DIR}/{pid}.png)", ""]
        if frag is not None:
            expl = preguntas_io.sanitize_explanation(frag.get("explanation"))
            if expl:
                lines += [expl, ""]
            calls = frag["calls"]
            if calls:
                lines += ["**Llamada del agente:**", ""]
                lines += [preguntas_io.render_call(calls[-1]), ""]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--ronda", choices=tuple(ROUNDS), default="02")
    ap.add_argument("--solo-png", action="store_true", help="Solo PNG: no arma md ni docx.")
    ap.add_argument("--csv", type=Path, default=None, help="Default: chatbot.config.CSV_PATH.")
    ap.add_argument("--out-dir", type=Path, default=None, help="Default: dir de la ronda.")
    ap.add_argument("--fragmentos-dir", type=Path, default=None,
                    help="Default: <dir de la ronda>/_fragmentos.")
    ap.add_argument("--preguntas-md", type=Path, default=None,
                    help="Default: el .md de preguntas literal de la ronda.")
    args = ap.parse_args(argv)

    cfg = ROUNDS[args.ronda]
    out_dir = args.out_dir or cfg["dir"]
    fragmentos_dir = args.fragmentos_dir or cfg["dir"] / "_fragmentos"
    preguntas_md = args.preguntas_md or cfg["dir"] / cfg["sources"][VARIANT]

    preguntas = preguntas_io.parse(preguntas_md)
    df, _ = load_datasets(tasas_path=args.csv)
    results = build_png(preguntas, fragmentos_dir, df, out_dir / GRAFICOS_DIR)
    n_png = sum(1 for _, nota in results.values() if nota is None)
    print(f"PNG: {n_png}/{len(preguntas)} en {out_dir / GRAFICOS_DIR}")
    if args.solo_png:
        return 0

    stem = Path(cfg["output"]).stem
    md_path = out_dir / f"{stem}_docx.md"
    docx_path = out_dir / f"{stem}.docx"
    out_dir.mkdir(parents=True, exist_ok=True)
    md_path.write_text(build_markdown(preguntas, results, f"Respuestas — ronda {args.ronda}"),
                       encoding="utf-8")
    print(f"Markdown intermedio: {md_path}")

    pandoc = shutil.which("pandoc")
    if not pandoc:
        print("ERROR: pandoc no está instalado; se generó el markdown pero no el .docx.",
              file=sys.stderr)
        return 2
    proc = subprocess.run(
        [pandoc, str(md_path), "--resource-path", str(out_dir), "-o", str(docx_path)],
        capture_output=True, text=True,
    )
    if proc.returncode != 0:
        print(f"ERROR: pandoc falló: {proc.stderr.strip()}", file=sys.stderr)
        return 3
    print(f"Docx: {docx_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
