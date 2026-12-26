"""Raw renders to web pictures: colour, soft shadow edges, crops, WebP.  python post.py rawdir [names]"""
import sys, os, glob
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
RAW = sys.argv[1]; only = sys.argv[2:]
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../assets")


def load(n, sat=1.22, gain=1.05):
    im = np.asarray(Image.open(f"{RAW}/{n}.png").convert("RGBA")).astype(float) / 255; c, a = im[..., :3], im[..., 3:]
    y = (c * [.2126, .7152, .0722]).sum(-1, keepdims=True); d = np.clip((.10 - c.max(-1, keepdims=True)) / .08, 0, 1) * (a < .97)
    c = np.clip((y + (c - y) * sat) * gain, 0, 1) * np.array([1.012, 1.0, .97]); c = c * (1 - d) + np.array([.16, .06, .04]) * d; a = a * (1 - .12 * d); a = np.where(a < .02, 0, a); return np.clip(np.dstack([c, a]), 0, 1)


def lift(a):
    """the cut cake is solid, so light sinks further into it; bring the pale icing back level, leave the chocolate"""
    a = a.copy(); c = a[..., :3]; l = np.interp(c, (0, .05, .13, .2, .28, .36, .44, .51, .59, .67, .75, .82, 1), (0, .07, .20, .32, .45, .56, .66, .74, .80, .86, .905, .945, 1)); y = l.mean(-1, keepdims=True); a[..., :3] = np.clip(y + (l - y) * 1.12, 0, 1); return a


