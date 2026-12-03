"""Analitik DESKRIPTIF — Apa yang terjadi pada harga pangan?"""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from komponen import data as D
from komponen import tema as T

bulanan, mingguan, terbaru, hasil, lanjut = D.semua()
F = D.filter_aktif()
kat, pilihan, kom, th = F["kat"], F["pilihan"], F["kom"], F["th"]
TGL = terbaru.tanggal.max()

T.kepala("Analitik deskriptif", "Apa yang terjadi pada harga pangan?",
         "Gambaran harga 21 komoditas: harga terbaru, peringkat, tren jangka panjang, sebaran per tahun, dan seberapa "
         "stabil harganya.")

# ------------------------------------------------------------------ 01 harga terbaru (fitur lama, dipertahankan)
T.bagian("01", "Harga terbaru",
         f"Harga 20 hari kerja terakhir, s.d. {TGL.day} {D.BULAN_PANJANG[TGL.month - 1]} {TGL.year}.")
fig = go.Figure()
for i, k in enumerate(kom):
    t = terbaru[terbaru.komoditas == k]
    fig.add_trace(go.Scatter(x=t.tanggal, y=t.harga, name=k, mode="lines+markers",
                             line=dict(color=T.SERI[i], width=2.5), marker=dict(size=6),
                             hovertemplate="%{y:,.0f}<extra>" + k + "</extra>"))
st.plotly_chart(T.gaya(fig, ytitle="Rp per kg/liter"), config=T.CFG)
T.catatan("Hanya hari kerja (Senin–Jumat). Hari tanpa data tidak ditampilkan.")

rows = []
for k in pilihan:
    r = D.ringkas_komoditas(k, terbaru, mingguan, bulanan)
    row = {"Komoditas": k, "Kategori": r["kategori"], "Harga terbaru (Rp)": r["harga"], "Satuan": D.satuan(k),
           "vs minggu lalu (%)": r["vs_minggu"], "vs tahun lalu (%)": r["vs_tahun"],
           "vs rata-rata 12 bulan (%)": r["vs_rata12"]}
    rows.append(row)
T.judul_grafik("Semua komoditas" + ("" if kat == "Semua kategori" else f" — {kat}"),
               "Klik judul kolom untuk mengurutkan.")
T.tabel(pd.DataFrame(rows))
T.catatan("Saran kapan membeli ada di halaman Rencana Belanja (saran versi awal Issue 6 tetap tersedia di sana).")

# ------------------------------------------------------------------ 02 profil statistik
T.bagian("02", "Profil statistik tiap komoditas",
         "Ringkasan seluruh harga harian 1 Jan 2018 – 27 Nov 2026 (data hariannya sendiri tidak ditampilkan).")
if not lanjut:
    T.tafsir("Hasil analisis lanjutan belum tersedia (jalankan <code>scripts/analisis_lanjutan.py</code>).", "awas")
else:
    st_ = lanjut["deskriptif_statistik"]
    st_ = st_[st_.komoditas.isin(pilihan)]
    tab = st_[["komoditas", "satuan", "rata_rata", "median", "simpangan_baku", "cv_keseluruhan_persen", "harga_min",
               "tanggal_min", "harga_max", "tanggal_max", "hari_terisi", "persen_kosong"]]
    T.tabel(tab.rename(columns={
        "komoditas": "Komoditas", "satuan": "Satuan", "rata_rata": "Rata-rata (Rp)", "median": "Median (Rp)",
        "simpangan_baku": "Simpangan baku (Rp)", "cv_keseluruhan_persen": "Koef. variasi (%)", "harga_min": "Terendah (Rp)",
        "tanggal_min": "Tgl terendah", "harga_max": "Tertinggi (Rp)", "tanggal_max": "Tgl tertinggi",
        "hari_terisi": "Hari terisi", "persen_kosong": "Data kosong (%)"}))
    kosong = st_.sort_values("persen_kosong", ascending=False).iloc[0]
    T.inti(f"Data kosong tertinggi: <b>{kosong.komoditas}</b> ({T.angka(kosong.persen_kosong)}% hari kerja). "
           "Hari kosong tidak diisi tebakan.")
    with T.selengkapnya("Cara membaca tabel"):
        T.catatan("Koefisien variasi (simpangan baku ÷ rata-rata) di sini dihitung untuk seluruh periode 2018–2026, "
                  "sehingga ikut memuat kenaikan jangka panjang. Tanggal terendah/tertinggi adalah kemunculan pertama "
                  "nilai itu.")

# ------------------------------------------------------------------ 03 peringkat
T.bagian("03", "Peringkat komoditas", "Pilih ukuran untuk mengurutkan komoditas.")
b_akhir = bulanan.bulan.max()
piv = bulanan.pivot(index="bulan", columns="komoditas", values="harga")
UKURAN = {"Harga terbaru (Rp/kg atau liter)": D.harga_terakhir(terbaru)}
if hasil:
    ds = hasil["deskriptif_ringkasan"].set_index("komoditas")
    UKURAN["Naik-turun dalam setahun (CV, %)"] = ds.cv_dalam_tahun_persen
    UKURAN["Perubahan rata-rata 2018 → 2026 (%)"] = ds.perubahan_persen
