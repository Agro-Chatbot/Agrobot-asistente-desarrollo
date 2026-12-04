#!/usr/bin/env python3
"""Genera evaluacion-agrobot-hank.pptx: evaluación integral de AgroBot-Hank (S-238).

Helpers y paleta copiados de ../presentacion-agrobot-hank/build_pptx.py.
Requiere python-pptx; los PNG de assets/ salen de charts.py.
"""
from pathlib import Path


from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

HERE = Path(__file__).resolve().parent
ASSETS = HERE / "assets"
OUT = HERE / "evaluacion-agrobot-hank.pptx"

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
    text(s, 0.55, SH - 0.5, 9, 0.3, "AgroBot-Hank · Evaluación integral · S-238 · nov-2026",
         size=9.5, color=col, space_after=0)
    text(s, SW - 1.4, SH - 0.5, 0.9, 0.3, str(n), size=9.5, color=col,
         align=PP_ALIGN.RIGHT, space_after=0)


def kpi(s, x, y, w, value, label, fill=WHITE, vcol=DARK, lcol=GREY, h=1.45):
    rect(s, x, y, w, h, fill=fill, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08)
    text(s, x + 0.2, y + 0.12, w - 0.4, 0.7, value, size=30, color=vcol, bold=True,
         font=HEAD, space_after=0)
    text(s, x + 0.2, y + 0.82, w - 0.4, h - 0.9, label, size=12.5, color=lcol,
         space_after=0, line_spacing=1.05)


def bullets(s, x, y, w, h, items, size=15, color=INK, mark="•  ", mcol=MID, space_after=7):
    paras = []
    for it in items:
        segs = it if isinstance(it, list) else [(it, {})]
        paras.append([(mark, {"color": mcol, "bold": True})] + segs)
    return text(s, x, y, w, h, paras, size=size, color=color, line_spacing=1.12,
                space_after=space_after)


def table(s, x, y, widths, rows, size=12.5, rh=0.42, header_fill=DARK, zebra=True, colors=None):
    """rows[0] = encabezado. colors: dict {(r, c): RGBColor} para texto."""
    for r, row in enumerate(rows):
        cy = y + r * rh
        if r == 0:
            rect(s, x, cy, sum(widths), rh, fill=header_fill)
        elif zebra and r % 2 == 0:
            rect(s, x, cy, sum(widths), rh, fill=RGBColor(0xEE, 0xEA, 0xDE))
        cx = x
        for c, cell in enumerate(row):
            col = WHITE if r == 0 else (colors or {}).get((r, c), INK)
            text(s, cx + 0.08, cy + 0.02, widths[c] - 0.16, rh - 0.04, cell, size=size,
                 color=col, bold=(r == 0 or c == 0), anchor=MSO_ANCHOR.MIDDLE,
                 space_after=0, line_spacing=1.0)
            cx += widths[c]


def note(s, y, txt, color=GREY, size=11.5):
    text(s, 0.55, y, 12.2, 0.4, txt, size=size, color=color, italic=True, space_after=0)


OK, MED, BAD = GREEN, RGBColor(0xA0, 0x6B, 0x2A), TERRA
n = 0


def next_n():
    global n
    n += 1
    return n


# 1 — Portada ================================================================
s = slide(DARK); next_n()
rect(s, 0, 0, SW, 0.28, fill=WHEAT)
rect(s, 0, SH - 0.28, SW, 0.28, fill=MID)
text(s, 0.9, 1.4, 11.5, 0.5, "EVALUACIÓN INTEGRAL · TP IA AGÉNTICA (UBA)", size=15, color=SAGE,
     bold=True, font=HEAD, space_after=0)
text(s, 0.85, 2.0, 11.6, 2.0,
     [[("AgroBot-Hank", {"color": WHITE, "size": 54, "bold": True})],
      [("Dónde está, cuánto costó y qué le falta", {"color": WHEAT, "size": 30, "bold": True})]],
     font=HEAD, space_after=6)
text(s, 0.9, 4.4, 11.3, 1.4,
     "Problema, diseño actual, evolución desde la primera iteración, observabilidad, costo de "
     "desarrollo por ticket, límites y contraste con lo visto en la materia. Todas las cifras "
     "salen del repo (tickets, ADRs, history/, mlflow.db, auditorías).",
     size=17, color=SAGE, line_spacing=1.15)
