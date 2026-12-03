"""Pemuatan data ringkasan + hasil analisis, dan asumsi bersama dashboard."""
from __future__ import annotations

import json
import os
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

DIR = Path(__file__).resolve().parents[1]
DATA = DIR / "data"
HASIL = Path(os.environ.get("HASIL_ANALISIS", DIR.parent / "hasil_analisis"))
SUMBER_URL = "https://www.bi.go.id/hargapangan/TabelHarga/PasarTradisionalDaerah"
BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
BULAN_PANJANG = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober",
                 "November", "Desember"]

HASIL_UTAMA = ["deskriptif_ringkasan", "diagnostik_bulan", "diagnostik_lebaran", "diagnostik_hari",
               "prediksi_akurasi", "prediksi_4minggu", "preskriptif_waktu_beli", "preskriptif_paket"]
HASIL_LANJUTAN = ["deskriptif_statistik", "deskriptif_kuantil_tahunan", "diagnostik_cv_tahunan", "diagnostik_anomali",
                  "diagnostik_lebaran_pembanding", "prediksi_horizon_akurasi", "prediksi_12minggu",
                  "preskriptif_ambang_posisi", "preskriptif_uji_pola"]

# Paket contoh 1 orang/minggu — SAMA dengan scripts/analisis_harga_pangan.py (asumsi, bukan standar gizi)
PAKET = {"Beras Kualitas Medium I": 2.0, "Telur Ayam Ras Segar": 0.5, "Daging Ayam Ras Segar": 0.5,
         "Minyak Goreng Curah": 0.25, "Gula Pasir Lokal": 0.25, "Bawang Merah Ukuran Sedang": 0.1,
         "Bawang Putih Ukuran Sedang": 0.05, "Cabai Rawit Merah": 0.05}

# ASUMSI daya simpan pada suhu ruang (bukan standar resmi) — dipakai agar saran tidak menyuruh menimbun barang cepat rusak
DAYA_SIMPAN = {"Beras": "tahan lama", "Gula Pasir": "tahan lama", "Minyak Goreng": "tahan lama",
               "Bawang Merah": "sedang", "Bawang Putih": "sedang", "Telur Ayam": "sedang",
               "Cabai Merah": "cepat rusak", "Cabai Rawit": "cepat rusak",
               "Daging Ayam": "cepat rusak", "Daging Sapi": "cepat rusak"}
KET_SIMPAN = {"tahan lama": "berminggu-minggu bila disimpan kering & tertutup",
              "sedang": "sekitar 1–2 minggu di suhu ruang",
              "cepat rusak": "beberapa hari tanpa lemari pendingin"}

def satuan(k: str) -> str:
    return "liter" if k.startswith("Minyak") else "kg"


@st.cache_data
def muat_ringkasan():
    b = pd.read_csv(DATA / "ringkasan_bulanan.csv", parse_dates=["bulan"])
    w = pd.read_csv(DATA / "ringkasan_mingguan.csv", parse_dates=["akhir_minggu"])
    t = pd.read_csv(DATA / "harga_terbaru.csv", parse_dates=["tanggal"])
    return b, w, t


@st.cache_data
def muat_hasil(nama: tuple):
    if not all((HASIL / f"{n}.csv").exists() for n in nama):
        return None
    return {n: pd.read_csv(HASIL / f"{n}.csv") for n in nama}


@st.cache_data
def muat_geo():
    p = DATA / "geo" / "semarang_kecamatan.geojson"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def semua():
    b, w, t = muat_ringkasan()
    return b, w, t, muat_hasil(tuple(HASIL_UTAMA)), muat_hasil(tuple(HASIL_LANJUTAN))


def kategori_dari(bulanan: pd.DataFrame) -> dict:
    return dict(bulanan[["komoditas", "kategori"]].drop_duplicates().values)


def simpan(komoditas: str, kat: dict) -> str:
    return DAYA_SIMPAN.get(kat.get(komoditas, ""), "sedang")


def filter_aktif():
    """Filter global dari sidebar (diatur di app.py)."""
    return st.session_state.get("filter_global", {})


def ringkas_komoditas(k, terbaru, mingguan, bulanan):
    t = terbaru[terbaru.komoditas == k].sort_values("tanggal")
    w = mingguan[mingguan.komoditas == k].sort_values("akhir_minggu")
    b = bulanan[bulanan.komoditas == k].set_index("bulan").harga
    akhir = t.iloc[-1]
    minggu_lalu = w.harga.iloc[-2] if len(w) > 1 else np.nan
    bln = akhir.tanggal.to_period("M").to_timestamp()
    tahun_lalu = b.get(bln - pd.DateOffset(years=1))
    rata12 = b[(b.index > bln - pd.DateOffset(years=1)) & (b.index <= bln)].mean()
    return {"harga": akhir.harga, "tanggal": akhir.tanggal, "kategori": akhir.kategori,
            "vs_minggu": (w.harga.iloc[-1] / minggu_lalu - 1) * 100 if pd.notna(minggu_lalu) else np.nan,
            "vs_tahun": (b.get(bln) / tahun_lalu - 1) * 100 if tahun_lalu else np.nan,
            "vs_rata12": (akhir.harga / rata12 - 1) * 100 if pd.notna(rata12) else np.nan}


def harga_terakhir(terbaru) -> pd.Series:
    return terbaru.sort_values("tanggal").groupby("komoditas").harga.last()


def perubahan_bulanan(bulanan) -> pd.DataFrame:
    """Perubahan % bulan-ke-bulan (kolom = komoditas). Bulan tanpa data tetap kosong."""
    p = bulanan.pivot(index="bulan", columns="komoditas", values="harga").sort_index()
    return p.pct_change(fill_method=None) * 100
