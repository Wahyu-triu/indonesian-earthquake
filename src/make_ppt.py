"""Bangun file PowerPoint (10 slide) ringkasan project."""

from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

# --- palet (selaras dengan app.py & README) ---
SURFACE = RGBColor(0xFC, 0xFC, 0xFB)
INK = RGBColor(0x0B, 0x0B, 0x0B)
INK_SECONDARY = RGBColor(0x52, 0x51, 0x4E)
INK_MUTED = RGBColor(0x89, 0x87, 0x81)
ACCENT_DARK = RGBColor(0x10, 0x42, 0x81)   # step 650
ACCENT = RGBColor(0x25, 0x6A, 0xBF)        # step 500
ACCENT_LIGHT = RGBColor(0x86, 0xB6, 0xEF)  # step 250
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GRID = RGBColor(0xE1, 0xE0, 0xD9)

FONT = "Segoe UI"
FIG_DIR = "reports/figures"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
SW, SH = prs.slide_width, prs.slide_height
BLANK = prs.slide_layouts[6]


def add_slide():
    slide = prs.slides.add_slide(BLANK)
    bg = slide.background
    bg.fill.solid()
    bg.fill.fore_color.rgb = SURFACE
    return slide


def add_rect(slide, left, top, width, height, color, line=False):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    if line:
        shape.line.color.rgb = color
    else:
        shape.line.fill.background()
    shape.shadow.inherit = False
    return shape


def add_text(slide, left, top, width, height, text, size=18, color=INK, bold=False,
             align=PP_ALIGN.LEFT, font=FONT, italic=False, anchor=None, line_spacing=None):
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.word_wrap = True
    if anchor:
        tf.vertical_anchor = anchor
    p = tf.paragraphs[0]
    p.alignment = align
    if line_spacing:
        p.line_spacing = line_spacing
    run = p.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.color.rgb = color
    run.font.bold = bold
    run.font.italic = italic
    run.font.name = font
    return box


def add_bullets(slide, left, top, width, height, items, size=16, color=INK,
                 bullet_color=ACCENT, spacing=10, font=FONT):
    """items: list of (text, level) atau string (level=0)."""
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.word_wrap = True
    first = True
    for item in items:
        text, level = item if isinstance(item, tuple) else (item, 0)
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.space_after = Pt(spacing)
        p.level = level
        prefix = "●  " if level == 0 else "–  "
        run = p.add_run()
        run.text = prefix + text
        run.font.size = Pt(size - level * 2)
        run.font.color.rgb = color if level == 0 else INK_SECONDARY
        run.font.name = font
    return box


def header(slide, kicker, title, num):
    add_rect(slide, 0, 0, SW, Inches(1.15), ACCENT_DARK)
    add_text(slide, Inches(0.55), Inches(0.08), Inches(8), Inches(0.35), kicker,
             size=13, color=ACCENT_LIGHT, bold=True)
    add_text(slide, Inches(0.5), Inches(0.38), Inches(11), Inches(0.7), title,
             size=28, color=WHITE, bold=True)
    add_text(slide, Inches(12.55), Inches(7.05), Inches(0.6), Inches(0.35), str(num),
             size=12, color=INK_MUTED, align=PP_ALIGN.RIGHT)


def content_slide(kicker, title, bullets, num, image=None, image_caption=None,
                   bullet_width=6.6):
    slide = add_slide()
    header(slide, kicker, title, num)
    img_w = 5.6
    text_w = bullet_width if image else 11.8
    add_bullets(slide, Inches(0.55), Inches(1.5), Inches(text_w), Inches(5.5), bullets,
                size=17, spacing=14)
    if image:
        img_path = f"{FIG_DIR}/{image}"
        with Image.open(img_path) as im:
            aspect = im.height / im.width
        top = Inches(1.55)
        max_h = Inches(7.5 - 1.55 - 0.15 - (0.4 if image_caption else 0))
        w = Inches(img_w)
        h = int(w * aspect)
        if h > max_h:
            h = max_h
            w = int(h / aspect)
        left = Inches(13.333 - 0.5) - w
        pic = slide.shapes.add_picture(img_path, left, top, width=w, height=h)
        if image_caption:
            add_text(slide, left, top + pic.height + Inches(0.05), w, Inches(0.4),
                      image_caption, size=11, color=INK_MUTED, italic=True, align=PP_ALIGN.CENTER)
    return slide


