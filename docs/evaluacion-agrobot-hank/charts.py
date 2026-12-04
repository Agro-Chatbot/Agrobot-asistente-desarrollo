"""Gráficos de la evaluación integral de AgroBot-Hank (S-238).

Lee costos_por_ticket.csv (consolidado de history/*.json, campo total_cost_usd + modelUsage)
y escribe PNGs en assets/. Correr con el .venv del proyecto.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).resolve().parent
OUT = HERE / "assets"
OUT.mkdir(exist_ok=True)

DARK, GREEN, MID, SAGE = "#1B4332", "#2D6A4F", "#40916C", "#95D5B2"
WHEAT, CREAM, INK, TERRA, GREY = "#D4A373", "#F7F4EC", "#1B2D26", "#BC4B2F", "#6B7570"

plt.rcParams.update({
    "font.family": "Arial", "font.size": 13, "axes.edgecolor": GREY,
    "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
    "axes.spines.top": False, "axes.spines.right": False,
    "figure.facecolor": CREAM, "axes.facecolor": CREAM, "savefig.facecolor": CREAM,
})

df = pd.read_csv(HERE / "costos_por_ticket.csv")
costed = df[df.usd > 0]


def save(fig, name):
    fig.tight_layout()
    fig.savefig(OUT / name, dpi=200)
    plt.close(fig)


# 1 — costo por fase
fase = costed.groupby("fase").usd.sum().sort_values()
colors = [TERRA if f.startswith("Evaluación") else (WHEAT if f.startswith("RAG") else MID) for f in fase.index]
fig, ax = plt.subplots(figsize=(8, 5.6))
bars = ax.barh(fase.index, fase.values, color=colors)
for b, v in zip(bars, fase.values):
    ax.text(v + 1.2, b.get_y() + b.get_height() / 2, f"USD {v:,.0f}", va="center", fontsize=11, color=INK)
ax.set_xlabel("USD (loop agéntico, history/*.json)")
ax.set_xlim(0, fase.max() * 1.2)
ax.xaxis.grid(True, color="#E2DED3"); ax.set_axisbelow(True)
save(fig, "costo_por_fase.png")

# 2 — top-10 tickets
SHORT = {
    "HANK-TECH-085": "Jurado: ronda 2 (24 preguntas)",
    "HANK-TECH-080": "Jurado: primera votación",
    "HANK-TECH-084": "Ronda 2: subagente por pregunta",
    "HANK-TECH-079": "Orquestación run-jurado.sh",
    "HANK-TECH-141": "Workflow de auditoría",
    "HANK-TECH-061": "RAG: corpus e ingesta (blocked)",
    "HANK-TECH-083": "Runner por pregunta",
    "HANK-TECH-128": "Orquestador run-auditoria.sh",
    "HANK-TECH-097": "Relevar estado visual (UI)",
    "HANK-TECH-132": "1ra corrida sobre golden set",
}
top = costed.nlargest(10, "usd").iloc[::-1]
labels = [f"{t.replace('HANK-TECH-', 'T-')}  {SHORT.get(t, str(n)[:30])}" for t, n in zip(top.ticket_id, top.titulo)]
colors = [TERRA if f.startswith("Evaluación") else MID for f in top.fase]
fig, ax = plt.subplots(figsize=(8, 5.6))
bars = ax.barh(labels, top.usd, color=colors)
for b, v, r in zip(bars, top.usd, top.runs):
    ax.text(v + 0.2, b.get_y() + b.get_height() / 2, f"{v:.2f}  ({int(r)} run{'s' if r > 1 else ''})", va="center", fontsize=10.5, color=INK)
ax.set_xlabel("USD por ticket")
ax.set_xlim(0, top.usd.max() * 1.3)
ax.tick_params(axis="y", labelsize=10.5)
ax.xaxis.grid(True, color="#E2DED3"); ax.set_axisbelow(True)
save(fig, "top10_tickets.png")

# 3 — distribución de costo por ticket
fig, ax = plt.subplots(figsize=(6.5, 4.2))
ax.hist(costed.usd, bins=30, color=MID)
med = costed.usd.median()
ax.axvline(med, color=TERRA, lw=2)
ax.text(med + 0.3, ax.get_ylim()[1] * 0.9, f"mediana USD {med:.2f}", color=TERRA, fontsize=12)
ax.set_xlabel("USD por ticket"); ax.set_ylabel("tickets")
save(fig, "distribucion_costo.png")

# 4 — evolución de la auditoría (auditoria.json, informes observabilidad / evolución)
runs = ["Golden set\n14-sep (API)\nn=68", "Ronda 02\n29-oct (simulada)\nn=40", "Ronda 03\n03-nov (simulada)\nn=40"]
aprueba = [1 / 68, 1 / 40, 1 / 40]
reservas = [31 / 68, 30 / 40, 29 / 40]
rechaza = [35 / 68, 9 / 40, 9 / 40]
fig, ax = plt.subplots(figsize=(8, 4.8))
x = range(len(runs))
ax.bar(x, aprueba, color=GREEN, label="aprueba")
ax.bar(x, reservas, bottom=aprueba, color=SAGE, label="aprueba con reservas")
ax.bar(x, rechaza, bottom=[a + r for a, r in zip(aprueba, reservas)], color=TERRA, label="rechaza")
for i, r in enumerate(rechaza):
    ax.text(i, aprueba[i] + reservas[i] + r / 2, f"{r:.0%}", ha="center", va="center", color="white", fontsize=13, fontweight="bold")
ax.set_xticks(list(x)); ax.set_xticklabels(runs, fontsize=11)
ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.28), ncol=3, frameon=False, fontsize=11)
save(fig, "evolucion_auditoria.png")

print(f"total USD {costed.usd.sum():.2f} · tickets con dato {len(costed)} · runs {int(costed.runs.sum())}")
