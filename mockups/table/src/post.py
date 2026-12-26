"""Raw renders to web pictures: a little more colour, warm shadows, crops, WebP.  python post.py rawdir scale"""
import sys, os
import numpy as np
from PIL import Image
RAW, K = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 1; only = sys.argv[3:]
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../assets"); os.makedirs(A + "/ui", exist_ok=True)


def load(n, sat=1.18, gain=1.03):
    im = np.asarray(Image.open(f"{RAW}/{n}.png").convert("RGBA")).astype(float) / 255; c, a = im[..., :3], im[..., 3:]
    y = (c * [.2126, .7152, .0722]).sum(-1, keepdims=True); d = np.clip((.10 - c.max(-1, keepdims=True)) / .08, 0, 1) * (a < .97)
    c = np.clip((y + (c - y) * sat) * gain, 0, 1) * np.array([1.012, 1.0, .972]); c = c * (1 - d) + np.array([.20, .03, .07]) * d; a = a * (1 - .12 * d); a = np.where(a < .02, 0, a); return np.clip(np.dstack([c, a]), 0, 1)


def lift(a):
    """the cut cake is solid, so light sinks further into it; this curve, measured against the whole cake, brings the icing back level"""
    a = a.copy(); a[..., :3] = np.interp(a[..., :3], (0, .05, .13, .2, .28, .36, .44, .51, .59, .67, .75, .82, 1), (0, .14, .30, .42, .55, .64, .715, .77, .82, .87, .91, .945, 1)); y = a[..., :3].mean(-1, keepdims=True); a[..., :3] = np.clip(y + (a[..., :3] - y) * 1.22, 0, 1); return a


def fade(a, m=.07, sides="lrtb"):
    """shadows die away before the picture ends"""
    h, w = a.shape[:2]; x, y = np.arange(w) / (w * m), np.arange(h) / (h * m); k = np.ones((h, w)); s = lambda v: np.clip(v, 0, 1) ** 2 * (3 - 2 * np.clip(v, 0, 1))
    if "l" in sides: k *= s(x)[None]
    if "r" in sides: k *= s(x[::-1])[None]
    if "t" in sides: k *= s(y)[:, None]
    if "b" in sides: k *= s(y[::-1])[:, None]
    solid = np.clip((a[..., 3] - .9) / .08, 0, 1); a = a.copy(); a[..., 3] *= k * (1 - solid) + solid; return a


