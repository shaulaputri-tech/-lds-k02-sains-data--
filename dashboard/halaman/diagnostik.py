"""Analitik DIAGNOSTIK — Mengapa pola harga itu muncul (sejauh yang bisa ditunjukkan data)?"""
import math

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from komponen import data as D
from komponen import tema as T

bulanan, mingguan, terbaru, hasil, lanjut = D.semua()
F = D.filter_aktif()
kat, pilihan, kom, th = F["kat"], F["pilihan"], F["kom"], F["th"]
KAT = D.kategori_dari(bulanan)

T.kepala("Analitik diagnostik", "Mengapa pola harga itu muncul?",
         "Menyelidiki kapan harga bergerak, apakah gerakannya berulang, komoditas mana yang bergerak bersama, dan "
         "pergerakan mana yang tidak biasa.")
T.lencana([("Tingkat bukti:", "pola teramati · asosiasi · dugaan"), ("Klaim sebab-akibat:", "tidak ada")])
with T.selengkapnya("Batas pembuktian"):
    T.catatan("Data PIHPS hanya berisi harga dan tanggal — tanpa data cuaca, panen, stok, distribusi, atau permintaan. "
              "Karena itu halaman ini membedakan: <b>pola teramati</b> (terlihat di data), <b>asosiasi</b> (dua hal "
              "bergerak bersama), dan <b>dugaan</b> yang masih perlu data lain. Tidak ada klaim sebab-akibat.")

piv = bulanan.pivot(index="bulan", columns="komoditas", values="harga").sort_index()
tab1, tab2, tab3, tab4 = st.tabs(["Pergerakan harga", "Musiman & Idul Fitri", "Hubungan antar komoditas",
                                  "Gejolak & anomali"])

