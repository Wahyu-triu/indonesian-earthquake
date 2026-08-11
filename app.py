import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

sys.path.insert(0, str(Path(__file__).parent / "src"))
from palette import get_ordinal_colors  # noqa: E402

st.set_page_config(page_title="Peta Level Bencana Gempa Indonesia", layout="wide")

DATA_PATH = "data/processed/gempa_clustered.csv"


@st.cache_data
def load_data():
    df = pd.read_csv(DATA_PATH, parse_dates=["datetime"])
    df["year"] = df["datetime"].dt.year
    return df


def depth_category(depth_km):
    if depth_km <= 70:
        return "dangkal"
    if depth_km <= 300:
        return "menengah"
    return "sangat dalam"


SHAKING_WORDS = ["nyaris tak terasa", "lemah", "sedang", "kuat", "sangat kuat"]


def shaking_word(rank, n_levels):
    if n_levels == 1:
        return SHAKING_WORDS[len(SHAKING_WORDS) // 2]
    idx = round((rank - 1) / (n_levels - 1) * (len(SHAKING_WORDS) - 1))
    return SHAKING_WORDS[idx]


@st.cache_data
def cluster_profile(df):
    prof = (
        df.groupby(["cluster_level", "cluster_label"])
        .agg(jumlah=("mag", "size"), rata2_mag=("mag", "mean"), rata2_depth=("depth", "mean"))
        .reset_index()
        .sort_values("cluster_level")
    )
    prof["persentase"] = (prof["jumlah"] / len(df) * 100).round(2)
    prof["rata2_mag"] = prof["rata2_mag"].round(2)
    prof["rata2_depth"] = prof["rata2_depth"].round(1)

    # magnitude relatif antar cluster (bukan ambang tetap), supaya tetap valid kalau k berubah
    mag_terciles = prof["rata2_mag"].rank(pct=True)
    mag_word = mag_terciles.apply(lambda p: "kecil" if p <= 1 / 3 else ("sedang" if p <= 2 / 3 else "besar"))

    n_levels = len(prof)
    prof["keterangan"] = [
        f"Magnitude {mag_word.iloc[i]} (rata-rata {row.rata2_mag}), kedalaman {depth_category(row.rata2_depth)} "
        f"({row.rata2_depth:.0f} km) → guncangan di permukaan diperkirakan **{shaking_word(row.cluster_level, n_levels)}**."
        for i, row in enumerate(prof.itertuples())
    ]
    return prof


df = load_data()
levels = sorted(df["cluster_label"].unique(), key=lambda x: int(x.split()[-1]))
colors = get_ordinal_colors(len(levels))
color_map = dict(zip(levels, colors))

st.title("🗺️ Peta Level Bencana Gempa Indonesia")
st.caption(
    "Level bencana ditemukan lewat **K-Means clustering** (bukan aturan manual) berdasarkan "
    "kombinasi magnitude & depth setiap kejadian gempa (2008–2023, katalog BMKG). "
    "Urutan level memakai proxy atenuasi intensitas seismik "
    "(`1.5 × magnitude − 2.0 × log10(depth)`), sehingga gempa yang sangat dalam bisa berlevel "
    "rendah walau magnitude-nya besar — karena guncangan di permukaan sudah jauh melemah."
)

with st.sidebar:
    st.header("Filter")
    sel_levels = st.multiselect("Level bencana", levels, default=levels)

    year_min, year_max = int(df["year"].min()), int(df["year"].max())
    sel_years = st.slider("Rentang tahun", year_min, year_max, (year_min, year_max))

    mag_min, mag_max = float(df["mag"].min()), float(df["mag"].max())
    sel_mag = st.slider("Rentang magnitude", mag_min, mag_max, (mag_min, mag_max))

    regions = sorted(df["region"].unique())
    sel_regions = st.multiselect("Wilayah (kosongkan = semua)", regions, default=[])

filtered = df[
    df["cluster_label"].isin(sel_levels)
    & df["year"].between(*sel_years)
    & df["mag"].between(*sel_mag)
]
if sel_regions:
    filtered = filtered[filtered["region"].isin(sel_regions)]

col1, col2, col3, col4 = st.columns(4)
col1.metric("Jumlah kejadian", f"{len(filtered):,}")
col2.metric("Rata-rata magnitude", f"{filtered['mag'].mean():.2f}" if len(filtered) else "-")
col3.metric("Rata-rata depth (km)", f"{filtered['depth'].mean():.1f}" if len(filtered) else "-")
top_level = filtered["cluster_label"].mode()[0] if len(filtered) else "-"
col4.metric("Level terbanyak", top_level)

st.subheader("Sebaran geografis berdasarkan level bencana")
if len(filtered):
    plot_df = filtered if len(filtered) <= 40000 else filtered.sample(40000, random_state=42)
    fig = px.scatter_mapbox(
        plot_df,
        lat="lat",
        lon="lon",
        color="cluster_label",
        category_orders={"cluster_label": levels},
        color_discrete_map=color_map,
        size="mag",
        size_max=11,
        opacity=0.6,
        hover_data={"datetime": True, "mag": True, "depth": True, "region": True,
                    "cluster_label": False, "lat": False, "lon": False},
        zoom=3.4,
        center={"lat": -2.5, "lon": 118},
        height=600,
        mapbox_style="open-street-map",
    )
    fig.update_layout(margin=dict(l=0, r=0, t=0, b=0), legend_title_text="Level bencana")
    st.plotly_chart(fig, use_container_width=True)
    if len(filtered) > 40000:
        st.caption(f"Menampilkan sampel 40.000 dari {len(filtered):,} titik agar peta tetap responsif.")
else:
    st.info("Tidak ada data untuk filter yang dipilih.")

st.subheader("Profil & interpretasi tiap level bencana")
st.caption(
    "Warna tiap kartu sama dengan warna titik di peta. Level diurutkan dari yang guncangan "
    "permukaannya diperkirakan paling lemah sampai paling kuat — urutan ini **bukan** urutan "
    "magnitude mentah (lihat catatan Level 1 di bawah)."
)

with st.expander("Cara membaca kartu & rumus severity"):
    st.markdown(
        "- **Magnitude & depth rata-rata**: karakteristik fisik gempa di level tersebut.\n"
        "- **Guncangan diperkirakan**: hasil proxy `1.5 × magnitude − 2.0 × log10(depth)` — depth "
        "dihukum secara logaritmik karena gelombang seismik teratenuasi seiring jarak dari hiposenter.\n"
        "- Akibatnya, level dengan magnitude besar tapi **sangat dalam** (mis. gempa 470km) bisa "
        "berada di level rendah, karena guncangan yang sampai ke permukaan sudah jauh melemah — "
        "meski energinya besar."
    )

prof = cluster_profile(df[df["cluster_label"].isin(sel_levels)] if sel_levels else df)
card_cols = st.columns(len(prof))
for col, row in zip(card_cols, prof.itertuples()):
    bg = color_map.get(row.cluster_label, "#2a78d6")
    r, g, b = int(bg[1:3], 16), int(bg[3:5], 16), int(bg[5:7], 16)
    luminance = 0.299 * r + 0.587 * g + 0.114 * b
    text_color = "#0b0b0b" if luminance > 140 else "#ffffff"
    with col:
        st.markdown(
            f"""<div style="background:{bg};color:{text_color};border-radius:10px;
            padding:14px;min-height:150px;">
            <div style="font-weight:700;font-size:1.1rem;">{row.cluster_label}</div>
            <div style="font-size:0.8rem;opacity:0.85;margin-bottom:8px;">
                {row.jumlah:,} kejadian ({row.persentase}%)</div>
            <div style="font-size:0.85rem;">Magnitude rata-rata: <b>{row.rata2_mag}</b></div>
            <div style="font-size:0.85rem;">Depth rata-rata: <b>{row.rata2_depth:.0f} km</b></div>
            </div>""",
            unsafe_allow_html=True,
        )
        st.caption(row.keterangan)

c1, c2 = st.columns(2)
with c1:
    fig_box = px.box(
        filtered if len(filtered) else df,
        x="cluster_label", y="mag", color="cluster_label",
        category_orders={"cluster_label": levels},
        color_discrete_map=color_map,
        labels={"cluster_label": "Level", "mag": "Magnitude"},
        title="Distribusi magnitude per level",
    )
    fig_box.update_layout(showlegend=False, height=350, margin=dict(l=0, r=0, t=40, b=0))
    st.plotly_chart(fig_box, use_container_width=True)
with c2:
    fig_depth = px.box(
        filtered if len(filtered) else df,
        x="cluster_label", y="depth", color="cluster_label",
        category_orders={"cluster_label": levels},
        color_discrete_map=color_map,
        labels={"cluster_label": "Level", "depth": "Depth (km)"},
        title="Distribusi depth per level",
    )
    fig_depth.update_layout(showlegend=False, height=350, margin=dict(l=0, r=0, t=40, b=0))
    st.plotly_chart(fig_depth, use_container_width=True)

st.subheader("Tren jumlah kejadian per tahun per level")
trend = (
    filtered.groupby(["year", "cluster_label"]).size().reset_index(name="jumlah")
    if len(filtered) else df.iloc[0:0]
)
if len(trend):
    fig_trend = px.bar(
        trend, x="year", y="jumlah", color="cluster_label",
        category_orders={"cluster_label": levels},
        color_discrete_map=color_map,
        labels={"year": "Tahun", "jumlah": "Jumlah kejadian", "cluster_label": "Level"},
    )
    fig_trend.update_layout(height=350, margin=dict(l=0, r=0, t=20, b=0), barmode="stack")
    st.plotly_chart(fig_trend, use_container_width=True)

st.caption(
    "Sumber data: [Earthquakes in Indonesia — Kaggle](https://www.kaggle.com/datasets/kekavigi/earthquakes-in-indonesia) "
    "(katalog BMKG). Level bencana adalah hasil clustering tak terawasi (K-Means, k dipilih via silhouette score), "
    "bukan klasifikasi resmi dari BMKG."
)
