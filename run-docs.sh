#!/usr/bin/env bash
# run-docs.sh — genera los tres archivos de documentación Markdown vía architect headless.
#
# Uso:
#   ./run-docs.sh
#
# Produce:
#   docs/arquitectura_sistema.md  — sistema agéntico completo (agentes, scripts, reglas, tickets, decisiones)
#   docs/api_src_chatbot.md       — API de src/chatbot/ + app.py, función por función
#   docs/flujo_producto.md        — narrativa + diagrama Mermaid del flujo end-to-end del chatbot
#
# Adicionalmente, extrae el bloque Mermaid de flujo_producto.md a:
#   docs/diagrams/product_flow.mmd
#   docs/diagrams/product_flow.svg / .png  (best-effort, si npx está disponible)
#
# El architect es read-only (sin Write). Este wrapper captura su output JSON, parsea el
# campo `.result` y escribe el Markdown en disco. Si ocurre un error de infraestructura
# (sin API key, sin crédito, corte de API) el script falla con código ≠ 0 sin sobrescribir
# los archivos previos.
#
# Patrón: espejo estructural de run-sanity.sh.

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$REPO_ROOT"

HISTORY_DIR="$REPO_ROOT/history/docs"
mkdir -p "$HISTORY_DIR"
STAMP="$(date +%Y%m%d-%H%M%S)"

# ---------------------------------------------------------------------------
# Función auxiliar: extrae el primer bloque ```mermaid...``` de un archivo MD
# y lo guarda en mmd_dest. Retorna 0 si encontró y escribió el bloque, 1 si no.
#
# Argumentos:
#   $1  archivo Markdown fuente
#   $2  archivo de destino .mmd
# ---------------------------------------------------------------------------
extract_mermaid() {
  local md_file="$1"
  local mmd_dest="$2"

  python3 - "$md_file" "$mmd_dest" <<'PYEOF'
import re, sys
from pathlib import Path

md_path = Path(sys.argv[1])
mmd_dest = Path(sys.argv[2])

content = md_path.read_text(encoding="utf-8")
match = re.search(r"```mermaid\s*\n(.*?)```", content, re.DOTALL)
if not match:
    print(f"WARNING: no se encontró bloque mermaid en {md_path}", file=sys.stderr)
    sys.exit(1)

mmd_dest.parent.mkdir(parents=True, exist_ok=True)
mmd_dest.write_text(match.group(1), encoding="utf-8")
print(f"  Extraído: {mmd_dest}")
PYEOF
}

# ---------------------------------------------------------------------------
# Función auxiliar: invoca el architect y escribe el MD resultante.
#
# Argumentos:
#   $1  nombre corto (docs-arq | docs-api) — usado en --name y el history file
#   $2  prompt completo para el architect
#   $3  archivo de destino (ruta absoluta)
# ---------------------------------------------------------------------------
run_doc() {
  local name="$1"
  local prompt="$2"
  local dest="$3"
  local history_file="$HISTORY_DIR/${name}_${STAMP}.json"
  local tmp_out
  tmp_out="$(mktemp)"

  echo "  Invocando architect para: $dest ..."

  # Invoca el architect y captura el JSON en un archivo temporal.
  # || true: evitar que set -e aborte antes de que podamos parsear el error.
  claude \
    --agent architect \
    --name "${name}:${STAMP}" \
    --output-format json \
    -p "$prompt" \
    > "$tmp_out" 2>&1 || true

  # Guardar output crudo en history/ independientemente del resultado.
  cp "$tmp_out" "$history_file"

  # Parsear el JSON con Python inline: extraer .result, detectar is_error.
  local result
  result="$(python3 - "$tmp_out" "$dest" <<'PYEOF'
import json, os, sys, tempfile
from datetime import datetime

raw_path = sys.argv[1]
dest_path = sys.argv[2]

try:
    content = open(raw_path).read().strip()
    if not content:
        print("ERROR: output vacío del architect", file=sys.stderr)
        sys.exit(1)
    data = json.loads(content)
except json.JSONDecodeError as e:
    print(f"ERROR: JSON inválido en el output del architect: {e}", file=sys.stderr)
    sys.exit(1)

is_error = data.get("is_error", False)
terminal_reason = data.get("terminal_reason", "")
result = data.get("result", "").strip()

if is_error:
    reason = terminal_reason or data.get("error", {}).get("message", "desconocido")
    print(f"ERROR de infraestructura (is_error=true): {reason}", file=sys.stderr)
    sys.exit(1)

if terminal_reason and terminal_reason not in ("completed", "end_turn", ""):
    print(f"ERROR: terminal_reason inesperado: {terminal_reason}", file=sys.stderr)
    sys.exit(1)

if not result:
    print("ERROR: .result vacío en el output del architect", file=sys.stderr)
    sys.exit(1)

# Escribir con encabezado de fecha (escritura atómica: temp → rename)
now = datetime.now().strftime("%Y-%m-%d %H:%M")
header = f"<!-- Generado por run-docs.sh el {now} -->\n"
dest_dir = os.path.dirname(os.path.abspath(dest_path))
tmp_fd, tmp_path = tempfile.mkstemp(dir=dest_dir, suffix=".tmp")
try:
    with os.fdopen(tmp_fd, "w", encoding="utf-8") as f:
        f.write(header + result + "\n")
    os.replace(tmp_path, dest_path)
except Exception as e:
    try:
        os.unlink(tmp_path)
    except OSError:
        pass
    print(f"ERROR al escribir el archivo de destino: {e}", file=sys.stderr)
    sys.exit(1)

print("ok")
PYEOF
  )" || {
    echo "  FALLO al generar: $dest"
    echo "  Output crudo guardado en: $history_file"
    rm -f "$tmp_out"
    return 1
  }

  rm -f "$tmp_out"

  if [[ "$result" == "ok" ]]; then
    echo "  Generado: $dest"
  else
    echo "  FALLO inesperado: $result"
    return 1
  fi
}

