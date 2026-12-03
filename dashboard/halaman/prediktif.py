"""Analitik PREDIKTIF — Ke mana arah harga beberapa minggu ke depan?"""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from komponen import data as D
from komponen import tema as T

bulanan, mingguan, terbaru, hasil, lanjut = D.semua()
F = D.filter_aktif()
kat, pilihan, kom = F["kat"], F["pilihan"], F["kom"]
NAMA_MODEL = {"naif": "Naif (harga minggu terakhir)", "rata4": "Rata-rata 4 minggu", "drift12": "Tren 12 minggu (drift)",
              "musiman52": "Musiman (pola tahun lalu)", "ses": "Exponential smoothing sederhana"}
WARNA_MODEL = {NAMA_MODEL["naif"]: T.HUTAN, NAMA_MODEL["rata4"]: T.NAIK, NAMA_MODEL["drift12"]: T.TURUN,
               NAMA_MODEL["musiman52"]: T.KUNING, NAMA_MODEL["ses"]: T.SAGE}


def keandalan(mape):
    return "tinggi" if mape < 3 else ("sedang" if mape <= 10 else "rendah")


T.kepala("Analitik prediktif", "Ke mana arah harga?",
         "Perkiraan harga rata-rata mingguan hingga 12 minggu ke depan, lengkap dengan rentang ketidakpastian dan hasil "
         "uji akurasi model.")
if not hasil:
    T.tafsir("Prediksi akan tampil setelah hasil analisis Issue 6 tersedia.", "awas")
    st.stop()

T.tafsir("<span class='label-sim'>PERKIRAAN</span> Garis putus-putus dan pita berwarna adalah <b>perkiraan model</b>, "
         "bukan harga yang sudah terjadi. Harga aktual digambar dengan garis utuh.", "sim")

# ------------------------------------------------------------------ 01 perkiraan
T.bagian("01", "Perkiraan harga mingguan", "Pilih komoditas dan seberapa jauh ke depan.")
c1, c2 = T.kolom([2, 1])
pk = c1.multiselect("Komoditas (maks. 3)", pilihan, default=[k for k in kom if k in pilihan] or pilihan[:1],
                    max_selections=3, key="pr_kom")
pil_h = ["4 minggu"] + (["8 minggu", "12 minggu (± 3 bulan)"] if lanjut else [])
hz = c2.radio("Horizon", pil_h, horizontal=True, key="pr_h")
H = int(hz.split()[0])
if not pk:
    st.info("Pilih minimal satu komoditas.")
    st.stop()


def ambil_prediksi(k, peran="dipakai"):
    if H == 4 and peran == "dipakai":
        p = hasil["prediksi_4minggu"]
        p = p[p.komoditas == k]
    elif lanjut is None:
        return None
    else:
        p = lanjut["prediksi_12minggu"]
        p = p[(p.komoditas == k) & (p.horizon_minggu == H) & (p.peran == peran)]
    return p.assign(akhir_minggu=pd.to_datetime(p.akhir_minggu)).sort_values("minggu_ke") if len(p) else None


