#!/usr/bin/env python3
"""Registro de auditoría de preguntas modelo: sincroniza `auditoria.json` con el golden set
(`docs/preguntas/modelo/preguntas_modelo.json`, HANK-TECH-124) y los fragmentos de una corrida del
runner (`docs/preguntas/modelo/_fragmentos/<corrida>/<id>.json`, HANK-TECH-127), y renderiza los
reportes `AUDITORIA.md` / `FALTANTES.md`.

Ver HANK-ADR-023 (`02-System/decisions/HANK-ADR-023_registro_auditoria_hermano.md`) para el diseño
completo — registro **hermano** de `validacion.json` (HANK-ADR-018), indexado por (pregunta del
golden set, corrida) en vez de por los `.md` de una ronda. Mismo patrón derivados/curados:
cada entrada tiene **campos derivados** (se leen del golden set + fragmentos y se pisan en cada
`sync`: `id`, `grupo`, `variante`, `categoria`, `pregunta`, `tool_esperada`,
`estado_curacion_modelo`, `fragmento`, `status_fragmento`, `tool_call`,
`chart_error_en_algun_intento`, `respondida`) y **campos curados** (se preservan intactos:
`boleta`, `revision_manual`).

`mapeo_tickets` (clave de faltante → ticket) es curado y sembrado con las 8 claves de
HANK-TECH-118..123 (ver `MAPEO_TICKETS_SEED`) la primera vez que se crea el registro.

Uso:
    python3 scripts/auditoria_preguntas.py sync                 # sincroniza la corrida más reciente
    python3 scripts/auditoria_preguntas.py sync --corrida C     # sincroniza una corrida puntual
    python3 scripts/auditoria_preguntas.py render                # regenera AUDITORIA.md
    python3 scripts/auditoria_preguntas.py faltantes              # agrega faltantes y regenera FALTANTES.md

Además expone, para `run-auditoria.sh` (HANK-TECH-128, HANK-TECH-130):
    python3 scripts/auditoria_preguntas.py contexto <id>                     # pregunta/respuesta en JSON
    python3 scripts/auditoria_preguntas.py listar-auditables [...]           # ids a auditar, uno por línea
    python3 scripts/auditoria_preguntas.py extraer-boleta <raw.json> --agente auditor-respuestas
    python3 scripts/auditoria_preguntas.py registrar <id>                    # boleta por stdin
    python3 scripts/auditoria_preguntas.py mapear-ticket <clave> <TECH-NNN>  # curado, manual

Captura al backlog (HANK-TECH-130, HANK-ADR-025 — opt-in, invocado por `run-auditoria.sh --capturar`):
    python3 scripts/auditoria_preguntas.py brief-backlog [--corrida C] [--solo-sin-ticket]
    python3 scripts/auditoria_preguntas.py extraer-mapeo <raw.json>          # del output de backlog-manager
    python3 scripts/auditoria_preguntas.py aplicar-mapeo [--corrida C]       # mapeo por stdin
"""

import argparse
import json
import os
import re
import sys
import tempfile
from collections import Counter
from datetime import date, datetime
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
MODELO_PATH = REPO_ROOT / "docs/preguntas/modelo/preguntas_modelo.json"
FRAGMENTOS_DIR = REPO_ROOT / "docs/preguntas/modelo/_fragmentos"
REGISTRY_PATH = REPO_ROOT / "docs/preguntas/auditoria/auditoria.json"
AUDITORIA_MD_PATH = REPO_ROOT / "docs/preguntas/auditoria/AUDITORIA.md"
FALTANTES_MD_PATH = REPO_ROOT / "docs/preguntas/auditoria/FALTANTES.md"
TICKETS_JSON_PATH = REPO_ROOT / "02-System/tickets.json"

TIME_FMT = "%Y-%m-%d %H:%M"
PREGUNTA_TRUNCADA_LEN = 70

# `corrida` = YYYYMMDD-HHMMSS (contrato del fragmento, HANK-TECH-127). Se ignoran explícitamente
# los directorios `dryrun-*` (verificación manual sin API) y cualquier otro nombre que no
# matchee este patrón (ocultos incluidos).
CORRIDA_RE = re.compile(r"^\d{8}-\d{6}$")

# Fragmento (run_modelo.py/HANK-TECH-127): status "ok"/"ok_sin_texto"/"no_tool" cuenta como
# "hay una respuesta para evaluar"; "failed"/"error" no producen contenido auditable salvo la
# excepción cruda de "error" (ver `_es_auditable`).
STATUS_RESPONDIDA = {"ok", "ok_sin_texto", "no_tool"}

TAXONOMIA_FALTANTE = {"dato", "conocimiento_dominio", "tool", "prompt"}
VEREDICTOS_VALIDOS = {"aprueba", "aprueba_con_reservas", "rechaza"}

# Captura al backlog (HANK-TECH-130, HANK-ADR-025).
ACCIONES_MAPEO_VALIDAS = {"creado", "vinculado", "descartado"}
# Solo estas acciones dejan una entrada persistida en `mapeo_tickets` (`descartado` no crea
# entrada — el backlog-manager decidió que no había nada nuevo que capturar).
ACCIONES_MAPEO_PERSISTIBLES = {"creado", "vinculado"}
# Fuentes curadas de `mapeo_tickets` que `aplicar-mapeo` nunca pisa (ver `_fuente_protegida`).
FUENTE_MANUAL = "manual"
# Estados del registro central de tickets (`02-System/tickets.json`) que cuentan como
# "vigentes" para dedup (genérico: cualquier ticket todavía no cerrado/descartado).
ESTADOS_TICKET_VIGENTES = {"not_ready", "pending", "ready", "blocked"}
# Umbral de `n_preguntas` a partir del cual `brief-backlog` sugiere P1 en vez de P2.
PRIORIDAD_ALTA_MIN_PREGUNTAS = 5

# Agente único de auditoría (HANK-ADR-025): no hay selección de agente en runtime, así que
# `registrar` sella siempre esta atribución en la boleta curada.
AGENTE_AUDITOR = "auditor-respuestas"

