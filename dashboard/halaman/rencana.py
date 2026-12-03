"""Analitik PRESKRIPTIF — Apa yang sebaiknya dilakukan saat berbelanja?"""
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
KOMODITAS = sorted(KAT)

T.kepala("Analitik preskriptif", "Rencana belanja yang hemat",
         "Kapan sebaiknya membeli tiap bahan pokok, berapa biaya belanja mingguan Anda, dan bagaimana menyesuaikannya "
         "bila anggaran tidak cukup.")
if not hasil:
    T.tafsir("Rekomendasi akan tampil setelah hasil analisis Issue 6 tersedia.", "awas")
    st.stop()

pred4 = hasil["prediksi_4minggu"]
p4 = pred4[pred4.minggu_ke == 4].set_index("komoditas")
wb = hasil["preskriptif_waktu_beli"].set_index("komoditas")

# ------------------------------------------------------------------ 01 waktu beli
T.bagian("01", "Kapan sebaiknya membeli?",
         "Menggabungkan empat bukti: harga minggu ini vs rata-rata 8 minggu, rentang perkiraan 4 minggu, pola historis "
         "bulan depan, dan daya simpan barangnya.")


AMBANG = lanjut["preskriptif_ambang_posisi"].set_index("komoditas") if lanjut else None
UJI = lanjut["preskriptif_uji_pola"].set_index("komoditas") if lanjut else None
MIN_TEPAT, MIN_SINYAL = 60, 10        # ambang keputusan (pilihan kelompok, bukan hasil data)


def saran_waktu(k):
    w = mingguan[mingguan.komoditas == k].sort_values("akhir_minggu").harga
    last, rata8 = w.iloc[-1], w.tail(8).mean()
    posisi = (last / rata8 - 1) * 100
    r = p4.loc[k]
    lo = (r.batas_bawah_80 / r.harga_minggu_terakhir - 1) * 100
    hi = (r.batas_atas_80 / r.harga_minggu_terakhir - 1) * 100
    pola = wb.loc[k, "pola_historis_bulan_depan_persen"]
    simpan = D.simpan(k, KAT)
    # (1) pola musiman: hanya dipakai bila sinyal sejenis terbukti tepat >= 60% dari >= 10 kali (uji leave-one-year-out)
    tepat = n_sinyal = np.nan
    if UJI is not None and k in UJI.index and abs(pola) >= 3:
        u = UJI.loc[k]
        tepat, n_sinyal = (u.sinyal_naik_terbukti_persen, u.sinyal_naik) if pola > 0 else \
            (u.sinyal_turun_terbukti_persen, u.sinyal_turun)
    pola_andal = abs(pola) >= 3 and pd.notna(tepat) and tepat >= MIN_TEPAT and n_sinyal >= MIN_SINYAL
    # (2) perkiraan 4 minggu: seluruh rentang 80% di atas +2% / di bawah −2% (aturan Issue 6)
    # (3) posisi harga: dibanding persentil 20/80 kebiasaan komoditas itu sendiri
    p20, p80 = (AMBANG.loc[k, "posisi_p20_persen"], AMBANG.loc[k, "posisi_p80_persen"]) if AMBANG is not None else (-5, 5)
    naik = lo > 2 or (pola_andal and pola > 0)
    turun = hi < -2 or (pola_andal and pola < 0)
    mahal, murah = posisi > p80, posisi < p20
    bukti = []
    if abs(pola) >= 3:
        bukti.append(f"pola bulan depan {T.pct(pola)} (terbukti {T.angka(tepat, 0)}% dari {int(n_sinyal)} kali)"
                     if pd.notna(tepat) else f"pola bulan depan {T.pct(pola)} (belum bisa diuji)")
        if not pola_andal:
            bukti[-1] += " — tidak cukup andal, diabaikan"
    if lo > 2 or hi < -2:
        bukti.append(f"rentang perkiraan 4 minggu {T.pct(lo)} s.d. {T.pct(hi)}")
    if mahal or murah:
        bukti.append(f"harga {T.pct(posisi)} vs rata-rata 8 minggu (biasanya {T.pct(p20)} s.d. {T.pct(p80)})")
    if naik and simpan == "tahan lama":
        s = "Boleh beli lebih awal / stok secukupnya"
    elif naik and simpan == "sedang":
        s = "Beli untuk 1–2 minggu, jangan menimbun"
    elif naik:
        s = "Beli secukupnya minggu ini; siapkan alternatif"
    elif turun:
        s = "Tunda pembelian besar bila bisa"
    elif mahal:
        s = "Lebih mahal dari biasanya — beli secukupnya"
    elif murah and simpan == "tahan lama":
        s = "Lebih murah dari biasanya — waktu baik untuk membeli"
    else:
        s = "Beli seperti biasa"
    alasan = ("; ".join(bukti) if bukti else "tidak ada sinyal kuat") + f"; daya simpan {simpan}"
    return {"Komoditas": k, "Saran": s, "Alasan": alasan, "Daya simpan": simpan, "Harga minggu ini (Rp)": last,
            "vs rata-rata 8 minggu (%)": round(posisi, 1), "Rentang perkiraan 4 minggu (%)": f"{T.pct(lo)} s.d. {T.pct(hi)}",
            "Pola bulan depan (%)": pola, "Ketepatan pola (%)": tepat, "_naik": naik}


