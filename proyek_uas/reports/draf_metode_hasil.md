# Draf bagian Metode dan Hasil artikel UAS

> **Draf lama dari P14, disimpan sebagai arsip.** Jurnal sasaran sekarang JATI (ITN Malang), bukan J-ICOM. Isi artikel yang
> berlaku mengikuti naskah JATI, dan buktinya ada di notebook UAS.

Draf ini ditulis dalam bahasa Indonesia, mengikuti bahasa tugas. Bahasa, templat, dan gaya sitasinya perlu
disesuaikan dengan jurnal sasaran; status SINTA dan ketentuan J-ICOM perlu diverifikasi. Semua angka berasal dari
output notebook final `notebooks/241730035_Muhamad_Arief_Rachmatullah_P14_TugasML.ipynb`. Setiap paragraf menyebut
partisi asal angkanya: CV di train, OOF di train, atau test.

---

## Metode

### Dataset

Penelitian ini memakai PhiUSIIL Phishing URL dataset [1] dari UCI Machine Learning Repository (id 967, lisensi
CC BY 4.0). Dataset berisi 235.795 URL: 134.850 sah dan 100.945 phishing (proporsi phishing 0,4281). Integritas
berkas diperiksa dengan SHA-256 versi resmi. Kelas positif adalah phishing. Fitur yang dipakai adalah 49 kolom
numerik: 21 dihitung dari string URL (misalnya panjang URL, komposisi karakter, jumlah subdomain, dan `IsHTTPS`)
dan 28 dari isi halaman (misalnya jumlah baris kode, judul, form, kolom kata sandi, dan jumlah tautan).
`URLSimilarityIndex` dikeluarkan karena dibentuk dari daftar yang sama dengan sumber label. Kolom teks (`URL`,
`Domain`, `TLD`, `Title`, `FILENAME`) juga tidak dipakai sebagai fitur. Dataset tidak memiliki kolom waktu.

Audit awal pada train menemukan dua pola yang dapat menjadi jalan pintas (*shortcut*). Pertama, semua 107.875 URL
sah ber-HTTPS, sehingga `IsHTTPS = 0` hanya muncul pada phishing (40.808 URL). Kedua, semua 50.161 halaman dengan
`LineOfCode` ≤ 20 adalah phishing. Tidak ada nilai hilang, dan tidak ada vektor fitur train yang muncul dengan dua
label berbeda.

### Pembagian data dan skema validasi

Data dibagi per *hostname* (kolom `Domain`) agar evaluasi meniru kondisi saat model menilai URL dari host yang
belum pernah dilihat. Domain unik distratifikasi menurut label mayoritasnya, lalu dibagi lima. Fold pertama
(seed 42) menjadi test: 46.729 URL, 19.754 di antaranya phishing. Sisanya, 189.066 URL dari 176.068 domain, menjadi
train. Di dalam train, model dinilai dengan CV 5-fold per domain yang diulang dengan seed 42, 43, dan 44, sehingga
setiap kandidat memperoleh 15 skor. Seed mengubah pembagian fold sekaligus inisialisasi model. Pemisahan
hostname antara train, test, dan antar-fold diperiksa dengan `assert`.

Pemisahan per hostname belum tentu memisahkan layanan. Sebanyak 14.300 URL test (30,6%) berbagi domain induk (dua
label terakhir hostname) dengan train, dan 264 URL test (0,565%) memiliki vektor 49 fitur yang identik dengan URL
train dari host lain. Karena itu, dilakukan uji sensitivitas dengan dua pengelompokan yang lebih ketat: per domain
induk, dan per domain yang digabung bila berbagi vektor fitur identik (*union-find*).

Test yang sama sudah dinilai dua kali pada tahap sebelumnya (P09 dan P12). Evaluasi final ini adalah pembukaan
ketiga. Tidak ada keputusan yang diambil dari angka test sebelumnya, tetapi test ini tidak sepenuhnya buta (lihat
Keterbatasan).

### Kondisi fitur

Untuk menjawab pertanyaan riset, setiap model dilatih dan dinilai pada empat kondisi fitur:
(1) Lengkap, 49 fitur; (2) Tanpa IsHTTPS, 48 fitur; (3) URL saja, 21 fitur; dan (4) URL saja tanpa IsHTTPS,
20 fitur. Kondisi URL saja juga mewakili pemakaian sebelum halaman diunduh.

