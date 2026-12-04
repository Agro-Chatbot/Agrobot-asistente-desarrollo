#!/usr/bin/env python3
"""Exporta la solución del chatbot (lista blanca de paths) a un clon hermano.

HANK-ADR-039 (`02-System/decisions/HANK-ADR-039_publicar_solo_solucion_agrobot_hank_export.md`) decidió
que lo publicado en GitHub como `AgroBot-Hank` es la solución evaluable del TP, no el toolkit
agéntico completo (`.claude/`, `02-System/`, `docs/sessions/`, etc.). Este script copia una lista
blanca explícita (`MANIFEST`) más un overlay opcional de archivos propios del repo publicado
(`OVERLAY_DIR`, ver HANK-TECH-176: README, `.gitignore`, LICENSE, dataset sintético) a un directorio
destino, típicamente un clon local hermano de `LichiReinoso/AgroBot-Hank`
(`../AgroBot-Hank_solution/` relativo a este repo).

Uso desde CLI:
    python3 scripts/export_agrobot.py [--dest PATH] [--dry-run]

    --dest PATH   Directorio destino. Default: `<repo>/../AgroBot-Hank_solution`.
    --dry-run     No escribe nada; solo imprime la clasificación (nuevo / actualizado /
                  sin cambios / borrado) y el resumen final.

Semántica de sync (NO es borrar-y-copiar-todo)
------------------------------------------------
El script arma el **conjunto deseado** de `{path_relativo_en_dest: path_fuente}` a partir del
`MANIFEST` (expandiendo entradas de tipo directorio recursivamente, ignorando `__pycache__/` y
`*.pyc`) más el overlay (mismo tratamiento; sus archivos pisan al manifest cuando comparten el
mismo path relativo de destino). Ese conjunto se compara contra lo que ya existe en `dest` y
cada archivo se clasifica en:

- `nuevo`: no existe todavía en `dest`.
- `actualizado`: existe en `dest` pero con contenido distinto (comparación byte a byte).
- `sin cambios`: existe en `dest` con contenido idéntico.
- `borrado`: existe en `dest` bajo una **raíz gestionada** y ya no forma parte del conjunto
  deseado.

Raíces gestionadas = los `dest` de las entradas de tipo directorio del `MANIFEST`
(`src/chatbot`, `docs/presentaciones`) más `docs/decisiones` (las ADR de producto se declaran
como pares de archivo individuales, no como una entrada de directorio, pero su destino sigue
siendo una raíz gestionada) más los directorios de nivel superior del overlay. Fuera de esas
raíces el script solo agrega/actualiza archivos del conjunto deseado y **nunca borra nada** —
así un archivo ajeno que el usuario haya agregado a mano en `dest` (fuera de las raíces
gestionadas) sobrevive. `dest/.git/` nunca se toca.

`--dry-run` solo imprime la clasificación; sin ese flag, aplica copias (`shutil.copy2`,
creando directorios intermedios) y borrados (archivos, más los directorios que quedan vacíos
bajo una raíz gestionada tras borrar).

Guardas (abortan con `ExportError` antes de escribir nada)
------------------------------------------------------------
- Una fuente del `MANIFEST` no existe en disco.
- Una fuente del `MANIFEST` matchea `FORBIDDEN` (`.env`, `.env.*` salvo `.env.example`,
  `data/**`, `history/**`, `.claude/**`, `docs/sessions/**`, `02-System/tickets.json`,
  `02-System/tech-tickets/**`; `02-System/decisions/**` SÍ está permitido).
- Un archivo del overlay se llama `.env` o `.env.*` (salvo `.env.example`).
- `--dest` no existe en disco, salvo `--dry-run` (se tolera y todo se reporta como `nuevo`; no
  crea el destino — crear el clon hermano es responsabilidad de otro paso, HANK-TECH-177).

Si `dest/.git/` no existe, se emite una advertencia por stderr pero no se aborta. Si
`OVERLAY_DIR` no existe en disco, se emite un aviso por stderr y se sigue sin overlay (HANK-TECH-176
todavía puede no existir).
"""

import argparse
import filecmp
import shutil
import unicodedata
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

