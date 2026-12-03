"""Halaman Ringkasan: kondisi harga terbaru, temuan utama, dan peta rujukan Kota Semarang."""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from komponen import data as D
from komponen import tema as T

bulanan, mingguan, terbaru, hasil, lanjut = D.semua()
F = D.filter_aktif()
kom = F["kom"]
TGL = terbaru.tanggal.max()
tgl_teks = f"{TGL.day} {D.BULAN_PANJANG[TGL.month - 1]} {TGL.year}"

T.kepala(f"PIHPS Bank Indonesia · Pasar tradisional Kota Semarang · data s.d. {tgl_teks}",
         "Belanja Hemat Bergizi Semarang",
         "Pantauan harga 21 bahan pangan pokok sejak 2018: apa yang terjadi, mengapa polanya muncul, ke mana arahnya, "
         "dan kapan sebaiknya berbelanja supaya anggaran mingguan tetap cukup.")

# ------------------------------------------------------------------ KPI
cards = []
for i, k in enumerate(kom):
    r = D.ringkas_komoditas(k, terbaru, mingguan, bulanan)
    cards.append(T.kartu(k, f"{T.rp(r['harga'])}<small>/{D.satuan(k)}</small>",
                         f"{T.pct(r['vs_minggu'])} vs minggu lalu<br>{T.pct(r['vs_rata12'])} vs rata-rata 12 bulan",
                         T.SERI[i]))
if hasil:
    pk = hasil["preskriptif_paket"]
    akt = pk[pk.jenis == "aktual"]
    a = akt.iloc[-1]
    lalu = akt[akt.bulan == f"{int(a.bulan[:4]) - 1}{a.bulan[4:]}"]
    sub = f"contoh 1 orang · {T.bln(a.bulan + '-01')}"
    if len(lalu):
        sub += f"<br>{T.pct((a.biaya_paket / lalu.biaya_paket.iloc[0] - 1) * 100)} vs tahun lalu"
    cards.append(T.kartu("Paket bahan pokok / minggu", T.rp(a.biaya_paket), sub, T.KUNING))
st.write("")
T.baris_kartu(cards)
st.write("")
T.catatan("Harga = rata-rata Kota Semarang (bukan per pasar), hari kerja terakhir yang tersedia. "
          "Pilih komoditas lain di panel Filter (di ponsel: ikon » di kiri atas).")

# ------------------------------------------------------------------ temuan utama
T.bagian("01", "Yang perlu diketahui minggu ini",
         "Tiga temuan dihitung otomatis dari data terbaru dan pola 2018–2025.")
temuan = []
w = mingguan.sort_values("akhir_minggu")
ch = w.groupby("komoditas").harga.apply(lambda s: (s.iloc[-1] / s.iloc[-2] - 1) * 100 if len(s) > 1 else np.nan).dropna()
if len(ch):
    naik, turun = ch.idxmax(), ch.idxmin()
    temuan.append(f"<b>{naik}</b> paling naik minggu ini ({T.pct(ch[naik])} dari minggu sebelumnya); "
                  f"yang paling turun <b>{turun}</b> ({T.pct(ch[turun])}).")
if hasil:
    ib = hasil["diagnostik_bulan"].pivot(index="komoditas", columns="bulan", values="indeks")
    b_kini, b_depan = TGL.month, TGL.month % 12 + 1
    pola = ((ib[b_depan] / ib[b_kini] - 1) * 100).sort_values(ascending=False)
    temuan.append(f"Secara historis, harga <b>{pola.index[0]}</b> pada {D.BULAN_PANJANG[b_depan - 1]} rata-rata "
                  f"{T.pct(pola.iloc[0])} dibanding {D.BULAN_PANJANG[b_kini - 1]} (pola 2018–2025, bukan kepastian). "
                  f"{(pola >= 3).sum()} dari {len(pola)} komoditas biasanya naik ≥3% pada bulan itu.")
    if len(lalu):
        temuan.append(f"Paket bahan pokok contoh (1 orang/minggu) kini {T.rp(a.biaya_paket)}, "
                      f"{T.pct((a.biaya_paket / lalu.biaya_paket.iloc[0] - 1) * 100)} dibanding bulan yang sama tahun lalu. "
                      f"Paket ini asumsi jumlah belanja, bukan standar gizi.")
cols = T.kolom(len(temuan) or 1)
for i, (c, t) in enumerate(zip(cols, temuan)):
    c.markdown(f'<div class="temuan"><div class="n">{i + 1}</div><div class="t">{t}</div></div>', unsafe_allow_html=True)

# ------------------------------------------------------------------ peta
T.bagian("02", "Kota Semarang dalam peta",
         "Rujukan 16 kecamatan. Harga PIHPS adalah satu angka rata-rata untuk seluruh kota, jadi peta sengaja tidak "
         "diwarnai menurut harga.")
geo = D.muat_geo()
if geo is None:
    T.tafsir("Berkas batas kecamatan belum tersedia.", "awas")
