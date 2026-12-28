"""Membuat data/data_dictionary.xlsx: kamus 56 kolom asli PhiUSIIL + target `phishing`.

Halaman UCI tidak memberi deskripsi per kolom. Karena itu setiap arti diberi dasar yang jelas:
  "diuji"     = rumus dihitung ulang dari kolom URL/Domain/TLD/Title, lalu dicocokkan dengan nilai di CSV;
  "halaman UCI" = dinyatakan di halaman dataset;
  "nama kolom"  = tafsiran dari nama kolom, belum diverifikasi ke artikel asal.
Data hanya dibaca. Jalankan dari akar proyek:  python src/buat_kamus_data.py
Setelah itu buka dan simpan sekali di Excel supaya nilai rumusnya ikut tersimpan untuk pratinjau.
"""
from math import ceil
from pathlib import Path

import numpy as np
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from phishing_uas import SHA256_PHIUSIIL, bagi_per_domain, daftar_fitur, kondisi_fitur, muat_data, siapkan_data

AKAR = Path(__file__).resolve().parents[1]
KELUARAN = AKAR / "data" / "data_dictionary.xlsx"

df = muat_data(siapkan_data(AKAR / "data" / "raw"))
asli = [c for c in df.columns if c != "phishing"]
assert len(asli) == 56
N = len(df)
KONDISI = kondisi_fitur(daftar_fitur(df))

# ---------------------------------------------------------------- uji rumus terhadap kolom teks
url, dom, tld = df["URL"].astype(str), df["Domain"].astype(str), df["TLD"].astype(str)
panjang = url.str.len()
khusus = df[["NoOfOtherSpecialCharsInURL", "NoOfEqualsInURL", "NoOfQMarkInURL", "NoOfAmpersandInURL"]].sum(axis=1)


def sama(kolom, hitung, tol=0.0):
    """Jumlah baris yang nilainya sama dengan rumus (rasio di CSV dibulatkan 3 desimal, jadi tol = 0.001)."""
    return int((np.abs(df[kolom].to_numpy(float) - np.asarray(hitung, float)) <= tol + 1e-9).sum())


UJI = {
    "URLLength": ("panjang teks URL dikurangi 0 atau 1 karakter", int((panjang - df["URLLength"]).isin([0, 1]).sum())),
    "DomainLength": ("panjang teks kolom Domain", sama("DomainLength", dom.str.len())),
    "IsDomainIP": ("1 bila Domain berbentuk empat angka IPv4 (boleh dengan port)",
                   sama("IsDomainIP", dom.str.fullmatch(r"\d+(\.\d+){3}(:\d+)?"))),
    "TLD": ("label terakhir dari Domain", int((tld == dom.str.split(".").str[-1]).sum())),
    "TLDLegitimateProb": ("satu nilai tetap untuk setiap TLD",
                          sama("TLDLegitimateProb", df.groupby("TLD")["TLDLegitimateProb"].transform("first"))),
    "TLDLength": ("panjang teks kolom TLD", sama("TLDLength", tld.str.len())),
    "NoOfSubDomain": ("jumlah label Domain dikurangi 2", sama("NoOfSubDomain", dom.str.count(r"\.") - 1)),
    "HasObfuscation": ("1 bila NoOfObfuscatedChar > 0", sama("HasObfuscation", df["NoOfObfuscatedChar"] > 0)),
    "ObfuscationRatio": ("NoOfObfuscatedChar / URLLength", sama("ObfuscationRatio", df["NoOfObfuscatedChar"] / df["URLLength"], 0.001)),
    "LetterRatioInURL": ("NoOfLettersInURL / URLLength", sama("LetterRatioInURL", df["NoOfLettersInURL"] / df["URLLength"], 0.001)),
    "NoOfDegitsInURL": ("jumlah angka 0-9 di URL", sama("NoOfDegitsInURL", url.str.count(r"\d"))),
    "DegitRatioInURL": ("NoOfDegitsInURL / URLLength", sama("DegitRatioInURL", df["NoOfDegitsInURL"] / df["URLLength"], 0.001)),
    "NoOfEqualsInURL": ("jumlah tanda = di URL", sama("NoOfEqualsInURL", url.str.count("="))),
    "NoOfQMarkInURL": ("jumlah tanda ? di URL", sama("NoOfQMarkInURL", url.str.count(r"\?"))),
    "NoOfAmpersandInURL": ("jumlah tanda & di URL", sama("NoOfAmpersandInURL", url.str.count("&"))),
    "SpacialCharRatioInURL": ("(karakter khusus lain + = + ? + &) / URLLength", sama("SpacialCharRatioInURL", khusus / df["URLLength"], 0.001)),
    "IsHTTPS": ("1 bila URL diawali https", sama("IsHTTPS", url.str.lower().str.startswith("https"))),
    "HasTitle": ("1 bila kolom Title bukan '0'", sama("HasTitle", df["Title"].astype(str) != "0")),
    "phishing": ("1 bila label = 0", sama("phishing", df["label"] == 0)),
}

