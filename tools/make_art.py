"""Draws every SVG in assets/. Run: python3 tools/make_art.py"""
import math, random, os
from multiprocessing import Pool
from html import escape
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
RAMP = ".,:;-~=+*ox#%8&@"
MONO = 'font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,\'DejaVu Sans Mono\',monospace"'
TONES = ["#0b6b2c", "#14c451", "#a8ffc4"]

# ---------- 3D skull ----------
def ell(x, y, z, a, b, c):
    k = math.sqrt((x/a)**2+(y/b)**2+(z/c)**2)
    return (k-1)*min(a, b, c)
def box(x, y, z, a, b, c, r):
    x, y, z = abs(x)-a+r, abs(y)-b+r, abs(z)-c+r
    return math.sqrt(max(x, 0)**2+max(y, 0)**2+max(z, 0)**2)+min(max(x, y, z), 0)-r
def smin(a, b, k):
    h = max(k-abs(a-b), 0)/k
    return min(a, b)-h*h*k/4
def smax(a, b, k): return -smin(-a, -b, k)
def cap(x, y, z, a, b, r):
    d = [q-p for p, q in zip(a, b)]; v = (x-a[0], y-a[1], z-a[2])
    t = max(0, min(1, sum(p*q for p, q in zip(v, d))/sum(q*q for q in d)))
    return math.sqrt(sum((p-t*q)**2 for p, q in zip(v, d)))-r
def socket(x, y, z): return ell(x-.285-.1*(y-.02), y-.02+.18*(x-.28), z-.8, .215, .2, .46)
def nose(x, y, z): return ell(x*(1+max(0, y+.4)*3.2), y+.3, z-.85, .15, .17, .34)
def skull(x, y, z):
    x = abs(x)
    d = ell(x, y-.4, z+.12, .77, .74, .95)
    d = smin(d, ell(x, y+.16, z-.28, .46, .5, .48), .2)
    d = smin(d, ell(x-.27, y-.27, z-.69, .27, .06, .13), .1)
    d = smin(d, cap(x, y, z, (.36, -.24, .66), (.62, -.12, .1), .085), .07)
    d = smin(d, ell(x, y+.6, z-.46, .27, .17, .27), .1)
    d = smax(d, -ell(x-.92, y+.1, z-.3, .26, .36, .38), .1)
    d = smax(d, -ell(x-.44, y+.52, z-.62, .13, .2, .3), .08)
    j = ell(x, y+1.0, z-.46, .27, .15, .26)
    j = smin(j, cap(x, y, z, (.18, -1.03, .5), (.43, -.8, .08), .085), .1)
    j = smin(j, cap(x, y, z, (.43, -.8, .08), (.5, -.3, .0), .075), .08)
    j = smin(j, ell(x, y+.86, z-.47, .245, .1, .25), .05)
    d = min(d, j)
    d = smax(d, -socket(x, y, z), .04)
    return smax(d, -nose(x, y, z), .03)
W, H = 84, 50
def render(ang):
    ca, sa = math.cos(ang), math.sin(ang)
    def f(x, y, z): return skull(x*ca-z*sa, y, x*sa+z*ca)
    grid = []
    for r in range(H):
        row = []
        for c in range(W):
            x, y, z = (c-W/2+.5)*2.3/W, 1.2-(r+.5)*2.42/H, 1.5
            cell = None
            while z > -1.2:
                d = f(x, y, z)
                if d < .006:
                    e = .012
                    n = [f(x+e, y, z)-d, f(x, y+e, z)-d, f(x, y, z+e)-d]
                    m = math.sqrt(sum(v*v for v in n)) or 1
                    n = [v/m for v in n]
                    ao = max(.12, min(1, f(x+n[0]*.2, y+n[1]*.2, z+n[2]*.2)/.2))
                    l = (max(0, -.5*n[0]+.5*n[1]+.7*n[2])*.95+.10+.35*max(0, n[0])*(1-n[2]))*ao
                    ox, oz = x*ca-z*sa, x*sa+z*ca
                    ax = abs(ox)
                    if oz > .4 and ax < .25 and -.96 < y < -.6:
                        if abs(y+.775) < .03: l = None
                        elif abs((ax/.083) % 1-.5) > .33: l = .04
                        else: l = min(.99, l*1.25+.12)
                    if socket(ax, y, oz) < .03 or nose(ax, y, oz) < .025: l = None
                    if math.hypot(ax-.28, (y-.01)*1.1) < .075 and oz < .7: l = 9
                    cell = l
                    break
                z -= max(d*.75, .006)
            row.append(cell)
        grid.append(row)
    return grid

