#!/usr/bin/env python3
"""Golden set de preguntas modelo: consolida las preguntas existentes (ronda 1 + 2 + 3) en
`docs/preguntas/modelo/preguntas_modelo.json` (fuente de verdad) y renderiza
`docs/preguntas/modelo/PREGUNTAS_MODELO.md`.

Ver HANK-ADR-024 (`02-System/decisions/HANK-ADR-024_formato_golden_set.md`) para el diseño del esquema:
una entrada por texto, `id` `M###` secuencial y nunca reusado, `grupo` + `variante` enlazan las
variantes de una misma pregunta, `hash_texto` es la clave de dedup, `respuesta_esperada` es una
rúbrica (no texto literal a comparar), `estado_curacion` distingue lo derivado de lo curado a
mano. Ver también HANK-ADR-023 para el registro hermano de auditoría que consume `origen.id_origen`.

Cada entrada tiene **campos derivados** (se recalculan en cada `build` desde las fuentes:
`origen`, `categoria`, `pregunta`, `expectativa_preregistrada`, `tags`) y **campos curados** (se
preservan intactos una vez que dejan de estar en su valor por defecto: `tool_esperada` una vez
`estado_curacion != sin_curar`, `respuesta_esperada`, `estado_curacion`, `notas`).

Uso:
    python3 scripts/preguntas_modelo.py build    # consolida las fuentes en preguntas_modelo.json
    python3 scripts/preguntas_modelo.py render   # regenera PREGUNTAS_MODELO.md
    python3 scripts/preguntas_modelo.py agregar  # agrega preguntas nuevas (JSON por stdin), con dedup
    python3 scripts/preguntas_modelo.py listar [--categoria X] [--variante V] [--estado E] [--categorias]
    python3 scripts/preguntas_modelo.py mostrar <id>

Ronda 3 (HANK-TECH-184, HANK-ADR-042): `02-preguntas/02-preguntas.md` (solo literal). Las
preguntas cuyo `hash_texto` ya está en ronda 1/2 NO se agregan de nuevo: quedan representadas por
el M existente (con su `origen` original), para comparar corridas directo. Solo las de texto nuevo
(P25..P40) reciben M nuevos. Si el archivo no existe, la fuente es vacía (sin error).

La skill de generación (HANK-TECH-129) usa `agregar` para sumar preguntas nuevas sin editar el JSON a
mano.
"""

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
import unicodedata
from collections import Counter, defaultdict, deque
from datetime import datetime
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
REGISTRY_PATH = REPO_ROOT / "docs/preguntas/modelo/preguntas_modelo.json"
MD_FILENAME = "PREGUNTAS_MODELO.md"
MD_PATH = REPO_ROOT / "docs/preguntas/modelo" / MD_FILENAME

SCHEMA_VERSION = 1
TIME_FMT = "%Y-%m-%d %H:%M"
FECHA_ALTA_FMT = "%Y-%m-%d"
PREGUNTA_TRUNCADA_LEN = 70

ESTADOS_CURACION_ORDEN = ("migrada", "sin_curar", "propuesta", "curada")
VARIANTES_ORDEN = ("unica", "literal", "normalizada", "generada")


# --- Esquema y utilidades genéricas -----------------------------------------


def default_respuesta_esperada():
    """Rúbrica vacía de `respuesta_esperada` (HANK-ADR-024): no es texto literal a comparar."""
    return {"resumen": None, "debe_incluir": [], "no_debe": [], "salvedades": []}


def _normalizar_para_hash(texto):
    normalizado = unicodedata.normalize("NFKD", texto or "")
    sin_marcas = "".join(c for c in normalizado if not unicodedata.combining(c))
    minuscula = sin_marcas.lower()
    solo_valido = re.sub(r"[^a-z0-9 ]", "", minuscula)
    return re.sub(r"\s+", " ", solo_valido).strip()