def save(n, a, q=86, alpha=True, size=None):
    im = Image.fromarray((a * 255 + .5).astype(np.uint8), "RGBA"); im = im if alpha else im.convert("RGB")
    if size: im = im.resize(size, Image.LANCZOS)
    im.save(f"{A}/{n}.webp", quality=q, method=6, alpha_quality=90); print(n, im.size, os.path.getsize(f"{A}/{n}.webp") // 1024, "KB")


def box(a, x0, x1, y0, y1, ppu, X, Y): p = ppu * K; return a[max(0, round((Y - y1) * p)):round((Y - y0) * p), max(0, round((x0 - X) * p)):round((x1 - X) * p)]


def table(o): h = [load(f"table_{o}_{i}", 1.14) for i in (0, 1)]; save(f"table-{o}", np.hstack(h), 84)
def wall(o):
    from scipy import ndimage as ndi
    a = load(f"wall_{o}"); a[..., 3] = 1; a[..., :3] = ndi.gaussian_filter(a[..., :3], (3 * K, 3 * K, 0), mode=("nearest", "wrap", "nearest")); save(f"wall-{o}", a, 80, False)
def one(n, out=None, **k): save(out or n.replace("_", "-"), fade(load(n), **k))
def slices(): f = [fade(lift(load(f"slice_{i}")), .10) for i in range(8)]; save("slices", np.hstack(f), 84)
def treats():
    a, b = load("treats_a"), load("treats_b"); X = [("cups", a, -1.45, 1.45, -1.45), ("tower", a, 1.85, 4.35, -1.45), ("sticks", b, 4.75, 7.0, 4.75), ("almonds", b, 7.0, 9.35, 4.75)]
    for n, s, x0, x1, o in X: save("treats-" + n, fade(box(s, x0, x1, -.70, 3.05, 125, o, 3.05), .10))
def ui():
    a = load("ui", 1.2, 1.05); c = lambda x0, x1, y0, y1: fade(box(a, x0, x1, y0, y1, 190, -4.5, 2.55), .05)
    for n, x in (("btn", -3.1), ("btn-rasp", 0)): 
        b = c(x - 1.36, x + 1.36, 1.50, 2.50)
        if n == "btn-rasp": r = np.clip((b[..., 0] - b[..., 1] * 2.2) / .25, 0, 1)[..., None]; b[..., :3] *= 1 - r * np.array([.30, .30, .10])
        save("ui/" + n, b, size=(360, 132))
    save("ui/well", c(-4.43, -1.77, .40, 1.30), size=(360, 122))
    for n, x in (("left", -1.0), ("right", .2), ("close", 1.4)): save("ui/" + n, c(x - .57, x + .57, .27, 1.41), size=(168, 168))
    [save("ui/" + n, fade(c(*b), .24)) for n, b in (("cherry", (2.12, 2.92, .45, 1.25)), ("pearl", (2.93, 3.37, .62, 1.06)), ("rosette", (3.52, 4.40, .40, 1.28)))]
    W = {n: c(x0, x1, -.88, .10) for n, x0, x1 in (("logo", -4.35, -1.25), ("nav-table", -1.22, .53), ("nav-gallery", .55, 1.95), ("nav-order", 2.0, 4.2))}; p = round(10 * K); Y = np.where(np.any([w[..., 3].max(1) * (w[..., 3] > .9).any(1) > .9 for n, w in W.items() if n != "logo"], 0))[0]
    for n, w in W.items():
        solid = np.clip((w[..., 3] - .8) / .15, 0, 1); w[..., 3] *= .42 + .58 * solid; ys, xs = np.where(w[..., 3] > .9); ys = ys if n == "logo" else Y
        if n != "logo": w[..., :3] = np.clip(w[..., :3] * 1.25, 0, 1)
        save("ui/" + n, w[max(0, ys.min() - p):ys.max() + p, max(0, xs.min() - p):xs.max() + p])
def slab(): a = load("slab", 1.2, 1.05); h = a.shape[0]; save("ui/slab", a, 88, size=(624, 624))
def pelmet(): a = load("pelmet", 1.18, 1.05); save("pelmet", fade(a, .42, "b"))
def fondant():
    """a repeating sheet of rolled fondant, neutral, for tinting in the page"""
    from scipy import ndimage as ndi
    r = np.random.default_rng(3).standard_normal((560, 560)); z = sum(k * (lambda q: q / q.std())(ndi.gaussian_filter(r, s, mode="wrap")) for k, s in ((1, (56, 80)), (.10, (20, 34))))
    gx, gy = np.gradient(z)[1], np.gradient(z)[0]; v = np.clip(.965 + 1.0 * (gx + gy), 0, 1); save("ui/fondant", np.dstack([v, v, v, np.ones_like(v)]), 82, False)
def rope():
    a = load("slab", 1.15); p = a.shape[0] / 4.8; s = a[round(.9 * p):round(3.0 * p), round(.06 * p):round(.42 * p)]; save("ui/rope-v", s, size=(52, 300))


if __name__ == "__main__":
    jobs = [("table", o) for o in ("birthday", "christening", "wedding", "shower")] + [("wall", o) for o in ("birthday", "christening", "wedding", "shower")]
    jobs += [("one", f"{k}_{o}") for k in ("card", "sign", "cake") for o in ("birthday", "christening", "wedding", "shower")] + [("one", n) for n in ("cake_heart", "empty", "joint", "knife")]
    for f, a in jobs:
        if only and a not in only and f not in only: continue
        try: globals()[f](a)
        except FileNotFoundError as e: print("missing", a)
    for f in ("slices", "treats", "ui", "slab", "pelmet", "fondant", "rope", "cut"):
        if only and f not in only: continue
        try: save("cut-cake", fade(lift(load("cut_cake")))) if f == "cut" else globals()[f]()
        except FileNotFoundError: print("missing", f)
