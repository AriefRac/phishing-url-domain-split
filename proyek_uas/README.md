# Deteksi URL Phishing pada Domain yang Tidak Terlihat

Proyek UAS Pembelajaran Mesin
Muhamad Arief Rachmatullah, NIM 241730035, kelas 5 INF A

Proyek ini membangun dan mengevaluasi pipeline klasifikasi URL phishing pada dataset publik PhiUSIIL.
Ada dua notebook utama:

- [Notebook P14](notebooks/241730035_Muhamad_Arief_Rachmatullah_P14_TugasML.ipynb): seluruh eksperimen, dari protokol
  sampai evaluasi final. Semua angka di README ini disalin dari outputnya.
- [Notebook UAS](notebooks/241730035_Muhamad_Arief_Rachmatullah_UAS_Pembelajaran_Mesin.ipynb): bukti untuk artikel.
  Notebook ini memakai keputusan P14, menghitung ulang angka artikel, dan memetakan setiap klaim ke buktinya.

## 1. Rumusan proyek

| Butir | Isi |
|---|---|
| Tujuan | Memberi probabilitas phishing untuk setiap URL agar analis keamanan memeriksa URL berisiko lebih dulu. Untuk artikel UAS, proyek ini juga mengukur seberapa besar kinerja bergantung pada fitur jalan pintas. |
| Unit analisis | Satu URL beserta fitur alamat dan isi halamannya saat dikumpulkan penyusun dataset |
| Target | `phishing` = 1 bila label asli PhiUSIIL = 0 (pada data asli, 1 = sah dan 0 = phishing) |
| Fitur | 49 fitur numerik: 21 dihitung dari string URL dan 28 dari isi halaman. Tidak dipakai: `URLSimilarityIndex` (dibentuk dari daftar yang sama dengan sumber label) dan kolom teks (`FILENAME`, `URL`, `Domain`, `TLD`, `Title`). `Domain` hanya dipakai untuk membentuk kelompok split. |
| Pengguna | Analis keamanan yang menerima URL mencurigakan dari laporan pengguna dan penyaring email |
| Keputusan yang dibantu | Urutan pemeriksaan URL. Keputusan memblokir tetap di tangan analis. |
| Biaya galat | Phishing terlewat (FN) dihargai lima kali alarm palsu (FP). Ini asumsi skenario dari P11, bukan biaya nyata. |
| Pertanyaan riset | Seberapa besar kinerja pada domain yang tidak terlihat bergantung pada fitur jalan pintas (`IsHTTPS` dan fitur halaman), dan apakah model non-linear tetap unggul atas regresi logistik ketika fitur itu dibuang? |

## 2. Hasil utama

Baseline dan empat model memakai split, pipeline, fold, metrik, dan anggaran tuning yang sama (3 konfigurasi per model).
F1 CV adalah rata-rata ± simpangan baku 15 skor (CV 5-fold per domain di train × seed 42, 43, 44).
Test berisi 46.729 URL dari hostname yang tidak ada di train. Di P14, test dinilai satu kali setelah semua keputusan
dikunci, tetapi test yang sama sudah pernah dibuka di P09 dan P12 (lihat bagian 6).

| Model (kondisi Lengkap) | Konfigurasi terpilih | F1 CV | Ambang | F1 test | FP | FN | Biaya test (FP + 5 × FN) |
|---|---|---|---:|---:|---:|---:|---:|
| Dummy (selalu phishing) | konstan | 0.60069 ± 0.00802 | 0.5 | 0.59426 | 26975 | 0 | 26975 |
| Regresi logistik | C=1.0 | 0.99913 ± 0.00014 | 0.25 | 0.99891 | 30 | 13 | 95 |
| Pohon keputusan | max_depth=16 | 0.99850 ± 0.00040 | 0.25 | 0.99873 | 24 | 26 | 154 |
| **HistGradientBoosting (final)** | max_leaf_nodes=15 | **0.99990 ± 0.00008** | 0.25 | **0.99990** | **2** | **2** | **12** |
| MLP | hidden_layer_sizes=(8,) | 0.99963 ± 0.00014 | 0.35 | 0.99949 | 16 | 4 | 36 |