def terms(c): r, g, b = c[..., 0], c[..., 1], c[..., 2]; return np.stack([np.ones_like(r), r, g, b, r * r, g * g, b * b, r * g, r * b, g * b], -1)
def match(whole, cut):
    """learn, from the half the knife never touches, the colour each icing has on the whole cake; sponge keeps its own"""
    n = cut.shape[1] // 2 - 8; ok = (whole[:, :n, 3] > .98) & (cut[:, :n, 3] > .98); M = np.linalg.lstsq(terms(cut[:, :n][ok]), whole[:, :n][ok][:, :3], rcond=None)[0]
    def f(a, hollow=0):
        top = np.full(a.shape[1], .42); top[a.shape[1] // 2 - 8:a.shape[1] // 2 - 8 + hollow] = .74      # the shaded walls of the cut are sponge too
        r, g, b = a[..., 0], a[..., 1], a[..., 2]; h = (r - g) / (r - b + .02); crumb = np.clip((r - b - .12) / .10, 0, 1) * np.clip((top[None] - h) / .08, 0, 1); k = ndi.gaussian_filter(1 - crumb, 1.2)[..., None]
        a = a.copy(); a[..., :3] = np.clip(a[..., :3] * (1 - k) + (terms(a[..., :3]) @ M) * k, 0, 1); return a
    return f


def fade(a, m=.07, sides="lrtb"):
    h, w = a.shape[:2]; x, y = np.arange(w) / (w * m), np.arange(h) / (h * m); k = np.ones((h, w)); s = lambda v: np.clip(v, 0, 1) ** 2 * (3 - 2 * np.clip(v, 0, 1))
    if "l" in sides: k *= s(x)[None]
    if "r" in sides: k *= s(x[::-1])[None]
    if "t" in sides: k *= s(y)[:, None]
    if "b" in sides: k *= s(y[::-1])[:, None]
    solid = np.clip((a[..., 3] - .9) / .08, 0, 1); a = a.copy(); a[..., 3] *= k * (1 - solid) + solid; return a


def save(n, a, q=86, alpha=True, size=None):
    im = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8), "RGBA"); im = im if alpha else im.convert("RGB")
    if size: im = im.resize(size, Image.LANCZOS)
    im.save(f"{A}/{n}.webp", quality=q, method=6, alpha_quality=90); print(n, im.size, os.path.getsize(f"{A}/{n}.webp") // 1024, "KB")


def seam(a, m=2, n=60):
    """close the join of a repeating strip: level the two ends, then rebuild the few columns at the edge"""
    a = a.copy(); d = ndi.gaussian_filter1d(a[:, -m - 6:-m].mean(1) - a[:, m:m + 6].mean(1), 5, axis=0) / 2; k = (np.linspace(1, 0, n) ** 1.5)[None, :, None]; a[:, :n] += d[:, None] * k; a[:, -n:] -= d[:, None] * k[:, ::-1]
    l, r = a[:, -m - 1].copy(), a[:, m].copy()
    for i in range(2 * m): t = (i + 1) / (2 * m + 1); a[:, (i - m) % a.shape[1]] = l * (1 - t) + r * t
    return np.clip(a, 0, 1)


def trim(a, p=6): ys, xs = np.where(a[..., 3] > .5); return a[max(0, ys.min() - p):ys.max() + p, max(0, xs.min() - p):xs.max() + p]
def pleat(a, k):
    """stretched flat, the fondant faces the light and loses its folds; deepen it so the shut curtain matches the gathered one"""
    a = a.copy(); c = a[..., :3]; m = ndi.gaussian_filter(np.clip((c[..., 1] - c[..., 2] - .10) / .10, 0, 1), 1)[..., None] * k; y = c.mean(-1); fold = np.clip(y / np.maximum(ndi.gaussian_filter(y, (30, 26)), .05), .5, 1.4)[..., None]
    a[..., :3] = c * (1 - m) + np.clip(c ** 1.38 * fold ** 1.5, 0, 1) * m; return a


def curtain():
    f = [pleat(load(f"curtain_{i:02d}", 1.2, 1.04), max(0, 1 - i / 10)) for i in range(20)]
    for s in range(4): save(f"curtain-{s}", np.vstack(f[s * 5:s * 5 + 5]), 80)
def backs():
    for o in ("birthday", "christening", "wedding", "shower"):
        a = load("back_" + o, 1.30, 1.06); a[..., 3] = 1; a[..., :3] = ndi.gaussian_filter(a[..., :3], (.7, .7, 0)); save("back-" + o, a, 82, False)
def cakes():
    for o in ("birthday", "christening", "wedding", "shower"): save("cake-" + o, fade(load("cake_" + o)))
    whole, cut = load("cake_birthday"), lift(load("cut_cake")); f = match(whole, cut); c = f(cut, 122); w = c.shape[1]; k = np.clip((w / 2 - 6 - np.arange(w)) / 8, 0, 1)[None, :, None]
    save("cut-cake", fade(whole * k + c * (1 - k))); save("slices", np.hstack([fade(f(lift(load(f"slice_{i}"))), .10) for i in range(8)]), 84)
def flats():
    for o in ("tent", "balloons", "chapel", "cloud", "topiary", "airship", "stars"): save("flat-" + o, fade(load("flat_" + o, 1.25)))
def titles():
    for o in ("birthday", "christening", "wedding", "shower", "other"): save("title-" + o, load("title_" + o))
def arch():
    v = load("valance"); v = np.vstack([seam(v, 4)[:-70], seam(v)[-70:]]); v[:3] = 0; save("valance", v)      # an empty top edge, or it shows as a hairline under the pearls
    save("column", load("column")); save("front", seam(load("front", 1.18))); save("balcony", seam(load("balcony"))); a = load("floor", 1.25, 1.03); a[..., 3] = 1; save("floor", a, 82, False); a = load("quilt", 1.15, 1.0); a[..., 3] = 1; save("quilt", a, 84, False)
def frame():
    f = load("frame"); save("frame", f); w = f[270 - 183:270 + 183, 248 - 183:248 + 183].copy(); w[40:-40, 40:-40] = 0; save("piping", w); save("logo", fade(load("logo"), .04)); r = load("ropes"); r[:, round(.8 * 130):round(2.5 * 130)] = 0; save("ropes", r[: round(130 * .98)])
def ui():
    a = load("controls", 1.2, 1.05); c = lambda x0, x1, y0, y1: fade(a[round((2.55 - y1) * 180):round((2.55 - y0) * 180), round((x0 + 4.5) * 180):round((x1 + 4.5) * 180)], .05)
    for n, x in (("ticket", -3.1), ("ticket-choc", 0), ("ticket-green", 3.1)): save("ui-" + n, c(x - 1.36, x + 1.36, 1.50, 2.50), size=(360, 132))
    save("ui-well", c(-4.43, -1.77, .40, 1.30), size=(360, 122))
    for n, x in (("left", -1.0), ("right", .2)): save("ui-" + n, c(x - .57, x + .57, .27, 1.41), size=(168, 168))
    for n, b in (("cherry", (2.05, 2.85, .45, 1.25)), ("pearl", (2.93, 3.37, .62, 1.06)), ("rosette", (3.52, 4.40, .40, 1.28)), ("rose", (.97, 1.85, .40, 1.28))): save("ui-" + n, fade(c(*b), .24))
    W = {n: c(x0, x1, -.84, .16) for n, x0, x1 in (("stage", -4.3, -2.1), ("gallery", -2.05, -.35), ("order", -.25, 2.5))}
    for n, w in W.items(): solid = np.clip((w[..., 3] - .8) / .15, 0, 1); w[..., 3] *= .4 + .6 * solid; xs = np.where(w[..., 3].max(0) > .9)[0]; w[..., :3] = np.clip(w[..., :3] * 1.15, 0, 1); save("nav-" + n, w[24:156, max(0, xs.min() - 8):xs.max() + 8])
    save("wafer", load("wafer", 1.2, 1.05), 88)


if __name__ == "__main__":
    for f in (curtain, backs, cakes, flats, titles, arch, frame, ui):
        if only and f.__name__ not in only: continue
        try: f()
        except FileNotFoundError as e: print("missing", e.filename)
