"""Grafik untuk slide P15. Semua angka dibaca dari output P14 (proyek_uas/outputs/hasil_test.csv);
tidak ada model yang dilatih atau dinilai ulang di sini.

Jalankan dari folder ini:  python buat_grafik.py
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

AKAR = Path(__file__).resolve().parent
HASIL = AKAR.parent / "proyek_uas" / "outputs" / "hasil_test.csv"
OUT = AKAR / "gambar"
OUT.mkdir(exist_ok=True)

t = pd.read_csv(HASIL)
assert len(t) == 17, len(t)  # 17 pipeline terkunci
N_TEST, N_PHISH, N_SAH = 46729, 19754, 26975
lengkap = t[t.kondisi == "Lengkap"].set_index("model")
assert int(lengkap.loc["Dummy (selalu phishing)", "FP"]) == N_SAH  # pemeriksaan silang dengan output P14

plt.rcParams.update({"font.size": 13, "axes.spines.top": False, "axes.spines.right": False})
BIRU, MERAH, ABU = "#2b6cb0", "#c53030", "#718096"

# --- Gambar A: galat test per model, kondisi Lengkap --------------------------------------------
urut = ["Regresi logistik", "Pohon keputusan", "HistGradientBoosting", "MLP"]
d = lengkap.loc[urut]
fig, ax = plt.subplots(figsize=(8.6, 4.9))
y = np.arange(len(urut))
ax.barh(y, d.FP, color=ABU, label="FP (URL sah ditandai phishing)")
ax.barh(y, d.FN, left=d.FP, color=MERAH, label="FN (phishing terlewat)")
for i, (fp, fn, b) in enumerate(zip(d.FP, d.FN, d.biaya)):
    ax.text(fp + fn + 0.8, i, f"{fp} FP + {fn} FN  (biaya {b})", va="center", fontsize=12)
ax.set_yticks(y, [f"{m}\n(ambang {a:.2f})".replace(".", ",") for m, a in zip(urut, d.ambang)])
ax.invert_yaxis()
ax.set_xlim(0, 80)
ax.set_title("Galat test per model, kondisi Lengkap (n = 46.729 URL; 19.754 phishing)", fontsize=13)
ax.legend(loc="upper center", bbox_to_anchor=(0.45, -0.2), ncol=2, frameon=False, fontsize=11)
ax.set_xlabel("Jumlah galat di test (URL)\nBaseline Dummy (selalu phishing): 26.975 FP + 0 FN, di luar skala",
              fontsize=11.5)
fig.tight_layout()
fig.savefig(OUT / "A_galat_test_per_model.png", dpi=200)

# --- Gambar B: ablation fitur jalan pintas, galat test -------------------------------------------
kondisi = ["Lengkap", "Tanpa IsHTTPS", "URL saja", "URL saja tanpa IsHTTPS"]
label_k = ["Lengkap\n(49 fitur)", "Tanpa IsHTTPS\n(48)", "URL saja\n(21)", "URL saja\ntanpa IsHTTPS (20)"]
warna = {"Regresi logistik": "#4a5568", "Pohon keputusan": "#a0aec0", "HistGradientBoosting": BIRU, "MLP": "#dd6b20"}
p = t.assign(galat=t.FP + t.FN).pivot(index="model", columns="kondisi", values="galat").loc[urut, kondisi]
fig, ax = plt.subplots(figsize=(8.6, 4.6))
w = 0.2
for j, m in enumerate(urut):
    x = np.arange(len(kondisi)) + (j - 1.5) * w
    ax.bar(x, p.loc[m], w, color=warna[m], label=m)
    for xi, v in zip(x, p.loc[m]):
        ax.text(xi, v + 5, str(int(v)), ha="center", fontsize=9.5)
ax.set_xticks(np.arange(len(kondisi)), label_k)
ax.set_ylabel("Galat test FP + FN (URL)")
ax.set_xlabel("Kondisi fitur (model dilatih ulang pada tiap kondisi)")
ax.set_title(f"Ablation: galat test naik saat fitur jalan pintas dibuang (n = 46.729 URL per kondisi)", fontsize=13)
ax.legend(frameon=False, fontsize=10.5, ncol=2, loc="upper left")
ax.set_ylim(0, 440)
fig.tight_layout()
fig.savefig(OUT / "B_ablation_galat_test.png", dpi=200)

print(p.to_string())
print("Gambar tersimpan di", OUT)
