# Deteksi URL Phishing pada Domain yang Belum Pernah Dilihat

Proyek UAS Pembelajaran Mesin (Informatika, kelas 5 INF A), Muhamad Arief Rachmatullah (241730035).
Dataset: PhiUSIIL Phishing URL (UCI id 967, CC BY 4.0). Data tidak disertakan; skrip mengunduhnya dari UCI dan
mengecek SHA-256.

| Folder | Isi |
|---|---|
| [`presentasi_p15/`](../presentasi_p15/) | Slide P15 (PDF), **demo prediksi**, naskah, daftar revisi artikel |
| [`proyek_uas/`](../proyek_uas/) | Proyek end-to-end: notebook P14 (semua eksperimen), [notebook UAS](../proyek_uas/notebooks/241730035_Muhamad_Arief_Rachmatullah_UAS_Pembelajaran_Mesin.ipynb) (bukti untuk artikel), kode, protokol beku, hasil, model card |
| [`artikel_uas/`](../artikel_uas/) | Audit bentuk URL di data latih, ditambahkan setelah evaluasi P14 |

## Menjalankan demo (± 5 detik setelah data terunduh)

```
git clone <url repo ini>
cd <nama repo>
python -m venv .venv
.venv\Scripts\activate          (Linux/macOS: source .venv/bin/activate)
pip install -r proyek_uas/requirements.txt
cd presentasi_p15
python demo_prediksi.py
```

Unduhan pertama mengambil ZIP resmi UCI (±57 MB CSV). Demo melatih ulang pipeline final yang sudah dikunci di P14
(HistGradientBoosting, `max_leaf_nodes=15`, ambang 0,25) hanya pada data train, lalu mengecek bahwa prediksinya di
test sama persis dengan P14 (sidik `4b9d3b11ed4514e5`). Demo tidak memilih model, fitur, atau ambang baru.
Keluaran yang diharapkan tersimpan di [`presentasi_p15/demo_output.txt`](../presentasi_p15/demo_output.txt).

Menjalankan ulang notebook UAS (4–17 menit) atau seluruh eksperimen P14 (18–44 menit): lihat [`proyek_uas/README.md`](../proyek_uas/README.md).

Tidak ada data pribadi, token, atau kredensial di repo ini. URL mentah tidak ditampilkan oleh demo.
