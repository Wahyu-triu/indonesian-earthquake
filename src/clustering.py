"""
Clustering tak terawasi untuk menemukan "level bencana" gempa di Indonesia.

Berbeda dari pendekatan sebelumnya (label rule-based dari ambang magnitude+depth
yang bikin klasifikasi jadi trivial/menghafal), di sini level bahaya DITEMUKAN
dari struktur data lewat K-Means, memakai fitur severity murni: magnitude & depth
(bukan lat/lon -- lokasi cuma dipakai untuk visualisasi, bukan untuk membentuk
cluster, supaya cluster mencerminkan tingkat keparahan, bukan sekadar wilayah).

Jumlah cluster (k) dipilih otomatis lewat silhouette score. Algoritma dan
transformasi fitur sudah dibandingkan di clustering_experiments.py: KMeans
pada mag+depth mentah (StandardScaler) memberi silhouette tertinggi (0.486
utk k=4), mengungguli GMM, Agglomerative, dan versi log1p(depth). Jadi
clustering-nya dipertahankan seperti semula.

Yang diubah adalah cara memberi URUTAN level. Rumus awal (selisih z-score
magnitude vs depth) menghasilkan cluster gempa sangat dalam (~470km) dengan
level TINGGI hanya karena rata-rata magnitude-nya lumayan besar -- padahal
gelombang seismik dari kedalaman segitu sudah teratenuasi drastis sebelum
sampai permukaan, jadi guncangan yang dirasakan sangat lemah. Selisih
z-score memperlakukan depth secara linear, sehingga tidak menangkap bahwa
efek depth terhadap guncangan permukaan itu sifatnya logaritmik (fisika
atenuasi gelombang), bukan linear.

Severity di sini dihitung pakai proxy sederhana yang terinspirasi dari
bentuk umum persamaan atenuasi intensitas seismik (intensitas menurun
seiring log jarak dari hiposenter -- pola yang dipakai di banyak ground
motion prediction equation / GMPE, walau versi di sini disederhanakan,
bukan GMPE terkalibrasi):

    severity_proxy = 1.5 * magnitude - 2.0 * log10(depth_km)

Konsekuensinya: gempa dangkal & kuat tetap ranking tertinggi, tapi gempa
sangat dalam sekarang turun peringkat signifikan walau magnitude-nya besar,
karena log10(depth) menghukum kedalaman ekstrem jauh lebih tegas daripada
versi z-score.
"""

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

RAW_PATH = "data/raw/katalog_gempa.csv"
OUT_PATH = "data/processed/gempa_clustered.csv"

CLUSTER_FEATURES = ["mag", "depth"]
K_RANGE = range(2, 8)


def load_data():
    df = pd.read_csv(RAW_PATH)
    df["datetime"] = pd.to_datetime(
        df["tgl"].astype(str) + " " + df["ot"].astype(str),
        format="%Y/%m/%d %H:%M:%S.%f",
        errors="coerce",
    )
    df["region"] = df["remark"].str.replace(" - Indonesia", "", regex=False).str.strip()
    return df


def pick_best_k(X_scaled, k_range=K_RANGE, sample_size=20000, random_state=42):
    rng = np.random.default_rng(random_state)
    if len(X_scaled) > sample_size:
        idx = rng.choice(len(X_scaled), size=sample_size, replace=False)
        X_sample = X_scaled[idx]
    else:
        X_sample = X_scaled

    scores = {}
    for k in k_range:
        km = KMeans(n_clusters=k, n_init=10, random_state=random_state)
        labels = km.fit_predict(X_sample)
        score = silhouette_score(X_sample, labels)
        scores[k] = score
        print(f"k={k}: silhouette={score:.4f}")

    best_k = max(scores, key=scores.get)
    return best_k, scores


def severity_proxy(mag, depth):
    """Proxy intensitas guncangan permukaan: magnitude tinggi menaikkan
    severity, depth menurunkannya secara logaritmik (atenuasi gelombang
    seismik terhadap jarak/kedalaman)."""
    return 1.5 * mag - 2.0 * np.log10(np.maximum(depth, 1))


def assign_levels(df, cluster_col):
    profile = df.groupby(cluster_col)[["mag", "depth"]].mean()
    profile["severity_proxy"] = severity_proxy(profile["mag"], profile["depth"])
    rank = profile["severity_proxy"].rank(method="first").astype(int)  # 1 = paling ringan
    cluster_to_rank = rank.to_dict()
    return cluster_to_rank, profile.assign(level=rank)


def main():
    df = load_data()
    X = df[CLUSTER_FEATURES].values
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    best_k, k_scores = pick_best_k(X_scaled)
    print(f"\nSilhouette per k: {k_scores}")
    print(f"Best k (silhouette): {best_k}")

    km = KMeans(n_clusters=best_k, n_init=10, random_state=42)
    df["cluster_raw"] = km.fit_predict(X_scaled)

    cluster_to_rank, profile = assign_levels(df, "cluster_raw")
    df["cluster_level"] = df["cluster_raw"].map(cluster_to_rank)

    label_map = {i + 1: f"Level {i+1}" for i in range(best_k)}
    df["cluster_label"] = df["cluster_level"].map(label_map)

    print("\nProfil cluster (diurutkan level):")
    print(profile.sort_values("level"))

    print("\nDistribusi jumlah per level:")
    print(df["cluster_label"].value_counts().sort_index())

    out_cols = ["datetime", "lat", "lon", "depth", "mag", "region",
                "cluster_raw", "cluster_level", "cluster_label"]
    df[out_cols].to_csv(OUT_PATH, index=False)
    print("\nsaved:", OUT_PATH, df.shape)


if __name__ == "__main__":
    main()
