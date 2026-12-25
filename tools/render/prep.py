import trimesh,numpy as np
from scipy.spatial import cKDTree
T=trimesh
def load(ids): return [(i,T.load(f"stl/FMA{i}.stl")) for i in ids]
rng=np.random.default_rng(1)
def noise(p,s,seed,oct=4):
    r=np.random.default_rng(seed); o=np.zeros(len(p)); a=1
    for k in range(oct):
        for _ in range(5):
            d=r.normal(size=3); d/=np.linalg.norm(d); o+=a*np.sin(p@d*s*2**k*r.uniform(.8,1.25)+r.uniform(0,6.28))*np.cos(p@np.roll(d,1)*s*2**k+r.uniform(0,6.28))
        a*=.6
    return o/4
def info(n,L):
    b=np.array([m.bounds for _,m in L]); print(n,b[:,0].min(0),b[:,1].max(0),sum(len(m.faces) for _,m in L))
S=load(open("sk.txt").read().split()); H=load(open("ht.txt").read().split()); info("skull",S); info("heart",H)
for i,m in H: print(i,len(m.faces),m.bounds.round().tolist())
