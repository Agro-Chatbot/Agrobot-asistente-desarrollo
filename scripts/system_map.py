#!/usr/bin/env python3
"""Genera el "mapa del sistema": diagrama de flujo Mermaid del toolkit de agentes.

Determinista y regenerable: lee el inventario real del proyecto (agentes en
`.claude/agents/`, scripts `run-*.sh`, las skills user-level en `~/.claude/commands/` y las skills propias del
proyecto en `.claude/skills/*/SKILL.md`)
y emite un `flowchart` que resalta las piezas accionables frente a las internas.

Salida en `<proyecto>/docs/diagrams/`:
- `system_map.mmd`  — código Mermaid (encabezado con fecha de generación).
- `system_map.json` — metadata: last_update, conteos y fingerprint de inputs (para frescura).
- `system_map.svg`/`.png` — render best-effort vía `npx @mermaid-js/mermaid-cli` (si está).

Uso:
    python3 system_map.py                 # proyecto = cwd
    python3 system_map.py --project <path>
    python3 system_map.py --no-render     # no intentar renderizar
"""

import argparse
import ast
import json
import re
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

TIME_FMT = "%Y-%m-%d %H:%M"


def parse_frontmatter(text):
    """Pares clave: valor del frontmatter YAML inicial (solo líneas simples)."""
    m = re.match(r"^---\n(.*?)\n---", text.replace("\r\n", "\n"), re.DOTALL)
    if not m:
        return {}
    fm = {}
    for line in m.group(1).splitlines():
        k, sep, v = line.partition(":")
        if sep:
            fm[k.strip()] = v.strip()
    return fm


# Clasificación conocida del toolkit. Un agente presente que no esté acá se asume
# accionable y se anota en la metadata.
AGENT_CATEGORY = {
    "planner": "actionable", "architect": "actionable", "security-reviewer": "actionable",
    "diagram-designer": "actionable", "test-writer": "actionable", "backlog-manager": "actionable",
    "github-sync": "actionable", "coordinator": "actionable", "chart-builder": "actionable",
    "coder": "internal", "code-reviewer": "internal", "sanity-auditor": "internal",
    "workflow_orchestrator": "playbook",
}

COMMANDS_DIR = Path.home() / ".claude" / "commands"

# Activadores por agente accionable (etiqueta de la arista desde Main).
TRIGGERS = {
    "planner": "planificá", "architect": "analizá la estructura", "security-reviewer": "revisá seguridad",
    "diagram-designer": "diagramá", "test-writer": "escribí tests", "backlog-manager": "agregá al backlog",
    "github-sync": "abrí un PR", "coordinator": "ejecutá TICKET-X", "chart-builder": "construí un gráfico",
}

# Clasificación de los scripts .py ejecutables (la "botonera"). "direct" son de uso a mano;
# "internal" son helpers que invocan otros scripts o agentes. Un script no listado se asume
# "direct" y se anota en la metadata.
SCRIPT_CATEGORY = {
    "system_map.py": "direct", "sanity_report.py": "direct", "list_projects.py": "direct",
    "register_ticket.py": "internal", "update_ticket_status.py": "internal",
    "list_sessions.py": "internal", "sync_dev_agents.py": "internal",
}

# Scripts que producen o actualizan un artefacto conocido (arista en el mapa). Override curado:
# un script sin entrada acá no queda sin arista, se conecta a ART_OTHER (ver render_mmd()).
SCRIPT_ARTIFACT = {
    "system_map.py": "ART_DIAGRAMS", "sanity_report.py": "ART_SANITY",
    "register_ticket.py": "ART_TICKETS", "update_ticket_status.py": "ART_TICKETS",
    "list_sessions.py": "ART_SESSIONS",
}

# Regla → agente/loop que la aplica (arista "gobierna" en el mapa detallado). Override curado:
# una regla sin entrada acá no queda sin arista, se conecta a MAIN (ver render_mmd()).
RULE_AGENT = {
    "backlog-rule": "backlog-manager", "changelog-rule": "architect",
    "decisiones-rule": "architect", "execution-rule": "coordinator",
}

# Descripción curada (override) de las skills user-level para el resumen escrito. Un comando
# sin entrada acá usa la descripción derivada de su "# Título" (ver skill_desc()).
SKILL_DESC = {
    "iniciar": "crea o restaura una sesión de trabajo",
    "project-status": "estado de los proyectos (tickets, changelog, mapa, sesiones)",
    "mapa": "vista global de todos los proyectos",
    "check-commands": "verifica rutas referenciadas por los comandos globales",
    "scrum": "planificación de trabajo tipo scrum (fuentes reales del toolkit)",
    "salir": "cierra la sesión de trabajo",
    "improve-prompt": "mejora la redacción de un prompt antes de enviarlo",
    "resumir-conversacion": "resume la conversación actual",
}