Sumber: notebook bagian 11, [`outputs/hasil_test.csv`](outputs/hasil_test.csv), dan [`reports/tables/tabel_artikel.csv`](reports/tables/tabel_artikel.csv).

- **Rekomendasi:** HistGradientBoosting (`max_leaf_nodes=15`, ambang 0.25) layak dipakai untuk menyusun antrean analis bila URL berasal dari sumber yang mirip PhiUSIIL. Model ini tidak layak untuk memblokir otomatis. Tiga bukti mendukung rekomendasi ini:
  1. Model ini terbaik di CV dan di test, dan urutan model sama di keduanya.
  2. Uji McNemar terhadap regresi logistik memberi p = 8.655e-10. Pada test, hanya model final yang salah pada 3 URL, sedangkan hanya regresi logistik yang salah pada 42 URL.
  3. Urutan model bertahan pada dua skema CV yang lebih ketat: per domain induk dan per vektor fitur kembar.

  Analisis kesalahan memberi alasan untuk tidak memblokir otomatis. Kedua FN model final adalah phishing ber-HTTPS dengan halaman lengkap (`LineOfCode` 213 dan 149), yaitu jenis phishing yang paling mirip situs sah.
- **Ketergantungan pada jalan pintas:** tanpa `IsHTTPS` dan fitur halaman (20 fitur URL), F1 CV semua kandidat masih di atas 0.99. Namun galat test HistGradientBoosting naik dari 4 menjadi 196. Pada kondisi itu MLP membuat galat paling sedikit (112), sedangkan PR-AUC tertinggi tetap milik HistGradientBoosting (0.99931).
- **Hasil yang tidak mendukung dugaan awal** dijelaskan di notebook (sesudah bagian 13). Di antaranya: MLP, kandidat utama P13, kalah dari HistGradientBoosting.

## 3. Struktur folder

```
.
├── README.md                 dokumen ini
├── requirements.txt          versi Python dan pustaka
├── jalankan.py               menjalankan notebook P14 atau UAS dari sel pertama
├── data/
│   ├── README.md             cara memperoleh data, lisensi, dan isi data
│   ├── source.json           sumber, lisensi, dan SHA-256 berkas resmi
│   ├── data_dictionary.xlsx  arti, tipe, rentang, dan pemakaian setiap kolom
│   └── raw/                  CSV PhiUSIIL (tidak ikut di zip; diunduh otomatis)
├── notebooks/
│   ├── 241730035_Muhamad_Arief_Rachmatullah_P14_TugasML.ipynb             eksperimen (sumber semua angka)
│   ├── 241730035_Muhamad_Arief_Rachmatullah_UAS_Pembelajaran_Mesin.ipynb  notebook UAS (bukti artikel)
│   └── eksplorasi/           notebook tahap P09–P13 (hanya di repositori, tidak ikut di zip UAS; lihat bagian 6)
├── src/
│   ├── phishing_uas.py       pengambilan data, daftar fitur, split per domain, dan pembuat pipeline
│   └── buat_kamus_data.py    pembuat data_dictionary.xlsx (perlu openpyxl; tidak dipakai notebook)
├── outputs/                  dibuat ulang setiap kali notebook P14 dijalankan; dibaca oleh notebook UAS
│   ├── protokol.json         protokol beku, SHA-256-nya, versi pustaka, dan seed
│   ├── log_cv.csv            780 skor fold (4 kondisi × 13 konfigurasi × 3 seed × 5 fold)
│   ├── terkunci.json         konfigurasi dan ambang 17 pipeline yang dinilai di test
│   └── hasil_test.csv        metrik test semua pipeline terkunci
└── reports/
    ├── figures/              Gambar 1 (F1 CV per kondisi fitur), Gambar 2 (ambang dan matriks konfusi)
    ├── tables/               tabel_artikel.csv
    ├── model_card.md         model card lengkap
    └── draf_metode_hasil.md  draf bagian Metode dan Hasil artikel UAS
```

`outputs/`, `reports/figures/`, dan `reports/tables/` ditulis oleh notebook P14. `reports/model_card.md` dan
`reports/draf_metode_hasil.md` ditulis tangan dari output notebook.

## 4. Data