# ================================================================== 01 penyelidik pergerakan
with tab1:
    T.bagian("01", "Penyelidik pergerakan harga",
             "Kapan harga naik atau turun, seberapa besar, berapa lama, dan apakah gerakan serupa terjadi di tahun lain.")
    c1, c2 = T.kolom([2, 1])
    k = c1.selectbox("Komoditas", kom + [x for x in pilihan if x not in kom], key="dg_kom")
    ambang = c2.slider("Perubahan minimal episode (%)", 5, 50, 15, 5, key="dg_ambang")
    s = piv[k].dropna()
    tanda = np.sign(np.diff(s.values))          # arah perubahan dari bulan i ke i+1
    eps, i = [], 0
    while i < len(tanda):
        j = i
        while j + 1 < len(tanda) and tanda[j + 1] == tanda[i]:
            j += 1
        arah, i0, i1 = tanda[i], i, j + 1       # episode: dari s[i0] ke s[i1]
        ubah = (s.iloc[i1] / s.iloc[i0] - 1) * 100
        if arah != 0 and abs(ubah) >= ambang:
            awal, akhir = s.index[i0], s.index[i1]
            sama = total = 0                    # bulan kalender yang sama di tahun lain: searah?
            for yr in sorted(set(s.index.year)):
                t0 = awal.replace(year=yr)
                t1 = akhir.replace(year=yr + (akhir.year - awal.year))
                if yr != awal.year and t0 in s.index and t1 in s.index:
                    total += 1
                    sama += int(np.sign(s[t1] - s[t0]) == arah)
            eps.append({"Arah": "Naik" if arah > 0 else "Turun", "Dari": T.bln(awal),
                        "Sampai": T.bln(akhir), "Lama (bulan)": i1 - i0,
                        "Harga awal (Rp)": s.iloc[i0], "Harga akhir (Rp)": s.iloc[i1], "Perubahan (%)": round(ubah, 1),
                        "Searah di tahun lain": f"{sama} dari {total}", "_t0": awal, "_t1": akhir,
                        "_r": sama / total if total else 0})
        i = j + 1
    eps = pd.DataFrame(eps)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=s.index, y=s.values, mode="lines", line=dict(color=T.ARANG2, width=1.6), name=k,
                             hovertemplate="%{x|%m/%Y}: %{y:,.0f}<extra></extra>"))
    for _, e in eps.iterrows():
        seg = s[e._t0:e._t1]
        fig.add_trace(go.Scatter(x=seg.index, y=seg.values, mode="lines", showlegend=False, hoverinfo="skip",
                                 line=dict(color=T.NAIK if e.Arah == "Naik" else T.TURUN, width=3.5)))
    T.gaya(fig, ytitle=f"Rp per {D.satuan(k)} (rata-rata bulanan)", tinggi=360)
    fig.update_layout(showlegend=False)
    st.plotly_chart(fig, config=T.CFG)
    if len(eps):
        e = eps.loc[eps["Perubahan (%)"].abs().idxmax()]
        berulang = "cenderung <b>berulang</b>" if e._r >= .5 else "<b>tidak</b> selalu berulang"
        n_naik, n_turun = (eps.Arah == "Naik").sum(), (eps.Arah == "Turun").sum()
        T.bukti(f"Episode terbesar: <b>{k}</b> {e.Arah.lower()} {T.pct(e['Perubahan (%)'])} dari {e.Dari} sampai {e.Sampai} "
                f"({e['Lama (bulan)']} bulan). Ada {n_naik} episode naik dan {n_turun} episode turun ≥{ambang}% sejak 2018.",
                f"Pada bulan kalender yang sama, harga bergerak searah di {e['Searah di tahun lain']} tahun lain → gerakan "
                f"ini {berulang}. Lama rata-rata episode: {T.angka(eps['Lama (bulan)'].mean())} bulan.",
                ringkas=f"Episode terbesar: <b>{k}</b> {e.Arah.lower()} {T.pct(e['Perubahan (%)'])} "
                        f"({e.Dari}–{e.Sampai}); gerakan serupa terjadi di {e['Searah di tahun lain']} tahun lain.")
        with T.selengkapnya(f"Daftar episode ({len(eps)})"):
            T.tabel(eps.drop(columns=["_t0", "_t1", "_r"]).sort_values("Perubahan (%)", key=abs, ascending=False))
            T.catatan("Episode = bulan-bulan berturut-turut dengan arah perubahan yang sama (rata-rata bulanan).")
    else:
        T.inti(f"Tidak ada episode naik/turun beruntun ≥{ambang}% untuk {k}. Coba turunkan ambangnya.")
        T.catatan("Episode = bulan-bulan berturut-turut dengan arah perubahan yang sama (rata-rata bulanan).")

    tahun = sorted(set(s.index.year))
    T.judul_grafik("Pola tiap tahun, Januari–Desember",
                   f"Garis terakota = {tahun[-1]} (s.d. November), garis sage = tahun-tahun sebelumnya.")
    fig = go.Figure()
    for yr in tahun:
        d = s[s.index.year == yr]
        akhir_th = yr == tahun[-1]
        fig.add_trace(go.Scatter(x=[D.BULAN[t.month - 1] for t in d.index], y=d.values, name=str(yr), mode="lines",
                                 line=dict(color=T.NAIK if akhir_th else T.SAGE, width=3 if akhir_th else 1.3),
                                 opacity=1 if akhir_th else .75, hovertemplate=f"{yr} " + "%{x}: %{y:,.0f}<extra></extra>"))
    T.gaya(fig, ytitle=f"Rp per {D.satuan(k)}", tinggi=340)
    fig.update_layout(hovermode="closest", legend=dict(font=dict(size=11)))
    st.plotly_chart(fig, config=T.CFG)

