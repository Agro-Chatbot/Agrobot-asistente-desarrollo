#!/usr/bin/env python3
"""Parseo del markdown de preguntas (HANK-TECH-081) y renderers compartidos para el Markdown de
respuestas.

Usado por `demo_preguntas.py`, `run_pregunta.py` y `build_respuestas.py` (HANK-TECH-083), para que
el parser y el sanitizado del texto libre del modelo vivan en un solo lugar.

Formato esperado de los `.md` de preguntas (ver `docs/preguntas/01-preguntas/01-preguntas.md`,
HANK-TECH-081):

    ## <categoría>

    - **P07** — <texto de la pregunta>

`parse()` acepta cualquier archivo con ese formato (literal o normalizada, HANK-TECH-082), siempre
que use el mismo esquema de IDs `P01`…`PNN`.
"""
from __future__ import annotations


import json
import re
from pathlib import Path

_PREGUNTAS_ROOT = Path(__file__).resolve().parent.parent / "docs/preguntas"

# Tabla de rondas compartida por run_pregunta.py y build_respuestas.py. La ronda 02 solo tiene la
# variante `literal` (HANK-ADR-042).
ROUNDS = {
    "01": {
        "dir": _PREGUNTAS_ROOT / "01-preguntas",
        "variants": ("literal", "normalizada"),
        "sources": {
            "literal": "01-preguntas.md",
            "normalizada": "01-preguntas_normalizadas.md",
        },
        "output": "01-respuestas.md",
        "titulo": "segunda ronda de preguntas",
    },
    "02": {
        "dir": _PREGUNTAS_ROOT / "02-preguntas",
        "variants": ("literal",),
        "sources": {"literal": "02-preguntas.md"},
        "output": "02-respuestas.md",
        "titulo": "tercera ronda de preguntas",
    },
    "03": {
        "dir": _PREGUNTAS_ROOT / "03-preguntas",
        "variants": ("literal",),
        "sources": {"literal": "03-preguntas.md"},
        "output": "03-respuestas.md",
        "titulo": "ronda 03 — re-corrida sobre tasas + precipitaciones",
    },
}

# "## Comparación entre Lotes (...)" — exactamente dos '#', nunca "### Cobertura...".
_CATEGORIA_RE = re.compile(r"^##(?!#)\s+(?P<categoria>.+?)\s*$")
# "- **P07** — <texto>" (em dash, como lo dejó HANK-TECH-081).
_PREGUNTA_RE = re.compile(r"^-\s+\*\*(?P<id>P\d{2})\*\*\s+—\s+(?P<texto>.+?)\s*$")

_ID_NUM_RE = re.compile(r"^P(\d{2})$")


def parse(path: str | Path) -> list[dict]:
    """Parsea un `.md` de preguntas y devuelve `[{"id", "categoria", "texto"}, ...]`, ordenado
    por número de ID. Falla ruidosamente (`ValueError`) ante IDs duplicados o con huecos en la
    numeración.

    Tolera preguntas envueltas en varias líneas (como las deja HANK-TECH-082 al alargar el texto
    con el mapeo campo-real): toda línea no vacía que siga inmediatamente a una `- **Pxx**` y
    no sea a su vez una categoría/pregunta/heading se junta al texto de esa pregunta."""
    path = Path(path)
    lines = path.read_text(encoding="utf-8").splitlines()

    preguntas: list[dict] = []
    categoria_actual: str | None = None
    vistas: dict[str, int] = {}
    actual: dict | None = None  # pregunta en curso, puede seguir acumulando continuaciones

    def cerrar_actual() -> None:
        nonlocal actual
        if actual is None:
            return
        pid, lineno = actual["id"], actual["lineno"]
        if pid in vistas:
            raise ValueError(f"{path}: ID duplicado {pid} (líneas {vistas[pid]} y {lineno})")
        if actual["categoria"] is None:
            raise ValueError(
                f"{path}: {pid} (línea {lineno}) aparece antes de cualquier '## categoría'"
            )
        vistas[pid] = lineno
        texto = " ".join(actual["texto_partes"]).strip()
        preguntas.append({"id": pid, "categoria": actual["categoria"], "texto": texto})
        actual = None

    for lineno, line in enumerate(lines, start=1):
        cat_match = _CATEGORIA_RE.match(line)
        if cat_match:
            cerrar_actual()
            categoria_actual = cat_match.group("categoria")
            continue

        q_match = _PREGUNTA_RE.match(line)
        if q_match:
            cerrar_actual()
            actual = {
                "id": q_match.group("id"),
                "categoria": categoria_actual,
                "texto_partes": [q_match.group("texto")],
                "lineno": lineno,
            }
            continue

        stripped = line.strip()
        if actual is not None and stripped and not stripped.startswith(("#", "-")):
            actual["texto_partes"].append(stripped)
            continue

        # Línea en blanco, heading, u otro bullet: termina cualquier continuación pendiente.
        cerrar_actual()

    cerrar_actual()

    if not preguntas:
        raise ValueError(f"{path}: no se encontró ninguna pregunta con el formato '- **Pxx** — ...'")

    numeros = sorted(int(_ID_NUM_RE.match(p["id"]).group(1)) for p in preguntas)
    esperados = set(range(numeros[0], numeros[-1] + 1))
    faltantes = sorted(esperados - set(numeros))
    if faltantes:
        faltantes_ids = ", ".join(f"P{n:02d}" for n in faltantes)
        raise ValueError(f"{path}: faltan IDs en la secuencia: {faltantes_ids}")

    preguntas.sort(key=lambda p: int(_ID_NUM_RE.match(p["id"]).group(1)))
    return preguntas


