"""Draws every SVG in assets/ from tools/skull.webp and tools/heart.webp.
Run: pip install pillow numpy fonttools brotli && python3 tools/make_art.py"""
import base64, io, math, os, random
from html import escape
import numpy as np
from fontTools import subset
from fontTools.ttLib import TTFont
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets")
BG, INK, DIM, GREEN, BLOOD = "#100f0c", "#ddd2ba", "#aea38d", "#86b592", "#b9584a"
b64 = lambda b: base64.b64encode(b).decode()
CELLS = {"skull": (10, 120, 340), "heart": (13, 26, 360)}  # columns, frames, cell size

def font(name, file, text):
    """Only the letters used, embedded so every visitor sees the same type."""
    f = TTFont(os.path.join(HERE, "fonts", file)); o = subset.Options(); o.flavor = "woff2"; o.layout_features = ["kern", "liga"]
    s = subset.Subsetter(o); s.populate(text=text); s.subset(f); f.flavor = "woff2"; b = io.BytesIO(); f.save(b)
    return f'@font-face{{font-family:{name};src:url(data:font/woff2;base64,{b64(b.getvalue())}) format("woff2")}}'

def sprite(name, x, y, size, dur):
    cols, n, c = CELLS[name]; rows = n//cols
    data = b64(open(os.path.join(HERE, name+".webp"), "rb").read())
    css = (f'.{name}x{{animation:{name}x {dur/rows:.4f}s steps({cols}) infinite}}@keyframes {name}x{{to{{transform:translateX(-{cols*c}px)}}}}'
           f'.{name}y{{animation:{name}y {dur}s steps({rows}) infinite}}@keyframes {name}y{{to{{transform:translateY(-{rows*c}px)}}}}')
    return css, (f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="0 0 {c} {c}"><g class="{name}y"><g class="{name}x">'
                 f'<image width="{cols*c}" height="{rows*c}" href="data:image/webp;base64,{data}"/></g></g></svg>')

def grain():
    r = np.random.default_rng(4); n = 180
    v = r.normal(0, 1, (n, n)); v = (v+np.roll(v, 1, 0)+np.roll(v, 1, 1))/1.73
    a = np.dstack([np.where(v[..., None] > 0, 235, 0).repeat(3, 2), np.clip(np.abs(v)*34, 0, 120)]).astype("u1")
    b = io.BytesIO(); Image.fromarray(a, "RGBA").save(b, "WEBP", quality=45, method=6); return b64(b.getvalue())
GRAIN = grain()

def scratches(w, h, seed):
    r = random.Random(seed); o = ""
    for _ in range(5): x = r.uniform(0, w); o += f'<path d="M{x:.0f} 0q{r.uniform(-5,5):.1f} {h/2} {r.uniform(-3,3):.1f} {h}" stroke="#efe4cb" stroke-width="{r.uniform(.5,1.1):.1f}" opacity="{r.uniform(.05,.16):.2f}" fill="none"/>'
    for _ in range(int(w*h/30000)): o += f'<circle cx="{r.uniform(0,w):.0f}" cy="{r.uniform(0,h):.0f}" r="{r.uniform(.5,1.7):.1f}" fill="#efe4cb" opacity="{r.uniform(.1,.4):.2f}"/>'
    return o

def code(w, h, seed, x0, x1, step=30, op=.6):
    """A little code rain, kept behind everything."""
    r = random.Random(seed); o = ""
    for x in range(x0, x1, step):
        n = r.randint(6, 13); d = r.uniform(14, 26)
        t = "".join(f'<tspan x="{x}" y="{-i*21}" opacity="{1-i/n:.2f}">{escape(r.choice("01ATGC{}<>/;=+"))}</tspan>' for i in range(n))
        o += f'<text style="animation:fall {d:.1f}s linear -{r.uniform(0,d):.1f}s infinite">{t}</text>'
    return f'@keyframes fall{{to{{transform:translateY({h+300}px)}}}}', f'<g class="m" font-size="15" fill="{GREEN}" opacity="{op}">{o}</g>'

