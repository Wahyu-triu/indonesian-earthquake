"""
Feature engineering untuk klasifikasi risk_level gempa Indonesia.

Menghasilkan data/processed/gempa_features.csv berisi fitur final + label,
siap dipakai untuk train/test split dan modeling.
"""

import pandas as pd
from label import mag_class, depth_class, risk_level

RAW_PATH = "data/raw/katalog_gempa.csv"
OUT_PATH = "data/processed/gempa_features.csv"


def main():
    df = pd.read_csv(RAW_PATH)

    df["datetime"] = pd.to_datetime(
        df["tgl"].astype(str) + " " + df["ot"].astype(str),
        format="%Y/%m/%d %H:%M:%S.%f",
        errors="coerce",
    )

    df["mag_class"] = mag_class(df["mag"])
    df["depth_class"] = depth_class(df["depth"])
    df["risk_level"] = risk_level(df["mag"], df["depth"])

    df["year"] = df["datetime"].dt.year
    df["month"] = df["datetime"].dt.month
    df["hour"] = df["datetime"].dt.hour

    df["region"] = df["remark"].str.replace(" - Indonesia", "", regex=False).str.strip()

    feature_cols = ["lat", "lon", "depth", "mag", "month", "hour", "region"]
    label_col = "risk_level"

    out = df[["datetime"] + feature_cols + [label_col]].dropna(subset=[label_col])

    out.to_csv(OUT_PATH, index=False)
    print("saved:", OUT_PATH, out.shape)
    print(out.head())
    print("\nrisk_level distribution:\n", out["risk_level"].value_counts())


if __name__ == "__main__":
    main()
