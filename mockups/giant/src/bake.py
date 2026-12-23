"""Turns the raw renders into page assets: crops, soft joins, wall tiles, sprites, hero map. usage: bake.py rawdir"""
import sys, json, math, os
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
raw, A = sys.argv[1], os.path.join(os.path.dirname(os.path.abspath(__file__)), "../assets"); Q = 84
one = lambda n: np.asarray(Image.open(f"{raw}/{n}.png").convert("RGBA")).astype(np.float32) / 255
def load(n):                                          # joins the two overlapping halves of a big render
    if os.path.exists(f"{raw}/{n}.png"): return one(n)
    a, b = one(n + "a"), one(n + "b"); ax = 0 if n == "sheet" else 1
    if ax: N = round(a.shape[1] / .53)
    else: N = round(a.shape[0] / .53)
    if not ax: a, b = a.transpose(1, 0, 2), b.transpose(1, 0, 2)
    o = np.zeros((a.shape[0], N, 4), np.float32); s = N - b.shape[1]; k = a.shape[1] - s; r = np.linspace(0, 1, k)[None, :, None]; a, b = pre(a), pre(b)
    o[:, :s] = a[:, :s]; o[:, a.shape[1]:] = b[:, k:]; o[:, s:a.shape[1]] = a[:, s:] * (1 - r) + b[:, :k] * r; o[..., :3] /= np.maximum(o[..., 3:], 1e-4)
    return o if ax else o.transpose(1, 0, 2)
pre = lambda a: np.concatenate([a[..., :3] * a[..., 3:], a[..., 3:]], -1)
has = lambda n: os.path.exists(f"{raw}/{n}.png") or os.path.exists(f"{raw}/{n}b.png")
def save(a, n, w=None, q=Q):
    im = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)); 
    if w and im.width != w: im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    im.save(f"{A}/{n}.webp", quality=q, method=6); return im.size
RS = [.62, .76, .88, 1.0, 1.17]; ZB = [2.70, 1.85, .95, 0]; e = math.radians(13)
zs = [(3.17, 4.33), (2.22, 3.14), (1.34, 2.26), (.44, 1.42), (-.32, .52)]
meta = {"joints": [], "fade": .05}
J = [load(f"j{i}") if has(f"j{i}") else None for i in range(5)]
def up(z, R, zc, side=0): return (z - zc) * math.cos(e) - (0 if side else R * math.sin(e))
# rows kept: from plain wall above the join to plain wall below it, in world units up from the centre
keep = []
for j in range(5):
    zc = sum(zs[j]) / 2; H = zs[j][1] - zs[j][0] + .28
    joint = [3.50, 2.70, 1.85, .95, 0][j]
    t = H / 2 if j == 0 else min(H / 2, up(joint + .19, RS[j - 1], zc, 1) + .08)
    drop = [.32, .42, .33, .47, .26][j]; b = max(-H / 2, up(joint - drop, RS[j], zc) - .07); keep.append((H, t, b))
prof = {}
for j, a in enumerate(J):
    if a is None: continue
    H, t, b = keep[j]; h, w = a.shape[:2]; r = lambda u: int(np.clip((H / 2 - u) / H * h, 0, h)); f = max(2, int(meta["fade"] / H * h))
    r0, r1 = r(t), r(b); c = a[r0:r1].copy(); n = len(c); m = np.ones(n)
    if j: m[:f] = np.linspace(0, 1, f) ** 1.2; zc = sum(zs[j]) / 2; z0 = [3.5, 2.7, 1.85, .95, 0][j]; R_ = RS[j - 1]; prof[j - 1] = a[r(up(z0 + [0, .34, .30, .36, .42][j], R_, zc)):r(up(z0 + [0, .27, .22, .24, .32][j], R_, zc))].copy()
    m[-f:] = np.minimum(m[-f:], np.linspace(1, 0, f) ** 1.2); prof.setdefault(j, None)
    if j == 4: prof[4] = c[-f:].copy()
    if j == 3 and prof.get(3) is None: prof[3] = c[-f:].copy()
    c[..., 3] *= m[:, None]; size = save(c, f"joint{j}", 1400); meta["joints"].append([size[0], size[1], round((t - up([3.5, 2.7, 1.85, .95, 0][j], RS[j], sum(zs[j]) / 2)) / (t - b), 4)])
def noise(n, m, k, seed, an=(1, 1)):
    g = np.random.default_rng(seed); F = np.fft.fft2(g.standard_normal((n, m))); fy = np.fft.fftfreq(n) * n * an[1]; fx = np.fft.fftfreq(m) * n * an[0]
    F *= np.exp(-(np.hypot(fy[:, None], fx[None]) / k) ** 2); F[0, 0] = 0; z = np.fft.ifft2(F).real; return z / z.std()