### Model dan pipeline

Baseline adalah Dummy yang selalu memprediksi phishing. Empat kandidat diberi anggaran tuning yang sama, yaitu tiga
konfigurasi yang diurutkan dari kapasitas kecil ke besar:

- Regresi logistik dengan penskalaan standar, C ∈ {0,01; 1; 100};
- Pohon keputusan, `max_depth` ∈ {8, 16, tanpa batas};
- HistGradientBoosting, `max_leaf_nodes` ∈ {15, 31, 63}, dengan 100 iterasi, laju belajar 0,1, dan tanpa
  *early stopping*;
- MLP dengan penskalaan standar, arsitektur (8), (32), atau (64, 32), memakai ReLU, Adam (laju belajar 10⁻³),
  α = 10⁻⁴, ukuran batch 200, dan *early stopping* dengan 10% data latih sebagai validasi.

Pemilihan kolom, penskalaan, dan model berada dalam satu `Pipeline` scikit-learn [2]. Dengan begitu, setiap
statistik dipelajari ulang dari bagian latih pada setiap fold.

### Aturan pemilihan dan ambang

Seluruh aturan ditulis sebelum eksekusi pertama dan disimpan dengan sidik SHA-256. Metrik pemilihan adalah F1
kelas phishing pada ambang 0,5, dirata-rata atas 15 skor. Untuk setiap model dan kondisi, dipilih konfigurasi
berkapasitas terkecil dengan F1 ≥ F1 terbaik − simpangan baku terbaik. Model dipilih dengan aturan yang sama
menurut urutan kesederhanaan: Dummy, regresi logistik, pohon keputusan, HistGradientBoosting, lalu MLP. Pipeline
final memakai kondisi Lengkap.

Ambang keputusan dipilih dari probabilitas *out-of-fold* (OOF) seed 42 pada grid 0,05–0,95 (langkah 0,05). Ambang
yang dipilih meminimalkan biaya FP + 5 × FN. Bobot ini adalah asumsi skenario triase: satu phishing yang terlewat
dianggap lima kali lebih merugikan daripada satu alarm palsu.

### Evaluasi test dan uji statistik

Setelah semua konfigurasi dan ambang dikunci, 17 pipeline dilatih ulang pada seluruh train dan dinilai sekali
pada test. Ke-17 pipeline itu terdiri atas Dummy dan empat kandidat pada kondisi Lengkap, ditambah empat kandidat
pada setiap kondisi ablation. Metrik yang dilaporkan: F1, precision, recall, spesifisitas, FP, FN, dan biaya pada
ambang terkunci, serta PR-AUC dan ROC-AUC. Perbedaan galat pipeline final dan regresi logistik diuji dengan
McNemar eksak dua sisi [3] pada URL test yang sama. Determinisme pipeline final diperiksa dengan membangunnya dua
kali dari nol.

### Reproduksibilitas

Eksperimen dijalankan dengan Python 3.13.0, NumPy 2.4.0, pandas 2.3.3, scikit-learn 1.8.0, SciPy 1.16.3, dan
matplotlib 3.10.8. Seed utama 42 dipakai untuk semua estimator. Kode, protokol beku, log 780 skor fold, dan
konfigurasi terkunci disertakan dalam folder proyek. Notebook dijalankan ulang di lingkungan baru dengan data yang
diunduh ulang, dan sidik prediksi final pada test tetap sama.

---

## Hasil

### Perbandingan model pada validasi silang

Tabel 1 merangkum F1 CV setiap model untuk konfigurasi yang terpilih pada tiap kondisi. Pada kondisi Lengkap,
HistGradientBoosting (`max_leaf_nodes` = 15) memperoleh F1 tertinggi, 0,99990 ± 0,00008. Urutan berikutnya: MLP
(8) 0,99963 ± 0,00014, regresi logistik (C = 1) 0,99913 ± 0,00014, pohon keputusan (kedalaman 16) 0,99850 ±
0,00040, dan Dummy 0,60069 ± 0,00802. Tidak ada model yang lebih sederhana yang mencapai batas aturan pemilihan,
sehingga HistGradientBoosting menjadi pipeline final. Simpangan baku antar-seed untuk keempat kandidat terpilih
(0,00001–0,00012) lebih kecil daripada simpangan baku 15 skor (0,00008–0,00040). Hal ini wajar karena
rata-rata lima fold lebih stabil daripada satu skor. Karena seed mengubah pembagian fold sekaligus inisialisasi
model, rancangan ini tidak dapat memisahkan pengaruh keduanya.