text(s, 0.9, 6.35, 11.5, 0.4, "Corte: 30-nov-2026 · repo Chatbot-Hank_agro + export AgroBot-Hank_solution",
     size=12.5, color=MID, bold=True, space_after=0)

# 2 — Resumen ejecutivo ======================================================
s = slide(); k = next_n()
title_bar(s, "Resumen", "En una slide")
kpi(s, 0.55, 1.85, 2.9, "147 / 218", "tickets done (67%) en 3 meses · 52 ADRs · 445 tests")
kpi(s, 3.6, 1.85, 2.9, "USD 253", "loop agéntico (155 runs) · piso total ~USD 297", vcol=TERRA)
kpi(s, 6.65, 1.85, 2.9, "51% → 22%", "rechazos del auditor (68 → 40 preguntas; set y modo distintos)", vcol=GREEN)
kpi(s, 9.7, 1.85, 3.08, "0 / 148", "auditorías con revisión humana · juez sin calibrar", vcol=TERRA)
text(s, 0.55, 3.65, 12.2, 0.5, "Veredicto", size=17, color=DARK, bold=True, space_after=0)
bullets(s, 0.55, 4.1, 12.2, 2.7, [
    [("Diseño sólido: ", {"bold": True}), ("tools predefinidas + SQL solo-SELECT en sandbox DuckDB; aplica casi al pie de la letra la clase del 08-oct (preferir lo determinístico).", {})],
    [("Evaluación rica pero sin ancla: ", {"bold": True}), ("jurado + auditor + golden set, pero sin baseline, sin humano y sin corrida del diseño actual (SQL y multi-turno, 21-nov).", {})],
    [("Costo: ", {"bold": True}), ("validar costó más que construir (41% del gasto fue evaluación). La 2da iteración bajó el costo por ticket a la mitad.", {})],
    [("Lo que falta para la nota: ", {"bold": True}), ("medir el sistema actual con API real, 30 anotaciones humanas, costo/latencia por consulta y resolver el RAG (hacerlo o supersederlo).", {})],
], size=15)
footer(s, k)

# 3 — Problema =================================================================
s = slide(); k = next_n()
title_bar(s, "El problema", "No faltan datos: el productor no puede usarlos solo")
text(s, 0.55, 1.8, 12.2, 0.9,
     [[("El productor ganadero ya tiene las tasas de crecimiento de pasturas por lote, campaña y recurso. "
        "Leerlas exige un técnico o manejar planillas. AgroBot-Hank recibe ", {}),
       ("una pregunta con palabras del campo", {"bold": True, "color": GREEN}),
       (" y devuelve ", {}), ("un gráfico + 2–4 frases", {"bold": True, "color": GREEN}),
       (" que lo explican.", {})]], size=16, line_spacing=1.15)
table(s, 0.55, 3.0, [3.6, 8.6], [
    ["Decisión que habilita", "Cómo la resuelve"],
    ["Carga animal", "soporte_animal: producción / ración → EV y EV/ha (8 kg MS/día por EV, HANK-ADR-010/038)"],
    ["Comparar campañas y lotes", "filters multivalor + group_by en una sola call (HANK-ADR-034/036)"],
    ["Sequía y lluvia", "2º dataset de precipitaciones 2018–2026, sin afirmar causalidad (HANK-ADR-044)"],
    ["Raciones y demanda", "soporte_animal con ración configurable"],
    ["Cruces no previstos", "consultar_sql: 1 SELECT sobre DuckDB aislado (HANK-ADR-047)"],
], size=13, rh=0.46)
note(s, 6.0, "Por qué un agente y no un dashboard: con menús el usuario tiene que saber qué columna, filtro y agregación elegir. "
     "El LLM traduce la intención coloquial a la consulta; el cálculo no es suyo.")
footer(s, k)

