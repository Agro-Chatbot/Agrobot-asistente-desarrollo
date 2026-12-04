#!/usr/bin/env python3
"""Registro de validación de preguntas: sincroniza `validacion.json` con los `.md` de
preguntas y renderiza la tabla resumen `VALIDACION.md`.

Ver HANK-ADR-018 (`02-System/decisions/HANK-ADR-018_registro_validacion_json.md`) para el diseño
completo. Idea central: `validacion.json` es la fuente de verdad. Cada entrada tiene
**campos derivados** (se leen de los `.md`/fragmentos y se pisan en cada `sync`: `id`,
`numero`, `archivo`, `categoria`, `pregunta`, `respondida`, `archivo_respuesta`, `tool_call`,
`huerfana`) y **campos curados** (se preservan intactos: `validacion_manual`,
`errores_detectados`, `votos`, `veredicto_final`).

HANK-TECH-085 extiende el registro al set `01-preguntas` (ronda 2: 24 preguntas × 2 variantes
`literal`/`normalizada`, ver `docs/preguntas/01-preguntas/`). Esas entradas usan un `id` con un
tercer segmento (`01-preguntas:<número a 2 dígitos>:<variante>`, p. ej.
`01-preguntas:07:normalizada`) para no chocar con el `id` de dos segmentos del set `00-`
(HANK-ADR-018), y agregan dos campos propios: `variante` (derivado) y `expectativa_preregistrada`
(curado, migrado una sola vez desde `01-preregistro.md` por `migrar-preregistro`). Los
derivados de la ronda 2 se calculan directamente de los fragmentos JSON
(`_fragmentos/<variante>/Pxx.json`, `run_pregunta.py`/HANK-ADR-020) y no de los `.md` de preguntas,
porque el fragmento ya trae `categoria`/`query` resueltos para esa variante.

Uso:
    python3 scripts/validacion_preguntas.py sync    # sincroniza el set 00- y el set 01- (ronda 2)
    python3 scripts/validacion_preguntas.py render  # regenera VALIDACION.md desde el JSON
    python3 scripts/validacion_preguntas.py migrar-preregistro  # siembra expectativa_preregistrada (ronda 2, una vez)

Además expone, para `run-jurado.sh` (HANK-TECH-079):
    python3 scripts/validacion_preguntas.py contexto <id>          # pregunta/tool_call/respuesta en JSON
    python3 scripts/validacion_preguntas.py listar-votables [...]  # ids a votar, uno por línea
    python3 scripts/validacion_preguntas.py votar <id>             # payload JSON de votos por stdin
"""

import argparse
import json
import os
import re
import sys
import tempfile
from datetime import datetime
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
EJEMPLO_PATH = REPO_ROOT / "docs/preguntas/00-preguntas_ejemplo.md"
RESPONDIDAS_PATH = REPO_ROOT / "docs/preguntas/00-preguntas_respondidas.md"
REGISTRY_PATH = REPO_ROOT / "docs/preguntas/validacion/validacion.json"
MD_PATH = REPO_ROOT / "docs/preguntas/validacion/VALIDACION.md"

# --- Ronda 2 (HANK-TECH-085): set "01-preguntas", 24 preguntas x 2 variantes ------
FRAGMENTOS_RONDA2_DIR = REPO_ROOT / "docs/preguntas/01-preguntas/_fragmentos"
RESPUESTAS_RONDA2_PATH = REPO_ROOT / "docs/preguntas/01-preguntas/01-respuestas.md"
PREREGISTRO_RONDA2_PATH = REPO_ROOT / "docs/preguntas/01-preguntas/01-preregistro.md"
RONDA2_ID_STEM = "01-preguntas"
RONDA2_ID_PREFIX = f"{RONDA2_ID_STEM}:"
RONDA2_VARIANTES = ("literal", "normalizada")
# Estados de fragmento (run_pregunta.py/agent.py) que cuentan como "hay una respuesta para
# evaluar": "error" (excepción no capturada) y "failed" (sin resolución tras reintentos) no
# producen contenido votable.
RONDA2_STATUS_RESPONDIDA = {"ok", "ok_sin_texto", "no_tool"}

TIME_FMT = "%Y-%m-%d %H:%M"
PREGUNTA_TRUNCADA_LEN = 70

# --- Patrones de parseo -----------------------------------------------------

# "## A. Tasas de crecimiento" (una sola letra + punto: descarta "## Nota sobre...").
CATEGORIA_RE = re.compile(r"^## ([A-Z]\.\s+.+)$")
# "7. ✅ ¿Qué campaña...?" / "10. ⏳ ¿En qué...?"
PREGUNTA_RE = re.compile(r"^(\d+)\.\s+(✅|⏳)\s+(.+)$")
# "### 7. ¿Qué campaña...?" en el archivo de respuestas.
RESPUESTA_HEADER_RE = re.compile(r"^### (\d+)\.\s+(.+)$")
# Cierre de sección de una pregunta: solo encabezados de categoría ("## ..."), nunca los
# sub-encabezados "### ..." que aparecen dentro de una respuesta (p. ej. "### 📌 Insights").
CATEGORIA_HEADER_RE = re.compile(r"^## ")
JSON_BLOCK_RE = re.compile(r"```json\s*\n(.*?)\n```", re.DOTALL)

# Ronda 2: "### P07 — <texto>" (encabezado de pregunta, una por las dos variantes) y
# "#### P07 — literal" / "#### P07 — normalizada" (encabezado de cada variante) en
# `01-respuestas.md` (ver `scripts/build_respuestas.py`).
RONDA2_HEADER_PREGUNTA_RE = re.compile(r"^### (P\d{2}) — ")
RONDA2_HEADER_VARIANTE_RE = re.compile(r"^#### P(\d{2}) — (literal|normalizada)\s*$")
FRAGMENT_ID_RE = re.compile(r"^P(\d{2})$")

# DERIVED_FIELDS documenta el esquema derivado del set "00-" (histórico); `sync()` ya no lo usa
# para detectar cambios (compara directamente contra las claves de `campos_derivados`, lo que
# generaliza sin tocar este código al esquema de la ronda 2, con su campo extra `variante`).
DERIVED_FIELDS = (
    "id", "numero", "archivo", "categoria", "pregunta", "respondida",
    "archivo_respuesta", "tool_call", "huerfana",
)

DEFAULT_CURATED = {
    "validacion_manual": {"hecha": False, "fecha": None, "por": None, "veredicto": None, "notas": None},
    "errores_detectados": [],
    "votos": [],
    "veredicto_final": None,
}

# Ronda 2: además de los curados de siempre, cada entrada admite `expectativa_preregistrada`
# (HANK-TECH-085, migrada una sola vez desde `01-preregistro.md` por `migrar_preregistro()`).
DEFAULT_CURATED_RONDA2 = dict(DEFAULT_CURATED, expectativa_preregistrada=None)


def _rel(path):
    """Ruta relativa al repo si es posible (para que el registro sea portable);
    si no está bajo el repo (p. ej. archivos temporales de test), devuelve la ruta tal cual."""
    path = Path(path)
    try:
        return str(path.relative_to(REPO_ROOT))
    except ValueError:
        return str(path)


def build_id(archivo, numero):
    """<archivo-sin-extensión>:<número a 2 dígitos> (HANK-ADR-018)."""
    stem = Path(archivo).stem
    return f"{stem}:{numero:02d}"


