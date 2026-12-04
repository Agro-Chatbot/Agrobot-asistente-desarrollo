const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa");
const { applyTheme } = require("/Users/mac/.claude/skills/synced/6abaaf56-ab64-496e-9b0d-80e62bb77632_cfc00dba-886d-4d0d-908c-f54f2085aeae/pptx/scripts/apply_theme.js");

const OUT = process.argv[2] || "deck.pptx";

const THEME = {
  name: "AgroBot Forrajero",
  headFontFace: "Calibri",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1D2B23", lt1: "FFFFFF", dk2: "1E4D38", lt2: "F6F7F2",
    accent1: "1E4D38", accent2: "E0A13A", accent3: "3E6B44", accent4: "5B8C5A",
    accent5: "9BA997", accent6: "C6892A", hlink: "1E4D38", folHlink: "3E6B44",
  },
};

// Tints not in the theme (template values)
const DARK = "173D2C", BORDER = "E0E5D8", MUTED = "5B6B5F", PALE = "EEF2E9", PALEGOLD = "FDF3E1", GOLDLINE = "F1D9AE", LIGHTTXT = "E0E5D8";

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "AgroBot-Hank: presentación final";
const C = pres.SchemeColor;
const GREEN = C.accent1, GOLD = C.accent2, MID = C.accent3, TEXT = C.text1;

pres.defineSlideMaster({
  title: "CONTENIDO",
  background: { color: C.background2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 1.2, y: 0.36, w: 11.5, h: 0.6, fontSize: 28, bold: true, color: GREEN, align: "left", valign: "middle", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "subtitle", type: "body", x: 1.2, y: 0.98, w: 11.5, h: 0.38, fontSize: 14, italic: true, color: MUTED, align: "left", valign: "top", margin: 0 }, text: "" } },
  ],
});
pres.defineSlideMaster({ title: "OSCURO", background: { color: DARK }, objects: [] });

async function icon(name, color = "FFFFFF") {
  const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(fa[name], { color: "#" + color, size: 256 }));
  const buf = await sharp(Buffer.from(svg)).resize(256, 256).png().toBuffer();
  return "image/png;base64," + buf.toString("base64");
}

async function iconCircle(slide, name, x, y, d, fill, objectName) {
  slide.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { type: "none" }, objectName: objectName + " círculo" });
  const pad = d * 0.27;
  slide.addImage({ data: await icon(name), x: x + pad, y: y + pad, w: d - 2 * pad, h: d - 2 * pad, objectName: objectName + " ícono", altText: objectName });
}

function card(slide, x, y, w, h, name, fill = "FFFFFF") {
  slide.addShape(pres.shapes.RECTANGLE, {
    x, y, w, h, fill: { color: fill }, line: { color: BORDER, width: 0.75 },
    shadow: { type: "outer", color: "1D2B23", opacity: 0.06, blur: 4, offset: 1, angle: 90 }, objectName: name,
  });
}

function header(slide, num, title, subtitle) {
  slide.addShape(pres.shapes.RECTANGLE, { x: 0.6, y: 0.42, w: 0.46, h: 0.46, fill: { color: GOLD }, line: { type: "none" }, objectName: "Número de sección" });
  slide.addText(String(num), { x: 0.6, y: 0.42, w: 0.46, h: 0.46, fontSize: 18, bold: true, color: C.background1, align: "center", valign: "middle", margin: 0, isTextBox: true, objectName: "Número" });
  slide.addText(title, { placeholder: "title" });
  if (subtitle) slide.addText(subtitle, { placeholder: "subtitle" });
}

// runs: array of [text, highlighted?]
function banner(slide, y, runs, h = 0.72, x = 0.6, w = 12.13) {
  slide.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: GREEN }, line: { type: "none" }, objectName: "Banda de mensaje" });
  slide.addText(runs.map(([t, hl]) => ({ text: t, options: { color: hl ? GOLD : C.background1, bold: true } })), {
    x: x + 0.3, y, w: w - 0.6, h, fontSize: 17, align: "center", valign: "middle", margin: 0, isTextBox: true, objectName: "Texto de banda",
  });
}

function bullets(items, opts = {}) {
  return items.map((it, i) => {
    const runs = Array.isArray(it) ? it : [[it, false]];
    return runs.map(([t, b], j) => ({
      text: t,
      options: {
        bold: !!b, color: b === "gold" ? C.accent6 : undefined,
        bullet: j === 0 ? (opts.numbered ? { type: "number" } : { indent: 14 }) : undefined,
        breakLine: j === runs.length - 1 && i < items.length - 1,
        paraSpaceAfter: opts.space ?? 6,
      },
    }));
  }).flat();
}

function stripes(slide, side) {
  // Vertical bands, as in the template cover and closing slides
  const bands = side === "right"
    ? [[9.55, 1.0, GREEN], [10.55, 0.55, MID], [11.1, 0.4, GREEN], [11.5, 0.6, C.accent4], [12.1, 0.35, MID]]
    : [[0, 0.35, C.accent4], [0.35, 0.55, MID], [0.9, 0.9, GREEN]];
  bands.forEach(([x, w, c], i) => slide.addShape(pres.shapes.RECTANGLE, { x, y: 0, w, h: 7.5, fill: { color: c }, line: { type: "none" }, objectName: "Franja " + (i + 1) }));
}

