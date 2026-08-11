# Peta Level Bencana Gempa Indonesia

Portofolio machine learning: mengelompokkan ~93.000 kejadian gempa di Indonesia
(2008–2023) ke dalam **level bencana** memakai *unsupervised clustering*, lalu
divisualisasikan sebagai peta interaktif dengan **Streamlit**.

Data: [Earthquakes in Indonesia — Kaggle](https://www.kaggle.com/datasets/kekavigi/earthquakes-in-indonesia)
(katalog BMKG).

## Kenapa clustering, bukan klasifikasi?

Percobaan awal memakai label "risk_level" hasil rule manual (ambang magnitude x
depth), lalu diklasifikasi dengan model supervised. Hasilnya bermasalah:

- Kalau magnitude & depth dipakai sebagai fitur, model tree-based (Random
  Forest, XGBoost) mendekati akurasi 100% — bukan karena model pintar
  memprediksi, tapi karena **label memang fungsi deterministik dari fitur itu
  sendiri**, jadi modelnya cuma menghafal ambang batas yang kita buat sendiri.
- Kalau magnitude & depth dibuang dari fitur (dipakai lokasi & waktu saja),
  hasilnya jauh lebih jujur (Random Forest macro F1 0.65 vs baseline naif
  0.22) tapi tetap terasa seperti tugas prediksi yang dipaksakan, karena tidak
  ada target "nyata" yang tersedia di data.

Alih-alih memaksakan aturan level bahaya secara manual, pendekatan yang lebih
jujur adalah membiarkan **struktur data sendiri yang menentukan
pengelompokan** — itulah kenapa proyek ini beralih ke clustering.

## Metodologi

1. **Fitur clustering**: `magnitude` dan `depth` (di-*standardize*). Lokasi
   (lat/lon) sengaja **tidak** dipakai untuk membentuk cluster, supaya cluster
   mencerminkan tingkat keparahan fisik gempa, bukan sekadar wilayah asal.
2. **Pemilihan k**: K-Means dicoba untuk k=2..7, dipilih lewat *silhouette
   score*. Hasil terbaik **k=4** (silhouette 0.481).
3. **Pemilihan algoritma**: dibandingkan juga dengan Gaussian Mixture Model
   dan Agglomerative (Ward) clustering, serta versi `depth` yang di-log1p
   untuk atasi skewness (median 16km, ekor sampai 750km) — lihat
   `src/clustering_experiments.py`. KMeans pada fitur mentah tetap
   memberi silhouette tertinggi (0.486 di k=4) sehingga dipertahankan.
4. **Pemberian level**: awalnya level diurutkan pakai selisih z-score
   `z(magnitude) − z(depth)`, tapi ini memperlakukan depth secara linear —
   padahal efek depth terhadap guncangan **permukaan** itu sifatnya
   logaritmik (atenuasi gelombang seismik). Sekarang dipakai proxy yang
   terinspirasi bentuk umum persamaan atenuasi intensitas seismik:

   ```
   severity_proxy = 1.5 × magnitude − 2.0 × log10(depth_km)
   ```

   (simplifikasi untuk kebutuhan portofolio, bukan ground motion prediction
   equation terkalibrasi). Cluster diurutkan Level 1 (severity_proxy
   terendah) sampai Level 4 (tertinggi).

### Profil cluster yang ditemukan

| Level | Rata-rata Magnitude | Rata-rata Depth (km) | severity_proxy | Jumlah | % |
|---|---|---|---|---|---|
| Level 1 | 4.48 | 470.7 | 1.37 | 1.484 | 1.6% |
| Level 2 | 3.99 | 160.9 | 1.58 | 11.611 | 12.5% |
| Level 3 | 3.01 | 23.3 | 1.78 | 51.195 | 55.1% |
| Level 4 | 4.43 | 27.7 | 3.75 | 28.597 | 30.8% |

**Insight utama**: Level 1 punya rata-rata magnitude **tertinggi** dari semua
cluster (4.48) tapi levelnya justru paling rendah — karena ini kelompok gempa
*deep-focus* (rata-rata 470km, kemungkinan besar dari zona subduksi dalam di
sekitar Laut Banda/Flores). Pada kedalaman segitu, gelombang seismik sudah
teratenuasi drastis sebelum sampai permukaan, sehingga guncangan yang benar-benar
dirasakan justru lemah — pola yang dikenal dalam seismologi. Sebaliknya Level 4
(magnitude mirip, 4.43, tapi cuma 28km) menghasilkan guncangan permukaan jauh
lebih kuat, sehingga wajar berada di level tertinggi. Pasangan Level 2 vs Level 3
lebih tipis bedanya (mag lebih besar tapi depth ~7x lebih dalam), menunjukkan
trade-off magnitude vs depth yang memang nyata di data, bukan cuma didikte
aturan manual.

## Aplikasi Streamlit

`app.py` menampilkan:

- **Peta geografis interaktif** — tiap titik gempa diwarnai gradasi biru
  sesuai level bencana (makin gelap = makin parah), ukuran titik mengikuti
  magnitude.
- Filter: level bencana, rentang tahun, rentang magnitude, wilayah.
- Tabel profil tiap level, boxplot distribusi magnitude per level, dan tren
  jumlah kejadian per tahun per level.

### Menjalankan

```bash
pip install -r requirements.txt
python src/clustering.py       # hasilkan data/processed/gempa_clustered.csv
streamlit run app.py
```

## Struktur project

```
data/
  raw/                  # hasil download Kaggle (katalog_gempa.csv, dll)
  processed/
    gempa_clustered.csv # dataset final + cluster_level untuk app
src/
  clustering.py            # pipeline K-Means + pemilihan k + pemberian level
  clustering_experiments.py # perbandingan algoritma (KMeans/GMM/Agglomerative) & transformasi depth
  palette.py               # palet warna sequential (biru) untuk visualisasi
  label.py, build_features.py,
  train_baseline.py, train_no_leakage.py  # eksperimen klasifikasi awal (lihat catatan di atas)
  test_app.py              # smoke test headless untuk app.py (streamlit.testing)
app.py                    # aplikasi Streamlit utama
requirements.txt
```

## Keterbatasan

- Level bencana adalah hasil clustering tak terawasi, **bukan** klasifikasi
  resmi BMKG/tsunami-warning — jangan dipakai untuk keputusan mitigasi nyata.
- Katalog BMKG kemungkinan under-represent gempa kecil di tahun-tahun awal
  (jaringan sensor makin lengkap seiring waktu), sehingga tren jumlah per
  tahun perlu dibaca hati-hati.
- k=4 dipilih murni lewat silhouette score pada fitur mag+depth; jumlah
  cluster bisa berubah kalau fitur clustering diperluas (mis. ditambah
  data mekanisme fokal atau histori kegempaan wilayah).
