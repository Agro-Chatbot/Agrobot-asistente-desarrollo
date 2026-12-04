#!/usr/bin/env python3
"""Renderiza archivos Mermaid (.mmd) a SVG y PNG vía npx @mermaid-js/mermaid-cli.

Uso como módulo:
    from render_mmd import try_render
    rendered = try_render(Path("docs/diagrams/product_flow.mmd"))

Uso desde CLI:
    python3 render_mmd.py <archivo.mmd>
"""

import shutil
import subprocess
import sys
from pathlib import Path


def try_render(mmd_path: Path) -> list:
    """Intenta renderizar mmd_path a SVG y PNG usando npx mermaid-cli.

    Retorna la lista de nombres de archivo generados exitosamente.
    Si npx no está disponible o falla, retorna lista vacía sin lanzar excepción.
    """
    if not shutil.which("npx"):
        return []
    outputs = []
    for ext in ("svg", "png"):
        out = mmd_path.with_suffix("." + ext)
        try:
            subprocess.run(
                ["npx", "-y", "@mermaid-js/mermaid-cli", "-i", str(mmd_path), "-o", str(out)],
                check=True, capture_output=True, timeout=180,
            )
            outputs.append(out.name)
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
            pass
    return outputs


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(f"Uso: {sys.argv[0]} <archivo.mmd>", file=sys.stderr)
        sys.exit(1)
    mmd_path = Path(sys.argv[1])
    if not mmd_path.exists():
        print(f"ERROR: no existe: {mmd_path}", file=sys.stderr)
        sys.exit(1)
    rendered = try_render(mmd_path)
    if rendered:
        print(f"Renderizado: {', '.join(rendered)}")
    else:
        print("No se renderizó (npx no disponible o falló)")
