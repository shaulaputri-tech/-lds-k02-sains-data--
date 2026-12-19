## Kaila Adnani

Alat AI: Claude (Anthropic), lewat claude.ai. Entri 1–4 bertanggal 27 November 2026 (model Claude Sonnet 5.5); entri 5–7 bertanggal 9 Desember 2026 (model Claude Opus 5.5).

### Entri 1: Memahami tugas dan menyusun langkah kerja

- **Tanggal:** 2026-11-27
- **Nama:** Kaila
- **Perintah:** Mengunggah tangkapan layar tiga issue GitHub (pengambilan data, #5 pembersihan data, #8 berkas pribadi) dan meminta langkah pengerjaan dari awal.
- **Hasil:** Pemetaan tugas, aturan bersama, dan urutan langkah pengerjaan.
- **Yang dicek:** Isi pemetaan saya cocokkan dengan teks issue di GitHub. AI sempat salah memetakan pembagian tugas; saya koreksi: data PIHPS diambil Shaula (Issue #4, commit 3b80c2c), saya yang membersihkan (Issue #5).

### Entri 2: Skrip pembersihan data (issue #5)

- **Tanggal:** 2026-11-27
- **Nama:** Kaila
- **Perintah:** Mengunggah zip data mentah PIHPS Kota Semarang 2018 sampai 2026 dan meminta pembersihan sesuai checklist issue #5.
- **Hasil:** Skrip `bersihkan_pihps.py` yang menggabungkan file tahunan menjadi tabel format panjang (`tanggal`, `komoditas`, `kategori`, `harga`), mengubah "16,100" menjadi 16100, mengubah "-" menjadi kosong tanpa diisi tebakan, dan merapikan nama komoditas. Keluarannya: data bersih lengkap (48.825 baris), sampel 300 baris, dan catatan temuan kualitas (113 tanggal tanpa data, 1 tanggal kosong sebagian, 22 lonjakan harga lebih dari 50%, tidak ada duplikat).
- **Yang dicek:** (a) AI membandingkan 12 sel acak hasil bersih dengan data mentah dan semuanya cocok. (b) Saya menjalankan ulang skripnya di Google Colab dan hasilnya 48.825 baris, 21 komoditas, dan 300 baris sampel. (c) Saya membuka sampel dan mencocokkan beberapa baris dengan data mentah. (d) Saya membaca isi skrip sampai paham cara kerjanya.

### Entri 3: Kamus data

- **Tanggal:** 2026-11-27
- **Nama:** Kaila
- **Perintah:** Meminta `kamus-data.md` untuk berkas sampel.
- **Hasil:** Kamus berisi kolom, tipe, arti, contoh, catatan pembersihan, dan daftar 21 komoditas dengan 10 kategori.
- **Yang dicek:** AI semula menulis bahwa data kosong "sebagian besar hari libur" tanpa mencocokkan dengan kalender libur; kalimat itu diganti dengan pernyataan yang lebih hati-hati. Saya juga mencocokkan daftar komoditas dan kategori dengan sampel.

### Entri 4: Sumber data (issue pengambilan data)

- **Tanggal:** 2026-11-27
- **Nama:** Kaila
- **Perintah:** Meminta draf `sumber-data.md` untuk topik harga pangan.
- **Hasil:** Berkas berisi sumber, cara mengambil, lisensi dan izin, frekuensi, perkiraan baris, data pribadi, dan keterbatasan.
- **Yang dicek:** Angka dalam berkas (48.825 baris, 113 hari kosong, 2.376 sel kosong, 22 lonjakan) saya cocokkan dengan hasil skrip. Tautan sumber dan keterangan cara pengambilan saya cocokkan dengan `metadata_pengambilan.json` dan dengan halaman situs PIHPS yang saya buka sendiri.

### Entri 5: Kalender libur dan pemeriksaan kualitas data (lanjutan issue #5)

- **Tanggal:** 2026-12-09
- **Nama:** Kaila
- **Perintah:** Meminta AI membaca seluruh repo kelompok, lalu menutup tiga catatan yang masih terbuka di `sumber-data.md`: kecocokan 113 tanggal kosong dengan kalender libur resmi, tanggal kosong sebagian 17 Maret 2022, dan 22 lonjakan harga lebih dari 50%. AI juga diminta mengunggah hasilnya ke GitHub lewat browser dengan akun saya sendiri (saya yang login), dalam PR #9.
- **Hasil:** (1) `data/referensi/kalender_libur_2018_2026.csv` (210 tanggal libur nasional, cuti bersama, dan libur khusus) beserta `README.md`. (2) `scripts/cek_kualitas_data.py`. (3) `hasil_analisis/kualitas_*.csv` dan `kualitas_ringkasan.md`. (4) Pembaruan bagian keterbatasan di `sumber-data.md` dan `kamus-data.md`. Skrip pembersihan asli saya (`scripts/bersihkan_pihps.py`) ikut diunggah tanpa perubahan. Temuan baru: 106 dari 113 tanggal kosong cocok dengan hari libur; sejak 2024 harga pada hari libur sama persis dengan hari kerja sebelumnya (kemungkinan salinan); 17 Maret 2022 bertepatan dengan pencabutan HET minyak goreng kemasan; 11 dari 22 lonjakan terjadi menjelang Idul Fitri.
- **Yang dicek:**
  - Oleh AI: skrip diuji pada data buatan berisi kasus yang sudah diketahui jawabannya. Kalender 2026 dicocokkan dengan data Google Calendar libur Indonesia; daftar cuti bersama dicocokkan dengan pustaka `holidays` yang mencantumkan SKB/Keppres. AI mengunduh ulang data PIHPS lewat browser dan menghitung ulang angka dasar (48.825 baris, 2.325 tanggal, 2.376 sel kosong, 113 tanggal kosong, 22 lonjakan), semuanya sama dengan `sumber-data.md`. Penjelasan 17 Maret 2022 dicek ke berita dan Permendag No. 11 Tahun 2022. Setiap file yang diunggah ke GitHub dibandingkan ulang dengan file aslinya dan identik.
  - Oleh saya: menjalankan `bersihkan_pihps.py` dan `cek_kualitas_data.py` di Google Colab dengan 9 file data mentah saya; hasilnya 48.825 baris, 113 tanggal kosong (106 cocok dengan kalender libur), 1 tanggal kosong sebagian, dan 22 lonjakan, sama dengan angka di `sumber-data.md` dan hitungan AI.

### Entri 6: Koreksi Entri 1 dan kamus hasil analisis lanjutan (tugas dari Shaula)

- **Tanggal:** 2026-12-09
- **Nama:** Kaila
- **Perintah:** Meneruskan daftar tugas dari Shaula, lalu meminta AI memperbaiki satu kalimat di Entri 1 dan menyusun kamus untuk 9 file hasil analisis lanjutan di `kamus-data.md`.
- **Hasil:** Kalimat Entri 1 diperbaiki (data diambil Shaula, saya yang membersihkan). Bagian baru "Hasil analisis lanjutan" di `kamus-data.md` berisi istilah umum dan arti kolom 9 file.
- **Yang dicek:**
  - Oleh AI: arti tiap kolom diambil dari kode `scripts/analisis_lanjutan.py` dan `analisis_harga_pangan.py`, lalu dicocokkan dengan isi file (jumlah baris, horizon, satuan, ambang anomali).
  - Oleh saya: membaca draf kamus sebelum dimasukkan ke PR #9 dan menyetujuinya.

### Entri 7: Tabel pembagian kerja dan uji skill xlsx

- **Tanggal:** 2026-12-09
- **Nama:** Kaila
- **Perintah:** (1) Meminta AI menyusun tabel pembagian kerja dan bukti setiap anggota di `00-admin/anggota.md` (PR #10). (2) Meminta langkah uji skill `xlsx` dengan vs tanpa skill untuk `SKILL-TERPASANG.md`, lalu menjalankan ujinya sendiri di claude.ai.
- **Hasil:** (1) Bagian "Pembagian kerja dan bukti" di `anggota.md`, disusun dari riwayat commit dan issue. (2) Baris `xlsx` di `SKILL-TERPASANG.md`: tanpa skill, Claude hanya memberi langkah manual; dengan skill, Claude membuat file Excel 3 sheet dengan rumus, header rapi, dan 21 komoditas.
- **Yang dicek:**
  - Oleh AI: isi tabel kontribusi dicocokkan dengan riwayat commit dan issue tiap anggota. File Excel hasil uji dibuka dan diperiksa (rumus, format, jumlah komoditas); tiga komoditas dicocokkan dengan file sampel dan sama.
  - Oleh saya: menjalankan kedua uji dengan file sampel dan perintah yang sama, mengambil screenshot hasilnya, dan membaca draf tabel kontribusi sebelum diajukan.

---

## Galih Chandra Athallah

Alat AI: Google Gemini (`gemini.google.com` versi web), diakses lewat Google Chrome di macOS. Semua entri bertanggal 27 November 2026.

### Entri 1: Riset kreatif dan verifikasi bukti 3 dasbor pembanding (Issue #3)

- **Tanggal:** 2026-11-27
- **Nama:** Galih
- **Perintah:** Meminta penyusunan tabel perbandingan 3 dasbor/portal harga pangan untuk `01-riset/riset-kreatif.md` dan mengunggah tangkapan layar bertanggal dari tiga situs resmi (Portal Satu Data Kota Semarang, Panel Harga Pangan Bapanas, dan SP2KP Kementerian Perdagangan RI) untuk diverifikasi kesesuaian filter dan bukti fisiknya.
- **Hasil:** Tabel riset kreatif berisi 3 temuan pembanding lengkap dengan pembuat, tautan, pertanyaan yang dijawab (deskriptif), celah (prediktif & preskriptif), serta rujukan ke tiga berkas tangkapan layar di `00-admin/bukti/` (`bukti-1-satu-data-semarang.png`, `bukti-2-panel-harga-bapanas.png`, `bukti-3-sp2kp-kemendag.png`).
- **Yang dicek:** Saya membuka langsung ketiga situs pemerintah tersebut di browser, memfilter wilayah Kota Semarang/Jawa Tengah dan komoditas pangan, memastikan tanggal dan jam pada tangkapan layar Mac terlihat jelas, serta mencocokkan seluruh nama berkas dan tautan sebelum di-commit.

### Entri 2: Penulisan ulang `KENAPA-KAMI.md` (v1) dan pembersihan Papan Status `README.md` (Issue #3)

- **Tanggal:** 2026-11-27
- **Nama:** Galih
- **Perintah:** Meminta penulisan ulang `KENAPA-KAMI.md` v1 agar selaras dengan topik baru kelompok ("Belanja Hemat Bergizi Semarang") serta pembaruan Papan Status di `README.md` agar mencerminkan pembagian tugas dan progres anggota terkini.
- **Hasil:** Draf lengkap `KENAPA-KAMI.md` v1 (tabel perbandingan alternatif gratis beserta tanggal cek, alasan sistem dibuat, dan batasan kapan alternatif lebih baik) serta `README.md` yang sudah diperbarui dan dibersihkan dari sisa kerangka topik awal (gizi ibu hamil).
- **Yang dicek:** Saya memeriksa ulang kesesuaian isi `KENAPA-KAMI.md` dengan ketiga bukti tangkapan layar di `00-admin/bukti/` dan menghapus direktori `dashboard-gizi-bumil/` agar struktur repositori sepenuhnya selaras dengan topik harga pangan.

### Entri 3: Dokumentasi harness, pengujian skill, dan pencatatan log AI (Issue #8)

- **Tanggal:** 2026-11-27
- **Nama:** Galih
- **Perintah:** Memberikan instruksi Issue #8 serta isi mentah `HARNESS.md`, `SKILL-TERPASANG.md`, dan `LOG-AI.md` untuk melengkapi bagian milik Galih tanpa menimpa catatan Shaula dan Kaila.
- **Hasil:** Penambahan subbagian `Harness Galih Chandra Athallah` dan `Sambungan ke aplikasi lain (riset dasbor pembanding)` di `HARNESS.md`, penambahan hasil uji perbandingan skill serta kandidat skill yang ditolak di `SKILL-TERPASANG.md`, dan pencatatan riwayat kerja AI di `LOG-AI.md`.
- **Yang dicek:** Saya memastikan catatan milik Shaula dan Kaila tetap utuh, nomor commit dan nama berkas bukti cocok dengan riwayat repositori GitHub, dan seluruh entri di-commit langsung menggunakan akun GitHub saya (`galihabdann04-code`).

### Entri 4: Perbaikan tautan Papan Status, persetujuan pertanyaan v2, dan perbandingan fitur di `KENAPA-KAMI.md` (Issue #2, #3)

- **Tanggal:** 2026-12-11
- **Nama:** Galih
- **Alat AI:** Claude (claude.ai) dengan browser bawaan aplikasi desktop Claude, memakai akun GitHub saya.
- **Perintah:** Meminta AI mengerjakan sisa tugas saya di GitHub sesuai daftar dari Shaula: memperbaiki tautan Papan Status, menutup Issue #2, dan menambah tabel perbandingan fitur di `KENAPA-KAMI.md`.
- **Hasil:** (a) 8 tautan Papan Status di `README.md` diarahkan ke repo `shaulaputri-tech`. (b) Issue #2 ditutup dengan komentar "Setuju dengan pertanyaan v2" setelah AI meringkas isi v2 dan saya menyetujuinya. (c) Bagian "Perbandingan fitur dengan dashboard v2" di `KENAPA-KAMI.md`.
- **Yang dicek:** Oleh AI: README dibaca ulang setelah diubah (0 tautan lama tersisa, 8 tautan baru); ketiga situs pembanding dibuka langsung pada 11 Des 2026 (Panel Harga Bapanas: halaman beranda dan peta; SP2KP: beranda dan Tabulasi Harga; Satu Data Semarang: pencarian "harga" hanya berisi indikator tahunan); dashboard dibangunkan dari mode tidur dan halaman Ringkasan tampil dengan data s.d. 27 Nov 2026. Oleh Galih: saya membuka SP2KP Kemendag dan melihat peta perbandingan harga di tingkat provinsi, grafik Series Perkembangan Harga Nasional Tertimbang (HNT) sebulan terakhir, serta tabel perbandingan harga nasional tertimbang untuk beras, gula, minyak goreng, daging, dan komoditas lain. Ini sesuai dengan baris "Tren historis" dan "Peta" untuk SP2KP di tabel `KENAPA-KAMI.md`.

---

## Shaula Putri

Alat AI: Claude (Claude Code, aplikasi desktop Claude) di laptop Shaula. Entri 1–3 dipulihkan dari commit `3b80c2c`
karena sempat tertimpa saat `LOG-AI.md` diperbarui; isinya tidak diubah selain penyesuaian format.

### Entri 1: Dashboard topik awal — status gizi ibu hamil (sebelum topik diganti)

- **Tanggal:** 2026-11-26
- **Nama:** Shaula
- **Perintah:** Mengerjakan "Dashboard Monitoring dan Analisis Status Gizi Ibu Hamil di Kota Semarang" secara bertahap (Tahap 1–5), hanya dari data resmi, tanpa data dummy, dengan KEK dan Anemia dianalisis terpisah. Setiap tahap disetujui dulu sebelum lanjut.
- **Hasil:** Folder `dashboard-gizi-bumil/` (sumber resmi Satu Data Kota Semarang, Lampiran Profil Kesehatan 2022 Tabel 32, Geoportal Kota Semarang; validasi data; EDA; dashboard Streamlit live di https://gizi-bumil-semarang.streamlit.app). Folder ini kemudian dihapus dari `main` oleh Galih (`74115b4`) karena topik kelompok diganti ke harga pangan; isinya tetap ada di riwayat git.
- **Yang dicek:** Oleh AI: total Tabel 32 cocok dengan baris JUMLAH di PDF; 90 kombinasi filter dashboard lolos tanpa error; pipeline diulang dari repo bersih menghasilkan file identik. Oleh Shaula: menyetujui setiap tahap dan pengaturan deploy.

### Entri 2: Pengisian awal berkas template TK1 (topik awal)

- **Tanggal:** 2026-11-27
- **Nama:** Shaula
- **Perintah:** Mengisi berkas template TK1 berdasarkan pekerjaan dashboard gizi ibu hamil.
- **Hasil:** Draf awal `sumber-data.md`, `keputusan-dan-pertanyaan.md`, `kamus-data.md`, `data/sampel/`, `KENAPA-KAMI.md`, bagian Shaula di `HARNESS.md` dan `SKILL-TERPASANG.md`. Berkas-berkas ini kemudian ditulis ulang anggota lain untuk topik harga pangan.
- **Yang dicek:** Oleh AI: setiap angka diambil dari berkas hasil di `dashboard-gizi-bumil/`.

### Entri 3: Pengambilan data harga pangan PIHPS (Issue #4)

- **Tanggal:** 2026-11-27
- **Nama:** Shaula
- **Perintah:** Mencari sumber harga pangan harian Kota Semarang, lalu mengambil data mentahnya.
- **Hasil:** Sumber terpilih PIHPS Nasional (Bank Indonesia). Script `scripts/ambil_data_pihps.py` mengunduh data harian Kota Semarang, pasar tradisional, 1 Jan 2018 – 27 Nov 2026: 2.325 tanggal × 31 baris (21 komoditas + 10 kategori), 95,1% sel terisi. Data mentah disimpan di `data/mentah/` (tidak di-commit) dan dikirim ke Kaila dalam bentuk zip untuk Issue #5. Kandidat sumber yang ditolak: Satu Data Kota Semarang (tahunan), Satu Data Jateng (1 tanggal), BPS IHK (indeks), Panel Harga Bapanas (ekspor tidak pasti), data penumpang Trans Semarang (tahunan).
- **Yang dicek:** Oleh AI: jumlah tanggal dan sel terisi per tahun dihitung dari berkas yang diunduh; 12 harga dari pengambilan uji (Jan 2018, Jan 2020, Nov 2026) cocok 12/12 dengan berkas akhir.

### Entri 4: Pemeriksaan hasil kerja kelompok dan pelengkapan bagian Shaula

- **Tanggal:** 2026-11-27
- **Nama:** Shaula
- **Perintah:** Memeriksa progres Galih dan Kaila di GitHub, lalu melengkapi bagian Shaula yang kurang.
- **Hasil:** Entri 1–3 dipulihkan; `01-riset/sumber-data.md` dilengkapi tabel inventaris dan catatan sesuai template (isi tulisan Kaila dipertahankan); sampel topik awal (`puskesmas_2022.csv`, `kota_tahunan.csv`) dihapus dari `data/sampel/`; bagian Shaula di `HARNESS.md` dan `SKILL-TERPASANG.md` diperbarui untuk topik harga pangan.
- **Yang dicek:** Oleh AI: angka pada `sumber-data.md` dan `kamus-data.md` buatan Kaila dihitung ulang dari data mentah dan semuanya cocok (48.825 baris, 2.325 tanggal, 2.376 sel kosong = 4,9%, 113 tanggal kosong, 1 tanggal kosong sebagian pada 17 Maret 2022, 22 lonjakan >50%); 300 dari 300 baris `harga_pangan_semarang_sampel.csv` cocok dengan data mentah. Tujuh angka yang terlihat pada tangkapan layar halaman PIHPS (`00-admin/bukti/pihps-halaman.png`, 1–2 Januari 2018) cocok 7/7 dengan data unduhan.

### Entri 5: Dashboard "Belanja Hemat Bergizi Semarang" (Issue #7)

- **Tanggal:** 2026-11-27
- **Nama:** Shaula
- **Perintah:** Membuat dashboard Streamlit untuk topik harga pangan dengan memakai ulang tampilan dashboard topik awal, hanya memakai data ringkasan.
- **Hasil:** Folder `dashboard/`: `siapkan_data.py` (ringkasan bulanan 2.247 baris, mingguan 26 minggu 546 baris, harian 20 hari kerja 420 baris), `app.py` (5 tab: Harga Terbaru, Tren & Pola, Prediksi, Rekomendasi Belanja, Data & Metodologi), `requirements.txt`, `README.md`. Tab Pola, Prediksi, dan Rekomendasi membaca `hasil_analisis/` dari Issue #6; selama belum ada, dashboard menampilkan pemberitahuan.
- **Yang dicek:** Oleh AI: 20 kombinasi filter diuji otomatis tanpa error (dengan dan tanpa hasil analisis); tampilan tiap tab diperiksa di browser; perbaikan format Rupiah di tabel dan kalimat kesimpulan menjelang Idul Fitri (menyebut komoditas paling konsisten, bukan hanya kenaikan terbesar). Oleh Shaula: versi 1 tidak dicek sendiri sebelum diganti versi 2; pengecekan sendiri dicatat di Entri 8.

### Entri 6: Menyelesaikan sisa tugas kelompok (Issue #2, #3, #6, #8)

- **Tanggal:** 2026-11-27
- **Nama:** Shaula
- **Perintah:** Mengerjakan sisa tugas yang belum selesai: revisi 4 pertanyaan, perapian `AGENTS.md`/`README.md`, analisis 4 jenis, dan uji skill dataviz. Draf revisi pertanyaan dan analisis sebelumnya sudah dikirim ke Galih dan Kaila (komentar Issue #2 dan #6); karena belum ada perubahan dari mereka, Shaula yang meng-commit, dan mereka tetap bisa meninjau.
- **Hasil:** `01-riset/keputusan-dan-pertanyaan.md` v2 (hasil uji AI dari Galih dipertahankan); struktur folder di `AGENTS.md` dan `README.md`; `scripts/analisis_harga_pangan.py` + `hasil_analisis/` (9 CSV + laporan); `scripts/uji_skill_dataviz.py` + hasil uji di `SKILL-TERPASANG.md`.
- **Yang dicek:** Oleh AI: tanggal Idul Fitri 2018–2025 dicocokkan dengan pengumuman sidang isbat pemerintah (Setkab/Kemenag); model prediksi musiman satu tahun ditolak karena sempat memberi perkiraan cabai turun 31%, bertentangan dengan pola 8 tahun, sehingga dipakai aturan "naif kecuali model lain ≥10% lebih akurat"; hasil analisis identik saat script dijalankan ulang dari root repo; hasil uji dataviz ditulis apa adanya (skill menaikkan kontras, tetapi jarak warna palet bawaan Plotly lebih besar). Oleh Shaula (9 Des 2026): membuka halaman *Mengapa?* → *Musiman & Idul Fitri* dan melihat daging ayam naik menjelang Idul Fitri di 8 dari 8 tahun, sama dengan hasil di laporan analisis.

### Entri 7: Cek kondisi repo, dashboard live, dan penutupan Issue #7

- **Tanggal:** 2026-12-03
- **Nama:** Shaula
- **Perintah:** Melanjutkan proyek dari dokumen serah-terima: cek commit, Issue #2–#8, Contributors, dan status dashboard; lalu cantumkan link dashboard di README, tutup Issue #7, dan isi biaya langganan di `HARNESS.md`.
- **Hasil:** Tidak ada commit atau komentar baru dari anggota lain sejak 27 Nov 2026. Dashboard https://belanja-hemat-semarang.streamlit.app (app di akun Streamlit Galih) berjalan normal setelah dibangunkan dari mode tidur. Link dicantumkan di `README.md` (`1765fc5`); Issue #7 ditutup dengan komentar; biaya di `HARNESS.md` diisi "Paket Claude Pro" sesuai keterangan Shaula.
- **Yang dicek:** Oleh AI: kelima tab dashboard dibuka di browser, tidak ada pesan error, grafik tampil, data sampai 27 Nov 2026; status Issue #7 "closed (completed)" dicek lewat GitHub; commit memakai akun shaulaputri-tech tanpa baris co-author. Oleh Shaula (9 Des 2026): membuka Issue #7 di GitHub; statusnya tertutup (*closed as completed*) dengan komentar penutup dan commit `a08676e` tercatat.

### Entri 8: Dashboard v2 — analisis lanjutan, enam halaman, dan perapian tampilan (branch `dashboard-v2`)

- **Tanggal:** 2026-12-04
- **Nama:** Shaula
- **Perintah:** Mengaudit dan meningkatkan dashboard agar keempat jenis analitik (deskriptif, diagnostik, prediktif, preskriptif) lebih dalam, menambah peta 16 kecamatan, lalu merapikan tampilan supaya tidak padat — tanpa mengubah data, hasil lama, atau keputusan kelompok. Dikerjakan di branch `dashboard-v2`, belum digabung ke `main`.
- **Hasil:** `scripts/analisis_lanjutan.py` + 9 CSV agregat baru di `hasil_analisis/` (statistik per komoditas, kuantil per tahun, CV per tahun, anomali mingguan, pembanding Idul Fitri + uji tanda, uji prediksi 4/8/12 minggu, ambang posisi harga, uji ketepatan pola musiman); dashboard enam halaman (`dashboard/halaman/`, `dashboard/komponen/`); peta 16 kecamatan dari GeoJSON Geoportal Kota Semarang; saran waktu beli yang memperhitungkan daya simpan; perencana anggaran + simulasi berlabel.
- **Yang dicek:** Oleh AI: 9 CSV lama dan `laporan_analisis.md` dijalankan ulang dari data mentah dan identik (SHA-256); uji 4 minggu di script baru sama persis dengan hasil lama (84 baris); script baru dijalankan 2× dengan hasil identik; peta dicocokkan dengan WFS Geoportal (16/16 sama); 298 uji otomatis semua halaman × filter lolos; tampilan diperiksa di browser (desktop dan ponsel 375 px); data mentah tidak ikut di-commit. Catatan: untuk Cabai Merah Besar horizon 8 minggu, aturan kelompok memilih model musiman yang memperkirakan turun 46,7% (berlawanan pola 8 tahun) — ditampilkan dengan peringatan, aturan tidak diubah. Oleh Shaula (9 Des 2026): membuka dashboard di belanja-hemat-semarang.streamlit.app; peta 16 kecamatan tampil dan Kecamatan Candisari tersorot saat dipilih; di *Rencana Belanja* mengisi anggaran Rp115.000 untuk 2 orang → perkiraan biaya Rp162.775, kekurangan Rp47.775 (142% anggaran); di *Mengapa?* melihat daging ayam naik menjelang Idul Fitri 8 dari 8 tahun.

### Entri 9: Pemeriksaan pekerjaan Galih & Kaila dan perapian README

- **Tanggal:** 2026-12-12
- **Nama:** Shaula
- **Perintah:** Meminta AI memeriksa commit baru Galih dan Kaila (9–12 Des 2026), lalu merapikan sisa dokumen milik Shaula: judul README, catatan Release, status Progres, dan catatan uji skill `chrome-browser` di `SKILL-TERPASANG.md`.
- **Hasil:** Judul README menjadi "Belanja Hemat Bergizi Semarang"; catatan Papan Status diperbarui karena Release `tugas-1` sudah terbit; status Progres TK1 diperbarui; baris `chrome-browser` ditulis apa adanya (tidak diuji dengan vs tanpa). Dua branch Kaila yang sudah digabung ke `main` dihapus.
- **Yang dicek:** Oleh AI: bagian LOG-AI Shaula tidak diubah anggota lain; Galih dan Kaila hanya mengubah bagian masing-masing; tidak ada data mentah di commit baru; tautan Papan Status ke tag `tugas-1` dapat dibuka. Oleh Shaula: memastikan nama lengkap "Shaula Putri Purnama" di README dan `anggota.md` benar.

### Entri 10: Cara menjalankan, Release v1.0.0, dan keterangan berkas

- **Tanggal:** 2026-12-19
- **Nama:** Shaula
- **Perintah:** Mencocokkan repo dengan daftar pengumpulan dari kelas (invite collaborator, projek bisa dijalankan, Release), lalu memperbarui keterangan di `00-admin/`, `data/sampel/README.md`, `01-riset/sumber-data.md`, dan komentar `scripts/analisis_harga_pangan.py`.
- **Hasil:** README memuat bagian "Cara menjalankan"; tag `tugas-1` dipindah ke commit terbaru tanpa mengubah Release buatan Galih; Release `v1.0.0` diterbitkan; undangan `stdsquare` dikirim ulang (`fadhilhusein` sudah menjadi collaborator); `00-admin/bukti/README.md` berisi daftar 10 berkas bukti beserta keterangannya; keterangan di berkas lain diperbarui.
- **Yang dicek:** Oleh AI: repo di-clone ulang ke folder baru, dependensi dipasang dari `dashboard/requirements.txt`, dan keenam halaman dashboard berjalan tanpa error; delapan tautan Papan Status ke tag `tugas-1` dapat dibuka; keterangan berkas bukti dicocokkan dengan isi gambar. Catatan pemakaian AI di LOG-AI, HARNESS, SKILL-TERPASANG, dan file lain tidak diubah. Oleh Shaula: memverifikasi akses pengaturan repo lewat kode email.