# 4 — Usuario, datos y alcance ================================================
s = slide(); k = next_n()
title_bar(s, "Usuario y alcance", "Preguntas reales, datos reales, alcance acotado")
kpi(s, 0.55, 1.85, 3.0, "176.121", "filas reales de tasas 2019–2026, 32 campos (HANK-ADR-041)")
kpi(s, 3.7, 1.85, 3.0, "24 + 40", "preguntas de un productor real (ronda 2) y del docx (ronda 3)")
kpi(s, 6.85, 1.85, 3.0, "504", "filas de sample.csv sintético en el repo público (HANK-ADR-031)")
kpi(s, 10.0, 1.85, 2.78, "80%", "meta de respuestas correctas de la propuesta (no alcanzada)", vcol=TERRA)
text(s, 0.55, 3.6, 6.0, 0.4, "Dentro", size=17, color=GREEN, bold=True, space_after=0)
bullets(s, 0.55, 4.05, 6.0, 2.8, [
    "Tasas por lote, campaña y período", "Soporte animal y raciones",
    "Comparación de campañas y lotes", "Lluvia vs. crecimiento (sin causalidad)",
    "UI web conversacional con historial de 5 turnos"], size=14.5)
text(s, 6.9, 3.6, 6.0, 0.4, "Fuera", size=17, color=TERRA, bold=True, space_after=0)
bullets(s, 6.9, 4.05, 5.9, 2.8, [
    "Variables financieras y plan forrajero anual", "Recomendaciones agronómicas: describe, no recomienda",
    "Temperatura y heladas: no hay dato", "Multiusuario, login, ingesta automática",
    "Plan B (confirmar interpretación): no implementado"], size=14.5, mcol=TERRA)
footer(s, k)

# 5 — Diseño actual: flujo ====================================================
s = slide(); k = next_n()
title_bar(s, "Diseño actual", "Un loop de tool use acotado, en tres capas")
steps = [("Pregunta", "Streamlit"), ("service.py", "valida entrada"), ("agent.py", "loop ≤ 8 pasos"),
         ("Tool o SQL", "validados"), ("Explicación", "2–4 frases")]
cols = [GREEN, MID, MID, MID, WHEAT]
fg = [WHITE, WHITE, WHITE, WHITE, DARK]
x, w = 0.55, 2.38
for i, ((t1, t2), c, f) in enumerate(zip(steps, cols, fg)):
    shp = MSO_SHAPE.PENTAGON if i < len(steps) - 1 else MSO_SHAPE.ROUNDED_RECTANGLE
    rect(s, x, 1.95, w, 1.05, fill=c, shape=shp)
    text(s, x + 0.12, 1.98, w - 0.6, 1.0, [[(t1, {"bold": True, "size": 15})], [(t2, {"size": 12.5})]],
         color=f, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, space_after=0)
    x += w + 0.08
table(s, 0.55, 3.35, [2.6, 9.6], [
    ["Pieza", "Qué es"],
    ["7 tools", "bar · line · scatter · histogram · pie · soporte_animal · consultar_sql (1 tool por turno, tool_choice=auto)"],
    ["Sandbox SQL", "DuckDB :memory:, 1 SELECT, sin acceso externo, config bloqueada, 15 s, ≤20.000 filas; el modelo ve ≤60"],
    ["Guardas de dominio", "regex en código contra SUM de la tasa y SUM de superficie (HANK-ADR-047/052)"],
    ["System prompt", "12 secciones curadas, ~21,8k caracteres de reglas de dominio (HANK-ADR-032)"],
    ["Memoria", "últimos 5 turnos como texto plano, solo en la sesión del navegador (HANK-ADR-046)"],
    ["Proveedores", "Claude Sonnet 4.6 por defecto; Gemini, Groq, OpenRouter vía adaptador (HANK-ADR-049)"],
], size=12.5, rh=0.45)
footer(s, k)