sw = pd.DataFrame([saran_waktu(k) for k in pilihan if k in p4.index])
nr = sw[sw._naik & (sw["Daya simpan"] == "cepat rusak")].Komoditas.tolist()
T.tabel(sw[["Komoditas", "Saran", "Daya simpan", "Harga minggu ini (Rp)"]])
T.inti("Barang <b>cepat rusak</b> tidak pernah disarankan untuk ditimbun, walaupun harganya cenderung naik"
       + (f" (saat ini: {', '.join(nr)})" if nr else "") + ".")
with T.selengkapnya("Angka & alasan di balik tiap saran"):
    T.tabel(sw.drop(columns="_naik"))
with T.selengkapnya("Cara saran dihitung — angka dari data vs ambang keputusan"):
    T.catatan("Untuk barang <b>tahan lama</b> (beras, gula, minyak), membeli lebih awal dalam jumlah wajar bisa menghemat "
              "bila sinyal naik. Daya simpan adalah <b>asumsi</b> kelompok: tahan lama = "
              f"{D.KET_SIMPAN['tahan lama']}; sedang = {D.KET_SIMPAN['sedang']}; cepat rusak = {D.KET_SIMPAN['cepat rusak']}.")
    st.markdown(f"""
| Bukti | Dihitung dari | Ambang keputusan |
|---|---|---|
| Posisi harga | Harga rata-rata minggu ini ÷ rata-rata 8 minggu terakhir | Lebih mahal/murah bila di atas persentil 80 / di bawah persentil 20 **sebaran komoditas itu sendiri** 2018–2026 (dari data) |
| Perkiraan 4 minggu | Rentang 80% model terpilih (uji mundur 26 minggu) | Sinyal naik bila seluruh rentang > +2%, turun bila < −2% (aturan analisis Issue 6) |
| Pola bulan depan | Indeks musiman 2018–2025 | Dipakai bila ≥ ±3% (aturan Issue 6) **dan** sinyal sejenis terbukti tepat ≥{MIN_TEPAT}% dari ≥{MIN_SINYAL} kali pada uji *leave-one-year-out* (ambang {MIN_TEPAT}% & {MIN_SINYAL} kali = pilihan kelompok) |
| Daya simpan | Asumsi kelompok per kategori (bukan data) | Barang cepat rusak tidak pernah disarankan untuk ditimbun |

Urutan keputusan: (1) ada sinyal naik → saran tergantung daya simpan; (2) ada sinyal turun → tunda pembelian besar;
(3) harga di atas kebiasaan → beli secukupnya; (4) harga di bawah kebiasaan dan tahan lama → waktu baik membeli;
(5) selain itu → beli seperti biasa.
""")
    if UJI is not None:
        st.markdown("**Ketepatan sinyal pola musiman (uji leave-one-year-out 2018–2025)**")
        T.tabel(UJI.reset_index().rename(columns={
            "komoditas": "Komoditas", "sinyal_naik": "Sinyal naik (kali)", "sinyal_naik_terbukti_persen": "Naik terbukti (%)",
            "rata_perubahan_saat_sinyal_naik_persen": "Rata-rata perubahan saat sinyal naik (%)",
            "sinyal_turun": "Sinyal turun (kali)", "sinyal_turun_terbukti_persen": "Turun terbukti (%)",
            "rata_perubahan_saat_sinyal_turun_persen": "Rata-rata perubahan saat sinyal turun (%)"}))
        T.catatan("Untuk tiap tahun uji, pola musiman dihitung dari tahun-tahun lain saja, lalu dicocokkan dengan "
                  "perubahan bulan berikutnya yang benar-benar terjadi pada tahun itu. Beras dan daging sapi tidak punya "
                  "sinyal karena pola musimannya < 3%.")
