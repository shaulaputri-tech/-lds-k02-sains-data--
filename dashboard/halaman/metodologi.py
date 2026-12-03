"""Data & Metodologi."""
import streamlit as st

from komponen import data as D
from komponen import tema as T

bulanan, mingguan, terbaru, hasil, lanjut = D.semua()
TGL = terbaru.tanggal.max()
tgl = f"{TGL.day} {D.BULAN_PANJANG[TGL.month - 1]} {TGL.year}"

T.kepala("Data & metodologi", "Dari mana angkanya, dan bagaimana dihitung?",
         "Sumber data, batasan, metode keempat jenis analisis, dan tata kelola data dashboard ini.")

# ------------------------------------------------------------------ 01 sumber
T.bagian("01", "Sumber & batas data")
T.lencana([("Sumber", "PIHPS Bank Indonesia"), ("Periode", f"1 Jan 2018 – {tgl}"), ("Cakupan", "21 komoditas"),
           ("Wilayah", "Kota Semarang"), ("Publikasi", "hanya ringkasan")])
st.markdown(f"""
- **Sumber:** [PIHPS Nasional — Bank Indonesia]({D.SUMBER_URL}), pasar tradisional Kota Semarang, laporan harian,
  1 Januari 2018 – {tgl}. Hak cipta PIHPS Nasional; dipakai untuk keperluan akademik dengan menyebut sumber.
- **Isi dashboard:** hanya data **ringkasan** — rata-rata bulanan, rata-rata mingguan 26 minggu terakhir, harga
  harian 20 hari kerja terakhir — dan hasil analisis agregat (statistik, kuantil per tahun, hasil uji model, daftar
  minggu anomali). Data lengkap tidak disebarluaskan.
- **Batas data:** satu harga rata-rata untuk Kota Semarang (bukan per pasar atau per kecamatan), 21 komoditas pokok
  (tanpa sayuran), hanya hari kerja, tanpa data gizi, stok, cuaca, atau distribusi. Tanda "-" di sumber dibiarkan
  kosong, tidak diisi tebakan.
""")
with T.selengkapnya("Sumber peta & validasinya"):
    st.markdown("""
Batas 16 kecamatan dari [Geoportal Kota Semarang](https://geoportal.semarangkota.go.id/) (layer
`ADMINISTRASI_AR_KECAMATAN_25K`, Distaru, skala 1:25.000). Atribut `NAMOBJ`/`KDCPUM` dipakai karena atribut
`WADMKC` pada layer itu tidak cocok dengan letak poligon. Berkas dashboard dicocokkan ulang dengan layanan WFS
Geoportal pada 4 Desember 2026: 16/16 kecamatan sama (nama, kode Kemendagri, geometri). Peta digambar langsung dari
berkas ini tanpa ubin peta dari internet, hanya sebagai rujukan wilayah, dan tidak diwarnai menurut harga.
""")

