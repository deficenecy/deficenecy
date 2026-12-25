import sys,numpy as np,mitsuba as mi,time
mi.set_variant("scalar_rgb"); from mitsuba import ScalarTransform4f as X
def shape(name,v,n,f,c,bsdf):
    p=mi.Properties(); p["b"]=mi.load_dict(bsdf)
    m=mi.Mesh(name,len(v),len(f),has_vertex_normals=True,has_vertex_texcoords=False,props=p); m.add_attribute("vertex_color",3,c.ravel())
    q=mi.traverse(m); q["vertex_positions"]=v.ravel(); q["vertex_normals"]=n.ravel(); q["faces"]=f.ravel(); q.update(); return m
def rotz(v,a,c): s,k=np.sin(a),np.cos(a); w=v-c; return np.stack([w[:,0]*k-w[:,1]*s,w[:,0]*s+w[:,1]*k,w[:,2]],1).astype("f4")
B=lambda rough,spec,cc=0.,ccg=.9:{"type":"principled","base_color":{"type":"mesh_attribute","name":"vertex_color"},"roughness":rough,"specular":spec,"clearcoat":cc,"clearcoat_gloss":ccg}
def light(o,r,rgb,t=[0,0,0]): return {"type":"rectangle","to_world":X().look_at(origin=o,target=t,up=[0,0,1])@X().scale(r),"emitter":{"type":"area","radiance":{"type":"rgb","value":rgb}}}
def scene(shapes,dist,h,fov,res,spp,L,tz=0):
    d={"type":"scene","integrator":{"type":"path","max_depth":5,"hide_emitters":True},"sensor":{"type":"perspective","fov":fov,"to_world":X().look_at(origin=[0,-dist,h],target=[0,0,tz],up=[0,0,1]),
      "film":{"type":"hdrfilm","width":res,"height":res,"pixel_format":"rgba","rfilter":{"type":"box"}},"sampler":{"type":"independent","sample_count":spp}}}
    d.update(L); d.update({f"s{i}":s for i,s in enumerate(shapes)}); return mi.load_dict(d)
def out(img,f,ex=1.):
    from PIL import Image
    import pyoidn
    a=np.nan_to_num(np.array(img).astype('f4')); a[...,:3]=.6*pyoidn.denoise(np.ascontiguousarray(a[...,:3]),hdr=True)+.4*a[...,:3]; al=np.clip(a[...,3:4],0,1); c=a[...,:3]/np.maximum(al,1e-3)*ex
    c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14); c=np.clip(c,0,1)**(1/2.2)
    Image.fromarray((np.dstack([c,al])*255+.5).astype("u1"),"RGBA").save(f)
SL=dict(key=light([-330,-420,330],110,[17,15.2,12.6]),rim=light([380,260,220],110,[4,12,9.5]),rim2=light([-380,330,60],80,[5,5.5,6.5]),fill=light([300,-420,-60],160,[.22,.34,.36]))
def skull(a,f,res=360,spp=48,ex=.85):
    c=np.array([-.6,-96,1537]); L=[]
    for n,b in (("bone",B(.55,.35)),("teeth",B(.22,.5,.4))):
        d=np.load(n+".npz"); L.append(shape(n,rotz(d["v"],a,c),rotz(d["n"],a,0),d["f"],d["c"],b))
    out(mi.render(scene(L,900,25,14.6,res,spp,SL,-4)),f,ex)
def beat(v,n,ph):
    """0..1: atria squeeze first, then the ventricles shorten and wring."""
    g=lambda t,c,w:np.exp(-((t-c)/w)**2)
    vs=g(ph,.34,.11)+.35*g(ph,.44,.10); at=g(ph,.16,.06); fill=.25*g(ph,.68,.12)
    ax=np.array([.55,-.42,-.72]); ax/=np.linalg.norm(ax); base=np.array([5,8,18.]); s=(v-base)@ax
    k=np.clip(s/70,0,1)[:,None]; w=np.clip(s/25,0,1)[:,None]; r=v-base-s[:,None]*ax
    th=(.16*vs*k)[:,0]; r2=r*np.cos(th)[:,None]+np.cross(ax,r)*np.sin(th)[:,None]
    o=base+ax*s[:,None]*(1-.075*vs*k+.02*fill*k)+r2*(1-.115*vs*w+.035*fill*w)
    q=np.clip(1-np.abs(s+12)/25,0,1)[:,None]; q=q*np.clip((25-v[:,2:3])/15,0,1); return o-r*q*.05*at+r*np.clip((-s-20)/20,0,1)[:,None]*.035*vs
HL=dict(key=light([-260,-420,330],100,[15,14,13]),rim=light([330,240,160],110,[5,10,8.5]),rim2=light([-330,260,60],80,[6,6,7]),fill=light([260,-400,-90],150,[.45,.55,.55]))
def heart(a,ph,f,res=360,spp=48):
    c=np.array([21,-122,1250.]); d=np.load("heart.npz"); v=beat((d["v"]-c).astype("f8"),None,ph)
    v=rotz(v,a,0); import trimesh; n=trimesh.Trimesh(v,d["f"],process=False).vertex_normals.astype("f4")
    out(mi.render(scene([shape("h",v,n,d["f"],d["c"],B(.30,.55,.9,.95))],700,30,15.2,res,spp,HL,8)),f)
if __name__=="__main__":
    t=time.time()
    import os; os.makedirs("fr",exist_ok=True)
    if sys.argv[1]=="skull":
        N=120
        for i in range(N):
            f=f"fr/s{i:03}.png"
            if not os.path.exists(f): skull(2*np.pi*i/N,f,400,96)
        print("done",time.time()-t)
    if sys.argv[1]=="heart":
        for i in range(26): heart(0,i/26,f"fr/h{i:02}.png",440,96)
        print("done",time.time()-t)
    if sys.argv[1]=="one":
        skull(.25,"s0.png",400,144); print(time.time()-t); heart(0,.1,"h0.png",460,100); print(time.time()-t)
        from PIL import Image
        o=Image.new("RGB",(1320,700),(8,12,16))
        for i,f in enumerate(("s0","h0")): m=Image.open(f+".png"); m.save(f+".webp",quality=62,method=6); m=m.resize((660,660),Image.LANCZOS); o.paste(m,(i*660,20),m)
        o.save("t2.png")
    if sys.argv[1]=="t":
        skull(0,"s0.png",500,48); print(time.time()-t); skull(.8,"s1.png",500,48); heart(0,0,"h0.png",500,48); heart(0,.34,"h1.png",500,48); print(time.time()-t)
        from PIL import Image
        o=Image.new("RGB",(2000,500),(10,14,18))
        for i,f in enumerate(("s0","s1","h0","h1")): m=Image.open(f+".png"); o.paste(m,(i*500,0),m)
        o.save("t.png")
