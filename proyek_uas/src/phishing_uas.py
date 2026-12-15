"""Kode bersama proyek UAS deteksi URL phishing (PhiUSIIL).

Berisi pengambilan data, daftar fitur, split per domain, dan pembuat pipeline. Notebook final
(`notebooks/..._P14_TugasML.ipynb`) mengimpor modul ini; aturan eksperimen (kandidat, grid, aturan
pemilihan, ambang) tetap ditulis di notebook sebagai protokol beku.

Semua yang belajar dari data (penskalaan, model) berada di dalam `Pipeline`, sehingga statistiknya
dipelajari ulang dari bagian latih pada setiap fold.
"""
import hashlib
import io
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

SEED = 42

# Data resmi UCI (id 967, CC BY 4.0). SHA-256 CSV dicatat di data/source.json.
URL_DATA = "https://archive.ics.uci.edu/static/public/967/phiusiil+phishing+url+dataset.zip"
NAMA_CSV = "PhiUSIIL_Phishing_URL_Dataset.csv"
SHA256_PHIUSIIL = "a236549cd369cd80bd478ff8e1779cbf44c58d5c3f79f7a51a1adbed7d06d1c6"

KOLOM_BUKAN_FITUR = ["FILENAME", "URL", "Domain", "TLD", "Title", "label", "phishing"]
FITUR_BOCOR = ["URLSimilarityIndex"]  # dibentuk dari daftar yang sama dengan sumber label
# Fitur yang dihitung dari string URL saja. Sisanya baru tersedia setelah halaman diunduh.
FITUR_URL = ["URLLength", "DomainLength", "IsDomainIP", "CharContinuationRate", "TLDLegitimateProb",
             "URLCharProb", "TLDLength", "NoOfSubDomain", "HasObfuscation", "NoOfObfuscatedChar",
             "ObfuscationRatio", "NoOfLettersInURL", "LetterRatioInURL", "NoOfDegitsInURL", "DegitRatioInURL",
             "NoOfEqualsInURL", "NoOfQMarkInURL", "NoOfAmpersandInURL", "NoOfOtherSpecialCharsInURL",
             "SpacialCharRatioInURL", "IsHTTPS"]
DUMMY = "Dummy (selalu phishing)"


def sha256_berkas(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def siapkan_data(folder):
    """Kembalikan path CSV PhiUSIIL di `folder`. Bila belum ada, unduh ZIP resmi UCI dan ekstrak CSV-nya.
    Isi CSV selalu dicek dengan SHA-256 versi resmi; data tidak pernah diubah."""
    folder = Path(folder)
    path = folder / NAMA_CSV
    if not path.exists():
        folder.mkdir(parents=True, exist_ok=True)
        print(NAMA_CSV, "belum ada; mengunduh ZIP resmi UCI ...")
        try:
            with urllib.request.urlopen(URL_DATA, timeout=300) as respons:
                isi_zip = respons.read()
        except Exception as err:
            raise RuntimeError(f"Unduhan gagal. Unduh manual dari {URL_DATA}, ekstrak, lalu simpan "
                               f"{NAMA_CSV} di folder data/raw/.") from err
        with zipfile.ZipFile(io.BytesIO(isi_zip)) as arsip:
            path.write_bytes(arsip.read(NAMA_CSV))
    assert sha256_berkas(path) == SHA256_PHIUSIIL, "CSV berbeda dari versi resmi UCI"
    return path


def muat_data(path):
    """Baca CSV dan tambahkan target `phishing`. Pada data asli, label 1 = legitimate dan 0 = phishing."""
    df = pd.read_csv(path)
    df["phishing"] = (df["label"] == 0).astype(int)
    return df


def daftar_fitur(df):
    """49 fitur numerik: semua kolom kecuali teks, label, dan fitur bocor."""
    fitur = [c for c in df.columns if c not in KOLOM_BUKAN_FITUR + FITUR_BOCOR]
    assert len(fitur) == 49 and all(pd.api.types.is_numeric_dtype(df[c]) for c in fitur)
    assert set(FITUR_URL) <= set(fitur)
    return fitur


def kondisi_fitur(fitur):
    """Empat kondisi ablation. Urutan kolom dipertahankan karena dapat memengaruhi pemecahan seri pada pohon."""
    return {
        "Lengkap": fitur,
        "Tanpa IsHTTPS": [c for c in fitur if c != "IsHTTPS"],
        "URL saja": FITUR_URL,
        "URL saja tanpa IsHTTPS": [c for c in FITUR_URL if c != "IsHTTPS"],
    }


def domain_induk(df):
    """Dua label terakhir hostname (pendekatan kasar: co.uk ikut digabung); alamat IP dibiarkan utuh."""
    return pd.Series(np.where(df["IsDomainIP"].eq(1), df["Domain"],
                              df["Domain"].str.split(".").str[-2:].str.join(".")), index=df.index)


def sidik_baris(X):
    """Hash 64-bit per baris atas nilai fitur, untuk mencari vektor fitur identik."""
    return pd.util.hash_pandas_object(X, index=False).to_numpy()


def bagi_per_domain(domain, y, n_splits=5, seed=SEED):
    """Fold berkelompok: satu kelompok (domain) hanya berada di satu sisi (latih atau validasi).
    Kelompok distratifikasi menurut label mayoritasnya agar proporsi phishing antar-fold mirip."""
    tabel = pd.DataFrame({"domain": domain.to_numpy(), "y": y.to_numpy()})
    label_domain = tabel.groupby("domain")["y"].mean().ge(0.5).astype(int)
    skf = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=seed)
    hasil = []
    for _, idx_dom_val in skf.split(label_domain.index.to_numpy(), label_domain.to_numpy()):
        di_validasi = tabel["domain"].isin(set(label_domain.index[idx_dom_val])).to_numpy()
        hasil.append((np.flatnonzero(~di_validasi), np.flatnonzero(di_validasi)))
    return hasil