def hash_texto(texto):
    """Clave de dedup (HANK-ADR-024): NFKD → sin diacríticos → minúsculas → sin puntuación →
    espacios colapsados → sha1[:12]. Invariante a mayúsculas, acentos, puntuación y espacios."""
    return hashlib.sha1(_normalizar_para_hash(texto).encode("utf-8")).hexdigest()[:12]


def crear_entrada(
    id_,
    grupo,
    variante,
    origen,
    categoria,
    pregunta,
    tags=None,
    tool_esperada=None,
    expectativa_preregistrada=None,
    respuesta_esperada=None,
    estado_curacion="sin_curar",
    notas=None,
    huerfana=False,
):
    """Construye una entrada completa del esquema (HANK-ADR-024). No conoce las fuentes: recibe ya
    resueltos los campos derivados por el llamador."""
    return {
        "id": id_,
        "grupo": grupo,
        "variante": variante,
        "origen": origen,
        "categoria": categoria,
        "pregunta": pregunta,
        "hash_texto": hash_texto(pregunta),
        "tags": list(tags or []),
        "tool_esperada": tool_esperada,
        "expectativa_preregistrada": expectativa_preregistrada,
        "respuesta_esperada": respuesta_esperada if respuesta_esperada is not None else default_respuesta_esperada(),
        "estado_curacion": estado_curacion,
        "notas": notas,
        "huerfana": huerfana,
    }


def next_id_num(preguntas):
    """Siguiente número de `id` (`M###`) a asignar: 1 + el máximo existente, sobre *todas* las
    entradas (incluidas las `generada`), para no colisionar nunca."""
    maximo = 0
    for p in preguntas:
        try:
            maximo = max(maximo, int(str(p.get("id", ""))[1:]))
        except ValueError:
            continue
    return maximo + 1


def next_grupo_generada(preguntas):
    """Siguiente número de `grupo` `G###` a asignar a una pregunta generada sin `grupo` propio."""
    maximo = 0
    for p in preguntas:
        grupo = p.get("grupo") or ""
        if grupo.startswith("G") and grupo[1:].isdigit():
            maximo = max(maximo, int(grupo[1:]))
    return maximo + 1


def sincronizar_fuente(preguntas_existentes, fuente_items):
    """Fusiona `fuente_items` (candidatas derivadas de las fuentes, en el orden determinista
    que decide el llamador) contra `preguntas_existentes` por `hash_texto`: preserva `id` y
    campos curados (`tool_esperada` si `estado_curacion != sin_curar`, `respuesta_esperada`,
    `estado_curacion`, `notas`) de las que ya existían, asigna `M###` nuevos a las que no, y
    marca `huerfana: true` (sin borrar) a las existentes de origen no-`generada` que ya no
    aparecen en `fuente_items`. Las entradas `generada` (agregadas a mano/skill) nunca se tocan
    si no están en `fuente_items` — no dependen de ninguna fuente de archivo.

    `hash_texto` puede repetirse entre dos variantes de una misma pregunta cuando la
    normalización no cambió nada entre ellas (p. ej. una pregunta sin campo/lote a sustituir):
    para no confundirlas se consume, por hash, un `previa` en el mismo orden (FIFO) en que
    `fuente_items` los produce — orden estable entre corridas.

    Cada item de `fuente_items` es un dict con: `grupo`, `variante`, `origen` (dict con al menos
    `tipo`/`archivo`/`id_origen`), `categoria`, `pregunta`, `tags`, `tool_esperada`,
    `expectativa_preregistrada`, `estado_curacion_inicial`."""
    pendientes_por_hash = defaultdict(deque)
    for p in preguntas_existentes:
        pendientes_por_hash[p["hash_texto"]].append(p)

    siguiente = next_id_num(preguntas_existentes)
    hoy = datetime.now().strftime(FECHA_ALTA_FMT)

    frescas = []

    for item in fuente_items:
        h = hash_texto(item["pregunta"])
        cola = pendientes_por_hash.get(h)
        previa = cola.popleft() if cola else None

        origen = dict(item["origen"])
        origen["fecha_alta"] = ((previa or {}).get("origen") or {}).get("fecha_alta") or hoy

        entry_id = previa["id"] if previa is not None else f"M{siguiente:03d}"
        entrada = crear_entrada(
            entry_id,
            item["grupo"],
            item["variante"],
            origen,
            item["categoria"],
            item["pregunta"],
            tags=item.get("tags"),
            tool_esperada=item.get("tool_esperada"),
            expectativa_preregistrada=item.get("expectativa_preregistrada"),
            estado_curacion=item.get("estado_curacion_inicial", "sin_curar"),
        )

        if previa is None:
            siguiente += 1
        else:
            estado_previo = previa.get("estado_curacion", "sin_curar")
            if estado_previo != "sin_curar":
                entrada["tool_esperada"] = previa.get("tool_esperada")
            entrada["respuesta_esperada"] = previa.get("respuesta_esperada") or default_respuesta_esperada()
            entrada["estado_curacion"] = estado_previo
            entrada["notas"] = previa.get("notas")

        frescas.append(entrada)

    preservadas = []
    for cola in pendientes_por_hash.values():
        for previa in cola:
            entrada = json.loads(json.dumps(previa))
            if (previa.get("origen") or {}).get("tipo") != "generada":
                entrada["huerfana"] = True
            preservadas.append(entrada)

    return frescas + preservadas


