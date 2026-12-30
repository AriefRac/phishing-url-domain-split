# Model card: penyaring antrean URL phishing (HistGradientBoosting, P14)

| Butir | Isi |
|---|---|
| Pemilik | Muhamad Arief Rachmatullah (241730035), proyek UAS Pembelajaran Mesin |
| Versi | Pipeline final P14, dikunci pada 10 Desember 2026 |
| Pipeline | `ColumnTransformer` (memilih 49 fitur) → `HistGradientBoostingClassifier(max_leaf_nodes=15, max_iter=100, learning_rate=0.1, early_stopping=False, random_state=42)` |
| Ambang keputusan | 0.25: URL dengan probabilitas phishing ≥ 0.25 masuk antrean prioritas |
| Sidik | Protokol `b063fae4d690fb29`, indeks test `5d8fe617377db663`, prediksi final `4b9d3b11ed4514e5` (16 karakter awal SHA-256) |
| Sumber angka | Notebook final `notebooks/241730035_Muhamad_Arief_Rachmatullah_P14_TugasML.ipynb`; berkas di `outputs/` |

## 1. Tujuan dan ruang lingkup

Model memberi probabilitas phishing untuk setiap URL yang dilaporkan, agar analis keamanan memeriksa URL
berisiko lebih dulu. Model ini **menyusun antrean**, bukan memutuskan blokir. Ruang lingkupnya URL yang
halamannya sudah diunduh, karena 28 dari 49 fitur dihitung dari isi halaman.

## 2. Data: sumber, lisensi, karakteristik, dan keterbatasan

- **Sumber dan lisensi.** PhiUSIIL Phishing URL (UCI id 967), Prasad & Chandra (2024), CC BY 4.0. CSV dicek dengan
  SHA-256 versi resmi dan tidak diubah.
- **Karakteristik.** 235.795 URL. Label asli: 134.850 sah dan 100.945 phishing (proporsi phishing 0.4281). Fitur
  yang dipakai: 49 kolom numerik, terdiri atas 21 fitur string URL dan 28 fitur halaman. Train 189.066 URL; test
  46.729 URL dari hostname yang tidak ada di train.
- **Keterbatasan.**
  - Data memuat jejak pengumpulan. Semua 107.875 URL sah di train ber-HTTPS, sehingga `IsHTTPS = 0` hanya muncul
    pada phishing. Semua 50.161 halaman kecil (`LineOfCode` ≤ 20) di train adalah phishing.
  - Tidak ada kolom waktu, jadi model tidak pernah dinilai pada phishing yang muncul setelah data dikumpulkan.
  - Ada 264 URL test (0.565%) yang vektor 49 fiturnya identik dengan URL train dari host lain.
  - Cara penyusun menghitung `TLDLegitimateProb` dan `URLCharProb` belum diverifikasi. Kedua fitur ini mungkin
    membawa jejak daftar sumber URL sah.

## 3. Pengguna dan konteks penggunaan

Penggunanya analis keamanan sebuah organisasi yang menerima URL mencurigakan dari laporan pengguna dan
penyaring email. Analis memeriksa URL berprioritas lebih dulu, dan keputusan memblokir tetap di tangan mereka.
Model ini dimaksudkan untuk URL yang sumbernya mirip PhiUSIIL.

## 4. Model, preprocessing, validasi, dan metrik

- **Preprocessing.** Pembentukan target (`phishing` = 1 bila label asli 0) dan pemilihan 49 kolom numerik.
  `URLSimilarityIndex` dan kolom teks dibuang. Pemilihan kolom berada di dalam `Pipeline`. HistGradientBoosting
  tidak memerlukan penskalaan. Penskalaan hanya dipakai pada regresi logistik dan MLP, juga di dalam `Pipeline`.
- **Validasi.** CV 5-fold per domain di train, diulang dengan seed 42, 43, dan 44 (15 skor per kandidat). Setiap
  model diberi tiga konfigurasi. Aturan pemilihan: konfigurasi atau model paling sederhana dengan F1 ≥ F1 terbaik −
  sb terbaik. Ambang dipilih dari probabilitas out-of-fold seed 42 dengan meminimalkan FP + 5 × FN. Di P14,
  test dinilai satu kali setelah semua keputusan dikunci. Test yang sama sudah pernah dibuka di P09 dan P12, dan hasil
  P12 sudah diketahui saat protokol P14 ditulis.
- **Metrik.** F1 kelas phishing untuk pemilihan. Biaya FP + 5 × FN, precision, recall, spesifisitas, PR-AUC, dan
  ROC-AUC untuk evaluasi.

| Hasil | Nilai |
|---|---|
| F1 CV (15 skor, train) | 0.99990 ± 0.00008 |
| Biaya OOF seed 42 pada ambang 0.25 | 50 (FP 5, FN 9); pada ambang 0.5: 83 |
| Test (46.729 URL, ambang 0.25) | F1 0.99990, precision 0.99990, recall 0.99990, spesifisitas 0.99993 |
| Galat test | FP 2, FN 2, biaya 12; PR-AUC 1.00000 dan ROC-AUC 1.00000 setelah pembulatan |
| Pembanding: regresi logistik di test | FP 30, FN 13, biaya 95; McNemar eksak p = 8.655e-10 |
| Tanpa fitur jalan pintas (20 fitur URL; HistGradientBoosting dilatih ulang, konfigurasi terpilih max_leaf_nodes=63) | F1 CV 0.99621; galat test 196 (FP 107, FN 89) |