# ------------------------------------------------------------------ 02 metode
T.bagian("02", "Metode empat jenis analisis", "Ringkasan tiap metode; buka rinciannya bila diperlukan.")
METODE = [
    ("Deskriptif — apa yang terjadi?", "Statistik ringkas, sebaran per tahun, perubahan, dan peringkat.", """
Rata-rata, median, simpangan baku, koefisien variasi (CV = simpangan baku ÷ rata-rata), harga terendah/tertinggi beserta
tanggalnya, persentase data kosong, kuantil harian per tahun (p10–p90), perubahan bulanan dan tahunan (YoY), serta
peringkat komoditas.
"""),
    ("Diagnostik — mengapa pola itu muncul?", "Pola musiman, Idul Fitri, episode, korelasi, dan anomali — semuanya asosiatif.", """
- *Indeks musiman bulanan:* rata-rata harga bulan itu ÷ rata-rata tahunnya, dirata-ratakan 2018–2025 (tahun penuh).
- *Idul Fitri:* rata-rata 14 hari sebelum ÷ rata-rata 45–31 hari sebelum − 1, untuk Idul Fitri 2018–2025 (tanggal sidang
  isbat). Pembanding: ukuran yang sama untuk semua tanggal di luar ±60 hari dari Idul Fitri. Uji tanda satu arah
  (binomial): peluang naik ≥ k dari 8 tahun bila peluang naik sama dengan periode biasa.
- *Konsistensi musiman:* berapa tahun (dari 8) suatu bulan berada di atas rata-rata tahunannya.
- *Episode pergerakan:* bulan berturut-turut dengan arah perubahan sama; dicek apakah bulan kalender yang sama bergerak
  searah di tahun lain.
- *Korelasi:* Pearson dan Spearman atas perubahan % bulanan (minimal 24 bulan berpasangan), serta korelasi bergulir 24 bulan.
- *Anomali:* perubahan rata-rata mingguan vs minggu sebelumnya; ditandai bila z-skor robust (median dan MAD × 1,4826
  komoditas itu) > 3,5 **dan** perubahan ≥ 3%.
- Semua hasil bersifat **asosiatif**; tidak ada klaim sebab-akibat.
"""),
    ("Prediktif — ke mana arahnya?", "Model naif kecuali model lain ≥ 10% lebih akurat pada uji mundur 26 titik.", """
Data harga harian dirata-ratakan per minggu (Jumat). Model kandidat: naif, rata-rata 4 minggu, drift 12 minggu, musiman
(pola 52 minggu lalu disesuaikan ke level sekarang), dan exponential smoothing sederhana (horizon 8–12 minggu).
Uji mundur *rolling origin* pada 26 titik terakhir; metrik MAE, RMSE, MAPE. Aturan kelompok: **model naif dipakai kecuali
model lain ≥ 10% lebih akurat**. Rentang 80% diambil dari sebaran rasio aktual/perkiraan pada uji mundur. Minggu tanpa
data diisi nilai minggu sebelumnya hanya sebagai masukan model; nilai aktual tidak diubah.
"""),
    ("Preskriptif — apa yang sebaiknya dilakukan?", "Saran waktu beli berbasis bukti + daya simpan; perencana anggaran & simulasi.", """
Saran waktu beli menggabungkan: posisi harga minggu ini vs rata-rata 8 minggu (dibanding persentil 20/80 sebaran
komoditas itu sendiri), rentang perkiraan 4 minggu, pola historis bulan depan — hanya bila sinyal sejenis terbukti tepat
≥ 60% dari ≥ 10 kali pada uji *leave-one-year-out* — dan **asumsi daya simpan** (barang cepat rusak tidak pernah
disarankan untuk ditimbun). Ambang 60% dan 10 kali adalah pilihan kelompok, bukan hasil data. Perencana belanja
menghitung biaya dari harga terbaru atau perkiraan; bila anggaran kurang, mengganti ke varian termurah dalam kategori yang
sama lalu mengurangi barang tidak wajib (minimal 50%). Simulasi selalu diberi label dan bukan data pasar.
Paket bahan pokok adalah **contoh asumsi**, bukan standar gizi.
"""),
]
for i in range(0, 4, 2):
    cols = T.kolom(2)
    for c, (judul, ringkas, rinci) in zip(cols, METODE[i:i + 2]):
        with c:
            T.judul_grafik(judul, ringkas)
            with T.selengkapnya("Rincian metode"):
                st.markdown(rinci)

# ------------------------------------------------------------------ 03 batas kesimpulan
T.bagian("03", "Yang tidak bisa disimpulkan dari dashboard ini")
st.markdown("""
- Penyebab kenaikan harga (cuaca, panen, distribusi, kebijakan) — data tersebut tidak ada di PIHPS.
- Perbedaan harga antar kecamatan atau antar pasar — PIHPS di sini adalah rata-rata kota.
- Kecukupan gizi suatu paket belanja — belum ada data komposisi gizi.
- Kepastian harga di masa depan — perkiraan hanya rentang berdasarkan pola masa lalu.
""")

# ------------------------------------------------------------------ 04 tim
T.bagian("04", "Tim & reproduksi")
st.markdown("**Kelompok 2 — Lab Sains Data, Bisnis Digital FEB UNDIP:** Galih (riset & pertanyaan), Kaila (pembersihan "
            "data & analisis), Shaula (pengambilan data & dashboard).")
with T.selengkapnya("Langkah reproduksi"):
    st.markdown("`scripts/ambil_data_pihps.py` (unduh) → `scripts/analisis_harga_pangan.py` (analisis utama) → "
                "`scripts/analisis_lanjutan.py` (analisis lanjutan) → `dashboard/siapkan_data.py` (data ringkasan) → "
                "`streamlit run dashboard/app.py`.")
st.write("")
c1, c2 = T.kolom(2, gap="medium")
c1.download_button("⬇ Unduh ringkasan bulanan (CSV)", bulanan.to_csv(index=False).encode("utf-8"),
                   "ringkasan_bulanan.csv", "text/csv")
if hasil:
    c2.download_button("⬇ Unduh prediksi 4 minggu (CSV)", hasil["prediksi_4minggu"].to_csv(index=False).encode("utf-8"),
                       "prediksi_4minggu.csv", "text/csv")