def node_id(name):
    return "AG_" + name.replace("-", "_").upper()


def script_id(name):
    return "PY_" + name.replace(".py", "").replace("-", "_").replace(".", "_").upper()


def rule_id(name):
    return "RULE_" + name.replace("-", "_").upper()


def safe_read(path):
    """Contenido de un archivo, o None si no se puede leer (symlink roto, permisos, borrado)."""
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None


def script_desc(text):
    """Primera línea del docstring de módulo de un script (o '' si no tiene / no parsea)."""
    try:
        doc = ast.get_docstring(ast.parse(text))
    except (SyntaxError, ValueError):
        return ""
    return doc.strip().splitlines()[0].strip() if doc else ""


def rule_title(text):
    """Primer heading '# ...' de una regla Markdown, saltando el frontmatter YAML inicial."""
    lines = text.splitlines()
    start = 0
    if lines and lines[0].strip() == "---":
        for i in range(1, len(lines)):
            if lines[i].strip() == "---":
                start = i + 1
                break
    for line in lines[start:]:
        s = line.strip()
        if s.startswith("# "):
            return s[2:].strip()
    return ""


def skill_desc(name, proj=None):
    """Descripción de una skill.

    Si `proj` trae una skill de proyecto (`.claude/skills/<name>/SKILL.md`), usa su
    `description:` de frontmatter (o el título '# ...' si no la tiene). Si no, comportamiento
    de siempre para una skill user-level: override en SKILL_DESC, o título derivado de su
    '# ...' en `~/.claude/commands/<name>.md`.
    """
    if proj is not None:
        text = safe_read(proj / ".claude" / "skills" / name / "SKILL.md")
        if text is not None:
            desc = parse_frontmatter(text).get("description", "").strip("\"'")
            return desc if desc else rule_title(text)
    if name in SKILL_DESC:
        return SKILL_DESC[name]
    text = safe_read(COMMANDS_DIR / f"{name}.md")
    return rule_title(text) if text is not None else ""


def discover(proj):
    agents_dir = proj / ".claude" / "agents"
    agents = sorted(p.stem for p in agents_dir.glob("*.md")) if agents_dir.is_dir() else []
    runners = [s for s in ("run-ticket.sh", "run-parallel.sh", "run-sanity.sh")
               if (proj / s).exists()]
    # Skills: user-level (derivadas del inventario real de ~/.claude/commands/, carpeta global
    # compartida entre proyectos, no se filtra por relevancia) + las propias del proyecto
    # (.claude/skills/<nombre>/SKILL.md). Unión sin duplicados; ante nombre repetido gana la de
    # proyecto (resuelto en skill_desc()). `project_skills` se devuelve aparte para que el
    # resumen escrito pueda marcarlas como "(proyecto)".
    user_skills = sorted(p.stem for p in COMMANDS_DIR.glob("*.md")) if COMMANDS_DIR.is_dir() else []
    skills_dir = proj / ".claude" / "skills"
    project_skills = (sorted(p.parent.name for p in skills_dir.glob("*/SKILL.md"))
                       if skills_dir.is_dir() else [])
    skills = sorted(set(user_skills) | set(project_skills))

    # Scripts ejecutables (botonera): .py con bloque __main__. Un archivo ilegible se omite.
    scripts_dir = proj / "scripts"
    scripts = []
    if scripts_dir.is_dir():
        for p in sorted(scripts_dir.glob("*.py")):
            text = safe_read(p)
            if text is None or "__main__" not in text:
                continue
            scripts.append({
                "name": p.name,
                "desc": script_desc(text),
                "category": SCRIPT_CATEGORY.get(p.name, "direct"),
            })

    # Reglas activas. Un archivo ilegible se incluye con título vacío en vez de abortar.
    rules_dir = proj / ".claude" / "rules"
    rules = []
    if rules_dir.is_dir():
        for p in sorted(rules_dir.glob("*.md")):
            text = safe_read(p)
            rules.append({"name": p.stem, "title": rule_title(text) if text is not None else ""})

    # Fingerprint de inputs: max mtime + conteo sobre agentes y runners. El conjunto debe
    # coincidir con current_inputs_fingerprint() en la skill project-status, que lo recomputa
    # para el check de frescura; scripts y reglas se muestran pero no entran en el fingerprint.
    inputs = [agents_dir / f"{a}.md" for a in agents] + [proj / r for r in runners]
    mtimes = [p.stat().st_mtime for p in inputs if p.exists()]
    fingerprint = {"count": len(inputs), "max_mtime": max(mtimes) if mtimes else 0.0}
    return agents, runners, skills, scripts, rules, fingerprint, project_skills


