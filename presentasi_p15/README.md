# Presentasi P15: proyek UAS deteksi URL phishing

| Berkas | Isi |
|---|---|
| `241730035_Muhamad_Arief_Rachmatullah_Presentasi_P15.pdf` | Slide, 10 halaman (dibuat dari `slide.html` dengan `render.ps1`) |
| `demo_prediksi.py` | Demo ≤ 3 menit: melatih ulang pipeline final P14 yang terkunci dan mengecek sidik prediksinya |
| `demo_output.txt` | Keluaran demo yang tersimpan, cadangan bila demo gagal |
| `buat_grafik.py`, `gambar/` | Dua grafik slide, dibuat dari `../proyek_uas/outputs/hasil_test.csv` tanpa melatih ulang model |
| `naskah_presentasi_P15.md` | Pitch 60 detik, pembagian waktu, rencana demo, latihan tanya jawab |
| `daftar_revisi_artikel_P15.md` | Status naskah, daftar revisi artikel, dan log masukan |
| `peer_review_P15_template.md` | Template lembar peer review (diisi setelah menelaah presentasi rekan) |

Menjalankan demo (Python 3.13 dengan paket di `../proyek_uas/requirements.txt`):

```
python demo_prediksi.py
```

Demo tidak memilih model, fitur, atau ambang baru. Semuanya dibaca dari `../proyek_uas/outputs/terkunci.json`.
Bila CSV belum ada di `../proyek_uas/data/raw/`, data diunduh dari UCI dan dicek SHA-256-nya.
Tidak ada data pribadi atau kredensial di folder ini, dan URL mentah tidak ditampilkan.

Bantuan AI: Claude (Anthropic, Claude Code) membantu menyusun slide, skrip demo, grafik, dan naskah. Verifikasi:
setiap angka dicocokkan dengan output notebook P14 (angka bentuk URL: `../artikel_uas/audit_bentuk_url.ipynb`, audit
data latih yang ditambahkan setelah evaluasi test), dan demo mereproduksi sidik prediksi final P14 (`4b9d3b11ed4514e5`).