# ---------------------------------------------------------------------------
# Sanitizado del texto libre del modelo (explanation) antes de insertarlo en el markdown
# ensamblado: degrada headings, neutraliza separadores '---' sueltos. No toca el contenido
# dentro de bloques ``` propios del modelo (quedan balanceados, no rompen la estructura).
# ---------------------------------------------------------------------------

_HEADING_LINE_RE = re.compile(r"^(#{1,6})(\s|$)")
_HR_LINE_RE = re.compile(r"^-{3,}\s*$")
_FENCE_LINE_RE = re.compile(r"^\s*```")


def sanitize_explanation(text: str | None) -> str:
    """Neutraliza estructura Markdown que rompería el documento ensamblado si viniera cruda
    del modelo: un '## heading' se vuelve texto literal ('\\## heading'), igual que un '---'
    suelto. El contenido dentro de un bloque ``` propio del modelo se deja intacto."""
    if not text:
        return text or ""

    out: list[str] = []
    in_fence = False
    for line in text.splitlines():
        if _FENCE_LINE_RE.match(line):
            in_fence = not in_fence
            out.append(line)
            continue
        if not in_fence:
            if _HEADING_LINE_RE.match(line) or _HR_LINE_RE.match(line):
                line = "\\" + line
        out.append(line)
    return "\n".join(out)


def _fence_for(content: str) -> str:
    """Valla de backticks más larga que la corrida de backticks más larga en `content`
    (mínimo 3), para que un fenced block nunca quede cerrado antes de tiempo por su propio
    contenido."""
    longest = 0
    for match in re.finditer(r"`+", content or ""):
        longest = max(longest, len(match.group()))
    return "`" * max(3, longest + 1)


# ---------------------------------------------------------------------------
# Renderers (extraídos de demo_preguntas.py, HANK-TECH-083)
# ---------------------------------------------------------------------------

def render_call(call: dict) -> str:
    payload = {"name": call["name"], "input": call["input"]}
    body = json.dumps(payload, ensure_ascii=False, indent=2)
    fence = _fence_for(body)
    block = f"{fence}json\n{body}\n{fence}"
    if call.get("error"):
        block += f"\n\n> Parámetros inválidos → el agente reintenta. Error: `{call['error']}`"
    return block


def render_body(res: dict) -> str:
    """Cuerpo de un resultado de `answer_trace` (llamadas + respuesta + datos), sin el
    encabezado de la pregunta: lo reusan tanto `render_result` (demo_preguntas.py, un
    encabezado por pregunta) como `build_respuestas.py` (un encabezado por variante)."""
    lines: list[str] = []

    if res["calls"]:
        lines.append("**Llamada(s) del agente** (reemplaza al gráfico):")
        lines.append("")
        for call in res["calls"]:
            lines.append(render_call(call))
            lines.append("")
    else:
        lines.append("**Llamada(s) del agente:** _(el agente no invocó ninguna tool)_")
        lines.append("")

    lines.append("**Respuesta del agente:**")
    lines.append("")
    explanation = sanitize_explanation(res.get("explanation"))
    status = res["status"]
    if status in ("ok", "ok_sin_texto"):
        lines.append(explanation)
    elif status == "no_tool":
        lines.append(explanation or "_(el agente respondió con texto, sin gráfico)_")
    elif status == "error":
        lines.append(explanation or "_(el proceso terminó con una excepción antes de responder; ver traza)_")
    else:  # "failed"
        lines.append("_No se pudo resolver tras los reintentos._")
    lines.append("")

    if res.get("summary"):
        summary_lines = res["summary"].splitlines()
        max_lines = 30
        shown = summary_lines[:max_lines]
        if len(summary_lines) > max_lines:
            shown.append(f"... ({len(summary_lines) - max_lines} filas más)")
        fence = _fence_for("\n".join(shown))
        lines.append("<details><summary>Datos agregados que usó el agente</summary>")
        lines.append("")
        lines.append(fence)
        lines.extend(shown)
        lines.append(fence)
        lines.append("")
        lines.append("</details>")
        lines.append("")

    return "\n".join(lines)


def render_result(categoria: str, res: dict) -> str:
    """Render histórico de `demo_preguntas.py`: un '### <query>' seguido del cuerpo.
    `categoria` no se usa dentro del render (se conserva por compatibilidad con el llamador)."""
    return f"### {res['query']}\n\n" + render_body(res)