# Sembrado inicial de `mapeo_tickets` (HANK-TECH-126, tarea 2): claves reutilizables de
# `faltantes[].clave` (ver `.claude/agents/auditor-respuestas.md`) ya cubiertas por tickets
# capturados en la ronda 2 del jurado (HANK-TECH-118..123).
MAPEO_TICKETS_SEED = {
    "filtro-compuesto-campo-lote": "HANK-TECH-118",
    "ranking-top-n": "HANK-TECH-119",
    "columna-lluvia": "HANK-TECH-120",
    "columna-temperatura": "HANK-TECH-120",
    "mes-calendario-multianio": "HANK-TECH-120",
    "soporte-animal-por-campo": "HANK-TECH-121",
    "multiples-tool-calls": "HANK-TECH-122",
    "bucketing-pasturas-implantadas": "HANK-TECH-123",
}
MAPEO_TICKETS_SEED_FUENTE = "seed HANK-TECH-126"
MAPEO_TICKETS_SEED_FECHA = "2026-09-14"


def _rel(path):
    """Ruta relativa al repo si es posible (registro portable); si no está bajo el repo
    (p. ej. archivos temporales de test), devuelve la ruta tal cual."""
    path = Path(path)
    try:
        return str(path.relative_to(REPO_ROOT))
    except ValueError:
        return str(path)


def _truncar(texto, largo=PREGUNTA_TRUNCADA_LEN):
    texto = (texto or "").strip()
    if len(texto) <= largo:
        return texto
    return texto[: largo - 1].rstrip() + "…"


def _escapar_md(texto):
    return (texto or "").replace("|", "\\|")


def build_id_auditoria(id_, corrida):
    """`<id>@<corrida>` — clave de una entrada de `auditorias` (HANK-ADR-023)."""
    return f"{id_}@{corrida}"


# --- Persistencia del registro (JSON) ---------------------------------------


def _registro_vacio():
    return {
        "schema_version": 1,
        "generado_por": "scripts/auditoria_preguntas.py",
        "updated_at": None,
        "corridas": [],
        "mapeo_tickets": {
            clave: {
                "ticket": ticket,
                "fuente": MAPEO_TICKETS_SEED_FUENTE,
                "fecha": MAPEO_TICKETS_SEED_FECHA,
            }
            for clave, ticket in MAPEO_TICKETS_SEED.items()
        },
        "faltantes_agregados": [],
        "auditorias": [],
    }


def load_registry(registry_path=REGISTRY_PATH):
    registry_path = Path(registry_path)
    if registry_path.exists():
        return json.loads(registry_path.read_text(encoding="utf-8"))
    return _registro_vacio()


def write_registry(data, registry_path=REGISTRY_PATH):
    registry_path = Path(registry_path)
    registry_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_fd, tmp_path = tempfile.mkstemp(
        dir=registry_path.parent, prefix=".auditoria_tmp_", suffix=".json"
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
    tmp_fd, tmp_path = tempfile.mkstemp(dir=md_path.parent, prefix=".auditoria_md_tmp_", suffix=".md")
    try:
        with os.fdopen(tmp_fd, "w", encoding="utf-8") as f:
            f.write(content)
        os.replace(tmp_path, md_path)
    except Exception:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)
        raise


# --- Resolución de corrida por defecto --------------------------------------


def _default_corrida_fragmentos(fragmentos_dir):
    """Mayor nombre de directorio de `fragmentos_dir` que matchee `^\\d{8}-\\d{6}$` (orden
    lexicográfico == cronológico para ese formato). Ignora `dryrun-*`, ocultos y cualquier
    otro nombre. `None` si no hay ninguno."""
    fragmentos_dir = Path(fragmentos_dir)
    if not fragmentos_dir.exists():
        return None
    candidatas = [p.name for p in fragmentos_dir.iterdir() if p.is_dir() and CORRIDA_RE.match(p.name)]
    return max(candidatas) if candidatas else None


def _ultima_corrida_registro(registry):
    """Mayor `corrida` ya registrada en `registry["corridas"]`, o `None` si no hay ninguna."""
    corridas = registry.get("corridas") or []
    if not corridas:
        return None
    return max(c["corrida"] for c in corridas)


# --- Comando: sync -----------------------------------------------------------