with T.selengkapnya("Saran versi analisis awal (Issue 6) — belum memperhitungkan daya simpan"):
    rk = hasil["preskriptif_waktu_beli"]
    rk = rk[rk.komoditas.isin(pilihan)]
    T.tabel(rk[["komoditas", "sinyal", "pola_historis_bulan_depan_persen", "perkiraan_4_minggu_persen",
                     "bulan_termurah", "bulan_termahal", "hari_kerja_termurah"]].rename(columns={
        "komoditas": "Komoditas", "sinyal": "Saran", "pola_historis_bulan_depan_persen": "Pola bulan depan (%)",
        "perkiraan_4_minggu_persen": "Perkiraan 4 minggu (%)", "bulan_termurah": "Bulan termurah",
        "bulan_termahal": "Bulan termahal", "hari_kerja_termurah": "Hari kerja termurah"}))
    T.catatan("Saran memakai perkiraan 4 minggu dan pola rata-rata 2018–2025. Selisih antar hari kerja sangat kecil, "
              "jadi hari belanja tidak terlalu berpengaruh.")

# ------------------------------------------------------------------ 02 perencana
T.bagian("02", "Perencana belanja mingguan",
         "Isi anggaran dan daftar belanja. Bila anggaran tidak cukup, dashboard mencari versi yang lebih hemat.")
c1, c2, c3 = T.kolom(3)
anggaran = c1.number_input("Anggaran per minggu (Rp)", 10_000, 5_000_000, 150_000, 5_000, key="rb_ang")
orang = c2.number_input("Jumlah orang", 1, 12, 1, key="rb_org")
dasar = c3.radio("Harga yang dipakai", ["Harga terbaru", "Perkiraan 4 minggu", "Perkiraan 4 minggu (batas atas)"],
                 key="rb_dasar", help="Batas atas = skenario hati-hati bila harga naik sampai ujung atas rentang 80%.")
H_TERBARU = D.harga_terakhir(terbaru)
HARGA = {"Harga terbaru": H_TERBARU, "Perkiraan 4 minggu": p4.perkiraan,
         "Perkiraan 4 minggu (batas atas)": p4.batas_atas_80}[dasar].astype(float)

awal = pd.DataFrame({"Komoditas": list(D.PAKET), "Jumlah per orang": list(D.PAKET.values()),
                     "Wajib": [k in ("Beras Kualitas Medium I", "Telur Ayam Ras Segar") for k in D.PAKET]})
T.judul_grafik("Daftar belanja per orang",
               "Ubah jumlah, tambah, atau hapus baris. Centang \"Wajib\" untuk barang yang tidak boleh dikurangi.")
rencana = st.data_editor(awal, num_rows="dynamic", hide_index=True, key="rb_tabel", column_config={
    "Komoditas": st.column_config.SelectboxColumn(options=KOMODITAS, required=True, width="large"),
    "Jumlah per orang": st.column_config.NumberColumn(min_value=0.0, max_value=50.0, step=0.05, format="%.2f"),
    "Wajib": st.column_config.CheckboxColumn()})
T.catatan("Isi awal = paket contoh 1 orang/minggu (asumsi kelompok, bukan standar gizi). Jumlah dalam kg (minyak: liter).")
rencana = rencana.dropna(subset=["Komoditas"]).assign(Wajib=lambda x: x.Wajib.fillna(False).astype(bool))
rencana = rencana[rencana["Jumlah per orang"].fillna(0) > 0]
rencana = rencana.groupby("Komoditas", as_index=False).agg({"Jumlah per orang": "sum", "Wajib": "max"})


