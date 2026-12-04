#!/usr/bin/env python3
"""Genera agrobot-hank.pptx — presentación didáctica de cómo se construyó AgroBot-Hank.

Correr con /opt/anaconda3/bin/python (tiene python-pptx 1.0.2).
Las imágenes del EDA se toman de ../eda/tickets_agrobot_hank/charts/.
"""
from pathlib import Path

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

HERE = Path(__file__).resolve().parent
CHARTS = HERE.parent / "eda" / "tickets_agrobot_hank" / "charts"
OUT = HERE / "agrobot-hank.pptx"

# ---- paleta (dominio agro) -------------------------------------------------
DARK = RGBColor(0x1B, 0x43, 0x32)    # verde bosque profundo (dominante)
GREEN = RGBColor(0x2D, 0x6A, 0x4F)
MID = RGBColor(0x40, 0x91, 0x6C)
SAGE = RGBColor(0x95, 0xD5, 0xB2)
WHEAT = RGBColor(0xD4, 0xA3, 0x73)   # acento trigo
CREAM = RGBColor(0xF7, 0xF4, 0xEC)   # fondo claro
INK = RGBColor(0x1B, 0x2D, 0x26)     # texto oscuro
TERRA = RGBColor(0xBC, 0x4B, 0x2F)   # acento alerta (costo)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GREY = RGBColor(0x6B, 0x75, 0x70)

HEAD = "Arial"
BODY = "Arial"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
SW, SH = 13.333, 7.5


def slide(bg=CREAM):
    s = prs.slides.add_slide(BLANK)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = bg
    return s


def rect(s, x, y, w, h, fill=None, line=None, shape=MSO_SHAPE.RECTANGLE, radius=None):
    sp = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill is None:
        sp.fill.background()
    else:
        sp.fill.solid()
        sp.fill.fore_color.rgb = fill
    if line is None:
        sp.line.fill.background()
    else:
        sp.line.color.rgb = line
        sp.line.width = Pt(1)
    sp.shadow.inherit = False
    if radius is not None and shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        try:
            sp.adjustments[0] = radius
        except Exception:
            pass
    return sp


def text(s, x, y, w, h, runs, size=18, color=INK, bold=False, align=PP_ALIGN.LEFT,
         font=BODY, anchor=MSO_ANCHOR.TOP, space_after=6, line_spacing=1.08, italic=False):
    """runs: str, o lista de párrafos; cada párrafo str o lista de (txt, opts)."""
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Pt(2)
    tf.margin_top = tf.margin_bottom = Pt(2)
    paras = runs if isinstance(runs, list) else [runs]
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(space_after)
        p.space_before = Pt(0)
        try:
            p.line_spacing = line_spacing
        except Exception:
            pass
        segs = para if isinstance(para, list) else [(para, {})]
        for txt, opts in segs:
            r = p.add_run()
            r.text = txt
            r.font.name = opts.get("font", font)
            r.font.size = Pt(opts.get("size", size))
            r.font.bold = opts.get("bold", bold)
            r.font.italic = opts.get("italic", italic)
            r.font.color.rgb = opts.get("color", color)
    return tb


def chip(s, x, y, label, fill=WHEAT, fg=DARK, w=None):
    w = w or (0.22 + 0.105 * len(label))
    c = rect(s, x, y, w, 0.42, fill=fill, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.5)
    text(s, x, y + 0.02, w, 0.38, label, size=12.5, color=fg, bold=True,
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, space_after=0)
    return c


def title_bar(s, kicker, title, dark=False):
    tc = WHEAT if dark else GREEN
    maincol = WHITE if dark else DARK
    rect(s, 0, 0.55, 0.18, 0.9, fill=WHEAT)
    text(s, 0.55, 0.42, 11.5, 0.4, kicker.upper(), size=13, color=tc, bold=True,
         font=HEAD, space_after=0)
    text(s, 0.52, 0.78, 12.2, 0.9, title, size=29, color=maincol, bold=True, font=HEAD,
         space_after=0)


def img(s, path, x, y, w=None, h=None):
    kw = {}
    if w:
        kw["width"] = Inches(w)
    if h:
        kw["height"] = Inches(h)
    return s.shapes.add_picture(str(path), Inches(x), Inches(y), **kw)


