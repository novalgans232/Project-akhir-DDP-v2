"""Tampilan bergaya liquid glass dengan latar warna cerah."""

import streamlit as st

_CSS = """
<style>
.stApp{color:#111114;background:#CFE3FF}
[data-testid="stHeader"]{background:transparent}
[data-testid="stMetricValue"]{font-size:1.6rem}
[data-testid="stMainMenuItem-print"],[data-testid="stMainMenuItem-recordScreencast"],[data-testid="stMainMenuDivider"]{display:none!important}
[data-testid="stToolbarActions"],[data-testid="stAppDeployButton"]{display:none!important}
[class*="st-key-kartu_"],[data-testid="stMetric"],[data-testid="stSidebar"],
[data-testid="stAlertContainer"],[data-testid="stExpander"] details,div[role="dialog"]{
 background:rgba(255,255,255,.72)!important;
 -webkit-backdrop-filter:blur(22px) saturate(180%);backdrop-filter:blur(22px) saturate(180%);
 border:1px solid rgba(255,255,255,.85)!important;
 box-shadow:inset 0 1px 1px #fff,inset 0 -1px 1px rgba(255,255,255,.5),0 10px 30px rgba(76,60,160,.14)}
[class*="st-key-kartu_"],[data-testid="stMetric"]{border-radius:26px!important;padding:1.1rem!important}
[data-testid="stAlertContainer"]{border-radius:20px}
.stButton button,.stDownloadButton button,[data-testid="stFormSubmitButton"] button{
 border-radius:999px;border:1px solid rgba(255,255,255,.95);background:rgba(255,255,255,.55);
 box-shadow:inset 0 1px 1px #fff,0 4px 14px rgba(76,60,160,.14);transition:transform .15s}
button[kind="primary"],button[kind="primaryFormSubmit"]{
 background:#6d4aff!important;color:#fff!important}
button:not(:disabled):active{transform:scale(.97)}
[data-baseweb="input"],[data-baseweb="base-input"],[data-baseweb="select"]>div{
 background:rgba(255,255,255,.6)!important;border-radius:14px}
@media (prefers-reduced-motion:reduce){button{transition:none!important}}
</style>
"""

_CSS_GELAP = """
<style>
html[data-tema="gelap"] .stApp{color:#f3f1ff;background:#17153A}
html[data-tema="gelap"] [class*="st-key-kartu_"],
html[data-tema="gelap"] [data-testid="stMetric"],
html[data-tema="gelap"] [data-testid="stSidebar"],
html[data-tema="gelap"] [data-testid="stAlertContainer"],
html[data-tema="gelap"] [data-testid="stExpander"] details,
html[data-tema="gelap"] div[role="dialog"]{
 background:rgba(48,43,99,.8)!important;
 border-color:rgba(255,255,255,.18)!important;
 box-shadow:inset 0 1px 1px rgba(255,255,255,.22),0 10px 30px rgba(0,0,0,.35)}
html[data-tema="gelap"] .stButton button,
html[data-tema="gelap"] .stDownloadButton button,
html[data-tema="gelap"] .stLinkButton a,
html[data-tema="gelap"] [data-testid="stFormSubmitButton"] button{
 background:rgba(255,255,255,.1);border-color:rgba(255,255,255,.25);
 box-shadow:inset 0 1px 1px rgba(255,255,255,.2)}
html[data-tema="gelap"] [data-baseweb="input"],
html[data-tema="gelap"] [data-baseweb="base-input"],
html[data-tema="gelap"] [data-baseweb="select"]>div{
 background:rgba(10,8,30,.55)!important}
</style>
"""



# Membaca tema aktif Streamlit di browser, sehingga latar langsung ikut berganti
_SKRIP = """
<script>
if (!window.pantauTema) {
  const cek = () => {
    const rgb = getComputedStyle(document.body).backgroundColor.match(/\\d+/g);
    if (!rgb) return;
    const gelap = (+rgb[0] + +rgb[1] + +rgb[2]) / 3 < 128;
    document.documentElement.dataset.tema = gelap ? "gelap" : "terang";
  };
  window.pantauTema = setInterval(cek, 200);
  cek();
}
</script>
"""


# Logo GitHub di pojok kanan atas, di samping menu titik tiga
_GITHUB = """
<style>
a.repo-github{position:fixed;top:.85rem;right:3.6rem;z-index:999991;display:flex;
 padding:.35rem;border-radius:50%;color:inherit!important}
a.repo-github:hover{background:rgba(127,127,127,.2)}
</style>
<a class="repo-github" href="https://github.com/novalgans232/Project-akhir-DDP-v2"
 target="_blank" rel="noopener" title="Lihat repo GitHub" aria-label="Lihat repo GitHub">
<svg width="22" height="22" viewBox="0 0 16 16" fill="currentColor"><path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82a7.6 7.6 0 0 1 4 0c1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.01 8.01 0 0 0 16 8c0-4.42-3.58-8-8-8z"/></svg></a>
"""


def pasang_gaya() -> None:
    """Menyisipkan CSS tema liquid glass."""
    st.html(_CSS + _CSS_GELAP + _GITHUB + _SKRIP, unsafe_allow_javascript=True)