def biaya(df, harga):
    return float((df.jumlah * df.Komoditas.map(harga)).sum())


def optimasi(df, harga, batas):
    """A: rencana asli. B: ganti varian termurah sekategori (urut penghematan terbesar) sampai muat.
    C: B + kurangi barang tidak wajib secara proporsional (minimal 50% dari rencana)."""
    a = df.copy()
    a["ket"] = ""
    b = a.copy()
    tukar = []
    for i, r in b.iterrows():
        sekat = [k for k in KOMODITAS if KAT[k] == KAT[r.Komoditas] and k in harga.index and pd.notna(harga[k])]
        murah = min(sekat, key=lambda k: harga[k])
        hemat = (harga[r.Komoditas] - harga[murah]) * r.jumlah
        if murah != r.Komoditas and hemat > 0:
            tukar.append((hemat, i, murah))
    for hemat, i, murah in sorted(tukar, reverse=True):
        if biaya(b, harga) <= batas:
            break
        b.loc[i, "ket"] = f"diganti dari {b.loc[i, 'Komoditas']}"
        b.loc[i, "Komoditas"] = murah
    c = b.copy()
    lebih = biaya(c, harga) - batas
    fleksibel = ~c.Wajib.astype(bool)
    nilai_fleks = float((c.jumlah * c.Komoditas.map(harga))[fleksibel].sum())
    if lebih > 0 and nilai_fleks > 0:
        f = max(0.5, 1 - lebih / nilai_fleks)
        c.loc[fleksibel, "jumlah"] = c.loc[fleksibel, "jumlah"] * f
        c.loc[fleksibel, "ket"] = c.loc[fleksibel, "ket"].where(c.loc[fleksibel, "ket"] == "",
                                                                c.loc[fleksibel, "ket"] + "; ") + f"dikurangi ke {f:.0%}"
    return a, b, c


if rencana.empty:
    T.tafsir("Daftar belanja masih kosong.", "awas")