# ============ SLIDE 1: TITLE ============
slide = add_slide()
add_rect(slide, 0, 0, SW, SH, ACCENT_DARK)
add_rect(slide, 0, Inches(4.3), SW, Inches(0.06), ACCENT_LIGHT)
add_text(slide, Inches(1), Inches(2.4), Inches(11.3), Inches(0.5), "PORTOFOLIO MACHINE LEARNING",
         size=16, color=ACCENT_LIGHT, bold=True)
add_text(slide, Inches(1), Inches(2.85), Inches(11.3), Inches(1.3),
         "Peta Level Bencana Gempa Indonesia", size=40, color=WHITE, bold=True)
add_text(slide, Inches(1), Inches(3.75), Inches(11.3), Inches(0.6),
         "Klasterisasi Tak Terawasi untuk Profil Risiko Gempa & Dashboard Interaktif",
         size=18, color=RGBColor(0xCD, 0xE2, 0xFB))
add_text(slide, Inches(1), Inches(4.6), Inches(11.3), Inches(0.4),
         "Data: Katalog BMKG (2008–2023) via Kaggle — kekavigi/earthquakes-in-indonesia",
         size=13, color=RGBColor(0xB7, 0xD3, 0xF6), italic=True)
add_text(slide, Inches(1), Inches(6.6), Inches(6), Inches(0.4), "wahyu@datalyst.id",
         size=13, color=WHITE)
add_text(slide, Inches(9.5), Inches(6.6), Inches(2.8), Inches(0.4), "10 Agustus 2026",
         size=13, color=WHITE, align=PP_ALIGN.RIGHT)

# ============ SLIDE 2: LATAR BELAKANG ============
content_slide(
    "LATAR BELAKANG", "Indonesia & Risiko Gempa Bumi",
    [
        "Indonesia berada di Ring of Fire — pertemuan 3 lempeng tektonik besar (Indo-Australia, Eurasia, Pasifik) — menjadikannya salah satu wilayah paling aktif secara seismik di dunia.",
        "BMKG mencatat puluhan ribu kejadian gempa per tahun, namun data yang tersedia ke publik umumnya berupa angka mentah (magnitude, kedalaman, lokasi) tanpa kategori tingkat bahaya yang siap pakai.",
        "Masyarakat, media, dan pemangku kepentingan butuh cara cepat memahami pola gempa: seberapa parah, dan di wilayah mana pola tersebut terkonsentrasi.",
        "Ketersediaan data terbuka (katalog BMKG 2008–2023 di Kaggle) membuka peluang untuk mengolahnya dengan pendekatan machine learning menjadi informasi yang lebih mudah dicerna.",
    ], 2,
)

# ============ SLIDE 3: TUJUAN ============
content_slide(
    "TUJUAN", "Tujuan Project",
    [
        "Melakukan eksplorasi data (EDA) menyeluruh terhadap katalog gempa Indonesia untuk memahami pola magnitude, kedalaman, dan sebaran wilayah.",
        "Mengelompokkan kejadian gempa ke dalam level bencana berdasarkan karakteristik fisiknya (magnitude & depth), memakai pendekatan unsupervised learning — bukan aturan manual yang subjektif.",
        "Menyajikan hasil analisis dalam dashboard interaktif yang mudah dipahami oleh audiens non-teknis.",
        "Sebagai portofolio praktik machine learning end-to-end: eksplorasi data, eksperimen model, evaluasi kritis, iterasi berdasar temuan, hingga deployment.",
    ], 3,
)

