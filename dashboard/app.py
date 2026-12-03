"""
Dashboard "Belanja Hemat Bergizi Semarang" — harga pangan harian Kota Semarang (PIHPS Bank Indonesia, 2018–2026).
Kelompok 2 Lab Sains Data, Bisnis Digital FEB UNDIP. Issue 7 (dashboard), hasil analisis dari Issue 6.

Halaman (dashboard/halaman/):  Ringkasan · Apa yang terjadi? · Mengapa? · Ke depan · Rencana Belanja · Data & Metodologi
Jalankan:  streamlit run dashboard/app.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(DIR))

from komponen import data as D  # noqa: E402
from komponen import tema as T  # noqa: E402

st.set_page_config(page_title="Belanja Hemat Bergizi Semarang", page_icon="🌾", layout="wide")
T.pasang_css()

bulanan, mingguan, terbaru, hasil, lanjut = D.semua()
KOMODITAS = sorted(bulanan.komoditas.unique())
KATEGORI = sorted(bulanan.kategori.unique())
TGL_AKHIR = terbaru.tanggal.max()
TH_MAKS = int(bulanan.bulan.dt.year.max())

# ------------------------------------------------------------------ filter global (berlaku di semua halaman)
with st.sidebar:
    st.markdown('<div class="overline">Filter</div>', unsafe_allow_html=True)
    kat = st.selectbox("Kategori", ["Semua kategori"] + KATEGORI, key="f_kat")
    pilihan = KOMODITAS if kat == "Semua kategori" else sorted(bulanan[bulanan.kategori == kat].komoditas.unique())
    bawaan = [k for k in ["Beras Kualitas Medium I", "Telur Ayam Ras Segar", "Daging Ayam Ras Segar"] if k in pilihan] or pilihan[:3]
    kom = st.multiselect("Komoditas (maks. 3 untuk dibandingkan)", pilihan, default=bawaan, max_selections=3, key="f_kom")
    if not kom:
        kom = pilihan[:1]
        st.caption(f"Belum ada komoditas dipilih — menampilkan {kom[0]}.")
    th = st.slider("Rentang tahun (tren)", 2018, TH_MAKS, (2018, TH_MAKS), key="f_th")
    st.divider()
    st.markdown(f"**Sumber data:** [PIHPS Nasional — Bank Indonesia]({D.SUMBER_URL}), pasar tradisional Kota Semarang, "
                f"harga harian 1 Jan 2018 – {TGL_AKHIR.day} {D.BULAN_PANJANG[TGL_AKHIR.month - 1]} {TGL_AKHIR.year}.")
    st.caption("Dashboard hanya memuat data ringkasan (bulanan, mingguan, 20 hari terakhir) dan hasil analisis agregat. "
               "Tidak ada data karangan; perkiraan dan simulasi selalu diberi label.")

st.session_state["filter_global"] = {"kat": kat, "pilihan": pilihan, "kom": kom, "th": th}

# ------------------------------------------------------------------ navigasi
HALAMAN = [("ringkasan.py", "Ringkasan", "🏠"), ("deskriptif.py", "Apa yang terjadi?", "📊"),
           ("diagnostik.py", "Mengapa?", "🔍"), ("prediktif.py", "Ke depan", "🔮"),
           ("rencana.py", "Rencana Belanja", "🧺"), ("metodologi.py", "Data & Metodologi", "📄")]
pages = [st.Page(f"halaman/{f}", title=judul, icon=ikon, default=(i == 0))
         for i, (f, judul, ikon) in enumerate(HALAMAN) if (DIR / "halaman" / f).exists()]
st.navigation(pages, position="top").run()