# --- Persistencia (JSON / Markdown) -----------------------------------------


def load_registry(registry_path):
    registry_path = Path(registry_path)
    if registry_path.exists():
        return json.loads(registry_path.read_text(encoding="utf-8"))
    return {
        "schema_version": SCHEMA_VERSION,
        "generado_por": "scripts/preguntas_modelo.py",
        "updated_at": None,
        "preguntas": [],
    }


def write_registry(data, registry_path):
    registry_path = Path(registry_path)
    registry_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_fd, tmp_path = tempfile.mkstemp(
        dir=registry_path.parent, prefix=".preguntas_modelo_tmp_", suffix=".json"
    )
    try:
        with os.fdopen(tmp_fd, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            f.write("\n")
        json.loads(Path(tmp_path).read_text(encoding="utf-8"))  # valida antes de reemplazar
        os.replace(tmp_path, registry_path)
    except Exception:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)
        raise


def write_markdown(content, md_path):
    md_path = Path(md_path)
    md_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_fd, tmp_path = tempfile.mkstemp(dir=md_path.parent, prefix=".preguntas_modelo_md_tmp_", suffix=".md")
    try:
        with os.fdopen(tmp_fd, "w", encoding="utf-8") as f:
            f.write(content)
        os.replace(tmp_path, md_path)
    except Exception:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)
        raise


# --- Comando: agregar --------------------------------------------------------


