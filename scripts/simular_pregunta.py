#!/usr/bin/env python3
"""Corre UNA pregunta como `run_pregunta.py`, pero las llamadas al modelo las atiende un
`claude -p` aislado que usa la suscripción en vez de la API (HANK-ADR-043, HANK-TECH-188).

Parchea `chatbot.agent.get_client` por `ClaudeCLIClient` y delega en `run_pregunta.main`: el loop
real de `answer_trace` (una tool por turno, reintento ante ChartError, `_explain`) corre sin
cambios. El fragmento sale con `"modo": "simulado_claude_p"`.

Uso (mismos flags que run_pregunta.py):
    .venv/bin/python scripts/simular_pregunta.py --ronda 02 --id P01
"""

import json
import os
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))

import run_pregunta  # noqa: E402  (agrega src/ al sys.path)
from chatbot import agent  # noqa: E402

MODO = "simulado_claude_p"
TIMEOUT_S = 300

_TOOLS_INSTRUCTION = (
    "\n\n# Herramientas disponibles\n"
    "No tenés tool use nativo. Estas son las tools que podés usar (JSON con nombre, descripción y "
    "input_schema):\n{catalogo}\n\n"
    "Elegí a lo sumo UNA tool por turno. Respondé con el JSON pedido: si querés usar una tool, "
    '`tipo: "tool_use"` con `name` e `input` (objeto que cumple su input_schema); si respondés sin '
    'tool (aclaración, dato inexistente), `tipo: "text"` con `text`.'
)

_JSON_SCHEMA = {
    "type": "object",
    "properties": {
        "tipo": {"type": "string", "enum": ["tool_use", "text"]},
        "name": {"type": "string"},
        "input": {"type": "object"},
        "text": {"type": "string"},
    },
    "required": ["tipo"],
}


def _block_to_text(b) -> str:
    if isinstance(b, str):
        return b
    kind = b["type"] if isinstance(b, dict) else b.type
    get = (lambda k: b.get(k)) if isinstance(b, dict) else (lambda k: getattr(b, k, None))
    if kind == "text":
        return get("text")
    if kind == "tool_use":
        return f"[tool_use {get('name')}] {json.dumps(dict(get('input')), ensure_ascii=False)}"
    if kind == "tool_result":
        marca = " ERROR" if get("is_error") else ""
        return f"[tool_result{marca}] {get('content')}"
    return str(b)


def serialize_messages(messages: list[dict]) -> str:
    partes = []
    for m in messages:
        content = m["content"]
        if isinstance(content, str):
            texto = content
        else:
            texto = "\n".join(_block_to_text(b) for b in content)
        partes.append(f"### {m['role']}\n{texto}")
    return "\n\n".join(partes)


def _clean_env() -> dict:
    env = {k: v for k, v in os.environ.items()
           if k not in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN")}
    env["CLAUDE_HEADLESS_TICKET"] = "HANK-TECH-188"
    return env


class _Messages:
    def create(self, model, max_tokens=None, system="", tools=None, tool_choice=None,
               messages=()):
        system_full = system
        cmd = ["claude", "-p", "--model", model, "--tools", "", "--strict-mcp-config",
               "--setting-sources", "local", "--no-session-persistence",
               "--exclude-dynamic-system-prompt-sections", "--output-format", "json"]
        if tools:
            catalogo = json.dumps(tools, ensure_ascii=False)
            system_full += _TOOLS_INSTRUCTION.format(catalogo=catalogo)
            cmd += ["--json-schema", json.dumps(_JSON_SCHEMA)]
        cmd += ["--system-prompt", system_full]

        with tempfile.TemporaryDirectory() as cwd:
            proc = subprocess.run(
                cmd, input=serialize_messages(list(messages)), capture_output=True, text=True,
                cwd=cwd, env=_clean_env(), timeout=TIMEOUT_S,
            )
        if proc.returncode != 0:
            raise RuntimeError(f"claude -p falló (exit {proc.returncode}): {proc.stderr.strip()}")
        try:
            data = json.loads(proc.stdout)
        except json.JSONDecodeError as e:
            raise RuntimeError(f"claude -p devolvió salida no JSON: {e}") from e
        if data.get("is_error"):
            raise RuntimeError(f"claude -p is_error: {data.get('result')}")

        if not tools:
            return SimpleNamespace(content=[SimpleNamespace(type="text", text=data["result"])])

        out = data.get("structured_output")
        if out is None:
            out = json.loads(data["result"])
        if out.get("tipo") == "tool_use" and out.get("name"):
            block = SimpleNamespace(type="tool_use", id=f"toolu_{uuid.uuid4().hex}",
                                    name=out["name"], input=out.get("input") or {})
        else:
            block = SimpleNamespace(type="text", text=out.get("text", ""))
        return SimpleNamespace(content=[block])


class ClaudeCLIClient:
    def __init__(self):
        self.messages = _Messages()


def main(argv: list[str] | None = None) -> int:
    original_write = run_pregunta._write_fragment
    original_client = agent.get_client

    def write_con_modo(fragment, out_dir):
        fragment["modo"] = MODO
        return original_write(fragment, out_dir)

    agent.get_client = ClaudeCLIClient
    run_pregunta._write_fragment = write_con_modo
    try:
        return run_pregunta.main(argv)
    finally:
        run_pregunta._write_fragment = original_write
        agent.get_client = original_client


if __name__ == "__main__":
    sys.exit(main())
