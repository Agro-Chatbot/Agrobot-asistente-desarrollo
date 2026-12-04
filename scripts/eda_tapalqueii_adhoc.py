"""Cortes ad hoc de EDA sobre data/tasas_crecimiento_tapalqueii.csv (HANK-TECH-068), complementarios al perfil
generado por ~/.claude/scripts/eda_profile.py.

Cubre lo que el perfilador no desagrega por Lote (cadencia real, estabilidad de superficie,
rotación de recurso) y algunos cruces de cobertura por campaña necesarios para el informe
docs/eda/eda_tapalqueii.md. Solo lectura; no modifica el dataset ni código de producto.

Uso: python3 scripts/eda_tapalqueii_adhoc.py
"""

import pandas as pd

pd.set_option("display.width", 120)

df = pd.read_csv("data/tasas_crecimiento_tapalqueii.csv")
df["Fecha"] = pd.to_datetime(df["Fecha"])
df["Anio"] = df["Fecha"].dt.year.astype(str)

MONTH_TO_ESTACION = {
    12: "Verano", 1: "Verano", 2: "Verano",
    3: "Otoño", 4: "Otoño", 5: "Otoño",
    6: "Invierno", 7: "Invierno", 8: "Invierno",
    9: "Primavera", 10: "Primavera", 11: "Primavera",
}
df["Estacion"] = df["Fecha"].dt.month.map(MONTH_TO_ESTACION)

print("=" * 70)
print("1. CADENCIA REAL POR LOTE (días entre mediciones consecutivas, mismo Lote)")
print("=" * 70)
gaps = (
    df.sort_values(["Lote", "Fecha"])
    .groupby("Lote")["Fecha"]
    .diff()
    .dt.days
)
gaps = gaps.dropna()
print("n gaps:", len(gaps))
print(gaps.describe(percentiles=[0.1, 0.25, 0.5, 0.75, 0.9, 0.95, 0.99]))
print("\nmediana por lote (distribución de la mediana de cada lote):")
mediana_por_lote = (
    df.sort_values(["Lote", "Fecha"])
    .groupby("Lote")["Fecha"]
    .apply(lambda s: s.diff().dt.days.dropna().median())
)
print(mediana_por_lote.describe())
print("\nlotes con mediana de gap > 15 días:", (mediana_por_lote > 15).sum(), "de", len(mediana_por_lote))
print("lotes con mediana de gap == 5 días (cadencia quincenal-mensual estándar aprox):",
      (mediana_por_lote == 5).sum())

print()
print("=" * 70)
print("2. ESTABILIDAD DE Superficie ha POR LOTE")
print("=" * 70)
sup_nunique = df.groupby("Lote")["Superficie ha"].nunique()
print("lotes con más de un valor de Superficie ha a lo largo del tiempo:",
      (sup_nunique > 1).sum(), "de", len(sup_nunique),
      f"({100 * (sup_nunique > 1).mean():.2f}%)")
cambia = sup_nunique[sup_nunique > 1].index
sub = df[df["Lote"].isin(cambia)]
variacion = sub.groupby("Lote")["Superficie ha"].agg(["min", "max"])
variacion["ratio_max_min"] = variacion["max"] / variacion["min"]
print("\nde los lotes que cambian, distribución del ratio max/min de superficie:")
print(variacion["ratio_max_min"].describe())
print("\ntop 10 lotes con mayor ratio max/min:")
print(variacion.sort_values("ratio_max_min", ascending=False).head(10))

print()
print("=" * 70)
print("3. ROTACIÓN DE Recurso POR LOTE")
print("=" * 70)
rec_nunique = df.groupby("Lote")["Recurso"].nunique()
print("lotes con más de un Recurso distinto a lo largo del tiempo:",
      (rec_nunique > 1).sum(), "de", len(rec_nunique),
      f"({100 * (rec_nunique > 1).mean():.2f}%)")
