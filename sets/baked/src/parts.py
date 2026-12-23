"""Component pieces, seen from straight above. 1 unit = 100 px of the file (50 css px).  usage: parts.py [name ...]"""
import sys
from cake import *
from shade import shade
from designs import macaron
C = .0085; S_ = int(os.environ.get("PSAMPLES", "20"))
G = {}


HOLD = [None, 0]


def snap2(name, w, h, cx=0, cy=0):
    """small jobs share one turn on the render lock, up to 20 seconds"""
    import time
    if LOCK and not HOLD[0]: HOLD[0] = open(LOCK, "w"); fcntl.flock(HOLD[0], fcntl.LOCK_EX); HOLD[1] = time.time()
    shoot(name, w, h, 100, cx, cy, S_)
    if LOCK and time.time() - HOLD[1] > 20: HOLD[0].close(); HOLD[0] = None


def grid(w, h, c=C):
    n, m = round(h / c), round(w / c)
    return np.meshgrid((np.arange(m) + .5) * c - w / 2, h / 2 - (np.arange(n) + .5) * c)


def lay(name, Hh, col, pr, cut, w, h, c=C, out=None, wrap=False):
    """height and colour to a finished PNG, cropped to w x h units at 100 px each"""
    im = shade(Hh, np.clip(np.broadcast_to(col, Hh.shape + (3,)), 0, 1), np.broadcast_to(np.asarray(pr, float), Hh.shape + (3,)), cut, c, None, wrap=wrap)
    ow, oh = out or (w, h); cw, ch = round(ow / c), round(oh / c); W, H = im.size
    im = im.crop(((W - cw) // 2, (H - ch) // 2, (W - cw) // 2 + cw, (H - ch) // 2 + ch))
    from PIL import Image
    im.resize((round(ow * 100), round(oh * 100)), Image.LANCZOS).save(f"{OUT}/{name}.png"); print("made", name, flush=True)


def rrect(X, Y, w, h, r, wob=0, seed=0):
    d = np.hypot(np.clip(np.abs(X) - w / 2 + r, 0, None), np.clip(np.abs(Y) - h / 2 + r, 0, None)) + np.minimum(np.maximum(np.abs(X) - w / 2 + r, np.abs(Y) - h / 2 + r), 0) - r
    if wob: d = d + wob * noise(X.shape[0], max(1.5, X.shape[0] * C / 1.1), seed, X.shape[1])
    return -d   # positive inside


def dome(d, R, H, p=2.0): t = np.clip(d / R, 0, 1); return H * (1 - (1 - t) ** p) ** (1 / p)


def cookie(name, w, h, r, ice=None, seed=1, inset=.15, bake=1.0, thick=.17):
    X, Y = grid(w + .1, h + .1); d = rrect(X, Y, w, h, r, .010, seed)
    n = X.shape[0]; mm = noise(n, n * C / .05, seed + 1, X.shape[1]); g = noise(n, n * C / .35, seed + 2, X.shape[1])
    hh = dome(d, .15, thick) + (.0024 * mm + .006 * g) * step(0, .06, d) - .9 * carve(*X.shape, C, (.008, .022), .05, seed + 3)
    col = mix(np.broadcast_to(rgb("#edbb6b"), X.shape + (3,)), rgb("#b8671f"), step(.17, .015, d + .015 * g) * .92 * bake)
    col = mix(col, rgb("#f6d191"), step(.4, 2, g) * .3) * (1 + .03 * mm[..., None])
    if bake < .5: col = mix(np.broadcast_to(rgb("#f3dfb8"), X.shape + (3,)), rgb("#e5c68f"), step(.12, 0, d) * .7)
    pr = np.full(X.shape + (3,), (.72, .04, .3))
    if ice:
        q = d - inset + .012 * noise(n, max(1.5, n * C / .7), seed + 5, X.shape[1]); m = step(-.004, .012, q)
        hi = thick + dome(q, .11, .085) + .0015 * noise(n, max(1.5, n * C / .9), seed + 6, X.shape[1])
        hh = np.where(q > 0, np.maximum(hh, hi), hh); col = mix(col, rgb(ice), m); pr = pr * (1 - m[..., None]) + np.array([.24, .45, .4]) * m[..., None]
    lay(name, hh, col, pr, d > 0, w + .1, h + .1)


def frost(name, c, gloss=(.38, .12, .4), amp=1, W=5.12, seed=0):
    c0 = W / 560; X, Y = grid(W, W, c0); n = X.shape[0]
    k = noise(n, 3.0, seed, n, (1.7, .75)); b = noise(n, 3.4, seed + 1, n, (1.9, .7)); f = noise(n, 20, seed + 2, n, (6, 1.0))
    # overlapping palette-knife strokes: soft hollows that end in a raised lip
    lip = np.exp(-(np.abs(k) / .10) ** 1.2) * step(-.2, 1, b); step_ = .020 * np.tanh(k * 7)
    hh = amp * (.034 * b + step_ + .024 * lip + .0016 * f)
    hh = ndi.gaussian_filter(hh, 1.6, mode="wrap") - .5 * carve(n, n, c0, (.012, .026), .0015, seed + 9)
    lay(name, hh, rgb(c), gloss, None, W, W, c0, wrap=True)


def sponge(name, kind, W=5.12):
    c0 = W / 700; hh, col = crumb(700, 700, c0, .085, 3, kind)
    lay(name, ndi.gaussian_filter(hh, 1.1, mode="wrap") * .9, col, (.9, 0, .85), None, W, W, c0, wrap=True)


def dough(name, W=5.12):
    n = 600; c0 = W / n; X, Y = grid(W, W, c0); hh = .05 * noise(n, 2.5, 1) + .012 * noise(n, 9, 2) + .0022 * noise(n, 70, 3)
    for (x, y, a) in ((-1.3, 1.1, .5), (-.75, 1.42, .4), (1.5, -1.3, -.4), (1.9, -.75, -.3)):   # fingertips
        u, v = (X - x) * np.cos(a) + (Y - y) * np.sin(a), -(X - x) * np.sin(a) + (Y - y) * np.cos(a); r = np.hypot(u / .30, v / .40)
        hh += -.13 * step(1, .35, r) + .025 * np.exp(-((r - 1.12) / .16) ** 2) + .0016 * np.sin(np.hypot(u * 1.2, v + .5) * 80) * step(.8, .5, r)
    fl = step(.3, 1.9, noise(n, 5, 5) + .28 * noise(n, 22, 6)) * .8; sp = step(2.1, 2.6, noise(n, 110, 7))
    col = mix(np.broadcast_to(rgb("#f0d29a"), X.shape + (3,)), rgb("#fffaf0"), np.maximum(fl, sp)); hh = hh + .010 * fl * noise(n, 38, 8) + .012 * sp
    lay(name, hh, col, (.7, .02, .5), None, W, W, c0, wrap=True)


def pressed(name, w, h, r, deep=.13, floor="#fff6e2", rim=.17):
    """a trough pressed into raised dough, with a smooth floured floor"""
    X, Y = grid(w + .1, h + .1); d = rrect(X, Y, w, h, r, .008, 4); n = X.shape[0]; g = noise(n, max(2, n * C / .3), 2, X.shape[1])
    q = d - rim; lip = dome(d, .11, .20); hh = lip - deep * step(-.01, .10, q) + (.006 * g) * step(.02, .0, q) + .002 * noise(n, n * C / .06, 6, X.shape[1]) * step(.02, 0, q)
    col = mix(np.broadcast_to(rgb("#eec684"), X.shape + (3,)), rgb("#d89a4a"), step(.07, 0, d) * .75); col = mix(col, rgb(floor), step(.0, .07, q))
    lay(name, hh, col, (.6, .08, .4), d > 0, w + .1, h + .1)


def pill(name, w, h, c, seed=2, H=.22, wob=.008, pr=(.12, .9, .4)):
    X, Y = grid(w + .1, h + .1); d = rrect(X, Y, w, h, h / 2 * .92, wob, seed)
    lay(name, dome(d, min(h / 2, .3), H) + .003 * noise(X.shape[0], 3, 3, X.shape[1]), np.broadcast_to(rgb(c), X.shape + (3,)), pr, d > 0, w + .1, h + .1)


def rows(name, sp="gold", lipc="#fff3e0", jamc="#a80428", midc="#fff3e0", fruit=strawberry):
    """cut cake as a repeating strip: buttercream lip, sponge, jam, cream with strawberries, jam, sponge, lip"""
    W, H = (10.24, 3.6); c0 = .0105; X, Y = grid(W, H, c0); n, m = X.shape; W = m * c0
    wv = lambda s, a, k=1.1: a * noise(n, n * c0 / k, s, m)[0:1]
    top, bot = H / 2 - .16 + wv(1, .05, 1.4), -H / 2 + .16 + wv(2, .05, 1.4)
    hh = np.zeros(X.shape); col = np.zeros(X.shape + (3,)); pr = np.zeros(X.shape + (3,))
    sh, sc = crumb(n, m, c0, .085, 9, sp); sh = ndi.gaussian_filter(sh, 1, mode="wrap") * .9; g = noise(n, 8, 4, m)
    e = [H / 2, 1.38 + wv(3, .03), .52 + wv(4, .035), .40 + wv(5, .03), -.42 + wv(6, .03), -.54 + wv(7, .035), -1.38 + wv(8, .03), -H / 2]
    kinds = "cream sponge jam straw jam sponge cream".split()
    for i, k in enumerate(kinds):
        hi, lo = e[i], e[i + 1]; M = (Y < hi) & (Y >= lo); d = np.minimum(hi - Y, Y - lo)
        if k == "sponge": h_, c_, p_ = sh, sc, (.9, 0, .8)
        elif k == "jam": h_, c_, p_ = .11 * np.sqrt(np.clip(d / .06, 0, 1)) + .02 * g, rgb(jamc) * (1 + .1 * g[..., None]), (.12, .9, .4)
        else:
            h_ = .07 * np.sqrt(np.clip(d / .15, 0, 1)) + .012 * g + .0035 * noise(n, 7, 7, m, (.5, 1.6)); c_ = np.broadcast_to(rgb(midc if k == "straw" else lipc), X.shape + (3,)); p_ = np.full(X.shape + (3,), (.4, .1, .4))
            if k == "straw":
                c_ = c_.copy(); rng = np.random.default_rng(4); N = 13
                for j in range(N):
                    x = -W / 2 + W * (j + .5 + rng.uniform(-.1, .1)) / N; dx = (X - x + W / 2) % W - W / 2; t = rng.uniform(-.3, .3); y = Y + .01
                    q, qh, qc = fruit(dx * np.cos(t) + y * np.sin(t), -dx * np.sin(t) + y * np.cos(t), .375 * rng.uniform(.88, 1), j)
                    h_ = h_ * (1 - q) + (qh + .05) * q; c_ = mix(c_, qc, q); p_ = p_ * (1 - q[..., None]) + np.array([.13, .8, .4]) * q[..., None]
        hh[M] = h_[M]; col[M] = (np.broadcast_to(c_, X.shape + (3,)))[M]; pr[M] = np.broadcast_to(p_, X.shape + (3,))[M]
    for i in (1, 3, 4, 6):   # juice in the crumb
        b = e[i] if i in (1,) else e[i]
    cut = (Y < top) & (Y > bot); ed = np.minimum(top - Y, Y - bot); hh = hh - .10 * (1 - np.sqrt(np.clip(ed / .10, 0, 1)))
    wr = lambda a: np.concatenate([a[:, -30:], a, a[:, :30]], 1)
    G["w"] = W; lay(name, wr(hh), wr(col), wr(pr), wr(cut), W, H, c0, (round(W * 100) / 100, H))


def seam(name):
    """jam and buttercream squeezed between two layers"""
    W, H = 10.24, .62; c0 = .0085; X, Y = grid(W, H, c0); n, m = X.shape; W = m * c0
    wv = lambda s, a, k: a * noise(400, 400 * c0 / k, s, m)[0:1]
    t, mid, b = .22 + wv(1, .035, .9), .01 + wv(2, .03, .7), -.22 + wv(3, .035, .9); J = Y > mid
    d = np.minimum(t - Y, Y - b); d2 = np.minimum(d, np.abs(Y - mid) + .03); hh = dome(d2, .12, .13) + .004 * noise(400, 9, 5, m)[:n]
    col = np.where(J[..., None], rgb("#b3052f"), rgb("#fff3e0")); pr = np.where(J[..., None], (.12, .9, .4), (.4, .1, .4))
    wr = lambda a: np.concatenate([a[:, -30:], a, a[:, :30]], 1); lay(name, wr(hh), wr(col), wr(pr), wr(d > 0), W, H, c0, (10.24, H))


def edge(name):
    """the side of the page: sponge outside, a lip of buttercream inside"""
    W, H = 1.5, 10.24; c0 = .0105; X, Y = grid(W, H, c0); n, m = X.shape
    wv = lambda s, a, k: a * noise(n, H / k, s, n)[:, :1]
    lip = W / 2 - .14 + wv(1, .055, 1.5); a = lip - .50 + wv(2, .03, .9); j0 = a - .10 + wv(3, .012, .6)
    sh, sc = crumb(n, n, c0, .085, 12, "gold"); sh = ndi.gaussian_filter(sh, 1, mode="wrap") * .9; sh, sc = sh[:, :m], sc[:, :m]; g = noise(n, 10, 4, n)[:, :m]
    d = lip - X; hh = np.where(X < j0, sh, np.where(X < a, .10 * np.sqrt(np.clip(np.minimum(X - j0, a - X) / .05, 0, 1)) + .015 * g, dome(np.minimum(d, X - a + .03), .24, .16) + .012 * g + .006 * noise(n, 12, 5, n, (1.6, .5))[:, :m]))
    col = np.where((X < j0)[..., None], sc, np.where((X < a)[..., None], rgb("#a80428"), rgb("#fff3e0"))); pr = np.where((X < j0)[..., None], (.9, 0, .8), np.where((X < a)[..., None], (.12, .9, .4), (.36, .15, .4)))
    wr = lambda q: np.concatenate([q[-30:], q, q[:30]]); lay(name, wr(hh), wr(col), wr(pr), wr(d > 0), W, H, c0, (W, H))


def drip(name, c):
    W, H = 10.24, 2.4; c0 = .0105; X, Y = grid(W, H, c0); n, m = X.shape; rng = np.random.default_rng(12); W = m * c0
    x = X[0]; L = np.full(m, .55); xs = np.sort(rng.random(15) * .55 + np.arange(15)) * W / 15 - W / 2
    mask = np.zeros(X.shape); mask[Y > H / 2 - .62] = 1
    base = H / 2 - .62; bl = np.zeros(m)
    for q in xs:
        l = rng.uniform(.15, 1.32); w = rng.uniform(.13, .20); dx = np.abs((X - q + W / 2) % W - W / 2); tip = base - l
        fl = w * .82 + .30 * np.exp(-(base - Y) / .10) * (Y < base) + .16 * w * np.exp(-((Y - tip - w) / .2) ** 2)
        mask[((dx < fl) & (Y < base + .02) & (Y > tip + w))] = 1; mask[np.hypot(dx, Y - tip - w) < w * .99] = 1
    mt = np.tile(mask, (1, 3)); pad = np.vstack([np.ones((60, mt.shape[1])), mt]); sm = ndi.gaussian_filter(pad, 3.2) > .5
    d = ndi.distance_transform_edt(sm) * c0; h_ = ndi.gaussian_filter(dome(d, .24, .24), 2.2)[60:]; s = slice(m - 30, 2 * m + 30)
    h_ = h_ + .02 * np.tile(noise(n, 1.6, 3, m), (1, 3)); Hh = h_[:, s]; ct = sm[60:][:, s]
    lay(name, Hh, np.broadcast_to(rgb(c), Hh.shape + (3,)), (.10, 1, .2), ct, W, H, c0, (10.24, H))


def crust(name, size=None):
    """crimped shortcrust frame. the crimps land on whole periods, so the sides repeat"""
    p = .5; rc = 3 * p / (np.pi / 2); L = 8 * p; full = L + 2 * rc; w = .84; O = full + w + .1; X, Y = grid(O, O, .0095)
    ax, ay = np.abs(X), np.abs(Y); hs = L / 2
    corner = (ax > hs) & (ay > hs); ang = np.arctan2(ay - hs, ax - hs)
    t = np.where(corner, np.hypot(ax - hs, ay - hs) - rc, np.where(ax > ay, ax, ay) - full / 2)
    # run clockwise so the slant keeps turning the same way
    A = np.arctan2(Y, X); s = np.zeros(X.shape)
    right, topp = (X > 0) & (ax >= ay), (Y > 0) & (ay > ax); left = (X < 0) & (ax >= ay)
    s = np.where(right, Y, np.where(topp, -X, np.where(left, -Y, X)))
    ca = np.arctan2(np.where(right, Y, np.where(topp, -X, np.where(left, -Y, X))) * 0 + (ay - hs), ax - hs)
    # arc coordinate inside corners, measured from the nearest straight run
    dv = np.where(right | left, ca, np.pi / 2 - ca); sg = np.sign(s); s = np.where(corner, sg * (hs + dv * rc), s)
    ph = TAU * (s / p) + 2.6 * t / w; ridge = .5 + .5 * np.cos(ph); ridge = ridge ** .8
    d = w / 2 * (.86 + .14 * ridge) - np.abs(t); n = X.shape[0]; g = noise(n, 14, 3); fl = noise(n, 60, 4)
    hh = dome(d, .30, .30) * (.62 + .50 * ridge) + .010 * g + .004 * fl
    bk = np.clip(ridge * .75 * step(0, .25, d) + .35 * step(.12, 0, d) + .16 * g, 0, 1)
    col = mix(np.broadcast_to(rgb("#efc27a"), X.shape + (3,)), rgb("#b9651c"), bk * .85) * (1 + .05 * fl[..., None])
    lay(name, hh, col, (.40, .35, .3), d > 0, O, O, .0095)


def balls(X, Y, P, r):
    """height and index of a heap of spheres seen from above"""
    H = np.full(X.shape, -9.); K = np.zeros(X.shape, int); D = np.zeros(X.shape)
    for k, (x, y, z) in enumerate(P):
        q = r * r - (X - x) ** 2 - (Y - y) ** 2; t = np.where(q > 0, z + np.sqrt(np.clip(q, 0, None)), -9); m = t > H; H = np.where(m, t, H); K = np.where(m, k, K); D = np.where(m, np.sqrt(np.clip(q, 0, None)) / r, D)
    return H, K, D


def heap(s, rx=.75, ry=.35):
    """drupelets of one raspberry, turned towards the viewer"""
    n = 54; i = np.arange(n); y = 1 - 1.72 * (i + .5) / n; a = i * 2.39996; q = np.sqrt(np.clip(1 - y * y, 0, 1)); p = np.stack([q * np.cos(a), y * 1.18, q * np.sin(a)], 1) * .80
    c, s_ = np.cos(rx), np.sin(rx); p = p @ np.array([[1, 0, 0], [0, c, -s_], [0, s_, c]]).T; c, s_ = np.cos(ry), np.sin(ry)
    return p @ np.array([[c, 0, s_], [0, 1, 0], [-s_, 0, c]]).T * s


def berry_top(X, Y, x, y, s, rx=.75, ry=.35):
    H, K, D = balls(X - x, Y - y, heap(s, rx, ry), .235 * s); tone = np.random.default_rng(2).uniform(.8, 1.15, 54)[K]
    return H, mix(np.broadcast_to(rgb("#7d0322"), X.shape + (3,)), rgb("#d8123f"), step(.05, .9, D)) * tone[..., None]


def shells(name):
    W, h, n, c = 10.24, 1.5, 16, .0085; p = W / n; X, Y = grid(W, h, c); H = np.full(X.shape, -9.)
    for i in range(-2, n + 2):      # each star-tip shell lies over the tail of the one before
        u = (X + W / 2 - (i + .35) * p) / .92; v = Y / .52
        w = np.where(u < 0, np.sqrt(np.clip(1 - (u / .36) ** 2, 0, 1)), np.clip(1 - u / .82, 0, 1) ** .62 * (1 + .25 * np.clip(u, 0, 1)))
        q = v / (w + 1e-6); ins = (np.abs(q) < 1) & (w > .02); ang = np.arcsin(np.clip(q, -1, 1)); rib = np.abs(np.cos(ang * 4.5 + 1.5 * u + .6)) ** .6
        z = .46 * w * np.sqrt(np.clip(1 - q ** 2, 0, 1)) * (.70 + .30 * rib) * (1 - .35 * np.clip(u, 0, 1)) + .16 * np.clip(.2 - u, -.4, .5) * w
        H = np.where(ins, np.maximum(H, z), H)
    cut = H > .004; H = np.where(cut, H, 0); col = np.broadcast_to(rgb("#fff3e0"), X.shape + (3,)); pr = np.broadcast_to(np.array([.42, .10, .5]), X.shape + (3,))
    for i in range(2, n, 4):
        z, cc = berry_top(X, Y, -W / 2 + (i + .92) * p, -.04, .27, .6 + .1 * i, .3 - .05 * i); z = z + .34; m = z > np.maximum(H, .05); H = np.where(m, z, H); col = np.where(m[..., None], cc, col); pr = np.where(m[..., None], (.14, .8, .4), pr); cut = cut | m
    lay(name, H, col, pr, cut, W, h, c)


def sprites(which):
    if which == "tick":
        X, Y = grid(1, 1, .006); pts = spline([(-.27, .0), (-.09, -.21), (.29, .27)], 90); d = cKDTree(pts).query(np.c_[X.ravel(), Y.ravel()])[0].reshape(X.shape); q = .085 - d
        lay("tick", dome(q, .08, .10), np.broadcast_to(rgb("#fffaf2"), X.shape + (3,)), (.2, .6, .4), q > 0, 1, 1, .006)
    if which.startswith("thumb"):   # thumbprint biscuit, empty or full of jam
        X, Y = grid(1.0, 1.0, .006); g = noise(X.shape[0], 5, 2); r = np.hypot(X, Y) * (1 + .010 * g); d = .48 - r; w = .265 - r; f = noise(X.shape[0], 26, 3)
        hh = dome(d, .17, .22) - .15 * step(-.02, .10, w) + .004 * f; col = mix(np.broadcast_to(rgb("#efc27c"), X.shape + (3,)), rgb("#b8671f"), step(.14, 0, d) * .85); col = mix(col, rgb("#f8dca8"), step(0, .1, w) * .7); pr = np.full(X.shape + (3,), (.65, .05, .3))
        if which == "thumbjam":
            j = step(-.012, .012, w); hh = np.where(w > -.01, np.maximum(hh, .15 + dome(w + .01, .13, .10)), hh); col = mix(col, rgb("#c00638"), j); pr = pr * (1 - j[..., None]) + np.array([.07, 1, .4]) * j[..., None]
        lay(which, hh, col, pr, d > 0, 1, 1, .006)
    if which.startswith("mac"):     # a macaron from above: smooth shell inside its frilly foot
        c = {"macrasp": "#d92a62", "macmilk": "#f7ead6", "macyolk": "#ffb21a"}[which]
        X, Y = grid(1, 1, .005); n = X.shape[0]; r = np.hypot(X, Y); th = np.arctan2(Y, X); g = noise(n, 5, 4)
        ring = sum(a_ * np.sin(k_ * th + p_) for k_, a_, p_ in ((23, .5, 1), (37, .45, 2), (52, .4, .3), (9, .3, 4)))
        R0 = .462 + .008 * ring; foot = dome(R0 - r, .06, .10); foot = foot + .022 * np.abs(noise(n, 34, 5)) * step(0, .02, R0 - r) * step(.36, .41, r)
        top = np.where(r < .418, .10 + .26 * np.sqrt(np.clip(1 - (r / .418) ** 2.6, 0, 1)), -1) + .0012 * noise(n, 60, 6) + .004 * g; m = top > foot
        hh = np.where(m, top, foot); col = np.where(m[..., None], rgb(c), rgb(c) * .80 + .10 * rgb("#fff1d8")); lay(which, hh, col, np.where(m[..., None], (.38, .22, .45), (.75, .02, .4)), r < R0, 1, 1, .005)
    if which == "raspberry":
        X, Y = grid(1.1, 1.1, .005); H, col = berry_top(X, Y, 0, 0, .44); lay("raspberry", np.where(H > -1, H + .3, 0), col, (.12, .85, .45), H > -1, 1.1, 1.1, .005)
    if which == "sprinkles":
        W, H = 4.8, 1.3; X, Y = grid(W, H, .006); rng = np.random.default_rng(6); cs = [rgb(c) for c in ("#ffb21a", "#fff6ea", "#ff8fae", "#7fb23a", "#38a9c4", "#e2184f")]
        Z = np.zeros(X.shape); col = np.zeros(X.shape + (3,)); k = 0
        while k < 64:
            x, y = rng.uniform(-2.2, 2.2), rng.uniform(-.5, .5)
            if abs(x) < 1.55 and rng.random() < .93: continue
            a_ = rng.uniform(0, 6); u = (X - x) * np.cos(a_) + (Y - y) * np.sin(a_); v = -(X - x) * np.sin(a_) + (Y - y) * np.cos(a_); d = np.hypot(np.maximum(np.abs(u) - .055, 0), v)
            z = np.sqrt(np.clip(.030 ** 2 - d ** 2, 0, None)) * 1.5; z = np.where(d < .03, z + .02, 0); m = z > Z; Z = np.where(m, z, Z); col = np.where(m[..., None], cs[k % 6], col); k += 1
        lay("sprinkles", Z, col, (.2, .5, .4), Z > 0, W, H, .006)


JOBS = {
    "frost-rasp": lambda: frost("frost-rasp", "#a80a40", (.26, .14, .3), 1, seed=3), "frost-milk": lambda: frost("frost-milk", "#fbf1e6", seed=5),
    "frost-yolk": lambda: frost("frost-yolk", "#ffb11a", (.36, .12, .3), 1, seed=7), "frost-choc": lambda: frost("frost-choc", "#34130b", (.3, .28, .2), 1, seed=9),
    "crumb-gold": lambda: sponge("crumb-gold", "gold"), "crumb-choc": lambda: sponge("crumb-choc", "choc"), "dough": lambda: dough("dough"),
    "btn-rasp": lambda: cookie("btn-rasp", 4.7, 1.26, .48, "#b20a42"), "btn-milk": lambda: cookie("btn-milk", 4.7, 1.26, .48, "#fff4e6", 2), "btn-yolk": lambda: cookie("btn-yolk", 4.7, 1.26, .48, "#ffb31c", 3),
    "btn-raw": lambda: cookie("btn-raw", 4.7, 1.26, .48, None, 4, bake=.2), "btn-plain": lambda: cookie("btn-plain", 4.7, 1.26, .48, None, 5),
    "plaque": lambda: cookie("plaque", 5.9, 5.9, .62, "#fff5e8", 6, .19), "plaque-rasp": lambda: cookie("plaque-rasp", 5.9, 5.9, .62, "#a80a40", 7, .19), "plaque-choc": lambda: cookie("plaque-choc", 5.9, 5.9, .62, "#34130b", 8, .19),
    "biscuit": lambda: cookie("biscuit", .92, .92, .22, "#fff4e6", 9, .12), "biscuit-rasp": lambda: cookie("biscuit-rasp", .92, .92, .22, "#b20a42", 9, .12),
    "field": lambda: pressed("field", 4.7, 1.26, .34), "trough": lambda: pressed("trough", 2.4, .72, .36, .12, "#e9b872", .13),
    "jam": lambda: pill("jam", 2.2, .46, "#b3052f"), "pill-choc": lambda: pill("pill-choc", 2.4, .66, "#3a160d"), "pill-yolk": lambda: pill("pill-yolk", 2.4, .66, "#ffb11a"), "pill-rasp": lambda: pill("pill-rasp", 2.4, .66, "#ad083f"),
    "cut": lambda: rows("cut"), "edge": lambda: edge("edge"), "seam": lambda: seam("seam"), "cutchoc": lambda: rows("cutchoc", "choc", "#ffb11a", "#fff3e0", "#f28aa8", berry), "drip": lambda: drip("drip", "#34130b"), "drip-rasp": lambda: drip("drip-rasp", "#a80a40"), "crust": lambda: crust("crust"), "shells": lambda: shells("shells"),
}
for k in ("tick", "thumb", "thumbjam", "macrasp", "macmilk", "macyolk", "raspberry", "sprinkles"): JOBS[k] = lambda k=k: sprites(k)
for k in sys.argv[1:] or JOBS:
    if not sys.argv[1:] and os.path.exists(f"{OUT}/{k}.png"): continue
    try: JOBS[k]()
    except Exception as e: import traceback; print("ERROR", k); traceback.print_exc()
