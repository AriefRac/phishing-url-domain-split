# Naskah presentasi P15: pitch 60 detik, pembagian waktu, demo, dan latihan tanya jawab

Semua angka berasal dari output notebook final P14 (`proyek_uas/notebooks/…_P14_TugasML.ipynb`); angka bentuk URL dari
`artikel_uas/audit_bentuk_url.ipynb`. Baca keras-keras
dengan stopwatch minimal dua kali. Bila lewat dari 8 menit, persingkat slide 3 dan 5 dulu, jangan slide 7–9.

## 1. Elevator pitch 60 detik (±140 kata)

> Analis keamanan menerima lebih banyak URL mencurigakan daripada yang sanggup mereka periksa. Proyek saya
> membangun model yang menyusun antrean: URL paling berisiko diperiksa lebih dulu, tetapi keputusan blokir tetap
> di tangan analis.
>
> Saya memakai dataset publik PhiUSIIL, 235.795 URL, dan membaginya per domain, sehingga test hanya berisi host
> yang belum pernah dilihat model. Dari empat model dengan anggaran tuning yang sama, HistGradientBoosting
> terbaik: hanya 4 galat dari 46.729 URL test, dibanding 43 untuk regresi logistik dan 26.975 untuk baseline.
>
> Temuan terpenting justru peringatannya. Di data ini, semua URL sah ber-HTTPS, berhalaman lengkap, dan bentuknya
> seragam. Tanpa HTTPS dan fitur halaman, galat model terbaik naik dari 4 menjadi 196. Jadi model ini layak untuk
> menyusun antrean pada data yang mirip, tetapi belum terbukti untuk phishing baru. Langkah berikutnya: menguji pada
> URL dari sumber dan periode lain.

## 2. Pembagian waktu (total 8 menit)

| Slide | Isi | Waktu | Kalimat kunci |
|---|---|---:|---|
| 1 | Judul dan ringkasan | 0:30 | "4 galat dari 46.729 URL, tetapi bergantung pada jalan pintas." |
| 2 | Masalah, pengguna, keputusan | 0:50 | "Model menyusun antrean, bukan memblokir." |
| 3 | Data dan batasannya | 0:50 | "Semua URL sah di train ber-HTTPS: ini jejak pengumpulan." |
| 4 | Split dan leakage | 1:00 | "Host di test tidak pernah ada di train, dan ini dicek dengan assert." |
| 5 | Baseline, model, validasi | 0:40 | "Setiap model dapat tiga konfigurasi; aturan ditulis sebelum eksekusi." |
| 6 | Hasil | 1:00 | "Urutan model sama di CV dan test." |
| 7 | Analisis kesalahan | 1:00 | "Dua FN adalah phishing ber-HTTPS dengan halaman lengkap." |
| 8 | Rekomendasi + ablation | 1:00 | "Tanpa fitur halaman, HGB kalah dari regresi logistik, tetapi MLP tidak." |
| 9 | Risiko dan batas penggunaan | 0:40 | "Jangan blokir otomatis; skor rendah bukan bukti aman." |
| 10 | Kesimpulan dan lanjutan | 0:30 | "Eksperimen paling bernilai: validasi pada sumber atau periode lain." |

## 3. Rencana demo (maksimal 3 menit)

Persiapan sebelum maju: buka terminal di `tugas_ml/presentasi_p15/`, pastikan CSV sudah ada di
`proyek_uas/data/raw/` (supaya tidak perlu internet), jalankan sekali untuk pemanasan, perbesar font terminal.

```
python demo_prediksi.py
```

Seluruh skrip selesai sekitar 5 detik. Sisa waktu dipakai untuk menjelaskan keluarannya:

| Langkah di layar | Yang diucapkan | Waktu |
|---|---|---:|
| 1. Data, SHA-256 cocok | "Data resmi UCI, dicek hash-nya, tidak diubah. 49 fitur; URLSimilarityIndex dibuang karena bocor." | 0:25 |
| 2. Split per domain | "Irisan domain train–test nol, dan sidik indeks test sama dengan P09–P14." | 0:25 |
| 3. Pipeline terkunci | "Model, konfigurasi, dan ambang dibaca dari berkas terkunci, bukan dipilih ulang. Dilatih hanya di train." | 0:25 |
| 4. Sidik prediksi | "Prediksi test sama persis dengan P14: 2 FP, 2 FN, sidik `4b9d3b11…`. Ini bukti reproduksi." | 0:30 |
| 5. Contoh antrean | "Begini dipakai: URL berskor ≥ 0,25 masuk antrean prioritas. URL mentah sengaja tidak ditampilkan." | 0:35 |
| 6. Empat galat | "Kedua FN phishing ber-HTTPS berhalaman lengkap: kelompok yang paling sulit." | 0:30 |

**Bila demo gagal** (laptop, proyektor, atau Python bermasalah): buka `demo_output.txt`, yang berisi keluaran
lengkap dari eksekusi yang sama, lalu jelaskan dengan urutan yang sama. Katakan terus terang bahwa itu rekaman
keluaran. Cadangan kedua: notebook P14 yang outputnya sudah tersimpan (sel 40 dan 54).

## 4. Latihan pertahanan (jawaban singkat, 30–45 detik)

**Q1. Ringkas proyek dalam 60 detik.** Pakai pitch di bagian 1.