def footer(s, n, dark=False):
    col = SAGE if dark else GREY
    text(s, 0.55, SH - 0.5, 9, 0.3, "AgroBot-Hank · S-40 · M-02", size=9.5, color=col, space_after=0)
    text(s, SW - 1.4, SH - 0.5, 0.9, 0.3, str(n), size=9.5, color=col,
         align=PP_ALIGN.RIGHT, space_after=0)


# ===========================================================================
# 1 — Portada
# ===========================================================================
s = slide(DARK)
rect(s, 0, 0, SW, 0.28, fill=WHEAT)
rect(s, 0, SH - 0.28, SW, 0.28, fill=MID)
text(s, 0.9, 1.5, 11.5, 0.5, "SISTEMA DE DESARROLLO AGÉNTICO", size=15, color=SAGE,
     bold=True, font=HEAD, space_after=0)
text(s, 0.85, 2.1, 11.6, 2.0,
     [[("AgroBot-Hank", {"color": WHITE, "size": 54, "bold": True})],
      [("Cómo se construyó, paso a paso", {"color": WHEAT, "size": 30, "bold": True})]],
     font=HEAD, space_after=6)
text(s, 0.9, 4.5, 11.0, 1.3,
     "El chatbot forrajero del TP Integrador de IA Agéntica (UBA), y la distinción entre "
     "el asistente (con qué se construyó) y la solución (qué se entregó). Con análisis de "
     "costo y EDA sobre los 180 tickets.",
     size=17, color=SAGE, line_spacing=1.15)
text(s, 0.9, 6.35, 11.5, 0.4, "Sesión S-40 · milestone M-02 — presentación del sistema",
     size=12.5, color=MID, bold=True, space_after=0)

# ===========================================================================
# 2 — Qué es (la solución) + flujo
# ===========================================================================
s = slide()
title_bar(s, "La solución", "Qué es AgroBot-Hank")
text(s, 0.55, 1.75, 12.2, 1.0,
     [[("Un chatbot que responde consultas en lenguaje natural sobre un CSV forrajero y "
        "devuelve ", {}),
       ("un gráfico + un texto que lo explica", {"bold": True, "color": GREEN}),
       (". El modelo ", {}),
       ("nunca ejecuta código que él mismo genera", {"bold": True, "color": TERRA}),
       (": siempre pasa por una tool predefinida y validada (HANK-ADR-002).", {})]],
     size=16.5, line_spacing=1.15)
# flujo como chevrones
steps = ["Consulta NL", "Claude elige\nuna TOOL", "pandas +\nMatplotlib", "Claude\nexplica", "Streamlit\nmuestra"]
cols = [GREEN, MID, MID, MID, WHEAT]
fg = [WHITE, WHITE, WHITE, WHITE, DARK]
x = 0.55
w = 2.3
for i, (st, c, f) in enumerate(zip(steps, cols, fg)):
    shp = MSO_SHAPE.PENTAGON if i < len(steps) - 1 else MSO_SHAPE.ROUNDED_RECTANGLE
    rect(s, x, 3.15, w, 1.1, fill=c, shape=shp)
    text(s, x + 0.1, 3.2, w - 0.35, 1.0, st.replace("\n", " "), size=14, color=f, bold=True,
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, space_after=0)
    x += w + 0.08
text(s, 0.55, 4.75, 12.2, 2.0,
     [[("Componentes", {"bold": True, "color": DARK, "size": 17})],
      [("src/chatbot/", {"bold": True, "font": "Courier New", "color": GREEN}),
       ("  config · llm · data · charts (5 tools) · prompt · agent    ", {"font": "Courier New"}),
       ("app.py", {"bold": True, "font": "Courier New", "color": GREEN}),
       ("  UI Streamlit", {"font": "Courier New"})],
      [("Stack: Python 3.11 · anthropic SDK · pandas · matplotlib · streamlit · modelo claude-sonnet-4-6", {"color": GREY, "size": 13})]],
     size=14.5, line_spacing=1.2, space_after=8)
footer(s, 2)

# ===========================================================================
# 3 — Asistente vs solución
# ===========================================================================
s = slide()
title_bar(s, "La idea central", "El asistente  vs  la solución")
text(s, 0.55, 1.7, 12.2, 0.6,
     "Dos cosas distintas que conviven en el mismo repositorio de trabajo.", size=16, color=GREY)