# Lista blanca de la solución: pares (src, dest) relativos a la raíz del repo.
# dest=None significa "mismo path relativo que src". Ver HANK-ADR-039 para el criterio de selección.
MANIFEST = [
    ("app.py", None),
    (".streamlit/config.toml", None),
    ("src/chatbot", None),
    ("pyproject.toml", None),
    ("requirements.txt", None),
    (".env.example", None),
    ("static/LEEME.md", None),
    ("tests/conftest.py", None),
    ("tests/test_service.py", None),
    ("tests/test_app_ui.py", None),
    ("tests/test_llm_openai.py", None),
    ("tests/test_data_robust.py", None),
    ("tests/test_agent.py", None),
    ("tests/test_agent_dataset.py", None),
    ("tests/test_agent_explain_leak.py", None),
    ("tests/test_agent_sql.py", None),
    ("tests/test_charts.py", None),
    ("tests/test_charts_filtros.py", None),
    ("tests/test_charts_soporte.py", None),
    ("tests/test_data.py", None),
    ("tests/test_data_precipitaciones.py", None),
    ("tests/test_prompt.py", None),
    ("tests/test_registry_dataset.py", None),
    ("tests/test_warehouse.py", None),
    ("docs/api_src_chatbot.md", None),
    ("docs/flujo_producto.md", None),
    ("docs/diagrams/product_flow.mmd", None),
    ("docs/diagrams/product_flow.svg", None),
    ("docs/diagrams/product_flow.png", None),
    ("docs/presentaciones", None),
    ("docs/00-primeras_aproximaciones.md", None),
    ("docs/preguntas/00-preguntas_ejemplo.md", None),
    ("docs/preguntas/modelo/preguntas_modelo.json", None),
    ("02-System/decisions/HANK-ADR-001_entorno_python.md", "docs/decisiones/HANK-ADR-001_entorno_python.md"),
    (
        "02-System/decisions/HANK-ADR-002_tools_predefinidas_vs_codegen.md",
        "docs/decisiones/HANK-ADR-002_tools_predefinidas_vs_codegen.md",
    ),
    ("02-System/decisions/HANK-ADR-003_streamlit_ui.md", "docs/decisiones/HANK-ADR-003_streamlit_ui.md"),
    (
        "02-System/decisions/HANK-ADR-004_sdk_anthropic_sin_abstraccion.md",
        "docs/decisiones/HANK-ADR-004_sdk_anthropic_sin_abstraccion.md",
    ),
    (
        "02-System/decisions/HANK-ADR-006_campaña_forrajera_año_calendario.md",
        "docs/decisiones/HANK-ADR-006_campaña_forrajera_año_calendario.md",
    ),
    (
        "02-System/decisions/HANK-ADR-007_estaciones_hemisferio_sur.md",
        "docs/decisiones/HANK-ADR-007_estaciones_hemisferio_sur.md",
    ),
    (
        "02-System/decisions/HANK-ADR-008_columnas_derivadas_binning_temporal.md",
        "docs/decisiones/HANK-ADR-008_columnas_derivadas_binning_temporal.md",
    ),
    (
        "02-System/decisions/HANK-ADR-009_interfaz_filtros_tools.md",
        "docs/decisiones/HANK-ADR-009_interfaz_filtros_tools.md",
    ),
    (
        "02-System/decisions/HANK-ADR-010_modelo_calculo_soporte_animal.md",
        "docs/decisiones/HANK-ADR-010_modelo_calculo_soporte_animal.md",
    ),
    (
        "02-System/decisions/HANK-ADR-021_superficie_visual_streamlit.md",
        "docs/decisiones/HANK-ADR-021_superficie_visual_streamlit.md",
    ),
    (
        "02-System/decisions/HANK-ADR-022_adopcion_estilo_minimalista_ui.md",
        "docs/decisiones/HANK-ADR-022_adopcion_estilo_minimalista_ui.md",
    ),
    (
        "02-System/decisions/HANK-ADR-032_prompt_paquete_secciones.md",
        "docs/decisiones/HANK-ADR-032_prompt_paquete_secciones.md",
    ),
    (
        "02-System/decisions/HANK-ADR-033_sin_datos_climaticos_mvp.md",
        "docs/decisiones/HANK-ADR-033_sin_datos_climaticos_mvp.md",
    ),
    (
        "02-System/decisions/HANK-ADR-034_filtros_compuestos_multivalor.md",
        "docs/decisiones/HANK-ADR-034_filtros_compuestos_multivalor.md",
    ),
    (
        "02-System/decisions/HANK-ADR-035_buckets_recurso_prompt.md",
        "docs/decisiones/HANK-ADR-035_buckets_recurso_prompt.md",
    ),
    (
        "02-System/decisions/HANK-ADR-036_comparacion_series_group_by.md",
        "docs/decisiones/HANK-ADR-036_comparacion_series_group_by.md",
    ),
    (
        "02-System/decisions/HANK-ADR-037_respuestas_sin_tool_call.md",
        "docs/decisiones/HANK-ADR-037_respuestas_sin_tool_call.md",
    ),
    (
        "02-System/decisions/HANK-ADR-038_equivalencias_ev_categoria.md",
        "docs/decisiones/HANK-ADR-038_equivalencias_ev_categoria.md",
    ),
    (
        "02-System/decisions/HANK-ADR-047_sql_select_generado_por_llm.md",
        "docs/decisiones/HANK-ADR-047_sql_select_generado_por_llm.md",
    ),
    (
        "02-System/decisions/HANK-ADR-049_proveedores_llm_intercambiables.md",
        "docs/decisiones/HANK-ADR-049_proveedores_llm_intercambiables.md",
    ),
    (
        "02-System/decisions/HANK-ADR-050_capa_service_ui.md",
        "docs/decisiones/HANK-ADR-050_capa_service_ui.md",
    ),
    (
        "02-System/decisions/HANK-ADR-051_estilo_graficos_verde_maiz.md",
        "docs/decisiones/HANK-ADR-051_estilo_graficos_verde_maiz.md",
    ),
]

