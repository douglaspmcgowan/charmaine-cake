"""Raw renders to web pictures: a little more colour, joins, crops, WebP.  python post.py rawdir [names]"""
import sys, os, glob
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
RAW = sys.argv[1]; only = sys.argv[2:]
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../assets"); os.makedirs(A + "/ui", exist_ok=True)


def read(n): return np.asarray(Image.open(n).convert("RGBA")).astype(float) / 255
def grade(im, sat=1.14, gain=1.0):
    c, a = im[..., :3], im[..., 3:]; y = (c * [.2126, .7152, .0722]).sum(-1, keepdims=True); c = np.clip((y + (c - y) * sat) * gain, 0, 1) * np.array([1.0, .995, .975]); return np.clip(np.dstack([c, np.where(a < .015, 0, a)]), 0, 1)


def load(n, **k):
    """strips run from the bottom up and share 3% either side of each join"""
    if os.path.exists(f"{RAW}/{n}~0.png"):
        T = [read(f) for f in sorted(glob.glob(f"{RAW}/{n}~*.png"))]; w = T[0].shape[1]; N = len(T); H = w; out = np.zeros((H, w, 4)); wt = np.zeros((H, 1, 1))
        for i, t in enumerate(T):
            h = t.shape[0]; top = H - h if i == 0 else 0 if i == N - 1 else round(H * (1 - min(1, (i + 1) / N + .03))); r = np.ones(h); m = round(H * .05); s = np.linspace(.02, 1, m)
            if i < N - 1: r[:m] = s
            if i: r[-m:] = s[::-1]
            r = r[:, None, None]; e = min(H, top + h); out[top:e] += t[:e - top] * r[:e - top]; wt[top:e] += r[:e - top]
        im = out / np.maximum(wt, 1e-6)
    else: im = read(f"{RAW}/{n}.png")
    return grade(im, **k)


def fade(a, m=.06, sides="lrb"):
    """shadows die away before the picture ends; solid things keep their edge"""
    h, w = a.shape[:2]; x, y = np.arange(w) / (w * m), np.arange(h) / (h * m); k = np.ones((h, w)); s = lambda v: np.clip(v, 0, 1) ** 2 * (3 - 2 * np.clip(v, 0, 1))
    if "l" in sides: k *= s(x)[None]
    if "r" in sides: k *= s(x[::-1])[None]
    if "t" in sides: k *= s(y)[:, None]
    if "b" in sides: k *= s(y[::-1])[:, None]
    solid = np.clip((a[..., 3] - .9) / .08, 0, 1); a = a.copy(); a[..., 3] *= k * (1 - solid) + solid; return a