IDX = hasil["diagnostik_bulan"].pivot(index="komoditas", columns="bulan", values="indeks")
ringkas = []
for i, k in enumerate(pk):
    p = ambil_prediksi(k)
    naif = ambil_prediksi(k, "pembanding_naif")
    w = mingguan[mingguan.komoditas == k]
    fig = go.Figure()
    if naif is not None:
        fig.add_trace(go.Scatter(x=naif.akhir_minggu, y=naif.perkiraan, name="Pembanding: model naif", mode="lines",
                                 line=dict(color=T.ABU, width=1.8, dash="dot"),
                                 customdata=np.c_[naif.batas_bawah_80, naif.batas_atas_80],
                                 hovertemplate="%{x|%d/%m/%Y}: %{y:,.0f} (rentang %{customdata[0]:,.0f}–%{customdata[1]:,.0f})"
                                               "<extra>naif</extra>"))
    fig.add_trace(go.Scatter(x=w.akhir_minggu, y=w.harga, name="Harga aktual (rata-rata mingguan)", mode="lines+markers",
                             line=dict(color=T.SERI[i], width=2.5), marker=dict(size=5),
                             hovertemplate="%{x|%d/%m/%Y}: %{y:,.0f}<extra>aktual</extra>"))
    fig.add_trace(go.Scatter(x=list(p.akhir_minggu) + list(p.akhir_minggu[::-1]),
                             y=list(p.batas_atas_80) + list(p.batas_bawah_80[::-1]), fill="toself", mode="lines",
                             fillcolor="rgba(180,83,42,0.13)", line=dict(width=0), name="Rentang 80%", hoverinfo="skip"))
    sambung = pd.concat([w.tail(1).rename(columns={"harga": "perkiraan"})[["akhir_minggu", "perkiraan"]],
                         p[["akhir_minggu", "perkiraan"]]])
    fig.add_trace(go.Scatter(x=sambung.akhir_minggu, y=sambung.perkiraan, name="Perkiraan", mode="lines+markers",
                             line=dict(color=T.SERI[i], width=2.5, dash="dash"), marker=dict(size=6, symbol="circle-open"),
                             customdata=np.c_[pd.concat([pd.Series([np.nan]), p.batas_bawah_80]).values,
                                              pd.concat([pd.Series([np.nan]), p.batas_atas_80]).values],
                             hovertemplate="%{x|%d/%m/%Y}: %{y:,.0f} (rentang %{customdata[0]:,.0f}–%{customdata[1]:,.0f})"
                                           "<extra>perkiraan</extra>"))
    fig.add_vline(x=w.akhir_minggu.max(), line=dict(color=T.ABU, width=1, dash="dot"))
    r = p.iloc[-1]
    ubah = (r.perkiraan / r.harga_minggu_terakhir - 1) * 100
    lo = (r.batas_bawah_80 / r.harga_minggu_terakhir - 1) * 100
    hi = (r.batas_atas_80 / r.harga_minggu_terakhir - 1) * 100
    kd = keandalan(r.mape_uji_persen)
    T.judul_grafik(k, f"Minggu ke-{H}: {T.rp(r.perkiraan)} · rentang 80% {T.rp(r.batas_bawah_80)}–{T.rp(r.batas_atas_80)} "
                      f"· keandalan {kd}")
    st.plotly_chart(T.gaya(fig, ytitle=f"Rp per {D.satuan(k)}", tinggi=340), config=T.CFG)
    ringkas.append({"Komoditas": k, "Minggu terakhir (Rp)": r.harga_minggu_terakhir,
                    "Mulai perkiraan": p.akhir_minggu.min().date(), "Akhir perkiraan": p.akhir_minggu.max().date(),
                    "Perkiraan akhir (Rp)": r.perkiraan, "Perubahan (%)": round(ubah, 1),
                    "Rentang 80% (Rp)": f"{T.rp(r.batas_bawah_80)} – {T.rp(r.batas_atas_80)}",
                    "Rentang (%)": f"{T.pct(lo)} s.d. {T.pct(hi)}", "Model": NAMA_MODEL.get(r.model, r.model),
                    "Galat uji (MAPE %)": r.mape_uji_persen, "Keandalan": kd})
    b0, b1 = w.akhir_minggu.max().month, p.akhir_minggu.max().month
    pola = (IDX.loc[k, b1] / IDX.loc[k, b0] - 1) * 100 if k in IDX.index else np.nan
    if r.model == "naif":
        inti = (f"Model yang dipakai adalah <b>naif</b> karena tidak ada model lain yang ≥10% lebih akurat pada uji 26 "
                f"titik. Perkiraan terbaiknya sama dengan harga minggu terakhir ({T.rp(r.harga_minggu_terakhir)}), "
                "sehingga garisnya datar — yang lebih informatif adalah <b>rentangnya</b>.")
    else:
        inti = (f"Model <b>{NAMA_MODEL[r.model].lower()}</b> dipakai karena galat ujinya ≥10% lebih kecil dari model naif "
                f"(garis abu-abu titik-titik). Perkiraan akhir {T.rp(r.perkiraan)} ({T.pct(ubah)}).")
    peringatan = []
    if abs(ubah) >= 3 and pd.notna(pola) and abs(pola) >= 3 and np.sign(ubah) != np.sign(pola):
        peringatan.append(f"arah perkiraan ({T.pct(ubah)}) <b>berlawanan</b> dengan pola rata-rata 2018–2025 untuk "
                          f"{D.BULAN[b0 - 1]}→{D.BULAN[b1 - 1]} ({T.pct(pola)})")
    if not (r.batas_bawah_80 <= r.harga_minggu_terakhir <= r.batas_atas_80) and r.model != "naif":
        peringatan.append("rentang 80% tidak mencakup harga saat ini, padahal harga bisa saja bertahan")
    model_teks = "naif" if r.model == "naif" else NAMA_MODEL[r.model].lower()
    T.inti(f"Model <b>{model_teks}</b>: rentang 80% untuk minggu ke-{H} <b>{T.pct(lo)}</b> s.d. <b>{T.pct(hi)}</b> dari "
           f"harga minggu terakhir · keandalan <b>{kd}</b>.")
    if peringatan:
        T.tafsir("⚠️ <b>Baca dengan hati-hati:</b> " + "; ".join(peringatan) + ". Model dipilih karena unggul pada 26 "
                 "titik uji saja, yang bisa kebetulan. Bandingkan dengan garis model naif.", "awas")
    with T.selengkapnya("Cara membaca perkiraan ini"):
        T.catatan(f"{inti} Rentang 80% untuk minggu ke-{H}: <b>{T.pct(lo)}</b> s.d. <b>{T.pct(hi)}</b> dari harga minggu "
                  f"terakhir; lebarnya diambil dari besar kesalahan model ini pada uji mundur. Galat rata-rata "
                  f"{T.angka(r.mape_uji_persen, 2)}% → keandalan <b>{kd}</b>. Harga sebenarnya bisa berada di luar rentang ini.")
    st.write("")

