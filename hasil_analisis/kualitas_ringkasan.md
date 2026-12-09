# Ringkasan pemeriksaan kualitas data (Kaila, lanjutan Issue #5)

Data: 48.825 baris, 21 komoditas, 2.325 tanggal (2018-01-01 s.d. 2026-11-27). Sel kosong: 2.376 (4.9%).

## 1. Tanggal tanpa data vs kalender libur

- Tanggal kosong penuh: **113**. Cocok dengan libur nasional/cuti bersama/libur khusus: **106** (94%).
  - Rincian: libur nasional 79, cuti bersama 22, libur khusus 5.
- Tanggal kosong penuh yang **bukan** hari libur: **7**, 1 di antaranya berjarak ≤ 3 hari dari hari libur.
  - 2019-12-20 (Jumat)
  - 2020-05-22 (Jumat) — dekat hari libur
  - 2023-06-15 (Kamis)
  - 2024-08-05 (Senin)
  - 2024-12-04 (Rabu)
  - 2024-12-11 (Rabu)
  - 2025-02-12 (Rabu)
- Hari libur pada hari kerja yang **tetap ada datanya**: **65**. Rincian per tahun (jumlah | yang harganya 100% sama dengan pengamatan sebelumnya):
  - 2018: 6 | 0
  - 2019: 3 | 0
  - 2020: 3 | 1
  - 2023: 6 | 3
  - 2024: 13 | 13
  - 2025: 17 | 17
  - 2026: 17 | 17
  - Pembanding: pada hari kerja biasa, hanya 12% tanggal yang harganya 100% sama dengan hari sebelumnya. Harga hari libur yang identik semua kemungkinan besar **diisi dari hari kerja sebelumnya**, bukan hasil survei baru. Rinciannya di `kualitas_libur_berdata.csv`.

## 2. Tanggal kosong sebagian

- 2022-03-17 (Kamis): 3 dari 21 komoditas kosong (Minyak Goreng Curah; Minyak Goreng Kemasan Bermerk 1; Minyak Goreng Kemasan Bermerk 2). Hari libur: tidak.
  - Bertepatan dengan peristiwa: HET minyak goreng kemasan dicabut (Permendag No. 11 Tahun 2022, ditetapkan 16 Maret 2022).

## 3. Lonjakan harga > 50% antar-pengamatan

- Jumlah kejadian: **22** (naik 21, turun 1).
- Per komoditas: Cabai Merah Besar 7, Cabai Rawit Merah 5, Cabai Rawit Hijau 5, Cabai Merah Keriting 3, Minyak Goreng Kemasan Bermerk 1 1, Minyak Goreng Kemasan Bermerk 2 1.
- Kandidat salah input (harga langsung kembali ke level semula dalam ≤ 2 pengamatan): **0**, ditambah **0** perubahan yang merupakan pemulihannya.
- Tampak sebagai perubahan harga nyata: **22**.
- Terjadi ≤ 21 hari sebelum Idul Fitri: **11** dari 22.
- Minyak Goreng Kemasan Bermerk 1 2022-03-18 (+78.6%): HET minyak goreng kemasan dicabut (Permendag No. 11 Tahun 2022, ditetapkan 16 Maret 2022).
- Minyak Goreng Kemasan Bermerk 2 2022-03-18 (+78.6%): HET minyak goreng kemasan dicabut (Permendag No. 11 Tahun 2022, ditetapkan 16 Maret 2022).
- Angka tetap dibiarkan sesuai sumber; kolom `dugaan` hanya penanda untuk analisis, bukan koreksi.

## Catatan metode

- Kalender libur: `data/referensi/kalender_libur_2018_2026.csv` (libur nasional, cuti bersama, dan libur khusus seperti hari pemungutan suara), disusun dari SKB 3 Menteri dan Keppres tiap tahun; lihat `data/referensi/README.md`.
- Lonjakan: |harga / harga pengamatan sebelumnya − 1| > 50%. "Kembali" = dalam 5 pengamatan berikutnya harga kembali ke ±10% dari harga sebelum lonjakan.
- Semua temuan bersifat penanda kualitas data; tidak ada nilai yang diubah atau diisi.
