"""
Analisis lanjutan harga pangan Kota Semarang (PIHPS, 1 Jan 2018 – 27 Nov 2026) untuk dashboard v2.

Melengkapi scripts/analisis_harga_pangan.py TANPA mengubah hasil lamanya: pembersihan data, deret mingguan, dan
fungsi model diimpor dari script itu, jadi definisinya sama persis. Semua keluaran berupa AGREGAT (bukan data harian),
sesuai kesepakatan "data lengkap tidak disebarluaskan".

Masukan : data/mentah/pihps_kota_semarang_<tahun>.json   (tidak di-commit)
Keluaran: hasil_analisis/
  deskriptif_statistik.csv        statistik per komoditas (rata-rata, median, SD, CV, min/maks + tanggal, % kosong)
  deskriptif_kuantil_tahunan.csv  sebaran harga harian per tahun (p10, p25, median, p75, p90)
  diagnostik_cv_tahunan.csv       koefisien variasi harga harian per tahun
  diagnostik_anomali.csv          perubahan mingguan yang tidak biasa (z-skor robust)
  diagnostik_lebaran_pembanding.csv  kenaikan menjelang Idul Fitri dibanding periode biasa
  prediksi_horizon_akurasi.csv    uji mundur 26 minggu untuk horizon 4, 8, 12 minggu (MAE, RMSE, MAPE)
  prediksi_12minggu.csv           perkiraan hingga 12 minggu + rentang 80% (horizon 8 & 12)
  preskriptif_ambang_posisi.csv   sebaran 'harga minggu ini vs rata-rata 8 minggu' (ambang murah/mahal dari data)
  preskriptif_uji_pola.csv        ketepatan sinyal pola musiman bulan depan (uji leave-one-year-out 2018–2025)

Jalankan dari root repo: python scripts/analisis_lanjutan.py   (butuh pandas, numpy)
"""
from __future__ import annotations

import importlib.util
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("ahp", ROOT / "scripts" / "analisis_harga_pangan.py")
ahp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ahp)

OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("hasil_analisis")
BATAS = pd.Timestamp("2026-11-27")      # batas data yang disepakati kelompok
UJI = 26                                # jumlah titik uji mundur (sama dengan analisis utama)
GRUP_HORIZON = [4, 8, 12]
MODEL_BARU = ahp.MODEL + ["ses"]        # + exponential smoothing sederhana
Z_BATAS, PERSEN_MIN = 3.5, 3.0          # anomali: |z robust| > 3,5 DAN |perubahan| >= 3%


def satuan(k):
    return "liter" if k.startswith("Minyak") else "kg"


# ---------------------------------------------------------------- deskriptif
def deskriptif_statistik(df):
    out = []
    for (kom, kat), g in df.groupby(["komoditas", "kategori"]):
        ada = g.dropna(subset=["harga"]).copy()
        ada["harga"] = ada.harga.astype(float)
        h = ada.harga
        i_min, i_max = h.idxmin(), h.idxmax()
        akhir = ada.tanggal.max()
        out.append({"komoditas": kom, "kategori": kat, "satuan": satuan(kom),
                    "jumlah_hari": len(g), "hari_terisi": len(ada), "persen_kosong": round((1 - len(ada) / len(g)) * 100, 1),
                    "tanggal_awal": ada.tanggal.min().date(), "tanggal_akhir": akhir.date(),
                    "rata_rata": round(h.mean()), "median": round(h.median()), "simpangan_baku": round(h.std()),
                    "cv_keseluruhan_persen": round(h.std() / h.mean() * 100, 1),
                    "harga_min": int(h.min()), "tanggal_min": ada.loc[i_min, "tanggal"].date(),
                    "harga_max": int(h.max()), "tanggal_max": ada.loc[i_max, "tanggal"].date(),
                    "rata_12_bulan_terakhir": round(h[ada.tanggal > akhir - pd.DateOffset(years=1)].mean())})
    return pd.DataFrame(out)