else:
    kec = [f["properties"] for f in geo["features"]]
    nama = [p["kecamatan"] for p in kec]

    def titik_tengah(g):
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        ring = max((p[0] for p in polys), key=len)
        a = np.array(ring)
        return a[:, 1].mean(), a[:, 0].mean()

    pusat = [titik_tengah(f["geometry"]) for f in geo["features"]]
    # geser sedikit label kecamatan kecil di pusat kota agar tidak bertumpuk (hanya posisi label, bukan batas wilayah)
    GESER = {"Gajahmungkur": (0.002, -0.009), "Candisari": (-0.004, 0.006), "Gayamsari": (-0.006, 0.007),
             "Semarang Tengah": (0.001, -0.005), "Semarang Timur": (0.003, 0.004)}
    pusat = [(la + GESER.get(n, (0, 0))[0], lo + GESER.get(n, (0, 0))[1]) for (la, lo), n in zip(pusat, nama)]
    c1, c2 = T.kolom([1.6, 1])
    with c2:
        st.write("")
        pilih = st.selectbox("Sorot kecamatan", ["(tidak ada)"] + sorted(nama), key="peta_kec")
        if pilih != "(tidak ada)":
            p = next(x for x in kec if x["kecamatan"] == pilih)
            st.markdown(f"**Kecamatan {pilih}**  \nKode Kemendagri `{p['kode_kemendagri']}` · kode BPS `{p['kode_bps']}`")
            T.tafsir(f"Data harga untuk Kecamatan {pilih} <b>tidak tersedia</b>. Angka di dashboard ini berlaku untuk "
                     "Kota Semarang secara keseluruhan.", "awas")
        n_hari = int(lanjut["deskriptif_statistik"].jumlah_hari.max()) if lanjut else None
        st.write("")
        st.markdown('<div class="overline">Cakupan data tingkat kota</div>', unsafe_allow_html=True)
        st.markdown(f"- 21 komoditas pokok dalam 10 kategori\n"
                    + (f"- {n_hari:,} hari kerja pengamatan (2018–2026)\n".replace(",", ".") if n_hari else "")
                    + f"- Pasar tradisional, laporan harian PIHPS\n- Data terakhir: {tgl_teks}")
        with T.selengkapnya("Tentang peta ini"):
            T.catatan("Batas wilayah: Geoportal Kota Semarang — Batas Administrasi Kecamatan 1:25.000 (Distaru). "
                      "Bila kelak tersedia data harga resmi per pasar atau per kecamatan, peta ini bisa dipakai untuk "
                      "menampilkannya.")
    with c1:
        z = [1 if n == pilih else 0 for n in nama]
        # Poligon digambar langsung dari GeoJSON resmi (bujur = x, lintang = y, skala sama) — tanpa ubin peta atau
        # berkas dasar dari internet, jadi tetap tampil di koneksi lambat dan perangkat tanpa WebGL.
        fig = go.Figure()
        for f, p, zi in zip(geo["features"], kec, z):
            g = f["geometry"]
            for poly in (g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]):
                ring = np.array(poly[0])
                fig.add_trace(go.Scatter(
                    x=ring[:, 0], y=ring[:, 1], mode="lines", fill="toself", hoveron="fills",
                    fillcolor=T.KUNING if zi else "#DCE4D3", line=dict(color=T.HUTAN, width=1),
                    name=p["kecamatan"], text=(f"<b>Kec. {p['kecamatan']}</b><br>Kode Kemendagri {p['kode_kemendagri']} · "
                                               f"BPS {p['kode_bps']}<br>Harga: rata-rata kota (tidak ada data per kecamatan)"),
                    hoverinfo="text"))
        fig.add_trace(go.Scatter(x=[c[1] for c in pusat], y=[c[0] for c in pusat], mode="text", hoverinfo="skip",
                                 text=[n.replace("Semarang ", "Smg ") for n in nama],
                                 textfont=dict(size=10.5, color=T.ARANG, family="IBM Plex Sans, Arial, sans-serif")))
        fig.update_xaxes(visible=False)
        fig.update_yaxes(visible=False, scaleanchor="x", scaleratio=1.0075)   # koreksi kecil 1/cos(7°)
        fig.update_layout(height=470, margin=dict(l=0, r=0, t=0, b=0), showlegend=False, hovermode="closest",
                          paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", dragmode=False)
        st.plotly_chart(fig, config={"displaylogo": False, "scrollZoom": False, "displayModeBar": False})

# ------------------------------------------------------------------ empat pertanyaan
T.bagian("03", "Jelajahi empat pertanyaan analitik")
navs = [("halaman/deskriptif.py", "📊 Apa yang terjadi?", "Tren, peringkat, sebaran, dan kestabilan harga (deskriptif)."),
        ("halaman/diagnostik.py", "🔍 Mengapa?", "Pola musiman, Idul Fitri, hubungan antar komoditas, anomali (diagnostik)."),
        ("halaman/prediktif.py", "🔮 Ke depan", "Perkiraan 4–12 minggu beserta rentang ketidakpastian (prediktif)."),
        ("halaman/rencana.py", "🧺 Rencana Belanja", "Kapan membeli, perencana anggaran, simulasi (preskriptif).")]
cols = T.kolom(4, gap="medium")
for c, (p, judul, ket) in zip(cols, navs):
    if not (D.DIR / p).exists():
        continue
    with c:
        st.page_link(p, label=judul)
        T.catatan(ket)
