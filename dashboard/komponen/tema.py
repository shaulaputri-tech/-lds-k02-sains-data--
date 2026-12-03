"""Identitas visual dashboard: warna, tipografi, dan komponen tampilan bersama."""
from __future__ import annotations

import pandas as pd
import streamlit as st

# Warna dasar (lihat juga .streamlit/config.toml)
GADING, KERTAS, GARIS = "#FAF7F0", "#F2EDE1", "#E2DCCB"
HUTAN, SAGE, KUNING = "#1F4D3A", "#8FA98A", "#D9B44A"
ARANG, ARANG2, ABU = "#2B2B2B", "#5B5A55", "#A39E90"
# Seri grafik (maks. 3 komoditas) — diuji jarak warna & buta warna, lihat SKILL-TERPASANG.md
SERI = ["#1F4D3A", "#B07D1A", "#5B8FD1"]       # hutan, oker, biru: ΔE buta warna terburuk 21,2; kontras ≥ 3,1:1
NAIK, TURUN = "#B4532A", "#3B6EA5"           # naik = terakota, turun = biru batu (bukan pasangan merah–hijau)
DIVERGING = [[0, TURUN], [0.5, "#F4F1E8"], [1, NAIK]]
SEKUENSIAL = [[0, "#F4F1E8"], [0.5, SAGE], [1, HUTAN]]

# Sistem tampilan
#   Spasi (kelipatan 8 px): --s1 8 · --s2 16 · --s3 24 · --s4 40 · --s5 64
#   Tipografi: judul halaman 2,5rem serif · judul bagian 1,5rem serif · judul grafik 1rem sans 600 ·
#              isi 1rem/1,65 · pendukung .95rem · catatan .82rem · overline .72rem
#   Lebar teks maks. 68 karakter; konten maks. 1120 px.
CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,600&family=IBM+Plex+Sans:wght@400;500;600&display=swap');
:root {{--s1:8px; --s2:16px; --s3:24px; --s4:40px; --s5:64px; --teks:68ch;}}
.stApp, .stMarkdown, p, li, label, input, textarea {{font-family:'IBM Plex Sans', sans-serif;}}
.stMarkdown p, .stMarkdown li {{font-size:1rem; line-height:1.65;}}
[data-testid="stIconMaterial"], span[class*="material-symbols"] {{font-family:'Material Symbols Rounded' !important;}}
h1, h2, h3, h4, .serif {{font-family:'Fraunces', Georgia, serif !important; color:{ARANG}; letter-spacing:-.012em;
                       font-weight:500 !important;}}
.block-container {{padding-top:calc(var(--s5) + var(--s2)); padding-bottom:var(--s5); max-width:1120px;}}
[data-testid="stVerticalBlock"] {{gap:var(--s2);}}
[data-testid="stSidebar"] {{background:{KERTAS}; border-right:1px solid {GARIS};}}
[data-testid="stSidebar"] .stMarkdown p {{font-size:.88rem; line-height:1.55;}}
.overline {{font-size:.72rem; letter-spacing:.14em; text-transform:uppercase; color:{HUTAN}; font-weight:600;}}

/* kepala halaman */
.masthead {{padding:0 0 var(--s3); margin-bottom:var(--s2); border-bottom:1px solid {GARIS};}}
.masthead h1 {{font-size:2.5rem; line-height:1.1; margin:var(--s1) 0 var(--s2); padding:0;}}
.masthead p {{font-size:1.08rem; line-height:1.6; color:{ARANG2}; margin:0; max-width:62ch;}}

/* bagian */
.bagian {{margin:var(--s5) 0 var(--s1);}}
.bagian .no {{display:block; font-size:.72rem; letter-spacing:.14em; color:{SAGE}; font-weight:600; margin-bottom:var(--s1);}}
.bagian h3 {{font-size:1.5rem; line-height:1.25; margin:0; padding:0;}}
.bagian p {{color:{ARANG2}; margin:var(--s1) 0 0; font-size:.95rem; line-height:1.6; max-width:var(--teks);}}
.judul-grafik {{font-weight:600; font-size:1rem; color:{ARANG}; margin:var(--s3) 0 0;}}
.judul-grafik span {{display:block; font-weight:400; font-size:.85rem; color:{ARANG2}; margin-top:2px;}}

