"""The still pieces: rifle, belt, fingerprint, scans, palm and sea."""
import sys, numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter as gf, distance_transform_edt as edt
from scipy.signal import fftconvolve
rng=np.random.default_rng(7)
def dots(l, amt=.5, seed=2):
    """photocopy: tones break into fine specks"""
    r=np.random.default_rng(seed).normal(size=l.shape); n=r-gf(r,1.1); n/=n.std(); return np.clip((l+n*amt*np.sqrt(np.clip(l,0,1)*(1.15-np.clip(l,0,1)))*.95-.40)*2.4+.5,0,1)
def save(l,f): Image.fromarray((np.clip(l,0,1)*255).astype("u1")).save(f)
def solid(W,H,parts,ss=2):
    """flat outlines -> bevelled metal and wood, lit from the top left"""
    out=np.zeros((H*ss,W*ss)); L=np.array([-.45,-.75,.5]); L/=np.linalg.norm(L)
    for poly,bev,tone,spec,cut in parts:
        im=Image.new("L",(W*ss,H*ss)); d=ImageDraw.Draw(im); d.polygon([(x*ss,y*ss) for x,y in poly],fill=255)
        for c in cut: d.polygon([(x*ss,y*ss) for x,y in c],fill=0)
        m=np.asarray(im)>0; e=np.minimum(edt(m),bev*ss); h=gf(np.sqrt(np.maximum((bev*ss)**2-(bev*ss-e)**2,0)),1.2*ss)
        gy,gx=np.gradient(h); n=np.dstack([-gx,-gy,np.ones_like(h)]); n/=np.linalg.norm(n,axis=2,keepdims=True)
        df=np.clip(n@L,0,1); sp=np.clip(n@((L+[0,0,1])/np.linalg.norm(L+[0,0,1])),0,1)**24; rim=np.clip(n[...,1],0,1)**2*.25
        s=tone*(.16+.95*df)+spec*sp+rim*tone; out=np.where(gf(m*1.,ss*2.2)>.03,out*.35,out) if tone>0 else out; out=np.where(m,s,out)
    return np.asarray(Image.fromarray((np.clip(out,0,1)*255).astype("u1")).resize((W,H),Image.LANCZOS),"f4")/255
def box(x0,y0,x1,y1): return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def ak():
    X=np.linspace(0,1,14); q=lambda a,b,c:[((1-t)**2*a[0]+2*t*(1-t)*b[0]+t*t*c[0],(1-t)**2*a[1]+2*t*(1-t)*b[1]+t*t*c[1]) for t in X]
    metal,wood=.74,.5; P=[]; add=lambda p,b,t=metal,s=.55,cut=():P.append((p,b,t,s,cut))
    add(box(800,112,1080,122),5); add(box(815,131,1035,135),2,.55)                            # barrel, rod
    add(q((478,150),(500,262),(606,356))+q((656,304),(580,240),(566,150)),16,.62,.4)          # magazine
    for k in range(5):                                                                          # ribs
        t0,t1=.16+k*.16,.2+k*.16; a=q((478,150),(500,262),(606,356)); b=q((656,304),(580,240),(566,150))[::-1]; f=lambda c,t:tuple(np.array(c[int(t*13)])*(1-(t*13)%1)+np.array(c[min(int(t*13)+1,13)])*((t*13)%1))
        u=lambda p,r,w:(p[0]*(1-w)+r[0]*w,p[1]*(1-w)+r[1]*w); add([u(f(a,t0),f(b,t0),.14),u(f(a,t0),f(b,t0),.86),u(f(a,t1),f(b,t1),.86),u(f(a,t1),f(b,t1),.14)],3,.8,.5)
    add([(306,146),(368,146),(362,176),(338,254),(330,262),(292,256),(288,244)],13,wood,.2)   # grip
    add([(376,146),(470,146),(470,184),(462,192),(392,192),(380,180)],3,.7,.4,([(384,150),(462,150),(462,180),(456,185),(396,185),(388,176)],))   # guard
    add([(420,148),(430,148),(428,164),(420,178),(414,176),(420,162)],3,.8)                   # trigger
    add([(28,120),(40,112),(180,104),(300,92),(304,142),(200,176),(60,246),(40,250),(30,238)],20,wood,.22) # stock
    add([(20,118),(32,116),(42,250),(30,250)],4,.7)                                           # butt plate
    add([(288,84),(626,84),(632,96),(632,148),(300,152),(284,140)],7,.7,.45)                   # receiver
    add([(300,86),(306,66),(330,56),(540,56),(552,66),(554,86)],11,.8,.6)                     # cover
    for x in range(350,530,30): add(box(x,58,x+5,82),2,.95,.4)
    add(box(430,92,540,100),3,.35,.2); add([(536,90),(566,88),(570,96),(540,99)],3,.95)       # selector slot, bolt handle
    for x,y in((320,134),(368,136),(470,138),(590,134),(610,104)): add([(x+4*np.cos(a),y+4*np.sin(a)) for a in np.linspace(0,6.28,12)],3,.95)
    add([(556,86),(560,52),(600,44),(640,58),(644,86)],6,.78,.5)                              # rear sight
    add([(634,64),(790,68),(790,92),(634,92)],11,wood,.25)                                     # upper guard
    add([(632,98),(700,96),(790,102),(792,132),(770,146),(690,146),(634,142)],14,wood,.25)    # lower guard
    for x in (672,712,752): add(box(x,76,x+22,82),3,.12,0)
    add([(788,62),(806,62),(812,142),(790,142)],5,.8)
    add(box(806,72,904,90),8,.74,.6); add([(898,66),(926,70),(930,126),(906,126)],5,.78)       # gas tube, block
    add([(1000,126),(1006,60),(1012,48),(1024,48),(1030,60),(1036,126)],5,.78,.5,(box(1013,58,1023,92),)); add(box(1016,54,1020,96),2,.95)  # front sight
    add([(1062,108),(1096,106),(1104,126),(1062,126)],5,.85,.6)                                # muzzle
    return solid(1120,370,P)
