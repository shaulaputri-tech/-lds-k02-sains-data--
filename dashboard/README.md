# Dashboard "Belanja Hemat Bergizi Semarang" (Issue #7 — Shaula)

Dashboard Streamlit harga pangan pokok harian di pasar tradisional Kota Semarang (PIHPS Bank Indonesia, 2018–2026).

| Halaman | Isi | Jenis analisis |
|---|---|---|
| 🏠 Ringkasan | Kartu harga, 3 temuan otomatis minggu ini, peta rujukan 16 kecamatan, pintu ke 4 analisis | — |
| 📊 Apa yang terjadi? | Harga 20 hari terakhir + tabel semua komoditas, profil statistik, peringkat interaktif, tren bulanan/tahunan/mingguan/harian, perubahan tahunan, sebaran per tahun, kestabilan (CV) | Deskriptif |
| 🔍 Mengapa? | Penyelidik episode naik/turun, pola tiap tahun, indeks musiman & akhir tahun, Idul Fitri + pembanding periode biasa, korelasi Pearson/Spearman + bergulir, CV per tahun, anomali mingguan | Diagnostik |
| 🔮 Ke depan | Perkiraan 4/8/12 minggu + rentang 80%, ringkasan & keandalan, evaluasi model (MAE, RMSE, MAPE) | Prediktif |
| 🧺 Rencana Belanja | Saran waktu beli dengan daya simpan, perencana belanja + versi hemat, simulasi, alternatif varian, biaya paket contoh | Preskriptif |
| 📄 Data & Metodologi | Sumber, batas data, metode, unduhan ringkasan | — |

## Struktur
```
app.py              filter global (sidebar) + navigasi halaman
komponen/tema.py    warna, tipografi, kartu, gaya grafik
komponen/data.py    pemuatan data, asumsi paket & daya simpan
halaman/*.py        satu berkas per halaman
data/               data RINGKASAN + data/geo/semarang_kecamatan.geojson
```

## Data
- `data/` hanya berisi **ringkasan** (dibuat `siapkan_data.py` dari `data/mentah/`): rata-rata bulanan (2.247 baris),
  rata-rata mingguan 26 minggu terakhir (546 baris), harga harian 20 hari kerja terakhir (420 baris).
  Data lengkap tidak disebarluaskan (lihat `01-riset/sumber-data.md`).
- Hasil analisis dibaca dari `hasil_analisis/` di root repo: analisis utama (`scripts/analisis_harga_pangan.py`, Issue #6)
  dan analisis lanjutan (`scripts/analisis_lanjutan.py`), keduanya berupa agregat. Bila belum ada, halaman terkait
  menampilkan pemberitahuan.
- Peta: batas kecamatan Geoportal Kota Semarang (Distaru, 1:25.000). Tidak ada data harga per kecamatan, jadi peta tidak
  diwarnai menurut harga.

## Menjalankan
```bash
pip install -r dashboard/requirements.txt
python scripts/analisis_lanjutan.py   # perlu data/mentah/ (opsional, hasil sudah ada di hasil_analisis/)
streamlit run dashboard/app.py
```
Deploy di Streamlit Community Cloud: *Main file path* `dashboard/app.py`. Mendukung Python 3.9–3.14 (numpy dipilih otomatis sesuai versi Python).