**Tabel 1.** F1 CV per domain di train (rata-rata ± sb, 15 skor; konfigurasi terpilih per kondisi)

| Model | Lengkap (49) | Tanpa IsHTTPS (48) | URL saja (21) | URL saja tanpa IsHTTPS (20) |
|---|---|---|---|---|
| Dummy | 0,60069 ± 0,00802 | 0,60069 ± 0,00802 | 0,60069 ± 0,00802 | 0,60069 ± 0,00802 |
| Regresi logistik | 0,99913 ± 0,00014 | 0,99797 ± 0,00034 | 0,99678 ± 0,00035 | 0,99661 ± 0,00036 |
| Pohon keputusan | 0,99850 ± 0,00040 | 0,99697 ± 0,00039 | 0,99565 ± 0,00041 | 0,99026 ± 0,00057 |
| HistGradientBoosting | **0,99990 ± 0,00008** | **0,99927 ± 0,00017** | 0,99662 ± 0,00031 | 0,99621 ± 0,00040 |
| MLP | 0,99963 ± 0,00014 | 0,99906 ± 0,00013 | **0,99756 ± 0,00032** | **0,99732 ± 0,00021** |

### Ketergantungan pada fitur jalan pintas

Gambar 1 dan Tabel 1 menunjukkan bahwa membuang `IsHTTPS` dan fitur halaman menurunkan F1 semua kandidat, tetapi
tidak meruntuhkannya: dengan hanya 20 fitur URL pun, F1 terendah masih 0,99026 (pohon keputusan). Jumlah galat
memperlihatkan ketergantungan yang lebih jelas. Galat OOF seed 42 HistGradientBoosting pada ambang 0,5 naik dari
19 (FP 3, FN 16) pada kondisi Lengkap menjadi 114 tanpa IsHTTPS, 544 dengan URL saja, dan 600 dengan URL saja tanpa
IsHTTPS. Urutan model juga berubah. Selama fitur halaman tersedia, HistGradientBoosting terbaik. Pada kedua kondisi
URL saja, MLP terbaik dan dipilih oleh aturan. Regresi logistik dan MLP paling stabil antar-kondisi, sedangkan pohon
keputusan paling peka (0,99850 → 0,99026).

### Sensitivitas terhadap skema pengelompokan

Pada CV seed 42 kondisi Lengkap, urutan model tidak berubah pada ketiga skema pengelompokan (Tabel 2).
HistGradientBoosting tetap teratas, diikuti MLP, regresi logistik, lalu pohon keputusan. Perubahan F1 tiga model
pertama paling besar 0,0002. Pohon keputusan paling peka: pada pengelompokan per domain induk, F1-nya turun ke
0,99165 dengan simpangan baku 0,01267, tanda ada fold yang turun tajam.

**Tabel 2.** F1 CV seed 42 (rata-rata 5 fold, kondisi Lengkap) menurut skema pengelompokan

| Model | Per domain (utama) | Per domain induk | Per domain + vektor kembar |
|---|---|---|---|
| Regresi logistik | 0,99914 | 0,99894 | 0,99911 |
| Pohon keputusan | 0,99846 | 0,99165 | 0,99844 |
| HistGradientBoosting | 0,99988 | 0,99976 | 0,99993 |
| MLP | 0,99965 | 0,99955 | 0,99962 |

### Pemilihan ambang

Pada probabilitas OOF seed 42, biaya HistGradientBoosting paling rendah pada ambang 0,25, yaitu 50 (FP 5, FN 9),
dibanding 83 pada ambang 0,5 (Gambar 2a). Ambang yang lebih rendah menukar sedikit alarm palsu dengan lebih sedikit
phishing yang terlewat. Kurva biaya HistGradientBoosting landai di sekitar ambang terpilih (59, 51, dan 64 pada
ambang 0,1; 0,2; dan 0,3), sehingga pilihan ambang tidak berada di tepi grid. Regresi logistik juga paling murah
pada ambang 0,25 (biaya 375, dibanding 508 pada 0,5).

### Evaluasi pada test

