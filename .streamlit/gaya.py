"""Tampilan bergaya liquid glass dengan latar warna cerah."""

import streamlit as st

_CSS = """
<style>
.stApp{color:#111114;background:
 radial-gradient(at 8% 12%,#8fdcff 0,transparent 42%),
 radial-gradient(at 92% 8%,#ffabd6 0,transparent 40%),
 radial-gradient(at 80% 88%,#ffd29a 0,transparent 45%),
 radial-gradient(at 12% 90%,#a5f3cf 0,transparent 42%),
 radial-gradient(at 50% 45%,#d3c4ff 0,transparent 55%),#eef0ff;
 background-attachment:fixed}
[data-testid="stHeader"]{background:transparent}
[data-testid="stMetricValue"]{font-size:1.6rem}
[data-testid="stMainMenuItem-print"],[data-testid="stMainMenuItem-recordScreencast"],[data-testid="stMainMenuDivider"]{display:none!important}
[data-testid="stToolbarActions"],[data-testid="stAppDeployButton"]{display:none!important}
[class*="st-key-kartu_"],[data-testid="stMetric"],[data-testid="stSidebar"],
[data-testid="stAlertContainer"],[data-testid="stExpander"] details,div[role="dialog"]{
 background:linear-gradient(135deg,rgba(255,255,255,.68),rgba(255,255,255,.3))!important;
 -webkit-backdrop-filter:blur(22px) saturate(180%);backdrop-filter:blur(22px) saturate(180%);
 border:1px solid rgba(255,255,255,.85)!important;
 box-shadow:inset 0 1px 1px #fff,inset 0 -1px 1px rgba(255,255,255,.5),0 10px 30px rgba(76,60,160,.14)}
[class*="st-key-kartu_"],[data-testid="stMetric"]{border-radius:26px!important;padding:1.1rem!important}
[data-testid="stAlertContainer"]{border-radius:20px}
.stButton button,.stDownloadButton button,[data-testid="stFormSubmitButton"] button{
 border-radius:999px;border:1px solid rgba(255,255,255,.95);background:rgba(255,255,255,.55);
 box-shadow:inset 0 1px 1px #fff,0 4px 14px rgba(76,60,160,.14);transition:transform .15s}
button[kind="primary"],button[kind="primaryFormSubmit"]{
 background:linear-gradient(120deg,#6d4aff,#d6409f)!important;color:#fff!important}
button:not(:disabled):active{transform:scale(.97)}
[data-baseweb="input"],[data-baseweb="base-input"],[data-baseweb="select"]>div{
 background:rgba(255,255,255,.6)!important;border-radius:14px}
@media (prefers-reduced-motion:reduce){button{transition:none!important}}
</style>
"""

_CSS_GELAP = """
<style>
html[data-tema="gelap"] .stApp{color:#f3f1ff;background:
 radial-gradient(at 8% 12%,#14527a 0,transparent 42%),
 radial-gradient(at 92% 8%,#7a1f5c 0,transparent 40%),
 radial-gradient(at 80% 88%,#6b3a18 0,transparent 45%),
 radial-gradient(at 12% 90%,#125a45 0,transparent 42%),
 radial-gradient(at 50% 45%,#35267a 0,transparent 55%),#0f0d24;
 background-attachment:fixed}
html[data-tema="gelap"] [class*="st-key-kartu_"],
html[data-tema="gelap"] [data-testid="stMetric"],
html[data-tema="gelap"] [data-testid="stSidebar"],
html[data-tema="gelap"] [data-testid="stAlertContainer"],
html[data-tema="gelap"] [data-testid="stExpander"] details,
html[data-tema="gelap"] div[role="dialog"]{
 background:linear-gradient(135deg,rgba(40,34,80,.66),rgba(24,20,52,.42))!important;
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


def pasang_gaya() -> None:
    """Menyisipkan CSS tema liquid glass."""
    st.html(_CSS + _CSS_GELAP + _SKRIP, unsafe_allow_javascript=True)
