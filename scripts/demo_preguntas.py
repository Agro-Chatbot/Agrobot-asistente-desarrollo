#!/usr/bin/env python3
"""Demo del loop agéntico: recorre las preguntas respondibles hoy, ejecuta el agente real
(tool use contra la API de Claude) y genera un Markdown donde, en lugar del gráfico,
aparecen las llamadas (tool calls) que hace el agente y su respuesta en texto.

Uso:
    .venv/bin/python scripts/demo_preguntas.py            # todas las preguntas
    .venv/bin/python scripts/demo_preguntas.py --limit 3  # primeras 3 (prueba barata)

Requiere ANTHROPIC_API_KEY en .env. No renderiza imágenes.
"""

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import preguntas_io  # noqa: E402
from chatbot import config  # noqa: E402
from chatbot.agent import answer_trace  # noqa: E402
from chatbot.data import load_datasets  # noqa: E402

# Preguntas respondibles HOY con las tools existentes. La numeración sigue a
# docs/preguntas_ejemplo.md; las de soporte animal usan la tool `soporte_animal` (HANK-TECH-052).
QUESTIONS = [
    ("A. Tasas de crecimiento",
     "1. ¿Cuál es la tasa de crecimiento promedio (Kg MS/ha/día) por tipo de recurso forrajero?"),
    ("A. Tasas de crecimiento",
     "2. ¿Qué lotes tienen las mayores tasas de crecimiento promedio?"),
    ("A. Tasas de crecimiento",
     "3. ¿Cómo evolucionó la tasa de crecimiento promedio a lo largo del tiempo?"),
    ("A. Tasas de crecimiento",
     "4. ¿Cómo se distribuyen las tasas de crecimiento en todo el establecimiento?"),
    ("A. Tasas de crecimiento",
     "5. ¿Qué campo tiene el mejor rendimiento forrajero promedio?"),
    ("B. Comparación entre campañas",
     "6. ¿Cómo se comparan las tasas de crecimiento promedio entre campañas (2019–2026)?"),
    ("B. Comparación entre campañas",
     "7. ¿Qué campaña tuvo la mayor producción de materia seca acumulada?"),
    ("B. Comparación entre campañas",
     "8. ¿El campo natural rindió mejor en la campaña 2023 que en la 2024?"),
    ("B. Comparación entre campañas",
     "9. Comparar el rendimiento de las pasturas consociadas entre campañas."),
    ("C. Impacto de sequía",
     "11. ¿Cómo impactó la sequía de 2022/2023 en el crecimiento del campo natural?"),
    ("D. Soporte animal",
     "15. ¿Cuántos animales soporta el conjunto de lotes de campo natural en la campaña 2023?"),
    ("E. Demanda animal y raciones",
     "17. ¿Cuánta materia seca produce por día el campo natural para alimentar al rodeo?"),
    ("F. Estacionalidad y composición",
     "19. ¿Cómo varía la tasa de crecimiento según la estación del año?"),
    ("F. Estacionalidad y composición",
     "20. ¿Qué proporción de la superficie total corresponde a cada tipo de recurso?"),
]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=None,
                        help="Procesar solo las primeras N preguntas (prueba barata).")
    parser.add_argument("--output", type=Path,
                        default=PROJECT_ROOT / "docs" / "preguntas" / "00-preguntas_respondidas.md")
    args = parser.parse_args()

    questions = QUESTIONS[: args.limit] if args.limit else QUESTIONS

    print(f"Cargando dataset desde {config.CSV_PATH} ...", file=sys.stderr)
    df, schema = load_datasets()
    print(f"Dataset: {len(df['tasas'])} filas. Modelo: {config.LLM_MODEL}", file=sys.stderr)

    sections: dict[str, list[str]] = {}
    order: list[str] = []
    for i, (categoria, question) in enumerate(questions, 1):
        print(f"[{i}/{len(questions)}] {question}", file=sys.stderr)
        try:
            res = answer_trace(question, df, schema)
        except Exception as e:  # noqa: BLE001 — una pregunta no debe abortar el batch
            print(f"    ERROR: {e}", file=sys.stderr)
            res = {"query": question, "calls": [], "summary": None,
                   "explanation": f"Error de ejecución: {e}", "status": "failed"}
        else:
            names = ", ".join(c["name"] for c in res["calls"]) or "sin tool"
            print(f"    status={res['status']} calls=[{names}]", file=sys.stderr)

        if categoria not in sections:
            sections[categoria] = []
            order.append(categoria)
        sections[categoria].append(preguntas_io.render_result(categoria, res))

    header = [
        "# Preguntas respondidas — Dataset Tapalque II",
        "",
        "Este documento es **autogenerado** por `scripts/demo_preguntas.py`. Recorre las "
        "preguntas respondibles hoy y ejecuta el **loop agéntico real** (tool use contra la "
        "API de Claude). En lugar del gráfico se muestran las **llamadas (tool calls) que "
        "hace el agente** —el `name` de la tool y sus parámetros— y el texto de respuesta.",
        "",
        f"- Modelo: `{config.LLM_MODEL}`",
        f"- Dataset: `{config.CSV_PATH.name}` ({len(df['tasas'])} filas)"
        + (
            f" y `{config.PRECIP_CSV_PATH.name}` ({len(df['precipitaciones'])} filas)"
            if "precipitaciones" in df
            else ""
        ),
        "- Regenerar: `.venv/bin/python scripts/demo_preguntas.py`",
        "",
        "> Nota: las tool calls y el texto pueden variar entre corridas (el agente decide en "
        "tiempo real). Quedan fuera las preguntas que aún requieren capacidades no "
        "implementadas (detección de anomalías de sequía, demanda inversa de superficie).",
        "",
        "---",
        "",
    ]

    body: list[str] = []
    for categoria in order:
        body.append(f"## {categoria}")
        body.append("")
        body.extend(sections[categoria])

    args.output.write_text("\n".join(header + body), encoding="utf-8")
    print(f"\nEscrito: {args.output}", file=sys.stderr)


if __name__ == "__main__":
    main()