# dos tarjetas
cardy, cardh = 2.4, 4.3
rect(s, 0.55, cardy, 6.0, cardh, fill=DARK, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.04)
rect(s, 6.78, cardy, 6.0, cardh, fill=GREEN, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.04)
text(s, 0.8, cardy + 0.2, 5.5, 0.5, "EL ASISTENTE", size=18, color=WHEAT, bold=True, space_after=0)
text(s, 0.8, cardy + 0.68, 5.5, 0.4, "con qué se construyó", size=13, color=SAGE, italic=True, space_after=0)
text(s, 0.8, cardy + 1.2, 5.5, 3.0,
     [[("Un sistema de desarrollo agéntico", {"bold": True, "color": WHITE})],
      [("· CLAUDE.md (reglas + routing)", {"color": WHITE})],
      [("· 39 ADRs (el porqué de cada decisión)", {"color": WHITE})],
      [("· 180 tickets + loop coder↔reviewer", {"color": WHITE})],
      [("· hooks, sesiones, registros", {"color": WHITE})],
      [("No se publica — se queda local", {"color": WHEAT, "bold": True})]],
     size=14.5, line_spacing=1.25, space_after=7)
text(s, 7.03, cardy + 0.2, 5.5, 0.5, "LA SOLUCIÓN", size=18, color=WHEAT, bold=True, space_after=0)
text(s, 7.03, cardy + 0.68, 5.5, 0.4, "qué se entregó", size=13, color=SAGE, italic=True, space_after=0)
text(s, 7.03, cardy + 1.2, 5.5, 3.0,
     [[("El producto AgroBot-Hank", {"bold": True, "color": WHITE})],
      [("· src/chatbot/ · app.py · tests/", {"color": WHITE})],
      [("· system prompt + golden set", {"color": WHITE})],
      [("· docs de producto + pyproject", {"color": WHITE})],
      [("· ~5 módulos Python + UI", {"color": WHITE})],
      [("Se publica — repo privado AgroBot-Hank", {"color": WHEAT, "bold": True})]],
     size=14.5, line_spacing=1.25, space_after=7)
footer(s, 3)

# ===========================================================================
# 4 — HANK-ADR-039: la solución es una fracción
# ===========================================================================
s = slide(DARK)
title_bar(s, "Evidencia — HANK-ADR-039", "La solución es una fracción del trabajo", dark=True)
text(s, 0.7, 2.0, 11.9, 2.1,
     [[("“El repo creció como un toolkit de desarrollo agéntico: .claude/ (14 agentes, hooks, "
        "reglas), 02-System/ (173 tickets, 38 ADR), scripts/ de auditoría, run-*.sh, "
        "monitoring/, docs/sessions/ (250+ archivos)… La solución evaluable del TP —el chatbot "
        "forrajero— es una fracción: src/chatbot/, app.py, tests/, pyproject.toml y las docs.”",
        {"italic": True, "color": WHITE, "size": 18})]],
     line_spacing=1.3)
text(s, 0.7, 4.05, 11.0, 0.4, "— HANK-ADR-039, que decidió publicar solo la solución", size=13,
     color=SAGE, bold=True)
