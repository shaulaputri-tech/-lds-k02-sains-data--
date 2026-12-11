"""
Pembersihan data mentah PIHPS Kota Semarang (pasar tradisional, harian, 2018-2026).

Jalankan dari akar repo:
    python bersihkan_pihps.py

Masukan : data/mentah/pihps_kota_semarang_<tahun>.csv   (tidak di-commit)
Keluaran: data/bersih/harga_pangan_semarang_bersih.csv  (lengkap, tidak di-commit)
          data/sampel/harga_pangan_semarang_sampel.csv  (sampel, di-commit)
          temuan_kualitas.md                            (catatan pemeriksaan kualitas)
"""
import glob
import os
import re

import pandas as pd

DIR_MENTAH = "data/mentah"
DIR_BERSIH = "data/bersih"
DIR_SAMPEL = "data/sampel"
UKURAN_SAMPEL = 300
LONJAKAN = 0.50  # ambang perubahan harga antar-pengamatan berurutan (50%)

os.makedirs(DIR_BERSIH, exist_ok=True)
os.makedirs(DIR_SAMPEL, exist_ok=True)


def rapikan_nama(s: str) -> str:
    """Hapus spasi berlebih (mis. 'Cabai Merah Keriting ' -> 'Cabai Merah Keriting')."""
    return re.sub(r"\s+", " ", str(s)).strip()


# 1. Baca semua file tahunan -> format panjang -------------------------------
potongan = []
for f in sorted(glob.glob(f"{DIR_MENTAH}/pihps_kota_semarang_*.csv")):
    df = pd.read_csv(f, dtype=str, keep_default_na=False)
    kolom_tanggal = [c for c in df.columns if c not in ("no", "name", "level")]

    # kategori = baris level 1 (rata-rata kategori) di atas tiap kelompok komoditas
    df["kategori"] = df["name"].where(df["level"] == "1").ffill().map(rapikan_nama)
    komoditas = df[df["level"] == "2"].copy()  # level 2 = komoditas (21 baris)
    komoditas["komoditas"] = komoditas["name"].map(rapikan_nama)

    panjang = komoditas.melt(
        id_vars=["komoditas", "kategori"],
        value_vars=kolom_tanggal,
        var_name="tanggal",
        value_name="harga_mentah",
    )
    panjang["sumber_file"] = os.path.basename(f)
    potongan.append(panjang)

data = pd.concat(potongan, ignore_index=True)
n_awal = len(data)

# 2. Bersihkan nilai ------------------------------------------------------------
data["tanggal"] = pd.to_datetime(data["tanggal"], format="%d/%m/%Y")
# '16,100' -> 16100 ; '-' -> kosong (NaN), TIDAK diisi tebakan
data["harga"] = pd.to_numeric(
    data["harga_mentah"].str.replace(",", "", regex=False).replace("-", pd.NA),
    errors="coerce",
).astype("Int64")

# 3. Pemeriksaan kualitas -------------------------------------------------------
temuan = []

# 3a. duplikat (tanggal + komoditas)
n_dup = int(data.duplicated(subset=["tanggal", "komoditas"]).sum())
temuan.append(f"Baris duplikat (tanggal + komoditas sama): **{n_dup}**.")
data = data.drop_duplicates(subset=["tanggal", "komoditas"], keep="first")

# 3b. hari kosong: semua komoditas kosong pada tanggal itu
per_tanggal = data.groupby("tanggal")["harga"].apply(lambda s: s.notna().sum())
hari_kosong = per_tanggal[per_tanggal == 0].index
# 3c. hari kosong sebagian
hari_sebagian = per_tanggal[(per_tanggal > 0) & (per_tanggal < data["komoditas"].nunique())]

# 3d. nilai tidak wajar (<= 0)
n_nonpositif = int((data["harga"].dropna() <= 0).sum())

# 3e. lonjakan: bandingkan dengan pengamatan sebelumnya yang ada (per komoditas)
data = data.sort_values(["komoditas", "tanggal"]).reset_index(drop=True)
ada = data.dropna(subset=["harga"]).copy()
ada["harga_sebelumnya"] = ada.groupby("komoditas")["harga"].shift(1)
ada["tanggal_sebelumnya"] = ada.groupby("komoditas")["tanggal"].shift(1)
ada["perubahan"] = ada["harga"].astype(float) / ada["harga_sebelumnya"].astype(float) - 1
ada["selisih_hari"] = (ada["tanggal"] - ada["tanggal_sebelumnya"]).dt.days
lonjakan = ada[ada["perubahan"].abs() > LONJAKAN].copy()