def render_mmd(proj, agents, runners, skills, scripts, rules, now):
    present = set(agents)
    by_cat = {"actionable": [], "internal": [], "playbook": []}
    unknown = []
    for a in agents:
        cat = AGENT_CATEGORY.get(a)
        if cat is None:
            cat = "actionable"
            unknown.append(a)
        by_cat[cat].append(a)

    L = []
    L.append(f"%% Generado: {now} ART")
    L.append("%% Mapa del sistema — toolkit de agentes. Regenerable por scripts/system_map.py")
    if unknown:
        L.append(f"%% Agentes no clasificados (asumidos accionables): {', '.join(unknown)}")
    L.append("")
    L.append("flowchart TD")
    L.append("")
    L.append("    classDef trigger    fill:#f97316,stroke:#c2410c,color:#fff,font-weight:bold")
    L.append("    classDef actionable fill:#16a34a,stroke:#166534,color:#fff,font-weight:bold")
    L.append("    classDef internal   fill:#94a3b8,stroke:#64748b,color:#1e293b")
    L.append("    classDef playbook   fill:#f8fafc,stroke:#94a3b8,stroke-dasharray:6 4,color:#475569")
    L.append("    classDef artifact   fill:#2563eb,stroke:#1d4ed8,color:#fff")
    L.append("    classDef main       fill:#7c3aed,stroke:#5b21b6,color:#fff,font-weight:bold")
    L.append("    classDef script     fill:#0ea5e9,stroke:#0369a1,color:#fff,font-weight:bold")
    L.append("    classDef scriptint  fill:#bae6fd,stroke:#7dd3fc,color:#075985")
    L.append("    classDef rule       fill:#fde68a,stroke:#f59e0b,color:#78350f")
    L.append("")

    # --- Disparadores ---
    run_ids = {"run-ticket.sh": "SH_TICKET", "run-parallel.sh": "SH_PARALLEL",
               "run-sanity.sh": "SH_SANITY"}
    skill_ids = {s: "SK_" + s.replace("-", "_").upper() for s in skills}
    L.append('    subgraph TRIGGERS["Disparadores (lo que el usuario ejecuta)"]')
    for r in runners:
        L.append(f'        {run_ids[r]}["{r}"]')
    for s in skills:
        L.append(f'        {skill_ids[s]}["/{s}"]')
    L.append("    end")
    L.append("")
    L.append('    MAIN["Main (routing)"]')
    L.append("")

    # --- Agentes accionables ---
    L.append('    subgraph ACTIONABLE["Agentes accionables (activador explícito)"]')
    for a in by_cat["actionable"]:
        L.append(f'        {node_id(a)}["{a}"]')
    L.append("    end")
    L.append("")

    # --- Agentes internos ---
    if by_cat["internal"]:
        L.append('    subgraph INTERNAL["Agentes internos (solo dentro de loops)"]')
        for a in by_cat["internal"]:
            L.append(f'        {node_id(a)}["{a}"]')
        L.append("    end")
        L.append("")

    # --- Playbook ---
    for a in by_cat["playbook"]:
        L.append(f'    {node_id(a)}["{a} (playbook — solo lectura)"]')
    L.append("")

    # --- Botonera de scripts ejecutables ---
    if scripts:
        L.append('    subgraph SCRIPTS["Botonera (scripts ejecutables)"]')
        for s in scripts:
            L.append(f'        {script_id(s["name"])}["{s["name"]}"]')
        L.append("    end")
        L.append("")

    # --- Reglas activas ---
    if rules:
        L.append('    subgraph RULES["Reglas activas (.claude/rules)"]')
        for r in rules:
            L.append(f'        {rule_id(r["name"])}["{r["name"]}"]')
        L.append("    end")
        L.append("")

    # --- Artefactos ---
    L.append('    subgraph ARTIFACTS["Artefactos (estado persistente)"]')
    L.append('        ART_TICKETS["02-System/tickets.json (registro y orden del trabajo)"]')
    L.append('        ART_SANITY["SANITY.md + sanity.json"]')
    L.append('        ART_SESSIONS["docs/sessions/"]')
    L.append('        ART_DIAGRAMS["docs/diagrams/ (system_map)"]')
    L.append('        ART_HISTORY["history/"]')
    L.append('        ART_CHANGELOG["CHANGELOG.md (registro rápido de cambios)"]')
    L.append('        ART_OTHER["otros artefactos / archivos de proyecto"]')
    L.append("    end")
    L.append("")

    # --- Aristas (solo si ambos extremos existen) ---
    def edge(cond, line):
        if cond:
            L.append(line)

    for r in ("run-ticket.sh", "run-parallel.sh"):
        edge(r in runners and "coordinator" in present, f"    {run_ids.get(r,'')} --> {node_id('coordinator')}")
    edge("run-sanity.sh" in runners and "coordinator" in present,
         f"    SH_SANITY --> {node_id('coordinator')}")
    L.append("")
    if "iniciar" in skills:
        L.append(f"    {skill_ids['iniciar']} -.->|crea / restaura| ART_SESSIONS")
    if "project-status" in skills:
        sid = skill_ids["project-status"]
        for art in ("ART_TICKETS", "ART_SANITY", "ART_CHANGELOG", "ART_DIAGRAMS"):
            L.append(f"    {sid} -. lee .-> {art}")
    # Cualquier skill sin tratamiento propio (arista específica arriba) se conecta a MAIN por
    # defecto, para que un comando nuevo en ~/.claude/commands/ nunca quede como nodo huérfano.
    SKILL_SPECIAL = {"iniciar", "project-status"}
    for s in skills:
        if s not in SKILL_SPECIAL:
            L.append(f"    {skill_ids[s]} --> MAIN")
    L.append("")
    for a, label in TRIGGERS.items():
        edge(a in present, f'    MAIN -->|"{label}"| {node_id(a)}')
    L.append("")
    edge("coordinator" in present and "workflow_orchestrator" in present,
         f"    {node_id('coordinator')} -. lee .-> {node_id('workflow_orchestrator')}")
    edge("coordinator" in present and "coder" in present,
         f"    {node_id('coordinator')} -->|IMPLEMENTING| {node_id('coder')}")
    edge("coordinator" in present and "code-reviewer" in present,
         f"    {node_id('coordinator')} -->|REVIEWING| {node_id('code-reviewer')}")
    edge("coder" in present and "code-reviewer" in present,
         f'    {node_id("coder")} <-->|"fix ↔ re-review (máx 3)"| {node_id("code-reviewer")}')
    edge("coordinator" in present and "sanity-auditor" in present,
         f'    {node_id("coordinator")} -->|"desde run-sanity"| {node_id("sanity-auditor")}')
    for a in ("architect", "security-reviewer", "code-reviewer"):
        edge("sanity-auditor" in present and a in present,
             f"    {node_id('sanity-auditor')} -->|paralelo| {node_id(a)}")
    L.append("")
    edge("planner" in present, f'    {node_id("planner")} -->|"registra / ordena trabajo"| ART_TICKETS')
    edge("backlog-manager" in present, f'    {node_id("backlog-manager")} -->|captura| ART_TICKETS')
    edge("coder" in present, f"    {node_id('coder')} -.->|registra cambios| ART_CHANGELOG")
    edge("sanity-auditor" in present, f"    {node_id('sanity-auditor')} --> ART_SANITY")
    edge("diagram-designer" in present, f"    {node_id('diagram-designer')} --> ART_DIAGRAMS")
    L.append("")

    # Scripts de la botonera → artefacto que producen/actualizan. Un script sin entrada en
    # SCRIPT_ARTIFACT se conecta a ART_OTHER en vez de quedar sin arista (mismo criterio que el
    # fallback de skills → MAIN).
    for s in scripts:
        art = SCRIPT_ARTIFACT.get(s["name"], "ART_OTHER")
        L.append(f'    {script_id(s["name"])} -->|genera / actualiza| {art}')
    # Reglas → agente/loop que las aplica. Una regla sin entrada en RULE_AGENT (o cuyo agente
    # curado no está presente) se conecta a MAIN, el hub genérico del grafo — representa que la
    # regla aplica de forma transversal y no está atada a un agente puntual.
    for r in rules:
        ag = RULE_AGENT.get(r["name"])
        target = node_id(ag) if ag and ag in present else "MAIN"
        L.append(f'    {rule_id(r["name"])} -. gobierna .-> {target}')
    L.append("")

    # --- Clases ---
    trig_nodes = [run_ids[r] for r in runners] + [skill_ids[s] for s in skills]
    if trig_nodes:
        L.append("    class " + ",".join(trig_nodes) + " trigger")
    for cat in ("actionable", "internal", "playbook"):
        ids = [node_id(a) for a in by_cat[cat]]
        if ids:
            L.append("    class " + ",".join(ids) + " " + cat)
    direct_ids = [script_id(s["name"]) for s in scripts if s["category"] != "internal"]
    scriptint_ids = [script_id(s["name"]) for s in scripts if s["category"] == "internal"]
    if direct_ids:
        L.append("    class " + ",".join(direct_ids) + " script")
    if scriptint_ids:
        L.append("    class " + ",".join(scriptint_ids) + " scriptint")
    rule_ids = [rule_id(r["name"]) for r in rules]
    if rule_ids:
        L.append("    class " + ",".join(rule_ids) + " rule")
    L.append("    class ART_TICKETS,ART_SANITY,ART_SESSIONS,ART_DIAGRAMS,ART_HISTORY,ART_CHANGELOG,ART_OTHER artifact")
    L.append("    class MAIN main")
    L.append("")
    return "\n".join(L), by_cat, unknown