# Porsi TLD di antara URL sah, hanya dari data latih, untuk catatan TLDLegitimateProb.
latih = df.iloc[bagi_per_domain(df["Domain"], df["phishing"])[0][0]]
porsi = latih.loc[latih["phishing"] == 0, "TLD"].value_counts(normalize=True)
prob = df.groupby("TLD")["TLDLegitimateProb"].first()
pas = pd.DataFrame({"prob": prob, "porsi": porsi.reindex(prob.index).fillna(0)})
r_semua, r_tanpa_com = pas.corr().iloc[0, 1], pas.drop(index="com").corr().iloc[0, 1]
print(f"TLD: {len(pas)} | korelasi prob vs porsi URL sah (latih): {r_semua:.3f}; tanpa .com: {r_tanpa_com:.3f}")

# ---------------------------------------------------------------- arti setiap kolom
# nama: (kelompok, satuan/nilai, arti, dasar arti, catatan)
T, H, J = "Teks/identitas", "String URL", "Isi halaman"
NAMA = "nama kolom"
A = {
    "FILENAME": (T, "teks", "Nama berkas sumber milik penyusun dataset.", "halaman UCI", "UCI menyatakan kolom ini boleh diabaikan."),
    "URL": (T, "teks", "Alamat URL lengkap.", NAMA, "Sebagian adalah alamat phishing: jangan dibuka. Dapat memuat parameter pribadi."),
    "URLLength": (H, "karakter", "Panjang URL.", "diuji", "Pada semua URL sah di data latih, URLLength - DomainLength = 7. Pola ini berpotensi menjadi jalan pintas."),
    "Domain": (T, "teks", "Hostname URL.", NAMA, "Dipakai hanya untuk membentuk kelompok split, bukan sebagai fitur."),
    "DomainLength": (H, "karakter", "Panjang hostname.", "diuji", "Lihat catatan URLLength."),
    "IsDomainIP": (H, "0/1", "Hostname berupa alamat IP.", "diuji", ""),
    "TLD": (T, "teks", "Top-level domain, misalnya com atau org.", "diuji", "Kolom teks; tidak dipakai sebagai fitur."),
    "URLSimilarityIndex": ("Dibuang (bocor)", "0-100", "Indeks kemiripan URL terhadap daftar URL sah.", NAMA,
                           "Selalu 100 pada URL sah dan dibentuk dari daftar yang sama dengan sumber label, jadi dibuang."),
    "CharContinuationRate": (H, "rasio 0-1", "Ukuran keberlanjutan urutan karakter sejenis di URL.", NAMA,
                             "UCI hanya menyebutnya fitur turunan; rumusnya tidak dijelaskan."),
    "TLDLegitimateProb": (H, "peluang 0-1", "Peluang sebuah TLD dipakai situs sah.", NAMA,
                          f"UCI hanya menyebutnya fitur turunan. Korelasi antar-TLD dengan porsi TLD di URL sah data latih {r_semua:.3f} "
                          f"(tanpa .com {r_tanpa_com:.3f}); ini tidak membuktikan asal nilainya."),
    "URLCharProb": (H, "peluang 0-1", "Peluang karakter URL menurut pola URL sah.", NAMA, "UCI hanya menyebutnya fitur turunan; rumusnya tidak dijelaskan."),
    "TLDLength": (H, "karakter", "Panjang TLD.", "diuji", ""),
    "NoOfSubDomain": (H, "jumlah", "Jumlah subdomain (www ikut dihitung).", "diuji", "Untuk co.uk, label co ikut dihitung sebagai subdomain."),
    "HasObfuscation": (H, "0/1", "URL memuat karakter yang disamarkan.", "diuji", ""),
    "NoOfObfuscatedChar": (H, "jumlah", "Jumlah karakter yang disamarkan, misalnya %20.", NAMA, "Hitungan pola %XX dari kolom URL tidak selalu sama dengan nilai ini."),
    "ObfuscationRatio": (H, "rasio 0-1", "Porsi karakter yang disamarkan.", "diuji", "Dibulatkan 3 desimal di CSV."),
    "NoOfLettersInURL": (H, "jumlah", "Jumlah huruf di URL.", NAMA, "Pada semua baris kecuali satu, nilainya lebih kecil daripada hitungan huruf di URL lengkap; awalan skema tampaknya tidak dihitung."),
    "LetterRatioInURL": (H, "rasio 0-1", "Porsi huruf di URL.", "diuji", "Dibulatkan 3 desimal di CSV."),
    "NoOfDegitsInURL": (H, "jumlah", "Jumlah angka di URL.", "diuji", "Ejaan kolom mengikuti CSV asli (Degits)."),
    "DegitRatioInURL": (H, "rasio 0-1", "Porsi angka di URL.", "diuji", "Dibulatkan 3 desimal di CSV."),
    "NoOfEqualsInURL": (H, "jumlah", "Jumlah tanda sama dengan (=) di URL.", "diuji", ""),
    "NoOfQMarkInURL": (H, "jumlah", "Jumlah tanda tanya (?) di URL.", "diuji", ""),
    "NoOfAmpersandInURL": (H, "jumlah", "Jumlah tanda dan (&) di URL.", "diuji", ""),
    "NoOfOtherSpecialCharsInURL": (H, "jumlah", "Jumlah karakter khusus selain =, ?, dan &.", NAMA, "Pada 99,8% baris nilainya lebih kecil daripada hitungan di URL lengkap; awalan skema tampaknya tidak dihitung."),
    "SpacialCharRatioInURL": (H, "rasio 0-1", "Porsi semua karakter khusus di URL.", "diuji", "Ejaan kolom mengikuti CSV asli (Spacial). Dibulatkan 3 desimal."),
    "IsHTTPS": (H, "0/1", "URL memakai HTTPS.", "diuji", "Jalan pintas: bernilai 1 pada semua URL sah di data latih. Dibuang pada dua kondisi ablasi. Baris yang tidak cocok bernilai 1 padahal URL-nya diawali http://."),
    "LineOfCode": (J, "baris", "Jumlah baris kode HTML halaman.", NAMA, "Jalan pintas: semua halaman dengan nilai <= 20 di data latih adalah phishing."),
    "LargestLineLength": (J, "karakter", "Panjang baris kode terpanjang.", NAMA, "Sebaran sangat miring."),
    "HasTitle": (J, "0/1", "Halaman memiliki judul.", "diuji", ""),
    "Title": (T, "teks", "Judul halaman.", NAMA, "Bernilai '0' bila tidak ada judul. Tidak dipakai sebagai fitur."),
    "DomainTitleMatchScore": (J, "0-100", "Skor kecocokan judul halaman dengan domain.", NAMA, "Rumus skor tidak dijelaskan."),
    "URLTitleMatchScore": (J, "0-100", "Skor kecocokan judul halaman dengan URL.", NAMA, "UCI hanya menyebutnya fitur turunan; rumusnya tidak dijelaskan."),
    "HasFavicon": (J, "0/1", "Halaman memiliki favicon.", NAMA, ""),
    "Robots": (J, "0/1", "Situs memiliki robots.txt atau meta robots.", NAMA, "Tidak jelas mana dari keduanya yang diperiksa."),
    "IsResponsive": (J, "0/1", "Halaman menyesuaikan ukuran layar.", NAMA, "Cara penentuannya tidak dijelaskan."),
    "NoOfURLRedirect": (J, "0/1", "Penanda pengalihan ke URL lain.", NAMA, "Namanya 'jumlah', tetapi nilainya hanya 0 dan 1."),
    "NoOfSelfRedirect": (J, "0/1", "Penanda pengalihan ke halaman itu sendiri.", NAMA, "Namanya 'jumlah', tetapi nilainya hanya 0 dan 1."),
    "HasDescription": (J, "0/1", "Halaman memiliki meta description.", NAMA, ""),
    "NoOfPopup": (J, "jumlah", "Jumlah jendela popup.", NAMA, ""),
    "NoOfiFrame": (J, "jumlah", "Jumlah elemen iframe.", NAMA, ""),
    "HasExternalFormSubmit": (J, "0/1", "Form mengirim data ke domain lain.", NAMA, ""),
    "HasSocialNet": (J, "0/1", "Halaman memuat tautan media sosial.", NAMA, ""),
    "HasSubmitButton": (J, "0/1", "Halaman memiliki tombol submit.", NAMA, ""),
    "HasHiddenFields": (J, "0/1", "Form memiliki kolom tersembunyi.", NAMA, ""),
    "HasPasswordField": (J, "0/1", "Halaman memiliki kolom kata sandi.", NAMA, ""),
    "Bank": (J, "0/1", "Halaman memuat kata terkait bank.", NAMA, "Daftar kata yang dicari tidak dijelaskan."),
    "Pay": (J, "0/1", "Halaman memuat kata terkait pembayaran.", NAMA, "Daftar kata yang dicari tidak dijelaskan."),
    "Crypto": (J, "0/1", "Halaman memuat kata terkait kripto.", NAMA, "Daftar kata yang dicari tidak dijelaskan."),
    "HasCopyrightInfo": (J, "0/1", "Halaman memuat keterangan hak cipta.", NAMA, ""),
    "NoOfImage": (J, "jumlah", "Jumlah gambar.", NAMA, ""),
    "NoOfCSS": (J, "jumlah", "Jumlah berkas atau blok CSS.", NAMA, ""),
    "NoOfJS": (J, "jumlah", "Jumlah berkas atau blok JavaScript.", NAMA, ""),
    "NoOfSelfRef": (J, "jumlah", "Jumlah tautan ke situs itu sendiri.", NAMA, ""),
    "NoOfEmptyRef": (J, "jumlah", "Jumlah tautan kosong.", NAMA, ""),
    "NoOfExternalRef": (J, "jumlah", "Jumlah tautan ke situs lain.", NAMA, ""),
    "label": ("Label asli", "0/1", "Label dataset: 1 = sah, 0 = phishing.", "halaman UCI", "Tidak pernah menjadi fitur."),
    "phishing": ("Target proyek", "0/1", "Target: 1 = phishing, 0 = sah.", "diuji", "Dibentuk proyek ini di memori; tidak ada di CSV."),
}
assert list(A) == [*asli, "phishing"], set(A) ^ {*asli, "phishing"}
assert all((A[k][3] == "diuji") <= (k in UJI) for k in A)
assert sum(v[0] == H for v in A.values()) == 21 and sum(v[0] == J for v in A.values()) == 28