# 6 — Evolución: 1ra iteración vs hoy =========================================
s = slide(); k = next_n()
title_bar(s, "Evolución", "Primera iteración (sep) vs. hoy (nov)")
table(s, 0.55, 1.85, [2.3, 4.6, 5.3], [
    ["Dimensión", "1ra iteración", "Hoy"],
    ["Arquitectura", "app.py → 5 tools de gráfico, 1 CSV, SDK directo", "7 tools, 2 datasets, loop SQL, service.py, multi-proveedor"],
    ["Ejecución de código", "Prohibida: solo tools (ADR-002)", "SQL solo-SELECT en sandbox (ADR-047 supersede 002)"],
    ["Calidad", "tool_choice=any: siempre un gráfico, sumas infladas", "auto: puede abstenerse; dedup_by; declara límites"],
    ["Clima", "No había; atribuía sequía sin datos", "Lluvia por campo 2018–2026 sin causalidad (ADR-044)"],
    ["Evaluación", "Plan: 15–25 preguntas + juez", "Jurado de 3 + auditor + golden set de 84, 148 auditorías"],
    ["Observabilidad", "Ninguna", "MLflow autolog opcional (ADR-048)"],
    ["Costo estimado", "USD 0,003 por consulta", "~USD 0,05 por pregunta observado (15–20×)"],
], size=12.5, rh=0.56, colors={(7, 2): TERRA})
note(s, 6.45, "Fuente: CHANGELOG, 02-System/decisions.json (52 ADRs, 4 supersedidas: 002→047, 004→049, 016→039, 033→044).")
footer(s, k)

# 7 — Línea de tiempo =========================================================
s = slide(); k = next_n()
title_bar(s, "Evolución", "Cómo se llegó: doce fases en tres meses")
hitos = [
    ("28-ago → 03-sep", "MVP", "5 tools, Streamlit, sin codegen"),
    ("08-sep", "Dominio", "campaña, estaciones, filtros, soporte animal: respondibles 6 → 14 de 20"),
    ("10 → 12-sep", "EDA + jurado", "EDA detecta superficie inflada 322× y tasas sumadas; nace el jurado"),
    ("14 → 15-sep", "Auditoría", "golden set, auditor de completitud, tool_choice=auto, export público"),
    ("27-oct → 03-nov", "Datos nuevos", "dataset real de 176k filas + precipitaciones: 7 preguntas no_tool → ok"),
    ("21-nov", "Producto", "multi-turno, SQL SELECT, MLflow, multi-proveedor, service.py (fork de Daniel)"),
    ("30-nov", "Semántica", "dedup_by y guardas de suma de superficie: 27.217 → 30.271 ha"),
]
rect(s, 1.0, 1.95, 0.06, 4.75, fill=SAGE)
for i, (f, t, d) in enumerate(hitos):
    y = 1.85 + i * 0.68
    rect(s, 0.86, y + 0.12, 0.34, 0.34, fill=WHEAT if i in (1, 5) else MID, shape=MSO_SHAPE.OVAL)
    text(s, 1.45, y + 0.06, 2.3, 0.45, f, size=13, color=GREY, bold=True, space_after=0)
    text(s, 3.75, y + 0.06, 2.0, 0.45, t, size=14.5, color=DARK, bold=True, space_after=0)
    text(s, 5.75, y + 0.06, 7.1, 0.5, d, size=13.5, color=INK, space_after=0)
footer(s, k)

# 8 — Progreso =================================================================
s = slide(); k = next_n()
title_bar(s, "Progreso", "218 tickets, pero solo 18 sesiones de trabajo humano")
table(s, 0.55, 1.85, [2.2, 1.0, 1.0], [
    ["Estado", "n", "%"], ["done", "147", "67%"], ["pending", "29", "13%"], ["not_ready", "21", "10%"],
    ["blocked", "9", "4%"], ["cancelled", "7", "3%"], ["ready", "5", "2%"],
], size=13.5, rh=0.48, colors={(1, 1): GREEN, (1, 2): GREEN, (4, 1): TERRA, (4, 2): TERRA})
bullets(s, 5.2, 1.85, 7.6, 4.8, [
    [("Septiembre concentró el trabajo: ", {"bold": True}), ("129 de 155 corridas de tickets y USD 233 de 253.", {})],
    [("Desde octubre, ciclos /construir ", {"bold": True}), ("de USD 3–8 por feature, un solo run por ticket.", {})],
    [("390 sesiones registradas, 18 con trabajo humano. ", {"bold": True}), ("El resto son agentes headless: 148 votos del jurado, 71 coordinators, ~118 corridas de preguntas y auditorías.", {})],
    [("Tests: 25 → 445 ", {"bold": True}), ("entre el 3-sep y el 30-nov.", {})],
    [("Abierto: ", {"bold": True}), ("validación manual de SQL y multi-turno (207), fixes de agregación (071–074, 202, 203), golden set real bloqueado por crédito (164), RAG (060–064), hardening (023–029).", {})],
], size=14.5)
footer(s, k)