print("\ndistribución de cantidad de recursos distintos por lote:")
print(rec_nunique.value_counts().sort_index())

# ¿la rotación es entre campañas (distinto Anio) o dentro de la misma campaña?
rec_por_anio_lote = df.groupby(["Lote", "Anio"])["Recurso"].nunique()
print("\ncombinaciones (Lote, Anio) con más de 1 Recurso (rotación intra-campaña):",
      (rec_por_anio_lote > 1).sum(), "de", len(rec_por_anio_lote),
      f"({100 * (rec_por_anio_lote > 1).mean():.2f}%)")

print()
print("=" * 70)
print("4. COBERTURA POR CAMPAÑA (Anio) 2019-2026")
print("=" * 70)
cobertura = df.groupby("Anio").agg(
    registros=("Fecha", "size"),
    lotes_distintos=("Lote", "nunique"),
    campos_distintos=("Campo", "nunique"),
    nulos_kgms=("Kg MS ha/día", lambda s: s.isna().sum()),
)
cobertura["pct_nulos_kgms"] = 100 * cobertura["nulos_kgms"] / cobertura["registros"]
cobertura["fecha_min"] = df.groupby("Anio")["Fecha"].min()
cobertura["fecha_max"] = df.groupby("Anio")["Fecha"].max()
print(cobertura)

print()
print("=" * 70)
print("5. SEMÁNTICA DE agg='sum' — cadencia global y qué representa la suma")
print("=" * 70)
gaps_global = df.sort_values(["Lote", "Fecha"]).groupby("Lote")["Fecha"].diff().dt.days.dropna()
print("mediana global de gap entre mediciones consecutivas (mismo lote):", gaps_global.median(), "días")
print("p90:", gaps_global.quantile(0.9), "días")
# cuántas mediciones por lote por año en promedio
med_por_lote_anio = df.groupby(["Lote", "Anio"]).size()
print("\nmediciones por (lote, año) - describe:")
print(med_por_lote_anio.describe())
# ejemplo concreto: Campo natural, Anio 2025 - suma vs si se multiplicara por intervalo
sub = df[(df["Recurso"] == "Campo natural") & (df["Anio"] == "2025")].dropna(subset=["Kg MS ha/día"])
print("\nCampo natural, 2025: n =", len(sub), "suma cruda =", sub["Kg MS ha/día"].sum())
print("Si se interpretara como 'MS acumulada' cada registro debería multiplicarse por los días",
      "que representa (intervalo real hasta la próxima medición), no sumarse 1:1.")

print()
print("=" * 70)
print("6. OUTLIERS por Recurso — vistazo a filas extremas (Campo natural, MAD)")
print("=" * 70)
cn = df[df["Recurso"] == "Campo natural"]["Kg MS ha/día"].dropna()
med = cn.median()
mad = (cn - med).abs().median()
thresh = med + 4 * 1.4826 * mad
extremos = df[(df["Recurso"] == "Campo natural") & (df["Kg MS ha/día"] > thresh)]
print(f"Campo natural: mediana={med:.2f}, MAD*1.4826={1.4826*mad:.2f}, umbral 4*MAD={thresh:.2f}")
print("n filas por encima del umbral:", len(extremos), f"({100*len(extremos)/len(cn):.2f}%)")
print(extremos[["Fecha", "Lote", "Kg MS ha/día", "Superficie ha"]].sort_values("Kg MS ha/día", ascending=False).head(10))

print()
print("=" * 70)
print("7. ESTACIONALIDAD — media por Estacion y por Estacion x Anio (borde verano)")
print("=" * 70)
print(df.groupby("Estacion")["Kg MS ha/día"].mean().sort_values(ascending=False))
# ver cuántos registros de "Verano" caen en enero-febrero (atribuidos a la campaña X)
verano = df[df["Estacion"] == "Verano"]
print("\nVerano: registros por mes calendario:")
print(verano["Fecha"].dt.month.value_counts().sort_index())
