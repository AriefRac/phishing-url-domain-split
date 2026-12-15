"""Demo P15 (maks. 3 menit): melatih ulang pipeline final P14 yang sudah dikunci, lalu menyusun antrean URL.

Demo ini TIDAK memilih model, fitur, atau ambang baru. Semua pilihan dibaca dari proyek_uas/outputs/terkunci.json.
Prediksi test hanya diulang untuk membuktikan bahwa hasilnya sama persis dengan P14 (sidik SHA-256).

Jalankan dari folder ini (butuh CSV di ../proyek_uas/data/raw/ atau internet untuk mengunduh):
    python demo_prediksi.py
Output juga disimpan ke demo_output.txt sebagai cadangan bila demo gagal saat presentasi.
"""
import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np

AKAR = Path(__file__).resolve().parent
PROYEK = AKAR.parent / "proyek_uas"
sys.path.insert(0, str(PROYEK / "src"))
from phishing_uas import bagi_per_domain, buat_pipeline, daftar_fitur, muat_data, siapkan_data  # noqa: E402

SIDIK_TEST_P14 = "5d8fe617377db663"
SIDIK_PRED_P14 = "4b9d3b11ed4514e5"
log = open(AKAR / "demo_output.txt", "w", encoding="utf-8")


def rb(n):
    """Pemisah ribuan gaya Indonesia (titik)."""
    return f"{n:,}".replace(",", ".")


def tulis(*a):
    teks = " ".join(str(x) for x in a)
    print(teks)
    log.write(teks + "\n")


t0 = time.perf_counter()
tulis("=" * 72)
tulis("LANGKAH 1. Data: sumber resmi, tidak diubah")
path = siapkan_data(PROYEK / "data" / "raw")  # gagal bila SHA-256 berbeda dari versi resmi UCI
df = muat_data(path)
fitur = daftar_fitur(df)
X, y, domain = df[fitur], df["phishing"], df["Domain"]
tulis(f"  PhiUSIIL (UCI id 967, CC BY 4.0): {rb(len(df))} URL, {rb(int(y.sum()))} phishing; SHA-256 cocok")
tulis(f"  Fitur: {len(fitur)} numerik (URLSimilarityIndex dan kolom teks dibuang)")

tulis("\nLANGKAH 2. Split per domain: host di test tidak pernah ada di train")
idx_train, idx_test = bagi_per_domain(domain, y)[0]
assert set(domain.iloc[idx_train]).isdisjoint(domain.iloc[idx_test]), "domain bocor ke test"
sidik_test = hashlib.sha256(np.sort(idx_test).astype(np.int64).tobytes()).hexdigest()[:16]
assert sidik_test == SIDIK_TEST_P14, sidik_test
tulis(f"  Train {rb(len(idx_train))} URL | test {rb(len(idx_test))} URL | irisan domain train-test: 0")
tulis(f"  Sidik indeks test {sidik_test} = P09-P14 (test yang sama)")

tulis("\nLANGKAH 3. Pipeline final terkunci, dilatih HANYA pada train")
kunci = json.loads((PROYEK / "outputs" / "terkunci.json").read_text(encoding="utf-8"))["final"]
nilai = int(kunci["konfigurasi"].split("=")[1])
pipa = buat_pipeline(kunci["model"], nilai, fitur)
t1 = time.perf_counter()
pipa.fit(X.iloc[idx_train], y.iloc[idx_train])
tulis(f"  {kunci['model']} ({kunci['konfigurasi']}), kondisi {kunci['kondisi']}, ambang {kunci['ambang']}")
tulis(f"  Dilatih dalam {time.perf_counter() - t1:.1f} s")

tulis("\nLANGKAH 4. Ulang prediksi test P14 dan cek sidiknya")
p = pipa.predict_proba(X.iloc[idx_test])[:, 1]
pred = p >= kunci["ambang"]
sidik_pred = hashlib.sha256(pred.astype(np.int8).tobytes()).hexdigest()[:16]
aktual = y.iloc[idx_test].to_numpy() == 1
fp, fn = int((pred & ~aktual).sum()), int((~pred & aktual).sum())
tulis(f"  FP {fp} | FN {fn} | biaya FP + 5 x FN = {fp + 5 * fn}  (P14: FP 2, FN 2, biaya 12)")
tulis(f"  Sidik prediksi {sidik_pred} -> {'SAMA dengan P14' if sidik_pred == SIDIK_PRED_P14 else 'BERBEDA dari P14!'}")

tulis("\nLANGKAH 5. Cara pakai: antrean analis (8 URL test acak, URL mentah tidak ditampilkan)")
rng = np.random.default_rng(42)
contoh = rng.choice(len(idx_test), 8, replace=False)
uji = df.iloc[idx_test].iloc[contoh]
urut = np.argsort(-p[contoh])
tulis(f"  {'P(phishing)':>11}  {'antrean':<9} {'IsHTTPS':>7} {'LineOfCode':>10} {'URLLength':>9} {'TLD':<6} label")
for i in urut:
    r = uji.iloc[i]
    tulis(f"  {p[contoh[i]]:>11.4f}  {'PRIORITAS' if pred[contoh[i]] else 'biasa':<9} {int(r.IsHTTPS):>7} "
          f"{int(r.LineOfCode):>10} {int(r.URLLength):>9} {str(r.TLD):<6} {'phishing' if r.phishing else 'sah'}")
tulis("  Keputusan blokir tetap di tangan analis; skor rendah BUKAN bukti URL aman.")
tulis("\nLANGKAH 6. Empat galat model final di test (sama dengan analisis kesalahan P14)")
galat = np.flatnonzero(pred != aktual)
uji = df.iloc[idx_test].iloc[galat]
for j, i in enumerate(galat):
    r = uji.iloc[j]
    jenis = "FN (phishing terlewat)" if aktual[i] else "FP (URL sah ditandai)"
    tulis(f"  {jenis:<23} P={p[i]:.4f}  IsHTTPS={int(r.IsHTTPS)}  LineOfCode={int(r.LineOfCode)}  TLD={r.TLD}")
tulis("  Pola: kedua FN adalah phishing ber-HTTPS dengan halaman lengkap, yang paling mirip situs sah.")
tulis(f"\nSelesai dalam {time.perf_counter() - t0:.0f} s. Salinan output: demo_output.txt")
log.close()
