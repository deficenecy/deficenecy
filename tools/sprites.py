"""Turns the rendered frames (tools/render, from the BodyParts3D STL meshes listed in sk.txt and ht.txt) into soft, faded film sprites: tools/skull.webp and tools/heart.webp.
Run: python3 tools/sprites.py <folder with s000.png.. and h00.png..>"""
import glob, os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
HERE = os.path.dirname(os.path.abspath(__file__))

def film(f, size, blur, sat):
    im = Image.open(f).convert("RGBA").resize((size, size), Image.LANCZOS)
    a = np.asarray(im).astype("f4")/255
    pre = np.dstack([a[..., :3]*a[..., 3:], a[..., 3]])                    # premultiplied, so edges blur clean
    g = lambda x, r: gaussian_filter(x, (r, r, 0))
    s = g(pre, blur); s[..., 0] = np.roll(s[..., 0], 1, 1); s[..., 2] = np.roll(s[..., 2], -1, 1)   # slight colour drift
    hot = np.clip(pre[..., :3]-.42, 0, 1); glow = g(hot, size/38)*np.array([1., .62, .42])          # halation
    al = np.clip(s[..., 3:], 0, 1); c = s[..., :3]/np.maximum(al, 1e-3)
    l = (c@np.array([.3, .59, .11]))[..., None]; c = l+(c-l)*sat
    c = c*np.array([1.03, .99, .90]); c = .045+c*.86; c = c+(c-.42)*.06
    out = np.clip(c+glow*1.25/np.maximum(al, .35), 0, 1)
    ga = np.clip(al+glow.max(2, keepdims=True)*.5*(1-al), 0, 1)
    return Image.fromarray((np.dstack([out, ga])*255+.5).astype("u1"))

def sheet(files, name, cols, size, blur, sat, q):
    o = Image.new("RGBA", (cols*size, -(-len(files)//cols)*size))
    for i, f in enumerate(files): o.paste(film(f, size, blur, sat), (i % cols*size, i//cols*size))
    o.save(os.path.join(HERE, name), quality=q, method=6); print(name, o.size, len(files), os.path.getsize(os.path.join(HERE, name))//1024, "KB")

if __name__ == "__main__":
    d = sys.argv[1]
    if "heart" in sys.argv or len(sys.argv) == 2: sheet(sorted(glob.glob(d+"/h*.png")), "heart.webp", 13, 360, 1.15, .74, 60)
    if "skull" in sys.argv or len(sys.argv) == 2: sheet(sorted(glob.glob(d+"/s*.png")), "skull.webp", 10, 340, 1.15, .55, 64)