## 5. Kelompok atau kondisi yang berisiko dirugikan

- **Penerima phishing ber-HTTPS berhalaman lengkap.** Kedua FN pipeline final di test berasal dari kelompok ini
  (`LineOfCode` 213 dan 149). Laju FN pada phishing ber-HTTPS 2/9306, sedangkan pada phishing tanpa HTTPS 0/10448.
  Bila penyerang makin sering memakai HTTPS dan halaman lengkap, recall dapat turun.
- **Pemilik situs sah yang halamannya tidak lazim.** Satu URL sah di test diberi probabilitas phishing 0.9958.
  Bila analis mengikuti skor tanpa memeriksa, situs seperti ini dapat terblokir keliru.
- **URL dari sumber atau periode lain.** Bila URL tidak berasal dari sumber yang mirip PhiUSIIL, kinerja belum
  terukur. Ketergantungan pada fitur jalan pintas dapat membuat galat naik tajam.

## 6. Batas penggunaan: kapan model tidak boleh digunakan

- Untuk memblokir otomatis tanpa pemeriksaan manusia.
- Untuk menilai reputasi atau niat pemilik situs.
- Pada URL yang halamannya tidak dapat diunduh. Pipeline final memakai fitur halaman. Untuk kondisi "URL saja",
  pipeline lain telah dinilai (MLP paling sedikit galatnya, 115 pada test dengan 21 fitur URL), tetapi pipeline itu bukan model ini.
- Pada aliran URL dari sumber, negara, atau periode lain sebelum divalidasi ulang dengan data berlabel dari sumber
  itu.
- Sebagai bukti bahwa sebuah URL aman. Skor rendah hanya berarti URL itu tidak diprioritaskan.

## 7. Potensi bias, risiko etika, privasi, dan penyalahgunaan

- **Bias data.** Label dan fitur berasal dari cara penyusun dataset mengumpulkan URL sah dan phishing. Model dapat
  "mengenali cara pengumpulan", bukan phishing itu sendiri. Ablation menunjukkan ketergantungan ini: galat test naik
  dari 4 menjadi 196 bila `IsHTTPS` dan fitur halaman dibuang.
- **Etika.** FP berdampak pada pemilik situs sah, dan FN berdampak pada pengguna yang tertipu. Bobot 1 : 5 hanya
  asumsi skenario. Organisasi pengguna perlu menetapkan bobotnya sendiri dan menguji ulang ambangnya.
- **Privasi.** URL dapat memuat token, nomor sesi, atau alamat email di parameternya. Simpan fitur yang diperlukan
  model, bukan URL mentah, dan batasi masa simpan log. Proyek ini tidak menampilkan URL mentah.
- **Penyalahgunaan.** Bila skor dapat diakses publik, penyerang dapat menguji variasi URL dan halaman sampai lolos.
  Skor sebaiknya hanya tersedia bagi analis internal. Model juga tidak boleh dipakai untuk menyensor situs sah.

## 8. Rencana pemantauan dan pembaruan

Rencana ini belum pernah diuji pada aliran URL nyata.

- **Yang dicatat.** Probabilitas, keputusan antrean, dan hasil pemeriksaan analis untuk setiap URL, beserta versi
  pipeline (sidik protokol).
- **Kinerja.** Hitung precision antrean dari hasil pemeriksaan analis. FN tidak terlihat dari antrean, jadi periksa
  juga sampel acak URL yang tidak diprioritaskan. Bandingkan biaya FP + 5 × FN per URL dengan acuan test (biaya 12
  dari 46.729 URL).
- **Pergeseran data.** Pantau proporsi `IsHTTPS = 1` dan halaman kecil (`LineOfCode` ≤ 20) pada phishing yang
  terkonfirmasi, serta sebaran probabilitas. Pada train, `IsHTTPS = 0` dan halaman kecil hanya muncul pada phishing.
  Bila pola ini berubah, fitur jalan pintas kehilangan daya pisahnya.
- **Pemicu pembaruan.** Biaya galat naik dari acuan, recall pada phishing ber-HTTPS berhalaman lengkap turun, atau
  pola URL masuk bergeser.
- **Cara memperbarui.** Latih ulang dengan protokol yang sama (`src/phishing_uas.py` dan notebook final), dengan
  test baru dari periode atau sumber yang belum pernah dilihat. Model lama tetap dipakai sampai model baru lolos
  evaluasi. Catat sidik protokol dan prediksi setiap versi.
- **Penghentian.** Hentikan model bila tidak dapat divalidasi pada data berlabel dari sumber pemakaian, atau bila
  analis tidak lagi dapat memeriksa antreannya.