T.judul_grafik("Ringkasan perkiraan")
T.tabel(pd.DataFrame(ringkas))
T.catatan("Keandalan: tinggi bila galat uji < 3%, sedang 3–10%, rendah > 10%. Batas ini kesepakatan tampilan, bukan "
          "standar statistik. Horizon 4 minggu memakai hasil analisis utama (Issue 6); 8 dan 12 minggu memakai analisis "
          "lanjutan dengan aturan yang sama.")

# ------------------------------------------------------------------ 02 evaluasi per horizon
T.bagian("02", "Seberapa andal tiap horizon?", "Setiap horizon diuji terpisah dengan uji mundur pada 26 titik waktu.")
if lanjut:
    ak = lanjut["prediksi_horizon_akurasi"]
    akp = ak[ak.komoditas.isin(pilihan)]
    naif = akp[akp.model == "naif"].set_index(["komoditas", "horizon_minggu"]).mape_persen
    dp = akp[akp.dipakai].set_index(["komoditas", "horizon_minggu"])
    dp = dp.assign(naif=naif, unggul=lambda x: (1 - x.mape_persen / x.naif) * 100, andal=lambda x: x.mape_persen.map(keandalan))
    rows = []
    for h, g in dp.groupby(level="horizon_minggu"):
        rows.append({"Horizon": f"{h} minggu", "Komoditas": len(g), "Median galat model naif (%)": g.naif.median(),
                     "Median galat model dipakai (%)": g.mape_persen.median(),
                     "Komoditas bukan naif": int((g.model != "naif").sum()),
                     "Keandalan tinggi / sedang / rendah": f"{(g.andal == 'tinggi').sum()} / {(g.andal == 'sedang').sum()} / "
                                                           f"{(g.andal == 'rendah').sum()}",
                     "Galat terbesar": f"{g.mape_persen.idxmax()[0]} ({T.angka(g.mape_persen.max(), 1)}%)"})
    T.tabel(pd.DataFrame(rows))
    r4, r12 = rows[0], rows[-1]
    T.inti(f"Makin jauh ke depan, makin besar galatnya: median galat model naif naik dari "
           f"{T.angka(r4['Median galat model naif (%)'], 2)}% (4 minggu) menjadi "
           f"{T.angka(r12['Median galat model naif (%)'], 2)}% (12 minggu). Perkiraan 12 minggu <b>tidak sama andalnya</b> "
           "dengan 4 minggu dan sebaiknya dibaca sebagai arah kasar.")
    with T.selengkapnya("Keterbatasan & keterangan per horizon"):
        st.markdown("Uji mundur (*rolling origin*): model 'berpura-pura' berada di 26 titik waktu terakhir yang masih punya "
                    "data H minggu sesudahnya, meramal, lalu dibandingkan dengan harga yang benar-benar terjadi.\n\n"
                    "**Keterbatasan:** hanya 26 titik uji per horizon, titik uji horizon 12 minggu berakhir 12 minggu "
                    "sebelum data terakhir, dan model hanya memakai harga masa lalu (tidak tahu cuaca, kebijakan, atau hari "
                    "raya yang bergeser).\n\n"
                    "- **4 minggu:** paling andal; dipakai untuk saran waktu beli.\n"
                    "- **8 minggu:** galat sekitar 1,5–2× lebih besar; pakai untuk perencanaan kasar.\n"
                    "- **12 minggu (± 3 bulan):** galat terbesar; untuk cabai dan bawang merah rentangnya sangat lebar "
                    "sehingga hampir tidak memberi informasi.")

