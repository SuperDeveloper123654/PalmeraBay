"""
Palmera Bay - download website (Streamlit).

    pip install -r requirements.txt
    streamlit run web.py

The game screenshots in this folder (*.png / *.jpg) fade into one another behind the page.
Drop more screenshots in the folder and they join the slideshow automatically.
The download button is a placeholder for now (it only shows a "coming soon" message).
"""
import base64
import io
import os
from pathlib import Path

import streamlit as st
from PIL import Image

HERE = Path(__file__).parent
PRICE = "20 SAR"
SLIDE_SECONDS = 6          # how long each screenshot stays on screen

# The installer the Download button serves. First match wins, so you can drop a
# "Palmera Bay Setup.exe" next to this file and it will be used instead.
INSTALLER_CANDIDATES = [
    HERE / "Palmera Bay Setup.exe",
    HERE / "Palmera Bay Setup 1.0.0.exe",
    Path(r"C:\ATG6\desktop\release\Palmera Bay Setup 1.0.0.exe"),
]
DOWNLOAD_NAME = "Palmera Bay Setup.exe"   # the file name the player's browser saves


def get_download_url():
    """Public installer link (e.g. a GitHub Release asset). Used when deployed.
    Set it on Streamlit Community Cloud under the app's Secrets:  download_url = "https://..."
    or locally via the PB_DOWNLOAD_URL environment variable."""
    try:
        v = st.secrets.get("download_url", "")
        if v:
            return str(v)
    except Exception:
        pass
    return os.environ.get("PB_DOWNLOAD_URL", "")


def find_installer():
    for p in INSTALLER_CANDIDATES:
        if p.is_file():
            return p
    return None


@st.cache_data(show_spinner=False)
def read_installer(path_str, _mtime):
    return Path(path_str).read_bytes()

st.set_page_config(page_title="Palmera Bay - Download", page_icon="🌴", layout="wide",
                   initial_sidebar_state="collapsed")