def agregar(registro=None, entrada=None):
    """Agrega preguntas nuevas con dedup por `hash_texto`. `entrada`: dict ya parseado
    `{"preguntas": [...]}`, o `None` para leerlo de stdin (uso real vía CLI)."""
    registry_path = Path(registro) if registro else REGISTRY_PATH
    registry = load_registry(registry_path)
    preguntas = registry.get("preguntas", [])

    payload = entrada if entrada is not None else json.load(sys.stdin)
    items = payload.get("preguntas", [])

    existentes_por_hash = {p["hash_texto"]: p["id"] for p in preguntas}
    siguiente = next_id_num(preguntas)
    siguiente_grupo = next_grupo_generada(preguntas)

    nuevas_ids = []
    duplicadas_ids = []

    for item in items:
        pregunta_texto = item["pregunta"]
        h = hash_texto(pregunta_texto)
        if h in existentes_por_hash:
            duplicadas_ids.append(existentes_por_hash[h])
            continue

        entry_id = f"M{siguiente:03d}"
        siguiente += 1

        grupo = item.get("grupo")
        if not grupo:
            grupo = f"G{siguiente_grupo:03d}"
            siguiente_grupo += 1

        variante = item.get("variante") or "generada"

        respuesta_esperada_in = item.get("respuesta_esperada")
        respuesta_esperada = default_respuesta_esperada()
        if respuesta_esperada_in:
            respuesta_esperada.update(respuesta_esperada_in)
        estado_curacion = "propuesta" if respuesta_esperada_in else "sin_curar"

        origen = {
            "tipo": "generada",
            "archivo": item.get("fuente"),
            "id_origen": None,
            "fecha_alta": datetime.now().strftime(FECHA_ALTA_FMT),
        }

        entrada_nueva = crear_entrada(
            entry_id,
            grupo,
            variante,
            origen,
            item["categoria"],
            pregunta_texto,
            tags=item.get("tags"),
            tool_esperada=item.get("tool_esperada"),
            expectativa_preregistrada=None,
            respuesta_esperada=respuesta_esperada,
            estado_curacion=estado_curacion,
        )
        preguntas.append(entrada_nueva)
        existentes_por_hash[h] = entry_id
        nuevas_ids.append(entry_id)

    registry["preguntas"] = preguntas
    registry["schema_version"] = registry.get("schema_version", SCHEMA_VERSION)
    registry["generado_por"] = registry.get("generado_por") or "scripts/preguntas_modelo.py"
    registry["updated_at"] = datetime.now().strftime(TIME_FMT)
    write_registry(registry, registry_path)

    resumen = f"agregar: {len(nuevas_ids)} nuevas, {len(duplicadas_ids)} duplicadas"
    if duplicadas_ids:
        resumen += f" ({', '.join(duplicadas_ids)})"
    print(resumen)
    return registry


# --- Comandos: listar / mostrar ----------------------------------------------


def listar(registro=None, categoria=None, variante=None, estado=None, categorias=False):
    registry_path = Path(registro) if registro else REGISTRY_PATH
    registry = load_registry(registry_path)
    preguntas = registry.get("preguntas", [])

    if categorias:
        for c in sorted({p.get("categoria") for p in preguntas if p.get("categoria")}):
            print(c)
        return

    filtradas = preguntas
    if categoria is not None:
        filtradas = [p for p in filtradas if p.get("categoria") == categoria]
    if variante is not None:
        filtradas = [p for p in filtradas if p.get("variante") == variante]
    if estado is not None:
        filtradas = [p for p in filtradas if p.get("estado_curacion") == estado]

    for p in sorted(filtradas, key=lambda p: int(str(p["id"])[1:])):
        grupo_variante = f"{p.get('grupo')}/{p.get('variante')}"
        print(f"{p['id']}\t{grupo_variante}\t{p.get('categoria')}\t{p.get('pregunta')}")


def mostrar(entry_id, registro=None):
    registry_path = Path(registro) if registro else REGISTRY_PATH
    registry = load_registry(registry_path)
    entrada = next((p for p in registry.get("preguntas", []) if p["id"] == entry_id), None)
    if entrada is None:
        print(f"mostrar: no existe la pregunta {entry_id} en el registro.", file=sys.stderr)
        sys.exit(1)
    print(json.dumps(entrada, ensure_ascii=False, indent=2))


# --- Comando: render ----------------------------------------------------------


def _truncar(texto, largo=PREGUNTA_TRUNCADA_LEN):
    texto = (texto or "").strip()
    if len(texto) <= largo:
        return texto
    return texto[: largo - 1].rstrip() + "…"


def _escapar_md(texto):
    return (texto or "").replace("|", "\\|")


