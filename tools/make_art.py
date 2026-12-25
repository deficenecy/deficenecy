"""Draws every SVG in assets/. The pictures come from bake.py, saved in tools/baked/.
Run: python3 tools/make_art.py [hero id scans work private rifle palm]"""
import base64, io, json, math, os, random, sys
from html import escape
import numpy as np
from fontTools import subset
from fontTools.ttLib import TTFont
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__)); K=os.path.join(HERE,"baked"); OUT=os.environ.get("OUT",os.path.join(HERE,"..","assets"))
INK,DIM="#eeeeee","#a2a2a2"
b64=lambda b:base64.b64encode(b).decode(); uri=lambda f:f"data:image/webp;base64,{b64(open(os.path.join(K,f+'.webp'),'rb').read())}"
def font(name,file,text):
    f=TTFont(os.path.join(HERE,"fonts",file)); o=subset.Options(); o.flavor="woff2"; o.layout_features=["kern"]; s=subset.Subsetter(o); s.populate(text=text); s.subset(f); f.flavor="woff2"; b=io.BytesIO(); f.save(b)
    return f'@font-face{{font-family:{name};src:url(data:font/woff2;base64,{b64(b.getvalue())}) format("woff2")}}'
def noise(kind):
    r=np.random.default_rng(4); n=200; v=r.normal(size=(n,n)); lo=sum(np.roll(np.roll(v,i,0),j,1) for i in(-1,0,1) for j in(-1,0,1))/9; h=v-lo
    if kind=="grain": a=np.dstack([np.full((n,n,3),255),np.clip(h*26,0,95)])
    else: a=np.dstack([np.zeros((n,n,3)),np.where(h>.12,0,215)])
    b=io.BytesIO(); Image.fromarray(a.astype("u1"),"RGBA").save(b,"WEBP",quality=50,method=6); return b64(b.getvalue())
GRAIN=noise("grain")
def ascii_film(name,x,y,size,dur):
    """real text: one block of characters per frame, and only the current one is ever drawn"""
    d=json.load(open(os.path.join(K,name+".json"))); fr=d["frames"]; o=[]
    for levels in fr:
        g=""
        for c,rows in enumerate(levels):
            t="".join(f'<tspan x="{(len(r)-len(r.lstrip()))*size*.6:.4g}" y="{(j+.8)*size:.4g}">{escape(r.strip(),quote=False)}</tspan>' for j,r in enumerate(rows) if r.strip())
            if t: g+=f'<text class="l{c}">{t}</text>'
        o.append(g)
    css="".join(f".l{c}{{fill:{v}}}" for c,v in enumerate(d["ink"])); head=f'<g transform="translate({x:.5g} {y:.5g})" class="m" font-size="{size}">'
    if len(o)==1: return css,head+o[0]+"</g>"
    ids=[f"{name[0]}{i}" for i in range(len(o))]
    return css,"<defs>"+"".join(f'<g id="{i}">{g}</g>' for i,g in zip(ids,o))+f'</defs>{head}<use href="#{ids[0]}"><animate attributeName="href" values="{";".join("#"+i for i in ids)}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/></use></g>'
def film(w,h,css,body,label,mono,fell="",grain=.8):
    f=font("M","mono.ttf",mono)+(font("F","fell.ttf",fell) if fell else "")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}"><style>{f}.f{{font-family:F,Georgia,serif}}.m{{font-family:M,ui-monospace,Menlo,Consolas,monospace}}text{{white-space:pre}}.glow text{{paint-order:stroke;stroke:#fff;stroke-width:5px;stroke-opacity:.07;stroke-linejoin:round}}{css}'
     '.gr{animation:gr .9s steps(1) infinite}@keyframes gr{0%{transform:translate(0,0)}17%{transform:translate(-70px,-40px)}34%{transform:translate(-20px,-110px)}50%{transform:translate(-120px,-60px)}67%{transform:translate(-50px,-150px)}84%{transform:translate(-150px,-20px)}}'
     '@media(prefers-reduced-motion:reduce){*{animation:none!important}}</style>'
     f'<defs>'
     f'<pattern id="n" width="200" height="200" patternUnits="userSpaceOnUse"><image width="200" height="200" href="data:image/webp;base64,{GRAIN}"/></pattern><clipPath id="c"><rect width="{w}" height="{h}" rx="8"/></clipPath></defs>'
     f'<g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="#000"/>{body}<rect width="{w+200}" height="{h+200}" class="gr" fill="url(#n)" opacity="{grain}"/></g></svg>')