SIMPLE_ART_LABELS = {
    "ART_TICKETS": "tickets.json",
    "ART_CHANGELOG": "CHANGELOG.md",
    "ART_SESSIONS": "docs/sessions/",
    "ART_DIAGRAMS": "docs/diagrams/",
    "ART_SANITY": "SANITY.md",
}


def render_simple_mmd(proj, agents, runners, skills, scripts, rules, now):
    """Vista de alto nivel: solo las piezas más usadas, con relaciones colapsadas.

    Los scripts "direct" sin artefacto conocido (SCRIPT_ARTIFACT) se colapsan en un único
    nodo PY_OTROS: mostrar cada uno por separado sin aristas propias solo agrega ruido y
    hace que dagre los apile en una fila ancha e ilegible.
    """
    present = set(agents)
    skill_set = set(skills)
    direct = [s for s in scripts if s["category"] != "internal"]
    direct_kept = [s for s in direct if s["name"] in SCRIPT_ARTIFACT]
    direct_other = [s for s in direct if s["name"] not in SCRIPT_ARTIFACT]
    key_skills = [s for s in ("iniciar", "project-status", "salir") if s in skill_set]
    skill_ids = {s: "SK_" + s.replace("-", "_").upper() for s in key_skills}
    extra_artifacts = sorted({SCRIPT_ARTIFACT[s["name"]] for s in direct_kept}
                              - {"ART_TICKETS", "ART_CHANGELOG", "ART_SESSIONS", "ART_DIAGRAMS"})

    L = []
    L.append(f"%% Generado: {now} ART")
    L.append("%% Mapa simplificado — vista de alto nivel. Regenerable por scripts/system_map.py")
    L.append("")
    L.append("flowchart TD")
    L.append("")
    L.append("    classDef trigger    fill:#f97316,stroke:#c2410c,color:#fff,font-weight:bold")
    L.append("    classDef actionable fill:#16a34a,stroke:#166534,color:#fff,font-weight:bold")
    L.append("    classDef artifact   fill:#2563eb,stroke:#1d4ed8,color:#fff")
    L.append("    classDef main       fill:#7c3aed,stroke:#5b21b6,color:#fff,font-weight:bold")
    L.append("    classDef script     fill:#0ea5e9,stroke:#0369a1,color:#fff,font-weight:bold")
    L.append("    classDef rule       fill:#fde68a,stroke:#f59e0b,color:#78350f")
    L.append("")

    # --- Lo que el usuario dispara ---
    L.append('    subgraph USA["Lo que usás"]')
    if "run-ticket.sh" in runners:
        L.append('        R_TICKET["run-ticket.sh"]')
    for s in key_skills:
        L.append(f'        {skill_ids[s]}["/{s}"]')
    for s in direct_kept:
        L.append(f'        {script_id(s["name"])}["{s["name"]}"]')
    if direct_other:
        L.append(f'        PY_OTROS["otros scripts ({len(direct_other)})"]')
    L.append("    end")
    L.append("")
    L.append('    MAIN["Main (routing)"]')
    L.append("")

    # --- Ciclo de ejecución (colapsado) ---
    L.append('    subgraph LOOP["Ciclo de ejecución"]')
    if "coordinator" in present:
        L.append(f'        {node_id("coordinator")}["coordinator"]')
    L.append('        LOOPWORK["coder ↔ code-reviewer"]')
    L.append("    end")
    L.append("")
    if "planner" in present:
        L.append(f'    {node_id("planner")}["planner"]')
    if rules:
        L.append('    RULES_ALL["Reglas (.claude/rules)"]')
    L.append("")

    # --- Registro persistente ---
    L.append('    subgraph ART["Registro persistente"]')
    L.append('        ART_TICKETS["tickets.json"]')
    L.append('        ART_CHANGELOG["CHANGELOG.md"]')
    L.append('        ART_SESSIONS["docs/sessions/"]')
    L.append('        ART_DIAGRAMS["docs/diagrams/"]')
    for art in extra_artifacts:
        L.append(f'        {art}["{SIMPLE_ART_LABELS.get(art, art)}"]')
    L.append("    end")
    L.append("")

    # --- Aristas mínimas ---
    for s in key_skills:
        L.append(f"    {skill_ids[s]} --> MAIN")
    if "run-ticket.sh" in runners and "coordinator" in present:
        L.append(f'    R_TICKET --> {node_id("coordinator")}')
    if "coordinator" in present:
        L.append(f"    {node_id('coordinator')} --> LOOPWORK")
    if "planner" in present:
        L.append(f'    {node_id("planner")} -->|"registra / ordena trabajo"| ART_TICKETS')
    L.append("    LOOPWORK -->|registra cambios| ART_CHANGELOG")
    if "iniciar" in skill_set:
        L.append(f"    {skill_ids['iniciar']} -.->|crea / restaura| ART_SESSIONS")
    if "project-status" in skill_set:
        L.append(f"    {skill_ids['project-status']} -. lee .-> ART_TICKETS")
    for s in direct_kept:
        L.append(f'    {script_id(s["name"])} -->|genera / actualiza| {SCRIPT_ARTIFACT[s["name"]]}')
    if rules:
        L.append("    RULES_ALL -. gobiernan .-> LOOPWORK")
    L.append("")

    # --- Clases ---
    trig = (["R_TICKET"] if "run-ticket.sh" in runners else []) \
        + [skill_ids[s] for s in key_skills] + [script_id(s["name"]) for s in direct_kept]
    if direct_other:
        trig.append("PY_OTROS")
    if trig:
        L.append("    class " + ",".join(trig) + " trigger")
    act = ([node_id("coordinator")] if "coordinator" in present else []) \
        + ([node_id("planner")] if "planner" in present else []) + ["LOOPWORK"]
    L.append("    class " + ",".join(act) + " actionable")
    art_ids = ["ART_TICKETS", "ART_CHANGELOG", "ART_SESSIONS", "ART_DIAGRAMS"] + extra_artifacts
    L.append("    class " + ",".join(art_ids) + " artifact")
    L.append("    class MAIN main")
    if rules:
        L.append("    class RULES_ALL rule")
    L.append("")
    return "\n".join(L)


