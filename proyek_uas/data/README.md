# Data: PhiUSIIL Phishing URL

| Butir | Isi |
|---|---|
| Nama | PhiUSIIL Phishing URL (Website), UCI Machine Learning Repository id 967 |
| Halaman | https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset |
| ZIP resmi | https://archive.ics.uci.edu/static/public/967/phiusiil+phishing+url+dataset.zip |
| Penyusun dan publikasi | Prasad, A., & Chandra, S. (2024). *Computers & Security*, 136, 103545. https://doi.org/10.1016/j.cose.2023.103545 |
| Lisensi | CC BY 4.0: boleh dipakai dan dibagikan ulang dengan menyebut sumbernya |
| Berkas yang dipakai | `raw/PhiUSIIL_Phishing_URL_Dataset.csv`, SHA-256 `a236549cd369cd80bd478ff8e1779cbf44c58d5c3f79f7a51a1adbed7d06d1c6` |
| Ukuran | 235.795 baris, 56 kolom; label 1 = sah (134.850), 0 = phishing (100.945) |

Rincian sumber dan SHA-256 berkas ZIP ada di [`source.json`](source.json). Data pertama kali diunduh pada
2026-11-17. Data diunduh ulang dari URL yang sama saat uji reproduksi P14, dan SHA-256 CSV-nya sama.

## Cara memperoleh data

CSV tidak disertakan di zip proyek karena ukurannya 56,9 MB dan tersedia resmi di UCI.

- **Otomatis.** Jalankan notebook final atau `python jalankan.py`. Bila `raw/PhiUSIIL_Phishing_URL_Dataset.csv`
  belum ada, fungsi `siapkan_data` di `src/phishing_uas.py` mengunduh ZIP resmi, mengekstrak CSV ke `raw/`,
  lalu memeriksa SHA-256-nya.
- **Manual.** Unduh ZIP resmi dari tautan di atas, ekstrak, lalu simpan
  `PhiUSIIL_Phishing_URL_Dataset.csv` di folder `data/raw/`. Notebook tetap memeriksa SHA-256 dan berhenti bila
  isinya berbeda.

Data tidak pernah diubah. Semua transformasi (pembentukan target, pemilihan kolom, penskalaan) dilakukan di
memori.

## Isi data dan catatan privasi

- Satu baris = satu URL beserta fitur yang dihitung penyusun dataset dari URL dan halamannya. Kolom teksnya:
  `FILENAME`, `URL`, `Domain`, `TLD`, `Title`. Sisanya numerik.
- Proyek memakai 49 fitur numerik. `URLSimilarityIndex` dibuang karena dibentuk dari daftar yang sama dengan sumber
  label. Kolom teks tidak dipakai sebagai fitur; `Domain` hanya dipakai untuk membentuk kelompok split.
- Data tidak memuat kolom waktu, jadi urutan kedatangan URL tidak dapat diaudit.
- Data berisi alamat situs web publik, bukan data pengguna. Sebagian URL adalah alamat phishing yang mungkin masih
  aktif: jangan dibuka. Notebook tidak menampilkan URL mentah, termasuk pada analisis kesalahan.
- URL dapat memuat parameter. Penggunaan nyata sebaiknya menyimpan fitur, bukan URL mentah (lihat
  `reports/model_card.md`).