# 9 — Observabilidad ==========================================================
s = slide(); k = next_n()
title_bar(s, "Observabilidad", "Dos capas que no se tocan")
kpi(s, 0.55, 1.85, 2.95, "19", "trazas en mlflow.db, todas del 21-nov (≈1,5 h de prueba)")
kpi(s, 3.65, 1.85, 2.95, "3,4 s", "latencia media por llamada al LLM (MLflow)")
kpi(s, 6.75, 1.85, 2.95, "14,4k", "tokens de entrada por llamada · 0% cache", vcol=TERRA)
kpi(s, 9.85, 1.85, 2.93, "USD 159", "costo de evaluar: jurado 101 + auditorías 58", vcol=TERRA)
text(s, 0.55, 3.55, 6.0, 0.4, "Se mide", size=17, color=GREEN, bold=True, space_after=0)
bullets(s, 0.55, 4.0, 6.0, 2.9, [
    "Por llamada al LLM: prompt, tools, tokens, costo, latencia (solo si MLFLOW_TRACKING_URI está)",
    "Por pregunta evaluada: veredicto, score 1–5, faltantes tipados, tool vs. esperada",
    "Costo de cada juez en history/",
    "Bucle faltante → ticket → fix (top: fecha de referencia 24, lluvia 19)"], size=13.5)
text(s, 6.9, 3.55, 6.0, 0.4, "No se mide", size=17, color=TERRA, bold=True, space_after=0)
bullets(s, 6.9, 4.0, 5.9, 2.9, [
    "La consulta como unidad: cada span es suelto, no hay árbol LLM → tool → LLM",
    "Uso real: sin session_id, sin feedback, sin tráfico",
    "El diseño actual: 0 auditorías de SQL y multi-turno",
    "Acuerdo entre jueces ni con humano; exactitud numérica"], size=13.5, mcol=TERRA)
footer(s, k)

# 10 — Calidad medida =========================================================
s = slide(); k = next_n()
title_bar(s, "Calidad medida", "El auditor muestra mejora, con salvedades fuertes")
img(s, ASSETS / "evolucion_auditoria.png", 0.45, 1.75, w=7.4)
bullets(s, 8.1, 1.9, 4.75, 4.9, [
    [("Rechazos 51% → 22%; ", {"bold": True}), ("score medio 2,48 → 3,34 de 5; faltantes 205 → 104.", {})],
    [("Ronda 03 vs. 02: ", {"bold": True}), ("7 preguntas no_tool → ok, 0 regresiones.", {})],
    [("Pero no es comparable 1:1: ", {"bold": True, "color": TERRA}), ("cambia el set (68 → 40), el modo (API real → claude -p simulado) y el código.", {})],
    [("Score ≥4 en la última ronda: 50%, ", {"bold": True}), ("lejos del 80% de la hipótesis.", {})],
    [("Aprueba pleno: ", {"bold": True}), ("3 de 148.", {})],
], size=14)
footer(s, k)

# 11 — Costo total ============================================================
s = slide(); k = next_n()
title_bar(s, "Costo de desarrollo", "USD 253 en el loop agéntico; el total real es mayor")
kpi(s, 0.55, 1.85, 2.95, "USD 253,48", "155 runs de run-ticket.sh sobre 128 de 218 tickets", vcol=TERRA)
kpi(s, 3.65, 1.85, 2.95, "463 M", "tokens totales · 91% cache-read · 6,2 M output")
kpi(s, 6.75, 1.85, 2.95, "USD 1,40", "mediana por ticket (media 1,98 · máx. 15,72)")
kpi(s, 9.85, 1.85, 2.93, "1,55 → 0,73", "mediana USD por ticket: sep vs. oct–nov", vcol=GREEN)
img(s, ASSETS / "distribucion_costo.png", 0.45, 3.5, h=3.35)
bullets(s, 6.0, 3.6, 6.8, 3.3, [
    [("El costo oculto son las conversaciones. ", {"bold": True}), ("El 21-nov (único día con telemetría completa) las conversaciones interactivas en Opus costaron ~USD 36: 4,6× la ejecución de tickets.", {})],
    [("Piso verificable: ~USD 297 ", {"bold": True}), ("(253 + 7 de refine + 36 de conversación del 21-nov).", {})],
    [("El EDA anterior subestimaba tokens 7× ", {"bold": True}), ("(65 M): contaba solo el loop del coordinator, no los subagentes. El USD coincide.", {})],
], size=13.5)
footer(s, k)

