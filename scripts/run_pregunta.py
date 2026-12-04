#!/usr/bin/env python3
"""Corre UNA pregunta de la segunda ronda (HANK-TECH-081/082) contra el agente y escribe su
resultado como fragmento JSON en
`docs/preguntas/<ronda>-preguntas/_fragmentos/<variante>/<id>.json` (ronda 01 por defecto).

Separa correr (caro: llamadas a la API) de ensamblar (gratis: ver `build_respuestas.py`) —
ver HANK-ADR-020. El fragmento se escribe de forma atómica (`.tmp` + `os.replace`).

Uso:
    .venv/bin/python scripts/run_pregunta.py --id P07 --variant both
    .venv/bin/python scripts/run_pregunta.py --id P07 --variant literal
    .venv/bin/python scripts/run_pregunta.py --id P07 --variant both --dry-run
    .venv/bin/python scripts/run_pregunta.py --ronda 02 --id P01 --variant literal

`--ronda 02` (tercera ronda, HANK-ADR-042) solo tiene la variante `literal`: `--variant both` la
reduce a `literal` y `--variant normalizada` es un error.

`--dry-run` no llama a la API: escribe un fragmento sintético cuya `explanation` es un
payload adversario (heading, separador `---` suelto, bloque de backticks) para poder probar
`build_respuestas.py` a costo cero.

Exit code != 0 solo si no se pudo escribir el fragmento. Una excepción de `answer_trace`
(incluida la primera llamada a la API, que sí puede lanzar — ver HANK-ADR-020) se captura y el
fragmento se escribe igual, con `status: "error"`: "falta el fragmento" siempre significa "el
proceso murió", nunca "la API falló".
"""

import argparse
import json
import os
import sys
import tempfile
import time
import traceback
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import preguntas_io  # noqa: E402
from chatbot import config  # noqa: E402
from chatbot.agent import answer_trace  # noqa: E402
from chatbot.data import load_datasets  # noqa: E402

SCHEMA_VERSION = 1
ROUNDS = preguntas_io.ROUNDS

# Payload adversario para --dry-run: heading, separador suelto y bloque de backticks propios,
# para ejercitar el sanitizado de `preguntas_io.sanitize_explanation` sin gastar API.
ADVERSARIAL_EXPLANATION = (
    "## Heading espurio dentro de la explicación\n"
    "\n"
    "Un separador suelto a continuación:\n"
    "\n"
    "---\n"
    "\n"
    "Y un bloque de código con backticks:\n"
    "\n"
    "```python\n"
    "print('esto no debería romper el markdown ensamblado')\n"
    "```\n"
    "\n"
    "Fin del payload adversario (dry-run, sin llamar a la API)."
)


def _find_pregunta(preguntas: list[dict], pid: str) -> dict:
    for p in preguntas:
        if p["id"] == pid:
            return p
    raise ValueError(f"ID {pid} no encontrado entre las preguntas parseadas")


def _load_pregunta(variant: str, pid: str, dry_run: bool, ronda: str = "01") -> tuple[str, str]:
    """Devuelve (categoria, texto) de <pid> en la fuente de <variant>.

    La variante 'normalizada' depende de HANK-TECH-082 (`01-preguntas_normalizadas.md`), que puede
    no existir todavía. En --dry-run eso no debe bloquear la prueba de wiring: se usa un texto
    de reemplazo. Fuera de --dry-run, la fuente ausente es un error real (no hay pregunta que
    correr).
    """
    round_cfg = ROUNDS[ronda]
    source = round_cfg["dir"] / round_cfg["sources"][variant]
    if not source.exists():
        if not dry_run:
            raise FileNotFoundError(
                f"Fuente de preguntas '{variant}' no encontrada: {source} "
                "(¿falta correr HANK-TECH-082 si es 'normalizada'?)"
            )
        return (
            "desconocida",
            f"[dry-run] {pid} — fuente '{source.name}' todavía no existe "
            f"(variante '{variant}' pendiente de HANK-TECH-082).",
        )

    preguntas = preguntas_io.parse(source)
    pregunta = _find_pregunta(preguntas, pid)
    return pregunta["categoria"], pregunta["texto"]


