"""
Eksperimen: bandingkan transformasi fitur & algoritma clustering untuk
menemukan pengelompokan mag/depth yang lebih koheren (severity naik
monoton terhadap level, tidak ada "cluster dalam tapi levelnya rendah
padahal magnitude tinggi" yang membingungkan).
"""

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans, AgglomerativeClustering
from sklearn.mixture import GaussianMixture
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

RAW_PATH = "data/raw/katalog_gempa.csv"


def load():
    df = pd.read_csv(RAW_PATH)
    return df


def report_profile(df, cluster_col, tag):
    profile = df.groupby(cluster_col)[["mag", "depth"]].agg(["mean", "count"])
    profile.columns = ["_".join(c) for c in profile.columns]
    profile = profile.sort_values("mag_mean")
    print(f"\n--- {tag} ---")
    print(profile)
    print("corr(mag, depth) overall:", df["mag"].corr(df["depth"]))
    return profile


def eval_silhouette(X, labels, sample_size=20000, seed=42):
    rng = np.random.default_rng(seed)
    if len(X) > sample_size:
        idx = rng.choice(len(X), size=sample_size, replace=False)
        return silhouette_score(X[idx], labels[idx])
    return silhouette_score(X, labels)


def main():
    df = load()
    print("corr(mag, depth):", df["mag"].corr(df["depth"]))
    print("corr(mag, log1p(depth)):", df["mag"].corr(np.log1p(df["depth"])))

    # --- versi A: fitur mentah, StandardScaler (pendekatan awal) ---
    Xa = StandardScaler().fit_transform(df[["mag", "depth"]].values)

    # --- versi B: depth di-log1p dulu (atasi skew), lalu StandardScaler ---
    Xb_raw = df[["mag", "depth"]].copy()
    Xb_raw["depth"] = np.log1p(Xb_raw["depth"])
    Xb = StandardScaler().fit_transform(Xb_raw.values)

    for name, X in [("A: raw depth", Xa), ("B: log1p(depth)", Xb)]:
        print(f"\n===== Fitur: {name} =====")
        for k in [3, 4, 5]:
            km = KMeans(n_clusters=k, n_init=10, random_state=42)
            labels_full = km.fit_predict(X)
            sil = eval_silhouette(X, labels_full)
            print(f"KMeans k={k}: silhouette={sil:.4f}")

            gmm = GaussianMixture(n_components=k, random_state=42, n_init=5)
            labels_gmm = gmm.fit_predict(X)
            sil_gmm = eval_silhouette(X, labels_gmm)
            print(f"GMM    k={k}: silhouette={sil_gmm:.4f}, BIC={gmm.bic(X):.0f}")

            sample_idx = np.random.default_rng(42).choice(len(X), size=15000, replace=False)
            agg = AgglomerativeClustering(n_clusters=k, linkage="ward")
            labels_agg_sample = agg.fit_predict(X[sample_idx])
            sil_agg = silhouette_score(X[sample_idx], labels_agg_sample)
            print(f"Agglo  k={k}: silhouette={sil_agg:.4f} (dihitung pada sample 15k)")

        # tampilkan profile untuk k=4 KMeans sebagai representatif
        km4 = KMeans(n_clusters=4, n_init=10, random_state=42)
        df["_tmp_cluster"] = km4.fit_predict(X)
        report_profile(df, "_tmp_cluster", f"{name} — KMeans k=4 profile")


if __name__ == "__main__":
    main()