Tabel 3 memuat hasil test kondisi Lengkap pada ambang terkunci. Pipeline final membuat 2 FP dan 2 FN dari
46.729 URL (F1 0,99990, biaya 12). Regresi logistik membuat 30 FP dan 13 FN (biaya 95), dan MLP 16 FP dan 4 FN
(biaya 36). Urutan model di test sama dengan di CV. Di antara URL yang diprediksi berbeda oleh kedua model, hanya
pipeline final yang salah pada 3 URL, sedangkan hanya regresi logistik yang salah pada 42 URL (McNemar eksak,
p = 8,655 × 10⁻¹⁰). Ablation di test mengikuti pola CV: galat HistGradientBoosting naik dari 4 pada kondisi Lengkap
menjadi 51, 170, dan 196 pada ketiga kondisi lainnya. Pada kedua kondisi URL saja, MLP memiliki galat terkecil
(115 dan 112).

**Tabel 3.** Hasil test per domain (46.729 URL, dinilai sekali, kondisi Lengkap)

| Model | Ambang | F1 | Precision | Recall | FP | FN | Biaya | PR-AUC |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Dummy | 0,50 | 0,59426 | 0,42274 | 1,00000 | 26975 | 0 | 26975 | 0,42274 |
| Regresi logistik | 0,25 | 0,99891 | 0,99848 | 0,99934 | 30 | 13 | 95 | 0,99999 |
| Pohon keputusan | 0,25 | 0,99873 | 0,99878 | 0,99868 | 24 | 26 | 154 | 0,99810 |
| **HistGradientBoosting** | 0,25 | **0,99990** | **0,99990** | **0,99990** | **2** | **2** | **12** | **1,00000** |
| MLP | 0,35 | 0,99949 | 0,99919 | 0,99980 | 16 | 4 | 36 | 1,00000 |

### Analisis kesalahan

Pada 264 URL test yang vektor fiturnya kembar dengan train, kedua model tidak membuat galat. Pada 32.429 URL dengan
domain induk baru, pipeline final salah 2 kali (F1 0,99989), sedangkan regresi logistik 35 kali. Kedua FN pipeline
final adalah phishing ber-HTTPS dengan halaman lengkap (`LineOfCode` 213 dan 149). Pada 10.448 phishing tanpa HTTPS
dan 12.124 phishing berhalaman kecil, pipeline final tidak membuat galat. FN regresi logistik juga terkumpul pada
phishing ber-HTTPS (12 dari 13). Satu FP pipeline final diberi probabilitas phishing 0,9958. Penyebabnya bisa
halaman sah yang tidak lazim atau label yang keliru, dan hanya dapat dipastikan dengan pemeriksaan manual. FP
lainnya (probabilitas 0,2860) hanya muncul karena ambang diturunkan ke 0,25.

### Keterbatasan

- Test sudah dinilai tiga kali (P09, P12, P14). Hasil P12 sudah diketahui saat protokol ditulis.
- Skor yang hampir sempurna terutama mencerminkan dataset yang mudah dipisahkan oleh jejak pengumpulan. Skor ini
  belum menggambarkan kinerja pada phishing baru atau pada sumber data lain.
- Uji McNemar menganggap setiap URL independen, padahal URL dari domain induk yang sama saling berkorelasi,
  sehingga nilai p terlalu optimistis.
- Ambang dan biaya OOF dihitung dari probabilitas yang sama, dan bobot 1 : 5 hanya asumsi.
- Pipeline final hanya membuat 4 galat test, terlalu sedikit untuk analisis segmen yang stabil.

---

## Rujukan sementara (perlu diverifikasi sebelum dimasukkan ke artikel)

[1] Prasad, A., & Chandra, S. (2024). PhiUSIIL: A diverse security profile empowered phishing URL detection
framework based on similarity index and incremental learning. *Computers & Security*, 136, 103545.
https://doi.org/10.1016/j.cose.2023.103545

[2] Pedregosa, F., et al. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research*,
12, 2825–2830. (perlu diverifikasi)

[3] McNemar, Q. (1947). Note on the sampling error of the difference between correlated proportions or
percentages. *Psychometrika*, 12(2), 153–157. (perlu diverifikasi)

Gambar 1 dan Gambar 2 ada di `reports/figures/`. Tabel 1–3 disusun dari output notebook bagian 11 dan dari
`reports/tables/tabel_artikel.csv`.