def save(n, a, q=84, alpha=True, size=None):
    im = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8), "RGBA"); im = im if alpha else im.convert("RGB")
    if size: im = im.resize(size, Image.LANCZOS)
    im.save(f"{A}/{n}.webp", quality=q, method=6, alpha_quality=90); print(n, im.size, os.path.getsize(f"{A}/{n}.webp") // 1024, "KB")


def shell(n):
    """under a plinth or behind a frame the camera saw black; the icing round it is carried in, a little darker, as a contact shadow"""
    a = load(n); k = a.shape[0] / 672; v = ndi.gaussian_filter(a[..., :3].max(-1), .8 * k); solid = a[..., 3] > .5; hole = ndi.binary_opening((v < .035) & solid, iterations=max(1, round(1.5 * k))); lab, m = ndi.label(hole); big = np.bincount(lab.ravel()) > 60 * k * k; big[0] = False; hole = ndi.binary_propagation(big[lab], mask=(v < (.07 if n.startswith("order") else .17)) & solid & ndi.binary_dilation(big[lab], iterations=round(30 * k))); hole = ndi.binary_dilation(hole, iterations=round(8 * k)) & (a[..., 3] > .5)
    if not hole.any(): return a
    ok = ~hole & (a[..., 3] > .9); c = a[..., :3]; out = np.zeros_like(c); w = np.zeros(c.shape[:2])
    for s in (2, 5, 12, 30, 70):
        f = 1000. ** -np.log2(s); W = ndi.gaussian_filter(ok.astype(float), s * k); w += W * f
        for j in range(3): out[..., j] += ndi.gaussian_filter(c[..., j] * ok, s * k) * f
    out /= np.maximum(w, 1e-30)[..., None]; d = ndi.distance_transform_edt(hole)[..., None] / k; e = np.clip(d / 4, 0, 1); a[..., :3] = c * (1 - e) + out * e * (1 - .34 * np.clip((d - 3) / 16, 0, 1)); return a


def want(n): return not only or any(o in n for o in only)
def ui():
    a = load("ui", sat=1.2, gain=1.05); K = a.shape[1] / 9 / 190; c = lambda x0, x1, y0, y1: fade(a[max(0, round((2.55 - y1) * 190 * K)):round((2.55 - y0) * 190 * K), max(0, round((x0 + 4.5) * 190 * K)):round((x1 + 4.5) * 190 * K)], .05, "lrtb")
    for n, x in (("btn", -3.1), ("btn-green", 0)): b = c(x - 1.36, x + 1.36, 1.50, 2.50); g = np.clip((b[..., 1] - b[..., 0]) / .12, 0, 1)[..., None]; b[..., :3] *= 1 - .24 * g; save("ui/" + n, b, size=(360, 132))
    save("ui/well", c(1.77, 4.43, 1.55, 2.45), size=(360, 122))
    for n, x in (("left", -3.8), ("right", -2.6)): save("ui/" + n, c(x - .57, x + .57, .28, 1.42), size=(168, 168))
    save("ui/gold", fade(c(-1.52, -.88, .53, 1.17), .2, "lrtb"), size=(96, 96))
    for n, x0, x1 in (("logo", -4.4, -1.24), ("nav-rooms", -1.22, .62), ("nav-gallery", .80, 2.10), ("nav-order", 2.25, 4.40)):
        w = c(x0, x1, -.88, .08 if n == "logo" else -.17); solid = np.clip((w[..., 3] - .8) / .15, 0, 1); w[..., 3] *= .45 + .55 * solid
        if n != "logo": w[..., :3] = np.clip(w[..., :3] * 1.12, 0, 1)
        xs = np.where((w[..., 3] > .9).any(0))[0]; w = w[:, max(0, xs[0] - 6):xs[-1] + 7]; save("ui/" + n, w, 88)


def pelmet():
    """the board is cut to follow the hanging icing"""
    a = load("pelmet"); h, w = a.shape[:2]; p = w / 8; x = (np.arange(w) % p - p / 2) / (p / 2); low = h * (.70 + .30 * (1 - x ** 2)); y = np.arange(h)[:, None]; a[..., 3] *= np.clip((low[None] - y) / 1.5, 0, 1); save("pelmet", a, 86)


if __name__ == "__main__":
    has = lambda n: os.path.exists(f"{RAW}/{n}.png") or os.path.exists(f"{RAW}/{n}~0.png")
    for o in ("foyer", "birthday", "christening", "wedding", "shower", "order"):
        for i in (0, 1):
            if want(f"room-{o}-{i}") and has(f"{o}_{i}"): save(f"room-{o}-{i}", shell(f"{o}_{i}"), 80)
        if want(f"cake-{o}") and has(f"cake_{o}"): save(f"cake-{o}", fade(load(f"cake_{o}")), 84)
        if want(f"frame-{o}") and has(f"frame_{o}") and o not in ("foyer", "order"): save(f"frame-{o}", fade(load(f"frame_{o}"), .05, "lrtb"), 84)
    if want("rope") and has("rope"): save("rope", fade(load("rope")))
    if want("urn-cut") and has("urn_cut"): save("urn-cut", fade(load("urn_cut")))
    if want("urn-slices") and has("urn_slice_7"):
        f = [fade(load(f"urn_slice_{i}"), .05) for i in range(8)]; h = min(x.shape[0] for x in f); w = min(x.shape[1] for x in f); f = [x[:h, :w] for x in f]; save("urn-slices", np.vstack([np.hstack(f[:4]), np.hstack(f[4:])]), 82)
    if want("ui") and has("ui"): ui()
    if want("biscuit") and has("biscuit"): 
        a = fade(load("biscuit", sat=1.1), .02, "lrtb"); m = a[90:534, 90:534, :3].mean((0, 1)); e = np.minimum(np.arange(624), np.arange(624)[::-1]); k = np.clip((np.minimum(e[:, None], e[None]) - 72) / 4, 0, 1)[..., None]; a[..., :3] = a[..., :3] * (1 - k) + m * k; save("ui/biscuit", a, 86)
    if want("pelmet") and has("pelmet"): pelmet()
    if want("foot") and has("foot"): 
        a = load("foot"); b = a[..., 3] < .97; w = a.shape[1]
        for j in list(range(7)) + list(range(w - 7, w)): a[b[:, j], j] = a[b[:, j], 7 if j < 7 else w - 8]
        save("foot", a, 84)