UKURAN[f"Perubahan tahunan ({D.BULAN[b_akhir.month - 1]} {b_akhir.year} vs tahun lalu, %)"] = \
    (piv.loc[b_akhir] / piv.loc[b_akhir - pd.DateOffset(years=1)] - 1) * 100
UKURAN[f"Perubahan bulanan ({D.BULAN[b_akhir.month - 1]} vs bulan sebelumnya, %)"] = \
    (piv.loc[b_akhir] / piv.loc[b_akhir - pd.DateOffset(months=1)] - 1) * 100
c1, c2 = T.kolom([2, 1])
uk = c1.selectbox("Urutkan menurut", list(UKURAN), key="rank_ukuran")
arah = c2.radio("Urutan", ["Tertinggi dulu", "Terendah dulu"], horizontal=True, key="rank_arah")
s = UKURAN[uk].reindex(pilihan).dropna().sort_values(ascending=(arah == "Terendah dulu"))
persen = "%" in uk
warna = [(T.NAIK if v > 0 else T.TURUN) if persen and "CV" not in uk else T.HUTAN for v in s.values]
fig = go.Figure(go.Bar(x=s.values, y=s.index, orientation="h", marker=dict(color=warna),
                       hovertemplate="<b>%{y}</b>: %{x:,.1f}<extra></extra>" if persen else
                       "<b>%{y}</b>: Rp%{x:,.0f}<extra></extra>"))
T.gaya(fig, xtitle=uk, tinggi=max(260, 26 * len(s) + 60))
fig.update_yaxes(tickformat=None, showgrid=False, autorange="reversed")
fig.update_xaxes(tickformat=",.1f" if persen else ",.0f", showgrid=True, gridcolor=T.GARIS)
fig.update_layout(hovermode="closest")
st.plotly_chart(fig, config=T.CFG)
if len(s):
    atas, bawah = s.index[0], s.index[-1]
    fmt = (lambda v: T.angka(v) + ("%" if "CV" in uk else "") if "CV" in uk else T.pct(v)) if persen else T.rp
    T.inti(f"Menurut ukuran <b>{uk.split(' (')[0].lower()}</b>, urutan teratas adalah <b>{atas}</b> ({fmt(s.iloc[0])}) "
           f"dan terbawah <b>{bawah}</b> ({fmt(s.iloc[-1])}).")
    T.catatan("Harga per kg/liter antar komoditas tidak setara nilai gizinya; peringkat ini hanya membandingkan harga.")

# ------------------------------------------------------------------ 04 tren
T.bagian("04", "Tren harga", "Pilih tingkat waktu. Rentang tahun mengikuti panel Filter.")
gran = st.radio("Tingkat waktu", ["Bulanan", "Tahunan", "Mingguan (26 minggu terakhir)", "Harian (20 hari kerja terakhir)"],
                horizontal=True, key="tren_gran")
fig = go.Figure()
for i, k in enumerate(kom):
    if gran == "Bulanan":
        d = bulanan[(bulanan.komoditas == k) & bulanan.bulan.dt.year.between(*th)]
        x, y, fx = d.bulan, d.harga, "%m/%Y"
    elif gran == "Tahunan":
        if lanjut:
            d = lanjut["deskriptif_kuantil_tahunan"]
            d = d[(d.komoditas == k) & d.tahun.between(*th)]
            x, y, fx = d.tahun.astype(str), d.rata_rata, None
        else:
            d = bulanan[(bulanan.komoditas == k) & bulanan.bulan.dt.year.between(*th)]
            d = d.groupby(d.bulan.dt.year).harga.mean()
            x, y, fx = d.index.astype(str), d.values, None
    elif gran.startswith("Mingguan"):
        d = mingguan[mingguan.komoditas == k]
        x, y, fx = d.akhir_minggu, d.harga, "%d/%m/%Y"
    else:
        d = terbaru[terbaru.komoditas == k]
        x, y, fx = d.tanggal, d.harga, "%d/%m/%Y"
    fig.add_trace(go.Scatter(x=x, y=y, name=k, mode="lines+markers" if gran != "Bulanan" else "lines",
                             line=dict(color=T.SERI[i], width=2.5),
                             hovertemplate=("%{x|" + fx + "}" if fx else "%{x}") + ": %{y:,.0f}<extra>" + k + "</extra>"))
st.plotly_chart(T.gaya(fig, ytitle="Rp per kg/liter (rata-rata)"), config=T.CFG)
if gran == "Tahunan":
    T.catatan("Rata-rata seluruh hari kerja dalam setahun; 2026 hanya s.d. 27 November.")

T.judul_grafik("Perubahan dibanding bulan yang sama tahun lalu", "Di atas 0 = lebih mahal daripada setahun sebelumnya.")
yoy = (piv / piv.shift(12) - 1) * 100
fig = go.Figure()
for i, k in enumerate(kom):
    s = yoy[k][yoy.index.year >= max(th[0], 2019)]
    s = s[s.index.year <= th[1]]
    fig.add_trace(go.Scatter(x=s.index, y=s.values, name=k, mode="lines", line=dict(color=T.SERI[i], width=2),
                             hovertemplate="%{x|%m/%Y}: %{y:+.1f}%<extra>" + k + "</extra>"))