amp = [.55, 1.0, .5, .8, .5]
for k in range(5):
    p = prof.get(k)
    if p is None: continue
    al = p[..., 3].mean(0); col = (p[..., :3] * p[..., 3:]).sum(0) / np.maximum(p[..., 3].sum(0), 1e-3)[:, None]
    x = np.arange(col.shape[0]); ok = (al > .97) & (np.abs(x + .5 - len(x) / 2) < RS[k] / 2.4 * len(x) * .985); ok = ndi.binary_erosion(ok, iterations=3); xs = x[ok]; lo, hi = xs[0], xs[-1]
    c = np.stack([np.polynomial.Chebyshev.fit(xs, col[ok, q], 6, domain=[lo, hi])(np.clip(x, lo, hi)) for q in range(3)], 1)
    W = 1400; X = np.linspace(0, len(x) - 1, W); C = np.stack([np.interp(X, x, c[:, q]) for q in range(3)], 1); AL = np.clip((RS[k] / 2.4 * W - np.abs(np.arange(W) + .5 - W / 2)) / 1.5 + .5, 0, 1)
    u = np.clip((X - (len(x) - 1) / 2) / ((hi - lo) / 2), -1, 1); n = 1024
    h = .9 * noise(n, W, 5, 5 + k) * 14 + 1.6 * noise(n, W, 46, 3 + k, (7, 1)) + .35 * noise(n, W, 120, 9 + k) + .22 * noise(n, W, 260, 19 + k)
    gy, gx = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2, np.gradient(h, axis=1); s = -(gx * -.62 + gy * .62)          # lit from the upper left
    s = 1 + amp[k] * .085 * ndi.gaussian_filter(s, .7, mode="wrap") + amp[k] * .010 * noise(n, W, 3, 40 + k)
    T = np.clip(C[None] * s[..., None], 0, 1); out = np.dstack([T, np.broadcast_to(AL, (n, W))]); save(out, f"wall{k}", 1400, 80)
    q = 1024; sm = C[int(W * .45)]; meta.setdefault("tint", {})[k] = [round(float(v) * 255) for v in sm]
if has("sheet"):
    s = load("sheet"); u = s.shape[1] / 16
    def cut(cx, cy, w, h, n, width=None, q=86):
        x0, y0 = (cx - w / 2 + 8) * u, (5 - cy - h / 2) * u; return save(s[max(0, round(y0)):round(y0 + h * u), max(0, round(x0)):round(x0 + w * u)], n, width, q)
    for i, x in enumerate((-6, -2, 2, 6)): cut(x, 2.55, 4, 4.6, f"frame{i}", 400)
    cut(-5.4, -1.35, 4.9, 3.1, "plaque"); cut(-.1, -.85, 4.8, 1.8, "biscuit"); cut(4.0, -.85, 2.1, 2.1, "round"); cut(-.1, -2.65, 5, 1.6, "choc"); cut(6.6, -.85, 1.6, 2.2, "cherry")
    kn = s[round((5 + 3.35) * u):round((5 + 4.45) * u), round(.0 * u):round(5.75 * u)]; save(np.rot90(kn, -1), "knife")
    sm = s[round((5 + 1.95) * u):round((5 + 4.35) * u), round((8 + 2.32) * u):round((8 + 6.30) * u)].copy(); L = sm[..., :3].mean(-1); m_ = sm[..., 3] > .95; L = L / np.median(L[m_]); L = np.where(m_, 1 + (ndi.gaussian_filter(L, (.8, 5)) - 1) * .62, L)
    for k in range(4):
        t = np.array(meta["tint"].get(k, [200, 200, 200])) / 255; o = sm.copy(); bright = m_ | (L > .55); o[..., :3] = np.where(bright[..., None], t * np.clip(L, 0, 1.25)[..., None], sm[..., :3] * t); o[..., 3] = np.where(bright, o[..., 3], o[..., 3] * .45); save(o, f"smear{k}", 420)
if os.path.exists(f"{raw}/sponge.png"): save(load("sponge")[..., :3], "sponge", None, 80)
if has("hero"):
    hh = load("hero")[..., :3].copy(); yy, xx = np.mgrid[0:hh.shape[0], 0:hh.shape[1]] / np.array([hh.shape[0], hh.shape[1]])[:, None, None]
    m_ = (np.clip((xx - .63) / .05, 0, 1) * np.clip((yy - .56) / .05, 0, 1))[..., None]; hh = hh * (1 - m_) + hh[:, ::-1] * m_       # hides a lamp reflected in the table
    save(hh, "hero", None, 92); w, h = hh.shape[1], hh.shape[0]
    P, T = np.array([0, -17.2, 4.7]), np.array([0, 0, 1.93]); f = T - P; f /= np.linalg.norm(f); r = np.array([1, 0, 0]); v = np.cross(r, f); F = 60 / 36
    def pj(p): d = np.array(p) - P; z = d @ f; return .5 + F * (d @ r) / z, .5 - F * (d @ v) / z * w / h
    meta["hero"] = {"w": w, "h": h, "tiers": [dict(y=pj((0, -R, z + H_ * .40))[1], rim=pj((0, -R, z + H_))[1], w=2 * (pj((R, 0, z + H_ * .8))[0] - .5)) for R, z, H_ in zip(RS, ZB, (.80, .85, .90, .95))], "top": pj((0, 0, 4.25))[1], "base": pj((0, -1.17, -.32))[1]}
for n in ("spin", "cut"):
    i = 0
    while os.path.exists(f"{raw}/{n}{i:02d}.png"):
        fr = load(f"{n}{i:02d}").copy(); yy, xx = np.mgrid[0:fr.shape[0], 0:fr.shape[1]] / np.array(fr.shape[:2])[:, None, None]
        far = np.clip(ndi.distance_transform_edt(fr[..., 3] < .97) / 5 - .6, 0, 1); ed = np.clip(np.minimum(np.minimum(xx, 1 - xx), np.minimum(yy, 1 - yy)) / .2, 0, 1); ed = ed * ed * (3 - 2 * ed)
        fr[..., 3] *= 1 - far * (1 - ed)
        fr[..., 3] *= np.clip(np.minimum(np.minimum(xx, 1 - xx), np.minimum(yy, 1 - yy)) / .035, 0, 1); save(fr, f"{n}{i:02d}", None, 82); i += 1       # no box around the soft shadow
    meta[n] = i
open(f"{A}/../baked.js", "w").write("window.BAKED=" + json.dumps(meta) + "\n"); print(json.dumps(meta))
