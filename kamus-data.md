# Kamus Data

Berkas: `data/sampel/harga_pangan_semarang_sampel.csv` (300 baris, sampel acak dari data bersih lengkap)

Sumber: PIHPS Nasional, Bank Indonesia. Pasar tradisional, Kota Semarang, Provinsi Jawa Tengah, laporan harian, 1 Januari 2018 s.d. 27 November 2026. Sumber data mentah: https://www.bi.go.id/hargapangan/TabelHarga/PasarTradisionalDaerah (hak cipta PIHPS Nasional). Cara pengambilan data dicatat di `sumber-data.md`.

## Kolom

| Kolom | Tipe | Arti | Contoh |
|---|---|---|---|
| `tanggal` | tanggal (YYYY-MM-DD) | Tanggal pencatatan harga (hanya hari kerja, Senin sampai Jumat) | `2023-07-26` |
| `komoditas` | teks | Nama komoditas (level 2 di PIHPS), 21 komoditas | `Gula Pasir Kualitas Premium` |
| `kategori` | teks | Kelompok komoditas (level 1 di PIHPS), 10 kategori | `Gula Pasir` |
| `harga` | bilangan bulat | Harga rata-rata di pasar tradisional dalam Rupiah per kg/liter. Kosong berarti tidak ada data | `14750` |

## Catatan penting

1. Harga kosong berasal dari tanda "-" di data asli dan **tidak diisi** dengan perkiraan. 106 dari 113 tanggal yang kosong seluruhnya cocok dengan kalender libur resmi (`data/referensi/kalender_libur_2018_2026.csv`). Berkas sampel ini hanya berisi baris yang ada harganya; harga kosong hanya ada di data lengkap.
2. Baris level 1 PIHPS (rata-rata per kategori) tidak dimasukkan agar tidak terjadi hitung ganda. Kolom `kategori` diambil dari baris level 1 tersebut.
3. Angka dengan pemisah ribuan koma (mis. "16,100") sudah diubah menjadi bilangan bulat (16100).
4. Nama komoditas sudah dirapikan (spasi berlebih dihapus).
5. Data lengkap tidak di-commit; hanya sampel ini yang ada di repositori.

## Daftar komoditas dan kategori

| Kategori | Komoditas |
|---|---|
| Beras | Beras Kualitas Bawah I, Beras Kualitas Bawah II, Beras Kualitas Medium I, Beras Kualitas Medium II, Beras Kualitas Super I, Beras Kualitas Super II |
| Daging Ayam | Daging Ayam Ras Segar |
| Daging Sapi | Daging Sapi Kualitas 1, Daging Sapi Kualitas 2 |
| Telur Ayam | Telur Ayam Ras Segar |
| Bawang Merah | Bawang Merah Ukuran Sedang |
| Bawang Putih | Bawang Putih Ukuran Sedang |
| Cabai Merah | Cabai Merah Besar, Cabai Merah Keriting |
| Cabai Rawit | Cabai Rawit Hijau, Cabai Rawit Merah |
| Minyak Goreng | Minyak Goreng Curah, Minyak Goreng Kemasan Bermerk 1, Minyak Goreng Kemasan Bermerk 2 |
| Gula Pasir | Gula Pasir Kualitas Premium, Gula Pasir Lokal |

## Hasil analisis lanjutan (`hasil_analisis/`)

