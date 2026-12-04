#!/usr/bin/env python3
"""Ensambla los fragmentos JSON de `_fragmentos/<variante>/<id>.json` (ver `run_pregunta.py`,
HANK-ADR-020) en `docs/preguntas/<ronda>-preguntas/<ronda>-respuestas.md` (ronda 01 por defecto), de forma determinista: no llama a
la API, solo lee, valida y renderiza.

Uso:
    .venv/bin/python scripts/build_respuestas.py                 # ensambla las 24 preguntas
    .venv/bin/python scripts/build_respuestas.py --only P01 P02  # solo algunas (prueba barata)
    .venv/bin/python scripts/build_respuestas.py --ronda 02      # tercera ronda (solo `literal`)

Valida cada fragmento (JSON parseable, claves requeridas, `status` dentro del enum) antes de
usarlo: que el archivo exista no alcanza, un JSON truncado también existe. Si falta o está
corrupto algún fragmento pedido, no escribe el documento: lista los IDs problemáticos y termina
con exit code 1.
"""

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import preguntas_io  # noqa: E402

ROUNDS = preguntas_io.ROUNDS

STATUS_ENUM = {"ok", "ok_sin_texto", "no_tool", "failed", "error"}
REQUIRED_KEYS = {
    "schema_version", "id", "variant", "query", "calls", "summary", "explanation", "status",
}


class FragmentError(Exception):
    """Fragmento ausente o corrupto. El mensaje siempre nombra el ID y la variante."""


def _load_fragment(pid: str, variant: str, fragmentos_dir: Path) -> dict:
    path = fragmentos_dir / variant / f"{pid}.json"
    if not path.exists():
        raise FragmentError(f"{pid}/{variant}: falta el fragmento ({path})")

    raw = path.read_text(encoding="utf-8")
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as e:
        raise FragmentError(f"{pid}/{variant}: JSON inválido/truncado en {path}: {e}") from e

    if not isinstance(data, dict):
        raise FragmentError(f"{pid}/{variant}: {path} no contiene un objeto JSON")

    faltantes = REQUIRED_KEYS - data.keys()
    if faltantes:
        raise FragmentError(f"{pid}/{variant}: faltan claves {sorted(faltantes)} en {path}")

    if data["status"] not in STATUS_ENUM:
        raise FragmentError(
            f"{pid}/{variant}: status {data['status']!r} fuera del enum "
            f"{sorted(STATUS_ENUM)} en {path}"
        )

    if data["id"] != pid or data["variant"] != variant:
        raise FragmentError(
            f"{pid}/{variant}: {path} declara id={data['id']!r} variant={data['variant']!r}"
        )

    return data


def build(
    ids: list[str],
    preguntas_por_id: dict[str, dict],
    fragmentos_dir: Path,
    variants: tuple[str, ...],
    preguntas_name: str = "preguntas",
) -> tuple[list[str], list[str]]:
    """Devuelve (líneas_del_cuerpo, errores). Nunca lanza: junta todos los errores para
    reportarlos juntos, en vez de fallar en el primero."""
    errores: list[str] = []
    body: list[str] = []

    for pid in ids:
        pregunta = preguntas_por_id.get(pid)
        if pregunta is None:
            errores.append(f"{pid}: no existe en {preguntas_name}")
            continue

        body.append(f"### {pid} — {pregunta['texto']}")
        body.append("")

        for variant in variants:
            try:
                fragment = _load_fragment(pid, variant, fragmentos_dir)
            except FragmentError as e:
                errores.append(str(e))
                continue
            body.append(f"#### {pid} — {variant}")
            body.append("")
            body.extend(preguntas_io.render_body(fragment).splitlines())
            body.append("")

    return body, errores


def _hay_modo(ids, fragmentos_dir: Path, variants) -> bool:
    for pid in ids:
        for variant in variants:
            try:
                data = json.loads((fragmentos_dir / variant / f"{pid}.json").read_text("utf-8"))
            except (OSError, ValueError):
                continue
            if isinstance(data, dict) and data.get("modo"):
                return True
    return False


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "--only", nargs="+", metavar="PNN", help="Ensamblar solo estos IDs (prueba barata)."
    )
    parser.add_argument("--ronda", choices=tuple(ROUNDS), default="01")
    parser.add_argument("--output", type=Path, default=None, help="Default: el de la ronda.")
    parser.add_argument(
        "--fragmentos-dir", type=Path, default=None,
        help="Default: <dir de la ronda>/_fragmentos.",
    )
    args = parser.parse_args(argv)

    cfg = ROUNDS[args.ronda]
    variants = cfg["variants"]
    preguntas_path = cfg["dir"] / cfg["sources"]["literal"]
    fragmentos_dir = args.fragmentos_dir or cfg["dir"] / "_fragmentos"
    output = args.output or cfg["dir"] / cfg["output"]

    preguntas = preguntas_io.parse(preguntas_path)
    preguntas_por_id = {p["id"]: p for p in preguntas}
    ids = args.only if args.only else [p["id"] for p in preguntas]

    body, errores = build(ids, preguntas_por_id, fragmentos_dir, variants, preguntas_path.name)

    if errores:
        print("No se pudo ensamblar el documento. IDs faltantes o corruptos:", file=sys.stderr)
        for e in errores:
            print(f"  - {e}", file=sys.stderr)
        return 1

    if args.ronda == "01":
        header = [
            "# Respuestas — segunda ronda de preguntas",
            "",
            "Documento **autogenerado** por `scripts/build_respuestas.py` a partir de los "
            "fragmentos JSON en `_fragmentos/<variante>/<id>.json` (ver `run_pregunta.py`, "
            "HANK-ADR-020). No llama a la API: solo lee, valida y renderiza.",
            "",
            "Cada pregunta tiene dos variantes: `literal` (tal como la formuló el productor) y "
            "`normalizada` (reescrita contra entidades reales del dataset, ver HANK-TECH-082 / "
            "HANK-ADR-019).",
            "",
            "- Regenerar: `.venv/bin/python scripts/build_respuestas.py`",
            "",
            "---",
            "",
        ]
    else:
        header = [
            f"# Respuestas — {cfg['titulo']}",
            "",
            "Documento **autogenerado** por `scripts/build_respuestas.py` a partir de los "
            "fragmentos JSON en `_fragmentos/<variante>/<id>.json` (ver `run_pregunta.py`, "
            "HANK-ADR-020). No llama a la API: solo lee, valida y renderiza.",
            "",
            "Cada pregunta tiene una sola variante: `literal` (tal como la formuló el "
            "productor, HANK-ADR-042).",
            "",
            f"- Regenerar: `.venv/bin/python scripts/build_respuestas.py --ronda {args.ronda}`",
            "",
            "---",
            "",
        ]
        if _hay_modo(ids, fragmentos_dir, variants):
            header[2:2] = [
                "> Respuestas simuladas con `claude -p` (HANK-ADR-043): no son una corrida "
                "real contra la API.",
                "",
            ]

    output.write_text("\n".join(header + body), encoding="utf-8")
    print(f"Escrito: {output} ({len(ids)} preguntas)", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
