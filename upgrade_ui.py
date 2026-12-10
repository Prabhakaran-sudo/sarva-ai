"""SARVA AI cinematic UI upgrade. Run inside gov-schemes-portal:  python upgrade_ui.py"""
import re
import shutil
import sys
from pathlib import Path

HTML, CSS, IMG = Path("templates/index.html"), Path("static/css/style.css"), Path("static/img")
MARK = "/* SARVA-CINEMATIC */"

if not HTML.exists() or not CSS.exists():
    sys.exit("Wrong folder. Open the gov-schemes-portal folder and run again.")

for f in (HTML, CSS):
    bak = f.with_name(f.name + ".bak")
    if not bak.exists():
        shutil.copy(f, bak)

# ---------- HTML: project name and headline ----------
h = HTML.read_text(encoding="utf-8")
h = re.sub(r"<title>.*?</title>", "<title>SARVA AI | Government Schemes</title>", h)
h = re.sub(r'<div class="brand">.*?</div>', '<div class="brand">SARVA <b>AI</b></div>', h, flags=re.S)
h = re.sub(r"<h1.*?</h1>\s*(<p class=\"words tag\">.*?</p>)?",
           '<h1>SARVA <b>AI</b></h1>\n      <p class="words tag">Find the government schemes you qualify for</p>',
           h, count=1, flags=re.S)
h = re.sub(r"https://fonts\.googleapis\.com/css2\?[^\"]+",
           "https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600;700&family=Manrope:wght@400;600;700&display=swap", h)
h = h.replace("Hello! Ask me about", "Vanakkam! I am SARVA AI. Ask me about")
HTML.write_text(h, encoding="utf-8")

# ---------- thin gold line icons ----------
icons = {
    "agri": '<path d="M32 58V20M32 34c-12 0-16-8-16-14 12 0 16 8 16 14zm0 0c12 0 16-8 16-14-12 0-16 8-16 14zm0 14c-12 0-16-8-16-14 12 0 16 8 16 14zm0 0c12 0 16-8 16-14-12 0-16 8-16 14z"/>',
    "edu": '<path d="M4 24l28-12 28 12-28 12zM16 30v14c8 8 24 8 32 0V30M56 26v18"/>',
    "women": '<circle cx="32" cy="22" r="14"/><path d="M32 36v24M22 50h20"/>',
    "skill": '<rect x="10" y="14" width="44" height="30" rx="3"/><path d="M4 52h56M22 36v-8M32 36V22M42 36v-12"/>',
    "insure": '<path d="M32 6l22 8v16c-3 16-11 23-22 28-11-5-19-12-22-28V14zM22 31l7 7 14-14"/>',
}
IMG.mkdir(parents=True, exist_ok=True)
(IMG / "photos").mkdir(exist_ok=True)
for name, body in icons.items():
    (IMG / f"icon-{name}.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" fill="none" stroke="#f1d291" '
        f'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">{body}</svg>', encoding="utf-8")

# ---------- cinematic theme ----------
theme = """
:root{--bg:#07090f;--panel:#10141f;--gold:#d9b36c;--text:#eef0f5;--muted:#a4abbc;--navy:#eef0f5}
body{background:radial-gradient(ellipse at top,#16213d,var(--bg) 55%) fixed;color:var(--text)}
.top{background:#07090fcc;border-bottom:1px solid #d9b36c33;padding:1rem 6vw}
.brand{font:700 1.7rem 'Cormorant Garamond',serif;letter-spacing:.08em;gap:.35rem}
.brand b,.hero h1 b{color:var(--gold)}
nav a{color:var(--muted)}nav a:hover{color:var(--gold)}
.stage{background:radial-gradient(circle at 75% 35%,#23386b,#0b1022 45%,#04050a)}
.stage::after{content:"";position:absolute;inset:0;pointer-events:none;box-shadow:inset 0 0 180px 60px #000}
.copy,#bot{position:relative;z-index:1}
h1,h2,h3.mod{font-family:'Cormorant Garamond',serif}
.hero h1{font-size:clamp(3.5rem,9vw,7.5rem);line-height:1;letter-spacing:.04em;margin:0}
.hero .tag{font:600 clamp(1.4rem,2.6vw,2.2rem) 'Cormorant Garamond',serif}
.hero p{color:#c9cfde;max-width:34rem}
h2{font-size:2.8rem;color:var(--text);font-weight:600}
section{padding:4rem 6vw}
.btn{background:var(--gold);color:#14100a;box-shadow:none;border-radius:4px;font-weight:700}
.btn:hover{background:#f1d291;box-shadow:0 8px 24px #d9b36c40}
input,select{background:#0b0f19;color:var(--text);border-color:#d9b36c40}
.grid{grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:1.5rem}
.card{background:var(--panel);border:1px solid #ffffff14;border-radius:8px;box-shadow:0 20px 40px #0008}
.card:hover{border-color:var(--gold);box-shadow:0 24px 50px #000c,0 0 30px #d9b36c26}
.card h3{color:var(--text);font-size:1.55rem;line-height:1.25}
.card p{color:var(--muted)}
.card::before{aspect-ratio:16/10}
.badge{background:transparent;border:1px solid #d9b36c55;color:var(--gold)}
.chat,.drawer{background:var(--panel);border:1px solid #d9b36c33;color:var(--text)}
.msg.bot{background:#1a2030}.msg.user{background:#3a2f1a}
.chat form{border-color:#ffffff14}.res{border-color:#d9b36c40}.drawer a{color:#14100a}
footer{background:#04050a;color:var(--muted);border-top:1px solid #d9b36c33}
"""
sectors = {"Agriculture": ("agri", "#1f4d36"), "Education": ("edu", "#2c2f6b"),
           "Women Welfare": ("women", "#5e2147"), "Skills & Employment": ("skill", "#124a52"),
           "Insurance & Social Security": ("insure", "#183a6b")}
for sector, (key, tone) in sectors.items():
    # a photo at static/img/photos/<key>.jpg is used automatically; otherwise the gradient shows
    theme += (f'[data-s="{sector}"]{{--c:{tone}}}\n'
              f'[data-s="{sector}"]::before{{background:url(../img/icon-{key}.svg) center/76px no-repeat,'
              f'linear-gradient(#07090f33,#10141fee),url(../img/photos/{key}.jpg) center/cover,'
              f'linear-gradient(135deg,{tone},#0a0d16)}}\n')

base = CSS.read_text(encoding="utf-8").split(MARK)[0].rstrip()
CSS.write_text(f"{base}\n{MARK}\n{theme}", encoding="utf-8")
print("Done! Run: python app.py  then press Ctrl+F5 in the browser.")