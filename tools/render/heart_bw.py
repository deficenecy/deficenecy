"""The same beating heart in grey clay with dark vessels: reads clearly once it is turned into letters."""
import sys; from rnd import *; import trimesh
d=np.load("heart.npz"); c0=np.array([21,-122,1250.]); C=d["c"]; l=C@np.array([.3,.59,.11]); p=np.percentile(l,[2,25,50,75,98])
if len(sys.argv)<2: print(p.round(3),np.percentile(C,[5,50,95],axis=0).round(2))
g=np.clip((l-p[0])/(p[4]-p[0]),0,1)**.8; g=.10+.8*g; col=np.repeat(g[:,None],3,1).astype("f4")
LT=dict(key=light([-300,-420,380],80,[26,26,26]),rim=light([360,160,120],90,[12,12,12]),fill=light([200,-500,-120],160,[.5,.5,.5]))
def one(i,f,res=360,spp=48):
    v=rotz(beat((d["v"]-c0).astype("f8"),None,i/26),0,0); n=trimesh.Trimesh(v,d["f"],process=False).vertex_normals.astype("f4")
    out(mi.render(scene([shape("h",v,n,d["f"],col,B(.55,.25))],700,30,13.9,res,spp,LT,4)),f)
for i in (range(int(sys.argv[1]),26,3) if len(sys.argv)>1 else (0,9)): one(i,f"hb/h{i:02}.png")
