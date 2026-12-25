"""Black hole with a real bent-light disc (Schwarzschild), as a looping strip of soft frames."""
import numpy as np, sys
from PIL import Image
from scipy.ndimage import gaussian_filter as gf, map_coordinates
W,Hh=(640,364) if len(sys.argv)>2 else (480,273); N=96; INC=np.radians(8.5); D=60.; SC=float(sys.argv[1]) if len(sys.argv)>1 else 36.   # width of view in units of M
y,x=np.mgrid[0:Hh,0:W]; bx=(x-W/2+.5)/W*SC; by=-(y-Hh/2+.5)/W*SC
cam=np.array([0,-np.cos(INC),np.sin(INC)])*D; fw=-cam/D; rt=np.array([1.,0,0]); up=np.cross(rt,fw)
p=np.broadcast_to(cam,(Hh,W,3)).copy()+bx[...,None]*rt+by[...,None]*up; v=np.broadcast_to(fw,p.shape).copy()
h2=(np.cross(p,v)**2).sum(-1,keepdims=True); hits=[]; dead=np.zeros((Hh,W),bool)
for _ in range(1500):
    r=np.linalg.norm(p,axis=-1,keepdims=True); dt=np.clip(r*.035,.02,1.2); acc=lambda q:-3*h2*q/np.linalg.norm(q,axis=-1,keepdims=True)**5
    a=acc(p); q=p+v*dt+a*dt*dt/2; v=v+(a+acc(np.where(np.linalg.norm(q,axis=-1,keepdims=True)>1,q,q+9)))*dt/2
    cr=(p[...,2]*q[...,2]<0)&~dead
    if cr.any():
        t=(p[...,2]/(p[...,2]-q[...,2]+1e-12))[...,None]; c=p+(q-p)*t; R=np.hypot(c[...,0],c[...,1]); hits.append((np.where(cr,R,0),np.arctan2(c[...,1],c[...,0])))
    dead|=np.linalg.norm(q,axis=-1)<2.02; p=np.where(dead[...,None],p,q)
    if (dead|((np.linalg.norm(p,axis=-1)>D+8)&((p*v).sum(-1)>0))).all(): break
rng=np.random.default_rng(3); tex=[]
for _ in range(2):
    n=rng.normal(size=(180,1024)); n=sum(gf(n,(s,s*7),mode="wrap")*s*2.6*w for s,w in((1,.8),(2.2,1),(5,1.2))); n=n/n.std(); tex.append(np.clip(.5+.33*n,0,1.7)**1.7)
def frame(f):
    img=np.zeros((Hh,W))
    for R,ph in hits:
        m=(R>5.2)&(R<21); 
        if not m.any(): continue
        r=R[m]; em=np.clip((r-5.2)/1.3,0,1)*(6.5/r)**2.3*np.clip((21-r)/7,0,1); om=26/r**1.5; b=0
        for k in (0,1):
            t=(f/N+k/2)%1; w=np.sin(np.pi*t)**2; b=b+w*map_coordinates(tex[k],[(r-5)/16*178,((ph[m]-om*(t-.5)*2.2)/(2*np.pi)%1)*1023],order=1,mode="wrap")
        vel=r**-.5; dop=1/(1-vel*np.cos(ph[m])*np.cos(INC)*.95)**3        # the side coming at us is brighter
        img[m]+=em*b*dop*1.5
    img=img+.35*gf(img,5)+.22*gf(img,18); return 1-np.exp(-img*1.25)
if __name__=="__main__":
    if len(sys.argv)>2: Image.fromarray((frame(0)*255).astype("u1")).resize((1200,682),Image.LANCZOS).save("hole.png")
    else: np.save("hole.npy",np.stack([(frame(i)*255).astype("u1") for i in range(N)]))
    s=np.zeros((Hh,W),bool); s|=dead; ys,xs=np.where(s); print("shadow",xs.min(),xs.max(),ys.min(),ys.max(),len(hits))