def build_derived_entries(corrida, modelo_path=MODELO_PATH, fragmentos_dir=FRAGMENTOS_DIR):
    """Dict id_auditoria -> campos derivados de una entrada, para una corrida puntual.
    Solo genera entrada para las preguntas del golden set que tienen fragmento escrito en
    `fragmentos_dir/corrida/<id>.json` (sin fragmento no hay nada que auditar). Devuelve
    también el `model` declarado en los fragmentos (el primero no vacío que encuentra;
    se asume constante dentro de una misma corrida)."""
    golden = json.loads(Path(modelo_path).read_text(encoding="utf-8"))["preguntas"]
    corrida_dir = Path(fragmentos_dir) / corrida

    entries = {}
    model = None

    for item in golden:
        frag_path = corrida_dir / f"{item['id']}.json"
        if not frag_path.exists():
            continue
        try:
            fragmento = json.loads(frag_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue

        if model is None:
            model = fragmento.get("model")

        status = fragmento.get("status")
        calls = fragmento.get("calls") or []
        ultima_call = calls[-1] if calls else None

        id_auditoria = build_id_auditoria(item["id"], corrida)
        entries[id_auditoria] = {
            "id_auditoria": id_auditoria,
            "id": item["id"],
            "corrida": corrida,
            "grupo": item.get("grupo"),
            "variante": item.get("variante"),
            "categoria": item.get("categoria"),
            "pregunta": item.get("pregunta"),
            "tool_esperada": item.get("tool_esperada"),
            "estado_curacion_modelo": item.get("estado_curacion"),
            "fragmento": _rel(frag_path),
            "status_fragmento": status,
            "tool_call": (
                {"tool": ultima_call["name"], "params": ultima_call.get("input", {})}
                if ultima_call else None
            ),
            "chart_error_en_algun_intento": any(bool(c.get("error")) for c in calls),
            "respondida": status in STATUS_RESPONDIDA,
        }

    return entries, model


DEFAULT_CURATED = {
    "boleta": None,
    "revision_manual": {"hecha": False, "fecha": None, "por": None, "notas": None},
}


def sync(corrida=None, modelo_path=MODELO_PATH, fragmentos_dir=FRAGMENTOS_DIR, registry_path=REGISTRY_PATH):
    """Sincroniza `registry_path` con el golden set + los fragmentos de `corrida` (default: la
    más reciente en `fragmentos_dir`). Crea/actualiza las entradas derivadas de esa corrida
    (preservando `boleta`/`revision_manual` de las que ya existían) sin tocar entradas de otras
    corridas, y registra/actualiza la corrida en `registry["corridas"]`. Lanza `ValueError` si
    no hay ninguna corrida disponible (ni pasada por `--corrida` ni detectable en
    `fragmentos_dir`)."""
    if corrida is None:
        corrida = _default_corrida_fragmentos(fragmentos_dir)
        if corrida is None:
            raise ValueError(
                f"No hay corridas disponibles en {fragmentos_dir} "
                "(se esperaba un directorio con nombre YYYYMMDD-HHMMSS)."
            )

    entries, model = build_derived_entries(corrida, modelo_path, fragmentos_dir)

    registry = load_registry(registry_path)
    todas = registry.get("auditorias", [])
    otras = [a for a in todas if a.get("corrida") != corrida]
    existentes = {a["id_auditoria"]: a for a in todas if a.get("corrida") == corrida}

    nuevas = 0
    actualizadas = 0
    resultado_corrida = []

    for id_auditoria, derivados in entries.items():
        previa = existentes.get(id_auditoria)
        if previa is None:
            entrada = dict(derivados)
            for campo, valor_default in DEFAULT_CURATED.items():
                entrada[campo] = json.loads(json.dumps(valor_default))
            resultado_corrida.append(entrada)
            nuevas += 1
        else:
            cambio = any(previa.get(campo) != valor for campo, valor in derivados.items())
            entrada = dict(previa)
            entrada.update(derivados)
            resultado_corrida.append(entrada)
            if cambio:
                actualizadas += 1

    resultado_corrida.sort(key=lambda a: a["id"])
    registry["auditorias"] = otras + resultado_corrida

    corridas = [c for c in (registry.get("corridas") or []) if c.get("corrida") != corrida]
    corridas.append({
        "corrida": corrida,
        "fecha": datetime.now().strftime(TIME_FMT),
        "model": model,
        "n_fragmentos": len(entries),
    })
    corridas.sort(key=lambda c: c["corrida"])
    registry["corridas"] = corridas

    registry.setdefault("mapeo_tickets", {})
    registry.setdefault("faltantes_agregados", [])
    registry["generado_por"] = "scripts/auditoria_preguntas.py"
    registry["updated_at"] = datetime.now().strftime(TIME_FMT)

    write_registry(registry, registry_path)

    print(f"sync: corrida={corrida} {nuevas} nuevas, {actualizadas} actualizadas, {len(entries)} fragmentos.")
    return registry


# --- Comando: contexto ---------------------------------------------------------


def contexto(id_, corrida=None, modelo_path=MODELO_PATH, fragmentos_dir=FRAGMENTOS_DIR):
    """`{"id", "corrida", "pregunta_modelo": <entrada completa del golden set>,
    "respuesta": {"calls", "summary", "explanation", "status"}}` para `id_`. Lee directamente
    el golden set y el fragmento (no pasa por el registro) para exponer la entrada completa del
    golden, no solo el subconjunto de campos derivados que guarda `auditoria.json`. Lanza
    `KeyError` si `id_` no existe en el golden set, `ValueError` si no hay corrida resoluble,
    `FileNotFoundError` si no hay fragmento para `id_` en esa corrida."""
    golden = json.loads(Path(modelo_path).read_text(encoding="utf-8"))["preguntas"]
    entrada_golden = next((p for p in golden if p["id"] == id_), None)
    if entrada_golden is None:
        raise KeyError(f"No existe la pregunta {id_} en el golden set ({modelo_path}).")

    if corrida is None:
        corrida = _default_corrida_fragmentos(fragmentos_dir)
        if corrida is None:
            raise ValueError(f"No hay corridas disponibles en {fragmentos_dir}.")

    frag_path = Path(fragmentos_dir) / corrida / f"{id_}.json"
    if not frag_path.exists():
        raise FileNotFoundError(f"No existe el fragmento {frag_path} para {id_}@{corrida}.")
    fragmento = json.loads(frag_path.read_text(encoding="utf-8"))

    return {
        "id": id_,
        "corrida": corrida,
        "pregunta_modelo": entrada_golden,
        "respuesta": {
            "calls": fragmento.get("calls"),
            "summary": fragmento.get("summary"),
            "explanation": fragmento.get("explanation"),
            "status": fragmento.get("status"),
        },
    }


def comando_contexto(id_, corrida=None, modelo_path=MODELO_PATH, fragmentos_dir=FRAGMENTOS_DIR):
    print(json.dumps(contexto(id_, corrida=corrida, modelo_path=modelo_path, fragmentos_dir=fragmentos_dir), ensure_ascii=False))


# --- Comando: listar-auditables -------------------------------------------------


def _es_auditable(entrada):
    return bool(entrada.get("respondida")) or entrada.get("status_fragmento") == "error"


def auditorias_de_corrida(registry, corrida):
    return [a for a in registry.get("auditorias", []) if a.get("corrida") == corrida]


def auditables(registry, *, corrida=None, todas=False, entry_id=None):
    """Lista de `id` (plano, sin `@corrida`) auditables, en `corrida` (default: la última
    registrada). `entry_id`: solo ese id (debe existir en la corrida y ser auditable — lanza
    `KeyError`/`ValueError`). `todas=True`: todas las auditables, incluso con `boleta` ya
    registrada. Por default: auditables sin `boleta` todavía."""
    if corrida is None:
        corrida = _ultima_corrida_registro(registry)

    candidatas = auditorias_de_corrida(registry, corrida) if corrida is not None else []

    if entry_id is not None:
        entrada = next((a for a in candidatas if a["id"] == entry_id), None)
        if entrada is None:
            raise KeyError(f"No existe {entry_id} en la corrida {corrida}.")
        if not _es_auditable(entrada):
            raise ValueError(f"{entry_id}@{corrida} no está respondida ni en status=error — no hay nada que auditar.")
        return [entrada["id"]]

    resultado = [a for a in candidatas if _es_auditable(a)]
    if not todas:
        resultado = [a for a in resultado if a.get("boleta") is None]
    return [a["id"] for a in sorted(resultado, key=lambda a: a["id"])]


def comando_listar_auditables(todas=False, entry_id=None, corrida=None, registry_path=REGISTRY_PATH):
    registry = load_registry(registry_path)
    for id_ in auditables(registry, corrida=corrida, todas=todas, entry_id=entry_id):
        print(id_)


# --- Comando: extraer-boleta ----------------------------------------------------


def _boleta_error(motivo):
    return {"veredicto": "error", "score": None, "dimension": "error", "motivo": motivo[:300], "faltantes": []}


def extraer_json(raw_path, pattern, validador, *, error_default, buscar="first"):
    """Extrae, parsea y valida un bloque JSON embebido en el `result` del output crudo de
    `claude --output-format json` (réplica en Python de `extraer_boleta()` en
    `run-jurado.sh`, generalizada para reusarse con distintos formatos de bloque —
    `extraer_boleta`/`extraer_mapeo`).

    `pattern`: regex (con `re.DOTALL`) que matchea el/los bloque(s) candidatos dentro de
    `result`. `buscar`: `"first"` toma el primer match (formato boleta: un único bloque JSON
    grande); `"last"` toma el último (formato mapeo: el agente puede emitir texto/otros `{}`
    antes del bloque final pedido). `validador(dict) -> dict` valida/normaliza el payload
    parseado y puede lanzar `ValueError` con un mensaje legible. Nunca lanza — cualquier
    fallo (lectura, JSON inválido, ausencia de match, validación) produce
    `error_default(motivo)` en vez de propagar la excepción."""
    try:
        content = Path(raw_path).read_text(encoding="utf-8").strip()
    except OSError as e:
        return error_default(f"no se pudo leer el output crudo: {e}")

    if not content:
        return error_default("output vacío del agente")

    try:
        data = json.loads(content)
    except json.JSONDecodeError as e:
        return error_default(f"output no es JSON válido (se esperaba --output-format json): {e}")

    if data.get("is_error"):
        reason = data.get("terminal_reason") or (data.get("error") or {}).get("message") or "error de infraestructura"
        return error_default(str(reason))

    result = (data.get("result") or "").strip()
    matches = list(re.finditer(pattern, result, re.DOTALL))
    if not matches:
        return error_default("no se encontró el bloque JSON esperado en la respuesta del agente")
    m = matches[-1] if buscar == "last" else matches[0]

    try:
        payload = json.loads(m.group(0))
    except json.JSONDecodeError as e:
        return error_default(f"bloque JSON inválido: {e}")

    try:
        return validador(payload)
    except ValueError as e:
        return error_default(str(e))


def _validar_boleta(boleta):
    veredicto = boleta.get("veredicto")
    score = boleta.get("score")
    dimension = boleta.get("dimension")
    motivo = boleta.get("motivo")

    if veredicto not in VEREDICTOS_VALIDOS:
        raise ValueError(f"veredicto inválido o ausente en la boleta: {boleta!r}")
    if not isinstance(score, int) or isinstance(score, bool) or not (1 <= score <= 5):
        raise ValueError(f"score inválido o ausente en la boleta: {boleta!r}")
    if not dimension or not motivo:
        raise ValueError(f"dimension/motivo ausente en la boleta: {boleta!r}")

    faltantes_raw = boleta.get("faltantes")
    if faltantes_raw is None:
        if veredicto == "aprueba":
            faltantes_raw = []
        else:
            raise ValueError(f"faltantes ausente en la boleta (requerido salvo veredicto=aprueba): {boleta!r}")
    if not isinstance(faltantes_raw, list):
        raise ValueError(f"faltantes debe ser una lista: {boleta!r}")
    for item in faltantes_raw:
        if not isinstance(item, dict) or item.get("tipo") not in TAXONOMIA_FALTANTE or not item.get("clave"):
            raise ValueError(f"faltante inválido (tipo/clave) en la boleta: {item!r}")

    propuesta = boleta.get("propuesta_respuesta_esperada")
    if not isinstance(propuesta, dict):
        propuesta = None

    return {
        "veredicto": veredicto,
        "score": score,
        "dimension": dimension,
        "motivo": motivo,
        "coincide_tool_esperada": boleta.get("coincide_tool_esperada"),
        "faltantes": faltantes_raw,
        "propuesta_respuesta_esperada": propuesta,
    }


def extraer_boleta(raw_path, agente):
    """Extrae y valida la boleta del output crudo de `claude --output-format json` para
    `agente` (formato del auditor: agrega `coincide_tool_esperada`, `faltantes[]` con
    taxonomía cerrada y `propuesta_respuesta_esperada`). `agente` es solo documental (no hay
    variación de formato por agente todavía). Nunca lanza — cualquier fallo produce una
    boleta `{"veredicto": "error", ...}`."""
    return extraer_json(raw_path, r"\{.*\}", _validar_boleta, error_default=_boleta_error, buscar="first")


def comando_extraer_boleta(raw_path, agente):
    print(json.dumps(extraer_boleta(raw_path, agente), ensure_ascii=False))


# --- Comando: extraer-mapeo (captura al backlog, HANK-TECH-130) ----------------------


def _mapeo_vacio(motivo):
    print(f"extraer-mapeo: {motivo}", file=sys.stderr)
    return {"mapeo": []}


def _validar_mapeo(payload):
    if not isinstance(payload, dict) or not isinstance(payload.get("mapeo"), list):
        raise ValueError(f"payload no tiene la forma {{'mapeo': [...]}}: {payload!r}")

    items = []
    for item in payload["mapeo"]:
        if not isinstance(item, dict):
            continue
        clave = item.get("clave")
        accion = item.get("accion")
        ticket = item.get("ticket")
        if not clave or accion not in ACCIONES_MAPEO_VALIDAS:
            continue
        if accion in ACCIONES_MAPEO_PERSISTIBLES and not ticket:
            continue
        items.append({"clave": clave, "ticket": ticket, "accion": accion})
    return {"mapeo": items}


# Bloque `{"mapeo": [...]}`: el backlog-manager cierra siempre con su resumen `## Backlog`
# (backlog-rule.md), así que el JSON pedido es el **último** bloque de la respuesta, no el
# primer `{` (a diferencia de `extraer_boleta`) — de ahí el patrón acotado (busca
# específicamente la clave "mapeo") y `buscar="last"`.
PATRON_MAPEO = r'\{[^{}]*"mapeo"\s*:\s*\[.*?\]\s*\}'


def extraer_mapeo(raw_path):
    """Extrae y valida el mapeo clave->ticket del output crudo de `claude --output-format
    json` para el agente `backlog-manager` (ver `brief_backlog`). Nunca lanza — cualquier
    fallo (incluida la ausencia total de un bloque `{"mapeo": [...]}` válido) produce
    `{"mapeo": []}`, no interrumpe `run-auditoria.sh --capturar`."""
    return extraer_json(raw_path, PATRON_MAPEO, _validar_mapeo, error_default=_mapeo_vacio, buscar="last")


def comando_extraer_mapeo(raw_path):
    print(json.dumps(extraer_mapeo(raw_path), ensure_ascii=False))


# --- Comando: registrar ---------------------------------------------------------


def set_boleta(id_, boleta, corrida=None, registry_path=REGISTRY_PATH):
    """Reemplaza (no acumula) la `boleta` de `id_@corrida` (default: última corrida
    registrada), agregando `agente` (siempre `AGENTE_AUDITOR`) y `fecha` (hoy). Lanza
    `KeyError` si la entrada no existe. Devuelve `(registry, corrida_resuelta)`."""
    registry = load_registry(registry_path)
    if corrida is None:
        corrida = _ultima_corrida_registro(registry)
    id_auditoria = build_id_auditoria(id_, corrida)
    entrada = next((a for a in registry.get("auditorias", []) if a["id_auditoria"] == id_auditoria), None)
    if entrada is None:
        raise KeyError(f"No existe {id_auditoria} en el registro.")
    entrada["boleta"] = dict(boleta, agente=AGENTE_AUDITOR, fecha=date.today().isoformat())
    write_registry(registry, registry_path)
    return registry, corrida


def comando_registrar(id_, corrida=None, registry_path=REGISTRY_PATH):
    payload = json.load(sys.stdin)
    _, corrida_resuelta = set_boleta(id_, payload, corrida=corrida, registry_path=registry_path)
    print(f"registrar: {id_}@{corrida_resuelta} → veredicto={payload.get('veredicto')}")


# --- Comando: faltantes ---------------------------------------------------------


def compute_faltantes(registry, corrida=None):
    """Agrega `faltantes[]` de todas las boletas registradas (de `corrida`, o de todas si no
    se especifica) por `(tipo, clave)`: `n_preguntas`, `ids` (de pregunta, plano), `descripciones`
    y `propuestas` únicas, y `ticket` resuelto desde `registry["mapeo_tickets"]` (`None` si no
    hay mapeo). Ordenado por `n_preguntas` desc, luego `clave`."""
    auditorias = registry.get("auditorias", [])
    if corrida is not None:
        auditorias = [a for a in auditorias if a.get("corrida") == corrida]

    agregados = {}
    for a in auditorias:
        boleta = a.get("boleta")
        if not boleta:
            continue
        for f in boleta.get("faltantes") or []:
            tipo = f.get("tipo")
            clave = f.get("clave")
            if not tipo or not clave:
                continue
            agg = agregados.setdefault((tipo, clave), {"tipo": tipo, "clave": clave, "ids": [], "descripciones": [], "propuestas": []})
            if a["id"] not in agg["ids"]:
                agg["ids"].append(a["id"])
            descripcion = f.get("descripcion")
            if descripcion and descripcion not in agg["descripciones"]:
                agg["descripciones"].append(descripcion)
            propuesta = f.get("propuesta")
            if propuesta and propuesta not in agg["propuestas"]:
                agg["propuestas"].append(propuesta)

    mapeo = registry.get("mapeo_tickets") or {}
    resultado = []
    for (tipo, clave), agg in agregados.items():
        entrada = dict(agg)
        entrada["n_preguntas"] = len(agg["ids"])
        entrada["ticket"] = (mapeo.get(clave) or {}).get("ticket")
        resultado.append(entrada)

    resultado.sort(key=lambda e: (-e["n_preguntas"], e["clave"]))
    return resultado


def render_faltantes_markdown(faltantes_agregados, corrida=None):
    lines = [
        "# Faltantes agregados — auditoría de preguntas modelo",
        "",
        "> Generado por `scripts/auditoria_preguntas.py faltantes` (automáticamente, a partir de "
        "`auditoria.json`). No editar a mano — correr `faltantes` de nuevo.",
        "",
    ]
    if corrida is not None:
        lines.append(f"Corrida: {corrida}")
        lines.append("")

    if not faltantes_agregados:
        lines.append("Sin corridas registradas todavía (no hay faltantes agregados).")
        lines.append("")
        return "\n".join(lines) + "\n"

    lines += [
        "| tipo | clave | n preguntas | ticket | ids | descripciones |",
        "|---|---|---|---|---|---|",
    ]
    for entrada in faltantes_agregados:
        ids = ", ".join(entrada.get("ids") or [])
        descripciones = "; ".join(_escapar_md(d) for d in (entrada.get("descripciones") or []))
        ticket = entrada.get("ticket") or "—"
        lines.append(
            f"| {entrada['tipo']} | {entrada['clave']} | {entrada['n_preguntas']} | {ticket} "
            f"| {ids} | {descripciones} |"
        )
    lines.append("")
    return "\n".join(lines) + "\n"


def faltantes(corrida=None, registry_path=REGISTRY_PATH, md_path=FALTANTES_MD_PATH):
    """Agrega `faltantes[]` (de `corrida`, o de todas las corridas si no se especifica), los
    guarda en `registry["faltantes_agregados"]` y regenera `md_path`."""
    registry = load_registry(registry_path)
    resultado = compute_faltantes(registry, corrida=corrida)

    registry["faltantes_agregados"] = resultado
    registry["updated_at"] = datetime.now().strftime(TIME_FMT)
    write_registry(registry, registry_path)

    write_markdown(render_faltantes_markdown(resultado, corrida=corrida), md_path)

    print(f"faltantes: {len(resultado)} clave(s) agregada(s).")
    return registry


# --- Comando: render -------------------------------------------------------------


def render_markdown(registry):
    corridas = registry.get("corridas") or []
    auditorias = registry.get("auditorias") or []

    lines = [
        "# Auditoría de preguntas modelo",
        "",
        "> Generado por `scripts/auditoria_preguntas.py render` (automáticamente, a partir de "
        "`auditoria.json`). No editar a mano — correr `sync`, `registrar` y `render` de nuevo.",
        "",
    ]

    if not corridas:
        lines.append("Sin corridas registradas todavía. Correr `sync` después de generar "
                      "fragmentos con `run_modelo.py` (HANK-TECH-127).")
        lines.append("")
        return "\n".join(lines) + "\n"

    actualizado = registry.get("updated_at") or "—"
    lines.append(f"Última sincronización: {actualizado}")
    lines.append("")

    con_boleta = [a for a in auditorias if a.get("boleta")]
    conteo_veredicto = Counter(a["boleta"].get("veredicto") for a in con_boleta)
    conteo_match = Counter(a["boleta"].get("coincide_tool_esperada") for a in con_boleta)

    lines += [
        "| Total auditorías | Con boleta | Aprueba | Aprueba con reservas | Rechaza | Tool = esperada | Tool ≠ esperada |",
        "|---|---|---|---|---|---|---|",
        f"| {len(auditorias)} | {len(con_boleta)} | {conteo_veredicto.get('aprueba', 0)} "
        f"| {conteo_veredicto.get('aprueba_con_reservas', 0)} | {conteo_veredicto.get('rechaza', 0)} "
        f"| {conteo_match.get(True, 0)} | {conteo_match.get(False, 0)} |",
        "",
    ]

    for corrida_id in sorted({a["corrida"] for a in auditorias}):
        lines.append(f"## Corrida {corrida_id}")
        lines.append("")
        lines.append("| id | variante | pregunta | tool esperada | tool usada | veredicto | score | n faltantes |")
        lines.append("|---|---|---|---|---|---|---|---|")
        de_esta_corrida = sorted(
            (a for a in auditorias if a["corrida"] == corrida_id), key=lambda a: a["id"]
        )
        for a in de_esta_corrida:
            pregunta = _escapar_md(_truncar(a.get("pregunta", "")))
            tool_esperada = a.get("tool_esperada") or "—"
            tool_usada = (a.get("tool_call") or {}).get("tool") or "—"
            boleta = a.get("boleta") or {}
            veredicto = boleta.get("veredicto", "—")
            score = boleta.get("score", "—")
            n_faltantes = len(boleta.get("faltantes") or [])
            lines.append(
                f"| {a['id']} | {a.get('variante') or '—'} | {pregunta} | {tool_esperada} "
                f"| {tool_usada} | {veredicto} | {score} | {n_faltantes} |"
            )
        lines.append("")

    return "\n".join(lines) + "\n"


def render(registry_path=REGISTRY_PATH, md_path=AUDITORIA_MD_PATH):
    registry = load_registry(registry_path)
    content = render_markdown(registry)
    write_markdown(content, md_path)
    print(f"render: {md_path} generado ({len(registry.get('auditorias', []))} auditorías en el registro).")
    return content


# --- Comando: mapear-ticket -------------------------------------------------------


def mapear_ticket(clave, ticket, registry_path=REGISTRY_PATH):
    """Asocia `clave` (de `faltantes[].clave`) a `ticket`, campo curado `mapeo_tickets`,
    fuente `manual` (a diferencia del sembrado inicial, fuente `MAPEO_TICKETS_SEED_FUENTE`)."""
    registry = load_registry(registry_path)
    registry.setdefault("mapeo_tickets", {})
    registry["mapeo_tickets"][clave] = {"ticket": ticket, "fuente": "manual", "fecha": date.today().isoformat()}
    write_registry(registry, registry_path)
    print(f"mapear-ticket: {clave} → {ticket}")
    return registry


# --- Comando: aplicar-mapeo (captura al backlog, HANK-TECH-130) -----------------------


def _fuente_protegida(entrada_previa):
    """`True` si `entrada_previa["fuente"]` es curada a mano y no debe pisarse:
    `manual` (`mapear-ticket`) o cualquier sembrado `"seed ..."` (`MAPEO_TICKETS_SEED_FUENTE`).
    Una entrada previa con fuente `backlog-manager@<otra_corrida>` sí se pisa (es la misma
    clase de fuente automática, no un curado manual)."""
    if not entrada_previa:
        return False
    fuente = str(entrada_previa.get("fuente") or "")
    return fuente == FUENTE_MANUAL or fuente.startswith("seed")


def aplicar_mapeo(mapeo, corrida, registry_path=REGISTRY_PATH):
    """Persiste `mapeo` (lista de `{"clave", "ticket", "accion"}`, ver `extraer_mapeo`) en
    `registry["mapeo_tickets"]`, fuente `backlog-manager@<corrida>`. Solo persiste
    `accion` en `ACCIONES_MAPEO_PERSISTIBLES` (`descartado` no crea entrada — el
    backlog-manager decidió que no había nada nuevo que capturar). No pisa entradas
    existentes con fuente protegida (ver `_fuente_protegida`). Devuelve
    `(registry, agregados, saltados)`."""
    registry = load_registry(registry_path)
    registry.setdefault("mapeo_tickets", {})

    agregados = 0
    saltados = 0
    for item in mapeo:
        if item.get("accion") not in ACCIONES_MAPEO_PERSISTIBLES:
            continue
        clave = item.get("clave")
        ticket = item.get("ticket")
        if not clave or not ticket:
            continue
        if _fuente_protegida(registry["mapeo_tickets"].get(clave)):
            saltados += 1
            continue
        registry["mapeo_tickets"][clave] = {
            "ticket": ticket,
            "fuente": f"backlog-manager@{corrida}",
            "fecha": date.today().isoformat(),
        }
        agregados += 1

    write_registry(registry, registry_path)
    return registry, agregados, saltados


def comando_aplicar_mapeo(corrida=None, registry_path=REGISTRY_PATH):
    payload = json.load(sys.stdin)
    mapeo = payload.get("mapeo") or []
    registry_actual = load_registry(registry_path)
    corrida_resuelta = corrida or _ultima_corrida_registro(registry_actual) or "sin-corrida"
    _, agregados, saltados = aplicar_mapeo(mapeo, corrida_resuelta, registry_path=registry_path)
    print(f"aplicar-mapeo: {agregados} clave(s) agregada(s), {saltados} saltada(s) (fuente protegida), corrida={corrida_resuelta}.")


# --- Comando: brief-backlog (captura al backlog, HANK-TECH-130) -----------------------


def _prioridad_sugerida(entrada):
    """`P1` si el faltante afecta muchas preguntas (`n_preguntas >= PRIORIDAD_ALTA_MIN_PREGUNTAS`)
    o es un faltante de `dato` (bloqueante por definición: sin el dato no hay respuesta
    posible); `P2` en el resto de los casos."""
    if entrada["n_preguntas"] >= PRIORIDAD_ALTA_MIN_PREGUNTAS or entrada["tipo"] == "dato":
        return "P1 — Necesario para MVP"
    return "P2 — Importante pero postergable"


def _tickets_vigentes(tickets_path=TICKETS_JSON_PATH):
    """Tickets del registro central (`02-System/tickets.json`) en un estado todavía no
    cerrado/descartado (`ESTADOS_TICKET_VIGENTES`) — candidatos a dedup para el
    backlog-manager. Genérico: no hardcodea ids de tickets concretos. `[]` si el registro no
    existe o no se puede leer (no interrumpe `brief-backlog`)."""
    try:
        data = json.loads(Path(tickets_path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []
    return [
        {"ticket_id": t.get("ticket_id"), "title": t.get("title"), "status": t.get("status")}
        for t in data.get("tickets", [])
        if t.get("status") in ESTADOS_TICKET_VIGENTES
    ]


def _evidencia_fragmentos(registry, corrida, ids):
    """Paths de fragmento (`docs/preguntas/modelo/_fragmentos/...`) de las auditorías `ids`
    en `corrida` (o de todo el registro si `corrida` es `None`) — evidencia citable en el
    brief."""
    auditorias = auditorias_de_corrida(registry, corrida) if corrida is not None else registry.get("auditorias", [])
    por_id = {a["id"]: a for a in auditorias if a.get("id") in ids}
    return [por_id[i]["fragmento"] for i in ids if i in por_id and por_id[i].get("fragmento")]


def brief_backlog(corrida=None, solo_sin_ticket=False, registry_path=REGISTRY_PATH, tickets_path=TICKETS_JSON_PATH):
    """Genera el brief en Markdown para `backlog-manager` (HANK-ADR-025) a partir de los faltantes
    agregados sin `ticket` todavía (pre-dedup determinista vía `mapeo_tickets` — ver
    `compute_faltantes`). `corrida`: default la última corrida registrada (igual criterio que
    `set_boleta`/`auditables`); `None` explícito si no hay ninguna agrega sobre todo el
    registro. `solo_sin_ticket` se acepta por compatibilidad con el flag documentado en
    HANK-TECH-130: el brief ya reporta únicamente faltantes sin ticket por diseño (ese es el
    "pre-dedup" del que habla HANK-ADR-025), así que no cambia el resultado.

    Devuelve el string `"sin faltantes pendientes"` (sin más contenido) cuando no hay ningún
    faltante agregado sin ticket."""
    del solo_sin_ticket  # ver docstring: comportamiento ya implícito en el filtro de abajo.

    registry = load_registry(registry_path)
    if corrida is None:
        corrida = _ultima_corrida_registro(registry)

    agregados = compute_faltantes(registry, corrida=corrida)
    pendientes = [a for a in agregados if not a.get("ticket")]

    if not pendientes:
        return "sin faltantes pendientes"

    lines = [
        "# Brief de faltantes para backlog-manager — auditoría de preguntas modelo",
        "",
        f"Corrida: {corrida if corrida is not None else '(todas)'}",
        "",
        "Para cada faltante de abajo: crear un ticket nuevo en estado `not_ready` si ningún "
        "ticket vigente ya lo cubre, o vincularlo a uno existente si corresponde. El próximo "
        "id de ticket libre se lee de `02-System/tickets.json` — no lo inventes.",
        "",
    ]

    for entrada in pendientes:
        descripcion = "; ".join(entrada.get("descripciones") or []) or "—"
        propuesta = "; ".join(entrada.get("propuestas") or []) or "—"
        fragmentos = _evidencia_fragmentos(registry, corrida, entrada["ids"])
        evidencia = "docs/preguntas/auditoria/FALTANTES.md"
        if fragmentos:
            evidencia += "; fragmentos: " + ", ".join(fragmentos)

        lines += [
            f"## Faltante: {entrada['clave']}",
            "",
            f"- tipo: {entrada['tipo']}",
            f"- n_preguntas: {entrada['n_preguntas']}",
            f"- ids: {', '.join(entrada['ids'])}",
            f"- descripción consolidada: {descripcion}",
            f"- propuesta: {propuesta}",
            f"- discovered_from: auditoria:{corrida}",
            f"- evidencia: {evidencia}",
            f"- prioridad sugerida: {_prioridad_sugerida(entrada)}",
            "",
        ]

    tickets_vigentes = _tickets_vigentes(tickets_path)
    lines.append("## Tickets vigentes (para dedup)")
    lines.append("")
    if tickets_vigentes:
        for t in tickets_vigentes:
            lines.append(f"- {t['ticket_id']} — {t['title']} — {t['status']}")
    else:
        lines.append("(sin tickets vigentes en el registro)")
    lines.append("")

    lines += [
        "## Formato de salida requerido",
        "",
        "Al terminar de crear/vincular los tickets (después de tu resumen habitual "
        "`## Backlog`), devolvé como **último bloque** de tu respuesta, sin texto adicional "
        "dentro del bloque, únicamente este JSON:",
        "",
        "```json",
        '{"mapeo": [{"clave": "...", "ticket": "TECH-NNN", "accion": "creado|vinculado|descartado"}]}',
        "```",
        "",
    ]

    return "\n".join(lines)


def comando_brief_backlog(corrida=None, solo_sin_ticket=False, registry_path=REGISTRY_PATH, tickets_path=TICKETS_JSON_PATH):
    print(brief_backlog(corrida=corrida, solo_sin_ticket=solo_sin_ticket, registry_path=registry_path, tickets_path=tickets_path))


# --- CLI -----------------------------------------------------------------------


def main():
    parser = argparse.ArgumentParser(
        description="Sincroniza y renderiza el registro de auditoría de preguntas modelo (HANK-ADR-023)."
    )
    sub = parser.add_subparsers(dest="comando", required=True)

    p_sync = sub.add_parser(
        "sync",
        help="Sincroniza auditoria.json con el golden set y los fragmentos de una corrida "
        "(default: la más reciente en _fragmentos/).",
    )
    p_sync.add_argument("--corrida", default=None, help="Corrida a sincronizar (YYYYMMDD-HHMMSS).")
    p_sync.add_argument("--registro", default=str(REGISTRY_PATH))
    p_sync.add_argument("--modelo", default=str(MODELO_PATH))
    p_sync.add_argument("--fragmentos", default=str(FRAGMENTOS_DIR))

    p_contexto = sub.add_parser(
        "contexto", help="Imprime el contexto (pregunta del golden + respuesta) de una pregunta, en JSON."
    )
    p_contexto.add_argument("id", help="id de la pregunta modelo, ej. M007")
    p_contexto.add_argument("--corrida", default=None)
    p_contexto.add_argument("--modelo", default=str(MODELO_PATH))
    p_contexto.add_argument("--fragmentos", default=str(FRAGMENTOS_DIR))

    p_listar = sub.add_parser("listar-auditables", help="Lista (un id por línea) las preguntas a auditar.")
    p_listar.add_argument("--corrida", default=None)
    p_listar.add_argument("--todas", action="store_true", help="Todas las auditables, no solo sin boleta.")
    p_listar.add_argument("--id", default=None, help="Solo esa pregunta (valida que exista y sea auditable).")
    p_listar.add_argument("--registro", default=str(REGISTRY_PATH))

    p_extraer = sub.add_parser(
        "extraer-boleta", help="Extrae y valida la boleta del output crudo de `claude --output-format json`."
    )
    p_extraer.add_argument("raw_path", help="Path al JSON crudo de salida del agente.")
    p_extraer.add_argument("--agente", required=True, help="Nombre del agente auditor (ej. auditor-respuestas).")

    p_registrar = sub.add_parser(
        "registrar", help="Reemplaza la boleta de una pregunta (payload JSON por stdin)."
    )
    p_registrar.add_argument("id", help="id de la pregunta modelo, ej. M007")
    p_registrar.add_argument("--corrida", default=None)
    p_registrar.add_argument("--registro", default=str(REGISTRY_PATH))

    p_faltantes = sub.add_parser(
        "faltantes", help="Agrega faltantes por (tipo, clave) y regenera FALTANTES.md."
    )
    p_faltantes.add_argument("--corrida", default=None, help="Solo esa corrida (default: todas).")
    p_faltantes.add_argument("--registro", default=str(REGISTRY_PATH))

    p_render = sub.add_parser("render", help="Regenera AUDITORIA.md desde auditoria.json.")
    p_render.add_argument("--registro", default=str(REGISTRY_PATH))

    p_mapear = sub.add_parser(
        "mapear-ticket", help="Asocia una clave de faltante a un ticket (curado, manual)."
    )
    p_mapear.add_argument("clave")
    p_mapear.add_argument("ticket")
    p_mapear.add_argument("--registro", default=str(REGISTRY_PATH))

    p_brief = sub.add_parser(
        "brief-backlog",
        help="Genera (Markdown) el brief de faltantes sin ticket para el agente backlog-manager (HANK-TECH-130).",
    )
    p_brief.add_argument("--corrida", default=None, help="Default: la última corrida registrada.")
    p_brief.add_argument(
        "--solo-sin-ticket", action="store_true",
        help="Aceptado por compatibilidad — el brief ya reporta solo faltantes sin ticket por diseño.",
    )
    p_brief.add_argument("--registro", default=str(REGISTRY_PATH))
    p_brief.add_argument("--tickets", default=str(TICKETS_JSON_PATH))

    p_extraer_mapeo = sub.add_parser(
        "extraer-mapeo",
        help="Extrae y valida el mapeo clave->ticket del output crudo de `claude --output-format json` (backlog-manager).",
    )
    p_extraer_mapeo.add_argument("raw_path", help="Path al JSON crudo de salida del agente.")

    p_aplicar_mapeo = sub.add_parser(
        "aplicar-mapeo",
        help="Persiste en mapeo_tickets el mapeo clave->ticket (payload JSON por stdin), fuente backlog-manager@<corrida>.",
    )
    p_aplicar_mapeo.add_argument("--corrida", default=None, help="Default: la última corrida registrada.")
    p_aplicar_mapeo.add_argument("--registro", default=str(REGISTRY_PATH))

    args = parser.parse_args()

    if args.comando == "sync":
        sync(corrida=args.corrida, modelo_path=Path(args.modelo), fragmentos_dir=Path(args.fragmentos), registry_path=Path(args.registro))
    elif args.comando == "contexto":
        comando_contexto(args.id, corrida=args.corrida, modelo_path=Path(args.modelo), fragmentos_dir=Path(args.fragmentos))
    elif args.comando == "listar-auditables":
        comando_listar_auditables(todas=args.todas, entry_id=args.id, corrida=args.corrida, registry_path=Path(args.registro))
    elif args.comando == "extraer-boleta":
        comando_extraer_boleta(args.raw_path, args.agente)
    elif args.comando == "registrar":
        comando_registrar(args.id, corrida=args.corrida, registry_path=Path(args.registro))
    elif args.comando == "faltantes":
        faltantes(corrida=args.corrida, registry_path=Path(args.registro))
    elif args.comando == "render":
        render(registry_path=Path(args.registro))
    elif args.comando == "mapear-ticket":
        mapear_ticket(args.clave, args.ticket, registry_path=Path(args.registro))
    elif args.comando == "brief-backlog":
        comando_brief_backlog(
            corrida=args.corrida, solo_sin_ticket=args.solo_sin_ticket,
            registry_path=Path(args.registro), tickets_path=Path(args.tickets),
        )
    elif args.comando == "extraer-mapeo":
        comando_extraer_mapeo(args.raw_path)
    elif args.comando == "aplicar-mapeo":
        comando_aplicar_mapeo(corrida=args.corrida, registry_path=Path(args.registro))


if __name__ == "__main__":
    main()
