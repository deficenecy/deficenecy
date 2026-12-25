"""Turns the renders into what make_art.py embeds: letters for the skull, heart and rifle, 1-bit pictures for the rest."""
import json, os, sys, numpy as np
from ascii import *; from parts import dots
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import gaussian_filter as gf
K=os.path.join(H,"baked"); os.makedirs(K,exist_ok=True); HB=os.environ.get("HB",H+"/../anat/hb"); FR=os.environ.get("FR",H+"/../anat/fr")
def tone(l,a,b,us=.9): l=l+us*(l-gf(l,6)); return np.clip((l-a)/(b-a),0,1)
def film(name,ls,cols,rows,gamma,levels,ink,flat=.085):
    json.dump(dict(cols=cols,rows=rows,ink=ink,frames=[ascii(l,cols,rows,gamma,levels,flat) for l in ls]),open(f"{K}/{name}.json","w"),separators=(",",":")); print(name,os.path.getsize(f"{K}/{name}.json")//1024)
def bit(l,f): Image.fromarray(np.round(np.clip(l,0,1)*3).astype("u1")*85).save(f"{K}/{f}.webp",lossless=True,method=6,quality=100); print(f,os.path.getsize(f"{K}/{f}.webp")//1024)
L5,I5=(0,.12,.28,.46,.66,.84),("#444444","#6e6e6e","#979797","#bdbdbd","#dedede","#ffffff")
L3,I3=(0,.3,.62),("#6c6c6c","#adadad","#f6f6f6")
def skull(): film("skull",[tone(lum(f"{FR}/s{i:03}.png"),.03,.88) for i in [*range(102,120),*range(102)]],72,43,.95,L5,I5)
def heart_lum(f):
    l=np.asarray(Image.fromarray((lum(f)*255).astype("u1")).crop((48, -1, 320, 338)),"f4")/255
    l=l+3.4*np.minimum(l-gf(l,7),0)+.4*np.maximum(l-gf(l,5),0); return np.clip(l*1.2,0,1)**1.5
def heart(): film("heart",[heart_lum(f"{HB}/h{i:02}.png") for i in range(26)],84,63,.8,L5,I5,.1)
def rifle():
    a=np.asarray(Image.open("ak.png"),"f4")/255; a=np.pad(a,((6,4),(4,6))); film("rifle",[np.clip(a*1.5,0,1)**.8],158,34,1.0,L3,I3)
def hole():
    a=np.load("hole.npy"); n,h,w=a.shape; o=Image.new("L",(w*8,h*12))
    for i in range(n): o.paste(Image.fromarray(a[i]),(i%8*w,i//8*h))
    o.save(f"{K}/hole.webp",quality=42,method=6); print("hole",os.path.getsize(f"{K}/hole.webp")//1024)
def name():
    W,Hh=1600,340; f=ImageFont.truetype(H+"/fonts/fell.ttf",300); l=np.zeros((Hh,W))
    for dy,a in((-62,.16),(-34,.3),(30,.34),(58,.2),(0,1)):                       # ghosts of the same word, like a bad photocopy
        im=Image.new("L",(W,Hh)); ImageDraw.Draw(im).text((W/2,Hh/2-8+dy),"Abdulaziz",font=f,fill=255,anchor="mm"); x=gf(np.asarray(im,"f4")/255,(3.2 if dy else 1.3,1.3))
        l=np.maximum(l*(1-x*.0),x*a) if dy else np.where(x>.5,x,l)
    bit(dots(l*.97,.6,5),"name")
def stills():
    for f in("finger","palm","belt","scans"): bit(np.asarray(Image.open(f+".png"),"f4")/255,f)
if __name__=="__main__":
    for w in sys.argv[1:]: globals()[w]()