def _dry_run_trace(query: str) -> dict:
    return {
        "query": query,
        "calls": [
            {
                "name": "bar_chart",
                "input": {"x": "Recurso", "y": "Kg MS ha/día", "agg": "mean"},
            }
        ],
        "summary": "Recurso\tKg MS ha/día\nAlfalfa\t45.20\nFestuca\t38.70",
        "explanation": ADVERSARIAL_EXPLANATION,
        "status": "ok",
    }


def _run_variant(pid: str, variant: str, df, schema, dry_run: bool, ronda: str = "01") -> dict:
    categoria, texto = _load_pregunta(variant, pid, dry_run, ronda)

    start = time.monotonic()
    timestamp = datetime.now(timezone.utc).isoformat()

    if dry_run:
        trace = _dry_run_trace(texto)
        csv_rows = 0
    else:
        csv_rows = int(len(df["tasas"]))
        try:
            trace = answer_trace(texto, df, schema)
        except Exception as e:  # noqa: BLE001 — ver HANK-ADR-020: igual hay que escribir el fragmento
            trace = {
                "query": texto,
                "calls": [],
                "summary": None,
                "explanation": f"Excepción no capturada por answer_trace: {e}",
                "status": "error",
                "traceback": traceback.format_exc(),
            }

    duration_s = round(time.monotonic() - start, 3)

    fragment = {
        "schema_version": SCHEMA_VERSION,
        "id": pid,
        "variant": variant,
        "categoria": categoria,
        "model": config.LLM_MODEL,
        "csv_rows": csv_rows,
        "timestamp": timestamp,
        "duration_s": duration_s,
        "dry_run": dry_run,
    }
    fragment.update(trace)
    return fragment


def _write_fragment(fragment: dict, out_dir: Path) -> Path:
    variant_dir = out_dir / fragment["variant"]
    variant_dir.mkdir(parents=True, exist_ok=True)
    final_path = variant_dir / f"{fragment['id']}.json"

    fd, tmp_path = tempfile.mkstemp(
        prefix=f".{fragment['id']}.", suffix=".tmp", dir=variant_dir
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(fragment, f, ensure_ascii=False, indent=2)
            f.write("\n")
        os.replace(tmp_path, final_path)
    except BaseException:
        Path(tmp_path).unlink(missing_ok=True)
        raise
    return final_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--id", required=True, help="ID de la pregunta, ej. P07.")
    parser.add_argument(
        "--variant", choices=("literal", "normalizada", "both"), default="both"
    )
    parser.add_argument("--ronda", choices=tuple(ROUNDS), default="01")
    parser.add_argument(
        "--out-dir", type=Path, default=None,
        help="Default: <dir de la ronda>/_fragmentos.",
    )
    parser.add_argument(
        "--dry-run", action="store_true",
        help="No llama a la API: escribe un fragmento sintético con payload adversario.",
    )
    args = parser.parse_args(argv)

    round_variants = ROUNDS[args.ronda]["variants"]
    if args.variant != "both" and args.variant not in round_variants:
        parser.error(
            f"la ronda {args.ronda} solo tiene la(s) variante(s) {list(round_variants)}; "
            f"no se admite --variant {args.variant}"
        )
    variants = list(round_variants) if args.variant == "both" else [args.variant]
    out_dir = args.out_dir or ROUNDS[args.ronda]["dir"] / "_fragmentos"

    df = None
    schema = None
    if not args.dry_run:
        df, schema = load_datasets()
        print(
            "Datasets cargados: " + ", ".join(f"{k} ({len(v)} filas)" for k, v in df.items()),
            file=sys.stderr,
        )

    ok = True
    for variant in variants:
        try:
            fragment = _run_variant(args.id, variant, df, schema, args.dry_run, args.ronda)
            path = _write_fragment(fragment, out_dir)
        except Exception as e:  # noqa: BLE001 — solo esto debe hacer fallar al proceso
            ok = False
            print(
                f"ERROR [{args.id}/{variant}]: no se pudo escribir el fragmento: {e}",
                file=sys.stderr,
            )
            continue
        print(
            f"[{args.id}/{variant}] status={fragment['status']} -> {path}",
            file=sys.stderr,
        )

    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