# ============ SLIDE 4: DATA ============
content_slide(
    "DATA", "Data & Sumber Data",
    [
        "Sumber: Kaggle “Earthquakes in Indonesia” (kekavigi) — kompilasi katalog resmi BMKG.",
        ("92.887 kejadian gempa, periode 1 Nov 2008 – 26 Jan 2023.", 1),
        ("Kolom utama: tanggal/waktu, latitude, longitude, depth (km), magnitude, wilayah (remark).", 1),
        "Magnitude rata-rata 3.59 (rentang 1.0–7.9) — mayoritas gempa kecil-menengah.",
        "Depth median 16km, dengan ekor panjang sampai 750km (zona subduksi dalam) — distribusi sangat skewed.",
        "Data bersih: tidak ada missing value pada kolom inti (tanggal, koordinat, depth, magnitude).",
    ], 4,
)

# ============ SLIDE 5: METODOLOGI ============
content_slide(
    "METODOLOGI", "Perjalanan Eksperimen: Dari Klasifikasi ke Clustering",
    [
        "Percobaan awal: klasifikasi supervised dengan label “risk_level” hasil aturan manual (ambang magnitude × depth).",
        ("Masalah: model tree-based (Random Forest, XGBoost) mencapai akurasi ~100% saat magnitude & depth dipakai sebagai fitur — bukan prediksi, tapi menghafal aturan yang kita buat sendiri.", 1),
        ("Saat magnitude & depth dibuang dari fitur, sinyal jauh lebih lemah (macro F1 0.65 vs baseline naif 0.22) — realistis tapi tidak memberi label bahaya yang berguna.", 1),
        "Keputusan: pivot ke unsupervised clustering — biarkan struktur data sendiri yang menentukan pengelompokan level bahaya, bukan aturan yang dipaksakan.",
        "Proses iteratif: rumus penentuan level juga direvisi setelah ditemukan anomali interpretasi (lihat slide Evaluasi).",
    ], 5,
)

# ============ SLIDE 6: MODELING ============
content_slide(
    "MODELING", "Clustering Pipeline",
    [
        "Fitur clustering: magnitude & depth (di-standardize). Lokasi (lat/lon) sengaja tidak dipakai membentuk cluster — hanya untuk visualisasi peta, supaya cluster murni mencerminkan tingkat keparahan fisik.",
        "Pemilihan jumlah cluster (k) memakai silhouette score, diuji k=2 sampai 7 → k=4 terbaik (silhouette ≈ 0.486).",
        "Perbandingan algoritma: K-Means vs Gaussian Mixture Model vs Agglomerative (Ward linkage), termasuk uji transformasi log1p(depth) untuk mengatasi skewness data.",
        "K-Means pada fitur mentah konsisten unggul di semua kombinasi yang diuji → dipertahankan sebagai model final.",
    ], 6, image="ppt_algo_comparison.png", image_caption="Silhouette score: K-Means vs GMM vs Agglomerative",
    bullet_width=6.6,
)

# ============ SLIDE 7: EVALUASI ============
content_slide(
    "EVALUASI", "Menentukan Level Bahaya secara Kritis",
    [
        "Rumus awal (selisih z-score magnitude vs depth) menghasilkan anomali: cluster gempa sangat dalam (~470km) mendapat level tinggi hanya karena magnitude rata-ratanya besar.",
        ("Masalahnya: z-score memperlakukan depth secara linear, padahal efek depth terhadap guncangan permukaan bersifat logaritmik (atenuasi gelombang seismik).", 1),
        "Diganti dengan proxy atenuasi intensitas seismik: severity = 1.5 × magnitude − 2.0 × log10(depth).",
        ("Hasilnya lebih sesuai domain: gempa dalam-tapi-kuat kini benar berlevel rendah, gempa dangkal-dan-kuat berlevel tertinggi.", 1),
    ], 7, image="ppt_profile_bubble.png", image_caption="Profil 4 level: magnitude vs depth (ukuran = jumlah kejadian)",
)