/* inti temuan (takeaway) */
.inti {{font-size:1.02rem; line-height:1.6; color:{ARANG}; border-left:2px solid {HUTAN}; padding:2px 0 2px var(--s2);
        margin:var(--s1) 0 0; max-width:var(--teks);}}
.inti b {{font-weight:600;}}
.stMarkdown p.catatan, .catatan {{font-size:.82rem; line-height:1.55; color:{ARANG2}; max-width:80ch; margin:0;}}

/* kartu angka */
.kpi {{border-top:2px solid var(--aksen); padding:var(--s2) var(--s1) 0 0; height:100%;}}
.kpi .lbl {{font-size:.72rem; color:{ARANG2}; font-weight:600; text-transform:uppercase; letter-spacing:.08em;
            min-height:2.4em;}}
.kpi .val {{font-family:'IBM Plex Sans',sans-serif; font-weight:500; font-size:clamp(1.25rem, 2.2vw, 1.85rem);
            color:{ARANG}; line-height:1.15; margin-top:var(--s1); white-space:nowrap; font-variant-numeric:tabular-nums;}}
.kpi .val small {{font-size:.85rem; color:{ARANG2}; font-weight:400;}}
.kpi .sub {{font-size:.82rem; line-height:1.5; color:{ARANG2}; margin-top:var(--s1);}}

/* pemberitahuan */
.tafsir {{border-left:2px solid {HUTAN}; padding:var(--s1) var(--s2); font-size:.95rem; line-height:1.6;
          margin:var(--s1) 0 0; color:{ARANG}; max-width:var(--teks);}}