else:
    df = rencana.assign(jumlah=rencana["Jumlah per orang"] * orang)
    hilang = [k for k in df.Komoditas if k not in HARGA.index or pd.isna(HARGA.get(k))]
    if hilang:
        T.tafsir(f"Harga untuk {', '.join(hilang)} tidak tersedia, jadi tidak dihitung.", "awas")
        df = df[~df.Komoditas.isin(hilang)]
    A, B, C = optimasi(df, HARGA, anggaran)
    tA = biaya(A, HARGA)
    sisa = anggaran - tA
    st.write("")
    T.baris_kartu([T.kartu("Perkiraan biaya", T.rp(tA), f"{orang} orang · {dasar.lower()}", T.HUTAN),
                   T.kartu("Sisa anggaran" if sisa >= 0 else "Kekurangan", T.rp(abs(sisa)),
                           "untuk sayur, buah, lauk lain" if sisa >= 0 else "anggaran tidak cukup",
                           T.SAGE if sisa >= 0 else T.NAIK),
                   T.kartu("Anggaran terpakai", f"{tA / anggaran * 100:.0f}%".replace(".", ","), f"dari {T.rp(anggaran)}",
                           T.KUNING)])
    st.write("")
    if sisa >= 0:
        T.inti(f"✅ Anggaran {T.rp(anggaran)} <b>cukup</b>; sisa sekitar {T.rp(sisa)}. "
               + ("" if dasar != "Harga terbaru" else "Coba pilih \"Perkiraan 4 minggu (batas atas)\" untuk melihat "
                  "apakah anggaran tetap cukup bila harga naik."))
    rinci = A.assign(harga=A.Komoditas.map(HARGA), subtotal=lambda x: x.jumlah * x.harga)
    with T.selengkapnya("Rincian biaya per barang"):
        T.tabel(rinci[["Komoditas", "jumlah", "harga", "subtotal"]].rename(columns={
            "jumlah": "Jumlah total (kg/L)", "harga": "Harga per kg/L (Rp)", "subtotal": "Subtotal (Rp)"}))
    if sisa < 0:
        T.judul_grafik("Versi lebih hemat")
        tB, tC = biaya(B, HARGA), biaya(C, HARGA)
        sk = pd.DataFrame([
            {"Skenario": "A · Rencana awal", "Total (Rp)": tA, "Sisa (Rp)": anggaran - tA, "Terpakai (%)": tA / anggaran * 100,
             "Yang diubah": "—"},
            {"Skenario": "B · Ganti varian lebih murah", "Total (Rp)": tB, "Sisa (Rp)": anggaran - tB,
             "Terpakai (%)": tB / anggaran * 100, "Yang diubah": "; ".join(f"{r.Komoditas} ({r.ket})" for r in B.itertuples() if r.ket) or "tidak ada varian lebih murah"},
            {"Skenario": "C · B + kurangi barang tidak wajib", "Total (Rp)": tC, "Sisa (Rp)": anggaran - tC,
             "Terpakai (%)": tC / anggaran * 100, "Yang diubah": "; ".join(f"{r.Komoditas} ({r.ket})" for r in C.itertuples() if r.ket) or "—"}])
        T.tabel(sk)
        if tC <= anggaran + 1:
            T.inti(f"Dengan langkah di atas, belanja menjadi {T.rp(tC)} dan muat dalam anggaran.")
        else:
            T.tafsir(f"⚠️ Walau sudah diganti dan dikurangi (minimal 50%), masih kurang {T.rp(tC - anggaran)}. "
                     "Pertimbangkan menambah anggaran atau mengurangi barang wajib.", "awas")
        rC = C.assign(harga=C.Komoditas.map(HARGA), subtotal=lambda x: x.jumlah * x.harga)
        with T.selengkapnya("Rincian skenario C"):
            T.tabel(rC[["Komoditas", "jumlah", "harga", "subtotal", "ket"]].rename(columns={
                "jumlah": "Jumlah (kg/L)", "harga": "Harga (Rp)", "subtotal": "Subtotal (Rp)", "ket": "Keterangan"}))
        with T.selengkapnya("Cara kerja versi hemat"):
            T.catatan("(1) Tiap barang dibandingkan dengan varian termurah dalam kategori yang sama, penggantian dengan "
                      "penghematan terbesar dilakukan lebih dulu sampai anggaran cukup; (2) bila masih kurang, jumlah "
                      "barang tidak wajib dikurangi dengan proporsi yang sama, paling sedikit 50% dari rencana. Varian "
                      "pengganti bisa berbeda kualitas atau rasa. Tidak ada penilaian gizi.")

    # ------------------------------------------------------------------ 03 simulasi
    T.bagian("03", "Simulasi: bagaimana jika…?", "Geser untuk mencoba skenario. Hasilnya <b>bukan</b> data pasar.")
    T.tafsir("<span class='label-sim'>SIMULASI</span> Angka di bagian ini adalah hasil pengandaian, bukan pengamatan "
             "harga yang sebenarnya.", "sim")
    c1, c2, c3 = T.kolom(3)
    d_ang = c1.slider("Perubahan anggaran (%)", -50, 50, 0, 5, key="sim_ang")
    s_beras = c2.slider("Harga beras naik/turun (%)", -30, 50, 0, 5, key="sim_beras")
    s_cabai = c3.slider("Harga cabai naik/turun (%)", -50, 150, 0, 10, key="sim_cabai")
    c1, c2, c3 = T.kolom(3)
    s_ayam = c1.slider("Harga daging ayam (%)", -30, 50, 0, 5, key="sim_ayam")
    s_telur = c2.slider("Harga telur (%)", -30, 50, 0, 5, key="sim_telur")
    s_lain = c3.slider("Harga komoditas lain (%)", -30, 50, 0, 5, key="sim_lain")
    kejut = {"Beras": s_beras, "Cabai Merah": s_cabai, "Cabai Rawit": s_cabai, "Daging Ayam": s_ayam, "Telur Ayam": s_telur}
    H_SIM = pd.Series({k: v * (1 + kejut.get(KAT[k], s_lain) / 100) for k, v in HARGA.items() if k in KAT})
    ang_sim = anggaran * (1 + d_ang / 100)
    A2, B2, C2 = optimasi(df, H_SIM, ang_sim)
    t_sim = biaya(A2, H_SIM)
    kon = (A2.jumlah * A2.Komoditas.map(H_SIM) - A2.jumlah * A2.Komoditas.map(HARGA)).sort_values(ascending=False)
    T.baris_kartu([T.kartu("Biaya rencana (simulasi)", T.rp(t_sim), f"{T.pct((t_sim / tA - 1) * 100)} vs tanpa simulasi", T.NAIK),
                   T.kartu("Anggaran (simulasi)", T.rp(ang_sim), f"{T.pct(d_ang, 0)} dari {T.rp(anggaran)}", T.KUNING),
                   T.kartu("Selisih", T.rp(abs(ang_sim - t_sim)), "sisa" if ang_sim >= t_sim else "kekurangan",
                           T.SAGE if ang_sim >= t_sim else T.NAIK)])
    st.write("")
    if abs(t_sim - tA) > 0.5:
        i_max = kon.index[0] if kon.iloc[0] > 0 else kon.index[-1]
        teks = (f"Dalam simulasi ini, perubahan biaya terbesar berasal dari <b>{A2.Komoditas[i_max]}</b> "
                f"({T.rp(kon[i_max])}).")
    else:
        teks = "Belum ada perubahan harga yang disimulasikan."
    tC2 = biaya(C2, H_SIM)
    if t_sim > ang_sim:
        teks += (f" Anggaran tidak cukup; dengan mengganti varian dan mengurangi barang tidak wajib, biaya menjadi "
                 f"{T.rp(tC2)} ({'muat' if tC2 <= ang_sim + 1 else 'masih kurang ' + T.rp(tC2 - ang_sim)}).")
    T.tafsir(teks, "sim")