def kuantil_tahunan(df):
    d = df.dropna(subset=["harga"]).assign(harga=lambda x: x.harga.astype(float), tahun=lambda x: x.tanggal.dt.year)
    q = d.groupby(["komoditas", "tahun"]).harga.quantile([.1, .25, .5, .75, .9]).unstack()
    q.columns = ["p10", "p25", "median", "p75", "p90"]
    q = q.round().astype(int)
    q["rata_rata"] = d.groupby(["komoditas", "tahun"]).harga.mean().round().astype(int)
    q["hari_terisi"] = d.groupby(["komoditas", "tahun"]).size()
    return q.reset_index()


def cv_tahunan(df):
    d = df.dropna(subset=["harga"]).assign(harga=lambda x: x.harga.astype(float), tahun=lambda x: x.tanggal.dt.year)
    c = d.groupby(["komoditas", "tahun"]).harga.agg(lambda s: s.std() / s.mean() * 100).round(1)
    return c.rename("cv_persen").reset_index()


# ---------------------------------------------------------------- diagnostik
def anomali(w: pd.DataFrame):
    out = []
    for kom in w.columns:
        s = w[kom]
        prev = s.shift(1)                       # minggu tepat sebelumnya (kosong = tidak dibandingkan)
        ch = (s / prev - 1) * 100
        ok = ch.dropna()
        med = ok.median()
        mad = (ok - med).abs().median() * 1.4826
        if mad == 0:
            continue
        z = (ch - med) / mad
        tanda = z.abs().gt(Z_BATAS) & ch.abs().ge(PERSEN_MIN)
        for t in ch[tanda.fillna(False)].index:
            out.append({"komoditas": kom, "akhir_minggu": t.date(),
                        "harga_minggu_sebelum": round(prev[t]), "harga_minggu_ini": round(s[t]),
                        "selisih_rp": round(s[t] - prev[t]), "perubahan_persen": round(ch[t], 1),
                        "z_robust": round(z[t], 1), "arah": "naik" if ch[t] > 0 else "turun",
                        "metode": f"z-skor robust perubahan mingguan > {Z_BATAS} dan perubahan >= {PERSEN_MIN:.0f}%"})
    return pd.DataFrame(out).sort_values(["komoditas", "akhir_minggu"])


def lebaran_pembanding(df):
    """Ukuran sama dengan diagnostik_lebaran.csv (rata-rata 14 hari sebelum vs 45–31 hari sebelum), dihitung untuk
    SETIAP tanggal di luar ±60 hari dari Idul Fitri sebagai pembanding 'periode biasa'."""
    idf = pd.to_datetime(ahp.IDUL_FITRI)
    out = []
    for kom, g in df.dropna(subset=["harga"]).groupby("komoditas"):
        s = g.set_index("tanggal").harga.astype(float)
        hari = pd.date_range("2018-01-01", "2025-12-31", freq="D")
        s = s.reindex(pd.date_range(s.index.min(), s.index.max(), freq="D"))
        dekat = s.rolling(14, min_periods=1).mean().shift(1)            # t-14 .. t-1
        dasar = s.rolling(15, min_periods=1).mean().shift(31)           # t-45 .. t-31
        ukur = ((dekat / dasar - 1) * 100).reindex(hari)
        jauh = np.ones(len(hari), bool)
        for t in idf:
            jauh &= np.abs((hari - t).days) > 60
        biasa = ukur[jauh].dropna()
        leb = ukur.reindex(idf).dropna().round(1)       # dibulatkan per tahun seperti diagnostik_lebaran.csv
        rata_leb = leb.mean()
        p_naik = (biasa > 0).mean()
        k, n = int((leb > 0).sum()), len(leb)
        # uji tanda satu arah: peluang >= k tahun naik dari n bila menjelang Idul Fitri sama saja dengan periode biasa
        p_nilai = sum(math.comb(n, i) * p_naik ** i * (1 - p_naik) ** (n - i) for i in range(k, n + 1))
        out.append({"komoditas": kom, "rata_menjelang_lebaran_persen": round(rata_leb, 1),
                    "tahun_naik": k, "jumlah_tahun": n, "p_nilai_uji_tanda": round(p_nilai, 4),
                    "median_periode_biasa_persen": round(biasa.median(), 1),
                    "p75_periode_biasa_persen": round(biasa.quantile(.75), 1),
                    "p90_periode_biasa_persen": round(biasa.quantile(.9), 1),
                    "persen_periode_biasa_naik": round((biasa > 0).mean() * 100, 1),
                    "persentil_lebaran_di_periode_biasa": round((biasa < rata_leb).mean() * 100, 1),
                    "jumlah_tanggal_pembanding": len(biasa)})
    return pd.DataFrame(out).sort_values("rata_menjelang_lebaran_persen", ascending=False)