def render_markdown(registry):
    preguntas = registry.get("preguntas", [])
    actualizado = registry.get("updated_at") or "—"

    por_estado = Counter(p.get("estado_curacion") for p in preguntas)
    por_variante = Counter(p.get("variante") for p in preguntas)

    lineas = [
        "# Preguntas modelo (golden set)",
        "",
        "> Generado por `scripts/preguntas_modelo.py render` — no editar a mano.",
        "",
        f"Última actualización: {actualizado}",
        "",
        f"Total: {len(preguntas)}",
        "",
        "Por estado de curación:",
        "",
    ]
    for estado in ESTADOS_CURACION_ORDEN:
        if estado in por_estado:
            lineas.append(f"- `{estado}`: {por_estado[estado]}")
    for estado, n in por_estado.items():
        if estado not in ESTADOS_CURACION_ORDEN:
            lineas.append(f"- `{estado}`: {n}")

    lineas.append("")
    lineas.append("Por variante:")
    lineas.append("")
    for variante in VARIANTES_ORDEN:
        if variante in por_variante:
            lineas.append(f"- `{variante}`: {por_variante[variante]}")
    for variante, n in por_variante.items():
        if variante not in VARIANTES_ORDEN:
            lineas.append(f"- `{variante}`: {n}")
    lineas.append("")

    por_categoria = {}
    for p in preguntas:
        por_categoria.setdefault(p.get("categoria") or "—", []).append(p)

    for categoria in sorted(por_categoria):
        lineas.append(f"## {categoria}")
        lineas.append("")
        lineas.append("| id | grupo/variante | pregunta | tool_esperada | estado_curacion |")
        lineas.append("|---|---|---|---|---|")
        for p in sorted(por_categoria[categoria], key=lambda p: int(str(p["id"])[1:])):
            pregunta = _escapar_md(_truncar(p.get("pregunta", "")))
            grupo_variante = f"{p.get('grupo')}/{p.get('variante')}"
            tool = p.get("tool_esperada") or "—"
            estado = p.get("estado_curacion") or "—"
            lineas.append(f"| {p['id']} | {grupo_variante} | {pregunta} | {tool} | {estado} |")
        lineas.append("")

    return "\n".join(lineas).rstrip("\n") + "\n"


def render(registro=None):
    registry_path = Path(registro) if registro else REGISTRY_PATH
    md_path = registry_path.with_name(MD_FILENAME)
    registry = load_registry(registry_path)
    content = render_markdown(registry)
    write_markdown(content, md_path)
    print(f"render: {md_path} generado ({len(registry.get('preguntas', []))} preguntas).")
    return content


# --- DOMINIO: fuentes de preguntas de este proyecto ---
#
# Conoce dónde viven las preguntas de este proyecto (ronda 1: `00-preguntas_ejemplo.md`; ronda
# 2: `01-preguntas/01-preguntas.md` + `01-preguntas_normalizadas.md` y el pre-registro de
# expectativas) y cómo traducirlas al esquema genérico de arriba. Para adaptar el golden set a
# otro dataset/dominio, alcanza con reescribir este bloque.

_SCRIPTS_DIR = str(Path(__file__).resolve().parent)
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

import validacion_preguntas as vp  # noqa: E402
import preguntas_io as pio  # noqa: E402

RONDA1_PATH = vp.EJEMPLO_PATH
RONDA2_LITERAL_PATH = REPO_ROOT / "docs/preguntas/01-preguntas/01-preguntas.md"
RONDA2_NORMALIZADA_PATH = REPO_ROOT / "docs/preguntas/01-preguntas/01-preguntas_normalizadas.md"
RONDA3_PATH = REPO_ROOT / "docs/preguntas/02-preguntas/02-preguntas.md"


def _fuente_ronda1(ejemplo_path=RONDA1_PATH):
    """Candidatas de la ronda 1 (`00-preguntas_ejemplo.md`), en orden por número. `grupo` =
    `E01..E20`, `variante = "unica"`, `tool_esperada`/`expectativa_preregistrada = None`
    (todavía no hay pre-registro para estas 20)."""
    archivo_rel = vp._rel(ejemplo_path)
    items = sorted(vp.parse_ejemplo(ejemplo_path), key=lambda it: it["numero"])

    fuente = []
    for it in items:
        numero = it["numero"]
        fuente.append({
            "grupo": f"E{numero:02d}",
            "variante": "unica",
            "origen": {
                "tipo": "ronda1",
                "archivo": archivo_rel,
                "id_origen": vp.build_id(ejemplo_path, numero),
            },
            "categoria": it["categoria"],
            "pregunta": it["pregunta"],
            "tags": ["respondible_declarada"] if it["respondida"] else [],
            "tool_esperada": None,
            "expectativa_preregistrada": None,
            "estado_curacion_inicial": "sin_curar",
        })
    return fuente