# 12 — Costo por fase =========================================================
s = slide(); k = next_n()
title_bar(s, "Costo por fase", "Validar costó más que construir")
img(s, ASSETS / "costo_por_fase.png", 0.45, 1.75, h=5.15)
bullets(s, 7.95, 1.95, 4.85, 4.9, [
    [("Evaluación / golden set: USD 103 (41%). ", {"bold": True, "color": TERRA}), ("Jurado, rondas, auditoría.", {})],
    [("Producto (UI + datos + dominio + gráficos + agente): USD 74 (29%).", {"bold": True})],
    [("Infra agéntica: USD 38 (15%).", {"bold": True})],
    [("RAG: USD 7 hundidos ", {"bold": True}), ("en un ticket bloqueado (T-061).", {})],
    [("Fase por keywords del título: ", {"italic": True}), ("aproximada, sobre todo en oct–nov.", {"italic": True})],
], size=14)
footer(s, k)

# 13 — Top-10 tickets =========================================================
s = slide(); k = next_n()
title_bar(s, "Costo por ticket", "Los diez más caros: 8 son de evaluación")
img(s, ASSETS / "top10_tickets.png", 0.45, 1.75, h=5.15)
bullets(s, 7.95, 1.95, 4.85, 4.9, [
    [("Top-10 = USD 80 ", {"bold": True}), ("(32% del total).", {})],
    [("Los reintentos son caros: ", {"bold": True}), ("18 tickets con 2+ runs suman USD 98 (39%).", {})],
    [("Pareto: ", {"bold": True}), ("68 tickets (53% de los que tienen dato) concentran el 80% del costo.", {})],
    [("La 2da iteración (fork + SQL): ", {"bold": True}), ("25 tickets, USD 19,58, un run cada uno.", {})],
    [("Tabla completa: ", {"bold": True}), ("costos_por_ticket.csv (218 filas).", {})],
], size=14)
footer(s, k)

# 14 — Límites ================================================================
s = slide(); k = next_n()
title_bar(s, "Límites", "Lo que hoy no puede o no está probado")
table(s, 0.55, 1.85, [3.0, 9.2], [
    ["Frente", "Límite"],
    ["Evaluación", "Lo publicado (SQL, multi-turno, 21-nov) no es lo evaluado (≤03-nov); las últimas rondas son simuladas"],
    ["Correctitud", "Guardas regex eludibles (217/218); lluvia con mean como total (202); afirmaciones sin tool call (203)"],
    ["Seguridad", "Sin auth, rate limit ni tope de gasto; prompt injection vía valores del CSV pendiente (024)"],
    ["Costo/latencia", "Hasta 9 llamadas por pregunta, ~14k tokens cada una, sin prompt caching ni USD por consulta"],
    ["Memoria", "5 turnos sin datos; no persiste; los seguimientos no se evalúan"],
    ["Dominio", "Sin temperatura, pronóstico ni finanzas; soporte animal = capacidad potencial máxima"],
    ["Repo publicado", "Va detrás del desarrollo (falta guarda de ADR-052), sin evaluación, sin Docker, 1 autor"],
], size=12.5, rh=0.6)
footer(s, k)

# 15 — IAA: bien aplicado =====================================================
s = slide(); k = next_n()
title_bar(s, "Contraste con IAA", "Lo que está bien aplicado")
table(s, 0.55, 1.85, [3.6, 6.6, 2.0], [
    ["Concepto (clase)", "Aplicación en AgroBot-Hank", "Nota"],
    ["Preferir lo determinístico (08-oct)", "Gráficos y soporte animal en código; LLM solo traduce", "Alto"],
    ["Tools = calidad de datos (08-oct)", "Parametrizadas (dataset, filters, group_by), errores tipados", "Alto"],
    ["ReAct acotado", "_sql_loop de 8 pasos, último paso forzado a texto", "Bien"],
    ["Límites determinísticos", "Pasos, timeout, filas, largo de input", "Medio"],
    ["Context engineering", "Prompt modular, historial compacto, SQL a 60 filas", "Medio"],
    ["Transparencia de límites (19-nov)", "prompt/limites.py: declara filtros no aplicados", "Alto"],
    ["Harness (20-ago, 01-oct)", "52 ADRs, CHANGELOG, hooks, agentes, tests", "Muy alto"],
], size=12.5, rh=0.56, colors={(i, 2): OK for i in range(1, 8)} | {(4, 2): MED, (5, 2): MED})
footer(s, k)