# ============ SLIDE 8: HASIL ============
content_slide(
    "HASIL", "Profil 4 Level Bencana yang Ditemukan",
    [
        ("Level 1 (1.6%) — deep-focus: magnitude besar (4.48) tapi depth 470km → guncangan permukaan lemah.", 0),
        ("Level 2 (12.5%) — menengah: magnitude 3.99, depth 161km.", 0),
        ("Level 3 (55.1%) — mayoritas kejadian: magnitude kecil (3.01), dangkal (23km).", 0),
        ("Level 4 (30.8%) — dangkal & kuat: magnitude 4.43, depth 28km → level paling berbahaya.", 0),
        "Insight utama: magnitude saja tidak cukup untuk menilai bahaya gempa — kedalaman sama pentingnya, dan pola ini ditemukan sendiri oleh data, bukan didikte aturan manual.",
    ], 8, image="ppt_geo_scatter.png", image_caption="Sebaran geografis gempa berdasarkan level bencana",
)

# ============ SLIDE 9: DASHBOARD ============
content_slide(
    "DELIVERABLE", "Dashboard Interaktif (Streamlit)",
    [
        "Peta geografis interaktif — titik gempa diwarnai gradasi biru sesuai level bencana, ukuran titik mengikuti magnitude.",
        "Filter dinamis: level bencana, rentang tahun, rentang magnitude, wilayah.",
        "Kartu profil tiap level dengan keterangan otomatis (kategori magnitude/depth + perkiraan kekuatan guncangan permukaan).",
        "Visualisasi pendukung: boxplot distribusi magnitude & depth per level, tren jumlah kejadian per tahun.",
        "Dibangun dengan Plotly + Streamlit; diuji headless (streamlit.testing.AppTest) untuk memastikan seluruh interaksi bebas error sebelum dirilis.",
    ], 9,
)

# ============ SLIDE 10: KESIMPULAN ============
slide = add_slide()
header(slide, "PENUTUP", "Kesimpulan, Keterbatasan & Pengembangan Lanjutan", 10)

col_w = Inches(4.0)
col_gap = Inches(0.25)
col_top = Inches(1.55)
col_h = Inches(5.3)
starts = [Inches(0.5), Inches(0.5) + col_w + col_gap, Inches(0.5) + 2 * (col_w + col_gap)]
headers = ["Kesimpulan", "Keterbatasan", "Pengembangan Lanjutan"]
bodies = [
    [
        "Clustering tak terawasi berhasil menemukan pengelompokan level bencana yang secara fisik masuk akal, tanpa aturan manual.",
        "Kedalaman (depth) memodulasi bahaya gempa sama signifikannya dengan magnitude — insight yang muncul sendiri dari data.",
        "Proses iteratif (evaluasi kritis → revisi metodologi) menghasilkan pipeline yang lebih defensible.",
    ],
    [
        "Level bencana bukan klasifikasi resmi BMKG/peringatan tsunami — tidak untuk keputusan mitigasi nyata.",
        "Katalog BMKG kemungkinan under-represent gempa kecil di tahun-tahun awal (jaringan sensor berkembang seiring waktu).",
        "severity_proxy adalah simplifikasi, bukan ground motion prediction equation terkalibrasi.",
        "Data & kredit: Kaggle (kekavigi), katalog asli BMKG.",
    ],
    [
        "Model prediksi profil risiko wilayah tanpa data leakage (lokasi & waktu saja) — uji awal: macro F1 0.65 vs baseline naif 0.22.",
        "Forecasting time-series frekuensi gempa per wilayah.",
        "Validasi severity_proxy dengan data guncangan riil (MMI/felt reports) atau mekanisme fokal.",
        "Integrasi data USGS untuk cross-check, dan deploy dashboard ke Streamlit Cloud.",
    ],
]
for start, htext, body in zip(starts, headers, bodies):
    add_rect(slide, start, col_top, col_w, Inches(0.5), ACCENT)
    add_text(slide, start, col_top, col_w, Inches(0.5), htext, size=16, color=WHITE, bold=True,
              align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    add_bullets(slide, start, col_top + Inches(0.65), col_w, col_h, body, size=13, spacing=10)

add_rect(slide, 0, Inches(7.05), SW, Inches(0.02), GRID)
add_text(slide, Inches(0.5), Inches(7.1), Inches(8), Inches(0.35),
         "Terima kasih — wahyu@datalyst.id", size=12, color=INK_MUTED)

prs.save("reports/project_overview.pptx")
print("saved reports/project_overview.pptx")