def render_written(agents, runners, skills, scripts, rules, by_cat, now, simple_name,
                    proj, project_skills):
    """Resumen escrito (Markdown) que explica brevemente cada parte del sistema."""
    L = []
    L.append("# Mapa del sistema — resumen escrito")
    L.append("")
    L.append(f"_Generado: {now} ART · regenerable con `scripts/system_map.py`._")
    L.append("")
    L.append("Explicación breve de cada parte. El diagrama detallado está en `system_map.mmd` / "
             "`system_map.svg` (visor: `system_map.html`); la vista de alto nivel, en "
             f"`{simple_name}`.")
    L.append("")

    L.append("## Agentes")
    L.append("")
    L.append("Los agentes hacen el trabajo. Los **accionables** se invocan con un activador "
             "explícito; los **internos** solo corren dentro de los loops; el **playbook** es "
             "solo lectura (define un flujo, no se invoca).")
    L.append("")
    for cat, label in (("actionable", "Accionables"), ("internal", "Internos"),
                       ("playbook", "Playbook")):
        if by_cat[cat]:
            L.append(f"- **{label}:** " + ", ".join(f"`{a}`" for a in by_cat[cat]))
    L.append("")

    L.append("## Botonera — scripts ejecutables")
    L.append("")
    L.append("Scripts que se corren directamente (`python3 scripts/<nombre>`). Los marcados como "
             "_(interno)_ son helpers que invocan otros scripts o agentes, no de uso a mano.")
    L.append("")
    if scripts:
        for s in scripts:
            tag = " _(interno)_" if s["category"] == "internal" else ""
            desc = f" — {s['desc']}" if s["desc"] else ""
            L.append(f"- `{s['name']}`{tag}{desc}")
    else:
        L.append("- (sin scripts ejecutables detectados)")
    L.append("")

    L.append("## Reglas")
    L.append("")
    L.append("Convenciones que gobiernan cómo se trabaja (en `.claude/rules/`).")
    L.append("")
    if rules:
        for r in rules:
            title = f" — {r['title']}" if r["title"] else ""
            L.append(f"- `{r['name']}`{title}")
    else:
        L.append("- (sin reglas detectadas)")
    L.append("")

    L.append("## Creación de tickets")
    L.append("")
    L.append("El trabajo se **registra y ordena** como tickets antes de ejecutarse: `planner` y "
             "`backlog-manager` los capturan y priorizan en el registro (`tickets.json`), y desde "
             "ahí el `coordinator` los ejecuta con `run-ticket.sh`. Es el paso que convierte una "
             "idea en trabajo trazable y con dependencias.")
    L.append("")

    L.append("## Changelog")
    L.append("")
    L.append("`CHANGELOG.md` es el **registro rápido de los últimos cambios** (sección "
             "`[Sin publicar]` → fecha). Cada cambio con efecto observable se anota ahí; no "
             "depende de git.")
    L.append("")

    L.append("## Skills user-level (`~/.claude/commands/`) y de proyecto (`.claude/skills/`)")
    L.append("")
    L.append("Comandos user-level de uso frecuente, más las skills propias de este proyecto "
             "(marcadas _(proyecto)_):")
    L.append("")
    if skills:
        project_skill_set = set(project_skills)
        for s in skills:
            d = skill_desc(s, proj)
            tag = " _(proyecto)_" if s in project_skill_set else ""
            L.append(f"- `/{s}`{tag}" + (f" — {d}" if d else ""))
    else:
        L.append("- (sin skills detectadas)")
    L.append("")
    return "\n".join(L) + "\n"