async function build() {
  // ---------- 1. Portada ----------
  pres.addSection({ title: "Apertura" });
  let s = pres.addSlide({ masterName: "OSCURO", sectionTitle: "Apertura" });
  stripes(s, "right");
  s.addText("IAA 2026   ·   GRUPO 8", { x: 0.8, y: 0.8, w: 6, h: 0.35, fontSize: 13, bold: true, color: GOLD, charSpacing: 2, margin: 0, isTextBox: true, objectName: "Encabezado" });
  s.addText("AgroBot-Hank", { x: 0.8, y: 1.55, w: 8.5, h: 1.1, fontSize: 60, bold: true, color: C.background1, fontFace: "Calibri", margin: 0, isTextBox: true, objectName: "Título" });
  s.addText("De los datos de pasturas a una decisión de manejo, en el lenguaje del productor", { x: 0.8, y: 2.75, w: 8.4, h: 0.9, fontSize: 20, color: LIGHTTXT, margin: 0, isTextBox: true, objectName: "Subtítulo" });
  const coverIcons = [["FaSeedling", "Datos reales"], ["FaRobot", "Agente acotado"], ["FaUsers", "Desarrollo multi-agente"], ["FaUserCheck", "Validación con agrónomo"]];
  for (let i = 0; i < coverIcons.length; i++) {
    const x = 0.8 + i * 1.85;
    await iconCircle(s, coverIcons[i][0], x + 0.32, 4.35, 0.85, MID, coverIcons[i][1]);
    s.addText(coverIcons[i][1], { x, y: 5.3, w: 1.5, h: 0.6, fontSize: 12, color: LIGHTTXT, align: "center", valign: "top", margin: 0, isTextBox: true, objectName: "Etiqueta " + (i + 1) });
  }
  s.addText("Presentación final · Trabajo Práctico Integrador de IA Agéntica · Maestría en Explotación de Datos (UBA)", { x: 0.8, y: 6.65, w: 8.5, h: 0.35, fontSize: 12, italic: true, color: C.accent5, margin: 0, isTextBox: true, objectName: "Pie" });
  s.addNotes("Presentamos AgroBot-Hank, el asistente que permite a un productor ganadero consultar sus datos de pasturas en lenguaje común. En diez minutos vamos a recorrer el problema, el diseño del agente, cómo lo construimos con un equipo de agentes de IA, cuánto cuesta, cómo lo evaluamos con un agrónomo y qué nos queda por hacer.");

  // ---------- 2. Problema, usuario y datos ----------
  pres.addSection({ title: "Problema y solución" });
  s = pres.addSlide({ masterName: "CONTENIDO", sectionTitle: "Problema y solución" });
  header(s, 1, "Problema, usuario y datos", "Los establecimientos tienen años de datos de pasturas, pero el dato no se convierte en decisiones.");
  const p2 = [
    ["FaSearch", "El problema", "Los grupos CREA miden el crecimiento del pasto por lote, recurso y campaña. Sin un analista de por medio, esos datos no se usan para decidir."],
    ["FaTractor", "El usuario", "Un productor o asesor rural no técnico. Sabe qué quiere decidir —cuántos animales cargar, qué lote descansar— pero no maneja planillas ni filtros."],
    ["FaComments", "Por qué un modelo de lenguaje", "Pregunta como le preguntaría a su asesor. El modelo traduce esa pregunta a un análisis concreto; los números los calcula el código."],
  ];
  for (let i = 0; i < 3; i++) {
    const x = 0.6 + i * 4.1;
    card(s, x, 1.65, 3.93, 2.45, "Tarjeta " + p2[i][1]);
    await iconCircle(s, p2[i][0], x + 0.3, 1.9, 0.62, i === 2 ? GOLD : GREEN, p2[i][1]);
    s.addText(p2[i][1], { x: x + 1.08, y: 1.9, w: 2.7, h: 0.62, fontSize: 16, bold: true, color: GREEN, valign: "middle", margin: 0, isTextBox: true });
    s.addText(p2[i][2], { x: x + 0.3, y: 2.68, w: 3.4, h: 1.3, fontSize: 13, color: TEXT, valign: "top", margin: 0, isTextBox: true });
  }
  const stats2 = [["176.121", "registros de crecimiento (kg MS/ha/día)"], ["19.968", "registros de lluvia por campo"], ["32 · 721", "campos · lotes, con 16 recursos forrajeros"], ["2019–2026", "ocho años de historia"]];
  stats2.forEach(([n, l], i) => {
    const x = 0.6 + i * 3.06;
    card(s, x, 4.3, 2.9, 1.55, "Dato " + (i + 1));
    s.addText(n, { x: x + 0.2, y: 4.42, w: 2.5, h: 0.75, fontSize: 32, bold: true, color: i === 0 ? GOLD : GREEN, valign: "middle", margin: 0, isTextBox: true });
    s.addText(l, { x: x + 0.2, y: 5.15, w: 2.55, h: 0.6, fontSize: 12, color: MUTED, valign: "top", margin: 0, isTextBox: true });
  });
  banner(s, 6.1, [["Datos reales de un grupo CREA (Tapalqué II).  ", false], ["La versión pública usa un dataset sintético con el mismo esquema.", true]]);
  s.addNotes("El problema no es la falta de datos: los grupos CREA ya miden el crecimiento del pasto por lote. El problema es que quien decide no es analista. Nuestro usuario sabe qué decisión tiene que tomar, pero no cómo cruzar los datos. Trabajamos con datos reales de Tapalqué II: 176 mil registros de crecimiento y casi 20 mil de lluvia, en 32 campos y 721 lotes, desde 2019.");

  // ---------- 3. La solución ----------
  s = pres.addSlide({ masterName: "CONTENIDO", sectionTitle: "Problema y solución" });
  header(s, 2, "La solución: un asistente que integra, calcula y explica", "La flexibilidad de una conversación sin ceder el control de los números.");
  const flow = [["FaQuestion", "Pregunta", "del productor"], ["FaBrain", "Interpretación", "la hace el modelo"], ["FaTools", "Herramientas", "gráficos y consultas"], ["FaCalculator", "Cálculo exacto", "lo hace el código"], ["FaChartBar", "Respuesta", "gráfico + texto"]];
  for (let i = 0; i < flow.length; i++) {
    const x = 0.6 + i * 2.48;
    card(s, x, 1.65, 2.1, 1.75, "Paso " + flow[i][1]);
    await iconCircle(s, flow[i][0], x + 0.72, 1.82, 0.66, i === 4 ? GOLD : GREEN, flow[i][1]);
    s.addText(flow[i][1], { x: x + 0.1, y: 2.55, w: 1.9, h: 0.35, fontSize: 15, bold: true, color: GREEN, align: "center", margin: 0, isTextBox: true });
    s.addText(flow[i][2], { x: x + 0.1, y: 2.9, w: 1.9, h: 0.3, fontSize: 12, color: MUTED, align: "center", margin: 0, isTextBox: true });
    if (i < flow.length - 1) s.addShape(pres.shapes.ISOSCELES_TRIANGLE, { x: x + 2.19, y: 2.38, w: 0.2, h: 0.28, rotate: 90, fill: { color: GOLD }, line: { type: "none" }, objectName: "Flecha " + (i + 1) });
  }
  const p3 = [
    ["FaCalculator", "La IA no inventa los números", "Elige entre herramientas predefinidas y validadas. Los cálculos y los gráficos salen de código controlado."],
    ["FaShieldAlt", "Autonomía acotada", "Para cruces que las herramientas no cubren, solo puede consultar en modo lectura, con límite de filas y de tiempo."],
    ["FaBalanceScale", "Honestidad explícita", "Si un dato no existe —temperatura, pronósticos, cantidad de animales— lo dice y no inventa un sustituto."],
  ];
  for (let i = 0; i < 3; i++) {
    const x = 0.6 + i * 4.1;
    card(s, x, 3.65, 3.93, 2.2, "Confiable " + (i + 1));
    await iconCircle(s, p3[i][0], x + 0.3, 3.88, 0.55, i === 1 ? GOLD : GREEN, p3[i][1]);
    s.addText(p3[i][1], { x: x + 1.0, y: 3.88, w: 2.8, h: 0.55, fontSize: 15, bold: true, color: GREEN, valign: "middle", margin: 0, isTextBox: true });
    s.addText(p3[i][2], { x: x + 0.3, y: 4.6, w: 3.4, h: 1.15, fontSize: 13, color: TEXT, valign: "top", margin: 0, isTextBox: true });
  }
  banner(s, 6.1, [["La IA entiende la pregunta.  ", false], ["El código calcula los números.", true]]);
  s.addNotes("El productor pregunta en lenguaje natural y recibe un gráfico con una explicación corta. La clave del diseño está en el reparto de tareas: el modelo interpreta la pregunta y elige la herramienta; el código hace las cuentas y dibuja. Así la IA no puede inventar cifras. Cuando las herramientas no alcanzan, puede consultar los datos, pero solo en modo lectura y con límites. Y si el dato no existe, lo dice.");

  // ---------- 4. Diseño agéntico ----------
  pres.addSection({ title: "Diseño" });
  s = pres.addSlide({ masterName: "CONTENIDO", sectionTitle: "Diseño" });
  header(s, 3, "Diseño agéntico: un solo agente, acotado", "El producto real es lo que queda fijo: el prompt, las herramientas y los límites del loop.");
  const cols4 = [
    ["FaBook", "System prompt: un manual de dominio", GREEN, [
      [["12 secciones", true], [" en 4 grupos:", false]],
      "Identidad y datos",
      "Traducción del lenguaje del productor",
      "Reglas de cálculo del negocio",
      "Calidad y honestidad",
      [["Sin RAG:", true], [" el conocimiento agronómico está en el prompt", false]],
    ]],
    ["FaTools", "7 tools: el modelo elige, el código calcula", GOLD, [
      [["5 gráficos", true], [" genéricos: barras, líneas, dispersión, histograma, torta", false]],
      [["soporte_animal:", true], [" la calculadora del negocio", false]],
      [["consultar_sql:", true], [" solo SELECT, 20.000 filas, 15 s", false]],
      [["Autocorrección:", true], [" el error vuelve con las opciones válidas", false]],
    ]],
    ["FaExchangeAlt", "Independiente del proveedor", GREEN, [
      [["Hoy corre con Gemini", true], [" a través del estándar de OpenAI", false]],
      "También Claude, Groq, OpenRouter o un modelo local",
      "Se cambia con una línea de configuración",
      [["Sin CLAUDE.md:", true], [" el producto no corre en Claude Code", false]],
    ]],
  ];
  for (let i = 0; i < 3; i++) {
    const x = 0.6 + i * 4.1;
    card(s, x, 1.65, 3.93, 4.2, "Columna " + (i + 1));
    await iconCircle(s, cols4[i][0], x + 0.3, 1.88, 0.6, cols4[i][2], cols4[i][1]);
    s.addText(cols4[i][1], { x: x + 1.05, y: 1.83, w: 2.75, h: 0.7, fontSize: 15, bold: true, color: GREEN, valign: "middle", margin: 0, isTextBox: true });
    s.addText(bullets(cols4[i][3], { space: 7 }), { x: x + 0.3, y: 2.7, w: 3.45, h: 3.05, fontSize: 13, color: TEXT, valign: "top", margin: 0, isTextBox: true });
  }
  banner(s, 6.1, [["Áreas de profundización:  ", false], ["Tools / function calling", true], ["  (principal)  ·  ", false], ["Orquestación", true], ["  (segunda)", false]]);
  s.addNotes("En ejecución, AgroBot es un solo agente. Tiene tres piezas. Un system prompt de 12 secciones que funciona como manual de dominio: traduce el lenguaje del productor, fija cómo se hacen las cuentas y obliga a ser honesto. No usamos RAG: el conocimiento está escrito como reglas. Siete herramientas: cinco gráficos, la calculadora de soporte animal y una consulta SQL de solo lectura. Y un adaptador que lo hace independiente del proveedor: hoy corre con Gemini. Nuestras áreas de profundización son tools y orquestación.");

  // ---------- 5. Punta a punta ----------
  s = pres.addSlide({ masterName: "CONTENIDO", sectionTitle: "Diseño" });
  header(s, 4, "Una pregunta de punta a punta", "El loop agéntico, aplicado a una pregunta real de un productor.");
  card(s, 0.6, 1.65, 5.55, 4.2, "Loop agéntico");
  s.addText("El loop (máximo 8 pasos)", { x: 0.9, y: 1.85, w: 5, h: 0.4, fontSize: 16, bold: true, color: GREEN, margin: 0, isTextBox: true });
  const steps = [
    "Valida la entrada y suma los últimos 5 turnos de la conversación",
    "El modelo decide: responder, consultar con SQL o graficar",
    "Si una herramienta falla, recibe el error y corrige",
    "En el último paso se lo obliga a responder sin inventar",
    "Explica en 2 a 4 frases los datos ya calculados",
  ];
  steps.forEach((t, i) => {
    const y = 2.4 + i * 0.66;
    s.addShape(pres.shapes.RECTANGLE, { x: 0.9, y, w: 0.4, h: 0.4, fill: { color: i === 3 ? GOLD : GREEN }, line: { type: "none" }, objectName: "Paso " + (i + 1) });
    s.addText(String(i + 1), { x: 0.9, y, w: 0.4, h: 0.4, fontSize: 14, bold: true, color: C.background1, align: "center", valign: "middle", margin: 0, isTextBox: true });
    s.addText(t, { x: 1.45, y: y - 0.06, w: 4.5, h: 0.52, fontSize: 13, color: TEXT, valign: "middle", margin: 0, isTextBox: true });
  });
  card(s, 6.4, 1.65, 6.33, 4.2, "Ejemplo");
  s.addShape(pres.shapes.RECTANGLE, { x: 6.65, y: 1.85, w: 5.83, h: 0.95, fill: { color: PALE }, line: { type: "none" }, objectName: "Pregunta del productor" });
  s.addText("“¿En cuál de los dos campos impactó más la falta de lluvias del último trimestre (La Cabrera o La Escondida)?”", { x: 6.85, y: 1.85, w: 5.45, h: 0.95, fontSize: 14, italic: true, color: GREEN, valign: "middle", margin: 0, isTextBox: true });
  s.addText(bullets([
    [["Resolvió “último trimestre”", true], [" contra la última fecha con datos: junio a agosto de 2026", false]],
    [["Consultó con SQL", true], [" la lluvia del trimestre y su promedio histórico", false]],
    [["Detectó que la premisa era falsa:", true], [" La Escondida 170 mm (histórico ~97) y La Cabrera 225 mm (histórico ~129)", false]],
  ], { space: 8 }), { x: 6.65, y: 2.98, w: 5.85, h: 1.95, fontSize: 13, color: TEXT, valign: "top", margin: 0, isTextBox: true });
  s.addShape(pres.shapes.RECTANGLE, { x: 6.65, y: 5.05, w: 5.83, h: 0.55, fill: { color: PALEGOLD }, line: { color: GOLDLINE, width: 0.75 }, objectName: "Resultado" });
  s.addText([{ text: "8 llamadas · 19 s · ", options: { color: TEXT } }, { text: "coincide con la referencia y lo validó el agrónomo", options: { bold: true, color: C.accent6 } }], { x: 6.8, y: 5.05, w: 5.6, h: 0.55, fontSize: 13, valign: "middle", margin: 0, isTextBox: true });
  banner(s, 6.1, [["No contesta al pie de la letra:  ", false], ["corrige la premisa con datos.", true]]);
  s.addNotes("Así funciona el loop. Valida la pregunta y suma el contexto de la conversación. Después el modelo decide en cada paso si responder, consultar o graficar; si una herramienta falla, corrige; y el último paso lo obliga a responder con lo que tiene. Un ejemplo real: un productor pregunta en qué campo impactó más la falta de lluvias. El agente calcula la lluvia del trimestre y la compara con el histórico, y responde que no hubo falta de lluvias: llovió casi el doble de lo normal. Es lo que lo diferencia de un buscador.");

  // ---------- 6. Cómo se desarrolló ----------
  pres.addSection({ title: "Desarrollo" });
  s = pres.addSlide({ masterName: "CONTENIDO", sectionTitle: "Desarrollo" });
  header(s, 5, "Cómo se desarrolló: un equipo de agentes", "Un solo agente en el producto; un equipo de agentes de IA para construirlo con Claude Code.");
  const roles = [
    ["FaSitemap", "Planner", "Convierte un objetivo en tickets con criterios y dependencias"],
    ["FaRoute", "Coordinator", "Toma un ticket y dirige la implementación"],
    ["FaSyncAlt", "Coder ↔ Reviewer", "Uno implementa, otro revisa: hasta 3 vueltas"],
    ["FaLayerGroup", "Ejecución por olas", "Varios tickets en paralelo, respetando dependencias"],
    ["FaGavel", "Jurado y Auditor", "Evalúan si las respuestas son correctas y qué falta"],
    ["FaEye", "Analista · Arquitecto · Sanity", "Datos, estructura y salud del proyecto"],
  ];
  for (let i = 0; i < 6; i++) {
    const x = 0.6 + (i % 2) * 4.12, y = 1.65 + Math.floor(i / 2) * 1.43;
    card(s, x, y, 3.97, 1.28, "Rol " + roles[i][1]);
    await iconCircle(s, roles[i][0], x + 0.22, y + 0.3, 0.62, i === 4 ? GOLD : GREEN, roles[i][1]);
    s.addText(roles[i][1], { x: x + 1.0, y: y + 0.14, w: 2.85, h: 0.4, fontSize: 15, bold: true, color: GREEN, valign: "middle", margin: 0, isTextBox: true });
    s.addText(roles[i][2], { x: x + 1.0, y: y + 0.54, w: 2.85, h: 0.62, fontSize: 12, color: TEXT, valign: "top", margin: 0, isTextBox: true });
  }
  const st6 = [["52", "decisiones de arquitectura documentadas con sus alternativas"], ["218", "tickets, 67% terminados"], ["25 → 445", "tests automáticos"]];
  st6.forEach(([n, l], i) => {
    const y = 1.65 + i * 1.43;
    card(s, 8.9, y, 3.83, 1.28, "Indicador " + (i + 1));
    s.addText(n, { x: 9.1, y: y + 0.1, w: 3.5, h: 0.62, fontSize: 30, bold: true, color: i === 0 ? GOLD : GREEN, valign: "middle", margin: 0, isTextBox: true });
    s.addText(l, { x: 9.1, y: y + 0.72, w: 3.5, h: 0.48, fontSize: 12, color: MUTED, valign: "top", margin: 0, isTextBox: true });
  });
  banner(s, 6.1, [["Memoria del desarrollo:  ", false], ["CHANGELOG", true], [" (qué cambió) · ", false], ["decisiones", true], [" (por qué) · ", false], ["tickets", true], [" (qué falta) · ", false], ["sesiones", true], [" (qué pasó) · ", false], ["MEMORY.md", true], [" (lo que perdura)", false]], 0.72);
  s.addNotes("El producto es un solo agente, pero lo construyó un equipo de agentes con Claude Code. Un planner divide cada objetivo en tickets; un coordinador los ejecuta con un ciclo de programador y revisor; varios tickets corren en paralelo por olas; y un jurado y un auditor evalúan las respuestas del bot. Todo quedó registrado: 52 decisiones con sus alternativas, 218 tickets y 445 tests. Como los agentes no recuerdan entre conversaciones, la memoria vive en archivos: el changelog dice qué cambió, las decisiones por qué, los tickets qué falta, la bitácora qué pasó en cada sesión y una memoria de largo plazo lo que perdura.");

  // ---------- 7. Evolución y costo ----------
  s = pres.addSlide({ masterName: "CONTENIDO", sectionTitle: "Desarrollo" });
  header(s, 6, "Evolución y costo de desarrollo", "De agosto a noviembre, con unos USD 300 de cómputo: validar costó más que construir.");
  const tl = [["Ago", "MVP con tools predefinidas"], ["Sep", "Dominio, jurado y golden set"], ["Sep", "Prompt por secciones; puede abstenerse"], ["Oct", "Dataset real: 176k registros"], ["Nov", "Lluvias como 2º dataset"], ["Nov", "SQL, multi-turno, multi-proveedor"]];
  s.addShape(pres.shapes.LINE, { x: 0.95, y: 1.95, w: 11.4, h: 0, line: { color: C.accent5, width: 1.5 }, objectName: "Línea de tiempo" });
  tl.forEach(([m, t], i) => {
    const x = 0.6 + i * 2.05;
    s.addShape(pres.shapes.OVAL, { x: x + 0.22, y: 1.8, w: 0.3, h: 0.3, fill: { color: i === 5 ? GOLD : GREEN }, line: { color: C.background2, width: 2 }, objectName: "Hito " + (i + 1) });
    s.addText(m, { x, y: 1.4, w: 1.2, h: 0.32, fontSize: 13, bold: true, color: i === 5 ? C.accent6 : GREEN, margin: 0, isTextBox: true });
    s.addText(t, { x, y: 2.2, w: 1.9, h: 0.65, fontSize: 12, color: TEXT, valign: "top", margin: 0, isTextBox: true });
  });
  card(s, 0.6, 3.05, 6.6, 2.85, "Gráfico de costo por fase");
  s.addChart(pres.charts.BAR, [{ name: "% del costo", labels: ["Evaluación y auditoría", "Producto (UI, datos, dominio, agente)", "Infraestructura agéntica", "Otros (docs, deploy, tests)"], values: [40.7, 29.2, 15.1, 15.0] }], {
    x: 0.75, y: 3.12, w: 6.3, h: 2.72, barDir: "bar", chartColors: ["1E4D38"],
    showTitle: true, title: "Costo de desarrollo por fase (%)", titleFontSize: 13, titleColor: "1E4D38", titleFontFace: "+mn-lt",
    showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 12, dataLabelColor: "1D2B23", dataLabelFontFace: "+mn-lt", dataLabelFormatCode: "0\"%\"",
    catAxisLabelFontSize: 12, catAxisLabelColor: "1D2B23", catAxisLabelFontFace: "+mn-lt", catAxisOrientation: "maxMin",
    valAxisHidden: true, valAxisMaxVal: 50, valGridLine: { style: "none" }, catGridLine: { style: "none" }, showLegend: false, barGapWidthPct: 60,
    objectName: "Costo por fase",
  });
  const st7 = [["USD 253", "ejecución de tickets (155 corridas)"], ["~USD 297", "piso total con conversaciones"], ["USD 1,40", "costo mediano por ticket"], ["1,55 → 0,73", "USD por ticket en la 2ª iteración"]];
  st7.forEach(([n, l], i) => {
    const x = 7.45 + (i % 2) * 2.68, y = 3.05 + Math.floor(i / 2) * 1.47;
    card(s, x, y, 2.6, 1.38, "Costo " + (i + 1));
    s.addText(n, { x: x + 0.18, y: y + 0.12, w: 2.3, h: 0.62, fontSize: 24, bold: true, color: i === 3 ? GOLD : GREEN, valign: "middle", margin: 0, isTextBox: true });
    s.addText(l, { x: x + 0.18, y: y + 0.76, w: 2.3, h: 0.55, fontSize: 12, color: MUTED, valign: "top", margin: 0, isTextBox: true });
  });
  banner(s, 6.15, [["El giro central: de ", false], ["prohibir el código generado por la IA", true], [" a ", false], ["abrir solo SQL de lectura", true]], 0.68);
  s.addNotes("El MVP salió a fines de agosto. Septiembre fue el mes intensivo: reglas de dominio, jurado, golden set y el prompt por secciones. En octubre pasamos a los datos reales y en noviembre sumamos lluvias, SQL, multi-turno y multi-proveedor. El giro central fue abrir autonomía solo donde hacía falta: primero prohibimos que la IA generara código, después habilitamos SQL de solo lectura para cruzar lluvia con crecimiento. Costó unos 300 dólares de cómputo, y el 41% fue evaluación: validar el bot costó más que construirlo. En la segunda iteración el costo por ticket bajó a la mitad.");

  // ---------- 8. Observabilidad y economía ----------
  pres.addSection({ title: "Resultados" });
  s = pres.addSlide({ masterName: "CONTENIDO", sectionTitle: "Resultados" });
  header(s, 7, "Observabilidad y economía", "Cuánto tarda y cuánto cuesta cada pregunta (46 preguntas medidas con Gemini).");
  const st8 = [["FaStopwatch", "5 s", "tiempo mediano de respuesta (máx. 65 s)"], ["FaSyncAlt", "3", "llamadas al modelo por pregunta (máx. 10)"], ["FaDatabase", "27k", "tokens de entrada por pregunta"], ["FaCoins", "USD 0,05", "por pregunta con Claude Sonnet, contra 0,003 estimado"]];
  for (let i = 0; i < 4; i++) {
    const x = 0.6 + i * 3.06;
    card(s, x, 1.65, 2.9, 1.95, "Métrica " + (i + 1));
    await iconCircle(s, st8[i][0], x + 0.22, 1.85, 0.52, i === 3 ? GOLD : GREEN, st8[i][1]);
    s.addText(st8[i][1], { x: x + 0.85, y: 1.8, w: 1.95, h: 0.62, fontSize: 30, bold: true, color: i === 3 ? GOLD : GREEN, valign: "middle", margin: 0, isTextBox: true });
    s.addText(st8[i][2], { x: x + 0.22, y: 2.55, w: 2.5, h: 0.9, fontSize: 12, color: MUTED, valign: "top", margin: 0, isTextBox: true });
  }
  const c8 = [
    ["FaEye", "Qué se observa", GREEN, ["MLflow registra latencia, tokens y costo de cada llamada", "Funciona con Claude y con Gemini", [["Límite:", true], [" no se ve el árbol completo de una pregunta", false]]]],
    ["FaExclamationTriangle", "Por qué cuesta más de lo previsto", GOLD, ["Cada pregunta hace varias llamadas", "En cada una se reenvía el prompt (~14k tokens)", [["Si no entiende, gasta más:", true], [" 41k tokens contra 27k", false]]]],
    ["FaPiggyBank", "Dónde está el ahorro", GREEN, [[["Caché del prompt:", true], [" hoy no se cachea", false]], [["FAQ cacheadas:", true], [" hoy se recalculan", false]], "Tope de gasto por consulta y por usuario"]],
  ];
  for (let i = 0; i < 3; i++) {
    const x = 0.6 + i * 4.1;
    card(s, x, 3.82, 3.93, 2.08, "Bloque " + (i + 1));
    await iconCircle(s, c8[i][0], x + 0.25, 3.97, 0.48, c8[i][2], c8[i][1]);
    s.addText(c8[i][1], { x: x + 0.88, y: 3.97, w: 2.95, h: 0.48, fontSize: 15, bold: true, color: GREEN, valign: "middle", margin: 0, isTextBox: true });
    s.addText(bullets(c8[i][3], { space: 4 }), { x: x + 0.25, y: 4.57, w: 3.5, h: 1.25, fontSize: 12, color: TEXT, valign: "top", margin: 0, isTextBox: true });
  }
  banner(s, 6.15, [["Con Gemini en plan gratuito el costo es casi nulo,  ", false], ["a cambio de límites de uso y algo de latencia.", true]], 0.68);
  s.addNotes("Medimos 46 preguntas con Gemini. La mediana es de 5 segundos, 3 llamadas al modelo y 27 mil tokens de entrada. Con Claude Sonnet eso equivale a unos 5 centavos de dólar por pregunta, quince veces lo que estimamos al principio: cada pregunta hace varias llamadas y en cada una se reenvía el prompt completo. Un dato interesante: cuando el bot no entiende, gasta más. MLflow nos da latencia, tokens y costo por llamada, pero todavía no el árbol completo de cada pregunta. El ahorro está en cachear el prompt y las preguntas frecuentes, y en poner un tope de gasto.");

  // ---------- 9. Evaluación ----------
  s = pres.addSlide({ masterName: "CONTENIDO", sectionTitle: "Resultados" });
  header(s, 8, "Evaluación: la validación con un agrónomo", "46 preguntas: 40 reales de productores y 6 trampa, con una referencia independiente.");
  card(s, 0.6, 1.65, 3.6, 4.25, "Protocolo");
  s.addText("Protocolo", { x: 0.85, y: 1.82, w: 3.1, h: 0.4, fontSize: 16, bold: true, color: GREEN, margin: 0, isTextBox: true });
  const proto = [["FaRobot", "AgroBot con Gemini", "responde y registra tiempo y tokens"], ["FaCalculator", "Claude", "calcula una referencia y da un veredicto"], ["FaUserCheck", "Un agrónomo", "revisa el veredicto con criterio del rubro"]];
  for (let i = 0; i < 3; i++) {
    const y = 2.4 + i * 1.12;
    await iconCircle(s, proto[i][0], 0.85, y, 0.55, i === 2 ? GOLD : GREEN, proto[i][1]);
    s.addText(proto[i][1], { x: 1.55, y: y - 0.05, w: 2.55, h: 0.35, fontSize: 14, bold: true, color: GREEN, margin: 0, isTextBox: true });
    s.addText(proto[i][2], { x: 1.55, y: y + 0.3, w: 2.55, h: 0.55, fontSize: 12, color: TEXT, valign: "top", margin: 0, isTextBox: true });
  }
  card(s, 4.4, 1.65, 4.45, 4.25, "Resultados");
  s.addText([{ text: "74%", options: { fontSize: 44, bold: true, color: GOLD } }, { text: "  coincide con la referencia", options: { fontSize: 14, color: MUTED } }], { x: 4.65, y: 1.75, w: 4.0, h: 0.85, valign: "middle", margin: 0, isTextBox: true });
  s.addChart(pres.charts.BAR, [{ name: "Preguntas", labels: ["Coincide", "Parcial", "Difiere"], values: [34, 8, 4] }], {
    x: 4.55, y: 2.65, w: 4.15, h: 3.15, barDir: "col", chartColors: ["1E4D38"],
    showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 13, dataLabelColor: "1D2B23", dataLabelFontFace: "+mn-lt",
    catAxisLabelFontSize: 13, catAxisLabelColor: "1D2B23", catAxisLabelFontFace: "+mn-lt",
    valAxisHidden: true, valAxisMaxVal: 40, valGridLine: { style: "none" }, catGridLine: { style: "none" }, showLegend: false, barGapWidthPct: 70,
    showTitle: true, title: "Veredictos sobre 46 preguntas", titleFontSize: 12, titleColor: "5B6B5F", titleFontFace: "+mn-lt",
    objectName: "Veredictos",
  });
  card(s, 9.05, 1.65, 3.68, 4.25, "Hallazgo");
  await iconCircle(s, "FaLightbulb", 9.3, 1.85, 0.55, GOLD, "Hallazgo");
  s.addText("El hallazgo más valioso", { x: 9.95, y: 1.85, w: 2.7, h: 0.55, fontSize: 15, bold: true, color: GREEN, valign: "middle", margin: 0, isTextBox: true });
  s.addText(bullets([
    [["El juez de IA sobreestima:", true], [" en 5 de los 34 aprobados el agrónomo encontró problemas de criterio agronómico (~15%)", false]],
    [["Golden set:", true], [" 84 preguntas fijas sin respuesta validada; el agrónomo aporta esa referencia", false]],
    [["Sin baseline todavía:", true], [" falta medir el mismo modelo sin tools", false]],
  ], { space: 8 }), { x: 9.3, y: 2.6, w: 3.25, h: 3.2, fontSize: 12, color: TEXT, valign: "top", margin: 0, isTextBox: true });
  banner(s, 6.15, [["Qué hace bien:  ", false], ["corrige premisas falsas, no inventa datos y acierta los cálculos directos.", true]], 0.68);
  s.addNotes("La evaluación más sólida la hicimos con un agrónomo. Sobre 46 preguntas, AgroBot con Gemini respondió, Claude calculó una referencia independiente y el agrónomo revisó cada veredicto. El bot coincide en el 74% de los casos, es parcial en el 17% y difiere en el 9%. Lo más valioso: el agrónomo encontró problemas en 5 respuestas que el juez de IA había aprobado. Un juez de IA sin calibrar sobreestima la calidad. Lo que todavía falta es un baseline: el mismo modelo sin herramientas.");

  // ---------- 10. Dónde falla ----------
  s = pres.addSlide({ masterName: "CONTENIDO", sectionTitle: "Resultados" });
  header(s, 9, "Dónde falla y qué no hace", "Los errores no son de cálculo: son de interpretar el criterio del productor.");
  const pats = [
    ["FaCalendarAlt", "“Hoy” leído como promedio", "Pregunta por la situación actual y responde con 30 días o el histórico"],
    ["FaComment", "Expresiones del productor", "“Mantuvo mejor” es la que menos cayó, no la de mayor tasa"],
    ["FaLeaf", "Mezclas que un agrónomo no haría", "Junta verdeos de invierno y de verano; compara años mezclando recursos"],
    ["FaCalculator", "Procedimiento", "Usa una sola medición, pondera mal la superficie o no pide confirmación"],
  ];
  for (let i = 0; i < 4; i++) {
    const x = 0.6 + (i % 2) * 3.98, y = 1.65 + Math.floor(i / 2) * 2.17;
    card(s, x, y, 3.83, 2.02, "Patrón " + (i + 1));
    await iconCircle(s, pats[i][0], x + 0.25, y + 0.22, 0.55, i % 3 === 0 ? GOLD : GREEN, pats[i][1]);
    s.addText(pats[i][1], { x: x + 0.95, y: y + 0.17, w: 2.75, h: 0.65, fontSize: 14, bold: true, color: GREEN, valign: "middle", margin: 0, isTextBox: true });
    s.addText(pats[i][2], { x: x + 0.25, y: y + 0.95, w: 3.35, h: 0.95, fontSize: 13, color: TEXT, valign: "top", margin: 0, isTextBox: true });
  }
  card(s, 8.6, 1.65, 4.13, 4.19, "Límites");
  await iconCircle(s, "FaBan", 8.85, 1.85, 0.55, GREEN, "Límites");
  s.addText("Límites conocidos", { x: 9.55, y: 1.85, w: 3.0, h: 0.55, fontSize: 15, bold: true, color: GREEN, valign: "middle", margin: 0, isTextBox: true });
  s.addText(bullets([
    "Sin temperatura, pronósticos ni finanzas",
    "El soporte animal es una capacidad máxima, no una recomendación",
    "La memoria dura solo la sesión",
    "Sin autenticación, límite de uso ni tope de gasto",
    "Nada verifica que las cifras del texto coincidan con las calculadas",
  ], { space: 8 }), { x: 8.85, y: 2.6, w: 3.7, h: 3.1, fontSize: 13, color: TEXT, valign: "top", margin: 0, isTextBox: true });
  banner(s, 6.1, [["Las correcciones del agrónomo se pueden convertir ", false], ["directamente en reglas del prompt.", true]]);
  s.addNotes("¿Dónde falla? Casi nunca en las cuentas: falla en interpretar el criterio del productor. Cuando pregunta por hoy, a veces responde con un promedio. Expresiones como mantuvo mejor la producción las lee al pie de la letra. Mezcla verdeos de invierno y de verano, algo que un agrónomo no haría. Y hay límites conocidos: no hay temperatura ni pronósticos, la memoria es solo de la sesión y todavía no tiene controles de acceso ni de gasto. La buena noticia es que cada corrección del agrónomo se puede convertir en una regla del prompt.");

  // ---------- 11. Lecciones y próximos pasos ----------
  pres.addSection({ title: "Cierre" });
  s = pres.addSlide({ masterName: "CONTENIDO", sectionTitle: "Cierre" });
  header(s, 10, "Lecciones y próximos pasos", "Medir lo que existe antes de construir más.");
  card(s, 0.6, 1.65, 5.97, 4.19, "Lecciones");
  await iconCircle(s, "FaLightbulb", 0.85, 1.85, 0.55, GREEN, "Lecciones");
  s.addText("Lo que aprendimos", { x: 1.55, y: 1.85, w: 4.8, h: 0.55, fontSize: 16, bold: true, color: GREEN, valign: "middle", margin: 0, isTextBox: true });
  s.addText(bullets([
    [["Lo determinístico primero:", true], [" cuentas en código, IA en la interpretación", false]],
    [["Cada regla nace de un error observado", true], [" y se corrige pieza por pieza", false]],
    [["Medir cuesta más que construir", true], [" (41% del costo)", false]],
    [["Un juez de IA no reemplaza al experto", true]],
    [["Tickets chicos y refinados", true], [" bajan el costo a la mitad", false]],
    [["Independencia del proveedor:", true], [" seguimos evaluando sin crédito de API", false]],
  ], { space: 7 }), { x: 0.85, y: 2.6, w: 5.5, h: 3.1, fontSize: 13, color: TEXT, valign: "top", margin: 0, isTextBox: true });
  card(s, 6.76, 1.65, 5.97, 4.19, "Próximos pasos");
  await iconCircle(s, "FaFlagCheckered", 7.01, 1.85, 0.55, GOLD, "Próximos pasos");
  s.addText("Próximos pasos", { x: 7.71, y: 1.85, w: 4.8, h: 0.55, fontSize: 16, bold: true, color: GREEN, valign: "middle", margin: 0, isTextBox: true });
  s.addText(bullets([
    "Llevar las sugerencias del agrónomo al prompt y volver a medir",
    "Baseline: el mismo modelo sin tools",
    "Curar el golden set con las respuestas validadas",
    "Caché del prompt, FAQ cacheadas y tope de gasto",
    "Traza completa por pregunta en MLflow",
    "Verificación automática de cifras",
  ], { numbered: true, space: 7 }), { x: 7.01, y: 2.6, w: 5.5, h: 3.1, fontSize: 13, color: TEXT, valign: "top", margin: 0, isTextBox: true });
  banner(s, 6.1, [["Lo que sigue no es construir más:  ", false], ["incorporar el criterio del agrónomo y medir contra un baseline.", true]]);
  s.addNotes("Nos llevamos seis lecciones. Lo determinístico primero. Cada regla del prompt nace de un error observado. Medir cuesta más que construir. Un juez de IA no reemplaza al experto. Los tickets chicos abaratan. Y la independencia del proveedor nos permitió seguir evaluando cuando se agotó el crédito. Lo que sigue no es agregar funcionalidades: es incorporar el criterio del agrónomo, medir contra un baseline sin herramientas y bajar el costo por consulta.");

  // ---------- 12. Preguntas ----------
  s = pres.addSlide({ masterName: "OSCURO", sectionTitle: "Cierre" });
  stripes(s, "left");
  s.addText("AgroBot-Hank  ·  Grupo 8", { x: 2.2, y: 1.1, w: 10.5, h: 0.4, fontSize: 14, bold: true, color: GOLD, align: "center", margin: 0, isTextBox: true, objectName: "Encabezado" });
  s.addText("¿Preguntas?", { x: 2.2, y: 1.75, w: 10.5, h: 1.3, fontSize: 60, bold: true, color: C.background1, align: "center", valign: "middle", margin: 0, isTextBox: true, objectName: "Título" });
  const pills = [["FaDatabase", "Datos valiosos y dispersos"], ["FaRobot", "Un agente acotado"], ["FaCheck", "Una decisión de manejo"]];
  for (let i = 0; i < 3; i++) {
    const x = 2.75 + i * 3.4, last = i === 2;
    s.addShape(pres.shapes.RECTANGLE, { x, y: 3.6, w: 2.95, h: 0.85, fill: { color: last ? GOLD : GREEN }, line: { type: "none" }, objectName: "Etapa " + (i + 1) });
    await iconCircle(s, pills[i][0], x + 0.18, 3.75, 0.55, last ? DARK : MID, pills[i][1]);
    s.addText(pills[i][1], { x: x + 0.85, y: 3.6, w: 2.0, h: 0.85, fontSize: 13, bold: true, color: last ? DARK : C.background1, valign: "middle", margin: 0, isTextBox: true });
    if (i < 2) s.addShape(pres.shapes.ISOSCELES_TRIANGLE, { x: x + 3.05, y: 3.89, w: 0.2, h: 0.26, rotate: 90, fill: { color: GOLD }, line: { type: "none" }, objectName: "Flecha " + (i + 1) });
  }
  s.addText([
    { text: "74% de coincidencia con la referencia", options: { bold: true, color: GOLD } },
    { text: "  ·  números siempre calculados por código  ·  validado con un agrónomo", options: { color: LIGHTTXT } },
  ], { x: 2.2, y: 5.05, w: 10.5, h: 0.5, fontSize: 15, align: "center", valign: "middle", margin: 0, isTextBox: true, objectName: "Resumen" });
  s.addText("Gracias", { x: 2.2, y: 6.4, w: 10.5, h: 0.4, fontSize: 14, italic: true, color: C.accent5, align: "center", margin: 0, isTextBox: true, objectName: "Gracias" });
  s.addNotes("Para cerrar: partimos de datos valiosos pero dispersos, construimos un agente acotado que los convierte en una decisión de manejo, y lo validamos con un agrónomo. Gracias. Quedamos abiertos a preguntas.");

  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("written", OUT);
}

build().catch((e) => { console.error(e); process.exit(1); });
