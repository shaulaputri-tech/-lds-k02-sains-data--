# Data referensi

## `kalender_libur_2018_2026.csv`

Daftar hari libur di Indonesia 1 Januari 2018 s.d. 31 Desember 2026, dipakai `scripts/cek_kualitas_data.py`
untuk memeriksa apakah tanggal tanpa data harga di PIHPS memang hari libur.

| Kolom | Isi |
|---|---|
| `tanggal` | Tanggal (YYYY-MM-DD) |
| `keterangan` | Nama hari libur |
| `jenis` | `libur nasional`, `cuti bersama`, atau `libur khusus` (hari pemungutan suara, libur tambahan) |

Isi: 210 tanggal (143 libur nasional, 61 cuti bersama, 6 libur khusus), termasuk yang jatuh pada Sabtu/Minggu.

**Dasar penyusunan**
- Libur nasional dan cuti bersama mengikuti SKB 3 Menteri dan Keppres cuti bersama tiap tahun, termasuk
  perubahan di tengah tahun (misalnya pemangkasan cuti bersama 2020 dan pergeseran Tahun Baru Islam serta
  Maulid Nabi 2021).
- Daftar cuti bersama dan hari pemungutan suara dicocokkan dengan tabel di pustaka Python `holidays`
  (vacanza/holidays, lisensi MIT), yang mencantumkan tautan SKB/Keppres untuk setiap tahun.
- Tahun 2026 dicocokkan dengan data Google Calendar libur Indonesia (guangrei/APIHariLibur_V2): semua tanggal
  pada hari kerja cocok.
- Diuji terhadap data PIHPS Kota Semarang (dicek 9 Desember 2026): 106 dari 113 tanggal tanpa data cocok dengan
  kalender ini. Rincian lewat `scripts/cek_kualitas_data.py`.

**Batasan**
- Libur daerah (misalnya cuti khusus Pemkot Semarang) tidak dimasukkan.
- Disusun Kaila Adnani dengan bantuan AI (Claude); lihat LOG-AI.md.