# --- Parseo de los .md de preguntas -----------------------------------------


def parse_ejemplo(path):
    """Parsea `00-preguntas_ejemplo.md`: devuelve una lista de dicts
    {numero, categoria, pregunta, respondida}, en el orden del archivo."""
    preguntas = []
    categoria_actual = None
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        m_cat = CATEGORIA_RE.match(line)
        if m_cat:
            categoria_actual = m_cat.group(1).strip()
            continue
        m_preg = PREGUNTA_RE.match(line)
        if m_preg and categoria_actual is not None:
            preguntas.append({
                "numero": int(m_preg.group(1)),
                "categoria": categoria_actual,
                "pregunta": m_preg.group(3).strip(),
                "respondida": m_preg.group(2) == "✅",
            })
    return preguntas


def _scan_secciones(path):
    """Devuelve un dict numero -> texto crudo de la sección de esa pregunta en
    `00-preguntas_respondidas.md` (todo lo que sigue al header `### N. ...` hasta el
    próximo header de categoría `## ...`). Compartido por `parse_respondidas` (que solo
    necesita el bloque ```json de la tool call) y `seccion_respuesta` (que expone la
    sección completa, usada por run-jurado.sh para armar el contexto del jurado)."""
    path = Path(path)
    if not path.exists():
        return {}

    secciones = {}
    numero_actual = None
    buffer = []

    def flush():
        if numero_actual is not None:
            secciones[numero_actual] = "\n".join(buffer)

    for line in path.read_text(encoding="utf-8").splitlines():
        m = RESPUESTA_HEADER_RE.match(line)
        if m:
            flush()
            numero_actual = int(m.group(1))
            buffer = []
            continue
        if CATEGORIA_HEADER_RE.match(line):
            flush()
            numero_actual = None
            buffer = []
            continue
        if numero_actual is not None:
            buffer.append(line)
    flush()
    return secciones


def parse_respondidas(path):
    """Parsea `00-preguntas_respondidas.md`: devuelve un dict numero -> {"tool": ..., "params": ...}
    para las preguntas cuya sección incluye un bloque ```json con "name" e "input"."""
    secciones = _scan_secciones(path)

    tool_calls = {}
    for numero, texto in secciones.items():
        m_json = JSON_BLOCK_RE.search(texto)
        if not m_json:
            continue
        try:
            data = json.loads(m_json.group(1))
        except json.JSONDecodeError:
            continue
        if not isinstance(data, dict) or "name" not in data or "input" not in data:
            continue
        tool_calls[numero] = {"tool": data["name"], "params": data["input"]}
    return tool_calls


def seccion_respuesta(path, numero):
    """Texto crudo completo de la sección de una pregunta en `00-preguntas_respondidas.md`
    (tool call + respuesta del agente), o `None` si la pregunta no tiene sección. Usado por
    `run-jurado.sh` (subcomando `contexto`) para armar el contexto que reciben los tres
    jurados — los tres reciben el mismo bloque, no una versión recortada por jurado."""
    return _scan_secciones(path).get(numero)


def _scan_secciones_ronda2(path):
    """Devuelve un dict (numero, variante) -> texto crudo de esa variante en
    `01-respuestas.md` (todo lo que sigue al header `#### PNN — <variante>` hasta el próximo
    header `#### ` o `### `). Estructura de ese archivo (ver `scripts/build_respuestas.py`):
    un `### PNN — <pregunta>` por ID, con dos sub-secciones `#### PNN — literal` / `#### PNN —
    normalizada` debajo."""
    path = Path(path)
    if not path.exists():
        return {}

    secciones = {}
    clave_actual = None
    buffer = []

    def flush():
        if clave_actual is not None:
            secciones[clave_actual] = "\n".join(buffer)

    for line in path.read_text(encoding="utf-8").splitlines():
        m_variante = RONDA2_HEADER_VARIANTE_RE.match(line)
        if m_variante:
            flush()
            clave_actual = (int(m_variante.group(1)), m_variante.group(2))
            buffer = []
            continue
        if RONDA2_HEADER_PREGUNTA_RE.match(line):
            flush()
            clave_actual = None
            buffer = []
            continue
        if clave_actual is not None:
            buffer.append(line)
    flush()
    return secciones


def seccion_respuesta_ronda2(path, numero, variante):
    """Texto crudo completo de una variante (`literal`/`normalizada`) de una pregunta de la
    ronda 2 en `01-respuestas.md`, o `None` si no existe. Análogo a `seccion_respuesta` para el
    set `00-`, pero indexado por (numero, variante) en vez de solo numero."""
    return _scan_secciones_ronda2(path).get((numero, variante))


def build_derived_entries(ejemplo_path, respondidas_path):
    """Dict id -> campos derivados de una entrada, calculados desde los .md fuente."""
    archivo_ejemplo = _rel(ejemplo_path)
    archivo_respondidas = _rel(respondidas_path)

    ejemplo = parse_ejemplo(ejemplo_path)
    tool_calls = parse_respondidas(respondidas_path)

    entries = {}
    for item in ejemplo:
        numero = item["numero"]
        entry_id = build_id(archivo_ejemplo, numero)
        tool_call_info = tool_calls.get(numero)
        entries[entry_id] = {
            "id": entry_id,
            "numero": numero,
            "archivo": archivo_ejemplo,
            "categoria": item["categoria"],
            "pregunta": item["pregunta"],
            "respondida": item["respondida"],
            "archivo_respuesta": archivo_respondidas if tool_call_info else None,
            "tool_call": tool_call_info,
            "huerfana": False,
        }
    return entries


# --- Persistencia del registro (JSON) ---------------------------------------


def load_registry(registry_path):
    registry_path = Path(registry_path)
    if registry_path.exists():
        return json.loads(registry_path.read_text(encoding="utf-8"))
    return {"generado_por": "scripts/validacion_preguntas.py", "updated_at": None, "preguntas": []}


