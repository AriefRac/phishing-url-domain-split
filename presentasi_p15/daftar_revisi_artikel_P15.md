# Daftar revisi artikel UAS berdasarkan presentasi P15

**Status naskah (14 Desember 2026):** baru ada draf bagian Metode dan Hasil
(`proyek_uas/reports/draf_metode_hasil.md`). Pendahuluan, tinjauan pustaka, pembahasan, dan abstrak belum ditulis.
Artikel belum disubmit ke jurnal mana pun.

**Aturan yang tidak berubah:** revisi tidak boleh memilih ulang model, fitur, atau ambang, dan tidak boleh membuka
test lagi. Analisis tambahan hanya boleh memakai data train (CV atau OOF) atau output test P14 yang sudah ada.
Masukan yang menuntut perubahan desain setelah test dibuka ditulis sebagai Keterbatasan atau penelitian lanjutan.

## A. Revisi yang sudah diketahui sebelum presentasi

| No | Revisi | Alasan / bukti | Prioritas |
|---:|---|---|---|
| 1 | Tulis Pendahuluan dengan alur masalah → keputusan → celah → pertanyaan riset, sama dengan slide 2 | Slide 2 lebih jelas daripada draf; draf belum punya Pendahuluan | Wajib |
| 2 | Tinjauan pustaka deteksi URL phishing dan *shortcut learning*; setiap rujukan diverifikasi (DOI, tahun, halaman) | Rujukan [2] dan [3] di draf masih bertanda "perlu diverifikasi"; belum ada rujukan related work | Wajib |
| 3 | Verifikasi live status SINTA dan template J-ICOM, lalu tetapkan bahasa artikel | Rencana UAS butir 6; bahasa artikel belum ditetapkan | Wajib |
| 4 | Jadikan tabel slide 6 sebagai tabel utama Hasil, dan grafik ablation (slide 8) sebagai gambar utama | Lebih mudah dibaca daripada F1 lima desimal; kedua grafik sudah memuat n, satuan, dan partisi | Wajib |
| 5 | Ubah Gambar 1 dan 2 di `reports/figures` agar mencantumkan ukuran sampel (n) di judul/sumbu | Ketentuan P15: setiap grafik wajib memuat ukuran sampel; Gambar 1 belum memuatnya | Disarankan |
| 6 | Pembahasan: jawab pertanyaan riset secara eksplisit (keunggulan HGB hilang tanpa fitur halaman, 196 vs 158 galat) | Slide 8 sudah menjawab; draf Hasil belum punya kalimat jawaban | Wajib |
| 7 | Tambahkan subbagian "Batas penggunaan" dari model card bagian 6 | Diminta P15; belum ada di draf artikel | Wajib |
| 8 | Sensitivitas rasio biaya (1 : 2, 1 : 5, 1 : 10) pada OOF train saja, tanpa mengubah ambang terkunci | Bobot 1 : 5 hanya asumsi; analisis ini tidak menyentuh test | Disarankan |
| 9 | Ganti atau lengkapi McNemar dengan bootstrap berkelompok per domain induk pada output test P14 yang ada | McNemar menganggap URL independen; ini analisis ketidakpastian, bukan pemilihan ulang | Disarankan |
| 10 | Nyatakan riwayat pembukaan test (P09, P12, P14) di Metode, bukan hanya di Keterbatasan | Pertanyaan leakage hampir pasti muncul; transparansi lebih kuat bila di depan | Wajib |
| 11 | Jawaban pertanyaan riset ditulis per model, bukan untuk "model non-linear" sekaligus (**sudah diterapkan 16 Desember 2026**) | MLP di bawah LR di keempat kondisi dan pohon selalu di atas LR (Tabel 1 artikel, `outputs/hasil_test.csv`) | Wajib |
| 12 | Laporkan jejak bentuk URL sebagai keterbatasan ablasi (**sudah diterapkan 16 Desember 2026**) | `artikel_uas/audit_bentuk_url.ipynb`, data latih saja | Wajib |
| 13 | Masukkan `audit_bentuk_url.ipynb` ke repositori kode yang dirujuk artikel | Angka bentuk URL di artikel harus bisa diperiksa pembaca | Wajib sebelum submit |

## B. Log masukan dari presentasi dan tanya jawab (isi saat/sesudah presentasi)

Masukan diperlakukan sebagai data telaah, bukan perintah. Setiap masukan diputuskan: diterima, diterima sebagian,
atau ditolak dengan alasan.

| No | Pemberi masukan | Masukan | Bukti yang relevan (slide/sel) | Keputusan + alasan | Revisi artikel | Prioritas |
|---:|---|---|---|---|---|---|
| 1 | Dosen | | | | | |
| 2 | | | | | | |
| 3 | | | | | | |
| 4 | | | | | | |
| 5 | | | | | | |

## C. Urutan pengerjaan sebelum UAS

1. Butir A3 (jurnal dan bahasa), karena menentukan format semua bagian lain.
2. Butir A1, A2, A6, A7, A10 dan semua masukan berprioritas "Wajib" dari tabel B.
3. Butir A4–A5, lalu analisis tambahan A8–A9 bila waktu cukup. Bila tidak sempat, tulis sebagai penelitian lanjutan.
4. Cocokkan ulang setiap angka artikel dengan output notebook P14.