Dataset: PhiUSIIL Phishing URL (UCI id 967), Prasad & Chandra (2024), lisensi CC BY 4.0. CSV-nya (56,9 MB) tidak
disertakan di zip. Bila `data/raw/` kosong, notebook mengunduh ZIP resmi dari UCI dan menolak berkas yang
SHA-256-nya berbeda dari versi resmi. Cara unduh manual, isi data, dan catatan privasi ada di
[`data/README.md`](data/README.md). Data tidak diubah.

## 5. Menjalankan ulang

Kebutuhan: Python 3.13 dan koneksi internet untuk unduhan data pertama. Diuji di Windows 11 (16 CPU logis).
Dari akar proyek:

```
python -m venv .venv
.venv\Scripts\activate            (Windows; di Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
python jalankan.py uas            (notebook UAS, sekitar 4–17 menit)
python jalankan.py                (notebook P14, semua eksperimen, 18–44 menit)
```

Kedua notebook dapat dijalankan terpisah. Notebook UAS memerlukan isi `outputs/`, yang sudah disertakan.

`jalankan.py` menjalankan notebook dari sel pertama dengan `nbclient` (tanpa batas waktu per sel), menyimpan
outputnya di berkas yang sama, lalu mencetak daftar sel yang error dan tiga sidik di bawah. Cara lain: buka
notebook di Jupyter (direktori kerja = `notebooks/`) dan pilih *Run All*. Lama eksekusi bergantung pada beban mesin. Di
laptop penulis, eksekusi penuh notebook P14 memakan sekitar 18 menit pada eksekusi pertama dan sekitar 44 menit pada eksekusi
ulang di lingkungan baru. Bagian terlama adalah CV di bagian 11 (2430.4 s pada eksekusi yang tersimpan).

**Yang harus sama saat diulang:** semua skor, konfigurasi terpilih, ambang, dan isi tabel, serta tiga sidik yang dicetak:

| Sidik | Nilai (16 karakter awal) | Arti |
|---|---|---|
| SHA-256 indeks test | `5d8fe617377db663` | Test sama dengan P09–P13 |
| SHA-256 protokol | `b063fae4d690fb29` | Aturan eksperimen tidak berubah |
| SHA-256 prediksi final | `4b9d3b11ed4514e5` | Prediksi pipeline final di test sama persis |

Yang boleh berbeda hanya angka waktu (detik).

**Tanpa state tersembunyi.** Notebook P14 dijalankan berurutan dari atas ke bawah. Notebook itu tidak membaca berkas
selain CSV data, dan semua isi `outputs/` dan `reports/figures|tables/` ditulis ulang. Seed 42 dipakai untuk
`random`, NumPy, dan semua estimator. CV diulang dengan seed 42, 43, dan 44. `src/phishing_uas.py` hanya berisi
fungsi tanpa state. Pemeriksaan ini sudah dijalankan: lingkungan baru dipasang dari `requirements.txt`, data
diunduh ulang dari UCI, lalu `python jalankan.py` dijalankan. Hasilnya tanpa error atau stderr, dan ketiga sidik
sama dengan eksekusi sebelumnya.

**Catatan versi.** numpy 2.4.0 sudah ditarik (*yanked*) dari PyPI. `pip` tetap memasang versi yang dikunci
persis itu, dengan peringatan. Versi ini sengaja dipertahankan karena dipakai saat hasil dibuat. Versi pustaka
lain dapat mengubah angka pada digit kecil, terutama pada HistGradientBoosting dan MLP.

## 6. Riwayat proyek dan notebook eksplorasi