T.bagian("03", "Bandingkan model untuk satu komoditas", "Galat tiap model pada tiap horizon, dibanding model naif.")
if lanjut:
    ke = st.selectbox("Komoditas", pk + [x for x in pilihan if x not in pk], key="pr_eval")
    a = ak[ak.komoditas == ke].copy()
    a["Model"] = a.model.map(NAMA_MODEL)
    mp = a.pivot(index="Model", columns="horizon_minggu", values="mape_persen")
    dip = a[a.dipakai].set_index("horizon_minggu").Model
    c1, c2 = T.kolom([1.2, 1])
    with c1:
        fig = go.Figure()
        for j, (nm, row) in enumerate(mp.iterrows()):
            terpakai = [dip.get(h) == nm for h in mp.columns]
            fig.add_trace(go.Bar(x=[f"{h} minggu" for h in mp.columns], y=row.values, name=nm,
                                 marker=dict(color=WARNA_MODEL[nm],
                                             line=dict(color=[T.ARANG if t else "rgba(0,0,0,0)" for t in terpakai], width=2)),
                                 hovertemplate=nm + " · %{x}: MAPE %{y:.2f}%<extra></extra>"))
        T.gaya(fig, ytitle="Galat rata-rata (MAPE, %)", tinggi=380)
        fig.update_yaxes(tickformat=".1f")
        fig.update_layout(barmode="group", hovermode="closest", legend=dict(font=dict(size=11)), margin=dict(t=80))
        st.plotly_chart(fig, config=T.CFG)
        T.catatan("Batang bergaris tepi gelap = model yang dipakai untuk horizon itu.")
    with c2:
        a["vs naif"] = a.horizon_minggu.map(a[a.model == "naif"].set_index("horizon_minggu").mape_persen)
        a["Lebih akurat dari naif (%)"] = ((1 - a.mape_persen / a["vs naif"]) * 100).round(1)
        tb = a[["horizon_minggu", "Model", "mae", "rmse", "mape_persen", "Lebih akurat dari naif (%)", "dipakai"]] \
            .sort_values(["horizon_minggu", "mape_persen"])
        T.tabel(tb.rename(columns={"horizon_minggu": "Horizon", "mae": "MAE (Rp)", "rmse": "RMSE (Rp)",
                                   "mape_persen": "MAPE (%)", "dipakai": "Dipakai"}), height=380)
    naif4 = mp.loc[NAMA_MODEL["naif"]]
    T.inti(f"Untuk <b>{ke}</b>, galat model naif naik dari {T.angka(naif4.get(4), 2)}% (4 minggu) ke "
           f"{T.angka(naif4.get(12), 2)}% (12 minggu): makin jauh ke depan, makin tidak pasti.")
    with T.selengkapnya("Aturan pemilihan model & arti metrik"):
        T.catatan("Aturan kelompok: model naif dipakai <b>kecuali</b> ada model lain dengan galat ≥10% lebih kecil, supaya "
                  "tidak memilih model rumit yang hanya kebetulan cocok. MAE dan RMSE dalam rupiah; RMSE lebih menghukum "
                  "meleset besar.")
with T.selengkapnya("Model yang dipakai per komoditas (horizon 4 minggu)"):
    akr = hasil["prediksi_akurasi"]
    tabel = akr[akr.dipakai & akr.komoditas.isin(pilihan)].sort_values("mape_persen")[["komoditas", "model", "mape_persen"]]
    tabel["Keandalan"] = tabel.mape_persen.map(keandalan)
    T.tabel(tabel.assign(model=tabel.model.map(NAMA_MODEL)).rename(columns={
        "komoditas": "Komoditas", "model": "Model dipakai", "mape_persen": "Galat rata-rata (MAPE, %)"}))
    T.catatan("Galat besar pada cabai menunjukkan harganya sulit diprediksi; perkiraannya sebaiknya dibaca sebagai "
              "rentang, bukan angka pasti. Model tidak mengetahui kejadian di luar data harga (cuaca, kebijakan, dsb.).")