# ================================================================== 02–03 musiman & Idul Fitri
with tab2:
    if not hasil:
        T.tafsir("Hasil analisis utama belum tersedia.", "awas")
    else:
        T.bagian("02", "Pola musiman & akhir tahun",
                 "Indeks musiman = rata-rata harga bulan itu dibanding rata-rata tahunnya, dirata-ratakan 2018–2025.")
        ib = hasil["diagnostik_bulan"]
        ib = ib[ib.komoditas.isin(pilihan)].pivot(index="komoditas", columns="bulan", values="indeks")
        ib.columns = [D.BULAN[c - 1] for c in ib.columns]
        z = (ib - 1) * 100
        c1, c2 = T.kolom([2, 1])
        with c1:
            T.judul_grafik("Bulan mahal & murah", "Terakota = bulan yang biasanya lebih mahal, biru = lebih murah.")
            lim = float(np.nanmax(np.abs(z.values))) if z.size else 1
            fig = go.Figure(go.Heatmap(z=z.values, x=list(z.columns), y=list(z.index), colorscale=T.DIVERGING,
                                       zmin=-lim, zmax=lim, xgap=2, ygap=2,
                                       colorbar=dict(title=dict(text="% vs rata-rata tahun", side="right"), thickness=10),
                                       hovertemplate="<b>%{y}</b> · %{x}: %{z:+.1f}% dari rata-rata tahunannya<extra></extra>"))
            T.gaya(fig, tinggi=max(280, 26 * len(z) + 80))
            fig.update_yaxes(tickformat=None, showgrid=False, autorange="reversed")
            fig.update_xaxes(tickangle=0, tickfont=dict(size=10))
            fig.update_layout(hovermode="closest")
            st.plotly_chart(fig, config=T.CFG)
        with c2:
            T.judul_grafik("Desember dibanding November", "Selisih indeks musiman (poin).")
            nd = (z["Des"] - z["Nov"]).sort_values()
            fig = go.Figure(go.Bar(x=nd.values, y=nd.index, orientation="h",
                                   marker=dict(color=[T.NAIK if v > 0 else T.TURUN for v in nd.values]),
                                   hovertemplate="<b>%{y}</b>: Desember %{x:+.1f} poin vs November<extra></extra>"))
            T.gaya(fig, xtitle="Des vs Nov (poin indeks)", tinggi=max(280, 26 * len(z) + 80))
            fig.update_yaxes(tickformat=None, showgrid=False)
            fig.update_layout(hovermode="closest")
            st.plotly_chart(fig, config=T.CFG)
        if len(nd):
            # konsistensi antar tahun (2018–2025) dari rata-rata bulanan
            bb = bulanan[bulanan.bulan.dt.year <= 2025].assign(th=lambda x: x.bulan.dt.year, bl=lambda x: x.bulan.dt.month)
            pv = bb.pivot_table(index=["komoditas", "th"], columns="bl", values="harga")
            kd = nd.index[-1]
            des_naik = int((pv.loc[kd][12] > pv.loc[kd][11]).sum())
            n_th = int(pv.loc[kd][[11, 12]].dropna().shape[0])
            ks = k if k in ib.index else kd
            idx_th = pv.loc[ks].div(pv.loc[ks].mean(axis=1), axis=0)
            b_max = int(ib.loc[ks].values.argmax()) + 1
            konsisten = int((idx_th[b_max] > 1).sum())
            T.bukti(f"Menjelang akhir tahun, <b>{kd}</b> paling cenderung lebih mahal pada Desember dibanding November "
                    f"({T.pct(nd.iloc[-1])} poin indeks). Bulan termahal rata-rata untuk <b>{ks}</b>: "
                    f"<b>{D.BULAN_PANJANG[b_max - 1]}</b>.",
                    f"Desember lebih mahal dari November untuk {kd} di <b>{des_naik} dari {n_th}</b> tahun. "
                    f"{D.BULAN_PANJANG[b_max - 1]} di atas rata-rata tahunan {ks} di <b>{konsisten} dari {len(idx_th)}</b> tahun.",
                    "Dugaan yang sering disebut (permintaan libur akhir tahun, musim hujan) belum diverifikasi dengan data "
                    "di luar PIHPS, jadi <b>tidak</b> diperlakukan sebagai penyebab.",
                    ringkas=f"<b>{kd}</b> lebih mahal pada Desember dibanding November di <b>{des_naik} dari {n_th}</b> "
                            f"tahun ({T.pct(nd.iloc[-1])} poin indeks).")
        hr = hasil["diagnostik_hari"].groupby("komoditas").selisih_persen.agg(lambda s: s.max() - s.min())
        T.catatan(f"Catatan hari kerja: perbedaan harga antar hari Senin–Jumat sangat kecil (median "
                  f"{T.angka(hr.median(), 2)} poin persen; terbesar {hr.idxmax()}, {T.angka(hr.max(), 2)} poin persen). "
                  "Data akhir pekan tidak tersedia.")

        T.bagian("03", "Menjelang Idul Fitri",
                 "Rata-rata harga 14 hari sebelum Idul Fitri dibanding rata-rata 45–31 hari sebelumnya, 2018–2025.")
        lb = hasil["diagnostik_lebaran"]
        g = (lb[lb.komoditas.isin(pilihan)].groupby("komoditas")
             .agg(rata=("perubahan_persen", "mean"), naik=("perubahan_persen", lambda s: int((s > 0).sum())),
                  n=("perubahan_persen", "count")).reset_index().sort_values("rata"))
        c1, c2 = T.kolom([1.25, 1])
        with c1:
            T.judul_grafik("Rata-rata perubahan menjelang Idul Fitri")
            fig = go.Figure(go.Bar(x=g.rata, y=g.komoditas, orientation="h",
                                   marker=dict(color=[T.NAIK if v > 0 else T.TURUN for v in g.rata]),
                                   customdata=np.c_[g.naik, g.n],
                                   hovertemplate="<b>%{y}</b><br>Rata-rata %{x:+.1f}%<br>Naik di %{customdata[0]} dari "
                                                 "%{customdata[1]} tahun<extra></extra>"))
            T.gaya(fig, xtitle="Perubahan menjelang Idul Fitri (%)", tinggi=max(280, 26 * len(g) + 80))
            fig.update_yaxes(tickformat=None, showgrid=False)
            fig.update_layout(hovermode="closest")
            st.plotly_chart(fig, config=T.CFG)
        with c2:
            T.judul_grafik("Rincian per tahun")
            kl = st.selectbox("Komoditas", g.sort_values("rata", ascending=False).komoditas.tolist(), key="dg_leb",
                              label_visibility="collapsed")
            d = lb[lb.komoditas == kl]
            fig = go.Figure(go.Bar(x=d.tahun.astype(str), y=d.perubahan_persen,
                                   marker=dict(color=[T.NAIK if v > 0 else T.TURUN for v in d.perubahan_persen]),
                                   customdata=np.c_[d.idul_fitri],
                                   hovertemplate="%{x} (Idul Fitri %{customdata[0]}): %{y:+.1f}%<extra></extra>"))
            T.gaya(fig, ytitle="%", tinggi=300)
            fig.update_yaxes(tickformat="+.0f")
            fig.update_layout(hovermode="closest")
            st.plotly_chart(fig, config=T.CFG)
        if lanjut and len(g):
            pb = lanjut["diagnostik_lebaran_pembanding"].set_index("komoditas")
            top = g.assign(r=lambda x: x.naik / x.n).sort_values(["r", "rata"], ascending=False).iloc[0]
            p = pb.loc[top.komoditas]
            p2 = pb.loc[kl]
            sig = pb[pb.index.isin(pilihan) & (pb.p_nilai_uji_tanda < 0.05)].index.tolist()
            T.bukti(f"<b>{top.komoditas}</b> naik menjelang Idul Fitri di {int(top.naik)} dari {int(top.n)} tahun "
                    f"(rata-rata {T.pct(top.rata)}); pada periode biasa ukuran yang sama bermedian "
                    f"{T.pct(p.median_periode_biasa_persen)}.",
                    f"Uji tanda: bila menjelang Idul Fitri sama saja dengan periode biasa (peluang naik "
                    f"{T.angka(p.persen_periode_biasa_naik)}%), peluang naik ≥{int(top.naik)} dari {int(top.n)} tahun hanya "
                    f"<b>p = {T.angka(p.p_nilai_uji_tanda, 4)}</b>. Komoditas dengan p < 0,05: {', '.join(sig) or 'tidak ada'}. "
                    f"Untuk <b>{kl}</b>: p = {T.angka(p2.p_nilai_uji_tanda, 3)}.",
                    "Kenaikan permintaan menjelang hari raya adalah dugaan umum, tetapi tidak ada data permintaan di PIHPS; "
                    "pola ini <b>asosiasi dengan kalender</b>, bukan bukti penyebab.",
                    ringkas=f"<b>{top.komoditas}</b> naik menjelang Idul Fitri di <b>{int(top.naik)} dari {int(top.n)}</b> "
                            f"tahun (rata-rata {T.pct(top.rata)}; uji tanda p = {T.angka(p.p_nilai_uji_tanda, 4)}).")
            with T.selengkapnya("Tabel pembanding periode biasa & metode"):
                T.tabel(pb.loc[pb.index.isin(pilihan)].reset_index().rename(columns={
                    "komoditas": "Komoditas", "rata_menjelang_lebaran_persen": "Menjelang Idul Fitri (%)",
                    "tahun_naik": "Tahun naik", "jumlah_tahun": "Jumlah tahun",
                    "median_periode_biasa_persen": "Median periode biasa (%)", "p75_periode_biasa_persen": "P75 biasa (%)",
                    "p90_periode_biasa_persen": "P90 biasa (%)", "persen_periode_biasa_naik": "Periode biasa naik (%)",
                    "persentil_lebaran_di_periode_biasa": "Persentil Idul Fitri di periode biasa",
                    "jumlah_tanggal_pembanding": "Tanggal pembanding"}))
                st.markdown("- Tanggal Idul Fitri 2018–2025 sesuai penetapan sidang isbat pemerintah: 15-06-2018, "
                            "05-06-2019, 24-05-2020, 13-05-2021, 02-05-2022, 22-04-2023, 10-04-2024, 31-03-2025. "
                            "2026 tidak dipakai.\n"
                            "- Ukuran: rata-rata harga hari kerja 14 hari sebelum tanggal acuan ÷ rata-rata 45–31 hari "
                            "sebelum − 1.\n"
                            "- Pembanding: ukuran yang sama untuk setiap tanggal 2018–2025 yang berjarak lebih dari 60 hari "
                            "dari Idul Fitri.")

