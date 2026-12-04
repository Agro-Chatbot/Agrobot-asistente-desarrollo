#!/usr/bin/env python3
"""Corre preguntas del golden set (HANK-TECH-124, HANK-ADR-024) contra el agente en batch y escribe
cada resultado como fragmento JSON en
`docs/preguntas/modelo/_fragmentos/<corrida>/<id>.json`.

Generaliza `scripts/run_pregunta.py` (que sigue sirviendo a la ronda 2, sin modificar) al
golden set consolidado en `docs/preguntas/modelo/preguntas_modelo.json`. Separa correr
(caro: llamadas a la API) de ensamblar/auditar (ver HANK-ADR-020). El fragmento se escribe de
forma atómica (`.tmp` + `os.replace`).

Uso:
    .venv/bin/python scripts/run_modelo.py --id M001 --id M021
    .venv/bin/python scripts/run_modelo.py --todas
    .venv/bin/python scripts/run_modelo.py --pendientes --corrida ultima
    .venv/bin/python scripts/run_modelo.py --variante unica --categoria "A. Tasas de crecimiento"
    .venv/bin/python scripts/run_modelo.py --dry-run --todas --corrida dryrun-test

`--dry-run` no llama a la API: escribe un fragmento sintético cuya `explanation` es un
payload adversario (heading, separador `---` suelto, bloque de backticks) para poder probar
el ensamblado/auditoría a costo cero.

Exit code != 0 solo si no se pudo escribir un fragmento, o si algún `--id` pasado por CLI no
existe en el golden set. Un `status: "error"` dentro del fragmento (la API falló, o
`answer_trace` lanzó) no cuenta como fallo del proceso: "falta el fragmento" siempre
significa "el proceso murió", nunca "la API falló" (ver HANK-ADR-020).
"""
from __future__ import annotations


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

SCHEMA_VERSION = 1
DEFAULT_MODELO = PROJECT_ROOT / "docs/preguntas/modelo/preguntas_modelo.json"
DEFAULT_OUT_DIR = PROJECT_ROOT / "docs/preguntas/modelo/_fragmentos"
VARIANTES = ("unica", "literal", "normalizada", "generada")

# Payload adversario para --dry-run (mismo espíritu que run_pregunta.py): heading, separador
# suelto y bloque de backticks propios, para ejercitar el sanitizado del ensamblado/auditoría
# sin gastar API.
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


def _dry_run_trace(query: str) -> dict:
    return {
        "calls": [
            {
                "name": "bar_chart",
                "input": {"x": "Recurso", "y": "Kg MS ha/día", "agg": "mean"},
            }
        ],
        "summary": "Recurso\tKg MS ha/día\nAlfalfa\t45.20\nFestuca\t38.70",
        "explanation": ADVERSARIAL_EXPLANATION,
        "status": "ok",
        "model": "dry-run",
        "csv_rows": 0,
    }


# --- DOMINIO: adaptador al chatbot ---
sys.path.insert(0, str(PROJECT_ROOT / "src"))
import anthropic  # noqa: E402
from chatbot import config  # noqa: E402
from chatbot.agent import answer_trace  # noqa: E402
from chatbot.data import load_datasets  # noqa: E402

_estado = {"df": None, "schema": None}


def motivo_fatal(exc: BaseException) -> str | None:
    """Devuelve el motivo si `exc` es un fallo de cuenta (crédito, credenciales, permisos) que
    afecta a TODA la corrida, o None si es un fallo de esta pregunta en particular.

    Sin esto, un crédito agotado marca como `status: "error"` a las preguntas restantes —
    confundiendo un problema de la cuenta con fallos del chatbot (HANK-TECH-173)."""
    if isinstance(exc, anthropic.AuthenticationError):
        return "credenciales inválidas (401)"
    if isinstance(exc, anthropic.PermissionDeniedError):
        return "permiso denegado (403)"
    if isinstance(exc, anthropic.BadRequestError) and "credit balance" in str(exc).lower():
        return "crédito de la API agotado (400)"
    return None


def responder(texto: str) -> dict:
    """Corre `texto` contra el agente real (llama a la API). Carga el CSV una sola vez por
    proceso (cacheado en `_estado`). Devuelve {calls, summary, explanation, status, model,
    csv_rows}."""
    if _estado["df"] is None:
        _estado["df"], _estado["schema"] = load_datasets()
    df = _estado["df"]
    trace = answer_trace(texto, df, _estado["schema"])
    trace["model"] = config.LLM_MODEL
    trace["csv_rows"] = int(len(df["tasas"]))
    return trace
# --- FIN DOMINIO ---


def _load_golden_set(path: Path) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return data["preguntas"]


def _seleccionar(preguntas: list[dict], args) -> list[dict]:
    por_id = {p["id"]: p for p in preguntas}

    if args.id:
        faltantes = [pid for pid in args.id if pid not in por_id]
        if faltantes:
            raise ValueError(
                f"ID(s) no encontrados en el golden set: {', '.join(faltantes)}"
            )
        seleccion = [por_id[pid] for pid in args.id]
    else:
        seleccion = list(preguntas)

    if args.variante:
        seleccion = [p for p in seleccion if p["variante"] == args.variante]
    if args.categoria:
        seleccion = [p for p in seleccion if p["categoria"] == args.categoria]
    if args.grupo:
        seleccion = [p for p in seleccion if p["grupo"] == args.grupo]

    return seleccion


