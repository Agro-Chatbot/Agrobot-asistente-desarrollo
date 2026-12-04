"""Genera un dataset sintético forrajero determinista para el repo publicado AgroBot-Hank.

Adaptado de `../chatbot-hank_template/scripts/make_sample_data.py` (HANK-ADR-031), pero con `Recurso`
restringido al vocabulario literal real de `src/chatbot/prompt/recursos.py` (el generador del
template usa "Pastura implantada", que no existe en ese vocabulario) y lotes con nombres únicos
en todo el dataset (no repetidos entre campos: `soporte_animal` agrupa por `Lote` sin distinguir
`Campo`). El CSV resultante imita el esquema real de `tapalqueii.csv` (no versionado, no
publicable): `Fecha, CREA, Campo, Lote, Recurso, Kg MS ha/día, Superficie ha`. Con el mismo
`--seed`, la salida es byte a byte idéntica (HANK-TECH-176).
"""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

CREA = "CREA Sintético"
CAMPOS = ["Campo Norte", "Campo Sur", "Campo Este"]
LOTES_POR_CAMPO = 4
# Prefijos únicos por campo para que los nombres de Lote no se repitan entre campos.
_PREFIJO_CAMPO = {"Campo Norte": "CN", "Campo Sur": "CS", "Campo Este": "CE"}

# Vocabulario literal de src/chatbot/prompt/recursos.py, cubriendo cada bucket:
# "pasturas implantadas" (Pastura consociada, de festuca, base alfalfa), "verdeos"
# (Verdeo de invierno, de avena), "promociones de raigrás" (Promocion de raigras) y
# "Campo natural" (categoría propia).
RECURSOS = [
    "Campo natural",
    "Pastura consociada",
    "Pastura de festuca",
    "Pastura base alfalfa",
    "Verdeo de invierno",
    "Verdeo de avena",
    "Promocion de raigras",
]
TASA_BASE = {
    "Campo natural": 12.0,
    "Pastura consociada": 28.0,
    "Pastura de festuca": 25.0,
    "Pastura base alfalfa": 32.0,
    "Verdeo de invierno": 22.0,
    "Verdeo de avena": 20.0,
    "Promocion de raigras": 18.0,
}
# Pico de crecimiento en primavera (hemisferio sur, ~octubre-noviembre).
MES_PICO = 10.5
NOISE_SIGMA = 0.15
NAN_FRACTION = 0.02
COLUMNAS = ["Fecha", "CREA", "Campo", "Lote", "Recurso", "Kg MS ha/día", "Superficie ha"]


def seasonal_factor(mes: int) -> float:
    """Factor estacional suave (0.3-1.0) con pico en primavera austral."""
    return 0.3 + 0.7 * 0.5 * (1 + np.cos(2 * np.pi * (mes - MES_PICO) / 12))


def build_dataframe(rng: np.random.Generator) -> pd.DataFrame:
    lotes = [
        (campo, f"{_PREFIJO_CAMPO[campo]}-{i}")
        for campo in CAMPOS
        for i in range(1, LOTES_POR_CAMPO + 1)
    ]

    # Garantiza que los 7 valores de RECURSOS aparezcan al menos una vez entre los 12 lotes
    # (rng.choice puro podría, por azar, dejar algún valor fuera del CSV generado).
    n_lotes = len(lotes)
    reps = -(-n_lotes // len(RECURSOS))  # ceil(n_lotes / len(RECURSOS))
    recursos_por_lote = np.tile(RECURSOS, reps)[:n_lotes]
    rng.shuffle(recursos_por_lote)
    superficies_por_lote = rng.integers(20, 81, size=len(lotes)).astype(float)

    fechas = pd.date_range("2021-01-01", "2024-06-01", freq="MS")

    rows = []
    for (campo, lote), recurso, superficie in zip(lotes, recursos_por_lote, superficies_por_lote):
        base = TASA_BASE[recurso]
        for fecha in fechas:
            factor = seasonal_factor(fecha.month)
            noise = rng.lognormal(mean=-(NOISE_SIGMA**2) / 2, sigma=NOISE_SIGMA)
            tasa = float(np.clip(base * factor * noise, 0, 80))
            rows.append(
                {
                    "Fecha": fecha.strftime("%Y-%m-%d"),
                    "CREA": CREA,
                    "Campo": campo,
                    "Lote": lote,
                    "Recurso": recurso,
                    "Kg MS ha/día": tasa,
                    "Superficie ha": superficie,
                }
            )

    df = pd.DataFrame(rows, columns=COLUMNAS)
    df["Kg MS ha/día"] = df["Kg MS ha/día"].round(2)

    n_nan = round(len(df) * NAN_FRACTION)
    nan_idx = rng.choice(df.index, size=n_nan, replace=False)
    df.loc[nan_idx, "Kg MS ha/día"] = np.nan

    return df


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, help="Ruta del CSV de salida")
    parser.add_argument("--seed", type=int, default=42, help="Semilla del generador (default: 42)")
    args = parser.parse_args()

    rng = np.random.default_rng(args.seed)
    df = build_dataframe(rng)

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_path, index=False, float_format="%.2f")


if __name__ == "__main__":
    main()
