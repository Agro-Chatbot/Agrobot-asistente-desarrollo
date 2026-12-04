#!/usr/bin/env python3
"""Búsqueda semántica sobre una base de conocimiento markdown.

Indexa los `.md` de un directorio (por defecto `knowledge/`) con embeddings locales
(sentence-transformers) y recupera los fragmentos más similares a una consulta.

La KB markdown es la fuente de verdad: el índice se deriva de ella y se regenera de
forma reproducible. Los embeddings nunca reemplazan a los archivos.

Uso:
    python3 scripts/kb_search.py index  [--kb knowledge]
    python3 scripts/kb_search.py search "navbar accesible" [--kb knowledge] [-k 5]

Requisitos: pip install -r scripts/requirements-kb.txt
"""

import argparse
import hashlib
import json
import sys
from pathlib import Path

MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"  # multilingüe, ~118MB, offline
INDEX_DIRNAME = ".index"


def _fail_missing_deps(exc):
    print(
        "Falta una dependencia para la búsqueda semántica.\n"
        "Instalá con:  pip install -r scripts/requirements-kb.txt\n"
        f"Detalle: {exc}",
        file=sys.stderr,
    )
    sys.exit(1)


def _load_model():
    try:
        from sentence_transformers import SentenceTransformer
    except ImportError as exc:
        _fail_missing_deps(exc)
    return SentenceTransformer(MODEL_NAME)


def _iter_md(kb: Path):
    for path in sorted(kb.rglob("*.md")):
        if INDEX_DIRNAME in path.parts:
            continue
        yield path


def _chunk_markdown(text: str):
    """Divide un markdown en fragmentos por heading. Cada fragmento es el heading más
    su cuerpo hasta el próximo heading. El texto previo al primer heading es su propio
    fragmento."""
    chunks = []
    current_heading = ""
    current_lines = []

    def flush():
        body = "\n".join(current_lines).strip()
        if body or current_heading:
            heading = current_heading.lstrip("#").strip()
            chunks.append((heading, (current_heading + "\n" + body).strip()))

    for line in text.splitlines():
        if line.lstrip().startswith("#"):
            flush()
            current_heading = line.strip()
            current_lines = []
        else:
            current_lines.append(line)
    flush()
    return [(h, t) for h, t in chunks if t.strip()]


def _collect_chunks(kb: Path):
    chunks = []
    for path in _iter_md(kb):
        rel = path.relative_to(kb).as_posix()
        text = path.read_text(encoding="utf-8")
        for heading, body in _chunk_markdown(text):
            chunks.append({"file": rel, "heading": heading, "text": body})
    return chunks


def cmd_index(kb: Path):
    import numpy as np

    if not kb.is_dir():
        print(f"No existe el directorio de KB: {kb}", file=sys.stderr)
        sys.exit(1)

    chunks = _collect_chunks(kb)
    if not chunks:
        print(f"No se encontraron fragmentos markdown en {kb}", file=sys.stderr)
        sys.exit(1)

    model = _load_model()
    texts = [c["text"] for c in chunks]
    embeddings = model.encode(texts, normalize_embeddings=True, show_progress_bar=False)
    embeddings = np.asarray(embeddings, dtype="float32")

    index_dir = kb / INDEX_DIRNAME
    index_dir.mkdir(exist_ok=True)
    np.save(index_dir / "embeddings.npy", embeddings)

    source = "".join(sorted(c["text"] for c in chunks)).encode("utf-8")
    manifest = {
        "model": MODEL_NAME,
        "count": len(chunks),
        "source_hash": hashlib.sha256(source).hexdigest(),
        "chunks": chunks,
    }
    (index_dir / "chunks.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Indexados {len(chunks)} fragmentos de {kb} → {index_dir}")


def cmd_search(kb: Path, query: str, k: int):
    import numpy as np

    index_dir = kb / INDEX_DIRNAME
    emb_path = index_dir / "embeddings.npy"
    meta_path = index_dir / "chunks.json"
    if not emb_path.exists() or not meta_path.exists():
        print(
            f"No hay índice en {index_dir}. Corré primero:\n"
            f"    python3 scripts/kb_search.py index --kb {kb}",
            file=sys.stderr,
        )
        sys.exit(1)

    embeddings = np.load(emb_path)
    manifest = json.loads(meta_path.read_text(encoding="utf-8"))
    chunks = manifest["chunks"]

    model = _load_model()
    q = model.encode([query], normalize_embeddings=True)
    q = np.asarray(q, dtype="float32")[0]

    scores = embeddings @ q
    top = np.argsort(-scores)[:k]
    for rank, i in enumerate(top, 1):
        c = chunks[int(i)]
        snippet = " ".join(c["text"].split())[:280]
        heading = f" · {c['heading']}" if c["heading"] else ""
        print(f"\n[{rank}] score={scores[i]:.3f}  {c['file']}{heading}")
        print(f"    {snippet}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_index = sub.add_parser("index", help="Construir/actualizar el índice de embeddings")
    p_index.add_argument("--kb", default="knowledge", help="Directorio de la KB (default: knowledge)")

    p_search = sub.add_parser("search", help="Buscar fragmentos por similitud semántica")
    p_search.add_argument("query", help="Consulta en lenguaje natural")
    p_search.add_argument("--kb", default="knowledge", help="Directorio de la KB (default: knowledge)")
    p_search.add_argument("-k", type=int, default=5, help="Cantidad de resultados (default: 5)")

    args = parser.parse_args()
    kb = Path(args.kb)
    if args.cmd == "index":
        cmd_index(kb)
    elif args.cmd == "search":
        cmd_search(kb, args.query, args.k)


if __name__ == "__main__":
    main()