def film(w, h, css, body, label, texts, seed=1, soft=.5):
    fonts = font("F", "fell.ttf", texts[0])+font("M", "mono.ttf", texts[1])
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}"><style>{fonts}.f{{font-family:F,Georgia,serif}}.m{{font-family:M,ui-monospace,Menlo,Consolas,monospace}}text{{white-space:pre}}{css}'
      f'.gr{{animation:gr .9s steps(1) infinite}}@keyframes gr{{0%{{transform:translate(0,0)}}17%{{transform:translate(-70px,-40px)}}34%{{transform:translate(-20px,-110px)}}50%{{transform:translate(-120px,-60px)}}67%{{transform:translate(-50px,-150px)}}84%{{transform:translate(-150px,-20px)}}}}'
      f'.wv{{animation:wv 5s steps(1) infinite}}@keyframes wv{{0%,100%{{transform:none}}22%{{transform:translate(.7px,-.5px)}}41%{{transform:translate(-.6px,.6px)}}63%{{transform:translate(.4px,.8px)}}80%{{transform:translate(-.8px,-.3px)}}}}'
      f'.sc{{animation:sc 3.7s steps(1) infinite}}@keyframes sc{{0%{{opacity:.9}}28%{{opacity:.25;transform:translateX(37px)}}52%{{opacity:.7;transform:translateX(-64px)}}78%{{opacity:.1}}}}'
      '@media(prefers-reduced-motion:reduce){*{animation:none!important}}</style>'
      f'<defs><filter id="b" x="-5%" y="-20%" width="110%" height="140%"><feGaussianBlur in="SourceGraphic" stdDeviation="5" result="g"/><feGaussianBlur in="SourceGraphic" stdDeviation="{soft}" result="s"/><feComponentTransfer in="g" result="g"><feFuncA type="linear" slope=".55"/></feComponentTransfer><feMerge><feMergeNode in="g"/><feMergeNode in="s"/></feMerge></filter>'
      f'<pattern id="n" width="180" height="180" patternUnits="userSpaceOnUse"><image width="180" height="180" href="data:image/webp;base64,{GRAIN}"/></pattern>'
      '<radialGradient id="v" cx=".5" cy=".5" r=".72"><stop offset=".5" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".5"/></radialGradient>'
      '<radialGradient id="w"><stop stop-color="#6b5a3c" stop-opacity=".42"/><stop offset="1" stop-color="#6b5a3c" stop-opacity="0"/></radialGradient>'
      '<radialGradient id="r"><stop stop-color="#7a2a1f" stop-opacity=".42"/><stop offset="1" stop-color="#7a2a1f" stop-opacity="0"/></radialGradient>'
      f'<clipPath id="c"><rect width="{w}" height="{h}" rx="10"/></clipPath></defs>'
      f'<g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="{BG}"/><g class="wv">{body}</g><g class="sc">{scratches(w, h, seed)}</g>'
      f'<rect width="{w+200}" height="{h+200}" class="gr" fill="url(#n)" opacity=".36"/><rect width="{w}" height="{h}" fill="url(#v)"/></g></svg>')