def save(n,s): open(os.path.join(OUT,n+".svg"),"w").write(s); print(n,len(s)//1024,"KB",flush=True)
MONO="abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.,'+_ $"; ALL="".join(map(chr,range(32,127)))
def stars(w,h,n,seed,size=1.5):
    r=random.Random(seed); o=""
    for i in range(n):
        s=r.random()**4*size+.45; tw=f' class="tw" style="animation-duration:{r.uniform(3,8):.1f}s;animation-delay:-{r.uniform(0,8):.1f}s"' if i%4==0 else ""
        o+=f'<circle cx="{r.uniform(0,w):.0f}" cy="{r.uniform(0,h):.0f}" r="{s:.1f}" opacity="{r.uniform(.3,.95):.2f}"{tw}/>'
    return f'<g fill="#fff">{o}</g>'
TW="@keyframes tw{50%{opacity:.12}}.tw{animation:tw 5s ease-in-out infinite}"
def cross(x,y,s,plus): return f'M{x-s} {y}h{2*s}M{x} {y-s}v{2*s}' if plus else f'M{x-s} {y-s}l{2*s} {2*s}M{x+s} {y-s}l{-2*s} {2*s}'
def hero():
    w,h=1200,740; c,sk=ascii_film("skull",600-72*.3*9.2,298-21.5*9.2,9.2,12); hw,hh,cols,rows=480,273,8,12
    css=c+TW+f'.hx{{animation:hx 1s steps({cols}) infinite}}@keyframes hx{{to{{transform:translateX(-{cols*hw}px)}}}}.hy{{animation:hy 12s steps({rows}) infinite}}@keyframes hy{{to{{transform:translateY(-{rows*hh}px)}}}}'
    body=(stars(w,h,170,3)+f'<svg x="0" y="-32" width="1200" height="682" viewBox="0 0 {hw} {hh}" style="mix-blend-mode:screen"><g class="hy"><g class="hx"><image width="{cols*hw}" height="{rows*hh}" href="{uri("hole")}"/></g></g></svg>'
      f'<pattern id="d" width="200" height="200" patternUnits="userSpaceOnUse"><image width="200" height="200" href="data:image/webp;base64,{noise("dots")}"/></pattern><rect width="{w}" height="650" fill="url(#d)" opacity=".62"/>'
      f'<radialGradient id="k"><stop offset=".72" stop-color="#000" stop-opacity=".9"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient><ellipse cx="600" cy="300" rx="196" ry="200" fill="url(#k)"/>{sk}'
      f'<linearGradient id="e" x2="0" y2="1"><stop stop-color="#000" stop-opacity="0"/><stop offset=".6" stop-color="#000" stop-opacity=".88"/></linearGradient><rect y="470" width="{w}" height="270" fill="url(#e)"/>'
      f'<image x="200" y="498" width="800" height="170" href="{uri("name")}" style="mix-blend-mode:screen"/><g class="glow" text-anchor="middle"><text class="m" x="600" y="694" font-size="27" fill="{INK}">medical student + vibe coder</text><text class="m" x="600" y="726" font-size="20" fill="{DIM}">I study the human body. I ship the software.</text></g>')
    save("hero",film(w,h,css,body,"Abdulaziz. Medical student and vibe coder. A skull made of letters turns inside a black hole.",ALL))
def id_():
    w,h=1200,548; c,ht=ascii_film("heart",254-42*.6*7.5,274-31.5*7.5,7.5,1.1)
    info=[("age","20"),("born","10 August 2006"),("studies","medicine"),("builds","bots, iOS apps, widgets, websites"),("writes","Python, Swift, JavaScript, SQLite"),("with","Claude Code"),("plays","PlayStation 3, still on"),("hears","Deftones, Slowdive, A$AP Rocky")]
    t="".join(f'<text class="f" x="500" y="{88+i*56}" font-size="36" fill="{DIM}">{k}</text><text class="m" x="618" y="{88+i*56}" font-size="27.5" fill="{INK}">{escape(v)}</text>' for i,(k,v) in enumerate(info))
    rule="".join(f'M14 {24+i*10}h{16 if i%5==0 else 8}' for i in range(51)); br=lambda x,y,W,H:f'M{x} {y+24}v-24h{W}v24M{x} {y+H-24}v24h{W}v-24'
    body=f'<path d="{rule}" stroke="#fff" opacity=".45"/><path d="{br(44,30,420,488)}" fill="none" stroke="#fff" stroke-dasharray="5 4" opacity=".4"/>{ht}<g class="glow">{t}</g>'
    save("id",film(w,h,c,body,"A human heart made of letters, beating. "+"; ".join(f"{k}: {v}" for k,v in info),ALL,"".join(k for k,_ in info)))
def scans():
    w,h=1200,236; css='.sx{animation:sx 2.4s steps(12) infinite}@keyframes sx{to{transform:translateX(-2400px)}}.sy{animation:sy 9.6s steps(4) infinite}@keyframes sy{to{transform:translateY(-800px)}}'
    o=f'<defs><image id="s" width="2400" height="800" href="{uri("scans")}"/></defs>'
    for i in range(5): d=-(1+i*1.4); o+=f'<svg x="{20+i*240}" y="18" width="200" height="200"><g class="sy" style="animation-delay:{d:.1f}s"><g class="sx" style="animation-delay:{d:.1f}s"><use href="#s"/></g></g></svg><path d="{cross(10+i*240 if i else 6,118,0,1)}M{16+i*240} 34v-16h16M{224+i*240} 34v-16h-16M{16+i*240} 202v16h16M{224+i*240} 202v16h-16" stroke="#fff" opacity=".4" fill="none"/>'
    save("scans",film(w,h,css,o,"Scan slices moving through a skull","a"))
def row(t,lines,tag,x,y,on):
    return f'<text class="f" x="{x}" y="{y}" font-size="48" fill="{INK}">{t}</text><text class="m" x="1144" y="{y-4}" font-size="25" text-anchor="end" fill="{INK if on else DIM}">{tag}</text>'+"".join(f'<text class="m" x="{x+2}" y="{y+42+i*34}" font-size="27" fill="{DIM}">{escape(l,quote=False)}</text>' for i,l in enumerate(lines))
def work():
    save("work",film(1200,160,"",f'{stars(1200,160,60,9)}<g class="glow">{row("My PS3",["My site, rebuilt as a PlayStation 3 menu. Collect the trophies."],"open",56,74,1)}</g>',"My PS3: my site, rebuilt as a PlayStation 3 menu. Collect the trophies. Open.",MONO,"My PS3"))
def private():
    w,h=1200,490; it=[("Mustakhrej",["My college's class schedule on","Telegram, Discord and iPhone."]),("Scraper",["Pulls our study files out of Moodle,","for me and my friends."]),("Dashboard",["My bots and everything else I have","running, on one screen."])]
    css='.sl{animation:sl 7s ease-in-out infinite alternate}@keyframes sl{to{transform:translateY(420px)}}'
    body=(f'<image x="40" y="30" width="330" height="430" href="{uri("finger")}"/><linearGradient id="g" x2="0" y2="1"><stop stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff" stop-opacity=".3"/></linearGradient><g class="sl"><rect x="26" y="-22" width="358" height="56" fill="url(#g)"/><path d="M26 34h358" stroke="#fff" stroke-width="1.6"/></g>'
      f'<g class="glow">{"".join(row(t,l,"private",430,70+i*152,0) for i,(t,l) in enumerate(it))}</g><path d="M430 166H1144M430 318H1144" stroke="#fff" opacity=".2" stroke-dasharray="5 4"/>')
    save("private",film(w,h,css,body,"Private projects under a fingerprint. "+" ".join(f"{t}: {' '.join(l)}" for t,l in it),MONO,"".join(t for t,_ in it)))
def rifle():
    w,h=1200,560; mx,my=862,136; r=random.Random(12); c,gun=ascii_film("rifle",18,40,9.0,1); T=""; F=""
    dash=lambda:" ".join(f"{r.uniform(1,13):.0f} {r.uniform(1,4):.0f}" for _ in range(5))
    for i in range(34):
        a=r.gauss(0,.17); L=1500; k=r.gauss(0,90); T+=f'<path d="M{mx} {my}q{L*.5:.0f} {L*.5*math.sin(a):.0f} {L} {L*math.sin(a)+k:.0f}" stroke-dasharray="{dash()}" stroke-width="{r.uniform(.6,1.5):.1f}" opacity="{r.uniform(.35,1):.2f}"/>'
    def spiral(x,y,R,n):
        return "M"+"L".join(f"{x+R*(1-t/(n*20))**1.4*math.cos(t*.314):.1f} {y+R*(1-t/(n*20))**1.4*math.sin(t*.314):.1f}" for t in range(n*20))
    for x,y,R,n in((1010,92,34,8),(1120,190,46,10),(950,214,18,6),(1068,300,26,7)): T+=f'<path d="{spiral(x,y,R,n)}" stroke-dasharray="{dash()}" stroke-width=".9"/>'
    T+=f'<path d="M{mx} {my}C980 170 1120 330 1230 420M{mx} {my}C930 40 1010 -10 1060 -30" stroke-width="1.6"/>'
    for x,y in((1000,130),(1075,121),(1098,160),(985,150),(1150,118),(930,141)): T+=f'<circle cx="{x}" cy="{y}" r="{r.uniform(2,4):.1f}" fill="#fff"/>'
    F+='<circle cx="640" cy="640" r="420" stroke-dasharray="7 3 2 4"/><circle cx="1180" cy="70" r="330" stroke-dasharray="4 5"/><circle cx="150" cy="80" r="190" stroke-dasharray="2 4 9 3"/>'
    for y in(118,137,150,181): F+=f'<path d="M0 {y}H1200" stroke-dasharray="{dash()}"/>'
    X="".join(cross(x,y,13,p) for x,y,p in((90,46,1),(250,40,0),(700,54,1),(930,50,0),(92,320,0),(330,330,1),(800,320,0),(1130,330,1)))
    css=c+'.fan{animation:fan 7s linear infinite}@keyframes fan{0%{opacity:0}3%,50%{opacity:1}80%{opacity:.4}96%,100%{opacity:0}}.cv{animation:cv 7s cubic-bezier(.1,.7,.3,1) infinite}@keyframes cv{0%,3%{transform:none}22%,100%{transform:translateX(420px)}}.bl{animation:bl 2.6s linear infinite}@keyframes bl{to{transform:translateX(-42px)}}'
    body=(f'<g fill="none" stroke="#fff"><g class="fan">{T}</g></g><rect class="cv" x="{mx}" width="420" height="{h}" fill="#000" opacity=".8"/><g fill="none" stroke="#fff" opacity=".3">{F}</g><path d="{X}" stroke="#fff" opacity=".6"/>{gun}'
      f'<pattern id="q" width="42" height="210" y="372" patternUnits="userSpaceOnUse"><image width="504" height="210" href="{uri("belt")}"/></pattern><g class="bl"><rect y="372" width="1260" height="196" fill="url(#q)"/></g>')
    save("rifle",film(w,h,css,body,"A Kalashnikov made of letters. Particle tracks fan out of the muzzle over a belt of rounds.",ALL))
def palm():
    w,h=1200,440
    save("palm",film(w,h,TW,f'<image width="{w}" height="{h}" href="{uri("palm")}"/>{stars(760,290,120,21,2.2)}',"A palm tree by a dark sea, under stars","a",grain=.6))
F=dict(hero=hero,id=id_,scans=scans,work=work,private=private,rifle=rifle,palm=palm)
if __name__=="__main__":
    os.makedirs(OUT,exist_ok=True)
    for k in sys.argv[1:] or F: F[k]()