# ---------------------------------------------------------------- preskriptif (bukti untuk aturan saran)
def ambang_posisi(w: pd.DataFrame):
    """Sebaran historis 'harga minggu ini vs rata-rata 8 minggu terakhir' per komoditas. Persentil 20 & 80 dipakai
    dashboard sebagai batas 'lebih murah/mahal dari biasanya' — ambang dari data komoditas itu sendiri."""
    out = []
    for kom in w.columns:
        s = w[kom]
        pos = ((s / s.rolling(8, min_periods=6).mean() - 1) * 100).dropna()
        out.append({"komoditas": kom, "posisi_p20_persen": round(pos.quantile(.2), 2),
                    "posisi_median_persen": round(pos.median(), 2), "posisi_p80_persen": round(pos.quantile(.8), 2),
                    "jumlah_minggu": len(pos)})
    return pd.DataFrame(out)


def uji_pola_bulanan(df):
    """Uji sinyal pola musiman 'bulan depan cenderung naik/turun >= 3%' (aturan Issue 6) secara leave-one-year-out:
    indeks tiap tahun uji dihitung TANPA tahun itu, lalu dibandingkan dengan perubahan yang benar-benar terjadi."""
    d = df.dropna(subset=["harga"]).assign(harga=lambda x: x.harga.astype(float))
    d = d[d.tanggal.dt.year <= 2025]
    mb = d.groupby(["komoditas", d.tanggal.dt.year.rename("tahun"), d.tanggal.dt.month.rename("bulan")]).harga.mean()
    mb = mb.reset_index()
    mb["indeks"] = mb.harga / mb.groupby(["komoditas", "tahun"]).harga.transform("mean")
    out = []
    for kom, g in mb.groupby("komoditas"):
        piv = g.pivot(index="tahun", columns="bulan", values="harga")
        idx = g.pivot(index="tahun", columns="bulan", values="indeks")
        naik, turun = [], []
        for th in idx.index:
            rata_lain = idx.drop(index=th).mean()
            for b in range(1, 12):                      # Jan→Feb … Nov→Des dalam tahun yang sama
                pola = (rata_lain[b + 1] / rata_lain[b] - 1) * 100
                nyata = (piv.loc[th, b + 1] / piv.loc[th, b] - 1) * 100
                if pd.isna(nyata):
                    continue
                if pola >= 3:
                    naik.append(nyata)
                elif pola <= -3:
                    turun.append(nyata)
        out.append({"komoditas": kom, "sinyal_naik": len(naik),
                    "sinyal_naik_terbukti_persen": round(np.mean([x > 0 for x in naik]) * 100, 1) if naik else np.nan,
                    "rata_perubahan_saat_sinyal_naik_persen": round(np.mean(naik), 1) if naik else np.nan,
                    "sinyal_turun": len(turun),
                    "sinyal_turun_terbukti_persen": round(np.mean([x < 0 for x in turun]) * 100, 1) if turun else np.nan,
                    "rata_perubahan_saat_sinyal_turun_persen": round(np.mean(turun), 1) if turun else np.nan})
    return pd.DataFrame(out)


# ---------------------------------------------------------------- prediktif
def ses(y: np.ndarray, h: int) -> float:
    """Exponential smoothing sederhana; alpha dipilih dari kisi 0,1–0,9 dengan galat 1 langkah terkecil pada histori."""
    best, best_l = None, None
    for a in np.arange(0.1, 1.0, 0.1):
        lvl, sse = y[0], 0.0
        for v in y[1:]:
            sse += (v - lvl) ** 2
            lvl = a * v + (1 - a) * lvl
        if best is None or sse < best:
            best, best_l = sse, lvl
    return best_l