# ================================================================== 04 hubungan antar komoditas
with tab3:
    T.bagian("04", "Komoditas mana yang bergerak bersama?",
             "Korelasi perubahan harga bulanan — bukan level harga, agar kenaikan umum karena inflasi tidak membuat "
             "semua komoditas tampak berhubungan.")
    metode = st.radio("Metode", ["Pearson", "Spearman"], horizontal=True, key="dg_kor",
                      help="Pearson: hubungan linear. Spearman: berdasarkan urutan, lebih tahan terhadap lonjakan ekstrem.")
    ch = D.perubahan_bulanan(bulanan)
    ch = ch[(ch.index.year >= th[0]) & (ch.index.year <= th[1])][[c for c in pilihan if c in ch.columns]]
    if ch.shape[1] >= 2:
        kor = ch.corr(method=metode.lower(), min_periods=24)
        fig = go.Figure(go.Heatmap(z=kor.values, x=list(kor.columns), y=list(kor.index), zmin=-1, zmax=1,
                                   colorscale=T.DIVERGING, xgap=1, ygap=1,
                                   colorbar=dict(title=dict(text="korelasi", side="right"), thickness=10),
                                   hovertemplate="%{y} × %{x}: %{z:.2f}<extra></extra>"))
        T.gaya(fig, tinggi=max(340, 28 * len(kor) + 150))
        fig.update_xaxes(tickangle=-40)
        fig.update_yaxes(tickformat=None, showgrid=False, autorange="reversed")
        fig.update_layout(hovermode="closest")
        st.plotly_chart(fig, config=T.CFG)
        pas = kor.where(np.triu(np.ones(kor.shape, bool), 1)).stack().sort_values(ascending=False)
        nn = ch.notna().astype(int).T @ ch.notna().astype(int)

        def p_kor(a, b, r):    # pendekatan Fisher z (normal)
            n = nn.loc[a, b]
            z = abs(np.arctanh(min(abs(r), 0.999999))) * np.sqrt(max(n - 3, 1))
            return math.erfc(z / math.sqrt(2)), n

        beda = [(a, b, v) + p_kor(a, b, v) for (a, b), v in pas.items() if KAT.get(a) != KAT.get(b)]
        n_pas = len(pas)
        kuat = [x for x in beda if x[3] < 0.001]
        teks = "; ".join(f"{a} × {b} (r = {T.angka(v, 2)}, n = {n}, p {'< 0,001' if pv < 0.001 else '= ' + T.angka(pv, 3)})"
                         for a, b, v, pv, n in beda[:3])
        T.bukti(f"Pasangan dari kategori berbeda yang paling searah: {teks or 'tidak ada'}. Varian dalam kategori yang sama "
                "(mis. beberapa kualitas beras) wajar berkorelasi tinggi.",
                f"{len(kuat)} dari {len(beda)} pasangan beda kategori berkorelasi dengan p < 0,001. Ambang ketat dipakai "
                f"karena ada {n_pas} pasangan yang diuji sekaligus, sehingga sebagian korelasi kecil bisa muncul karena kebetulan.",
                "<b>Korelasi bukan sebab-akibat.</b> Dua komoditas bisa bergerak bersama karena faktor ketiga (musim, biaya "
                "angkut, inflasi umum) yang tidak ada di data ini.",
                ringkas=(f"Pasangan beda kategori paling searah: <b>{beda[0][0]} × {beda[0][1]}</b> "
                         f"(r = {T.angka(beda[0][2], 2)}). Korelasi bukan sebab-akibat.") if beda else
                        "Tidak ada pasangan dari kategori berbeda. Korelasi bukan sebab-akibat.")

        T.judul_grafik("Korelasi bergulir 24 bulan", "Apakah keterkaitan dua komoditas tetap dari waktu ke waktu?")
        c1, c2 = T.kolom(2)
        a = c1.selectbox("Komoditas A", list(ch.columns), index=0, key="dg_a")
        b = c2.selectbox("Komoditas B", [x for x in ch.columns if x != a], index=0, key="dg_b")
        rol = ch[a].rolling(24, min_periods=18).corr(ch[b]) if metode == "Pearson" else \
            ch[[a, b]].rank().pipe(lambda r: r[a].rolling(24, min_periods=18).corr(r[b]))
        fig = go.Figure(go.Scatter(x=rol.index, y=rol.values, mode="lines", line=dict(color=T.HUTAN, width=2.2),
                                   hovertemplate="%{x|%m/%Y}: %{y:.2f}<extra></extra>"))
        fig.add_hline(y=0, line=dict(color=T.ABU, width=1))
        T.gaya(fig, ytitle="korelasi 24 bulan", tinggi=300)
        fig.update_yaxes(range=[-1, 1], tickformat=".1f")
        st.plotly_chart(fig, config=T.CFG)
        T.catatan("Setiap titik = korelasi perubahan bulanan selama 24 bulan sebelumnya. Hubungan yang berubah-ubah "
                  "menandakan keterkaitannya tidak tetap.")
    else:
        T.tafsir("Pilih kategori dengan minimal 2 komoditas (atau \"Semua kategori\") untuk melihat korelasi.")