# Destinos de las entradas del MANIFEST que son directorios, más docs/decisiones (las ADR se
# declaran como pares de archivo individuales, pero su destino sigue siendo una raíz gestionada).
MANIFEST_MANAGED_ROOTS = {"src/chatbot", "docs/presentaciones", "docs/decisiones"}

OVERLAY_DIR = "export/AgroBot-Hank"

# Patrones prohibidos: ninguna fuente del MANIFEST puede matchearlos (02-System/decisions/**
# está explícitamente permitido, de ahí salen las ADR exportadas).
FORBIDDEN_PREFIXES = (
    "data/",
    "history/",
    ".claude/",
    "docs/sessions/",
    "02-System/tech-tickets/",
)
FORBIDDEN_EXACT = ("data", "history", ".claude", "docs/sessions", "02-System/tech-tickets", "02-System/tickets.json")


class ExportError(Exception):
    """Guarda de export violada (fuente inexistente, path prohibido, --dest inválido, etc.)."""


def _is_env_forbidden(name: str) -> bool:
    return name == ".env" or (name.startswith(".env.") and name != ".env.example")


def _is_forbidden_src(rel_path: str) -> bool:
    if _is_env_forbidden(Path(rel_path).name):
        return True
    if rel_path in FORBIDDEN_EXACT:
        return True
    return rel_path.startswith(FORBIDDEN_PREFIXES)


def _norm(rel: str) -> str:
    return rel.strip("/")


def _walk_files(root: Path):
    """Archivos recursivos bajo root, ignorando __pycache__/ y *.pyc, en orden determinista."""
    for p in sorted(root.rglob("*")):
        if p.is_dir():
            continue
        if "__pycache__" in p.parts:
            continue
        if p.suffix == ".pyc":
            continue
        yield p


def _prune_empty_dirs(root: Path) -> None:
    if not root.exists():
        return
    dirs = [p for p in root.rglob("*") if p.is_dir()]
    dirs.sort(key=lambda p: len(p.parts), reverse=True)
    for d in dirs:
        try:
            if not any(d.iterdir()):
                d.rmdir()
        except FileNotFoundError:
            pass
    if root.is_dir() and not any(root.iterdir()):
        try:
            root.rmdir()
        except FileNotFoundError:
            pass