# ---------------------------------------------------------------- tulis workbook
HURUF = "Arial"
tebal, biasa = Font(name=HURUF, size=10, bold=True), Font(name=HURUF, size=10)
kepala, isi_kepala = Font(name=HURUF, size=10, bold=True, color="FFFFFF"), PatternFill("solid", fgColor="1F3A5F")
abu = PatternFill("solid", fgColor="EEF2F7")
garis = Border(bottom=Side(style="thin", color="D5DAE1"))

wb = Workbook()
baca, kamus = wb.active, wb.create_sheet("Kamus data")
baca.title = "Baca dulu"

KEPALA = ["No", "Kolom", "Kelompok", "Tipe di CSV", "Satuan/nilai", "Arti", "Dasar arti", "Rumus yang diuji", "Baris cocok",
          "% baris cocok", "Min", "Median", "Maks", "Nilai unik", "Nilai hilang", "Dipakai model", *KONDISI, "Catatan"]
LEBAR = [5, 28, 17, 11, 13, 48, 14, 46, 12, 12, 11, 11, 13, 11, 10, 11, 10, 11, 10, 13, 82]
kamus.append(KEPALA)
for i, (nama, (kelompok, satuan, arti, dasar, catatan)) in enumerate(A.items(), start=1):
    s, r = df[nama], i + 1
    angka = pd.api.types.is_numeric_dtype(s)
    rumus, cocok = UJI.get(nama, (None, None))
    kamus.append([i, nama, kelompok, "teks" if not angka else str(s.dtype), satuan, arti, dasar, rumus, cocok,
                  f"=I{r}/'Baca dulu'!$B$5" if cocok is not None else None,
                  *([s.min().item(), s.median(), s.max().item()] if angka else [None] * 3),
                  int(s.nunique()), int(s.isna().sum()), "ya" if nama in KONDISI["Lengkap"] else "tidak",
                  *["ya" if nama in k else "-" for k in KONDISI.values()], catatan or None])