# 4. Simpan ----------------------------------------------------------------------
bersih = (
    data[["tanggal", "komoditas", "kategori", "harga"]]
    .sort_values(["tanggal", "kategori", "komoditas"])
    .reset_index(drop=True)
)
bersih["tanggal"] = bersih["tanggal"].dt.strftime("%Y-%m-%d")
bersih.to_csv(f"{DIR_BERSIH}/harga_pangan_semarang_bersih.csv", index=False)

# sampel: hanya baris yang ada harganya, acak tetap (seed 42), diurutkan
sampel = (
    bersih.dropna(subset=["harga"])
    .sample(n=UKURAN_SAMPEL, random_state=42)
    .sort_values(["tanggal", "kategori", "komoditas"])
)
sampel.to_csv(f"{DIR_SAMPEL}/harga_pangan_semarang_sampel.csv", index=False)

# 5. Laporan temuan --------------------------------------------------------------
total = len(bersih)
kosong = int(bersih["harga"].isna().sum())
baris = [
    "# Temuan Pemeriksaan Kualitas Data",
    "",
    f"- Baris mentah (komoditas x tanggal, level 2): **{n_awal:,}**; setelah deduplikasi: **{total:,}**.",
    f"- Rentang tanggal: **{bersih['tanggal'].min()}** s.d. **{bersih['tanggal'].max()}**; "
    f"**{bersih['komoditas'].nunique()}** komoditas, **{bersih['tanggal'].nunique()}** tanggal (hari kerja).",
    f"- Harga kosong (tanda '-' di data asli): **{kosong:,}** sel ({kosong / total:.2%}).",
    f"- {temuan[0]}",
    f"- Harga nol atau negatif: **{n_nonpositif}**.",
    f"- Tanggal dengan seluruh komoditas kosong (hari tidak ada data): **{len(hari_kosong)}** tanggal.",
    f"- Tanggal dengan sebagian komoditas kosong: **{len(hari_sebagian)}** tanggal.",
    f"- Lonjakan harga > {LONJAKAN:.0%} dibanding pengamatan sebelumnya: **{len(lonjakan)}** kejadian.",
    "",
    "## Rincian kosong per tahun",
    "",
]
per_tahun = bersih.assign(tahun=bersih["tanggal"].str[:4]).groupby("tahun")["harga"].agg(
    total="size", kosong=lambda s: int(s.isna().sum())
)
per_tahun["persen_kosong"] = (per_tahun["kosong"] / per_tahun["total"]).map("{:.1%}".format)
baris.append(per_tahun.to_markdown())

baris += ["", "## Rincian kosong per komoditas", ""]
per_kom = bersih.groupby("komoditas")["harga"].agg(total="size", kosong=lambda s: int(s.isna().sum()))
per_kom["persen_kosong"] = (per_kom["kosong"] / per_kom["total"]).map("{:.1%}".format)
baris.append(per_kom.sort_values("kosong", ascending=False).to_markdown())

baris += ["", "## Hari tanpa data sama sekali", ""]
baris.append(", ".join(d.strftime("%Y-%m-%d") for d in hari_kosong) or "(tidak ada)")

baris += ["", "## Lonjakan tidak wajar", ""]
if len(lonjakan):
    tabel = lonjakan[
        ["tanggal", "komoditas", "tanggal_sebelumnya", "harga_sebelumnya", "harga", "perubahan", "selisih_hari"]
    ].copy()
    tabel["tanggal"] = tabel["tanggal"].dt.strftime("%Y-%m-%d")
    tabel["tanggal_sebelumnya"] = tabel["tanggal_sebelumnya"].dt.strftime("%Y-%m-%d")
    tabel["perubahan"] = tabel["perubahan"].map("{:+.1%}".format)
    baris.append(tabel.sort_values("tanggal").to_markdown(index=False))
else:
    baris.append("(tidak ada)")

with open("temuan_kualitas.md", "w", encoding="utf-8") as fh:
    fh.write("\n".join(baris) + "\n")

print("\n".join(baris[:12]))
print("\nSelesai. Berkas:")
print(f" - {DIR_BERSIH}/harga_pangan_semarang_bersih.csv ({total:,} baris)")
print(f" - {DIR_SAMPEL}/harga_pangan_semarang_sampel.csv ({len(sampel)} baris)")
print(" - temuan_kualitas.md")
