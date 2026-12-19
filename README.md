# Belanja Hemat Bergizi Semarang

Repo Kelompok 2 — Lab Sains Data, Program Studi Bisnis Digital FEB UNDIP.

## Papan Status

| Tugas | Berkas | Penanggung jawab | Status |
|---|---|---|---|
| TK1 | [01-riset/keputusan-dan-pertanyaan.md](https://github.com/shaulaputri-tech/-lds-k02-sains-data--/tree/tugas-1/01-riset/keputusan-dan-pertanyaan.md) | Galih | Selesai |
| TK1 | [01-riset/sumber-data.md](https://github.com/shaulaputri-tech/-lds-k02-sains-data--/tree/tugas-1/01-riset/sumber-data.md) | Shaula & Kaila | Selesai |
| TK1 | [01-riset/riset-kreatif.md](https://github.com/shaulaputri-tech/-lds-k02-sains-data--/tree/tugas-1/01-riset/riset-kreatif.md) | Galih | Selesai |
| TK1 | [data/sampel/](https://github.com/shaulaputri-tech/-lds-k02-sains-data--/tree/tugas-1/data/sampel), [kamus-data.md](https://github.com/shaulaputri-tech/-lds-k02-sains-data--/tree/tugas-1/kamus-data.md) | Kaila | Selesai |
| TK1 | [KENAPA-KAMI.md](https://github.com/shaulaputri-tech/-lds-k02-sains-data--/tree/tugas-1/KENAPA-KAMI.md) | Galih | Selesai |
| TK1 | [HARNESS.md](https://github.com/shaulaputri-tech/-lds-k02-sains-data--/tree/tugas-1/HARNESS.md), [SKILL-TERPASANG.md](https://github.com/shaulaputri-tech/-lds-k02-sains-data--/tree/tugas-1/SKILL-TERPASANG.md) | Semua | Selesai |

Tautan di atas mengarah ke versi Release `tugas-1`.

## Progres

| Pekerjaan | Penanggung jawab | Status | Tautan |
|---|---|---|---|
| Riset, pengambilan dan pembersihan data, analisis harga pangan Kota Semarang 2018–2026 | Kelompok 2 | Selesai | [`01-riset/`](01-riset/) |
| Dashboard Belanja Hemat Bergizi Semarang | Shaula | Selesai, sudah online | [belanja-hemat-semarang.streamlit.app](https://belanja-hemat-semarang.streamlit.app) · [`dashboard/`](dashboard/) |

Catatan pemakaian AI ada di [LOG-AI.md](LOG-AI.md).

## Anggota

| Nama | NIM | GitHub |
|---|---|---|
| Kaila Adnani | 12010223140037 | [@Kailaadnani](https://github.com/Kailaadnani) |
| Galih Chandra Athallah | 12010223140048 | [@galihabdann04-code](https://github.com/galihabdann04-code) |
| Shaula Putri Purnama | 12010223140068 | [@shaulaputri-tech](https://github.com/shaulaputri-tech) |

Peran dan pembagian kerja ada di [00-admin/anggota.md](00-admin/anggota.md).

## Cara menjalankan

Dashboard online (tanpa instalasi): **https://belanja-hemat-semarang.streamlit.app**

Menjalankan di laptop sendiri (Python 3.9–3.14):

```bash
git clone https://github.com/shaulaputri-tech/-lds-k02-sains-data--.git
cd -- -lds-k02-sains-data--
pip install -r dashboard/requirements.txt
streamlit run dashboard/app.py
```

Di Windows (PowerShell), baris kedua diganti `cd .\-lds-k02-sains-data--`. Dashboard terbuka di browser (biasanya http://localhost:8501). Data ringkasan dan hasil analisis sudah ada di repo, jadi tidak perlu mengunduh data mentah.

## Struktur

```
README.md            Papan Status
KENAPA-KAMI.md       alasan sistem ini dibutuhkan dibanding alternatif
LOG-AI.md            catatan pekerjaan AI dan pemeriksaannya
HARNESS.md           harness dan bukti sambungan
SKILL-TERPASANG.md   kandidat skill dan hasil periksa
AGENTS.md            file instruksi untuk AI
kamus-data.md        kamus data sampel
00-admin/            anggota, izin data, bukti
01-riset/            keputusan, pertanyaan, sumber data, riset kreatif
data/sampel/         sampel data yang sudah dibersihkan
scripts/             pengambilan data PIHPS dan analisis
hasil_analisis/      hasil analisis 4 jenis (CSV + laporan)
dashboard/           dashboard Streamlit "Belanja Hemat Bergizi Semarang"
```