def save(n, s):
    open(os.path.join(OUT, n), "w").write(s); print(n, len(s)//1024, "KB")

def hero():
    w, h = 1200, 470; cx, cy = 925, 235
    c1, sk = sprite("skull", cx-203, cy-203, 406, 10)
    c2, rain = code(w, h, 5, 640, 1200)
    ticks = "".join(f'<path d="M{cx+math.cos(a)*(212 if i%6 else 206):.1f} {cy+math.sin(a)*(212 if i%6 else 206):.1f}L{cx+math.cos(a)*218:.1f} {cy+math.sin(a)*218:.1f}"/>' for i in range(72) for a in [i*math.pi/36])
    css = c1+c2+f'.ring{{transform-origin:{cx}px {cy}px;animation:ring 90s linear infinite}}@keyframes ring{{to{{transform:rotate(360deg)}}}}.k{{animation:k 1.2s steps(1) infinite}}@keyframes k{{50%{{opacity:0}}}}'
    body = (f'{rain}<ellipse cx="{cx}" cy="{cy}" rx="330" ry="260" fill="{BG}" opacity=".55"/><ellipse cx="{cx}" cy="{cy}" rx="300" ry="235" fill="url(#w)"/>'
      f'<g class="ring" stroke="{INK}" stroke-width="1.2" opacity=".3" fill="none">{ticks}</g>{sk}'
      f'<g filter="url(#b)"><text class="f" x="62" y="238" font-size="132" fill="{INK}" letter-spacing="-2">Abdulaziz</text>'
      f'<text class="m" x="68" y="296" font-size="29" fill="{INK}">medical student <tspan fill="{BLOOD}">+</tspan> vibe coder</text>'
      f'<text class="m" x="68" y="340" font-size="23.5" fill="{GREEN}">I study the human body. I ship the software.<tspan class="k">_</tspan></text></g>')
    save("hero.svg", film(w, h, css, body, "Abdulaziz. Medical student and vibe coder. A human skull turning slowly, like old film.", ("Abdulaziz", "medical student + vibe coder I study the human body. I ship the software._01ATGC{}<>/;="), 1))

def whoami():
    w, h = 1200, 500
    c1, ht = sprite("heart", 14, 48, 404, 1.1)
    info = [("age", "20"), ("born", "10 August 2006"), ("studies", "medicine"), ("builds", "bots, iOS apps, widgets, websites"), ("writes", "Python, Swift, JavaScript, SQLite"), ("with", "Claude Code"), ("plays", "PlayStation 3, still on"), ("hears", "Deftones, Slowdive, A$AP Rocky")]
    t = ""
    for i, (k, v) in enumerate(info):
        y = 82+i*50; t += f'<text class="f" x="444" y="{y}" font-size="34" fill="{GREEN}">{k}</text><text class="m" x="570" y="{y}" font-size="28" fill="{INK}">{escape(v)}</text>'
    body = f'<ellipse cx="216" cy="250" rx="290" ry="250" fill="url(#r)"/>{ht}<g filter="url(#b)">{t}</g>'
    save("whoami.svg", film(w, h, c1, body, "A real human heart beating. "+"; ".join(f"{k}: {v}" for k, v in info), ("".join(k for k, _ in info), "".join(v for _, v in info)), 2))

def row(title, text, tag, y, colour):
    return (f'<text class="f" x="62" y="{y}" font-size="46" fill="{INK}">{title}</text><text class="m" x="1138" y="{y-4}" font-size="26" text-anchor="end" fill="{colour}">{tag}</text>'
            f'<text class="m" x="64" y="{y+42}" font-size="28" fill="{DIM}">{text}</text>')
MONO = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.,'+ "
def projects():
    save("ps3.svg", film(1200, 150, "", f'<g filter="url(#b)">{row("My PS3", "My site, rebuilt as a PlayStation 3 menu. Collect the trophies.", "open", 70, GREEN)}</g>', "My PS3: my site, rebuilt as a PlayStation 3 menu. Collect the trophies. Open.", ("My PS3", MONO), 3))
    items = [("Mustakhrej", "My college's class schedule on Telegram, Discord and iPhone."), ("Scraper", "Pulls our study files out of Moodle, for me and my friends."), ("Dashboard", "My bots and everything else I have running, on one screen.")]
    body = "".join(row(t, escape(d, quote=False), "private", 70+i*116, BLOOD)+(f'<path d="M62 {134+i*116}H1138" stroke="{INK}" opacity=".16"/>' if i < 2 else "") for i, (t, d) in enumerate(items))
    save("private.svg", film(1200, 382, "", f'<g filter="url(#b)">{body}</g>', "Private projects. "+" ".join(f"{t}: {d}" for t, d in items), ("".join(t for t, _ in items), MONO), 4))

def pulse():
    """A heartbeat that turns into a digital signal."""
    w, h, m = 1200, 130, 72; d = f"M0 {m}"
    for i in range(4):
        x = i*160; d += f"H{x+38}q9 -13 18 0h12l6 7l9 -56l11 76l7 -27h12q14 -20 28 0H{x+160}"
    r = random.Random(8); x = 640; up = False
    while x < 1200:
        s = r.choice((18, 18, 36, 54)); up = not up; d += f"V{m-34 if up else m}H{min(x+s, 1200)}"; x += s
    css = '.p{stroke-dasharray:260 1000;animation:p 5s linear infinite}@keyframes p{from{stroke-dashoffset:260}to{stroke-dashoffset:-1000}}'
    grad = f'<linearGradient id="q" x1="0" x2="{w}" y1="0" y2="0" gradientUnits="userSpaceOnUse"><stop offset=".4" stop-color="{BLOOD}"/><stop offset=".62" stop-color="{GREEN}"/></linearGradient>'
    body = f'{grad}<path d="{d}" fill="none" stroke="url(#q)" stroke-width="2" opacity=".28"/><g filter="url(#b)"><path class="p" pathLength="1000" d="{d}" fill="none" stroke="url(#q)" stroke-width="3" stroke-linejoin="round"/></g>'
    save("pulse.svg", film(w, h, css, body, "A heartbeat that turns into a digital signal", ("a", "a"), 6))

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); hero(); whoami(); projects(); pulse()