def _build_desired(repo_root: Path, manifest, overlay_dir: Path):
    """Arma {path_relativo_dest: path_fuente} + raíces gestionadas. Valida guardas del manifest/overlay."""
    desired = {}
    managed_roots = set(MANIFEST_MANAGED_ROOTS)

    for src_rel, dest_rel in manifest:
        if _is_forbidden_src(src_rel):
            raise ExportError(f"fuente del manifest prohibida: {src_rel}")
        src_path = repo_root / src_rel
        if not src_path.exists():
            raise ExportError(f"fuente del manifest no existe: {src_rel}")
        dest_norm = _norm(dest_rel if dest_rel is not None else src_rel)
        if src_path.is_dir():
            managed_roots.add(dest_norm)
            for f in _walk_files(src_path):
                f_repo_rel = f.relative_to(repo_root).as_posix()
                if _is_forbidden_src(f_repo_rel):
                    raise ExportError(f"fuente del manifest prohibida: {f_repo_rel}")
                rel_within = f.relative_to(src_path).as_posix()
                desired[f"{dest_norm}/{rel_within}"] = f
        else:
            desired[dest_norm] = src_path

    if overlay_dir.exists():
        for f in _walk_files(overlay_dir):
            if _is_env_forbidden(f.name):
                raise ExportError(f"archivo de overlay prohibido: {f.relative_to(overlay_dir).as_posix()}")
            rel = f.relative_to(overlay_dir).as_posix()
            desired[rel] = f
        for child in overlay_dir.iterdir():
            if child.is_dir():
                managed_roots.add(child.name)
    else:
        print(f"AVISO: overlay no encontrado, se omite: {overlay_dir}", file=sys.stderr)

    return desired, managed_roots


def export(repo_root, dest, *, dry_run=False, manifest=None, overlay_dir=None) -> dict:
    """Sincroniza la lista blanca (manifest + overlay) desde repo_root hacia dest.

    Retorna un dict con las listas `nuevos`, `actualizados`, `sin_cambios`, `borrados`
    (paths relativos a dest, ordenados). Lanza ExportError ante cualquier guarda violada,
    antes de escribir nada en disco.
    """
    repo_root = Path(repo_root).resolve()
    dest = Path(dest)
    manifest = MANIFEST if manifest is None else manifest
    overlay_dir = (repo_root / OVERLAY_DIR) if overlay_dir is None else Path(overlay_dir)

    dest_exists = dest.exists()
    if not dest_exists and not dry_run:
        raise ExportError(f"--dest no existe: {dest}")

    if dest_exists and not (dest / ".git").exists():
        print(f"ADVERTENCIA: {dest} no tiene .git/", file=sys.stderr)

    desired, managed_roots = _build_desired(repo_root, manifest, overlay_dir)

    nuevos, actualizados, sin_cambios, borrados = [], [], [], []

    for rel in sorted(desired):
        src_path = desired[rel]
        dest_path = dest / rel
        if not dest_path.exists():
            nuevos.append(rel)
            if not dry_run:
                dest_path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src_path, dest_path)
        elif filecmp.cmp(src_path, dest_path, shallow=False):
            sin_cambios.append(rel)
        else:
            actualizados.append(rel)
            if not dry_run:
                dest_path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src_path, dest_path)

    if dest_exists:
        desired_nfc = {unicodedata.normalize("NFC", r) for r in desired}
        for root in sorted(managed_roots):
            root_path = dest / root
            if not root_path.exists():
                continue
            for f in _walk_files(root_path):
                rel = f.relative_to(dest).as_posix()
                # macOS devuelve nombres en NFD; el manifest está en NFC
                if unicodedata.normalize("NFC", rel) not in desired_nfc:
                    borrados.append(rel)
                    if not dry_run:
                        f.unlink()
        if not dry_run:
            for root in sorted(managed_roots):
                _prune_empty_dirs(dest / root)

    return {
        "nuevos": sorted(nuevos),
        "actualizados": sorted(actualizados),
        "sin_cambios": sorted(sin_cambios),
        "borrados": sorted(borrados),
    }


def main():
    parser = argparse.ArgumentParser(description="Exporta la solución del chatbot a un clon hermano (HANK-ADR-039).")
    parser.add_argument("--dest", default=str(REPO_ROOT.parent / "AgroBot-Hank_solution"), help="Directorio destino.")
    parser.add_argument("--dry-run", action="store_true", help="No escribe nada, solo reporta.")
    args = parser.parse_args()

    try:
        result = export(REPO_ROOT, args.dest, dry_run=args.dry_run)
    except ExportError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)

    labels = {"nuevos": "nuevo", "actualizados": "actualizado", "borrados": "borrado"}
    for categoria, label in labels.items():
        for rel in result[categoria]:
            print(f"{label}: {rel}")

    print(
        "nuevos: {nuevos}, actualizados: {actualizados}, borrados: {borrados}, sin cambios: {sin_cambios}".format(
            nuevos=len(result["nuevos"]),
            actualizados=len(result["actualizados"]),
            borrados=len(result["borrados"]),
            sin_cambios=len(result["sin_cambios"]),
        )
    )
    sys.exit(0)


if __name__ == "__main__":
    main()