n_akhir = kamus.max_row
for kolom, lebar in enumerate(LEBAR, start=1):
    kamus.column_dimensions[get_column_letter(kolom)].width = lebar
for baris in kamus.iter_rows(min_row=1, max_row=n_akhir):
    for sel in baris:
        sel.font, sel.border = biasa, garis
        sel.alignment = Alignment(vertical="top", wrap_text=True, horizontal="center" if sel.column in (1, *range(16, 21)) else None)
for sel in kamus[1]:
    sel.font, sel.fill = kepala, isi_kepala
    sel.alignment = Alignment(vertical="center", horizontal="center", wrap_text=True)
kamus.row_dimensions[1].height = 42
for r in range(2, n_akhir + 1):
    kamus[f"B{r}"].font = tebal
    baris_teks = max(ceil(len(str(kamus.cell(r, k).value or "")) / (LEBAR[k - 1] * 0.9)) for k in (6, 8, 21))
    kamus.row_dimensions[r].height = 13.5 * max(baris_teks, 1) + 2  # tinggi tetap supaya teks panjang tidak terpotong
    kamus[f"I{r}"].number_format = kamus[f"N{r}"].number_format = "#,##0"
    kamus[f"J{r}"].number_format = "0.000%"
    pecahan = kamus[f"D{r}"].value == "float64"
    for k in "KLM":
        kamus[f"{k}{r}"].number_format = "0.0000" if pecahan else "#,##0"
    if kamus[f"P{r}"].value == "tidak":
        for sel in kamus[r]:
            sel.fill = abu