# 16 — IAA: gaps ==============================================================
s = slide(); k = next_n()
title_bar(s, "Contraste con IAA", "Lo que un evaluador de la materia vería")
table(s, 0.55, 1.85, [3.9, 6.3, 2.0], [
    ["Criterio (consigna / clase)", "Estado", "Nota"],
    ["Hipótesis vs. baseline, split dev/test", "Sin baseline (T-157 cancelado), sin split", "No cumple"],
    ["Juez calibrado contra humano", "0/148 revisiones; juez y agente misma familia", "Bajo"],
    ["Área RAG / retrieval evaluado", "ADR-011/012 aceptadas, sin código, knowledge/ vacío", "No cumple"],
    ["Economía: costo y latencia por tarea", "Solo estimaciones; 0 fragmentos con usage", "Bajo"],
    ["Prompt injection vía tools", "HANK-TECH-024 pendiente", "Bajo"],
    ["Inferencia local comparada", "Adaptador listo, sin corrida comparativa", "Bajo"],
    ["Git con trabajo distribuido", "9 commits, 1 autor; el fork entró por copia", "Bajo"],
], size=12.5, rh=0.56, colors={(1, 2): BAD, (3, 2): BAD} | {(i, 2): MED for i in (2, 4, 5, 6, 7)})
note(s, 6.45, "Ponderación de la consigna: problema 15% · diseño 25% · evaluación y costos 25% · ingeniería 10% · exposición 25%. "
     "Lo flojo cae en el 25% de evaluación.")
footer(s, k)

# 17 — Próximos pasos =========================================================
s = slide(DARK); k = next_n()
rect(s, 0, 0, SW, 0.28, fill=WHEAT)
text(s, 0.75, 0.75, 11.5, 0.5, "PRÓXIMOS PASOS (MAYOR RETORNO PARA LA NOTA)", size=14, color=SAGE, bold=True, space_after=0)
text(s, 0.72, 1.15, 12, 0.8, "Medir lo que existe antes de construir más", size=32, color=WHITE, bold=True, font=HEAD, space_after=0)
pasos = [
    ("1", "Medir el diseño actual", "golden set con API real en modo SQL + multi-turno; split dev/test fijo y baseline zero-shot (T-164, T-207)"),
    ("2", "Anclar el juez", "curar respuesta_esperada (T-165), 30 anotaciones humanas, kappa y un juez de otra familia"),
    ("3", "Costo y freno", "USD y latencia por consulta con MLflow, prompt caching del system prompt, tope por pregunta (T-171)"),
    ("4", "Traza por consulta", "@mlflow.trace en answer / _sql_loop / run_tool (opción B de ADR-048)"),
    ("5", "Guardrails y RAG", "chequeo determinístico de cifras, delimitar datos (T-024), arreglar guardas (T-217/218); RAG: hacerlo o supersederlo"),
]
for i, (num, t, d) in enumerate(pasos):
    y = 2.25 + i * 0.92
    rect(s, 0.75, y, 0.62, 0.62, fill=WHEAT, shape=MSO_SHAPE.OVAL)
    text(s, 0.75, y + 0.02, 0.62, 0.58, num, size=20, color=DARK, bold=True, align=PP_ALIGN.CENTER,
         anchor=MSO_ANCHOR.MIDDLE, space_after=0)
    text(s, 1.6, y - 0.02, 3.4, 0.7, t, size=17, color=WHEAT, bold=True, anchor=MSO_ANCHOR.MIDDLE, space_after=0)
    text(s, 5.0, y - 0.02, 7.8, 0.7, d, size=14, color=WHITE, anchor=MSO_ANCHOR.MIDDLE, space_after=0)
footer(s, k, dark=True)

prs.save(str(OUT))
print("guardado:", OUT, f"({len(prs.slides._sldIdLst)} slides)")