# ---------------------------------------------------------------------------
# Doc 1: docs/arquitectura_sistema.md
# ---------------------------------------------------------------------------

PROMPT_ARQ='Eres el architect de este proyecto. Tu única tarea en esta corrida es generar
documentación de arquitectura. Devolvé SOLO el Markdown solicitado — sin preámbulo, sin texto
introductorio, sin bloque de código envolvente (no uses ```markdown ni ``` al inicio o al final).
El primer carácter de tu respuesta debe ser "#".

Recorré los siguientes archivos/directorios en el proyecto:
- .claude/agents/*.md
- run-*.sh (en la raíz del proyecto)
- .claude/rules/
- 02-System/ (incluyendo tickets.json, decisions.json y los archivos en decisions/)
- scripts/

Generá un documento con exactamente este esquema de secciones (no omitas ninguna, y agrega
al final la sección `## Ver también`):

# Arquitectura del sistema agéntico

## Agentes (.claude/agents/)
Tabla con columnas: Nombre | Descripción | Herramientas | Modelo
Una fila por agente (excluir _TEMPLATE si existe).

## Scripts de orquestación (run-*.sh)
Para cada script run-*.sh encontrado en la raíz: nombre del script, propósito en una línea,
agente que invoca, outputs que produce.

## Reglas activas (.claude/rules/)
Para cada archivo en .claude/rules/: nombre del archivo y efecto continuo que impone
(una o dos líneas por regla).

## Estructura de tickets y decisiones (02-System/)
Descripción del esquema de tickets.json (campos principales), el ciclo de vida de estados,
y el esquema de decisions.json (campos, estados válidos de ADR). Mencionar el patrón
append-only de las ADR.

## Scripts utilitarios (scripts/)
Para cada script Python en scripts/: nombre y función principal en una línea.

## Ver también
- [Flujo end-to-end del chatbot](flujo_producto.md): narrativa paso a paso y diagrama
  Mermaid del flujo completo, desde la entrada del usuario hasta la respuesta en pantalla.'

echo "Doc 1/3: arquitectura_sistema.md"
run_doc "docs-arq" "$PROMPT_ARQ" "$REPO_ROOT/docs/arquitectura_sistema.md"

echo ""

# ---------------------------------------------------------------------------
# Doc 2: docs/api_src_chatbot.md
# ---------------------------------------------------------------------------

PROMPT_API='Eres el architect de este proyecto. Tu única tarea en esta corrida es generar
documentación de API del código fuente. Devolvé SOLO el Markdown solicitado — sin preámbulo, sin
texto introductorio, sin bloque de código envolvente (no uses ```markdown ni ``` al inicio o al
final). El primer carácter de tu respuesta debe ser "#".

Recorré los siguientes archivos en el proyecto:
- src/chatbot/config.py
- src/chatbot/llm.py
- src/chatbot/data.py
- src/chatbot/charts.py
- src/chatbot/agent.py
- app.py

Generá un documento con exactamente este esquema de secciones (no omitas ninguna, y agrega
al final la sección `## Ver también`):

# API de src/chatbot y app.py

Una sección ## <nombre_modulo> por cada archivo (ej: ## config, ## llm, ## data, ## charts,
## agent, ## app).

Dentro de cada sección:
- Una subsección ### <nombre_función_o_clase> por cada función o clase pública.
- Para cada una incluir: firma completa, propósito (una o dos líneas), tabla de parámetros
  (Parámetro | Tipo | Descripción), valor de retorno, y errores relevantes (incluyendo
  ChartError donde aplique).
- Si el módulo expone constantes o dicts globales relevantes (como TOOLS en charts.py),
  documentarlos en una subsección ### Constantes / Globales antes de las funciones.

## Ver también
- [Flujo end-to-end del chatbot](flujo_producto.md): narrativa paso a paso y diagrama
  Mermaid del flujo completo, desde la entrada del usuario hasta la respuesta en pantalla.'

echo "Doc 2/3: api_src_chatbot.md"
run_doc "docs-api" "$PROMPT_API" "$REPO_ROOT/docs/api_src_chatbot.md"

echo ""

# ---------------------------------------------------------------------------
# Doc 3: docs/flujo_producto.md
# ---------------------------------------------------------------------------

PROMPT_FLUJO='Eres el architect de este proyecto. Tu única tarea en esta corrida es generar
documentación del flujo end-to-end del chatbot. Devolvé SOLO el Markdown solicitado — sin preámbulo,
sin texto introductorio, sin bloque de código envolvente (no uses ```markdown ni ``` al inicio o al
final). El primer carácter de tu respuesta debe ser "#".

Leé los siguientes archivos del proyecto para derivar el flujo real:
- app.py
- src/chatbot/agent.py
- src/chatbot/charts.py

Generá un documento con exactamente este esquema de secciones:

# Flujo del producto

## Flujo end-to-end

Narrativa paso a paso del flujo completo. Para derivar los pasos, leé el código fuente
(app.py, src/chatbot/agent.py, src/chatbot/charts.py) y describí lo que realmente ocurre en
cada etapa. Para cada paso incluir: qué ocurre, qué módulo/función es responsable, y qué se
produce o pasa al siguiente paso.

Guía de búsqueda en el código:
- Observá en app.py cómo se recibe la entrada del usuario y qué validaciones aplica.
- Observá cómo app.py invoca agent.py y qué argumentos le pasa.
- En agent.py buscá cómo se construye el system prompt, cómo se llama al LLM y qué hace con
  la respuesta (tool_use).
- Prestá atención al mecanismo de reintento ante ChartError: cómo se detecta el error y cómo
  se reenvía al LLM.
- Observá cómo se genera la explicación textual del gráfico (segunda llamada al LLM).
- Volvé a app.py: cómo se persiste la figura, cómo se muestra y cómo se actualiza el historial.

## Diagrama

Generá un flowchart Mermaid (flowchart TD) que represente el flujo que derivaste del código.
El diagrama debe incluir como mínimo los siguientes tipos de nodos y relaciones:
- El usuario como punto de entrada.
- La interfaz Streamlit (app.py) como receptor de la consulta y emisor del resultado.
- El agente (agent.py) como orquestador.
- El LLM como decisor de tool.
- El módulo de charts (charts.py / run_tool) como ejecutor del gráfico.
- El nodo de decisión de reintento ante error de tool (ChartError).
- El camino de error definitivo (si el reintento también falla).
- La función de explicación textual (_explain) como segunda llamada al LLM.
- La persistencia de la figura (savefig) y del historial de sesión.

Envolvé el diagrama en un bloque ```mermaid``` ... ```.'

echo "Doc 3/3: flujo_producto.md"
run_doc "docs-flujo" "$PROMPT_FLUJO" "$REPO_ROOT/docs/flujo_producto.md"

echo ""

# ---------------------------------------------------------------------------
# Extraer bloque Mermaid de flujo_producto.md → docs/diagrams/product_flow.mmd
# ---------------------------------------------------------------------------
mkdir -p "$REPO_ROOT/docs/diagrams"
if extract_mermaid "$REPO_ROOT/docs/flujo_producto.md" "$REPO_ROOT/docs/diagrams/product_flow.mmd"; then
  # Render best-effort: no falla el script si npx no está o falla.
  python3 "$REPO_ROOT/scripts/render_mmd.py" "$REPO_ROOT/docs/diagrams/product_flow.mmd" \
    && true \
    || echo "  AVISO: render de product_flow.mmd no disponible (npx ausente o falló) — continuando."
else
  echo "  AVISO: no se extrajo bloque mermaid — product_flow.mmd no generado."
fi

echo ""
echo "Listo. Archivos generados:"
echo "  $REPO_ROOT/docs/arquitectura_sistema.md"
echo "  $REPO_ROOT/docs/api_src_chatbot.md"
echo "  $REPO_ROOT/docs/flujo_producto.md"
echo "  $REPO_ROOT/docs/diagrams/product_flow.mmd  (si se extrajo el bloque mermaid)"
echo "Outputs crudos en: $HISTORY_DIR/"

# ---------------------------------------------------------------------------
# Escribir docs/docs.json con last_update e inputs_fingerprint (escritura atómica).
# Si falla, emitir un warning pero no abortar (los MD ya se generaron exitosamente).
# ---------------------------------------------------------------------------
python3 - "$REPO_ROOT" <<'PYEOF' || echo "WARNING: no se pudo escribir docs/docs.json (los MD ya están generados)"
import glob, json, os, sys, tempfile
from datetime import datetime
from pathlib import Path

root = Path(sys.argv[1])

# Mismo conjunto de inputs que current_docs_fingerprint() en projects_status.py.
paths = list((root / "src" / "chatbot").glob("*.py"))
paths += [root / "app.py"]
paths += list((root / ".claude" / "agents").glob("*.md"))
paths += list(root.glob("run-*.sh"))
existing = [p for p in paths if p.exists()]
mtimes = [p.stat().st_mtime for p in existing]
count = len(existing)
max_mtime = max(mtimes) if mtimes else 0.0

# Artefactos generados por esta corrida (incluir solo los que existen).
# `artifacts` es un inventario de outputs: documenta qué produjo run-docs.sh.
# No forma parte del fingerprint de entradas (no son fuentes), pero su conteo
# sí entra en `inputs_fingerprint` como `artifacts_count` para que
# get_docs_freshness (HANK-TECH-046) detecte si se borraron artefactos entre corridas.
generated_artifacts = []
for candidate in [
    root / "docs" / "flujo_producto.md",
    root / "docs" / "diagrams" / "product_flow.mmd",
    root / "docs" / "diagrams" / "product_flow.svg",
    root / "docs" / "diagrams" / "product_flow.png",
]:
    if candidate.exists():
        generated_artifacts.append(str(candidate.relative_to(root)))

data = {
    "last_update": datetime.now().strftime("%Y-%m-%d %H:%M"),
    "generated_by": "run-docs.sh",
    "inputs_fingerprint": {
        # Fingerprint de archivos fuente: detecta si el código cambió desde la
        # última generación (los docs quedaron desactualizados respecto al código).
        "count": count,
        "max_mtime": max_mtime,
        # Conteo de artefactos de salida: permite detectar si se borraron
        # artefactos desde la última corrida (complementa el inventario `artifacts`).
        "artifacts_count": len(generated_artifacts),
    },
    # Inventario de outputs generados. No es un input de frescura; su conteo sí
    # (ver `artifacts_count` en `inputs_fingerprint` arriba).
    "artifacts": generated_artifacts,
}

docs_dir = root / "docs"
tmp_fd, tmp_path = tempfile.mkstemp(dir=str(docs_dir), suffix=".tmp")
try:
    with os.fdopen(tmp_fd, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(tmp_path, str(docs_dir / "docs.json"))
except Exception as e:
    try:
        os.unlink(tmp_path)
    except OSError:
        pass
    print(f"ERROR al escribir docs/docs.json: {e}", file=sys.stderr)
    sys.exit(1)

print(f"  docs/docs.json actualizado ({count} inputs, max_mtime={max_mtime:.1f})")
if generated_artifacts:
    print(f"  artifacts registrados: {', '.join(generated_artifacts)}")
PYEOF