def _fuente_ronda2(literal_path=RONDA2_LITERAL_PATH, normalizada_path=RONDA2_NORMALIZADA_PATH):
    """Candidatas de la ronda 2 (`01-preguntas.md` + `01-preguntas_normalizadas.md`), en orden
    por número y, para cada número, `literal` antes que `normalizada`. `grupo` = el `Pxx` del
    parser; `tool_esperada`/`expectativa_preregistrada` migran literal desde
    `vp.PREREGISTRO_RONDA2` (incluido el string `"ninguna"`, que es un valor válido del dominio,
    no se normaliza a `None`)."""
    literales = {it["id"]: it for it in pio.parse(literal_path)}
    normalizadas = {it["id"]: it for it in pio.parse(normalizada_path)}
    archivo_literal = vp._rel(literal_path)
    archivo_normalizada = vp._rel(normalizada_path)

    numeros = sorted({int(pid[1:]) for pid in literales} | {int(pid[1:]) for pid in normalizadas})

    fuente = []
    for numero in numeros:
        pid = f"P{numero:02d}"
        datos = vp.PREREGISTRO_RONDA2.get(numero) or {}
        tool_esperada = datos.get("tool_esperada")

        for variante, por_id, archivo_rel in (
            ("literal", literales, archivo_literal),
            ("normalizada", normalizadas, archivo_normalizada),
        ):
            item = por_id.get(pid)
            if item is None:
                continue
            expectativa = None
            if datos:
                expectativa = {
                    "motivo": datos.get("motivo"),
                    "veredicto_esperado": (datos.get("veredicto_esperado") or {}).get(variante),
                }
            fuente.append({
                "grupo": pid,
                "variante": variante,
                "origen": {
                    "tipo": "ronda2",
                    "archivo": archivo_rel,
                    "id_origen": vp.build_id_ronda2(numero, variante),
                },
                "categoria": item["categoria"],
                "pregunta": item["texto"],
                "tags": [],
                "tool_esperada": tool_esperada,
                "expectativa_preregistrada": expectativa,
                "estado_curacion_inicial": "migrada" if tool_esperada else "sin_curar",
            })
    return fuente


def _candidatas_ronda3(path=None):
    path = Path(path) if path else RONDA3_PATH
    if not path.exists():
        return []
    archivo_rel = vp._rel(path)
    fuente = []
    for it in pio.parse(path):
        numero = int(it["id"][1:])
        fuente.append({
            "grupo": it["id"],
            "variante": "literal",
            "origen": {
                "tipo": "ronda3",
                "archivo": archivo_rel,
                "id_origen": f"02-preguntas:{numero:02d}:literal",
            },
            "categoria": it["categoria"],
            "pregunta": it["texto"],
            "tags": [],
            "tool_esperada": None,
            "expectativa_preregistrada": None,
            "estado_curacion_inicial": "sin_curar",
        })
    return fuente


def _fuente_ronda3(path=None, hashes_excluidos=frozenset()):
    """Candidatas de la ronda 3 (`02-preguntas.md`) cuyo `hash_texto` NO está en `hashes_excluidos`
    (los de ronda 1/2): las repetidas se reusan con el M existente (HANK-ADR-042). `[]` si el
    archivo no existe."""
    return [it for it in _candidatas_ronda3(path) if hash_texto(it["pregunta"]) not in hashes_excluidos]


