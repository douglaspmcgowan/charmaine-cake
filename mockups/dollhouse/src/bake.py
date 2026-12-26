"""Turns raw renders into site images. usage: bake.py renderdir uidir"""
import sys, os, glob, json, numpy as np
from PIL import Image
from swoops import *
HERE = os.path.dirname(os.path.abspath(__file__))
R, U = sys.argv[1:3]; O = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../img/"); os.makedirs(O, exist_ok=True)
J = O + "depth.json"; rng = json.load(open(J)) if os.path.exists(J) else {}
def avg(fs): a = [np.asarray(Image.open(f).convert("RGBA"), np.float32) for f in fs]; return np.mean(a, 0)
def save(a, n, q=86): Image.fromarray(np.clip(a + .5, 0, 255).astype(np.uint8)).save(O + n + ".webp", quality=q, method=5)
def bleed(a, n=14):
    """push colour out past the cut-out so edges stay clean when scaled"""
    c = a[..., :3].copy(); m = a[..., 3] > 200
    for _ in range(n):
        for d in ((0, 1), (0, -1), (1, 1), (1, -1)):
            s, k = np.roll(c, d[1], d[0]), np.roll(m, d[1], d[0]) & ~m; c[k] = s[k]; m = m | k
    return np.dstack([c, a[..., 3]])
def depth(f, name, w):
    d = np.load(f); h = round(d.shape[0] * w / d.shape[1]); yi = ((np.arange(h) + .5) * d.shape[0] / h).astype(int); xi = ((np.arange(w) + .5) * d.shape[1] / w).astype(int); d = d[yi][:, xi]
    e = np.pad(np.where(d > .01, d, 99), 1, mode="edge"); near = np.min([np.roll(e, (a, b), (0, 1)) for a in (-1, 0, 1) for b in (-1, 0, 1)], 0)[1:-1, 1:-1]; d = np.where(near < 98, near, 0)      # grow near things by one step, so smears fall on the background
    ok = d > .01; lo, hi = float(d[ok].min()) if ok.any() else 0, float(d.max()); 
    if not ok.all(): lo = 0.
    q = np.round((d - lo) / (hi - lo) * 65535).clip(0, 65535).astype(np.uint16); Image.fromarray(np.dstack([q >> 8, q & 255, q * 0]).astype(np.uint8)).save(O + name + "-depth.png", optimize=True); rng[name] = [lo, hi]
for n, gw in [("master", 600), ("front", 290)] + [(f"room{k}", 360) for k in range(7)]:
    fs = sorted(glob.glob(f"{R}/{n}.[0-9].png"))
    if not fs: print("missing", n); continue
    a = avg(fs)
    if n == "master" and a.shape[1] > 1000:                       # far wall of spread buttercream, softly out of focus
        h, w = a.shape[:2]; d = np.load(f"{R}/{n}.npy"); m = np.asarray(Image.fromarray(((d > 13.5)*255).astype(np.uint8)).resize((w, h), Image.BILINEAR), np.float32)/255; y, x = np.mgrid[:h, :w]
        H = swoops(h, w+(w % 2), 210, seed=11); b = shade(H, (150, 52, 78), .13, .10); b = np.dstack([blur(b[..., i], 2.6) for i in range(3)])[:, :w]; r = np.hypot((x/w-.36)/.62, (y/h-.18)/.95); b *= (1.05-.74*np.clip(r, 0, 1)**1.3)[..., None]; b *= (1-.45*np.exp(-np.clip(690-y, 0, 999)/70.))[..., None]
        a[..., :3] = a[..., :3]*(1-m[..., None])+b*m[..., None]
    if n == "room0" and a.shape[1] == 960:                        # the attic wallpaper stops short on the left, so borrow the right side
        d = np.load(f"{R}/{n}.npy"); y, x = np.mgrid[:300, :480]; k = (d > 4.4) & (y > 125) & (y < 205) & (x > 50) & (x < 130); k = blur(np.pad(k.astype(float), 0), 1.2) > .08; d = np.where(k, d[:, ::-1], d); np.save(f"{U}/room0-fixed.npy", d)
        kk = np.clip(blur(np.kron(k, np.ones((2, 2))).astype(float), 1.5)*1.6, 0, 1)[..., None]; a = a*(1-kk)+a[:, ::-1]*kk
    if n[:4] == "room" and a.shape[1] > 900:                      # what little of the far wall shows past the house: the same cream, far out of focus
        h, w = a.shape[:2]; d = np.load(f"{U}/room0-fixed.npy" if n == "room0" else f"{R}/{n}.npy"); m = np.asarray(Image.fromarray(((d > 4.4)*255).astype(np.uint8)).resize((w, h), Image.BILINEAR), np.float32)[..., None]/255; a[..., :3] = a[..., :3]*(1-m)+np.array([112, 38, 60])*(1.05-.35*np.linspace(0, 1, h)[:, None, None])*m
    if n == "front" and a.shape[0] == 1500:                       # clear poured sugar over the door, where the chocolate poked through
        y, x = np.mgrid[:1500, :870]; k = (np.hypot(x-434, y-1194) < 74) & (y < 1190) & (a[..., :3].max(-1) < 120); g = np.array([243, 186, 122])*(1-.12*((y-1120)/75))[..., None]; k = np.clip(blur(k.astype(float), 2.2)*4, 0, 1)[..., None]; a[..., :3] = a[..., :3]*(1-k)+g*k
    save(bleed(a) if n == "front" else a[..., :3], n, 88); depth(f"{U}/room0-fixed.npy" if n == "room0" else f"{R}/{n}.npy", n, gw); print(n, a.shape, len(fs))
fs = sorted(glob.glob(f"{R}/back.[0-9].png"));  fs and save(bleed(avg(fs)), "back")
p = f"{U}/tile.png"
if os.path.exists(p):
    save(bleed(avg([p])), "tile", 90); depth(f"{U}/tiled.npy", "tile", 291)
    for n in ("side", "cut"): save(avg([f"{U}/{n}.png"])[..., :3], n, 88)
for n in ["btn-ivory", "btn-rasp", "ck-back", "ck-next", "ck-close", "ck-list", "plaque", "tag", "wafer", "rope", "knife"]:
    p = f"{U}/{n}.png"
    if os.path.exists(p):
        a = avg([p]); h, w = a.shape[:2]; y, x = np.mgrid[:h, :w]; m = np.minimum(h-1-y, w-1-x if n not in ("wafer", "rope") else 99); a[..., 3] *= np.where(a[..., :3].max(-1) < 60, np.clip(m/14, 0, 1), 1)      # shadows end softly
        if n == "knife": k = np.clip((y-200)/12, 0, 1)*(np.abs(a[..., 0]-a[..., 2]) < 30)*(a[..., 3] > 200); u = x/w; a[..., :3] *= (1+k*(.18+.42*np.exp(-((u-.40-.0004*(y-200))/.09)**2)-.25*np.clip(u-.6, 0, 1)))[..., None]
        save(a, n, 88)
save(shade(swoops(800, 800, 170, seed=5), (246, 176, 188), .16, .16), "ground", 84)
for n in ("edge",):
    p = f"{U}/{n}.png"
    if os.path.exists(p): save(avg([p])[..., :3], n, 82)
json.dump(rng, open(J, "w")); print(sum(os.path.getsize(f) for f in glob.glob(O + "*")) // 1024, "KB")
