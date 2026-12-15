# Notebook eksplorasi (P09–P13)

Notebook di folder ini adalah tahap proyek sebelum notebook final P14. Semuanya disalin apa adanya beserta
outputnya sebagai riwayat keputusan, dan tidak diperlukan untuk mereproduksi hasil final.

| Berkas | Tahap | Catatan |
|---|---|---|
| `..._Tugas_P09.ipynb` | PCA dengan regresi logistik | Test per domain dibentuk dan dibuka pertama kali |
| `..._Tugas_P10.ipynb` | Strategi validasi | CV 5-fold per domain dipilih sebagai skema utama |
| `..._P11_TugasML.ipynb` | Ambang dari probabilitas OOF | Teks Interpretasi sel 23 berasal dari eksekusi lama (ambang 0,20). Angka yang berlaku ada di output sel 22 (ambang 0,30, biaya 396) |
| `..._P12_TugasML.ipynb` | Tuning pohon keputusan | Test dibuka kedua kali |
| `..._P13_TugasML.ipynb` | MLP vs baseline | MLP (8,) menjadi kandidat sementara; di P14 kalah dari HistGradientBoosting |

Notebook-notebook ini mencari data di `data_phishing/`, relatif terhadap folder kerja. Bila dijalankan dari folder
ini, sel datanya mengunduh ulang CSV dari UCI ke `data_phishing/` di samping notebook dan memeriksa SHA-256-nya.