def ramal(y, h, m):
    return ses(y[-260:], h) if m == "ses" else ahp.ramal(y, h, m)   # SES memakai 5 tahun terakhir agar ringan


def prediktif_horizon(w: pd.DataFrame):
    akurasi, prediksi = [], []
    for kom in w.columns:
        y_asli = w[kom]
        y = y_asli.ffill().to_numpy()   # minggu kosong diisi minggu sebelumnya HANYA sebagai masukan model
        n = len(y)
        terakhir = y_asli.dropna().index[-1]
        for H in GRUP_HORIZON:
            rasio = {m: {h: [] for h in range(1, H + 1)} for m in MODEL_BARU}
            galat = {m: [] for m in MODEL_BARU}
            for asal in range(n - UJI - H, n - H):
                hist = y[:asal + 1]
                for m in MODEL_BARU:
                    f_ses = ses(hist[-260:], 1) if m == "ses" else None
                    for h in range(1, H + 1):
                        aktual = y_asli.iloc[asal + h]
                        if pd.isna(aktual):
                            continue
                        f = f_ses if m == "ses" else ahp.ramal(hist, h, m)
                        rasio[m][h].append(aktual / f)
                        galat[m].append(aktual - f)
            mape = {m: np.mean([abs(r - 1) for h in rasio[m] for r in rasio[m][h]]) * 100 for m in MODEL_BARU}
            # aturan kelompok: naif kecuali model lain >= 10% lebih akurat
            dipakai = "naif"
            lain = min((m for m in MODEL_BARU if m != "naif"), key=mape.get)
            if mape[lain] <= 0.9 * mape["naif"]:
                dipakai = lain
            for m in MODEL_BARU:
                e = np.array(galat[m])
                akurasi.append({"komoditas": kom, "horizon_minggu": H, "model": m,
                                "mae": round(np.abs(e).mean()), "rmse": round(np.sqrt((e ** 2).mean())),
                                "mape_persen": round(mape[m], 2), "jumlah_uji": len(e), "dipakai": m == dipakai})
            # perkiraan 4 minggu resmi tetap dari prediksi_4minggu.csv; di sini hanya pembanding naif-nya
            peran = ([] if H == 4 else [(dipakai, "dipakai")]) + ([("naif", "pembanding_naif")] if dipakai != "naif" else [])
            for m, pr in peran:
                for h in range(1, H + 1):
                    f = ramal(y, h, m)
                    lo, hi = np.quantile(np.array(rasio[m][h]), [0.1, 0.9])
                    prediksi.append({"komoditas": kom, "horizon_minggu": H, "minggu_ke": h, "peran": pr,
                                     "akhir_minggu": (terakhir + pd.Timedelta(weeks=h)).date(),
                                     "perkiraan": round(f), "batas_bawah_80": round(f * lo), "batas_atas_80": round(f * hi),
                                     "model": m, "mape_uji_persen": round(mape[m], 2),
                                     "harga_minggu_terakhir": round(y_asli.dropna().iloc[-1])})
    return pd.DataFrame(akurasi), pd.DataFrame(prediksi)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    df = ahp.muat_bersih()
    df = df[df.tanggal <= BATAS].reset_index(drop=True)
    assert len(df) == 48825 and df.harga.isna().sum() == 2376, "Data tidak sama dengan hasil pembersihan Kaila"
    w = ahp.mingguan(df)
    akur, pred = prediktif_horizon(w)
    keluaran = {"deskriptif_statistik": deskriptif_statistik(df), "deskriptif_kuantil_tahunan": kuantil_tahunan(df),
                "diagnostik_cv_tahunan": cv_tahunan(df), "diagnostik_anomali": anomali(w),
                "diagnostik_lebaran_pembanding": lebaran_pembanding(df),
                "prediksi_horizon_akurasi": akur, "prediksi_12minggu": pred,
                "preskriptif_ambang_posisi": ambang_posisi(w), "preskriptif_uji_pola": uji_pola_bulanan(df)}
    for nama, t in keluaran.items():
        t.to_csv(OUT / f"{nama}.csv", index=False)
        print(f"{nama}.csv: {len(t)} baris")


if __name__ == "__main__":
    main()