@st.cache_data(show_spinner=False)
def load_backgrounds():
    """Every screenshot in the folder, shrunk to 1920 px wide JPEG, as data URIs (sorted by name)."""
    out = []
    for p in sorted(list(HERE.glob("*.png")) + list(HERE.glob("*.jpg")) + list(HERE.glob("*.jpeg"))):
        try:
            im = Image.open(p).convert("RGB")
            im.thumbnail((1920, 1920))
            buf = io.BytesIO()
            im.save(buf, "JPEG", quality=82, optimize=True)
            out.append("data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode())
        except Exception:
            pass
    return out


def background_css(images):
    """One fixed full-screen layer per screenshot, cross-fading in turn (pure CSS)."""
    if not images:
        return ".pb-bg{background:radial-gradient(ellipse at 20% 0%,#2a1838 0%,#0b1020 60%)}", ""
    n, total = len(images), len(images) * SLIDE_SECONDS
    show = 100 / n                         # % of the cycle each slide is fully visible
    fade = min(show / 3, 8)                # % spent fading in / out
    css = [f"@keyframes pbFade{{0%{{opacity:0}}{fade:.2f}%{{opacity:1}}{show:.2f}%{{opacity:1}}"
           f"{min(100, show + fade):.2f}%{{opacity:0}}100%{{opacity:0}}}}"]
    # the shared rule goes first: its 'animation' shorthand would otherwise reset each slide's delay
    css.append(f".pb-slide{{animation:pbFade {total}s linear infinite;{'opacity:1;animation:none' if n == 1 else 'opacity:0'}}}")
    layers = []
    for i, uri in enumerate(images):
        css.append(f".pb-s{i}{{background-image:url('{uri}');animation-delay:{i * SLIDE_SECONDS - fade / 100 * total:.2f}s}}")
        layers.append(f'<div class="pb-slide pb-s{i}"></div>')
    return "\n".join(css), "".join(layers)


bg_css, bg_layers = background_css(load_backgrounds())

st.markdown(f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Inter:wght@400;600;800&family=Yellowtail&display=swap');
/* hide Streamlit's own chrome */
header[data-testid="stHeader"], footer, #MainMenu, [data-testid="stToolbar"], [data-testid="stDecoration"]{{display:none !important}}
html,body{{background:#0b1020}}
.stApp,[data-testid="stAppViewContainer"],[data-testid="stMain"]{{background:transparent !important;color:#eef3f8}}
[data-testid="stMain"]{{position:relative;z-index:3}}
.block-container{{padding:0 1.2rem 2rem !important;max-width:1100px}}
.stApp p,.stApp span,.stApp div,.stApp li{{font-family:Inter,system-ui,'Segoe UI',Arial,sans-serif}}

/* background slideshow + darkening so the text stays readable */
.pb-bg{{position:fixed;inset:0;z-index:-2;overflow:hidden;pointer-events:none}}
.pb-slide{{position:absolute;inset:-2%;background-size:cover;background-position:center;transform:scale(1.04)}}
.pb-shade{{position:fixed;inset:0;z-index:-1;pointer-events:none;
  background:linear-gradient(180deg,rgba(11,16,32,.5) 0%,rgba(11,16,32,.25) 35%,rgba(11,16,32,.7) 80%,rgba(11,16,32,.9) 100%),
             radial-gradient(ellipse at 50% 40%,rgba(11,16,32,0) 0%,rgba(11,16,32,.55) 75%)}}
{bg_css}

/* hero */
.pb-hero{{text-align:center;padding:12vh 0 1.2rem}}
.pb-logo{{line-height:.85}}
.pb-logo .a{{font:clamp(72px,11vw,150px) 'Bebas Neue',Impact,'Arial Narrow',sans-serif;letter-spacing:6px;display:block;
  background:linear-gradient(180deg,#ffd29a,#ff8a5c 55%,#ff5d73);-webkit-background-clip:text;background-clip:text;color:transparent;
  filter:drop-shadow(0 6px 22px rgba(0,0,0,.55))}}
.pb-logo .b{{font:italic clamp(44px,6vw,84px) Yellowtail,'Brush Script MT',cursive;color:#20c9b0;display:block;
  margin:-.55em 0 0 clamp(90px,11vw,170px);text-shadow:0 0 24px rgba(32,201,176,.55)}}
.pb-tag{{font-size:clamp(16px,1.6vw,20px);color:#eef3f8;max-width:640px;margin:1.1rem auto .9rem;text-shadow:0 2px 10px rgba(0,0,0,.8)}}
.pb-chips{{display:flex;gap:.5rem;justify-content:center;flex-wrap:wrap;margin-bottom:1.4rem}}
.pb-chip{{background:rgba(11,16,32,.72);border:1px solid rgba(255,255,255,.14);border-radius:999px;padding:.3rem .85rem;font-size:14px;font-weight:600}}
.pb-chip.age{{background:#ff5d73;border-color:#ff5d73;color:#fff}}
.pb-chip.price{{color:#7bd389}}

/* the download button */
.st-key-download,.st-key-download [data-testid="stButton"]{{width:100% !important;display:flex;justify-content:center}}
.st-key-download button{{background:linear-gradient(90deg,#ff5d73,#ff8a5c) !important;border:0 !important;color:#fff !important;
  font:30px 'Bebas Neue',Impact,sans-serif !important;letter-spacing:2px;padding:.55rem 2.6rem !important;border-radius:14px !important;
  box-shadow:0 10px 34px rgba(255,93,115,.45);transition:transform .15s,filter .15s;width:auto !important;min-width:min(420px,90vw)}}
.st-key-download button p{{font:30px 'Bebas Neue',Impact,sans-serif !important;letter-spacing:2px}}
.st-key-download button:hover{{transform:translateY(-2px);filter:brightness(1.08)}}
/* link-style download button (used when a hosted URL is configured) */
.pb-dlwrap{{display:flex;justify-content:center;margin:.2rem 0}}
.pb-dl{{display:inline-block;text-decoration:none;background:linear-gradient(90deg,#ff5d73,#ff8a5c);color:#fff !important;
  font:30px 'Bebas Neue',Impact,sans-serif;letter-spacing:2px;padding:.6rem 2.6rem;border-radius:14px;
  box-shadow:0 10px 34px rgba(255,93,115,.45);transition:transform .15s,filter .15s;min-width:min(420px,90vw);text-align:center}}
.pb-dl:hover{{transform:translateY(-2px);filter:brightness(1.08)}}
.pb-under{{text-align:center;color:#9fb3c8;font-size:13px;margin-top:.5rem;text-shadow:0 1px 6px rgba(0,0,0,.8)}}

/* info sections */
.pb-sec{{margin-top:12vh}}
.pb-h{{font:34px 'Bebas Neue',Impact,sans-serif;letter-spacing:2px;color:#ffb347;text-align:center;margin-bottom:.8rem}}
.pb-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:.9rem}}
.pb-card{{background:rgba(11,16,32,.78);border:1px solid rgba(255,255,255,.08);border-radius:14px;padding:1rem 1.1rem;
  box-shadow:0 12px 40px rgba(0,0,0,.4)}}
.pb-card b{{display:block;font-size:16px;margin-bottom:.25rem}}
.pb-card span{{color:#9fb3c8;font-size:14px}}
.pb-num{{font:34px 'Bebas Neue',Impact,sans-serif;color:#20c9b0;line-height:1}}
.pb-foot{{color:#6f8299;font-size:12px;text-align:center;margin-top:3rem}}
</style>
<div class="pb-bg">{bg_layers}</div><div class="pb-shade"></div>""", unsafe_allow_html=True)

# ---- hero: logo, tagline, chips, download
st.markdown(f"""<div class="pb-hero">
  <div class="pb-logo"><span class="a">PALMERA</span><span class="b">Bay</span></div>
  <div class="pb-tag">Rob the bank. Dig for treasure on the beach. Steal a fighter jet from the air base.
  Three islands, 40+ missions — one open world.</div>
  <div class="pb-chips"><span class="pb-chip">🪟 Windows 10 / 11</span><span class="pb-chip age">13+</span>
  <span class="pb-chip price">{PRICE}</span><span class="pb-chip">🌴 Open world</span></div>
</div>""", unsafe_allow_html=True)

_dl_url = get_download_url()
_installer = find_installer()
if _dl_url:
    # Deployed mode: link straight to the hosted installer (e.g. GitHub Release).
    st.markdown(f'<div class="pb-dlwrap"><a class="pb-dl" href="{_dl_url}">⬇&nbsp; Download for Windows</a></div>',
                unsafe_allow_html=True)
    st.markdown('<div class="pb-under">Windows 10 / 11 installer &nbsp;·&nbsp; '
                f'You need an activation code to play — buy one from the seller for {PRICE}.</div>',
                unsafe_allow_html=True)
elif _installer:
    # Local / LAN mode: serve the file straight off disk.
    _size_mb = _installer.stat().st_size / (1024 * 1024)
    st.download_button(
        "⬇  Download for Windows",
        data=read_installer(str(_installer), _installer.stat().st_mtime),
        file_name=DOWNLOAD_NAME,
        mime="application/octet-stream",
        key="download",
    )
    st.markdown(f'<div class="pb-under">Windows installer · {_size_mb:.0f}&nbsp;MB &nbsp;·&nbsp; '
                f'You need an activation code to play — buy one from the seller for {PRICE}.</div>',
                unsafe_allow_html=True)
else:
    if st.button("⬇  Download for Windows", key="download"):
        st.toast("Installer not found — set download_url in Secrets, or build the exe.", icon="⚠️")
    st.markdown('<div class="pb-under">You need an activation code to play — buy one from the seller for '
                f'{PRICE}.</div>', unsafe_allow_html=True)

# ---- what's in the game
st.markdown("""<div class="pb-sec"><div class="pb-h">What's in Palmera Bay</div><div class="pb-grid">
  <div class="pb-card"><b>🏝️ Three islands</b><span>Palmera Bay, San Marino and Solveria, linked by long sea bridges and a maglev train.</span></div>
  <div class="pb-card"><b>🎯 40+ missions</b><span>Heists, chases, prison breaks, assassinations and a full story across six chapters.</span></div>
  <div class="pb-card"><b>✈️ Fly anything</b><span>Business jets, helicopters, airliners, fighter jets, a stealth bomber and a giant military lifter.</span></div>
  <div class="pb-card"><b>🏦 Rob the banks</b><span>Take down the guard, grab the keycard and crack the vault for up to $200,000.</span></div>
  <div class="pb-card"><b>🚗 Cars, boats & warships</b><span>Buy, steal and race — supercars, yachts, frigates and the army motor pool.</span></div>
  <div class="pb-card"><b>🌦️ Living world</b><span>Day and night, rain, dust storms and hurricanes, random events every few minutes.</span></div>
</div></div>""", unsafe_allow_html=True)

# ---- how to get it
st.markdown(f"""<div class="pb-sec"><div class="pb-h">How to get it</div><div class="pb-grid">
  <div class="pb-card"><div class="pb-num">1</div><b>Buy a code</b><span>Pay {PRICE} and get your 15-character activation code (in an envelope or by email).</span></div>
  <div class="pb-card"><div class="pb-num">2</div><b>Download</b><span>Press the download button above and run the installer on your Windows PC.</span></div>
  <div class="pb-card"><div class="pb-num">3</div><b>Create an account</b><span>Open the game, sign up with your email, and enter your code once to activate.</span></div>
  <div class="pb-card"><div class="pb-num">4</div><b>Play</b><span>Welcome to Palmera Bay. Press M for the map — the banks are waiting.</span></div>
</div></div>
<div class="pb-foot">Palmera Bay · Rated 13+ for violence, crime and simulated gambling · All places, people, brands and vehicles are fictional.</div>
""", unsafe_allow_html=True)