.tafsir.awas {{border-left-color:{KUNING}; background:#FBF4E0;}}
.tafsir.sim {{border-left-color:{NAIK}; background:#F7ECE6;}}
.label-sim {{display:inline-block; background:{NAIK}; color:#fff; font-size:.68rem; font-weight:600; letter-spacing:.1em;
            padding:1px 8px; margin-right:8px; vertical-align:1px;}}
.lencana {{display:inline-block; font-size:.78rem; color:{ARANG2}; border:1px solid {GARIS}; border-radius:999px;
           padding:2px 10px; margin:0 6px 6px 0; background:#FFFDF8;}}
.lencana b {{color:{HUTAN}; font-weight:600;}}

/* temuan bernomor di Ringkasan */
.temuan {{border-top:1px solid {GARIS}; padding:var(--s2) 0 0;}}
.temuan .n {{font-family:'Fraunces',serif; font-size:1.3rem; color:{KUNING}; line-height:1;}}
.temuan .t {{font-size:.98rem; line-height:1.6; color:{ARANG}; margin-top:var(--s1);}}

/* kartu bukti (di dalam 'Selengkapnya') */
.bukti {{display:grid; grid-template-columns:repeat(3, 1fr); gap:var(--s3); margin:var(--s1) 0;}}
.bukti > div {{font-size:.9rem; line-height:1.6; color:{ARANG};}}
.bukti > div:last-child {{color:{ARANG2};}}
.bukti span {{display:block; font-size:.68rem; letter-spacing:.12em; text-transform:uppercase; color:{HUTAN};
             font-weight:600; margin-bottom:var(--s1); padding-bottom:6px; border-bottom:1px solid {GARIS};}}

/* expander 'Selengkapnya' — ringan, tanpa kotak tebal */
[data-testid="stExpander"] details {{border:none; border-top:1px solid {GARIS}; border-radius:0; background:transparent;}}
[data-testid="stExpander"] summary {{padding:var(--s1) 0; font-size:.88rem;}}
[data-testid="stExpander"] summary p {{font-size:.88rem; color:{HUTAN}; font-weight:500;}}
[data-testid="stExpander"] [data-testid="stExpanderDetails"] {{padding:var(--s1) 0 var(--s2);}}
div[data-testid="stTabs"] button p {{font-weight:500; font-size:.95rem;}}
div[data-testid="stTabs"] [data-baseweb="tab-list"] {{gap:var(--s3); border-bottom:1px solid {GARIS};}}
[data-testid="stDataFrame"] {{margin-top:var(--s1);}}

@media (max-width: 760px) {{ .bukti {{grid-template-columns:1fr; gap:var(--s2);}} }}
@media (max-width: 640px) {{
  .masthead h1 {{font-size:1.85rem;}}
  .bagian {{margin-top:var(--s4);}}
  .bagian h3 {{font-size:1.3rem;}}
  .block-container {{padding-left:var(--s2); padding-right:var(--s2); padding-top:var(--s5);}}
}}
</style>"""


def pasang_css():
    st.markdown(CSS, unsafe_allow_html=True)


def rp(x) -> str:
    return "—" if x is None or pd.isna(x) else "Rp" + f"{int(round(x)):,}".replace(",", ".")


def pct(x, d=1) -> str:
    return "—" if x is None or pd.isna(x) else f"{x:+.{d}f}%".replace(".", ",")


def angka(x, d=1) -> str:
    return "—" if x is None or pd.isna(x) else f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


_BLN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]


def bln(t) -> str:
    """'Nov 2026' dengan singkatan bulan Indonesia."""
    t = pd.Timestamp(t)
    return f"{_BLN[t.month - 1]} {t.year}"


def _fmt_kolom(nama: str, s: pd.Series):
    n = nama.lower()
    if s.dtype == object:
        contoh = s.dropna().astype(str)
        if len(contoh) and contoh.str.fullmatch(r"\d{4}-\d{2}-\d{2}").all():
            return lambda v: "—" if pd.isna(v) else (lambda t: f"{t.day:02d} {_BLN[t.month - 1]} {t.year}")(pd.Timestamp(v))
        return None
    if s.dtype == bool or not pd.api.types.is_numeric_dtype(s):
        return None
    if "(rp)" in n or n.startswith("rp"):
        return lambda v: "—" if pd.isna(v) else f"{v:,.0f}".replace(",", ".")
    if "mape" in n or "galat" in n or "kg/l" in n or n.startswith("p ") or "p-nilai" in n:
        return lambda v: "—" if pd.isna(v) else angka(v, 2)
    if "%" in n:
        if (s.dropna() < 0).any() or any(w in n for w in ("vs ", "perubahan", "pola", "rata-rata perubahan")):
            return lambda v: "—" if pd.isna(v) else f"{v:+.1f}".replace(".", ",")
        return lambda v: "—" if pd.isna(v) else angka(v, 1)
    if pd.api.types.is_integer_dtype(s) or (s.dropna() % 1 == 0).all():
        return lambda v: "—" if pd.isna(v) else f"{v:,.0f}".replace(",", ".")
    return lambda v: "—" if pd.isna(v) else angka(v, 2)


def tabel(df, **kw):
    """st.dataframe dengan format Indonesia (titik ribuan, koma desimal, tanggal 'dd Bln yyyy'), ditebak dari judul
    kolom: '(Rp)' → rupiah, '(%)' → persen 1 desimal (bertanda bila perubahan), MAPE/galat/kg → 2 desimal.
    Pengurutan kolom tetap memakai nilai aslinya."""
    kw.pop("column_config", None)
    kw.setdefault("hide_index", True)
    fmt = {c: f for c in df.columns if (f := _fmt_kolom(str(c), df[c])) is not None}
    return st.dataframe(df.style.format(fmt, na_rep="—"), **kw)


def tafsir(teks, jenis=""):
    """Pemberitahuan berbingkai — dipakai untuk peringatan ('awas') dan simulasi/perkiraan ('sim')."""
    st.markdown(f'<div class="tafsir {jenis}">{teks}</div>', unsafe_allow_html=True)


def inti(teks):
    """Inti temuan: satu-dua kalimat terpenting, diletakkan dekat grafik."""
    st.markdown(f'<div class="inti">{teks}</div>', unsafe_allow_html=True)


def selengkapnya(label="Selengkapnya"):
    """Wadah progressive disclosure untuk penjelasan rinci, bukti, dan metode."""
    return st.expander(label)


def catatan(teks):
    st.markdown(f'<p class="catatan">{teks}</p>', unsafe_allow_html=True)


def judul_grafik(judul, sub=""):
    st.markdown(f'<div class="judul-grafik">{judul}' + (f"<span>{sub}</span>" if sub else "") + "</div>",
                unsafe_allow_html=True)


def lencana(pasangan):
    """Baris lencana kecil: [(label, nilai), ...]."""
    st.markdown("".join(f'<span class="lencana">{a} <b>{b}</b></span>' for a, b in pasangan), unsafe_allow_html=True)


EKSTERNAL_BELUM = ("Belum ada penjelasan eksternal yang diverifikasi di dashboard ini. Dugaan seperti cuaca, panen, "
                   "distribusi, atau kebijakan perlu dicek dengan sumber resmi (mis. BPS, Kementan, Bapanas) sebelum dipakai.")


def bukti(teramati, statistik, eksternal=EKSTERNAL_BELUM, ringkas=None, label="Bukti & penjelasan"):
    """Kartu bukti tiga tingkat: pola teramati · bukti statistik · penjelasan eksternal.
    Bila `ringkas` diisi: inti temuan tampil langsung, kartu lengkap disimpan di bawah 'Bukti & penjelasan'."""
    html = (f'<div class="bukti"><div><span>Pola teramati</span>{teramati}</div>'
            f'<div><span>Bukti statistik</span>{statistik}</div>'
            f'<div><span>Penjelasan eksternal</span>{eksternal}</div></div>')
    if ringkas is None:
        st.markdown(html, unsafe_allow_html=True)
        return
    inti(ringkas)
    with st.expander(label):
        st.markdown(html, unsafe_allow_html=True)


def bagian(no, judul, ket=""):
    st.markdown(f'<div class="bagian"><span class="no">{no}</span><h3>{judul}</h3>'
                + (f"<p>{ket}</p>" if ket else "") + "</div>", unsafe_allow_html=True)


def kolom(n, **kw):
    """st.columns dengan jarak lebar yang konsisten."""
    kw.setdefault("gap", "large")
    return st.columns(n, **kw)


def kepala(overline, judul, dek):
    st.markdown(f'<div class="masthead"><div class="overline">{overline}</div><h1>{judul}</h1><p>{dek}</p></div>',
                unsafe_allow_html=True)


def kartu(label, nilai, sub, warna=HUTAN):
    return (f'<div class="kpi" style="--aksen:{warna}"><div class="lbl">{label}</div>'
            f'<div class="val">{nilai}</div><div class="sub">{sub}</div></div>')


def baris_kartu(cards):
    cols = st.columns(len(cards), gap="medium")
    for c, h in zip(cols, cards):
        c.markdown(h, unsafe_allow_html=True)


def gaya(fig, ytitle="", xtitle="", tinggi=380):
    fig.update_layout(height=tinggi, separators=",.", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(family="IBM Plex Sans, sans-serif", size=12.5, color=ARANG2),
                      margin=dict(l=4, r=16, t=40, b=36), hovermode="x unified",
                      hoverlabel=dict(bgcolor="#FFFFFF", bordercolor=GARIS, font=dict(color=ARANG, size=12.5)),
                      legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, title=dict(text=""),
                                  font=dict(size=12, color=ARANG)),
                      title=dict(text=""))
    fig.update_xaxes(title=dict(text=xtitle, font=dict(size=12)), showgrid=False, linecolor=GARIS, ticks="outside",
                     tickcolor=GARIS)
    # sumbu waktu: format tanggal numerik (nama bulan bawaan Plotly berbahasa Inggris)
    x0 = next((t.x for t in fig.data if getattr(t, "x", None) is not None and len(t.x)), None)
    if x0 is not None and pd.api.types.is_datetime64_any_dtype(pd.Series(list(x0[:3])).infer_objects()):
        hari = 86_400_000
        fig.update_xaxes(type="date", tickformatstops=[dict(dtickrange=[None, hari * 27], value="%d/%m"),
                                                       dict(dtickrange=[hari * 27, hari * 360], value="%m/%Y"),
                                                       dict(dtickrange=[hari * 360, None], value="%Y")])
    fig.update_yaxes(title=dict(text=ytitle, font=dict(size=12)), gridcolor="#ECE6D8", zeroline=False, tickformat=",.0f")
    return fig


# Toolbar Plotly disembunyikan (menutupi legenda di ponsel); zoom dengan seret, klik ganda untuk reset, tooltip tetap aktif.
CFG = {"displaylogo": False, "displayModeBar": False}
