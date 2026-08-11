"""
Rekayasa label `risk_level` untuk gempa di Indonesia.

Dataset BMKG tidak menyediakan kolom tingkat bahaya/severity secara langsung,
sehingga label ini diturunkan dari kombinasi magnitude dan depth (kedalaman).

Alasan memakai depth sebagai faktor kedua (bukan magnitude saja):
gelombang seismik teratenuasi seiring jarak dari hiposenter ke permukaan,
sehingga gempa dangkal (shallow) jauh lebih merusak di permukaan dibanding
gempa dalam (deep) pada magnitude yang sama. Ini konsisten dengan konsep
intensitas guncangan (shaking intensity) dalam seismologi, bukan cuma
magnitude mentah.

Kelas magnitude mengikuti kategori standar USGS:
    Minor    : mag < 4.0
    Light    : 4.0 <= mag < 5.0
    Moderate : 5.0 <= mag < 6.0
    Strong   : 6.0 <= mag < 7.0
    Major    : mag >= 7.0

Kelas depth mengikuti kategori standar seismologi:
    Shallow      : depth <= 70 km
    Intermediate : 70 km < depth <= 300 km
    Deep         : depth > 300 km

Matriks risk_level (Rendah/Sedang/Tinggi/Sangat Tinggi) adalah aturan
eksplisit dan bisa diaudit -- bukan hasil clustering statistik -- supaya
mudah dijelaskan dan direplikasi.
"""

import pandas as pd

MAG_LABELS = ["Minor", "Light", "Moderate", "Strong", "Major"]
MAG_BINS = [-float("inf"), 4.0, 5.0, 6.0, 7.0, float("inf")]

DEPTH_LABELS = ["Shallow", "Intermediate", "Deep"]
DEPTH_BINS = [-float("inf"), 70, 300, float("inf")]

# baris = kelas magnitude, kolom = kelas depth
RISK_MATRIX = {
    "Minor":    {"Shallow": "Rendah",       "Intermediate": "Rendah",      "Deep": "Rendah"},
    "Light":    {"Shallow": "Sedang",       "Intermediate": "Rendah",      "Deep": "Rendah"},
    "Moderate": {"Shallow": "Tinggi",       "Intermediate": "Sedang",      "Deep": "Rendah"},
    "Strong":   {"Shallow": "Sangat Tinggi","Intermediate": "Tinggi",      "Deep": "Sedang"},
    "Major":    {"Shallow": "Sangat Tinggi","Intermediate": "Sangat Tinggi","Deep": "Tinggi"},
}

RISK_ORDER = ["Rendah", "Sedang", "Tinggi", "Sangat Tinggi"]


def mag_class(mag: pd.Series) -> pd.Series:
    return pd.cut(mag, bins=MAG_BINS, labels=MAG_LABELS, right=False)


def depth_class(depth: pd.Series) -> pd.Series:
    return pd.cut(depth, bins=DEPTH_BINS, labels=DEPTH_LABELS, right=True)


def risk_level(mag: pd.Series, depth: pd.Series) -> pd.Series:
    mc = mag_class(mag)
    dc = depth_class(depth)
    out = [RISK_MATRIX[m][d] for m, d in zip(mc, dc)]
    return pd.Categorical(out, categories=RISK_ORDER, ordered=True)


if __name__ == "__main__":
    df = pd.read_csv("data/raw/katalog_gempa.csv")
    df["mag_class"] = mag_class(df["mag"])
    df["depth_class"] = depth_class(df["depth"])
    df["risk_level"] = risk_level(df["mag"], df["depth"])

    print("Distribusi mag_class:\n", df["mag_class"].value_counts())
    print("\nDistribusi depth_class:\n", df["depth_class"].value_counts())
    print("\nDistribusi risk_level:\n", df["risk_level"].value_counts().reindex(RISK_ORDER))
    print("\nProporsi risk_level (%):\n", (df["risk_level"].value_counts(normalize=True).reindex(RISK_ORDER) * 100).round(2))
