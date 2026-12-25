"""Picture -> ASCII that follows shapes, not only brightness. Each cell picks the glyph that looks most like it."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont
H=os.path.dirname(os.path.abspath(__file__)); FT=next(p for p in (H+"/fonts/mono.ttf",H+"/../prof/tools/fonts/mono.ttf") if os.path.exists(p))
CH=" .',:;-~=+*^\"!|/\\()[]{}<>?ilrcvxzsoneaJLTYXCOZ0QDmwqpdbkh8&%B@#MW$1732"; GX,GY=5,8
def glyphs():
    f=ImageFont.truetype(FT,80); o=[]
    for c in CH:
        im=Image.new("L",(48,80)); ImageDraw.Draw(im).text((0,-12),c,font=f,fill=255); o.append(np.asarray(im.resize((GX,GY),Image.BOX),"f4").ravel()/255)
    return np.array(o)
G=glyphs(); G=G/np.percentile(G.mean(1),98)*.8
RAMP=np.array([CH.index(c) for c in " .:-~=+ixcnoaehkbdM#&%@"])
def ascii(l, cols, rows, gamma=1., levels=(.0,.22,.42,.64,.84), flat_at=.085):
    """l: float luminance 0..1 -> one list of rows per brightness level."""
    im=np.asarray(Image.fromarray((np.clip(l,0,1)*255).astype("u1")).resize((cols*GX,rows*GY),Image.LANCZOS),"f4")/255
    c=im.reshape(rows,GY,cols,GX).transpose(0,2,1,3).reshape(rows*cols,-1); m=c.mean(1)
    t=np.clip(m**gamma,0,1)[:,None]; sh=c-m[:,None]
    d=((t*.85+sh*1.5)[:,None]-G[None])**2; g=d.mean(2)+1.2*(t-G.mean(1)[None])**2; k=g.argmin(1); flat=np.abs(sh).mean(1)<flat_at; k=np.where(flat,RAMP[np.clip((t[:,0]*len(RAMP)).astype(int),0,len(RAMP)-1)],k); k[m<.025]=0
    lv=np.digitize(m,levels[1:]); out=[]
    for i in range(len(levels)): out.append(["".join(CH[k[r*cols+x]] if lv[r*cols+x]==i else " " for x in range(cols)).rstrip() for r in range(rows)])
    return out
def lum(f, mid=.0):
    a=np.asarray(Image.open(f).convert("RGBA"),"f4")/255; return (a[...,:3]@np.array([.3,.59,.11],"f4"))*a[...,3]
