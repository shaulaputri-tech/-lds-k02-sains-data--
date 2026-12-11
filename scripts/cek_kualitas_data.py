"""
Issue 5 (lanjutan) — Pemeriksaan kualitas data harga pangan PIHPS Kota Semarang.

Disusun Kaila Adnani (dengan bantuan AI, lihat LOG-AI.md) untuk menutup tiga catatan
yang masih terbuka di 01-riset/sumber-data.md:
  1. Apakah tanggal tanpa data (harga "-") memang hari libur nasional / cuti bersama?
  2. Apa yang terjadi pada tanggal yang kosong sebagian (17 Maret 2022)?
  3. Lonjakan harga > 50% antar-pengamatan: wajar (harga memang naik-turun) atau
     kemungkinan salah input (harga langsung kembali ke level semula)?

Masukan (pilih salah satu):
  - folder data mentah  : data/mentah/pihps_kota_semarang_<tahun>.json  (hasil scripts/ambil_data_pihps.py)
  - berkas data bersih  : CSV format panjang  tanggal,komoditas,kategori,harga  (kamus-data.md)
Kalender libur: data/referensi/kalender_libur_2018_2026.csv

Keluaran (hasil_analisis/):
  kualitas_tanggal_kosong.csv   setiap tanggal kerja yang kosong penuh/sebagian + cocok tidaknya dengan kalender libur
  kualitas_libur_berdata.csv    hari libur pada hari kerja yang ternyata TETAP ada datanya
  kualitas_lonjakan.csv         setiap lonjakan > 50% + apakah harga kembali ke level semula
  kualitas_ringkasan.md         ringkasan temuan (siap disalin ke sumber-data.md)

Jalankan dari root repo:
  python scripts/cek_kualitas_data.py                     # baca data/mentah
  python scripts/cek_kualitas_data.py data/bersih/xxx.csv # baca data bersih
Di Google Colab: unggah data dan kalender, lalu jalankan dengan argumen yang sama.
Butuh: pandas
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

MASUKAN = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data/mentah")
KALENDER = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("data/referensi/kalender_libur_2018_2026.csv")
OUT = Path(sys.argv[3]) if len(sys.argv) > 3 else Path("hasil_analisis")

AMBANG_LONJAKAN = 0.50   # perubahan > 50% dari pengamatan sebelumnya (naik atau turun)
JENDELA_KEMBALI = 5      # dicek sampai 5 pengamatan berikutnya
TOLERANSI_KEMBALI = 0.10 # "kembali" = harga kembali ke dalam ±10% dari harga sebelum lonjakan
HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
JENDELA_LEBARAN = 21     # lonjakan dianggap "menjelang Idul Fitri" bila terjadi ≤ 21 hari sebelum hari pertama

# Peristiwa kebijakan yang diketahui dan dicek sumbernya (dipakai sebagai keterangan, bukan koreksi data).
PERISTIWA = {
    "2022-03-16": "HET minyak goreng kemasan dicabut (Permendag No. 11 Tahun 2022, ditetapkan 16 Maret 2022)",
}


# ------------------------------------------------------------------ muat data
def muat_mentah(folder: Path) -> pd.DataFrame:
    baris = []
    for f in sorted(folder.glob("pihps_kota_semarang_*.json")):
        kategori = None
        for r in json.loads(f.read_text(encoding="utf-8"))["data"]:
            nama = " ".join(str(r["name"]).split())
            if r["level"] == 1:          # baris kategori (rata-rata), bukan komoditas
                kategori = nama
                continue
            for k, v in r.items():
                if "/" in k:
                    harga = None if v in (None, "", "-") else int(str(v).replace(",", ""))
                    baris.append((pd.to_datetime(k, format="%d/%m/%Y"), nama, kategori, harga))
    return pd.DataFrame(baris, columns=["tanggal", "komoditas", "kategori", "harga"])


def muat(masukan: Path) -> pd.DataFrame:
    if masukan.is_dir():
        df = muat_mentah(masukan)
    else:
        df = pd.read_csv(masukan, parse_dates=["tanggal"])
    if df.empty:
        sys.exit(f"Tidak ada data di {masukan}")
    df["harga"] = pd.to_numeric(df["harga"], errors="coerce")
    return df.sort_values(["komoditas", "tanggal"]).reset_index(drop=True)


def peristiwa_dekat(t, hari=3) -> str:
    """Keterangan peristiwa kebijakan yang terjadi 0–3 hari sebelum tanggal t."""
    for tgl, ket in PERISTIWA.items():
        selisih = (pd.Timestamp(t) - pd.Timestamp(tgl)).days
        if 0 <= selisih <= hari:
            return ket
    return ""


# ------------------------------------------------------------------ 1 & 2. tanggal kosong
def cek_tanggal_kosong(df: pd.DataFrame, libur: pd.DataFrame):
    n_kom = df.komoditas.nunique()
    per_tgl = df.groupby("tanggal").agg(kosong=("harga", lambda s: s.isna().sum()),
                                        total=("harga", "size")).reset_index()
    kosong = per_tgl[per_tgl.kosong > 0].copy()
    kosong["status"] = (kosong.kosong == kosong.total).map({True: "kosong penuh", False: "kosong sebagian"})
    kosong["hari"] = kosong.tanggal.dt.dayofweek.map(lambda i: HARI[i])
    kosong = kosong.merge(libur, on="tanggal", how="left")
    kosong["cocok_libur"] = kosong.keterangan.notna().map({True: "ya", False: "tidak"})

    # untuk tanggal kosong yang bukan libur: apakah menempel pada libur (H-1 / H+1 hari kerja)?
    tgl_libur = set(libur.tanggal)
    def dekat_libur(t):
        for d in (-3, -2, -1, 1, 2, 3):
            if t + pd.Timedelta(days=d) in tgl_libur:
                return "ya"
        return "tidak"
    kosong["dekat_libur_3_hari"] = kosong.tanggal.map(dekat_libur)

    # rincian komoditas yang kosong untuk tanggal kosong sebagian
    sebagian = kosong[kosong.status == "kosong sebagian"].tanggal
    rincian = (df[df.tanggal.isin(sebagian) & df.harga.isna()]
               .groupby("tanggal").komoditas.apply(lambda s: "; ".join(sorted(s))))
    kosong["komoditas_kosong"] = kosong.tanggal.map(rincian).fillna("semua")
    kosong["peristiwa_terkait"] = kosong.tanggal.map(peristiwa_dekat)
    kosong = kosong.rename(columns={"kosong": "jumlah_komoditas_kosong", "total": "jumlah_komoditas"})
    kolom = ["tanggal", "hari", "status", "jumlah_komoditas_kosong", "jumlah_komoditas",
             "cocok_libur", "keterangan", "jenis", "dekat_libur_3_hari", "komoditas_kosong", "peristiwa_terkait"]
    kosong = kosong[kolom].sort_values("tanggal")

    # hari libur pada hari kerja yang tetap ada datanya
    ada = set(per_tgl[per_tgl.kosong < per_tgl.total].tanggal)
    awal, akhir = df.tanggal.min(), df.tanggal.max()
    berdata = libur[(libur.tanggal >= awal) & (libur.tanggal <= akhir)
                    & (libur.tanggal.dt.dayofweek < 5) & libur.tanggal.isin(ada)].copy()
    berdata["hari"] = berdata.tanggal.dt.dayofweek.map(lambda i: HARI[i])
    # apakah harga di hari libur itu hanya salinan harga pengamatan sebelumnya?
    ada_harga = df.dropna(subset=["harga"]).sort_values(["komoditas", "tanggal"]).copy()
    ada_harga["harga_sebelumnya"] = ada_harga.groupby("komoditas").harga.shift()
    ada_harga["sama"] = ada_harga.harga == ada_harga.harga_sebelumnya
    sama = ada_harga[ada_harga.harga_sebelumnya.notna()].groupby("tanggal").sama.agg(["sum", "size"])
    berdata["komoditas_sama_dgn_sebelumnya"] = berdata.tanggal.map(
        lambda t: f"{int(sama.loc[t, 'sum'])}/{int(sama.loc[t, 'size'])}" if t in sama.index else "")
    berdata["salinan_hari_sebelumnya"] = berdata.tanggal.map(
        lambda t: "ya" if t in sama.index and sama.loc[t, "sum"] == sama.loc[t, "size"] else "tidak")
    # pembanding: rata-rata hari kerja biasa (bukan libur)
    biasa = sama[~sama.index.isin(set(libur.tanggal))]
    pembanding = float((biasa["sum"] == biasa["size"]).mean() * 100) if len(biasa) else float("nan")
    kolom = ["tanggal", "hari", "keterangan", "jenis", "komoditas_sama_dgn_sebelumnya", "salinan_hari_sebelumnya"]
    return kosong, berdata[kolom], n_kom, pembanding


# ------------------------------------------------------------------ 3. lonjakan
def cek_lonjakan(df: pd.DataFrame, libur: pd.DataFrame) -> pd.DataFrame:
    lebaran = libur[libur.keterangan.str.contains("Idul Fitri \\(hari 1", regex=True)].tanggal
    out = []
    for (kom, kat), g in df.dropna(subset=["harga"]).groupby(["komoditas", "kategori"]):
        g = g.reset_index(drop=True)
        for i in range(1, len(g)):
            sebelum, sesudah = g.harga[i - 1], g.harga[i]
            ubah = sesudah / sebelum - 1
            if abs(ubah) <= AMBANG_LONJAKAN:
                continue
            berikut = g.harga[i + 1:i + 1 + JENDELA_KEMBALI]
            kembali = berikut[(berikut / sebelum - 1).abs() <= TOLERANSI_KEMBALI]
            out.append({
                "komoditas": kom, "kategori": kat,
                "tanggal_sebelum": g.tanggal[i - 1].date(), "harga_sebelum": int(sebelum),
                "tanggal": g.tanggal[i].date(), "harga": int(sesudah),
                "perubahan_persen": round(ubah * 100, 1),
                "arah": "naik" if ubah > 0 else "turun",
                "kembali_ke_level_semula": "ya" if len(kembali) else "tidak",
                "pengamatan_sampai_kembali": (int(kembali.index[0]) - i) if len(kembali) else None,
                "menjelang_idul_fitri": "ya" if any(0 <= (l - g.tanggal[i]).days <= JENDELA_LEBARAN
                                                     for l in lebaran) else "tidak",
                "peristiwa_terkait": peristiwa_dekat(g.tanggal[i]),
            })
    lon = pd.DataFrame(out)
    if lon.empty:
        return lon
    lon["pengamatan_sampai_kembali"] = lon["pengamatan_sampai_kembali"].astype("Int64")
    lon = lon.sort_values(["komoditas", "tanggal"]).reset_index(drop=True)
    # lonjakan yang langsung kembali (≤ 2 pengamatan) = kandidat salah input / data sementara;
    # perubahan berikutnya yang membawa harga kembali dicatat sebagai pemulihannya, bukan kejadian baru.
    dugaan, pemulihan = [], set()
    for i, r in lon.iterrows():
        if (r.komoditas, r.tanggal_sebelum) in pemulihan:
            dugaan.append("pemulihan dari lonjakan sebelumnya")
        elif r.peristiwa_terkait:
            dugaan.append("perubahan harga nyata (ada peristiwa kebijakan)")
        elif r.menjelang_idul_fitri == "ya":
            dugaan.append("perubahan harga nyata (musim Idul Fitri)")
        elif r.kembali_ke_level_semula == "ya" and r.pengamatan_sampai_kembali <= 2:
            dugaan.append("kemungkinan salah input (langsung kembali)")
            pemulihan.add((r.komoditas, r.tanggal))
        else:
            dugaan.append("kemungkinan perubahan harga nyata")
    lon["dugaan"] = dugaan
    return lon.sort_values(["tanggal", "komoditas"]).reset_index(drop=True)


# ------------------------------------------------------------------ ringkasan
def ringkasan(df, kosong, berdata, lon, n_kom, pembanding) -> str:
    penuh = kosong[kosong.status == "kosong penuh"]
    sebagian = kosong[kosong.status == "kosong sebagian"]
    cocok = penuh[penuh.cocok_libur == "ya"]
    tidak = penuh[penuh.cocok_libur == "tidak"]
    sel_kosong = int(df.harga.isna().sum())
    L = []
    L.append("# Ringkasan pemeriksaan kualitas data (Kaila, lanjutan Issue #5)\n")
    rb = lambda x: f"{x:,}".replace(",", ".")  # pemisah ribuan gaya Indonesia
    L.append(f"Data: {rb(len(df))} baris, {n_kom} komoditas, {rb(df.tanggal.nunique())} tanggal "
             f"({df.tanggal.min().date()} s.d. {df.tanggal.max().date()}). "
             f"Sel kosong: {rb(sel_kosong)} ({sel_kosong / len(df) * 100:.1f}%).\n".replace(".0%", "%"))
    L.append("## 1. Tanggal tanpa data vs kalender libur\n")
    L.append(f"- Tanggal kosong penuh: **{len(penuh)}**. Cocok dengan libur nasional/cuti bersama/libur khusus: "
             f"**{len(cocok)}** ({len(cocok) / max(len(penuh), 1) * 100:.0f}%).")
    if len(cocok):
        per_jenis = cocok.jenis.value_counts()
        L.append("  - Rincian: " + ", ".join(f"{k} {v}" for k, v in per_jenis.items()) + ".")
    L.append(f"- Tanggal kosong penuh yang **bukan** hari libur: **{len(tidak)}**"
             + (f", {int((tidak.dekat_libur_3_hari == 'ya').sum())} di antaranya berjarak ≤ 3 hari dari hari libur."
                if len(tidak) else "."))
    for _, r in tidak.iterrows():
        L.append(f"  - {r.tanggal.date()} ({r.hari})" + (" — dekat hari libur" if r.dekat_libur_3_hari == "ya" else ""))
    L.append(f"- Hari libur pada hari kerja yang **tetap ada datanya**: **{len(berdata)}**. "
             "Rincian per tahun (jumlah | yang harganya 100% sama dengan pengamatan sebelumnya):")
    for th, g in berdata.groupby(berdata.tanggal.dt.year):
        L.append(f"  - {th}: {len(g)} | {int((g.salinan_hari_sebelumnya == 'ya').sum())}")
    L.append(f"  - Pembanding: pada hari kerja biasa, hanya {pembanding:.0f}% tanggal yang harganya 100% sama dengan "
             "hari sebelumnya. Harga hari libur yang identik semua kemungkinan besar **diisi dari hari kerja "
             "sebelumnya**, bukan hasil survei baru. Rinciannya di `kualitas_libur_berdata.csv`.")
    L.append("\n## 2. Tanggal kosong sebagian\n")
    if sebagian.empty:
        L.append("- Tidak ada.")
    for _, r in sebagian.iterrows():
        L.append(f"- {r.tanggal.date()} ({r.hari}): {r.jumlah_komoditas_kosong} dari {r.jumlah_komoditas} komoditas kosong "
                 f"({r.komoditas_kosong}). Hari libur: {r.cocok_libur}.")
        if r.peristiwa_terkait:
            L.append(f"  - Bertepatan dengan peristiwa: {r.peristiwa_terkait}.")
    L.append("\n## 3. Lonjakan harga > 50% antar-pengamatan\n")
    if lon.empty:
        L.append("- Tidak ada.")
    else:
        L.append(f"- Jumlah kejadian: **{len(lon)}** (naik {int((lon.arah == 'naik').sum())}, "
                 f"turun {int((lon.arah == 'turun').sum())}).")
        L.append("- Per komoditas: " + ", ".join(f"{k} {v}" for k, v in lon.komoditas.value_counts().items()) + ".")
        n_salah = int(lon.dugaan.str.startswith("kemungkinan salah").sum())
        n_pulih = int(lon.dugaan.str.startswith("pemulihan").sum())
        n_nyata = len(lon) - n_salah - n_pulih
        L.append(f"- Kandidat salah input (harga langsung kembali ke level semula dalam ≤ 2 pengamatan): **{n_salah}**, "
                 f"ditambah **{n_pulih}** perubahan yang merupakan pemulihannya.")
        L.append(f"- Tampak sebagai perubahan harga nyata: **{n_nyata}**.")
        n_leb = int((lon.menjelang_idul_fitri == "ya").sum())
        L.append(f"- Terjadi ≤ {JENDELA_LEBARAN} hari sebelum Idul Fitri: **{n_leb}** dari {len(lon)}.")
        for _, r in lon[lon.peristiwa_terkait != ""].iterrows():
            L.append(f"- {r.komoditas} {r.tanggal} ({r.perubahan_persen:+}%): {r.peristiwa_terkait}.")
        L.append("- Angka tetap dibiarkan sesuai sumber; kolom `dugaan` hanya penanda untuk analisis, bukan koreksi.")
    L.append("\n## Catatan metode\n")
    L.append("- Kalender libur: `data/referensi/kalender_libur_2018_2026.csv` (libur nasional, cuti bersama, "
             "dan libur khusus seperti hari pemungutan suara), disusun dari SKB 3 Menteri dan Keppres tiap tahun; "
             "lihat `data/referensi/README.md`.")
    L.append(f"- Lonjakan: |harga / harga pengamatan sebelumnya − 1| > {AMBANG_LONJAKAN:.0%}. "
             f"\"Kembali\" = dalam {JENDELA_KEMBALI} pengamatan berikutnya harga kembali ke ±{TOLERANSI_KEMBALI:.0%} "
             "dari harga sebelum lonjakan.")
    L.append("- Semua temuan bersifat penanda kualitas data; tidak ada nilai yang diubah atau diisi.")
    return "\n".join(L) + "\n"


def main():
    df = muat(MASUKAN)
    libur = pd.read_csv(KALENDER, parse_dates=["tanggal"])
    kosong, berdata, n_kom, pembanding = cek_tanggal_kosong(df, libur)
    lon = cek_lonjakan(df, libur)
    OUT.mkdir(parents=True, exist_ok=True)
    kosong.assign(tanggal=kosong.tanggal.dt.date).to_csv(OUT / "kualitas_tanggal_kosong.csv", index=False)
    berdata.assign(tanggal=berdata.tanggal.dt.date).to_csv(OUT / "kualitas_libur_berdata.csv", index=False)
    lon.to_csv(OUT / "kualitas_lonjakan.csv", index=False)
    teks = ringkasan(df, kosong, berdata, lon, n_kom, pembanding)
    (OUT / "kualitas_ringkasan.md").write_text(teks, encoding="utf-8")
    print(teks)


if __name__ == "__main__":
    main()