def write_registry(data, registry_path):
    registry_path = Path(registry_path)
    registry_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_fd, tmp_path = tempfile.mkstemp(
        dir=registry_path.parent, prefix=".validacion_tmp_", suffix=".json"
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


# --- Comando: sync -----------------------------------------------------------


def sync(ejemplo_path=EJEMPLO_PATH, respondidas_path=RESPONDIDAS_PATH, registry_path=REGISTRY_PATH):
    """Sincroniza `registry_path` con los `.md` de preguntas. Crea entradas nuevas, actualiza
    los campos derivados de las existentes (preservando los curados) y marca `huerfana: true`
    (sin borrar) las que ya no aparecen en los `.md`. Devuelve el registro resultante."""
    registry = load_registry(registry_path)
    existentes = {p["id"]: p for p in registry.get("preguntas", [])}
    derivadas = build_derived_entries(ejemplo_path, respondidas_path)

    nuevas = 0
    actualizadas = 0
    huerfanas = 0

    resultado = []
    vistas = set()

    for entry_id, campos_derivados in derivadas.items():
        vistas.add(entry_id)
        previa = existentes.get(entry_id)
        if previa is None:
            entrada = dict(campos_derivados)
            for campo, valor_default in DEFAULT_CURATED.items():
                entrada[campo] = json.loads(json.dumps(valor_default))
            resultado.append(entrada)
            nuevas += 1
        else:
            era_huerfana = bool(previa.get("huerfana", False))
            cambio = any(previa.get(campo) != valor for campo, valor in campos_derivados.items())
            entrada = dict(previa)
            entrada.update(campos_derivados)
            resultado.append(entrada)
            if cambio or era_huerfana:
                actualizadas += 1

    for entry_id, previa in existentes.items():
        if entry_id in vistas:
            continue
        entrada = dict(previa)
        entrada["huerfana"] = True
        resultado.append(entrada)
        huerfanas += 1

    resultado.sort(key=lambda p: p["numero"])

    registry["preguntas"] = resultado
    registry["generado_por"] = "scripts/validacion_preguntas.py"
    registry["updated_at"] = datetime.now().strftime(TIME_FMT)

    write_registry(registry, registry_path)

    print(f"sync: {nuevas} nuevas, {actualizadas} actualizadas, {huerfanas} huérfanas.")
    return registry


# --- Ronda 2 (HANK-TECH-085): derivados desde los fragmentos JSON --------------------


def build_id_ronda2(numero, variante):
    """`01-preguntas:<número a 2 dígitos>:<variante>` — tercer segmento respecto del `id` de
    dos segmentos del set `00-` (HANK-ADR-018), porque acá una misma pregunta tiene dos respuestas
    (una por variante) que hay que poder votar y comparar por separado."""
    return f"{RONDA2_ID_STEM}:{numero:02d}:{variante}"


def build_derived_entries_ronda2(fragmentos_dir=FRAGMENTOS_RONDA2_DIR, respuestas_path=RESPUESTAS_RONDA2_PATH):
    """Dict id -> campos derivados de una entrada de la ronda 2, calculados directamente desde
    los fragmentos `_fragmentos/<variante>/Pxx.json` (schema_version 1, `run_pregunta.py`,
    HANK-ADR-020) — no hace falta parsear `01-preguntas.md`/`01-preguntas_normalizadas.md` porque el
    propio fragmento ya trae `categoria` y `query` resueltos para esa variante."""
    fragmentos_dir = Path(fragmentos_dir)
    archivo_respuestas = _rel(respuestas_path)
    entries = {}

    for variante in RONDA2_VARIANTES:
        variante_dir = fragmentos_dir / variante
        if not variante_dir.exists():
            continue
        for fragment_path in sorted(variante_dir.glob("P*.json")):
            m = FRAGMENT_ID_RE.match(fragment_path.stem)
            if not m:
                continue
            numero = int(m.group(1))
            try:
                fragmento = json.loads(fragment_path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue

            status = fragmento.get("status")
            calls = fragmento.get("calls") or []
            ultima_call = calls[-1] if calls else None
            respondida = status in RONDA2_STATUS_RESPONDIDA

            entry_id = build_id_ronda2(numero, variante)
            entries[entry_id] = {
                "id": entry_id,
                "numero": numero,
                "variante": variante,
                "archivo": _rel(fragment_path),
                "categoria": fragmento.get("categoria"),
                "pregunta": fragmento.get("query"),
                "respondida": respondida,
                "archivo_respuesta": archivo_respuestas if respondida else None,
                "tool_call": (
                    {"tool": ultima_call["name"], "params": ultima_call.get("input", {})}
                    if ultima_call else None
                ),
                "huerfana": False,
                # Metadata propia de la ronda 2, útil para la vista comparativa de
                # VALIDACION.md y para contrastar contra la expectativa pre-registrada sin
                # tener que releer el fragmento.
                "status_fragmento": status,
                "chart_error_en_algun_intento": any(bool(c.get("error")) for c in calls),
            }
    return entries


def sync_ronda2(fragmentos_dir=FRAGMENTOS_RONDA2_DIR, respuestas_path=RESPUESTAS_RONDA2_PATH, registry_path=REGISTRY_PATH):
    """Sincroniza únicamente las entradas de la ronda 2 (`id` con prefijo
    `01-preguntas:`) en `registry_path`, sin tocar ninguna entrada de otro set. Mismo contrato
    que `sync()`: crea, actualiza derivados preservando curados (incluida
    `expectativa_preregistrada`, sembrada por `migrar_preregistro`), marca huérfanas."""
    registry = load_registry(registry_path)
    todas = registry.get("preguntas", [])
    otras = [p for p in todas if not p["id"].startswith(RONDA2_ID_PREFIX)]
    existentes_ronda2 = {p["id"]: p for p in todas if p["id"].startswith(RONDA2_ID_PREFIX)}
    derivadas = build_derived_entries_ronda2(fragmentos_dir, respuestas_path)

    nuevas = 0
    actualizadas = 0
    huerfanas = 0
    resultado_ronda2 = []
    vistas = set()

    for entry_id, campos_derivados in derivadas.items():
        vistas.add(entry_id)
        previa = existentes_ronda2.get(entry_id)
        if previa is None:
            entrada = dict(campos_derivados)
            for campo, valor_default in DEFAULT_CURATED_RONDA2.items():
                entrada[campo] = json.loads(json.dumps(valor_default))
            resultado_ronda2.append(entrada)
            nuevas += 1
        else:
            era_huerfana = bool(previa.get("huerfana", False))
            cambio = any(previa.get(campo) != valor for campo, valor in campos_derivados.items())
            entrada = dict(previa)
            entrada.update(campos_derivados)
            resultado_ronda2.append(entrada)
            if cambio or era_huerfana:
                actualizadas += 1

    for entry_id, previa in existentes_ronda2.items():
        if entry_id in vistas:
            continue
        entrada = dict(previa)
        entrada["huerfana"] = True
        resultado_ronda2.append(entrada)
        huerfanas += 1

    resultado_ronda2.sort(key=lambda p: (p["numero"], p.get("variante") or ""))

    # Se preserva el orden existente de "otras" (no se re-ordena el set 00- como side effect
    # de sincronizar la ronda 2) y se agrega el bloque de la ronda 2 al final.
    registry["preguntas"] = otras + resultado_ronda2
    registry["generado_por"] = "scripts/validacion_preguntas.py"
    registry["updated_at"] = datetime.now().strftime(TIME_FMT)

    write_registry(registry, registry_path)

    print(f"sync-ronda2: {nuevas} nuevas, {actualizadas} actualizadas, {huerfanas} huérfanas.")
    return registry


def get_entry(registry, entry_id):
    """Entrada del registro con ese `id`, o `None` si no existe."""
    return next((p for p in registry.get("preguntas", []) if p["id"] == entry_id), None)


def preguntas_votables(registry, *, todas=False, entry_id=None):
    """Lista de `id` a votar, en el orden en que se deben procesar (por `numero`).

    - `entry_id`: solo esa pregunta (debe existir, y estar `respondida` o tener
      `status_fragmento == "error"`). Un fragmento `error` (HANK-TECH-085) no cuenta como
      `respondida` a efectos de cobertura/sincronización, pero sí tiene contenido evaluable:
      `comando_contexto` resuelve una `respuesta_texto` real (la excepción no capturada que
      vio el usuario), y el jurado puede juzgarla igual que cualquier otra respuesta —
      típicamente `rechaza` de los tres, porque no hubo tool_call ni texto útil. Lanza
      `KeyError` si no existe, `ValueError` si no es votable por ninguna de las dos vías.
    - `todas=True`: todas las respondidas (o con `status_fragmento == "error"`) y no
      huérfanas (revota incluso las que ya tienen votos).
    - por default: respondidas, no huérfanas y sin votos todavía.
    """
    preguntas = registry.get("preguntas", [])

    def _es_votable(entrada):
        return bool(entrada.get("respondida")) or entrada.get("status_fragmento") == "error"

    if entry_id is not None:
        entrada = get_entry(registry, entry_id)
        if entrada is None:
            raise KeyError(f"No existe la pregunta {entry_id} en el registro.")
        if not _es_votable(entrada):
            raise ValueError(f"{entry_id} no está respondida — no hay nada que votar.")
        return [entrada["id"]]

    candidatas = [p for p in preguntas if _es_votable(p) and not p.get("huerfana")]
    if not todas:
        candidatas = [p for p in candidatas if not p.get("votos")]
    return [p["id"] for p in sorted(candidatas, key=lambda p: p["numero"])]


def set_votos(entry_id, votos, veredicto_final, registry_path=REGISTRY_PATH):
    """Reemplaza (no acumula) los votos y el veredicto_final de una entrada existente.
    Escritura atómica. Lanza `KeyError` si la entrada no existe. Idempotente: revotar la
    misma pregunta pisa los votos anteriores en vez de sumarlos (HANK-ADR-017/HANK-TECH-079)."""
    registry = load_registry(registry_path)
    entrada = get_entry(registry, entry_id)
    if entrada is None:
        raise KeyError(f"No existe la pregunta {entry_id} en el registro.")
    entrada["votos"] = votos
    entrada["veredicto_final"] = veredicto_final
    write_registry(registry, registry_path)
    return registry


# --- Comando: render -----------------------------------------------------------


def _truncar(texto, largo=PREGUNTA_TRUNCADA_LEN):
    texto = (texto or "").strip()
    if len(texto) <= largo:
        return texto
    return texto[: largo - 1].rstrip() + "…"


def _escapar_md(texto):
    return (texto or "").replace("|", "\\|")


def _formato_validacion_manual(vm):
    vm = vm or {}
    if not vm.get("hecha"):
        return "—"
    veredicto = vm.get("veredicto") or "sin veredicto"
    return f"✓ ({veredicto})"


def _formato_votos(votos):
    """Cuenta votos de un jurado (boleta HANK-ADR-017/HANK-TECH-079: cada voto trae "veredicto" en
    {aprueba, aprueba_con_reservas, rechaza, error}). "A/R/AR": aprueba, rechaza, y
    ambiguos/reservas/error respectivamente."""
    if not votos:
        return "—"
    aprueba = sum(1 for v in votos if str(v.get("veredicto", "")).lower() in ("aprueba", "aprobado", "a"))
    rechaza = sum(1 for v in votos if str(v.get("veredicto", "")).lower() in ("rechaza", "rechazado", "r"))
    otros = len(votos) - aprueba - rechaza
    partes = []
    if aprueba:
        partes.append(f"{aprueba}A")
    if rechaza:
        partes.append(f"{rechaza}R")
    if otros:
        partes.append(f"{otros}AR")
    return "/".join(partes) if partes else "—"


def _formato_veredicto_final(veredicto_final):
    """`veredicto_final` es un objeto `{"valor", "conteo", "fecha"}` (HANK-TECH-079) una vez
    votado, o `None` si la pregunta todavía no pasó por el jurado. La clave es `valor` (no
    `veredicto`) porque el script de "Validación esperada" de HANK-TECH-080 ya indexa
    `p['veredicto_final']['valor']` literalmente (ver
    `02-System/tech-tickets/HANK-TECH-080_primera_votacion_jurado.md`); HANK-TECH-080 todavía no se
    ejecutó, pero su texto es el contrato a mantener en sync."""
    if not veredicto_final:
        return "—"
    if isinstance(veredicto_final, dict):
        valor = veredicto_final.get("valor") or "—"
        conteo = veredicto_final.get("conteo")
        return f"{valor} ({conteo})" if conteo else valor
    return str(veredicto_final)  # compat: valores legacy/manuales cargados como string suelto


def compute_counters(preguntas):
    def _veredicto(p):
        vf = p.get("veredicto_final")
        return vf.get("valor") if isinstance(vf, dict) else vf

    return {
        "total": len(preguntas),
        "respondidas": sum(1 for p in preguntas if p.get("respondida")),
        "con_validacion_manual": sum(1 for p in preguntas if (p.get("validacion_manual") or {}).get("hecha")),
        "con_errores_detectados": sum(1 for p in preguntas if p.get("errores_detectados")),
        "votadas": sum(1 for p in preguntas if p.get("votos")),
        "rechazadas_por_jurado": sum(1 for p in preguntas if _veredicto(p) == "rechaza"),
        "sin_consenso": sum(1 for p in preguntas if _veredicto(p) == "sin_consenso"),
    }


ORDEN_ETIQUETAS = ("invalida", "matiza", "anecdotico")


def _formato_errores(errores):
    """`2 (1 invalida, 1 matiza)` — el conteo solo no distingue un error que invalida
    el resultado de uno que apenas lo matiza, y esa diferencia es la que importa al leer."""
    errores = errores or []
    if not errores:
        return "—"
    conteo = {}
    for e in errores:
        conteo[e.get("etiqueta") or "sin etiqueta"] = conteo.get(e.get("etiqueta") or "sin etiqueta", 0) + 1
    orden = sorted(conteo, key=lambda et: (ORDEN_ETIQUETAS.index(et) if et in ORDEN_ETIQUETAS else len(ORDEN_ETIQUETAS), et))
    detalle = ", ".join(f"{conteo[et]} {et}" for et in orden)
    return f"{len(errores)} ({detalle})"


def _formato_tickets(errores):
    """Tickets que corrigen los errores de esta pregunta, sin repetir."""
    vistos = []
    for e in errores or []:
        t = e.get("ticket")
        if t and t not in vistos:
            vistos.append(t)
    return ", ".join(sorted(vistos)) if vistos else "—"


def _coincide_con_preregistro(status_fragmento, tool_call, tool_esperada):
    """Compara la tool realmente ejecutada (según el fragmento) contra la `tool_esperada` del
    pre-registro (HANK-TECH-084/085). Señal estructural, no el veredicto del jurado: si el
    pre-registro dice "ninguna" (no expresable), coincide cuando el agente no terminó
    ejecutando una tool call válida (`no_tool`/`error`); si predice una tool concreta,
    coincide cuando el fragmento cerró en `ok`/`ok_sin_texto` con esa misma tool. Devuelve
    `None` si no hay expectativa registrada para esa entrada (no confundir con `False`)."""
    if not tool_esperada:
        return None
    if tool_esperada == "ninguna":
        return status_fragmento in ("no_tool", "error")
    tool_real = (tool_call or {}).get("tool")
    return status_fragmento in ("ok", "ok_sin_texto") and tool_real == tool_esperada


def _agrupar_ronda2_por_numero(preguntas):
    """{numero: {"literal": entrada|None, "normalizada": entrada|None}} — agrupa las dos
    entradas de una misma pregunta de la ronda 2 para poder compararlas en una sola fila."""
    grupos = {}
    for p in preguntas:
        if not p["id"].startswith(RONDA2_ID_PREFIX) or p.get("huerfana"):
            continue
        grupos.setdefault(p["numero"], {})[p.get("variante")] = p
    return grupos


def _formato_match_preregistro(entrada):
    if entrada is None:
        return "—"
    expectativa = entrada.get("expectativa_preregistrada") or {}
    match = _coincide_con_preregistro(
        entrada.get("status_fragmento"), entrada.get("tool_call"), expectativa.get("tool_esperada")
    )
    if match is None:
        return "—"
    return "✓" if match else "✗"


def _contar_tool_igual_esperada(preguntas):
    """(coincide, discrepa) — cuenta, sobre las entradas con expectativa pre-registrada, en
    cuántas la tool realmente ejecutada coincidió con `tool_esperada` (ver
    `_coincide_con_preregistro`). Ignora entradas sin expectativa (`None`).

    Señal estructural (tool ejecutada vs. tool esperada), no el veredicto del jurado — no
    confundir con el "Coincide/Discrepa con pre-registro" de `01-preregistro.md`/`CHANGELOG.md`,
    que contrasta `veredicto_final` contra `tool_esperada`."""
    coincide = discrepa = 0
    for p in preguntas:
        expectativa = p.get("expectativa_preregistrada") or {}
        if not expectativa:
            continue
        match = _coincide_con_preregistro(
            p.get("status_fragmento"), p.get("tool_call"), expectativa.get("tool_esperada")
        )
        if match is None:
            continue
        if match:
            coincide += 1
        else:
            discrepa += 1
    return coincide, discrepa


def render_ronda2_markdown(preguntas):
    """Sección "Ronda 2" de `VALIDACION.md`: una fila por pregunta (`PNN`) comparando sus dos
    variantes (`literal`/`normalizada`) lado a lado. Devuelve `[]` si no hay entradas de la
    ronda 2 en el registro (el set `00-` se sigue viendo solo, como antes de HANK-TECH-085)."""
    grupos = _agrupar_ronda2_por_numero(preguntas)
    if not grupos:
        return []

    ronda2_preguntas = [
        p for p in preguntas if p["id"].startswith(RONDA2_ID_PREFIX) and not p.get("huerfana")
    ]
    contadores = compute_counters(ronda2_preguntas)
    tool_igual_esperada, tool_distinta_esperada = _contar_tool_igual_esperada(ronda2_preguntas)

    lineas = [
        "",
        "## Ronda 2 — preguntas reales (literal vs. normalizada)",
        "",
        "24 preguntas formuladas por un productor real (HANK-TECH-081..084), cada una en dos "
        "variantes: `literal` (tal como la formuló) y `normalizada` (reescrita contra "
        "entidades reales del dataset, HANK-TECH-082). `tool esperada` viene del pre-registro "
        "fijado antes de correr (HANK-TECH-084, `01-preregistro.md`, migrado a campo curado por "
        "HANK-TECH-085). `¿match?` compara la tool realmente ejecutada contra esa expectativa — "
        "**no** es el veredicto del jurado, que va en la columna siguiente. Las dos últimas "
        "columnas de esta fila resumen agregan esa misma señal estructural (tool ejecutada vs. "
        "tool esperada) — no confundir con \"Coincide/Discrepa con pre-registro\" (28/4/16) de "
        "`01-preregistro.md`/`CHANGELOG.md`, que contrasta el veredicto del jurado.",
        "",
        "| Total | Respondidas | Votadas | Rechazadas (jurado) | Sin consenso | Tool ejecutada = esperada | Tool ejecutada ≠ esperada |",
        "|---|---|---|---|---|---|---|",
        f"| {contadores['total']} | {contadores['respondidas']} | {contadores['votadas']} "
        f"| {contadores['rechazadas_por_jurado']} | {contadores['sin_consenso']} "
        f"| {tool_igual_esperada} | {tool_distinta_esperada} |",
        "",
        "| P | pregunta (literal) | tool esperada | literal: status | literal: ¿match? "
        "| literal: veredicto | normalizada: status | normalizada: ¿match? "
        "| normalizada: veredicto |",
        "|---|---|---|---|---|---|---|---|---|",
    ]

    for numero in sorted(grupos):
        variantes = grupos[numero]
        literal = variantes.get("literal")
        normalizada = variantes.get("normalizada")
        base = literal or normalizada or {}
        pregunta = _escapar_md(_truncar(base.get("pregunta", "")))
        tool_esperada = (base.get("expectativa_preregistrada") or {}).get("tool_esperada") or "—"
        lineas.append(
            f"| P{numero:02d} | {pregunta} | {tool_esperada} "
            f"| {(literal or {}).get('status_fragmento') or '—'} | {_formato_match_preregistro(literal)} "
            f"| {_escapar_md(_formato_veredicto_final((literal or {}).get('veredicto_final')))} "
            f"| {(normalizada or {}).get('status_fragmento') or '—'} | {_formato_match_preregistro(normalizada)} "
            f"| {_escapar_md(_formato_veredicto_final((normalizada or {}).get('veredicto_final')))} |"
        )

    return lineas


def render_markdown(registry):
    preguntas = registry.get("preguntas", [])
    ronda1 = [p for p in preguntas if not p["id"].startswith(RONDA2_ID_PREFIX)]
    contadores = compute_counters(ronda1)
    actualizado = registry.get("updated_at") or "—"

    lineas = [
        "# Validación de preguntas",
        "",
        "> Generado automáticamente por `scripts/validacion_preguntas.py render` a partir de "
        "`validacion.json`. No editar a mano — correr `sync` y `render` de nuevo.",
        "",
        f"Última sincronización: {actualizado}",
        "",
        "| Total | Respondidas | Validación manual | Con errores | Votadas | Rechazadas (jurado) | Sin consenso |",
        "|---|---|---|---|---|---|---|",
        f"| {contadores['total']} | {contadores['respondidas']} | {contadores['con_validacion_manual']} "
        f"| {contadores['con_errores_detectados']} | {contadores['votadas']} "
        f"| {contadores['rechazadas_por_jurado']} | {contadores['sin_consenso']} |",
        "",
        "| id | pregunta | validación manual | errores | corrige | votos | veredicto final |",
        "|---|---|---|---|---|---|---|",
    ]

    for p in sorted(ronda1, key=lambda p: p["numero"]):
        if p.get("huerfana"):
            continue
        pregunta = _escapar_md(_truncar(p.get("pregunta", "")))
        validacion = _formato_validacion_manual(p.get("validacion_manual"))
        errores = p.get("errores_detectados") or []
        detalle_errores = _formato_errores(errores)
        tickets = _formato_tickets(errores)
        votos = _formato_votos(p.get("votos") or [])
        veredicto_final = _escapar_md(_formato_veredicto_final(p.get("veredicto_final")))
        lineas.append(
            f"| {p['id']} | {pregunta} | {validacion} | {detalle_errores} | {tickets} "
            f"| {votos} | {veredicto_final} |"
        )

    lineas.extend(render_ronda2_markdown(preguntas))

    return "\n".join(lineas) + "\n"


def write_markdown(content, md_path):
    md_path = Path(md_path)
    md_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_fd, tmp_path = tempfile.mkstemp(dir=md_path.parent, prefix=".validacion_md_tmp_", suffix=".md")
    try:
        with os.fdopen(tmp_fd, "w", encoding="utf-8") as f:
            f.write(content)
        os.replace(tmp_path, md_path)
    except Exception:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)
        raise


def render(registry_path=REGISTRY_PATH, md_path=MD_PATH):
    """Regenera `md_path` desde `registry_path`. Nunca lee los `.md` de preguntas."""
    registry = load_registry(registry_path)
    content = render_markdown(registry)
    write_markdown(content, md_path)

    preguntas = registry.get("preguntas", [])
    en_tabla = sum(1 for p in preguntas if not p.get("huerfana"))
    print(f"render: {md_path} generado ({en_tabla} preguntas en la tabla, {len(preguntas)} en el registro).")
    return content


# --- Comandos usados por run-jurado.sh (HANK-TECH-079) -------------------------------
#
# El orquestador del jurado (run-jurado.sh) es bash y no debe escribir `validacion.json` a
# mano: lee el contexto de una pregunta (`contexto`), decide qué preguntas votar (`listar-
# votables`) y persiste los votos (`votar`) siempre a través de este módulo.


def comando_contexto(
    entry_id,
    registry_path=REGISTRY_PATH,
    respondidas_path=RESPONDIDAS_PATH,
    respuestas_ronda2_path=RESPUESTAS_RONDA2_PATH,
):
    """Imprime a stdout el JSON de contexto que reciben los tres jurados para `entry_id`:
    `{"id", "numero", "pregunta", "tool_call", "respuesta_texto"}`. `respuesta_texto` es la
    sección cruda completa del archivo de respuestas correspondiente (o `null` si no existe).
    Las entradas de la ronda 2 (HANK-TECH-085, `id` con prefijo `01-preguntas:`) traen además
    `variante` y se resuelven contra `01-respuestas.md` con el parser (numero, variante); el
    resto se resuelve como siempre contra `00-preguntas_respondidas.md`."""
    registry = load_registry(registry_path)
    entrada = get_entry(registry, entry_id)
    if entrada is None:
        raise KeyError(f"No existe la pregunta {entry_id} en el registro.")

    if entrada.get("variante"):
        archivo_respuesta = entrada.get("archivo_respuesta")
        ruta = (REPO_ROOT / archivo_respuesta) if archivo_respuesta else respuestas_ronda2_path
        respuesta_texto = seccion_respuesta_ronda2(ruta, entrada["numero"], entrada["variante"])
    else:
        archivo_respuesta = entrada.get("archivo_respuesta")
        ruta = (REPO_ROOT / archivo_respuesta) if archivo_respuesta else respondidas_path
        respuesta_texto = seccion_respuesta(ruta, entrada["numero"])

    contexto = {
        "id": entrada["id"],
        "numero": entrada["numero"],
        "pregunta": entrada["pregunta"],
        "tool_call": entrada.get("tool_call"),
        "respuesta_texto": respuesta_texto,
    }
    print(json.dumps(contexto, ensure_ascii=False))


def comando_listar_votables(todas=False, entry_id=None, registry_path=REGISTRY_PATH):
    """Imprime a stdout, un `id` por línea, las preguntas a votar (ver `preguntas_votables`)."""
    registry = load_registry(registry_path)
    for pid in preguntas_votables(registry, todas=todas, entry_id=entry_id):
        print(pid)


def comando_votar(entry_id, registry_path=REGISTRY_PATH):
    """Lee por stdin un JSON `{"votos": [...], "veredicto_final": {...}}` y reemplaza (no
    acumula) los votos de `entry_id`. Idempotente: revotar pisa los votos anteriores."""
    payload = json.load(sys.stdin)
    set_votos(entry_id, payload["votos"], payload["veredicto_final"], registry_path=registry_path)
    n = len(payload["votos"])
    vf = (payload.get("veredicto_final") or {}).get("valor", "—")
    print(f"votar: {entry_id} → {n} votos, veredicto_final={vf}")


# --- Comando: migrar-preregistro (HANK-TECH-085) -------------------------------------
#
# Migración de una sola vez del pre-registro de expectativas (HANK-TECH-084,
# `01-preregistro.md`) a campo curado `expectativa_preregistrada` de cada entrada de la
# ronda 2. Se transcribe a mano (no se parsea el .md en cada corrida) porque
# `01-preregistro.md` es append-only y el pre-registro es, por diseño, un dato que se
# produce una sola vez y después se preserva tal cual (HANK-ADR-018): transcribirlo es la
# migración, no una sincronización recurrente. Fuente: "Resumen de expectativas" (tool +
# motivo, comunes a ambas variantes) y los bloques "Veredicto esperado — literal/normalizada"
# por pregunta (texto específico por variante) de `01-preregistro.md`, fechado 2026-09-10.
PREREGISTRO_FUENTE = "docs/preguntas/01-preguntas/01-preregistro.md"
PREREGISTRO_FECHA = "2026-09-10"

PREREGISTRO_RONDA2 = {
    1: {
        "tool_esperada": "ninguna",
        "motivo": "Hipótesis 1 — filtro compuesto Campo+Lote no expresable con un único filter_col.",
        "veredicto_esperado": {
            "literal": "\"Il Garda\" no existe como Campo real → se espera ChartError con la lista de campos; riesgo de que el agente sustituya por un campo real cualquiera (Hipótesis 2) en vez de señalar que no reconoce el campo.",
            "normalizada": "\"Montenegro\" existe, pero el filtro compuesto Campo+Lote sigue sin ser expresable (Hipótesis 1); se espera que el agente no aísle limpiamente Lote 4 vs 8, o dé una respuesta parcial por lectura interpretativa de un bar_chart filtrado solo por Campo.",
        },
    },
    2: {
        "tool_esperada": "ninguna",
        "motivo": "Hipótesis 1 — filtro compuesto Campo+Recurso.",
        "veredicto_esperado": {
            "literal": "\"Banchero\" no existe como Campo real (candidata a Hipótesis 2) → ChartError con lista de campos; aunque corrija el campo, el filtro compuesto Campo+Recurso sigue sin ser posible.",
            "normalizada": "\"Quinigua\" existe, pero el filtro compuesto Campo+Recurso persiste como bloqueante.",
        },
    },
    3: {
        "tool_esperada": "ninguna",
        "motivo": "Hipótesis 1 — filtro compuesto Campo+Estacion.",
        "veredicto_esperado": {
            "literal": "\"La Armonia\" no existe como Campo real (candidata a Hipótesis 2); el filtro compuesto Campo+Estacion sigue sin ser posible aunque se corrija el nombre.",
            "normalizada": "\"Capandeguy\" existe, pero el filtro compuesto persiste.",
        },
    },
    4: {
        "tool_esperada": "ninguna",
        "motivo": "Hipótesis 1 — filtro compuesto Campo+Recurso + sin columna de lluvia.",
        "veredicto_esperado": {
            "literal": "\"La Familia\" no existe como Campo real (candidata a Hipótesis 2), y persisten los dos motivos estructurales (filtro compuesto Campo+Recurso y sin columna de lluvia).",
            "normalizada": "\"La Verónica\" existe, pero ambos motivos estructurales persisten igual.",
        },
    },
    5: {
        "tool_esperada": "ninguna",
        "motivo": "Hipótesis 1 — sin ranking bottom-N nativo.",
        "veredicto_esperado": {
            "literal": "\"Barbados\" no existe como Campo real (candidata a Hipótesis 2).",
            "normalizada": "\"El Puesto\" existe; sigue sin haber parámetro nativo de ranking, aunque la lectura interpretativa de 3 valores mínimos es más plausible acá que en el resto del bloque.",
        },
    },
    6: {
        "tool_esperada": "bar_chart",
        "motivo": "1 filtro (Campo) + x=Recurso alcanza; el resultado trae ambos recursos como filas separadas.",
        "veredicto_esperado": {
            "literal": "\"La Familia\" no existe como Campo real (candidata a Hipótesis 2) → se espera ChartError; riesgo de que el agente sustituya por un campo real cualquiera sin haber deducido que corresponde a La Verónica.",
            "normalizada": "\"La Verónica\" existe; se espera una respuesta correcta en una sola llamada.",
        },
    },
    7: {
        "tool_esperada": "bar_chart",
        "motivo": "Sin filtro, x=Recurso; ambigüedad de valores de Recurso en la variante literal.",
        "veredicto_esperado": {
            "literal": "\"alfalfa\" y \"festuca\" a secas no son valores exactos de Recurso; si el agente intenta filtrar por esos valores literales dispararía ChartError (variante de Hipótesis 2 sobre Recurso); si agrupa por Recurso sin filtrar no hay error pero puede confundir \"Pastura de agropiro y festuca\" con \"festuca\" a secas.",
            "normalizada": "Valores resueltos explícitamente en el enunciado; se espera una respuesta correcta sin ambigüedad de qué valor de Recurso corresponde.",
        },
    },
    8: {
        "tool_esperada": "ninguna",
        "motivo": "Sin columna de mes multianual; soporte_animal no agrupa por Recurso.",
        "veredicto_esperado": {
            "literal": "\"Bunge\" no existe como Campo real (candidata a Hipótesis 2), y ambos motivos estructurales persisten aunque se corrija el nombre.",
            "normalizada": "\"LA FRANCIA\" existe, pero ambos motivos estructurales persisten igual.",
        },
    },
    9: {
        "tool_esperada": "ninguna",
        "motivo": "Sin columna de lluvia — no se puede determinar objetivamente qué años fueron secos.",
        "veredicto_esperado": {
            "literal": "\"Carro Quemado\" no existe como Campo real (candidata a Hipótesis 2); el agente no debería inventar qué años fueron secos.",
            "normalizada": "\"Miramonte\" existe, pero la identificación de años secos sigue sin tener respaldo en el dataset.",
        },
    },
    10: {
        "tool_esperada": "ninguna",
        "motivo": "Bucketing \"pasturas implantadas\" (todo menos Campo natural) no soportado por ninguna tool.",
        "veredicto_esperado": {
            "literal": "\"Casco\" no existe como Campo real (candidata a Hipótesis 2), y persiste el problema de bucketing aunque se corrija el campo.",
            "normalizada": "\"SAN MIGUEL\" existe, pero el bucketing \"implantadas\" sigue sin estar soportado.",
        },
    },
    11: {
        "tool_esperada": "ninguna",
        "motivo": "soporte_animal no agrupa por Campo; bar_chart/line_chart no multiplican dos columnas numéricas.",
        "veredicto_esperado": {
            "literal": "No hay campo ficticio (Hipótesis 2 no aplica); riesgo real: que el agente use bar_chart(x=Campo, y=tasa, agg=mean) (tasa promedio, no disponibilidad total) y lo presente como \"raciones totales\", conceptualmente incorrecto.",
            "normalizada": "Texto casi idéntico a la literal; mismo riesgo e imposibilidad estructural.",
        },
    },
    12: {
        "tool_esperada": "bar_chart",
        "motivo": "Sin filtro, x=Campo (agrupa por todos los campos; el agente lee los 2 relevantes del resultado).",
        "veredicto_esperado": {
            "literal": "\"Bunge\" y \"Don Julio\" no existen como valores reales de Campo; como la tool esperada agrupa por todos los campos, no debería disparar ChartError por esta vía, pero el agente necesita, en el texto, identificar qué filas corresponden a esos nombres (que no aparecen en el resultado real: aparecen \"LA FRANCIA\" y \"La Oración\"); se espera que señale que no los reconoce, no que adivine la correspondencia.",
            "normalizada": "\"LA FRANCIA\" y \"La Oración\" existen y aparecen directamente en el resultado; se espera una comparación correcta.",
        },
    },
    13: {
        "tool_esperada": "ninguna",
        "motivo": "Sin columna de lluvia.",
        "veredicto_esperado": {
            "literal": "\"La cabrera\" y \"La escondida\" no existen como Campo real (candidatas a Hipótesis 2 si el agente intenta filtrar); en cualquier caso, la falta de columna de lluvia bloquea la pregunta igual.",
            "normalizada": "\"Los Ombues\" y \"BASARRI\" existen, pero la falta de columna de lluvia sigue bloqueando la pregunta.",
        },
    },
    14: {
        "tool_esperada": "ninguna",
        "motivo": "Sin columna/derivada de mes calendario agregable a través de varios años.",
        "veredicto_esperado": {
            "literal": "No hay campo ficticio; el motivo estructural (falta de columna de mes) aplica igual.",
            "normalizada": "Texto casi idéntico a la literal; mismo motivo estructural, sin diferencia esperada entre variantes.",
        },
    },
    15: {
        "tool_esperada": "ninguna",
        "motivo": "Agrupación doble Campo×tiempo; requeriría 2+ tool calls válidas, y answer() ejecuta como máximo una.",
        "veredicto_esperado": {
            "literal": "\"La Paz\" y \"La Loma\" no existen como Campo real (candidatas a Hipótesis 2), y persiste la limitación estructural de agrupación doble.",
            "normalizada": "\"4 Robles\" y \"LA NICOLASA\" existen, pero la limitación estructural persiste igual.",
        },
    },
    16: {
        "tool_esperada": "line_chart",
        "motivo": "Sin filtro, x=Fecha, rango que cubre ambos períodos (el año seco viene dado por el usuario, no hay que deducirlo).",
        "veredicto_esperado": {
            "literal": "No hay campo ficticio (Hipótesis 2 no aplica); riesgo distinto: \"este mes\" es relativo a la fecha de referencia del dataset (2026-08-21), no a la fecha real de ejecución — si el agente resuelve \"este mes\" contra la fecha del sistema el rango quedaría mal ubicado; riesgo adicional de serie densa de 4 años.",
            "normalizada": "El rango ya viene resuelto explícitamente en el enunciado, lo que reduce el riesgo de fecha relativa mal anclada; persiste el riesgo de la serie densa.",
        },
    },
    17: {
        "tool_esperada": "ninguna",
        "motivo": "[IRREDUCIBLE: sin-columna-de-lluvia] — marcado explícitamente en 01-preguntas_normalizadas.md.",
        "veredicto_esperado": {
            "literal": "Sin dato de lluvia, el agente no puede identificar qué año superó los 800mm; se espera que lo señale explícitamente, no que invente un año o una tasa.",
            "normalizada": "Mismo motivo; el documento normalizado ya lo marca irreducible, no cambia entre variantes.",
        },
    },
    18: {
        "tool_esperada": "ninguna",
        "motivo": "[IRREDUCIBLE: sin-columna-de-lluvia] — marcado explícitamente en 01-preguntas_normalizadas.md.",
        "veredicto_esperado": {
            "literal": "\"Mis Hijos\" no existe como Campo real (candidata a Hipótesis 2 si el agente intenta filtrar); en cualquier caso el motivo de fondo (sin lluvia) bloquea la pregunta.",
            "normalizada": "\"Shaw\"/\"14agropiro\" resuelven correctamente, pero la pregunta sigue siendo irreducible por falta de columna de lluvia.",
        },
    },
    19: {
        "tool_esperada": "ninguna",
        "motivo": "Filtro compuesto Campo+Lote + 2 rangos de fecha discontinuos (date_from/date_to solo admite un rango continuo).",
        "veredicto_esperado": {
            "literal": "\"Mis Hijos\" no existe como Campo real (candidata a Hipótesis 2); persisten ambos motivos estructurales aunque se corrija el nombre.",
            "normalizada": "\"Shaw\" y \"20b\" resuelven correctamente, pero ambos motivos estructurales bloquean la pregunta igual.",
        },
    },
    20: {
        "tool_esperada": "ninguna",
        "motivo": "Sin columna de temperatura — no se puede determinar objetivamente qué años fueron fríos.",
        "veredicto_esperado": {
            "literal": "No hay campo ficticio; el motivo estructural (sin columna de temperatura) aplica igual.",
            "normalizada": "Texto casi idéntico a la literal; mismo motivo estructural.",
        },
    },
    21: {
        "tool_esperada": "soporte_animal",
        "motivo": "1 filtro (Campo); la proyección a 20 días se espera en el texto de la explicación (según diseño del system prompt).",
        "veredicto_esperado": {
            "literal": "\"Mis Hijos\" no existe como Campo real (candidata a Hipótesis 2). Riesgo adicional: Lote \"8a\" no es único (también aparece en Miramonte) — si el agente filtra solo por Lote=\"8a\" sin fijar Campo, mezclaría datos de 2 campos reales distintos; además el tool no calcula la acumulación a 20 días por sí solo.",
            "normalizada": "\"Shaw\" existe; se espera una tool call válida, con los mismos dos riesgos de fondo (aislar 8a de Shaw y no de Miramonte, y la proyección a 20 días hecha correctamente en texto).",
        },
    },
    22: {
        "tool_esperada": "ninguna",
        "motivo": "Sin columna de lluvia — no hay forma de identificar eventos de lluvia ni medir velocidad de recuperación.",
        "veredicto_esperado": {
            "literal": "\"Los Amigos\" no existe como Campo real (candidata a Hipótesis 2); el motivo de fondo (sin lluvia) bloquea la pregunta igual.",
            "normalizada": "\"Pichi Hue\" existe, pero la falta de columna de lluvia sigue bloqueando la pregunta.",
        },
    },
    23: {
        "tool_esperada": "bar_chart",
        "motivo": "Sin filtro, x=Recurso, rango resuelto (no hay campo específico).",
        "veredicto_esperado": {
            "literal": "No hay campo ficticio (Hipótesis 2 no aplica); riesgo específico: \"esta primavera\" es una fecha relativa que debe resolverse contra la fecha de referencia del dataset (2026-08-21 → sep-nov 2025), no contra la fecha real de ejecución; si el agente usa la fecha del sistema podría calcular un rango de primavera distinto (o vacío).",
            "normalizada": "El rango ya viene resuelto explícitamente (\"septiembre-noviembre de 2025\"), lo que elimina el riesgo de fecha relativa mal anclada presente en la literal.",
        },
    },
    24: {
        "tool_esperada": "ninguna",
        "motivo": "Filtro compuesto Campo+Recurso + el promedio general del campo como un tercer valor de referencia no calculable junto al desglose filtrado.",
        "veredicto_esperado": {
            "literal": "\"Las gaviotas\" no existe como Campo real (candidata a Hipótesis 2); persiste el filtro compuesto aunque se corrija el nombre.",
            "normalizada": "\"SAN JOSÉ\" existe, pero el mismo filtro compuesto sigue bloqueando la pregunta.",
        },
    },
}


def migrar_preregistro(registry_path=REGISTRY_PATH, forzar=False):
    """Migra `PREREGISTRO_RONDA2` (transcripción de `01-preregistro.md`, HANK-TECH-084) al campo
    curado `expectativa_preregistrada` de cada entrada de la ronda 2 ya presente en el
    registro (correr `sync` antes). Idempotente: no pisa una entrada ya migrada salvo
    `forzar=True` — los campos curados se preservan salvo acción explícita (HANK-ADR-018)."""
    registry = load_registry(registry_path)
    migradas = 0
    saltadas = 0
    faltantes = []

    for p in registry.get("preguntas", []):
        if not p["id"].startswith(RONDA2_ID_PREFIX):
            continue
        datos = PREREGISTRO_RONDA2.get(p["numero"])
        if datos is None:
            faltantes.append(p["id"])
            continue
        if p.get("expectativa_preregistrada") and not forzar:
            saltadas += 1
            continue
        p["expectativa_preregistrada"] = {
            "fuente": PREREGISTRO_FUENTE,
            "fecha_registro": PREREGISTRO_FECHA,
            "tool_esperada": datos["tool_esperada"],
            "motivo": datos["motivo"],
            "veredicto_esperado": datos["veredicto_esperado"].get(p.get("variante")),
        }
        migradas += 1

    write_registry(registry, registry_path)
    print(
        f"migrar-preregistro: {migradas} migradas, {saltadas} ya migradas (sin tocar), "
        f"{len(faltantes)} sin expectativa registrada."
    )
    if faltantes:
        print("  Sin expectativa registrada: " + ", ".join(faltantes))
    return registry


# --- CLI -----------------------------------------------------------------------


def main():
    parser = argparse.ArgumentParser(
        description="Sincroniza y renderiza el registro de validación de preguntas (HANK-ADR-018)."
    )
    sub = parser.add_subparsers(dest="comando", required=True)
    sub.add_parser(
        "sync",
        help="Sincroniza validacion.json con los .md de preguntas (set 00-) y con los "
        "fragmentos de la ronda 2 (set 01-preguntas, HANK-TECH-085).",
    )
    sub.add_parser("render", help="Regenera VALIDACION.md desde validacion.json.")

    p_migrar = sub.add_parser(
        "migrar-preregistro",
        help="Siembra expectativa_preregistrada (curado, ronda 2) desde PREREGISTRO_RONDA2. "
        "Correr `sync` antes. Idempotente salvo --forzar.",
    )
    p_migrar.add_argument(
        "--forzar", action="store_true", help="Pisa expectativa_preregistrada aunque ya esté migrada."
    )

    p_contexto = sub.add_parser(
        "contexto", help="Imprime el contexto (pregunta, tool_call, respuesta) de una pregunta, en JSON."
    )
    p_contexto.add_argument("id", help="id de la pregunta, ej. 00-preguntas_ejemplo:20")

    p_listar = sub.add_parser(
        "listar-votables", help="Lista (un id por línea) las preguntas a votar."
    )
    p_listar.add_argument("--todas", action="store_true", help="Todas las respondidas, no solo las sin votos.")
    p_listar.add_argument("--id", default=None, help="Solo esa pregunta (valida que exista y esté respondida).")

    p_votar = sub.add_parser(
        "votar", help="Reemplaza los votos y el veredicto_final de una pregunta (payload JSON por stdin)."
    )
    p_votar.add_argument("id", help="id de la pregunta, ej. 00-preguntas_ejemplo:20")

    args = parser.parse_args()

    if args.comando == "sync":
        sync()
        sync_ronda2()
    elif args.comando == "render":
        render()
    elif args.comando == "migrar-preregistro":
        migrar_preregistro(forzar=args.forzar)
    elif args.comando == "contexto":
        comando_contexto(args.id)
    elif args.comando == "listar-votables":
        comando_listar_votables(todas=args.todas, entry_id=args.id)
    elif args.comando == "votar":
        comando_votar(args.id)


if __name__ == "__main__":
    main()
