"""Turn renders into an oil painting or an ink-and-watercolour plate.
usage: drawn.py oil base.png out.png | drawn.py ink base.png normal.png albedo.png out.png"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as ndi
rng = np.random.default_rng(2)
G = lambda a, s: ndi.gaussian_filter(a, (s, s, 0) if a.ndim == 3 else s)
def load(p, k=2):
    i = Image.open(p).convert("RGB"); return np.asarray(i.resize((i.width*k, i.height*k), Image.LANCZOS), np.float32) / 255
def save(a, p): Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(p)
def nz(shape, s, seed=0): n = ndi.gaussian_filter(np.random.default_rng(seed).standard_normal(shape), s, mode="wrap"); return n / n.std()

def oil(src, out, im=None, sizes=((44, 20, 0, 4.2), (24, 12, .035, 4.0), (12, 7, .05, 3.6), (6, 4, .065, 3.2), (3.2, 2.6, .09, 3.2)), sat=1.35, relief=.30):
    im = load(src) if im is None else im; h, w, _ = im.shape
    lum = im @ [.3, .59, .11]
    mean = lum[..., None]; ref = mean + (im - mean) * sat                     # painter's saturation
    cool = np.clip(.52 - lum, 0, .5)[..., None]; ref = ref + cool * np.array([-.05, .02, .20]) # blue in the shadows
    ref = np.clip(ref, 0, 1)
    can = np.ones_like(im) * [.86, .62, .50]; hgt = np.zeros((h, w))
    for size, step, thr, ln in sizes:
        r = G(ref, size * .32); gl = G(lum, size * .35 + 1); gy, gx = np.gradient(gl)
        s = size * .7 + 2; a, b, c = (ndi.gaussian_filter(q, s) for q in (gx*gx, gx*gy, gy*gy)); th = .5 * np.arctan2(2*b, a - c) + np.pi/2
        err = G(np.abs(can - r).sum(-1), size * .3)
        ys, xs = np.mgrid[step//2 if step > 1 else 0:h:step, 0:w:step]; pts = np.c_[ys.ravel(), xs.ravel()] + rng.normal(0, step*.35, (ys.size, 2)); rng.shuffle(pts)
        for y, x in pts:
            iy, ix = int(y), int(x)
            if not (0 <= iy < h and 0 <= ix < w) or err[iy, ix] < thr * 3: continue
            t = th[iy, ix] + rng.normal(0, .12); L, W = size * ln * .5 * rng.uniform(.6, 1.2), size * .5; R = int(L + W) + 1
            y0, y1, x0, x1 = max(iy-R, 0), min(iy+R+1, h), max(ix-R, 0), min(ix+R+1, w)
            Y, X = np.mgrid[y0-iy:y1-iy, x0-ix:x1-ix]; u = X*np.cos(t) + Y*np.sin(t); v = -X*np.sin(t) + Y*np.cos(t) + rng.normal(0, .15) * u*u / L
            d = np.maximum(np.abs(v) - W * (1 - .25 * np.clip(u / L, 0, 1)), np.abs(u) - L); br = np.sin(v * (2.4 if size > 6 else 2.0) + rng.random()*6 + .02*u) * .5 + .5
            al = np.clip(-d / 1.6 + .5, 0, 1) * np.where(u > L * .35, np.clip(1.5 - (u/L - .35) * 1.3 - .55 * br, 0, 1), 1)
            col = r[iy, ix] * (1 + rng.normal(0, .025)) + rng.normal(0, .012, 3); A = al[..., None]
            can[y0:y1, x0:x1] = can[y0:y1, x0:x1] * (1 - A) + (col + (br[..., None] - .5) * .03) * A
            load_ = size ** .55 * (.35 + .9 * lum[iy, ix]); rim = np.exp(-((d + 1.6) / 1.8) ** 2)
            hgt[y0:y1, x0:x1] = hgt[y0:y1, x0:x1] * (1 - al * .8) + al * load_ * (.55 + .30 * br + .35 * rim)
    H = ndi.gaussian_filter(hgt, 1.5); gy, gx = np.gradient(H * relief); n = 1 / np.sqrt(gx*gx + gy*gy + 1); L = np.array([-.52, -.55, .65]); L /= np.linalg.norm(L)
    df = np.clip((-gx*L[0] - gy*L[1] + L[2]) * n, 0, 1) / L[2]; hv = L + [0, 0, 1]; hv = hv / np.linalg.norm(hv); sp = np.clip((-gx*hv[0] - gy*hv[1] + hv[2]) * n, 0, 1) ** 70
    save(can * (.55 + .45 * df)[..., None] + sp[..., None] * .10 * np.clip(df - .95, 0, 1)[..., None] * 4, out)

def ink(base, normal, albedo, out):
    b, n, a = load(base), load(normal), load(albedo); h, w, _ = b.shape; lum = b @ [.3, .59, .11]
    obj = 1 - G((np.abs(a - a[4:40, 4:40].mean((0, 1))).sum(-1) < .05).astype(float), 1); ob = G((obj > .5).astype(float), 1.2)
    dy, dx = nz((h, w), 26, 1) * 2.2, nz((h, w), 26, 2) * 2.2; yy, xx = np.mgrid[:h, :w].astype(float)
    wr = lambda q, k=1: ndi.map_coordinates(q, [yy + dy*k, xx + dx*k], order=1, mode="nearest") if q.ndim == 2 else np.stack([wr(q[..., i], k) for i in range(3)], -1)
    e = lambda q, s: np.sqrt(sum(ndi.gaussian_gradient_magnitude(q[..., i], s) ** 2 for i in range(3)))
    line = np.clip(e(n, 1.3) * 5.2 - .42, 0, 1) * .8 + np.clip(e(G(a, 1), 1.4) * 5 - .30, 0, 1); press = .75 + .28 * nz((h, w), 40, 3); line = np.clip(wr(np.clip(line, 0, 1), .8) * press, 0, 1)
    tone = G(lum, 3); sh = np.where(tone < .30, .42, np.where(tone < .48, .66, np.where(tone < .66, .86, 1))); sh = G(sh, 2.2)
    flat = wr(G(a, 5), 2.4); m = flat.mean(-1, keepdims=True); flat = np.clip(m + (flat - m) * 1.25, 0.02, 1)
    wash = flat ** .8 * (1 - (1 - sh[..., None]) * np.array([.78, .92, .62]))
    cov = wr(ob, 3.0); pool = np.clip(e(np.repeat(G(cov, 2)[..., None], 3, -1), 3) * 9, 0, 1) + np.clip(np.abs(sh - G(sh, 7)) * 1.6, 0, .4)
    gran = .5 * nz((h, w), 1.1, 4) + .8 * nz((h, w), 14, 5) + .6 * nz((h, w), 60, 6); paper = np.array([.985, .968, .93]) + .012 * (nz((h, w), 1.0, 7) + .6 * nz((h, w), 2.5, 8))[..., None]
    dens = np.clip(cov * (.86 + .075 * gran) + .28 * pool * cov, 0, 1.25)[..., None]; lift = np.clip((G(lum, 1.2) - .78) * 5, 0, 1)[..., None]
    c = paper * np.clip(wash, .02, 1) ** (dens * (1 - .85 * lift))
    r = np.hypot((yy/h - .55) / .5, (xx/w - .5) / .52); halo = np.clip(1.02 - r + .10 * nz((h, w), 34, 9), 0, 1); halo = np.clip(halo * 2.2, 0, 1) * (1 - cov); c = c * (1 - halo[..., None] * np.array([.05, .19, .155]) * (1 + .22 * gran[..., None]))
    c = c * (1 - line[..., None] * (1 - np.array([.30, .09, .13])) * .92); save(c, out)

def portrait(src, out, n=760):
    """a small photograph as thick buttercream: few, long strokes in the ground, fine ones where the cake has detail"""
    i = Image.open(src).convert("RGB").resize((n, n), Image.BICUBIC); im = np.asarray(i, np.float32) / 255; im = im + (im - G(im, 3)) * .8; im = np.clip(im, 0, 1)
    oil(None, out, im, ((30, 14, 0, 4.0), (16, 8, .03, 3.8), (8, 5, .035, 3.2), (4.2, 3, .045, 3.0), (2.4, 2, .06, 2.8)), 1.18, .34)

if __name__ == "__main__": {"oil": oil, "ink": ink, "portrait": portrait}[sys.argv[1]](*sys.argv[2:])