fig.add_hline(y=0, line=dict(color=T.ABU, width=1))
T.gaya(fig, ytitle="% vs bulan sama tahun lalu", tinggi=320)
fig.update_yaxes(tickformat="+.0f", ticksuffix="%")
st.plotly_chart(fig, config=T.CFG)
k0 = kom[0]
s0 = yoy[k0].dropna()
if len(s0):
    T.inti(f"<b>{k0}</b>: perubahan tahunan terbaru {T.pct(s0.iloc[-1])} ({T.bln(s0.index[-1])}). "
           f"Tertinggi {T.pct(s0.max())} ({T.bln(s0.idxmax())}), terendah {T.pct(s0.min())} ({T.bln(s0.idxmin())}).")

# ------------------------------------------------------------------ 05 sebaran & periode ekstrem
T.bagian("05", "Sebaran harga per tahun", "Seberapa lebar harga harian bergerak dalam setahun, dan kapan termahal/termurah.")
k_seb = st.selectbox("Komoditas", kom + [x for x in pilihan if x not in kom], key="seb_kom")
if lanjut:
    q = lanjut["deskriptif_kuantil_tahunan"]
    q = q[q.komoditas == k_seb]
    fig = go.Figure(go.Box(x=q.tahun.astype(str), q1=q.p25, median=q["median"], q3=q.p75, lowerfence=q.p10,
                           upperfence=q.p90, mean=q.rata_rata, boxmean=True, marker_color=T.HUTAN,
                           fillcolor="rgba(143,169,138,.35)", line=dict(color=T.HUTAN), name=k_seb,
                           hoverinfo="y"))
    T.gaya(fig, ytitle=f"Rp per {D.satuan(k_seb)}", tinggi=360)
    fig.update_layout(hovermode="closest", showlegend=False)
    st.plotly_chart(fig, config=T.CFG)
    lebar = ((q.p90 - q.p10) / q["median"] * 100)
    T.inti(f"Rentang p10–p90 terlebar pada <b>{q.tahun.iloc[lebar.values.argmax()]}</b> ({T.angka(lebar.max())}% dari "
           f"median), tersempit pada <b>{q.tahun.iloc[lebar.values.argmin()]}</b> ({T.angka(lebar.min())}%).")
    T.catatan("Kotak = 50% hari di tengah (p25–p75), garis tengah = median, garis putus = rata-rata, ujung garis = "
              "p10 dan p90 (bukan nilai ekstrem).")
s = bulanan[bulanan.komoditas == k_seb].set_index("bulan").harga
st.write("")
c1, c2 = T.kolom(2)
for c, judul, fn in [(c1, "3 bulan termahal", s.nlargest), (c2, "3 bulan termurah", s.nsmallest)]:
    with c:
        T.judul_grafik(judul)
        T.tabel(fn(3).rename("Rata-rata (Rp)").rename_axis("Bulan").reset_index().assign(Bulan=lambda x: x.Bulan.map(T.bln)))

# ------------------------------------------------------------------ 06 kestabilan (fitur lama, dipertahankan)
if hasil:
    T.bagian("06", "Seberapa naik-turun harganya dalam setahun?",
             "Rata-rata koefisien variasi harga harian per tahun, 2018–2026. Batang lebih panjang = kurang stabil.")
    d = hasil["deskriptif_ringkasan"]
    d = d[d.komoditas.isin(pilihan)].sort_values("cv_dalam_tahun_persen")
    fig = go.Figure(go.Bar(x=d.cv_dalam_tahun_persen, y=d.komoditas, orientation="h",
                           marker=dict(color=[T.NAIK if v >= 10 else T.ABU for v in d.cv_dalam_tahun_persen]),
                           customdata=np.c_[d.rata_2018, d.rata_2026, d.perubahan_persen],
                           hovertemplate="<b>%{y}</b><br>Koefisien variasi %{x:.1f}%<br>Rata-rata 2018 Rp%{customdata[0]:,.0f} → "
                                         "2026 Rp%{customdata[1]:,.0f} (%{customdata[2]:+.1f}%)<extra></extra>"))
    T.gaya(fig, xtitle="Koefisien variasi rata-rata per tahun (%)", tinggi=max(260, 26 * len(d) + 60))
    fig.update_yaxes(tickformat=None, showgrid=False)
    fig.update_layout(hovermode="closest")
    st.plotly_chart(fig, config=T.CFG)
    if len(d):
        top = d.iloc[-1]
        T.inti(f"<b>{top.komoditas}</b> paling tidak stabil (CV {T.angka(top.cv_dalam_tahun_persen)}%), jadi perlu lebih "
               f"diperhatikan saat merencanakan belanja mingguan. Yang paling stabil: <b>{d.iloc[0].komoditas}</b> "
               f"(CV {T.angka(d.iloc[0].cv_dalam_tahun_persen)}%).")
        T.catatan("Terakota = berfluktuasi tinggi (≥10%).")