def gabung_kembar(grup, kode_baris):
    """Gabungkan kelompok (domain) yang berbagi vektor fitur identik memakai union-find sederhana."""
    akar_dari = {}

    def akar(g):
        akar_dari.setdefault(g, g)
        while akar_dari[g] != g:
            akar_dari[g] = akar_dari[akar_dari[g]]
            g = akar_dari[g]
        return g

    t = pd.DataFrame({"g": grup.to_numpy(), "k": kode_baris})
    banyak = t.groupby("k")["g"].nunique()
    for _, gs in t[t["k"].isin(banyak.index[banyak > 1])].groupby("k")["g"]:
        gs = gs.unique()
        r0 = akar(gs[0])
        for g in gs[1:]:
            r = akar(g)
            if r != r0:
                akar_dari[r] = r0
    return pd.Series([akar(g) for g in grup.to_numpy()], index=grup.index)


def buat_pipeline(model, nilai, kolom, seed=SEED):
    """Pipeline lengkap: pilih kolom -> (skala bila perlu) -> model. `nilai` = hyperparameter yang di-tuning."""
    pilih = ("pilih_fitur", ColumnTransformer([("fitur", "passthrough", kolom)], remainder="drop"))
    if model == DUMMY:
        langkah = [("model", DummyClassifier(strategy="constant", constant=1))]
    elif model == "Regresi logistik":
        langkah = [("skala", StandardScaler()),
                   ("model", LogisticRegression(C=nilai, max_iter=5000, random_state=seed))]
    elif model == "Pohon keputusan":
        langkah = [("model", DecisionTreeClassifier(max_depth=nilai, min_samples_leaf=1, random_state=seed))]
    elif model == "HistGradientBoosting":
        langkah = [("model", HistGradientBoostingClassifier(max_leaf_nodes=nilai, max_iter=100, learning_rate=0.1,
                                                            early_stopping=False, random_state=seed))]
    elif model == "MLP":  # konfigurasi P13
        langkah = [("skala", StandardScaler()),
                   ("model", MLPClassifier(hidden_layer_sizes=nilai, activation="relu", solver="adam",
                                           learning_rate_init=1e-3, alpha=1e-4, batch_size=200,
                                           early_stopping=True, validation_fraction=0.1, n_iter_no_change=10,
                                           max_iter=500, random_state=seed))]
    else:
        raise ValueError(f"model tidak dikenal: {model}")
    return Pipeline([pilih, *langkah])


def tabel_biaya(y_true, p, ambang_grid, biaya_fp=1, biaya_fn=5):
    """FP, FN, dan biaya (biaya_fp x FP + biaya_fn x FN) untuk setiap ambang di grid."""
    y_true = np.asarray(y_true)
    baris = []
    for t in ambang_grid:
        pred = p >= t
        fp, fn = int(np.sum(pred & (y_true == 0))), int(np.sum(~pred & (y_true == 1)))
        baris.append((t, fp, fn, biaya_fp * fp + biaya_fn * fn))
    return pd.DataFrame(baris, columns=["ambang", "FP", "FN", "biaya"])