Notebook tahap sebelumnya ada di repositori, di folder
[`notebooks/eksplorasi/`](https://github.com/AriefRac/phishing-url-domain-split/tree/main/proyek_uas/notebooks/eksplorasi).
Folder itu tidak disertakan di zip UAS, sesuai komentar dosen pada P14. Isinya disalin apa adanya beserta outputnya dan
tidak diperlukan untuk mereproduksi hasil final. Notebook-notebook itu ditulis untuk folder kuliah yang
menyimpan data di `data_phishing/`, jadi bila dijalankan dari folder ini, sel datanya akan mengunduh ulang CSV
ke `data_phishing/` di samping notebook.

| Tahap | Isi | Keputusan yang dibawa ke P14 |
|---|---|---|
| P09 | Regresi logistik ± PCA | Test per domain 20% dibentuk dan **dibuka pertama kali** |
| P10 | Strategi validasi | CV 5-fold per domain di train. Split acak tidak tampak optimistis untuk regresi logistik, tetapi meremehkan galat pohon keputusan pada URL dari domain berulang |
| P11 | Ambang dari probabilitas OOF | Skenario biaya FP : FN = 1 : 5. Catatan audit: teks Interpretasi sel 23 berasal dari eksekusi lama (ambang 0,20); angka yang berlaku ada di output sel 22 (ambang 0,30) |
| P12 | Tuning pohon keputusan | Aturan "paling sederhana dalam 1 sb"; test **dibuka kedua kali** |
| P13 | MLP vs baseline | MLP (8,) menjadi kandidat sementara; test tidak dibuka |
| P14 | Proyek end-to-end | Protokol beku, ablation, dan sensitivitas split; test **dibuka ketiga kali** sebagai evaluasi final |

Notebook UAS memakai ulang pipeline dan ambang P14 tanpa memilih ulang model, fitur, atau ambang. Prediksi test di
notebook itu mengulang evaluasi P14 dengan konfigurasi yang sama (sidik prediksinya sama), jadi bukan pembukaan baru.

## 7. Checklist P14

1. **Dapat berjalan dari awal tanpa state tersembunyi?** Ya. Lihat bagian 5: notebook dijalankan di
   lingkungan baru dengan data yang diunduh ulang, dan ketiga sidik sama.
2. **Seluruh preprocessing di dalam pipeline?** Ya. Pemilihan kolom (`ColumnTransformer`), penskalaan
   (`StandardScaler`, untuk regresi logistik dan MLP), dan model berada dalam satu `Pipeline` yang dilatih ulang di
   setiap fold. Di luar pipeline hanya ada pembentukan target dan daftar kolom, dan keduanya tidak belajar dari data.
3. **Hasil negatif tetap dilaporkan?** Ya. MLP kalah dari HistGradientBoosting. Tanpa fitur jalan pintas, galat
   naik berlipat. Pohon keputusan tidak stabil pada split per domain induk (0.99165 ± 0.01267). F1 regresi logistik
   pada ambang terkunci (0.99891) lebih rendah daripada pada ambang 0.5 (0.99916).
4. **Rekomendasi didukung minimal tiga bukti?** Ya. Lihat bagian 2: tabel CV dan test, uji McNemar,
   sensitivitas split, dan analisis kesalahan.
5. **README cukup untuk menjalankan ulang?** README ini, `data/README.md`, dan `requirements.txt` sudah
   dipakai untuk eksekusi ulang di lingkungan baru (bagian 5).

## 8. Sumber, kode adaptasi, dan bantuan AI

- **Data:** Prasad, A., & Chandra, S. (2024). PhiUSIIL: A diverse security profile empowered phishing URL
  detection framework based on similarity index and incremental learning. *Computers & Security*, 136, 103545.
  https://doi.org/10.1016/j.cose.2023.103545. Data di UCI Machine Learning Repository, id 967, CC BY 4.0.
- **Kode:** ditulis untuk proyek ini dengan scikit-learn (`Pipeline`, `ColumnTransformer`, `cross_validate`,
  `HistGradientBoostingClassifier`, `MLPClassifier`) dan `scipy.stats.binomtest` untuk uji McNemar eksak.
  Pembagian per domain, pemeriksaan hash, konfigurasi MLP, dan skenario biaya diadaptasi dari notebook P09–P13
  proyek ini.
- **Bantuan AI:** Claude (Anthropic, Claude Code) membantu merancang protokol, menulis kode, menjalankan
  eksperimen, menyusun struktur proyek, dan menulis draf teks, termasuk README, model card, dan draf
  Metode–Hasil. Cara verifikasinya: eksekusi ulang dari awal, sidik SHA-256, `assert` di notebook, replikasi
  angka P11–P13, dan pencocokan setiap angka di teks dengan output notebook. Rinciannya ada di notebook bagian 15.
- **Tidak ada** data pribadi, token, kata sandi, atau kredensial di folder ini.