def try_render(mmd_path):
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


VIEWER_HTML = """<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Mapa del sistema</title>
<style>
  :root { color-scheme: light; }
  * { box-sizing: border-box; }
  body { margin: 0; font-family: -apple-system, Segoe UI, Roboto, sans-serif; color: #1e293b; }
  header { padding: 8px 14px; background: #0f172a; color: #fff; display: flex;
           align-items: center; gap: 14px; flex-wrap: wrap; }
  header h1 { font-size: 15px; margin: 0; font-weight: 600; }
  header .date { font-size: 12px; color: #94a3b8; }
  .toolbar { display: flex; gap: 6px; margin-left: auto; flex-wrap: wrap; }
  .toolbar button { font-size: 13px; padding: 4px 9px; border: 1px solid #334155;
    background: #1e293b; color: #e2e8f0; border-radius: 6px; cursor: pointer; }
  .toolbar button:hover { background: #334155; }
  #stage { position: relative; width: 100%; height: calc(100vh - 84px);
    background: #f8fafc; overflow: hidden; }
  #stage svg { width: 100%; height: 100%; }
  .legend { display: flex; gap: 12px; flex-wrap: wrap; padding: 6px 14px;
    font-size: 12px; background: #f1f5f9; border-bottom: 1px solid #e2e8f0; }
  .legend span { display: inline-flex; align-items: center; gap: 5px; }
  .swatch { width: 12px; height: 12px; border-radius: 3px; display: inline-block; }
</style>
</head>
<body>
<header>
  <h1>Mapa del sistema</h1>
  <span class="date">generado: __DATE__</span>
  <div class="toolbar">
    <button onclick="pz.zoomIn()">+ Zoom</button>
    <button onclick="pz.zoomOut()">- Zoom</button>
    <button onclick="pz.resetZoom();pz.center();pz.fit()">Ajustar</button>
    <button onclick="toggleFs()">Pantalla completa</button>
  </div>
</header>
<div class="legend">
  <span><i class="swatch" style="background:#f97316"></i>Disparador</span>
  <span><i class="swatch" style="background:#16a34a"></i>Agente accionable</span>
  <span><i class="swatch" style="background:#94a3b8"></i>Agente interno</span>
  <span><i class="swatch" style="background:#2563eb"></i>Artefacto</span>
  <span><i class="swatch" style="background:#7c3aed"></i>Main</span>
  <span><i class="swatch" style="border:1px dashed #94a3b8"></i>Playbook</span>
</div>
<div id="stage">__SVG__</div>
<script>__PANZOOM__</script>
<script>
  var stage = document.getElementById('stage');
  var svg = stage.querySelector('svg');
  svg.removeAttribute('style');
  var pz = svgPanZoom(svg, { zoomEnabled: true, controlIconsEnabled: false,
    fit: true, center: true, minZoom: 0.1, maxZoom: 25, zoomScaleSensitivity: 0.3 });
  window.addEventListener('resize', function () { pz.resize(); pz.fit(); pz.center(); });
  function toggleFs() {
    if (!document.fullscreenElement) { stage.requestFullscreen && stage.requestFullscreen(); }
    else { document.exitFullscreen(); }
  }
  document.addEventListener('fullscreenchange', function () {
    setTimeout(function () { pz.resize(); pz.fit(); pz.center(); }, 100);
  });
</script>
</body>
</html>
"""


