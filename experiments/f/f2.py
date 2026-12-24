"""f2.py: home to gallery in fondant. Thumbs press the old letters flat and rub the sheet closed over them; the hollow the cake leaves fills as the sheet relaxes under a palm; the new letters are pushed up from beneath until the sheet parts over them.
python f2.py sim | look FRAMES [WIDTH] | all"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from move import *; from knife import curve, shade
N, FPS = 36, 12; bx, by, hw, hh = BUTTON; CAKE = Cake()


class Rub:
    """A thumb or the flat of a hand pressed into the sheet and pushed along: path, size, depth of the dent, when, how long, how much work it does."""
    def __init__(o, P, R, depth, t0, dur, work=1., seed=0): o.C = curve(P); o.R, o.depth, o.t0, o.dur, o.work = R, depth, t0, dur, work; q = np.random.default_rng(seed + 500); o.j = q.uniform(-1, 1, 6); o.L = np.hypot(*np.diff(o.C, axis=0).T).sum()
    def at(o, t):
        p = (t - o.t0) / o.dur
        if not 0 < p < 1: return None
        f = np.clip(p * p * (3 - 2 * p) * .8 + .2 * p + .035 * np.sin(9 * p + 3 * o.j[0]) * np.sin(np.pi * p), 0, 1); i = min(int(f * (len(o.C) - 1)), len(o.C) - 2); T = o.C[i + 1] - o.C[i]; T = T / np.linalg.norm(T); push = step(0, .16, p) * step(1, .82, p) * (1 + .22 * np.sin(11 * p + 5 * o.j[1])); return o.C[i], T, push
    def dent(o, t):
        """window, how hard it presses there (0 to 1), and the ridge of sheet pushed up in front of it"""
        a = o.at(t)
        if a is None: return None
        (x, y), T, push = a; m = o.R * 2.6; S = np.s_[max(0, int((y - m - Y[0]) / D)):max(0, int((y + m - Y[0]) / D)), max(0, int((x - m - X[0]) / D)):max(0, int((x + m - X[0]) / D))]; gx, gy = GX[S] - x, GY[S] - y
        if not gx.size: return None
        u = gx * T[0] + gy * T[1]; v = -gx * T[1] + gy * T[0]; r = np.hypot(u / (1.12 * o.R), v / (.86 * o.R)); return S, push * np.exp(-r ** 3.4), push * np.exp(-((r - 1.25) / .32) ** 2) * step(-.1, 1, u / np.maximum(np.hypot(u, v), 1e-6)), T
def scrub(x0, x1, y0, y1, n, seed):
    """Short rubs up and down, working along: the way a thumb takes something out of fondant."""
    q = np.random.default_rng(seed); return [(x0 + (x1 - x0) * i / (n - 1) + q.uniform(-.05, .05), (y1 if i % 2 else y0) + q.uniform(-.07, .07)) for i in range(n)]
def rubs():
    w = lambda *a, **k: Rub(*a, **k)
    name = [w(scrub(-1.80, -.05, 2.74, 3.30, 9, 1), .22, .105, .16, .62, seed=1), w(scrub(1.80, .05, 3.28, 2.74, 9, 2), .22, .100, .28, .62, seed=2), w([(-.05, 2.82), (-.9, 2.95), (-1.85, 2.80)], .32, .07, .80, .30, 1., seed=3), w([(.05, 2.84), (1.0, 2.95), (1.85, 2.82)], .32, .07, .92, .30, 1., seed=4),
            w(scrub(-1.0, .05, 2.02, 2.50, 7, 5), .22, .105, .78, .44, seed=5), w(scrub(.97, .0, 2.46, 2.02, 7, 6), .22, .100, .90, .42, seed=6), w([(-1.0, 2.14), (0, 2.08), (1.05, 2.16)], .33, .06, 1.22, .30, 1., seed=7)]
    button = [w(scrub(-1.0, 1.02, -3.02, -3.26, 9, 8), .19, .085, 1.06, .62, seed=8), w([(1.0, -3.2), (.1, -3.12), (-1.0, -3.18)], .24, .055, 1.62, .26, .8, seed=9)]
    palm = [w([(-1.6, -1.2), (-.2, -1.75), (1.6, -1.35)], .52, .085, .82, .46, seed=10), w([(1.5, -2.1), (.1, -2.25), (-1.5, -1.9)], .50, .075, 1.22, .42, seed=11), w([(-1.5, -.7), (0, -.95), (1.6, -.6)], .52, .065, 1.56, .44, seed=12)]
    return name, button, palm


class Inlay:
    """Letters in a sheet. work (0 to 1, everywhere): 0 they stand proud; pressed, they go flat and a little wide; rubbed, the sheet closes over them from the edges to a seam; at 1 nothing is left."""
    def __init__(o, dh, m, c_, seed=0): o.inside = distance_transform_edt(m > .5) * D; o.out = distance_transform_edt(m <= .5) * D; o.dh, o.c = dh, lin(c_); o.R = np.percentile(o.inside[o.inside > 0], 97); o.wide = gaussian_filter(dh, .035 / D); o.n = soft(.05, 80 + seed)
    def on(o, h, col, w, drag=None):
        """Pressed and rubbed away. drag: how far the thumb has pushed the sheet along, which takes the letters with it."""
        sd = np.where(o.out > 0, -o.out, o.inside); dh, wide = o.dh, o.wide
        if drag is not None:
            j = np.where(w > 0); i = np.s_[j[0].min():j[0].max() + 1, j[1].min():j[1].max() + 1] if len(j[0]) else np.s_[0:2, 0:2]; r0, r1 = np.indices(sd[i].shape).astype(np.float32); at = [r0 + i[0].start - drag[1][i] / D, r1 + i[1].start - drag[0][i] / D]; pull = lambda v: (lambda u: (u.__setitem__(i, map_coordinates(v, at, order=1, mode='nearest')), u)[1])(v.copy()); sd, dh, wide = pull(sd), pull(dh), pull(wide)
        a = step(0, .34, w); k = np.clip((w - .46) / .42, 0, 1); r = -.026 * a * (1 - step(0, .3, k)) + k * o.R * 1.15 + .005 * o.n * step(0, .2, k); show = step(-.005, .005, sd - r) * (k < 1); near = np.exp(-((sd - r) / .012) ** 2)
        seam = near * step(.02, .2, k) * step(1.0, .8, w) + np.exp(-((sd - o.R) / .016) ** 2) * step(.7, .88, w) * step(1, .9, w) * (sd > 0); return h + dh * (1 - a) + .30 * wide * a * (1 - k) - .016 * seam, col + (o.c - col) * show[..., None]
    def up(o, h, col, v):
        """Pushed up from beneath: first a swelling in the sheet, then the sheet thins, parts along the top and draws back to the foot."""
        sd = np.where(o.out > 0, -o.out, o.inside); rise = step(0, .5, v); tight = step(.42, .9, v); k = np.clip((v - .46) / .40, 0, 1); r = o.R * 1.1 * (1 - k) - .012 * k + .006 * o.n * step(0, .2, k) * step(1, .7, k); show = step(-.005, .005, sd - r) * (k > 0); lip = np.exp(-((sd - r + .012) / .010) ** 2) * step(0, .2, k) * step(1, .75, k)
        return h + rise * (1.25 * o.wide * (1 - tight) + o.dh * tight) + .010 * lip, col + (o.c - col) * show[..., None]


def sim():
    h0, c0, _ = c.full('fondant', 'home'); b0, cb, _ = c.bare('fondant', 'home'); flat = c.bare('fondant', 'gallery')[0]; hill = b0 - flat; base = flat
    diff = np.abs(c0 - cb).max(-1); top = GY > 1.2; dh = np.maximum(h0 - b0, 0); cream = lin(CREAM); brown = lin('#5a2413'); al = lambda t: np.clip(((c0 - cb) * (t - cb)).sum(-1) / np.maximum(((t - cb) ** 2).sum(-1), 1e-6), 0, 1); old = [Inlay(dh * top, al(cream) * top, CREAM, 0), Inlay(dh * ~top, al(brown) * ~top, '#5a2413', 1)]
    new = []
    for s, z, x, y, k, fat, sd, sk in (('Crown on a pillow', .47, 0, 2.75, CREAM, 1.12, 0, .52), ('Back home', .40, bx, by - .02, '#5a2413', .9, 9, .45)): W_ = Words(base, cb, s, z, x, y, k, fat, sd, sk); new.append((Inlay(W_.dh, W_.m[..., 0], k, 3 + sd), GX - x, W_.when))
    name, button, palm = rubs(); work = [np.zeros(h0.shape, np.float32) for _ in range(2)]; pal = np.zeros(h0.shape, np.float32); dent = np.zeros(h0.shape, np.float32); ridge = dent.copy(); opened = dent.copy(); U = [np.zeros((2,) + h0.shape, np.float32) for _ in range(2)]; uneven = 1 + .22 * np.clip(soft(.16, 90), -1.6, 1.6); SUB = 5; dt = 1 / FPS / SUB; out = []
    full = b0; zp, ins = slab(CAKE.at(0), -.16); ins = ins + .012 * soft(.3, 71); lipped = np.exp(-((ins + .06) / .10) ** 2) * .045 * (1 + .3 * soft(.3, 74)) * step(-1.5, -.4, -GY - 2.2); r = np.hypot(GX, (GY + 1.35) * 1.25); ruck = np.sin(r * 21 + 1.6 * soft(.5, 75)) * np.exp(-((r - 1.15) / .42) ** 2) * (.6 + .4 * soft(.35, 76))
    for n in range(N):
        for q in range(SUB):
            t = (n - 1 + (q + 1) / SUB) / FPS
            if t <= 0: continue
            dent *= math.exp(-dt / .20); ridge *= math.exp(-dt / .05)
            for group, field, rate, dr in ((name, work[0], 9.5, U[0]), (button, work[1], 8.5, U[1]), (palm, pal, 5., None)):
                for k in group:
                    g = k.dent(t)
                    if g: S, p, a, T = g; field[S] += p * k.work * rate * dt * uneven[S]; dent[S] = np.maximum(dent[S], p * k.depth); ridge[S] = np.maximum(ridge[S], a * k.depth * .42)
                    if g and dr is not None: dr[0][S] += (T[0] * .085 - dr[0][S]) * p * min(1, 9 * dt); dr[1][S] += (T[1] * .085 - dr[1][S]) * p * min(1, 9 * dt)
            sag = 1 - rhythm(t, ((0, 0), (.45, 0), (.9, .22), (1.5, .72), (2.1, .97), (2.4, 1), (3, 1))); left = sag * np.exp(-.75 * np.minimum(gaussian_filter(pal, 14), 2)); M = CAKE.at(t); full = base + hill * left
            if t < 1.2: zb, inn = slab(M, buried(t)); opened = np.maximum(opened, step(.15, .85, gaussian_filter(((inn > 0) & (zb > full + .012)).astype(np.float32), 2.)))
        fill = rhythm(t, ((0, 0), (.6, 0), (1.2, .45), (1.8, .92), (2.2, 1), (3, 1))) if t > 0 else 0; dep = step(-.03, .12, ins) * opened * (1 - fill); tgt = np.maximum(zp - 0, b0 - .11); h = full + np.minimum(tgt - b0, 0) * dep + lipped * rhythm(max(t, 0), ((0, 0), (.2, 0), (.6, 1), (1.0, .8), (2.0, 0), (3, 0)))
        h = h + ruck * .016 * rhythm(max(t, 0), ((0, 0), (.6, 0), (1.05, 1), (1.4, .8), (2.1, 0), (3, 0))); col = cb.copy()
        for I, w, end, u in zip(old, work, (1.62, 1.92), U):
            v = np.clip(np.maximum(gaussian_filter(w, 2), step(end - .55, end, t) * step(-.05, .02, gaussian_filter(I.dh, 8) - .0005)), 0, 1)
            if t < end: h, col = I.on(h, col, v, [gaussian_filter(q, 7) for q in u])
        for (I, gx, when_), a, b in zip(new, (1.50, 1.90), (2.62, 2.74)):                                  # pushed up from beneath, from the left, not quite evenly
            if t > a: s = (gx - gx[I.dh > .01].min()) / np.ptp(gx[I.dh > .01]); v = np.clip((t - a - (b - a - .52) * np.clip(s, 0, 1) ** .9 - .03 * soft(.22, 95)) / .52, 0, 1); h, col = I.up(h, col, v)
        out += [gaussian_filter(h - dent + ridge, .008 / D).astype(np.float32)[::2, ::2], np.clip(col, 0, 1).astype(np.float32)[::2, ::2]]
    return out
def draw(i, f): F = c.cached('f2-sim', sim); kit.reset(37); h, col = F[2 * i], F[2 * i + 1]; c.mesh(np.dstack([GX[::2, ::2], GY[::2, ::2], h]), col, scene.icing('fondant')); t = i / FPS; CAKE.put(t, buried(t))
def strip(name, F, pick, k=2):
    from PIL import Image; import knife; D0 = knife.D; knife.D = D0 * 2; a = [shade(F[2 * i], F[2 * i + 1], k) for i in pick]; knife.D = D0; Image.fromarray(np.hstack([np.pad(q, ((0, 0), (0, 6), (0, 0)), constant_values=255) for q in a])).save(name)
if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'sim':
        import time; t = time.time(); f = f'{c.WORK}/f2-sim.npz'; os.path.exists(f) and os.remove(f); F = c.cached('f2-sim', sim); print('sim', time.time() - t); strip(c.WORK + '/f2-a.png', F, [0, 4, 6, 8, 10, 12, 14]); strip(c.WORK + '/f2-b.png', F, [16, 18, 20, 23, 26, 29, 35])
    else: pages('f2-smooth-press', N, draw, FPS, a)
