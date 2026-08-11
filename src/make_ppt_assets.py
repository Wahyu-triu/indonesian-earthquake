"""Chart pendukung untuk slide presentasi (dibuat terpisah dari app agar tidak
bercampur dengan dependency Streamlit)."""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from palette import SURFACE, INK, INK_SECONDARY, GRID, BASELINE, get_ordinal_colors  # noqa: E402

DATA_PATH = "data/processed/gempa_clustered.csv"
OUT_DIR = "reports/figures"

plt.rcParams.update({
    "figure.facecolor": SURFACE,
    "axes.facecolor": SURFACE,
    "axes.edgecolor": BASELINE,
    "axes.labelcolor": INK,
    "text.color": INK,
    "xtick.color": INK_SECONDARY,
    "ytick.color": INK_SECONDARY,
    "grid.color": GRID,
    "font.family": "Segoe UI",
    "axes.spines.top": False,
    "axes.spines.right": False,
})


def main():
    df = pd.read_csv(DATA_PATH)
    levels = sorted(df["cluster_label"].unique(), key=lambda x: int(x.split()[-1]))
    colors = get_ordinal_colors(len(levels))
    color_map = dict(zip(levels, colors))

    # --- geo scatter (Indonesia membentang lebar: lon ~48°, lat ~17°) ---
    fig, ax = plt.subplots(figsize=(9.5, 4.6))
    for level in levels:
        sub = df[df["cluster_label"] == level]
        ax.scatter(sub["lon"], sub["lat"], s=5, alpha=0.55, color=color_map[level],
                   label=level, edgecolors="none")
    ax.set_xlabel("Longitude")
    ax.set_ylabel("Latitude")
    ax.set_title("Sebaran gempa berdasarkan level bencana", loc="left", fontweight="bold")
    ax.legend(title="Level bencana", loc="upper center", bbox_to_anchor=(0.5, -0.18),
              ncol=4, frameon=False, markerscale=3)
    ax.set_aspect("equal")
    ax.grid(color=GRID, linewidth=0.5)
    fig.tight_layout()
    fig.savefig(f"{OUT_DIR}/ppt_geo_scatter.png", dpi=200, bbox_inches="tight")
    plt.close(fig)

    # --- profil level: mag vs depth (bubble) ---
    profile = df.groupby("cluster_label").agg(
        mag=("mag", "mean"), depth=("depth", "mean"), n=("mag", "size")
    ).reindex(levels)

    fig, ax = plt.subplots(figsize=(8, 5))
    for level in levels:
        row = profile.loc[level]
        ax.scatter(row["depth"], row["mag"], s=row["n"] / 40, color=color_map[level],
                   alpha=0.85, edgecolors=INK, linewidths=0.5, zorder=3)
        ax.annotate(f"  {level}\n  mag {row['mag']:.2f}, {row['depth']:.0f} km",
                    (row["depth"], row["mag"]), fontsize=9, color=INK_SECONDARY, va="center")
    ax.set_xscale("log")
    ax.set_xlabel("Depth (km, skala log)")
    ax.set_ylabel("Magnitude rata-rata")
    ax.set_title("Profil tiap level: magnitude vs depth (ukuran = jumlah kejadian)",
                 loc="left", fontweight="bold")
    ax.grid(color=GRID, linewidth=0.5)
    fig.tight_layout()
    fig.savefig(f"{OUT_DIR}/ppt_profile_bubble.png", dpi=200)
    plt.close(fig)

    # --- silhouette comparison bar ---
    algos = ["KMeans\n(raw)", "GMM\n(raw)", "Agglo\n(raw)", "KMeans\n(log depth)", "GMM\n(log depth)", "Agglo\n(log depth)"]
    scores = [0.486, 0.046, 0.419, 0.426, 0.202, 0.385]
    bar_colors = [colors[-1]] + [BASELINE] * 5
    fig, ax = plt.subplots(figsize=(7.5, 4))
    bars = ax.bar(algos, scores, color=bar_colors)
    for b, v in zip(bars, scores):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.01, f"{v:.3f}", ha="center", fontsize=9, color=INK_SECONDARY)
    ax.set_ylabel("Silhouette score (k=4)")
    ax.set_title("Perbandingan algoritma clustering", loc="left", fontweight="bold")
    ax.set_ylim(0, 0.6)
    ax.grid(axis="y", color=GRID, linewidth=0.5)
    fig.tight_layout()
    fig.savefig(f"{OUT_DIR}/ppt_algo_comparison.png", dpi=200)
    plt.close(fig)

    print("Saved 3 chart assets to", OUT_DIR)


if __name__ == "__main__":
    main()