# mecanismo
rect(s, 0.7, 4.8, 11.9, 1.4, fill=GREEN, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
text(s, 1.0, 4.95, 11.3, 1.2,
     [[("El mecanismo: ", {"bold": True, "color": WHEAT}),
       ("scripts/export_agrobot.py", {"bold": True, "font": "Courier New", "color": WHITE}),
       (" copia una lista blanca de paths al clon hermano ", {"color": WHITE}),
       ("../AgroBot-Hank_solution/", {"font": "Courier New", "color": WHITE}),
       (", desde donde se publica.", {"color": WHITE})],
      [("El asistente construyó la solución y la exportó limpia, sin arrastrar su maquinaria.",
        {"color": SAGE})]],
     size=15, line_spacing=1.2, space_after=6)
footer(s, 4, dark=True)

# ===========================================================================
# 5 — El asistente: 3 piezas
# ===========================================================================
s = slide()
title_bar(s, "El asistente", "Tres piezas que dejan rastro del cómo")
cards = [
    ("CLAUDE.md", "Las reglas del juego", ["Objetivo del proyecto", "Routing de agentes",
     "Reglas: backlog,", "changelog, decisiones", "“los subagentes nunca", "se invocan solos”"]),
    ("39 ADRs", "El porqué de cada decisión", ["Contexto + opciones", "con pros/cons",
     "Decisión + consecuencias", "Append-only: una decisión", "que cambia se supersede",
     "(HANK-ADR-039 ← HANK-ADR-016)"]),
    ("180 tickets", "Cómo se ejecutó el trabajo", ["tickets.json = fuente", "de verdad",
     "Estados + prioridades", "Loop coder→reviewer", "history/ registra costo,", "tokens y duración"]),
]
x = 0.55
cw = 4.0
for i, (h, sub, lines) in enumerate(cards):
    rect(s, x, 2.0, cw, 4.6, fill=WHITE, line=SAGE, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
    rect(s, x, 2.0, cw, 0.9, fill=GREEN, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08)
    text(s, x + 0.2, 2.1, cw - 0.4, 0.5, h, size=20, color=WHITE, bold=True, align=PP_ALIGN.CENTER,
         anchor=MSO_ANCHOR.MIDDLE, space_after=0)
    text(s, x + 0.2, 3.0, cw - 0.4, 0.5, sub, size=13.5, color=WHEAT, bold=True,
         align=PP_ALIGN.CENTER, space_after=0)
    text(s, x + 0.35, 3.55, cw - 0.6, 2.9,
         [[("· " + ln, {})] for ln in lines], size=14, color=INK, line_spacing=1.15, space_after=5)
    x += cw + 0.18
footer(s, 5)

# ===========================================================================
# 6 — ADRs clave (HANK-ADR-002 destacada)
# ===========================================================================
s = slide()
title_bar(s, "Decisiones registradas", "ADRs clave")
rect(s, 0.55, 1.8, 7.0, 4.8, fill=DARK, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.04)
text(s, 0.85, 2.0, 6.4, 0.5, "HANK-ADR-002 — la decisión de seguridad", size=17, color=WHEAT, bold=True)
text(s, 0.85, 2.65, 6.45, 3.7,
     [[("Tools predefinidas vs código generado por el LLM.", {"bold": True, "color": WHITE})],
      [("Se eligió exponer 5 tools de graficado con tool use del SDK, en lugar de ejecutar "
        "código Python que genera el modelo.", {"color": WHITE})],
      [("“No ejecutar código generado por el LLM elimina la clase de riesgo más "
        "significativa.”", {"italic": True, "color": SAGE})],
      [("Criterio decisivo: seguridad y predecibilidad del MVP.", {"color": WHEAT})]],
     size=15, line_spacing=1.22, space_after=9)
# lista derecha
text(s, 7.85, 1.95, 5.0, 4.8,
     [[("Otras decisiones", {"bold": True, "color": DARK, "size": 16})],
      [("HANK-ADR-001 · entorno Python (pyenv 3.11)", {})],
      [("HANK-ADR-003/004 · Streamlit; SDK directo", {})],
      [("HANK-ADR-006/007/010/038 · reglas de dominio", {})],
      [("   agronómico (campaña, estaciones,", {"color": GREY})],
      [("   soporte animal, equivalencias EV)", {"color": GREY})],
      [("HANK-ADR-017 · jurado de agentes (validación)", {})],
      [("HANK-ADR-011/012/013 · RAG (futuro)", {})],
      [("HANK-ADR-039 · publicar solo la solución", {"bold": True, "color": GREEN})]],
     size=14.5, line_spacing=1.3, space_after=6)
footer(s, 6)

# ===========================================================================
# 7 — Sistema de tickets + loop
# ===========================================================================
s = slide()
title_bar(s, "El motor del trabajo", "El sistema de tickets y el loop")
text(s, 0.55, 1.75, 12.2, 0.6,
     [[("Cada unidad de trabajo es un ticket ", {}),
       ("TECH-NNN", {"font": "Courier New", "bold": True, "color": GREEN}),
       (". El registro ", {}),
       ("tickets.json", {"font": "Courier New", "bold": True}),
       (" es la fuente de verdad.", {})]], size=16)
# loop diagram
loop = [("coordinator", MID), ("coder", GREEN), ("code-reviewer", GREEN), ("done", WHEAT)]
x = 0.8
for i, (lab, c) in enumerate(loop):
    fg = DARK if c == WHEAT else WHITE
    rect(s, x, 2.75, 2.5, 0.95, fill=c, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.12)
    text(s, x, 2.78, 2.5, 0.9, lab, size=15, color=fg, bold=True, align=PP_ALIGN.CENTER,
         anchor=MSO_ANCHOR.MIDDLE, space_after=0)
    if i < len(loop) - 1:
        text(s, x + 2.5, 2.78, 0.62, 0.9, "→", size=24, color=MID, align=PP_ALIGN.CENTER,
             anchor=MSO_ANCHOR.MIDDLE, space_after=0)
    x += 2.5 + 0.62
text(s, 0.8, 3.85, 11.5, 0.5,
     "Ciclo implement → review → fix → re-review (hasta 3 iteraciones; si no, queda blocked).",
     size=13.5, color=GREY)
# estados + trazabilidad
rect(s, 0.55, 4.7, 6.0, 1.9, fill=WHITE, line=SAGE, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
text(s, 0.8, 4.85, 5.5, 1.7,
     [[("Estados", {"bold": True, "color": GREEN, "size": 15})],
      [("done · ready · not_ready · blocked · pending · cancelled", {"size": 13.5})],
      [("Prioridades  P0 → P3", {"bold": True, "color": GREEN, "size": 15})],
      [("Por olas en paralelo (run-parallel.sh), según depends_on", {"size": 13})]],
     line_spacing=1.25, space_after=7)
rect(s, 6.78, 4.7, 6.0, 1.9, fill=WHITE, line=SAGE, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
text(s, 7.03, 4.85, 5.5, 1.7,
     [[("El proceso se mide a sí mismo", {"bold": True, "color": TERRA, "size": 15})],
      [("Cada corrida deja history/TECH-*.json con", {"size": 13.5})],
      [("total_cost_usd, tokens y duración.", {"font": "Courier New", "size": 12.5})],
      [("Eso alimenta el análisis de costo que sigue.", {"size": 13.5, "color": GREY})]],
     line_spacing=1.25, space_after=7)
footer(s, 7)

# ===========================================================================
# 8 — El proceso por fases
# ===========================================================================
s = slide()
title_bar(s, "Paso a paso", "El proceso, por fases")
phases = [
    "Entorno / Setup — intérprete, venv, pytest",
    "Datos / CSV — carga, esquema, binning temporal, filtros",
    "Gráficos / Tools — las 5 tools predefinidas + validación",
    "Agente / LLM — orquestación query→tool_use→explicación",
    "Lógica de dominio — soporte animal, demanda, series",
    "UI Streamlit — chat, historial, estilo minimalista",
    "Evaluación / Golden set — jurado de agentes + auditor",
    "Docs / Presentación — docs autogeneradas, diagramas",
    "Deploy / Export — export por lista blanca al repo privado",
]
y = 1.95
for i, ph in enumerate(phases):
    c = WHEAT if i == 6 else GREEN
    rect(s, 0.6, y, 0.5, 0.5, fill=c, shape=MSO_SHAPE.OVAL)
    text(s, 0.6, y + 0.02, 0.5, 0.46, str(i + 1), size=15, color=(DARK if i == 6 else WHITE),
         bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, space_after=0)
    bold = i == 6
    extra = "   ← la fase más cara (40,7% del costo)" if i == 6 else ""
    text(s, 1.25, y + 0.04, 11.4, 0.5,
         [[(ph, {"bold": bold, "color": (TERRA if bold else INK)}),
           (extra, {"color": TERRA, "bold": True, "size": 13})]],
         size=15.5, anchor=MSO_ANCHOR.MIDDLE, space_after=0)
    y += 0.54
text(s, 0.6, y + 0.05, 11.8, 0.5,
     "Transversal: infra agéntica (tickets, ADRs, sanity, hooks) y RAG/corpus como alcance futuro.",
     size=12.5, color=GREY, italic=True)
footer(s, 8)

# ===========================================================================
# 9 — Costo: números grandes
# ===========================================================================
s = slide(DARK)
title_bar(s, "Análisis de costo", "Cuánto costó construirlo", dark=True)
stats = [("USD 233,89", "costo total"), ("130", "runs sobre 103 tickets"),
         ("16,9 h", "de ejecución agéntica"), ("65,2 M", "tokens (59,2 M cache)")]
x = 0.6
cw = 2.95
for val, lab in stats:
    rect(s, x, 2.3, cw, 2.1, fill=GREEN, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.07)
    text(s, x + 0.1, 2.55, cw - 0.2, 0.9, val, size=30, color=WHEAT, bold=True,
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, space_after=0)
    text(s, x + 0.15, 3.55, cw - 0.3, 0.7, lab, size=13.5, color=WHITE, align=PP_ALIGN.CENTER,
         anchor=MSO_ANCHOR.MIDDLE, space_after=0)
    x += cw + 0.12
text(s, 0.6, 4.8, 12.1, 1.6,
     [[("Media por ticket USD 2,27 · mediana USD 1,55", {"color": SAGE, "bold": True})],
      [("El prompt caching abarata la mayor parte del contexto repetido: por eso el costo "
        "es bajo para 65 M tokens.", {"color": WHITE})]],
     size=16, line_spacing=1.25, space_after=10)
footer(s, 9, dark=True)

# ===========================================================================
# 10 — Costo por fase (chart)
# ===========================================================================
s = slide()
title_bar(s, "EDA — costo por fase", "Validar costó más que construir")
if (CHARTS / "costo_por_fase.png").exists():
    img(s, CHARTS / "costo_por_fase.png", 0.5, 1.95, w=7.6)
rect(s, 8.9, 1.9, 3.95, 4.5, fill=CREAM, line=WHEAT, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
text(s, 9.15, 2.1, 3.5, 4.2,
     [[("40,7 %", {"size": 34, "bold": True, "color": TERRA})],
      [("del costo se fue en Evaluación / Golden set.", {"size": 14})],
      [("", {})],
      [("El jurado de agentes (HANK-ADR-017) corre varios subagentes por pregunta y vota: es "
        "intrínsecamente caro.", {"size": 13.5, "color": INK})],
      [("UI + lógica + datos ≈ 24 %.", {"size": 13.5, "color": GREEN, "bold": True})]],
     line_spacing=1.2, space_after=7)
footer(s, 10)

# ===========================================================================
# 11 — Top tickets + Pareto
# ===========================================================================
s = slide()
title_bar(s, "EDA — concentración", "Pocos tickets, casi todo el gasto")
if (CHARTS / "top_tickets.png").exists():
    img(s, CHARTS / "top_tickets.png", 0.6, 1.85, h=5.0)
rect(s, 9.1, 1.95, 3.75, 4.4, fill=DARK, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
text(s, 9.35, 2.2, 3.3, 4.0,
     [[("Pareto", {"size": 20, "bold": True, "color": WHEAT})],
      [("57 tickets (31,7%) = 80% del gasto.", {"color": WHITE, "size": 14.5})],
      [("", {})],
      [("Reintentos caros", {"size": 18, "bold": True, "color": WHEAT})],
      [("18 tickets con 2+ runs = 42% del costo (USD 98,18), casi todos del jurado.",
        {"color": WHITE, "size": 14.5})]],
     line_spacing=1.22, space_after=8)
footer(s, 11)

# ===========================================================================
# 12 — Costo en el tiempo
# ===========================================================================
s = slide()
title_bar(s, "EDA — serie temporal", "El costo acumulado en el tiempo")
if (CHARTS / "costo_en_el_tiempo.png").exists():
    img(s, CHARTS / "costo_en_el_tiempo.png", 2.26, 1.95, h=4.9)
footer(s, 12)

# ===========================================================================
# 13 — Resumen tickets por fase (tabla)
# ===========================================================================
s = slide()
title_bar(s, "Repaso", "Los 180 tickets, por fase")
rows = [
    ("Evaluación / Golden set", "38", "20", "95,11", "40,7"),
    ("Infra agéntica", "29", "20", "38,20", "16,3"),
    ("UI Streamlit", "18", "15", "19,22", "8,2"),
    ("Datos / CSV", "14", "8", "15,41", "6,6"),
    ("Docs / Presentación", "10", "8", "11,98", "5,1"),
    ("Gráficos / Tools", "12", "8", "11,74", "5,0"),
    ("Lógica de dominio", "14", "6", "11,13", "4,8"),
    ("Deploy / Export", "11", "7", "10,60", "4,5"),
    ("RAG / Corpus (futuro)", "5", "1", "7,16", "3,1"),
    ("Agente / LLM", "12", "3", "6,31", "2,7"),
    ("Tests/Fixes · Entorno · Otros", "17", "7", "7,01", "3,0"),
    ("TOTAL", "180", "103", "233,89", "100"),
]
headers = ["Fase", "Tickets", "Ejec.", "USD", "%"]
ncols = 5
colw = [5.0, 1.6, 1.6, 2.0, 1.6]
x0, y0 = 0.9, 1.9
rh = 0.37
# header
cx = x0
for j, hdr in enumerate(headers):
    rect(s, cx, y0, colw[j], rh, fill=DARK)
    text(s, cx + 0.08, y0, colw[j] - 0.12, rh, hdr, size=12.5, color=WHITE, bold=True,
         align=(PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER), anchor=MSO_ANCHOR.MIDDLE, space_after=0)
    cx += colw[j]
y = y0 + rh
for ri, row in enumerate(rows):
    total = row[0] == "TOTAL"
    bg = WHEAT if total else (WHITE if ri % 2 == 0 else CREAM)
    cx = x0
    for j, val in enumerate(row):
        rect(s, cx, y, colw[j], rh, fill=bg, line=SAGE)
        text(s, cx + 0.08, y, colw[j] - 0.12, rh, val, size=12,
             color=(DARK if total else INK), bold=(total or j == 0),
             align=(PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER),
             anchor=MSO_ANCHOR.MIDDLE, space_after=0)
        cx += colw[j]
    y += rh
text(s, 0.9, y + 0.08, 11.5, 0.4,
     "Detalle ticket por ticket (los 180) en construccion-agrobot-hank.md, §6.", size=12,
     color=GREY, italic=True)
footer(s, 13)

# ===========================================================================
# 14 — Cómo iniciarlo / componentes
# ===========================================================================
s = slide(DARK)
title_bar(s, "Demo", "Cómo se inicia y qué componentes tiene", dark=True)
rect(s, 0.6, 2.0, 7.0, 4.5, fill=RGBColor(0x10, 0x2A, 0x20), shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.04)
text(s, 0.85, 2.2, 6.5, 4.1,
     [[("# entorno", {"font": "Courier New", "color": SAGE, "size": 13})],
      [("pyenv install 3.11.13", {"font": "Courier New", "color": WHITE, "size": 13.5})],
      [("python3.11 -m venv .venv && source .venv/bin/activate", {"font": "Courier New", "color": WHITE, "size": 12.5})],
      [("pip install -r requirements.txt && pip install -e .", {"font": "Courier New", "color": WHITE, "size": 12.5})],
      [("cp .env.example .env   # ANTHROPIC_API_KEY", {"font": "Courier New", "color": WHITE, "size": 12.5})],
      [("", {})],
      [("# levantar la app", {"font": "Courier New", "color": SAGE, "size": 13})],
      [("streamlit run app.py", {"font": "Courier New", "color": WHEAT, "size": 15, "bold": True})]],
     line_spacing=1.3, space_after=5)
text(s, 7.85, 2.0, 5.0, 4.6,
     [[("Componentes", {"bold": True, "color": WHEAT, "size": 17})],
      [("config.py  .env / modelo / CSV", {"color": WHITE})],
      [("llm.py  cliente Anthropic", {"color": WHITE})],
      [("data.py  carga CSV + esquema", {"color": WHITE})],
      [("charts/  5 tools + validación", {"color": WHITE})],
      [("prompt/  system prompt", {"color": WHITE})],
      [("agent.py  orquestación", {"color": WHITE})],
      [("app.py  UI Streamlit (chat)", {"color": WHITE})]],
     size=15, line_spacing=1.35, space_after=6)
footer(s, 14, dark=True)

# ===========================================================================
# 15 — Cierre
# ===========================================================================
s = slide(DARK)
rect(s, 0, 0, SW, 0.28, fill=WHEAT)
rect(s, 0, SH - 0.28, SW, 0.28, fill=MID)
text(s, 0.9, 2.1, 11.5, 1.5,
     [[("El asistente construyó", {"color": WHITE, "size": 36, "bold": True})],
      [("y exportó la solución.", {"color": WHEAT, "size": 36, "bold": True})]],
     font=HEAD, space_after=4)
text(s, 0.9, 4.0, 11.3, 1.6,
     [[("180 tickets · 39 ADRs · USD 233,89 · una solución limpia y clonable.", {"color": SAGE, "size": 18})],
      [("Próximo alcance: RAG sobre corpus agronómico propio (HANK-ADR-011/012/013).", {"color": WHITE, "size": 16})]],
     line_spacing=1.3, space_after=10)
text(s, 0.9, 6.3, 11.5, 0.4, "S-40 · M-02 — presentación del sistema a Magu", size=12.5,
     color=MID, bold=True, space_after=0)

prs.save(str(OUT))
print("guardado:", OUT, f"({len(prs.slides._sldIdLst)} slides)")
