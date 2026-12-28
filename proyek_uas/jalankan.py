"""Jalankan satu notebook proyek dari sel pertama, simpan outputnya, lalu cetak ringkasan pemeriksaan.

Pemakaian, dari akar proyek:
    pip install -r requirements.txt
    python jalankan.py        notebook P14: semua eksperimen, menulis ulang outputs/ dan reports/
    python jalankan.py uas    notebook UAS: membaca outputs/ P14 dan memeriksanya, tidak menulis berkas lain

Bila data/raw/ masih kosong, notebook mengunduh ZIP resmi UCI dan memeriksa SHA-256 CSV-nya.
"""
import os
import sys
import time
from pathlib import Path

# Mencegah traceback `wmic` dari joblib di Windows masuk ke output; tidak memengaruhi skor.
os.environ.setdefault("LOKY_MAX_CPU_COUNT", "4")

import nbformat
from nbclient import NotebookClient

AKAR = Path(__file__).resolve().parent
PILIHAN = {
    "p14": "241730035_Muhamad_Arief_Rachmatullah_P14_TugasML.ipynb",
    "uas": "241730035_Muhamad_Arief_Rachmatullah_UAS_Pembelajaran_Mesin.ipynb",
}
pilih = sys.argv[1].lower() if len(sys.argv) > 1 else "p14"
if pilih not in PILIHAN:
    sys.exit(f"Pilihan tidak dikenal: {pilih}. Gunakan salah satu dari {list(PILIHAN)}.")
NOTEBOOK = AKAR / "notebooks" / PILIHAN[pilih]

nb = nbformat.read(NOTEBOOK, as_version=4)
t0 = time.perf_counter()
try:
    # Direktori kerja kernel = folder notebook, sama seperti saat notebook dibuka di Jupyter.
    # timeout=None: tanpa batas waktu per sel, karena sel CV dapat memakan 15-40 menit tergantung mesin.
    NotebookClient(nb, timeout=None, kernel_name="python3",
                   resources={"metadata": {"path": str(NOTEBOOK.parent)}}).execute()
finally:
    nbformat.write(nb, NOTEBOOK)  # tetap ditulis bila gagal, agar sel yang error dapat diperiksa
print(f"Selesai dalam {time.perf_counter() - t0:.0f} s. Output disimpan di {NOTEBOOK.relative_to(AKAR).as_posix()}")

masalah = sorted({i for i, c in enumerate(nb.cells) if c.cell_type == "code"
                  for o in c.outputs if o.output_type == "error" or o.get("name") == "stderr"})
print("Sel dengan error/stderr:", masalah or "tidak ada")
print("Sidik yang harus sama saat diulang (lihat README.md):")
for c in nb.cells:
    if c.cell_type == "code":
        for o in c.outputs:
            for baris in o.get("text", "").splitlines():
                if "SHA-256" in baris:
                    print("  " + baris)
sys.exit(1 if masalah else 0)