Sembilan berkas di bawah adalah keluaran `scripts/analisis_lanjutan.py` (Issue #6 dan #7) yang dipakai dashboard v2. Semuanya berupa **agregat**, bukan data harian. Dasar perhitungannya data bersih 1 Januari 2018 s.d. 27 November 2026 (48.825 baris). Harga dalam Rupiah per kg, kecuali minyak goreng per liter (lihat kolom `satuan`).

Istilah yang dipakai di beberapa berkas:
- **Harga mingguan**: rata-rata harga harian dalam satu minggu yang berakhir hari Jumat. Minggu tanpa data dibiarkan kosong.
- **CV (koefisien variasi)**: simpangan baku ÷ rata-rata × 100. Makin besar, makin naik-turun harganya.
- **Model perkiraan**: `naif` (harga minggu terakhir dipakai untuk minggu-minggu berikutnya), `rata4` (rata-rata 4 minggu terakhir), `drift12` (melanjutkan tren 12 minggu terakhir), `musiman52` (pola minggu yang sama tahun lalu, disesuaikan dengan level harga sekarang), `ses` (exponential smoothing sederhana). Aturan kelompok: `naif` dipakai, kecuali model lain minimal 10% lebih akurat (MAPE lebih kecil).
- **Uji mundur**: model dicoba pada 26 titik waktu terakhir seolah-olah masa depan belum diketahui, lalu hasil perkiraannya dibandingkan dengan harga yang benar-benar terjadi.

### `deskriptif_statistik.csv` (21 baris, satu per komoditas)

| Kolom | Tipe | Arti |
|---|---|---|
| `komoditas`, `kategori` | teks | Nama komoditas dan kelompoknya |
| `satuan` | teks | `kg` atau `liter` |
| `jumlah_hari` | bilangan bulat | Jumlah tanggal dalam data (2.325) |
| `hari_terisi` | bilangan bulat | Jumlah tanggal yang ada harganya |
| `persen_kosong` | desimal (%) | Persentase tanggal tanpa harga |
| `tanggal_awal`, `tanggal_akhir` | tanggal | Tanggal pertama dan terakhir yang ada harganya |
| `rata_rata`, `median` | bilangan bulat (Rp) | Rata-rata dan nilai tengah harga harian 2018–2026 |
| `simpangan_baku` | bilangan bulat (Rp) | Simpangan baku harga harian |
| `cv_keseluruhan_persen` | desimal (%) | CV harga harian selama 2018–2026 |
| `harga_min`, `tanggal_min` | Rp, tanggal | Harga terendah dan tanggal pertama terjadinya |
| `harga_max`, `tanggal_max` | Rp, tanggal | Harga tertinggi dan tanggal pertama terjadinya |
| `rata_12_bulan_terakhir` | bilangan bulat (Rp) | Rata-rata harga harian 12 bulan terakhir sebelum `tanggal_akhir` |

### `deskriptif_kuantil_tahunan.csv` (189 baris = 21 komoditas × 9 tahun)

| Kolom | Tipe | Arti |
|---|---|---|
| `komoditas` | teks | Nama komoditas |
| `tahun` | bilangan bulat | Tahun (2026 hanya sampai 27 November) |
| `p10`, `p25`, `median`, `p75`, `p90` | bilangan bulat (Rp) | Persentil harga harian dalam tahun itu (mis. `p10` = 10% hari harganya di bawah angka ini) |
| `rata_rata` | bilangan bulat (Rp) | Rata-rata harga harian dalam tahun itu |
| `hari_terisi` | bilangan bulat | Jumlah hari yang ada harganya dalam tahun itu |

### `diagnostik_cv_tahunan.csv` (189 baris = 21 komoditas × 9 tahun)

| Kolom | Tipe | Arti |
|---|---|---|
| `komoditas` | teks | Nama komoditas |
| `tahun` | bilangan bulat | Tahun |
| `cv_persen` | desimal (%) | CV harga harian dalam tahun itu (seberapa naik-turun harga sepanjang tahun) |

### `diagnostik_anomali.csv` (195 baris, satu per kejadian)

Perubahan harga mingguan yang jauh dari kebiasaan komoditas itu sendiri.

| Kolom | Tipe | Arti |
|---|---|---|
| `komoditas` | teks | Nama komoditas |
| `akhir_minggu` | tanggal | Jumat akhir minggu terjadinya perubahan |
| `harga_minggu_sebelum`, `harga_minggu_ini` | bilangan bulat (Rp) | Harga mingguan minggu sebelumnya dan minggu ini |
| `selisih_rp` | bilangan bulat (Rp) | `harga_minggu_ini` − `harga_minggu_sebelum` |
| `perubahan_persen` | desimal (%) | Perubahan dibanding minggu sebelumnya |
| `z_robust` | desimal | Seberapa jauh perubahan ini dari perubahan mingguan yang biasa (dihitung dengan median dan MAD agar tidak terpengaruh nilai ekstrem) |
| `arah` | teks | `naik` atau `turun` |
| `metode` | teks | Aturan yang dipakai: \|z_robust\| > 3,5 dan perubahan ≥ 3% |

### `diagnostik_lebaran_pembanding.csv` (21 baris, satu per komoditas)

Apakah kenaikan menjelang Idul Fitri lebih besar daripada kenaikan pada periode biasa. Ukuran kenaikan = rata-rata harga 14 hari sebelum suatu tanggal dibanding rata-rata 45–31 hari sebelumnya (sama dengan `diagnostik_lebaran.csv`). Idul Fitri 2018–2025; "periode biasa" = semua tanggal yang berjarak lebih dari 60 hari dari Idul Fitri.

| Kolom | Tipe | Arti |
|---|---|---|
| `komoditas` | teks | Nama komoditas |
| `rata_menjelang_lebaran_persen` | desimal (%) | Rata-rata kenaikan menjelang Idul Fitri selama 8 tahun |
| `tahun_naik`, `jumlah_tahun` | bilangan bulat | Berapa tahun harga naik menjelang Idul Fitri, dari berapa tahun |
| `p_nilai_uji_tanda` | desimal | Peluang mendapat sebanyak `tahun_naik` (atau lebih) secara kebetulan bila menjelang Idul Fitri sama saja dengan periode biasa. Makin kecil (mis. < 0,05), makin kuat bukti pola Lebaran |
| `median_periode_biasa_persen`, `p75_periode_biasa_persen`, `p90_periode_biasa_persen` | desimal (%) | Median, persentil 75, dan persentil 90 ukuran kenaikan pada periode biasa |
| `persen_periode_biasa_naik` | desimal (%) | Persentase tanggal periode biasa yang ukurannya naik |
| `persentil_lebaran_di_periode_biasa` | desimal (%) | Posisi kenaikan Lebaran di antara periode biasa (mis. 85 = lebih besar dari 85% periode biasa) |
| `jumlah_tanggal_pembanding` | bilangan bulat | Jumlah tanggal periode biasa yang dibandingkan |

### `prediksi_horizon_akurasi.csv` (315 baris = 21 komoditas × 3 horizon × 5 model)

| Kolom | Tipe | Arti |
|---|---|---|
| `komoditas` | teks | Nama komoditas |
| `horizon_minggu` | bilangan bulat | Jangkauan perkiraan yang diuji: 4, 8, atau 12 minggu |
| `model` | teks | `naif`, `rata4`, `drift12`, `musiman52`, atau `ses` |
| `mae` | bilangan bulat (Rp) | Rata-rata selisih mutlak perkiraan dengan harga sebenarnya |
| `rmse` | bilangan bulat (Rp) | Akar rata-rata kuadrat selisih (lebih menghukum meleset besar) |
| `mape_persen` | desimal (%) | Rata-rata meleset dalam persen |
| `jumlah_uji` | bilangan bulat | Jumlah pasangan perkiraan–kenyataan dalam uji mundur |
| `dipakai` | `True`/`False` | Model yang dipilih untuk komoditas dan horizon itu |

### `prediksi_12minggu.csv` (576 baris)

Perkiraan harga mingguan ke depan untuk horizon 8 dan 12 minggu. Perkiraan 4 minggu resmi tetap ada di `prediksi_4minggu.csv`.

| Kolom | Tipe | Arti |
|---|---|---|
| `komoditas` | teks | Nama komoditas |
| `horizon_minggu` | bilangan bulat | 4, 8, atau 12 (baris horizon 4 hanya berisi pembanding naif) |
| `minggu_ke` | bilangan bulat | Minggu ke-berapa setelah minggu terakhir data |
| `peran` | teks | `dipakai` = model terpilih; `pembanding_naif` = perkiraan naif sebagai pembanding bila model terpilih bukan naif |
| `akhir_minggu` | tanggal | Jumat akhir minggu yang diperkirakan |
| `perkiraan` | bilangan bulat (Rp) | Harga mingguan yang diperkirakan |
| `batas_bawah_80`, `batas_atas_80` | bilangan bulat (Rp) | Rentang 80%: berdasarkan uji mundur, sekitar 8 dari 10 kali harga sebenarnya jatuh di dalam rentang ini |
| `model` | teks | Model yang menghasilkan perkiraan |
| `mape_uji_persen` | desimal (%) | MAPE model itu pada uji mundur |
| `harga_minggu_terakhir` | bilangan bulat (Rp) | Harga mingguan terakhir yang diketahui |

### `preskriptif_ambang_posisi.csv` (21 baris, satu per komoditas)

Dasar penilaian "lebih murah/mahal dari biasanya" di dashboard. Posisi = harga minggu ini dibanding rata-rata 8 minggu terakhir (%).

| Kolom | Tipe | Arti |
|---|---|---|
| `komoditas` | teks | Nama komoditas |
| `posisi_p20_persen` | desimal (%) | Persentil 20 posisi; di bawah angka ini = lebih murah dari biasanya |
| `posisi_median_persen` | desimal (%) | Posisi yang paling umum (nilai tengah) |
| `posisi_p80_persen` | desimal (%) | Persentil 80 posisi; di atas angka ini = lebih mahal dari biasanya |
| `jumlah_minggu` | bilangan bulat | Jumlah minggu yang dihitung |

### `preskriptif_uji_pola.csv` (21 baris, satu per komoditas)

Seberapa sering sinyal pola musiman "bulan depan cenderung naik/turun minimal 3%" terbukti. Diuji secara *leave-one-year-out* 2018–2025: pola untuk tiap tahun dihitung tanpa memakai tahun itu, lalu dicocokkan dengan perubahan yang benar-benar terjadi.

| Kolom | Tipe | Arti |
|---|---|---|
| `komoditas` | teks | Nama komoditas |
| `sinyal_naik` | bilangan bulat | Jumlah kasus pola menunjukkan bulan depan naik ≥ 3% |
| `sinyal_naik_terbukti_persen` | desimal (%) | Persentase kasus itu yang harganya benar-benar naik |
| `rata_perubahan_saat_sinyal_naik_persen` | desimal (%) | Rata-rata perubahan harga yang terjadi saat ada sinyal naik |
| `sinyal_turun` | bilangan bulat | Jumlah kasus pola menunjukkan bulan depan turun ≥ 3% |
| `sinyal_turun_terbukti_persen` | desimal (%) | Persentase kasus itu yang harganya benar-benar turun |
| `rata_perubahan_saat_sinyal_turun_persen` | desimal (%) | Rata-rata perubahan harga yang terjadi saat ada sinyal turun |

Kosong pada kolom persen berarti tidak ada sinyal untuk komoditas itu.