def rows_svg(grid, cw, ch):
    """Characters split by brightness; textLength pins the grid in any font."""
    out = []
    for t in range(4):
        o = []
        for r, row in enumerate(grid):
            s = ""
            for v in row:
                if v is None: s += " "; continue
                tone = 3 if v > 5 else 0 if v < .34 else 1 if v < .74 else 2
                s += (RAMP[min(15, int(min(v, .999)*16))] if v < 5 else "@") if tone == t else " "
            k = len(s)-len(s.lstrip()); s = s.strip()
            if s: o.append(line(s, k*cw, (r+1)*ch, cw))
        if o: out.append(f'<g class="t{t}">'+"".join(o)+"</g>")
    return "".join(out)
def line(s, x, y, cw):
    if len(s) == 1: return f'<text x="{x:.1f}" y="{y:.1f}">{escape(s)}</text>'
    return f'<text x="{x:.1f}" y="{y:.1f}" textLength="{len(s)*cw:.1f}">{escape(s)}</text>'

def frames(gs, dur):
    n = len(gs)
    return "".join(f'<g class="f" style="animation-delay:{(i-n)*dur/n:.3f}s">{g}</g>' for i, g in enumerate(gs))
def framecss(n, dur):
    return (f'.f{{visibility:hidden;animation:f {dur}s steps(1) infinite}}@keyframes f{{0%{{visibility:visible}}{100/n:.4f}%{{visibility:hidden}}}}')
CALM = '@media(prefers-reduced-motion:reduce){*{animation:none!important}.f:first-child{visibility:visible}}'
BASE = 'text{white-space:pre}'+"".join(f'.t{i}{{fill:{c}}}' for i, c in enumerate(TONES))+'.t3{fill:#eafff0}'

def rain(w, h, seed, step=20, op=.5):
    rnd = random.Random(seed); o = []
    glyph = "ｱｲｳｴｵｶｷｸｹｺｻｼｽｾｿﾀﾁﾂﾃﾄﾅﾆﾇﾈﾉ0123456789ATGC"
    for x in range(8, w, step):
        n = rnd.randint(8, 20); dur = rnd.uniform(5, 13)
        t = "".join(f'<text x="{x}" y="{-i*18}" fill="{"#d6ffe2" if i == 0 else "#19d45b"}" opacity="{1 if i == 0 else round(.85*(1-i/n), 2)}">{rnd.choice(glyph)}</text>' for i in range(n))
        o.append(f'<g style="animation:rain {dur:.1f}s linear -{rnd.uniform(0, dur):.1f}s infinite">{t}</g>')
    css = f'@keyframes rain{{from{{transform:translateY(0)}}to{{transform:translateY({h+380}px)}}}}'
    return css, f'<g opacity="{op}" font-size="16" {MONO}>'+"".join(o)+"</g>"

FONT = {"A": "01110 10001 10001 11111 10001 10001 10001", "B": "11110 10001 10001 11110 10001 10001 11110",
 "D": "11110 10001 10001 10001 10001 10001 11110", "U": "10001 10001 10001 10001 10001 10001 01110",
 "L": "10000 10000 10000 10000 10000 10000 11111", "I": "111 010 010 010 010 010 111",
 "Z": "11111 00001 00010 00100 01000 10000 11111"}
def pixels(word, x, y, p):
    d = ""
    for ch in word:
        g = FONT[ch].split()
        for r, row in enumerate(g):
            for c, b in enumerate(row):
                if b == "1": d += f"M{x+c*p:.1f} {y+r*p*1.25:.1f}h{p-1.5:.1f}v{p*1.25-1.5:.1f}h-{p-1.5:.1f}z"
        x += (len(g[0])+1)*p
    return d