# ------------------------------------------------------------------ 04 alternatif
T.bagian("04", "Alternatif bila satu varian mahal", "Selisih harga terbaru antar varian dalam kategori yang sama.")
alt = []
for kt in sorted(set(KAT.values())):
    v = H_TERBARU.reindex([k for k in KOMODITAS if KAT[k] == kt]).dropna()
    if len(v) >= 2:
        alt.append({"Kategori": kt, "Termurah": v.idxmin(), "Harga termurah (Rp)": v.min(), "Termahal": v.idxmax(),
                    "Harga termahal (Rp)": v.max(), "Selisih (%)": round((v.max() / v.min() - 1) * 100, 1)})
T.tabel(pd.DataFrame(alt).sort_values("Selisih (%)", ascending=False))
T.catatan("Varian berbeda bisa berbeda kualitas, rasa, atau kegunaan di dapur; tabel ini hanya membandingkan harga.")

# ------------------------------------------------------------------ 05 paket (fitur lama, dipertahankan)
T.bagian("05", "Biaya paket bahan pokok contoh dari waktu ke waktu")
pk = hasil["preskriptif_paket"]
a = pk[pk.jenis == "aktual"].assign(t=lambda x: pd.to_datetime(x.bulan))
a = a[(a.t.dt.year >= th[0]) & (a.t.dt.year <= th[1])]
f = pk[pk.jenis != "aktual"].assign(t=lambda x: pd.to_datetime(x.bulan))
fig = go.Figure()
fig.add_trace(go.Scatter(x=a.t, y=a.biaya_paket, name="Biaya aktual (rata-rata bulanan)", mode="lines",
                         line=dict(color=T.HUTAN, width=2.5), hovertemplate="%{x|%m/%Y}: %{y:,.0f}<extra></extra>"))
fig.add_trace(go.Scatter(x=f.t, y=f.biaya_paket, name="Perkiraan 4 minggu", mode="markers+lines",
                         line=dict(color=T.NAIK, dash="dash"), error_y=dict(type="data", symmetric=False,
                         array=f.batas_atas_80 - f.biaya_paket, arrayminus=f.biaya_paket - f.batas_bawah_80,
                         color=T.NAIK), hovertemplate="%{x|%d/%m/%Y}: %{y:,.0f}<extra>perkiraan</extra>"))
st.plotly_chart(T.gaya(fig, ytitle="Rp per orang per minggu"), config=T.CFG)
T.catatan("Paket contoh 1 orang/minggu (asumsi, bukan standar gizi): beras medium 2 kg, telur 0,5 kg, daging ayam 0,5 kg, "
          "minyak goreng curah 0,25 L, gula 0,25 kg, bawang merah 0,1 kg, bawang putih 0,05 kg, cabai rawit merah 0,05 kg.")