# ================================================================== 05–06 gejolak & anomali
with tab4:
    if not lanjut:
        T.tafsir("Hasil analisis lanjutan belum tersedia.", "awas")
    else:
        T.bagian("05", "Kapan harga paling tidak stabil?",
                 "Koefisien variasi harga harian per tahun. Warna lebih gelap = harga lebih naik-turun pada tahun itu.")
        cv = lanjut["diagnostik_cv_tahunan"]
        cv = cv[cv.komoditas.isin(pilihan)].pivot(index="komoditas", columns="tahun", values="cv_persen")
        cv = cv.loc[cv.mean(axis=1).sort_values(ascending=False).index]
        fig = go.Figure(go.Heatmap(z=cv.values, x=[str(c) for c in cv.columns], y=list(cv.index), colorscale=T.SEKUENSIAL,
                                   xgap=2, ygap=2, colorbar=dict(title=dict(text="CV %", side="right"), thickness=10),
                                   hovertemplate="<b>%{y}</b> · %{x}: CV %{z:.1f}%<extra></extra>"))
        T.gaya(fig, tinggi=max(280, 26 * len(cv) + 80))
        fig.update_yaxes(tickformat=None, showgrid=False, autorange="reversed")
        fig.update_layout(hovermode="closest")
        st.plotly_chart(fig, config=T.CFG)
        if len(cv):
            r = cv.stack().idxmax()
            rk = cv.rank(ascending=False)            # peringkat per tahun
            top3 = (rk <= 3).sum(axis=1).sort_values(ascending=False)
            T.bukti(f"Ketidakstabilan tertinggi: <b>{r[0]}</b> pada <b>{r[1]}</b> (CV {T.angka(cv.loc[r])}%). Komoditas di "
                    "baris atas konsisten lebih bergejolak, jadi perencanaan belanjanya perlu cadangan anggaran.",
                    f"<b>{top3.index[0]}</b> masuk 3 besar paling tidak stabil pada {int(top3.iloc[0])} dari {cv.shape[1]} tahun "
                    "— gejolaknya bukan kejadian satu tahun saja. 2026 hanya s.d. 27 November.",
                    ringkas=f"Ketidakstabilan tertinggi: <b>{r[0]}</b> pada <b>{r[1]}</b> (CV {T.angka(cv.loc[r])}%); "
                            f"<b>{top3.index[0]}</b> masuk 3 besar di {int(top3.iloc[0])} dari {cv.shape[1]} tahun.")

        T.bagian("06", "Pergerakan yang tidak biasa (anomali statistik)",
                 "Perubahan harga mingguan yang jauh di luar kebiasaan komoditas itu sendiri.")
        an = lanjut["diagnostik_anomali"]
        an = an[an.komoditas.isin(pilihan)].copy()
        opsi = ["Semua"] + sorted(an.komoditas.unique())
        terbanyak = an.komoditas.value_counts().index[0] if len(an) else "Semua"
        c1, c2 = T.kolom([2, 1])
        ka = c1.selectbox("Komoditas", opsi, index=opsi.index(terbanyak), key="dg_an_kom")
        ar = c2.radio("Arah", ["Semua", "naik", "turun"], horizontal=True, key="dg_an_arah")
        if ka != "Semua":
            an = an[an.komoditas == ka]
        if ar != "Semua":
            an = an[an.arah == ar]
        if ka != "Semua":
            s = piv[ka].dropna()
            fig = go.Figure(go.Scatter(x=s.index, y=s.values, mode="lines", line=dict(color=T.ABU, width=1.5),
                                       name="rata-rata bulanan", hovertemplate="%{x|%m/%Y}: %{y:,.0f}<extra></extra>"))
            t = pd.to_datetime(an.akhir_minggu)
            fig.add_trace(go.Scatter(x=t, y=an.harga_minggu_ini, mode="markers", name="minggu anomali",
                                     marker=dict(size=9, color=[T.NAIK if v == "naik" else T.TURUN for v in an.arah],
                                                 line=dict(color="#fff", width=1)),
                                     customdata=np.c_[an.perubahan_persen, an.z_robust],
                                     hovertemplate="minggu s.d. %{x|%d/%m/%Y}: Rp%{y:,.0f} (%{customdata[0]:+.1f}%, "
                                                   "z %{customdata[1]})<extra></extra>"))
            T.gaya(fig, ytitle=f"Rp per {D.satuan(ka)}", tinggi=340)
            fig.update_layout(hovermode="closest")
            st.plotly_chart(fig, config=T.CFG)
        n_all = lanjut["diagnostik_anomali"]
        n_all = n_all[n_all.komoditas.isin(pilihan)]
        if len(n_all):
            per = n_all.groupby("komoditas").size().sort_values(ascending=False)
            kl = n_all.assign(th=n_all.akhir_minggu.str[:4]).groupby(["komoditas", "th"]).size().sort_values(ascending=False)
            (kk, tt), nk = kl.index[0], kl.iloc[0]
            T.bukti(f"{len(n_all)} minggu anomali pada 2018–2026 untuk komoditas terpilih; terbanyak pada <b>{per.index[0]}</b> "
                    f"({per.iloc[0]} minggu). Kelompok terpadat: <b>{kk}</b> pada <b>{tt}</b> ({nk} minggu) — tanda periode "
                    "gejolak, bukan kejadian tunggal.",
                    "Perubahan rata-rata mingguan vs minggu sebelumnya; ditandai bila z-skor robust (median & MAD komoditas "
                    "itu sendiri) > 3,5 <b>dan</b> perubahannya ≥ 3%. Pada distribusi normal, |z| > 3,5 terjadi kurang dari "
                    "1 dari 2.000 minggu.",
                    "Anomali statistik <b>belum tentu</b> gangguan pasokan nyata. Untuk menyebutnya sebagai gangguan, "
                    "minggu tersebut perlu dicocokkan dengan berita atau data resmi lain — belum dilakukan di dashboard ini.",
                    ringkas=f"{len(n_all)} minggu anomali sejak 2018; terpadat <b>{kk}</b> pada <b>{tt}</b> ({nk} minggu). "
                            "Anomali statistik belum tentu gangguan pasokan nyata.")
        else:
            T.inti("Tidak ada minggu anomali untuk komoditas terpilih.")
        with T.selengkapnya(f"Tabel minggu anomali ({len(an)})"):
            T.tabel(an.drop(columns=["metode"]).rename(columns={
                "komoditas": "Komoditas", "akhir_minggu": "Minggu s.d.", "harga_minggu_sebelum": "Minggu sebelumnya (Rp)",
                "harga_minggu_ini": "Minggu ini (Rp)", "selisih_rp": "Selisih (Rp)", "perubahan_persen": "Perubahan (%)",
                "z_robust": "z robust", "arah": "Arah"}).sort_values("Minggu s.d.", ascending=False))