def build(registro=None, ronda3_path=None):
    """Consolida ronda 1 + 2 + 3 en el registro (`--registro` o `REGISTRY_PATH` por default).
    Idempotente: correrlo dos veces seguidas deja el JSON igual salvo `updated_at` (ver
    `sincronizar_fuente`)."""
    registry_path = Path(registro) if registro else REGISTRY_PATH
    registry = load_registry(registry_path)

    ids_antes = {p["id"] for p in registry.get("preguntas", [])}
    fuente_items = _fuente_ronda1() + _fuente_ronda2()
    hashes_previos = {hash_texto(it["pregunta"]) for it in fuente_items}
    candidatas3 = _candidatas_ronda3(ronda3_path)
    ronda3 = _fuente_ronda3(ronda3_path, hashes_previos)
    reusadas = len(candidatas3) - len(ronda3)
    fuente_items = fuente_items + ronda3

    registry["preguntas"] = sincronizar_fuente(registry.get("preguntas", []), fuente_items)
    registry["schema_version"] = SCHEMA_VERSION
    registry["generado_por"] = "scripts/preguntas_modelo.py"
    registry["updated_at"] = datetime.now().strftime(TIME_FMT)
    write_registry(registry, registry_path)

    nuevas = sum(1 for p in registry["preguntas"] if p["id"] not in ids_antes)
    huerfanas = sum(1 for p in registry["preguntas"] if p.get("huerfana"))
    print(f"build: {len(registry['preguntas'])} preguntas ({nuevas} nuevas, {huerfanas} huérfanas; "
          f"ronda 3: {len(ronda3)} nuevas, {reusadas} reusadas por hash).")
    return registry


# --- FIN DOMINIO ---


# --- CLI -----------------------------------------------------------------------


def main():
    parser = argparse.ArgumentParser(
        description="Golden set de preguntas modelo: consolida, renderiza y amplía "
        "docs/preguntas/modelo/preguntas_modelo.json (HANK-ADR-024)."
    )
    sub = parser.add_subparsers(dest="comando", required=True)

    p_build = sub.add_parser("build", help="Consolida las fuentes en preguntas_modelo.json.")
    p_build.add_argument("--registro", default=None, help="Ruta alternativa al registro JSON.")

    p_render = sub.add_parser("render", help="Regenera PREGUNTAS_MODELO.md desde el registro.")
    p_render.add_argument("--registro", default=None, help="Ruta alternativa al registro JSON.")

    p_agregar = sub.add_parser(
        "agregar", help="Agrega preguntas nuevas (JSON por stdin), con dedup por hash_texto."
    )
    p_agregar.add_argument("--registro", default=None, help="Ruta alternativa al registro JSON.")

    p_listar = sub.add_parser("listar", help="Lista preguntas del registro, una por línea.")
    p_listar.add_argument("--registro", default=None, help="Ruta alternativa al registro JSON.")
    p_listar.add_argument("--categoria", default=None)
    p_listar.add_argument("--variante", default=None)
    p_listar.add_argument("--estado", default=None)
    p_listar.add_argument(
        "--categorias", action="store_true", help="Imprime solo el catálogo de categorías distintas."
    )

    p_mostrar = sub.add_parser("mostrar", help="Imprime una entrada completa en JSON.")
    p_mostrar.add_argument("id", help="id de la pregunta, ej. M001")
    p_mostrar.add_argument("--registro", default=None, help="Ruta alternativa al registro JSON.")

    args = parser.parse_args()

    if args.comando == "build":
        build(registro=args.registro)
    elif args.comando == "render":
        render(registro=args.registro)
    elif args.comando == "agregar":
        agregar(registro=args.registro)
    elif args.comando == "listar":
        listar(
            registro=args.registro,
            categoria=args.categoria,
            variante=args.variante,
            estado=args.estado,
            categorias=args.categorias,
        )
    elif args.comando == "mostrar":
        mostrar(args.id, registro=args.registro)


if __name__ == "__main__":
    main()