kamus.freeze_panes = "C2"
kamus.auto_filter.ref = f"A1:{get_column_letter(len(KEPALA))}{n_akhir}"
kamus.page_setup.orientation, kamus.page_setup.fitToHeight = "landscape", 0
kamus.sheet_properties.pageSetUpPr.fitToPage = True
kamus.print_title_rows = "1:1"

huruf_k = dict(zip(KONDISI, "QRST"))
rentang = lambda k: f"'Kamus data'!${k}$2:${k}${n_akhir}"
ISI = [
    ("Kamus data PhiUSIIL Phishing URL", None),
    ("Proyek UAS Pembelajaran Mesin, Muhamad Arief Rachmatullah (241730035)", None),
    (None, None),
    ("Ukuran", None),
    ("Jumlah baris data", N),
    ("Kolom asli di CSV", f"=COUNTA({rentang('B')})-1"),
    ("Kolom yang artinya diuji dari data", f"=COUNTIF({rentang('G')},\"diuji\")"),
    ("Kolom yang artinya masih tafsiran nama", f"=COUNTIF({rentang('G')},\"nama kolom\")"),
    *[(f"Fitur pada kondisi {k}", f"=COUNTIF({rentang(h)},\"ya\")") for k, h in huruf_k.items()],
    (None, None),
    ("Sumber", None),
    ("Dataset", "PhiUSIIL Phishing URL (Website), UCI Machine Learning Repository id 967"),
    ("Halaman", "https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset"),
    ("Artikel asal", "Prasad & Chandra (2024), Computers & Security 136, 103545, https://doi.org/10.1016/j.cose.2023.103545"),
    ("Lisensi", "CC BY 4.0"),
    ("SHA-256 CSV", SHA256_PHIUSIIL),
    (None, None),
    ("Cara membaca", None),
    ("Dasar arti: diuji", "Rumus dihitung ulang dari kolom teks (URL, Domain, TLD, Title, label) atau kolom lain, lalu dicocokkan per baris."),
    ("Dasar arti: halaman UCI", "Dinyatakan di halaman dataset UCI."),
    ("Dasar arti: nama kolom", "Tafsiran dari nama kolom. UCI tidak memberi deskripsi per kolom, dan artikel asal belum dapat dibaca penuh. Perlu diverifikasi."),
    ("Min, median, maks", "Dihitung dari seluruh baris CSV tanpa melihat label."),
    ("Baris abu-abu", "Kolom yang tidak dipakai model."),
    ("Kondisi fitur", "Empat kondisi ablasi di notebook. 'ya' berarti kolom dipakai pada kondisi itu."),
    ("Pembuat berkas", "src/buat_kamus_data.py; jalankan ulang skrip itu untuk memperbarui, jangan menyunting angka dengan tangan."),
]
for r, (a, b) in enumerate(ISI, start=1):
    baca.cell(r, 1, a).font = tebal if b is None else biasa
    sel = baca.cell(r, 2, b)
    sel.font, sel.alignment = biasa, Alignment(wrap_text=True, vertical="top", horizontal="left")
    baca.cell(r, 1).alignment = Alignment(vertical="top")
    if b is None and a and r > 2:
        baca.cell(r, 1).fill = baca.cell(r, 2).fill = abu
    if isinstance(b, int) or (isinstance(b, str) and b.startswith("=")):
        sel.number_format = "#,##0"
baca["A1"].font = Font(name=HURUF, size=14, bold=True)
baca.column_dimensions["A"].width, baca.column_dimensions["B"].width = 42, 95
baca.page_setup.orientation, baca.page_setup.fitToHeight = "landscape", 0
baca.sheet_properties.pageSetUpPr.fitToPage = True
baca.sheet_view.showGridLines = kamus.sheet_view.showGridLines = False
assert baca["B5"].value == N
wb.save(KELUARAN)
print("Tersimpan:", KELUARAN.relative_to(AKAR).as_posix(), "| baris kamus:", n_akhir - 1)
print(pd.DataFrame({k: v[1] for k, v in UJI.items()}, index=["baris cocok"]).T.assign(persen=lambda t: (t["baris cocok"] / N * 100).round(3)).to_string())