def belt(per=42,H=210):
    """one round of the belt, tiles for ever"""
    ss=4; w,h=per*ss,H*ss; y,x=np.mgrid[0:h,0:w]/ss; u=x-per/2; r=np.zeros_like(y)
    for y0,y1,a,b in((14,20,16,16),(20,24,13,13),(24,112,16,15.4),(112,124,15.4,9.6),(124,140,9.6,9.4)): m=(y>=y0)&(y<y1); r[m]=a+(b-a)*(y[m]-y0)/(y1-y0)
    m=(y>=140)&(y<196); r[m]=9*np.sqrt(np.clip(1-((y[m]-140)/56)**2.1,0,1)); s=u/np.maximum(r,1e-3); on=abs(s)<1
    n=np.sqrt(np.clip(1-s*s,0,1)); l=.08+.35*np.clip(-.6*s+.7*n,0,1)+.95*np.exp(-((s+.42)/.15)**2)+.35*np.exp(-((s-.72)/.1)**2); l*=np.where(y>140,.75,1); l*=np.where((y>111)&(y<113.5)|(y>139)&(y<141.5)|(y>19.5)&(y<24),.35,1)
    o=np.where(on,l,0)
    for y0,y1 in((44,58),(84,98)):
        k=(y>=y0)&(y<y1); c=np.minimum(y-y0,y1-y)/3; b=.26+.5*np.exp(-((((u/per*2+1.1)%2)-1)/.35)**2)+.12*rng.normal(size=y.shape)*0; o=np.where(k,np.clip(b*np.clip(c,.35,1)*1.25,0,1),o)
    o=np.asarray(Image.fromarray((np.clip(o,0,1)*255).astype("u1")).resize((per,H),Image.LANCZOS),"f4")/255; t=np.tile(o,(1,12)); return dots(gf(t,.4),.55)