def _resolve_corrida(args_corrida: str | None, out_dir: Path) -> str:
    if args_corrida is None:
        return datetime.now().strftime("%Y%m%d-%H%M%S")
    if args_corrida == "ultima":
        if not out_dir.exists():
            raise ValueError(f"--corrida ultima: no existe {out_dir}")
        candidatos = sorted(p.name for p in out_dir.iterdir() if p.is_dir())
        if not candidatos:
            raise ValueError(f"--corrida ultima: no hay corridas previas bajo {out_dir}")
        return candidatos[-1]
    return args_corrida


def _build_fragment(entry: dict, corrida: str, dry_run: bool) -> dict:
    pid = entry["id"]
    query = entry["pregunta"]

    start = time.monotonic()
    timestamp = datetime.now(timezone.utc).isoformat()

    if dry_run:
        trace = _dry_run_trace(query)
    else:
        try:
            trace = responder(query)
        except Exception as e:  # noqa: BLE001 — HANK-ADR-020: igual hay que escribir el fragmento
            trace = {
                "calls": [],
                "summary": None,
                "explanation": f"Excepción no capturada por answer_trace: {e}",
                "status": "error",
                "traceback": traceback.format_exc(),
                "model": None,
                "csv_rows": None,
            }
            fatal = motivo_fatal(e)
            if fatal:
                trace["error_fatal"] = fatal

    duration_s = round(time.monotonic() - start, 3)

    fragment = {
        "schema_version": SCHEMA_VERSION,
        "id": pid,
        "grupo": entry["grupo"],
        "variante": entry["variante"],
        "corrida": corrida,
        "categoria": entry["categoria"],
        "timestamp": timestamp,
        "duration_s": duration_s,
        "dry_run": dry_run,
        "query": query,
    }
    fragment.update(trace)
    return fragment


def _write_fragment(fragment: dict, out_dir: Path, corrida: str) -> Path:
    corrida_dir = out_dir / corrida
    corrida_dir.mkdir(parents=True, exist_ok=True)
    final_path = corrida_dir / f"{fragment['id']}.json"

    fd, tmp_path = tempfile.mkstemp(
        prefix=f".{fragment['id']}.", suffix=".tmp", dir=corrida_dir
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


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    modo = parser.add_mutually_exclusive_group(required=True)
    modo.add_argument(
        "--id", action="append", metavar="ID",
        help="ID de la pregunta del golden set (repetible), ej. M007.",
    )
    modo.add_argument(
        "--todas", action="store_true",
        help="Corre todas las preguntas del golden set (sujeto a los filtros combinables).",
    )
    modo.add_argument(
        "--pendientes", action="store_true",
        help="Corre las preguntas que todavía no tienen fragmento escrito en la corrida.",
    )

    parser.add_argument("--variante", choices=VARIANTES, help="Filtra por variante.")
    parser.add_argument("--categoria", help="Filtra por categoría exacta.")
    parser.add_argument("--grupo", help="Filtra por grupo, ej. P07.")
    parser.add_argument(
        "--corrida",
        help=(
            "Timestamp de la corrida (default: nuevo YYYYMMDD-HHMMSS). "
            "'ultima' reusa el último directorio existente bajo --out-dir."
        ),
    )
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument(
        "--modelo", type=Path, default=DEFAULT_MODELO,
        help="Path al golden set consolidado (JSON, ver scripts/preguntas_modelo.py).",
    )
    parser.add_argument(
        "--dry-run", action="store_true",
        help="No llama a la API: escribe un fragmento sintético con payload adversario.",
    )
    parser.add_argument(
        "--sleep", type=float, default=0.0,
        help="Segundos de espera entre llamadas (default 0).",
    )
    args = parser.parse_args()

    preguntas = _load_golden_set(args.modelo)

    try:
        seleccion = _seleccionar(preguntas, args)
        corrida = _resolve_corrida(args.corrida, args.out_dir)
    except ValueError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1

    if args.pendientes:
        corrida_dir = args.out_dir / corrida
        ya_corridas = set()
        if corrida_dir.exists():
            ya_corridas = {p.stem for p in corrida_dir.glob("*.json")}
        seleccion = [p for p in seleccion if p["id"] not in ya_corridas]

    if not seleccion:
        print("Nada para correr (selección vacía).", file=sys.stderr)

    ok = 0
    error = 0
    abortada = None
    n = len(seleccion)
    for i, entry in enumerate(seleccion):
        pid = entry["id"]
        try:
            fragment = _build_fragment(entry, corrida, args.dry_run)
            path = _write_fragment(fragment, args.out_dir, corrida)
        except Exception as e:  # noqa: BLE001 — solo esto debe hacer fallar al proceso
            error += 1
            print(
                f"ERROR [{pid}]: no se pudo escribir el fragmento: {e}", file=sys.stderr
            )
            continue
        ok += 1
        print(f"[{pid}] status={fragment['status']} -> {path}", file=sys.stderr)

        if fragment.get("error_fatal"):
            abortada = fragment["error_fatal"]
            restantes = n - (i + 1)
            print(
                f"ABORTADA: {abortada}. Las {restantes} preguntas restantes NO se corrieron; "
                f"retomar con --pendientes --corrida {corrida} cuando se resuelva.",
                file=sys.stderr,
            )
            break

        if args.sleep and i < n - 1:
            time.sleep(args.sleep)

    print(f"corrida={corrida} ok={ok} error={error}", file=sys.stderr)
    return 0 if error == 0 and not abortada else 1


if __name__ == "__main__":
    sys.exit(main())