**Q2. Mengapa HistGradientBoosting dipilih?**
Karena aturan yang ditulis sebelum eksekusi: pilih model paling sederhana yang F1 CV-nya ≥ F1 terbaik − 1 sb.
Urutannya Dummy, regresi logistik, pohon, HGB, MLP. HGB punya F1 CV 0,99990 ± 0,00008, dan tidak ada model lebih
sederhana yang masuk batas itu (regresi logistik 0,99913, MLP 0,99963). Pemilihan memakai CV di train, bukan test.
Di test, urutannya sama: HGB 4 galat, MLP 20, regresi logistik 43, pohon 50.
*Jebakan:* "Kalau semua F1 ≈ 0,999, bedanya kan kecil?" → Benar dalam F1, tetapi dalam jumlah galat bedanya
4 vs 43, dan McNemar memberi p = 8,655 × 10⁻¹⁰. Akui bahwa McNemar menganggap URL independen, jadi p terlalu
optimistis.

**Q3. Di bagian mana data leakage dicegah?**
Lima titik: (1) `URLSimilarityIndex` dibuang karena dibentuk dari daftar sumber label; (2) split per hostname,
dicek dengan `assert` bahwa irisan domain train–test dan antar-fold nol; (3) penskalaan dan pemilihan kolom di
dalam `Pipeline`, jadi dipelajari ulang tiap fold; (4) ambang dipilih dari probabilitas out-of-fold train;
(5) protokol dan grid dibekukan dengan SHA-256 sebelum eksekusi.
*Yang harus diakui:* test sudah dibuka tiga kali (P09, P12, P14); 30,6% URL test berbagi domain induk dengan train.
Itu sebabnya ada uji sensitivitas per domain induk dan per vektor kembar, dan urutan model tidak berubah.

**Q4. Kelompok mana yang mungkin menerima performa lebih buruk?**
Pengguna yang menerima phishing ber-HTTPS dengan halaman lengkap: kedua FN ada di kelompok ini (2 dari 9.306,
dibanding 0 dari 10.448 phishing tanpa HTTPS). Lalu pemilik situs sah yang halamannya tidak lazim: satu URL sah
diberi probabilitas 0,9958. Lalu siapa pun yang memakai URL dari sumber atau periode lain, karena kinerjanya belum
terukur. Akui juga: dengan hanya 4 galat, analisis segmen ini tidak stabil.

**Q5. Eksperimen lanjutan apa yang paling bernilai?**
Validasi eksternal atau temporal: uji pipeline yang sama pada URL berlabel dari sumber atau periode lain. Alasannya,
semua angka sekarang berasal dari satu dataset dengan jejak pengumpulan yang kuat: galat HGB naik 4 → 196 saat
HTTPS dan fitur halaman dibuang, dan jejak bentuk URL belum diuji sama sekali. Hanya data dari luar PhiUSIIL yang
dapat menunjukkan apakah model mengenali phishing atau mengenali cara pengumpulan data.

**Pertanyaan lain yang mungkin muncul**

- *"Kenapa tidak dibuang saja `IsHTTPS` dari model final?"* Karena keputusan model final dikunci sebelum test
  dengan aturan yang sama untuk semua kondisi, dan pengguna sasaran memang punya halaman yang sudah diunduh.
  Ablation dilaporkan sebagai bukti ketergantungan, bukan dipakai untuk memilih ulang setelah melihat test.
- *"Kenapa ambang 0,25, bukan 0,5?"* Dipilih dari OOF train dengan biaya FP + 5 × FN: biaya 50 pada 0,25 vs 83
  pada 0,5. Bobot 1 : 5 adalah asumsi; sensitivitasnya masuk daftar eksperimen lanjutan.
- *"Skor 0,9999, apa tidak curiga?"* Ya, justru itu pertanyaan risetnya. Penjelasannya ada di slide 3 dan 8.
- *"Kenapa MLP kalah, padahal di P13 kandidat utama?"* P13 tidak membandingkan dengan HGB. Dengan anggaran tuning
  yang sama di P14, HGB lebih baik pada kondisi Lengkap; MLP terbaik pada kondisi URL saja. Hasil ini dilaporkan
  apa adanya.
- *"Apakah demo membuka test lagi?"* Demo hanya mengulang prediksi pipeline yang sudah dikunci dan mengecek bahwa
  sidiknya sama dengan P14. Tidak ada keputusan baru yang diambil dari test.
- *"Tanpa fitur halaman, F1 masih di atas 0,99. Berarti URL saja cukup?"* Belum tentu. Di data latih, semua URL sah
  berbentuk `https://www.` tanpa path; aturan satu baris itu saja sudah memberi F1 0,99489. Ini audit tambahan setelah
  test dibuka, dan saya belum menguji apakah model memang memakainya.
- *"Bukankah `IsHTTPS` sudah dibuang?"* Kolomnya ya, jejaknya belum. `URLLength − DomainLength` tepat 7 pada semua URL
  sah di data latih, dan aturan "selisih = 7 → sah" saja memberi F1 0,94195. Ablation berikutnya harus menyeragamkan
  bentuk URL.
- *"Jadi model non-linear unggul atau tidak?"* Tergantung modelnya. MLP lebih sedikit galatnya daripada regresi
  logistik di keempat kondisi (pada URL saja selisihnya kecil: 115 dan 120); pohon keputusan selalu lebih banyak; HGB
  unggul hanya selama fitur halaman ada.
