"""Builds coloured skull.ply / heart parts from the BodyParts3D meshes."""
exec(open("prep.py").read().split("def info")[0])
import sys
def cavity(m,k=60):
    t=cKDTree(m.vertices); _,i=t.query(m.vertices,k=k,workers=-1)
    c=m.vertices[i].mean(1); return np.einsum("ij,ij->i",c-m.vertices,m.vertex_normals)
def save(m,col,f):
    m.visual=T.visual.ColorVisuals(m); v,n,fc=m.vertices.astype("f4"),m.vertex_normals.astype("f4"),m.faces.astype("i4")
    np.savez(f,v=v,n=n,f=fc,c=np.clip(col,0,1).astype("f4")); print(f,len(v),len(fc))
def skull():
    bones,teeth=[],[]
    for i,m in load(open("sk.txt").read().split()): (teeth if len(open("sk.txt").read().split())and int(i)>=55680 else bones).append(m)
    for name,L in (("bone",bones),("teeth",teeth)):
        m=T.util.concatenate(L)
        if name=="bone": m=m.subdivide()
        m.merge_vertices(); p=m.vertices; cv=cavity(m,90 if name=="bone" else 40)
        if name=="bone":
            pits=np.clip(noise(p,1.1,3,3)-.55,0,1); grain=noise(p,.55,5,4); big=noise(p,.05,7,3)
            m.vertices=p-m.vertex_normals*(.38*pits+.10*grain)[:,None]
            base=np.array([.60,.47,.31]); dark=np.array([.16,.09,.045]); pale=np.array([.80,.70,.53])
            t=np.clip(cv/.7,-1,1); a=np.clip(t,0,1)[:,None]; b=np.clip(-t,0,1)[:,None]
            c=base*(1+.16*big[:,None]+.13*grain[:,None]); c=c*(1-.8*a)+dark*.8*a; c=c*(1-.55*b)+pale*.55*b
            st=np.clip(big-.05,0,1)[:,None]*.75; c=c*(1-st)+np.array([.36,.23,.115])*st; c*=(1-.65*pits)[:,None]
        else:
            z=p[:,2]; g=noise(p,.6,9,3)[:,None]
            c=np.array([.80,.72,.56])*(1+.06*g); a=np.clip(cv/.5,0,1)[:,None]; c=c*(1-a*.7)+np.array([.38,.24,.12])*a*.7
        save(m,c,name)
def heart():
    red=np.array([.27,.022,.018]); fat=np.array([.56,.28,.105]); art=np.array([.40,.03,.022]); vein=np.array([.085,.03,.06]); ves=np.array([.46,.13,.09])
    D=dict(load(open("ht.txt").read().split()))
    def cut(m,o,n): return T.intersections.slice_mesh_plane(m,n,o,cap=False)
    D["66326"]=cut(cut(cut(D["66326"],[-18,0,0],[1,0,0]),[60,0,0],[-1,0,0]),[0,0,1300],[0,0,-1])
    D["66326"]=cut(D["66326"],[0,0,1240],[0,0,1]); D["10951"]=cut(D["10951"],[0,0,1186],[0,0,1])
    D["3768"]=cut(D["3768"],[0,-70,0],[0,-1,0])
    D["3768"].apply_translation([0,0,-1.6])
    cor=[k for k in D if k in("3818","76994","3895","3802","4685","3840nsn","3862nsn")]; vn=["4706","4707","76751","4713","71567"]
    ct=cKDTree(np.vstack([D[k].vertices for k in cor+vn]))
    V,F,C,N=[],[],[],[]
    for k,m in D.items():
        if k=="66326":
            keep=max(m.split(only_watertight=False),key=lambda q:len(q.faces)); m=keep
        if k!="7274" and len(m.faces)<60000: m=m.subdivide()
        m.merge_vertices()
        p=m.vertices; g=noise(p,.35,11,4)[:,None]; big=noise(p,.09,13,3)[:,None]
        if k=="7274":
            d,_=ct.query(p,workers=-1); f=np.clip((4.5-d)/5+.38*big[:,0]+.25*g[:,0],0,.85)[:,None]; f=f*np.clip((p[:,2:3]-1195)/25+.45,0.25,1)
            fib=np.sin((p[:,2]*.9+p[:,0]*.7+2.2*big[:,0])*1.6)[:,None]
            c=red*(1+.25*big+.12*g+.10*fib); c=c*(1-f*.85)+fat*(1+.1*g)*f*.85
            m.vertices=p+m.vertex_normals*(.9*f+.25*g*f+.07*fib*(1-f))
        else:
            b=art if k in cor else vein if k in vn else np.array([.15,.055,.085]) if k in("4720","10951") else np.array([.30,.075,.085]) if k=="66326" else ves
            c=np.repeat(b[None],len(p),0)*(1+.18*big+.1*g)
            if k in cor+vn: m.vertices=p+m.vertex_normals*.55
        V.append(np.array(m.vertices)); N.append(np.array(m.vertex_normals)); F.append(np.array(m.faces)); C.append(c)
    o=np.cumsum([0]+[len(v) for v in V])[:-1]
    np.savez("heart",v=np.vstack(V).astype("f4"),n=np.vstack(N).astype("f4"),f=np.vstack([f+q for f,q in zip(F,o)]).astype("i4"),c=np.clip(np.vstack(C),0,1).astype("f4")); print("heart",sum(map(len,F)))
for a in sys.argv[1:]: globals()[a]()