def wrap(w, h, css, body, label, bg="#020604"):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}"><style>{BASE}{css}{CALM}</style>'
      f'<defs><pattern id="s" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1.4" fill="#000" opacity=".32"/></pattern>'
      f'<radialGradient id="v"><stop stop-color="#020604" stop-opacity=".97"/><stop offset=".66" stop-color="#020604" stop-opacity=".88"/><stop offset="1" stop-color="#020604" stop-opacity="0"/></radialGradient>'
      f'<radialGradient id="a"><stop stop-color="#12ff62" stop-opacity=".3"/><stop offset="1" stop-color="#12ff62" stop-opacity="0"/></radialGradient>'
      f'<clipPath id="c"><rect width="{w}" height="{h}" rx="14"/></clipPath></defs>'
      f'<g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="{bg}"/>{body}<rect width="{w}" height="{h}" fill="url(#s)"/></g>'
      f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="13" fill="none" stroke="#14c451" stroke-opacity=".4" stroke-width="2"/></svg>')
def save(n, s):
    open(os.path.join(OUT, n), "w").write(s); print(n, len(s)//1024, "KB")

def hero(pool):
    N, dur = 32, 5
    half = pool.map(render, [.62*math.sin(2*math.pi*i/N) for i in range(N)], chunksize=1)
    rc, rb = rain(1200, 600, 7)
    cw, ch = 6.5, 11.2
    name = pixels("ABDULAZIZ", 56, 200, 11.4)
    css = framecss(N, dur)+rc+'.t3{animation:eye 2.5s ease-in-out infinite}@keyframes eye{50%{fill:#12ff62}}.g1{animation:g 4s steps(1) infinite}.g2{animation:g 4s steps(1) -.08s infinite reverse}@keyframes g{0%,100%{transform:translate(0,0);opacity:0}90%{transform:translate(-9px,3px);opacity:.8}93%{transform:translate(8px,-3px);opacity:.8}96%{opacity:0}}.k{animation:k 1s steps(1) infinite}@keyframes k{50%{opacity:0}}'
    body = (rb+'<ellipse cx="345" cy="300" rx="470" ry="215" fill="url(#v)"/><ellipse cx="905" cy="300" rx="330" ry="330" fill="url(#v)"/><ellipse cx="905" cy="290" rx="330" ry="310" fill="url(#a)"/>'
      f'<g transform="translate({905-W*cw/2:.0f} 16)" font-size="10.8" font-weight="700" {MONO}>{frames([rows_svg(g, cw, ch) for g in half], dur)}</g>'
      f'<path class="g1" d="{name}" fill="#00ffd0" opacity="0"/><path class="g2" d="{name}" fill="#0a8a3a" opacity="0"/><path d="{name}" fill="#d9ffe5"/>'
      f'<g {MONO}><text x="56" y="172" font-size="20" fill="#14c451">root@deficenecy:~# ./wake_up</text>'
      f'<text x="56" y="352" font-size="27" font-weight="700" fill="#2dff77" textLength="560">MEDICAL STUDENT // VIBE CODER</text>'
      f'<text x="56" y="396" font-size="20" fill="#8fdca8">I study the human body. I ship the software.<tspan class="k" fill="#2dff77"> █</tspan></text></g>')
    save("hero.svg", wrap(1200, 600, css, body, "Abdulaziz. Medical student and vibe coder. A turning ASCII skull in Matrix rain."))

def dna():
    N, dur, C, R, cw, ch = 30, 5, 150, 15, 8, 13
    fs = []
    for i in range(N):
        g = [[None]*C for _ in range(R)]
        put = lambda r, c, ch_, t: g[r].__setitem__(c, (ch_, t))
        for c in range(C):
            a = c*2*math.pi/37.5+2*math.pi*i/N
            y1, z1 = math.sin(a), math.cos(a)
            r1, r2 = round(7+6.6*y1), round(7-6.6*y1)
            if c % 4 == 1 and abs(r1-r2) > 2:
                lo, hi = sorted((r1, r2)); mid = (lo+hi)//2; p = ["AT", "GC", "TA", "CG"][(c*7//4) % 4]
                for r in range(lo+1, hi): put(r, c, "|", 0)
                put(mid, c, p[0], 1); put(min(mid+1, hi-1), c, p[1], 1)
            for r, z in sorted(((r1, z1), (r2, -z1)), key=lambda q: q[1]):
                put(r, c, "@" if z > .4 else "o" if z > -.4 else ":", 2 if z > .4 else 1 if z > -.4 else 0)
        s = ""
        for t in range(3):
            s += f'<g class="t{t}">'
            for r in range(R):
                l = "".join(v[0] if v and v[1] == t else " " for v in g[r]); k = len(l)-len(l.lstrip()); l = l.strip()
                if l: s += line(l, k*cw, (r+1)*ch, cw)
            s += "</g>"
        fs.append(s)
    save("dna.svg", wrap(1200, 220, framecss(N, dur), f'<g transform="translate(0 7)" font-size="13" font-weight="700" {MONO}>{frames(fs, dur)}</g>', "A turning ASCII DNA helix"))

def whoami():
    F = lambda x, y, z: (x*x+2.25*y*y+z*z-1)**3-x*x*z**3-.1125*y*y*z**3
    g = []
    for r in range(34):
        row = []
        for c in range(60):
            x, z, y, v = (c-29.5)/23.5, 1.27-r*2.35/33, -.8, None
            while y < .8:
                if F(x, y, z) < 0:
                    e = .01; n = [F(x+e, y, z)-F(x-e, y, z), F(x, y+e, z)-F(x, y-e, z), F(x, y, z+e)-F(x, y, z-e)]
                    m = math.sqrt(sum(q*q for q in n)) or 1
                    v = max(.05, (-.45*n[0]-.75*n[1]+.5*n[2])/m); break
                y += .01
            row.append(v)
        g.append(row)
    info = [("role", "medical student, vibe coder"), ("ships", "bots, iOS apps, widgets, websites"), ("stack", "Python  Swift  JavaScript  SQLite"),
            ("weapon", "Claude Code"), ("console", "PlayStation 3, still on"), ("audio", "Deftones  Slowdive  A$AP Rocky"), ("status", "cooking")]
    t = '<text x="520" y="82" font-size="27" font-weight="700" fill="#d9ffe5">abdulaziz@deficenecy</text><path d="M520 102H1140" stroke="#14c451" stroke-dasharray="8 5" stroke-width="2"/>'
    for i, (k, v) in enumerate(info):
        t += f'<text x="520" y="{146+i*39}" font-size="23" fill="#2dff77" font-weight="700">{k}</text><text x="650" y="{146+i*39}" font-size="23" fill="#c3efd0">{escape(v)}</text>'
    css = '.h{transform-origin:260px 215px;animation:h 1.1s ease-in-out infinite}@keyframes h{0%,45%,100%{transform:scale(.94)}12%{transform:scale(1.05)}24%{transform:scale(.97)}34%{transform:scale(1.02)}}'
    save("whoami.svg", wrap(1200, 430, css, f'<ellipse cx="260" cy="215" rx="260" ry="220" fill="url(#a)"/><g class="h"><g transform="translate(35 20)" font-size="12" font-weight="700" {MONO}>{rows_svg(g, 7.5, 11.6)}</g></g><g {MONO}>{t}</g>', "; ".join(f"{k}: {v}" for k, v in info)))

def card(n, title, l1, l2, tag, seed):
    rc, rb = rain(1200, 190, seed, 22, .55)
    body = (rb+'<rect width="1200" height="190" fill="url(#q)"/><rect width="8" height="190" fill="#2dff77"/>'
      '<defs><linearGradient id="q"><stop offset=".55" stop-color="#020604" stop-opacity=".96"/><stop offset="1" stop-color="#020604" stop-opacity=".2"/></linearGradient></defs>'
      f'<g {MONO}><text x="48" y="70" font-size="40" font-weight="700" fill="#d9ffe5">{title}</text><text x="48" y="115" font-size="25" fill="#a5dcb6">{l1}</text><text x="48" y="150" font-size="25" fill="#a5dcb6">{l2}</text>'
      f'<text x="1152" y="70" font-size="25" font-weight="700" text-anchor="end" fill="#2dff77" stroke="#020604" stroke-width="8" paint-order="stroke">{tag}</text></g>')
    save(n, wrap(1200, 190, rc, body, f"{title}. {l1} {l2}"))

if __name__ == "__main__":
    with Pool(max(1, (os.cpu_count() or 2)-2)) as p: hero(p)
    dna(); whoami()
    card("ps3.svg", "MY_PS3", "My site, rebuilt as a PlayStation 3 menu.", "Hidden trophies. Get them all for the platinum.", "[ ENTER ]", 3)
    card("mustakhrej.svg", "MUSTAKHREJ", "My college's class schedule, everywhere:", "Telegram, Discord, iPhone and iPad widgets.", "[ PRIVATE ]", 4)
    card("scraper.svg", "SCRAPER", "Pulls our study files out of Moodle,", "so my friends and I study from one place.", "[ PRIVATE ]", 5)