def finger(W=330,H=430):
    y,x=np.mgrid[0:H,0:W].astype(float); cx,cy=W*.5,H*.46
    z=(x-cx)+1j*(y-cy); a=.5*(np.angle(z-(2-26j))-np.angle(z-(-92+118j)))+.5*(np.angle(z-(-2+20j))-np.angle(z-(96+122j)))   # two cores, two deltas: a whorl
    im=rng.normal(size=(H,W)); B=24; f=1/7.2; g=np.mgrid[-11:12,-11:12]; ks=[]
    for b in range(B):
        t=np.pi*b/B; u=-np.sin(t)*g[1]+np.cos(t)*g[0]; k=np.exp(-(g**2).sum(0)/2/3.6**2)*np.cos(2*np.pi*f*u); ks.append(k-k.mean())
    idx=np.round((a%np.pi)/np.pi*B).astype(int)%B
    for _ in range(26):
        o=np.zeros_like(im)
        for b in range(B): o[idx==b]=fftconvolve(im,ks[b],mode="same")[idx==b]
        im=np.tanh(o/o.std()*1.6)
    r=np.hypot((x-cx)/(W*.44),(y-H*.5)/(H*.46)); n=sum(gf(rng.normal(size=(H,W)),s)*s for s in(3,9,26)); n/=n.std(); press=np.clip(1.25-r**3.2*1.1+n*.36,0,1.15)
    l=np.clip(gf(im,.7)*.9+.35,0,1)*press; return dots(l*.95,.8)*(press>.12)
def scans(n=48,sz=200):
    """the same skull, cut from the crown down to the teeth"""
    import trimesh
    d=np.load("../anat/bone.npz"); m=trimesh.Trimesh(d["v"],d["f"],process=False); lo,hi=m.bounds; c=(lo+hi)/2; k=sz*.92/(hi[1]-lo[1]); o=[]
    nz=rng.normal(size=(sz,sz)); tex=gf(nz,2.2); tex/=tex.std()
    for z in np.linspace(hi[2]-6,lo[2]+34,n):
        im=Image.new("L",(sz*3,sz*3)); dr=ImageDraw.Draw(im); g=trimesh.intersections.mesh_plane(m,[0,0,1],[0,0,z])
        for p,q in g: dr.line([tuple(((v[0]-c[0])*k+sz/2)*3 if i==0 else (sz/2-(v[1]-c[1])*k*-1)*3 for i in (0,1)) for v in (p,q)],fill=255,width=4)
        e=np.asarray(im.resize((sz,sz),Image.BOX),"f4")/255; from scipy.ndimage import binary_fill_holes as bf, binary_closing as bc
        wall=bc(e>.15,iterations=2); ins=bf(bc(e>.15,iterations=5)); b=gf(wall*1.,.8)*.85+gf(e,.6)*.4
        o.append(np.clip(b+gf(ins*1.,1.5)*(.20+.07*tex)*(1-wall),0,1))
    return dots(np.concatenate([np.concatenate(o[r*12:r*12+12],1) for r in range(4)],0),.35)
def palm(W=1200,H=440):
    s=np.asarray(Image.open("palm_src.png").convert("L"),"f4")/255; s=s[66:414,392:684]; al=np.clip((.36-s)/.14,0,1); Y,X=np.mgrid[0:H,0:W]; hz=332
    n=rng.normal(size=(700,1500)); st=sum(gf(n,(a,a*9))*a*3*w for a,w in((3,.5),(8,1),(20,1.3))); st/=st.std(); st=np.asarray(Image.fromarray(st).rotate(27,Image.BICUBIC))[130:130+H,150:150+W]
    glow=np.exp(-((X-900)/430)**2)*np.exp(-np.clip(hz-Y,0,None)/120.); sky=.03+.24*np.clip(st*.5+.35,0,2)**1.6*np.clip(1-(Y/hz)*.55,0,1)*(.35+.65*X/W)+.78*glow
    d=np.clip(Y-hz,0,None)/(H-hz); w=rng.normal(size=(H,W)); rip=np.zeros((H,W))
    for a,b,lo,hi in((.6,9,0,.25),(1.1,20,.12,.6),(2.1,42,.4,1.1)): q=gf(w,(a,b)); rip+=q/q.std()*np.clip(1-abs(d-(lo+hi)/2)/((hi-lo)/2),0,1)
    sea=.02+np.exp(-((X-900)/(330+260*d))**2)*(.62-.5*d)*np.clip(.45+.55*rip,0,1.8); l=np.where(Y<hz,sky,sea)
    ph=404; pw=int(292*ph/348); p=np.asarray(Image.fromarray((al*255).astype("u1")).resize((pw,ph),Image.LANCZOS),"f4")/255; x0=790; m=np.zeros((H,W)); m[H-ph:,x0:x0+pw]=p; l=l*(1-m)+.012*m
    return dots(gf(l,.6),.55)
if __name__=="__main__":
    for w in sys.argv[1:]:
        r=globals()[w](); save(r,w+".png"); print(w,r.shape)