def write_viewer(out_dir, now):
    """Escribe system_map.html: visor autocontenido y offline (SVG + svg-pan-zoom inlineados).

    Es un extra: ante cualquier problema devuelve None sin romper el resto de la generación.
    """
    try:
        svg_path = out_dir / "system_map.svg"
        lib_path = Path(__file__).resolve().parent / "vendor" / "svg-pan-zoom.min.js"
        if not svg_path.exists() or not lib_path.exists():
            return None  # sin SVG renderizado o sin lib vendorizada, no hay visor
        svg = svg_path.read_text(encoding="utf-8")
        start = svg.find("<svg")
        if start == -1:
            return None  # SVG vacío o corrupto
        svg = svg[start:]  # descartar prolog XML / doctype
        html = (VIEWER_HTML
                .replace("__DATE__", now)
                .replace("__PANZOOM__", lib_path.read_text(encoding="utf-8"))
                .replace("__SVG__", svg))
        html_path = out_dir / "system_map.html"
        html_path.write_text(html, encoding="utf-8")
        return html_path.name
    except (OSError, UnicodeDecodeError):
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default=".", help="Raíz del proyecto (default: cwd)")
    ap.add_argument("--no-render", action="store_true")
    args = ap.parse_args()

    proj = Path(args.project).expanduser().resolve()
    agents, runners, skills, scripts, rules, fp, project_skills = discover(proj)
    if not agents:
        raise SystemExit(f"No hay agentes en {proj}/.claude/agents/ — ¿es un proyecto del toolkit?")

    now = datetime.now().strftime(TIME_FMT)
    today = datetime.now().strftime("%Y-%m-%d")
    mmd, by_cat, unknown = render_mmd(proj, agents, runners, skills, scripts, rules, now)
    unknown_scripts = [s["name"] for s in scripts if s["name"] not in SCRIPT_CATEGORY]

    out_dir = proj / "docs" / "diagrams"
    out_dir.mkdir(parents=True, exist_ok=True)

    # --- Diagrama detallado (canónico, nombre fijo — lo lee /project-status) ---
    mmd_path = out_dir / "system_map.mmd"
    mmd_path.write_text(mmd + "\n", encoding="utf-8")
    rendered = [] if args.no_render else try_render(mmd_path)
    viewer = write_viewer(out_dir, now)

    # --- Diagrama simplificado (fechado) ---
    simple_name = f"system_map_simple_{today}.mmd"
    simple_path = out_dir / simple_name
    simple_path.write_text(
        render_simple_mmd(proj, agents, runners, skills, scripts, rules, now) + "\n",
        encoding="utf-8")
    simple_rendered = [] if args.no_render else try_render(simple_path)

    # --- Resumen escrito (fechado) ---
    written_name = f"system_map_overview_{today}.md"
    written_path = out_dir / written_name
    written_path.write_text(
        render_written(agents, runners, skills, scripts, rules, by_cat, now, simple_name,
                        proj, project_skills),
        encoding="utf-8")

    meta = {
        "last_update": now,
        "generated_by": "scripts/system_map.py",
        "agents_total": len(agents),
        "actionable": len(by_cat["actionable"]),
        "internal": len(by_cat["internal"]),
        "playbook": len(by_cat["playbook"]),
        "unknown_agents": unknown,
        "runners": runners,
        "skills": skills,
        "skills_project": project_skills,
        "scripts": scripts,
        "unknown_scripts": unknown_scripts,
        "rules": rules,
        "rendered": rendered,
        "viewer": viewer,
        "simple_map": simple_name,
        "simple_rendered": simple_rendered,
        "written": written_name,
        "inputs_fingerprint": fp,
    }
    (out_dir / "system_map.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"Mapa generado: {mmd_path}")
    print(f"  agentes: {len(agents)} (accionables {meta['actionable']}, internos {meta['internal']})")
    print(f"  scripts: {len(scripts)} · reglas: {len(rules)}")
    print(f"  render detallado: {', '.join(rendered) if rendered else 'no (npx no disponible o falló)'}")
    print(f"  visor: {viewer or 'no (falta SVG o lib vendorizada)'}")
    print(f"  simplificado: {simple_name}" + (f" (+ {', '.join(simple_rendered)})" if simple_rendered else ""))
    print(f"  resumen escrito: {written_name}")
    if unknown:
        print(f"  agentes no clasificados: {', '.join(unknown)}")
    if unknown_scripts:
        print(f"  scripts no clasificados (asumidos directos): {', '.join(unknown_scripts)}")


if __name__ == "__main__":
    main()
