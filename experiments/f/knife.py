"""knife.py (a pinned copy of experiments/b/strokes.py): a palette knife that really moves icing. Used by every clip in which something is painted.

A stroke is worked out by walking a blade along its path. Each point of the blade carries some icing. Where the page stands above the blade it is scraped
off and joins what the blade carries; where the page is lower it is filled, while the blade still has icing; at the ends of the blade it squeezes out
as rims. As the load runs down the layer thins and tears over whatever is below. A stroke may be stopped anywhere and carried on: what is still on the
blade then stands in front of it as a wave.

    c = Canvas()                                       # a bare board; or Canvas(h, col) to paint over any page (scene's grid, linear colour)
    s = Stroke([(-2, 1), (0, 1.3), (2, 1)], w=.6, load=.25, tone='#f0a5b3', seed=3)
    c.lay(s)                                           # the whole stroke, or
    c.lay(s, .4); h, col = c.show(s)                   # as far as 40% of the way, and what it looks like with the wave on the blade
    for h, col in film(c, [(s, t0, seconds), ...], n, fps): ...
"""
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates, gaussian_filter1d
from scipy.spatial import cKDTree
from scene import D, X, Y, GX, GY, lin, step, soft
BOARD = '#fbf1e2'; DS = .010
def line(r, n, sm): a = gaussian_filter1d(r.standard_normal(n), sm, mode='nearest'); return (a - a.mean()) / a.std()
def cloth(r, shape, sm): a = gaussian_filter(r.standard_normal(shape), sm, mode='nearest'); return (a - a.mean()) / a.std()
def curve(P, n=500):
    """A smooth path through the given points (Catmull-Rom), evenly spaced."""
    P = np.array(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]): t = np.linspace(0, 1, 80, endpoint=False)[:, None]; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    C = np.vstack(out + [P[-1:]]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(C, axis=0).T))]; u = np.linspace(0, s[-1], n); C = np.c_[np.interp(u, s, C[:, 0]), np.interp(u, s, C[:, 1])]; k = max(1, n * .02); return gaussian_filter1d(C, k, axis=0, mode='nearest')


class Stroke:
    """path: points it passes through. w: half the blade's width. load: icing on the blade (height times length, so .25 lays .06 for about 4 units).
    lift: how thick it lays while loaded. tilt: one end of the blade held higher. skew: blade turned from square to its path. flex: how far the blade
    bends to what is below. rim: icing squeezed out at the ends. dry: load at which it starts to tear. tone, tone2: colours not quite mixed on the blade.
    grain: depth of the drag lines. lip: ridge left where the knife lifts. wave: how much of the load shows in front of the blade. ease: hand's rhythm."""
    def __init__(o, path, w=.6, load=.25, tone='#f0a5b3', tone2=None, lift=.06, tilt=0., skew=0., flex=.35, rim=.035, dry=.022, grain=.004, lip=.05, wave=.7, seed=0, ease=(1.25, 1.5), keep=.92, press=0., wipe=0., pick=1.):
        o.C = curve(path); o.w, o.lift, o.tilt, o.skew, o.flex, o.rim, o.dry, o.grain, o.lip, o.wave, o.ease, o.keep, o.press = w, lift, tilt, skew, flex, rim, dry, grain, lip, wave, ease, keep, press
        o.wipe, o.pick = wipe, pick  # pick: how readily what it scrapes off colours what it lays.
        # added here: 1 takes everything that stands above the blade, colour and all
        r = np.random.default_rng(seed + 1000); C = o.C; o.T = np.gradient(C, axis=0); o.T /= np.linalg.norm(o.T, axis=1)[:, None]; o.s = np.r_[0, np.cumsum(np.hypot(*np.diff(C, axis=0).T))]; o.L = o.s[-1]
        o.u = np.arange(-1.45 * w, 1.45 * w + DS, DS); o.uu = o.u / w; nu = len(o.u); o.pad = .25; o.sg = np.arange(-o.pad, o.L + o.pad, DS); ns = len(o.sg)
        wide = w / DS; o.half = 1 + .035 * line(r, ns, 30)[:, None] * (1, )                                           # the blade rocks, so the width changes
        o.fine = .6 * line(r, nu, 1.3) + .8 * line(r, nu, 3.2); o.broad = line(r, nu, wide * .22); o.fine2 = .6 * line(r, nu, 1.3) + .8 * line(r, nu, 3.2); o.mixg = step(-.8, .8, line(r, ns, 45))
        o.slow = line(r, ns, 28); o.quick = line(r, ns, 7); o.tear = .75 * cloth(r, (ns, nu), (16, 1.6)) + .65 * cloth(r, (ns, nu), (9, 6)); o.beads = np.stack([line(r, ns, 6), line(r, ns, 6)]); o.lumps = cloth(r, (ns, nu), (12, wide * .13)); o.fold = cloth(r, (ns, nu), (5, wide * .10))
        o.a0 = .05 * o.broad + .012 * o.fine; o.a1 = o.L - .06 - .035 * w / .6 * np.abs(line(r, nu, wide * .12)) - .012 * o.fine2 - .10 * w * np.clip(o.uu ** 2, 0, 1)
        o.q = load * np.clip(1 + .28 * o.broad, .25, 2) * step(1.06, .9, np.abs(o.uu)); c1, c2 = lin(tone), lin(tone2 or tone); m = step(-.5, .9, line(r, nu, wide * .16))[:, None]; o.cq = c1 * (1 - m) + c2 * m; o.cq = o.cq * (1 + .02 * o.fine[:, None]); o.i = 0; o.ref = None; o.zb = np.zeros(nu); o.where = o.mine = None
    def find(o):
        """For each point of the page near the path: how far along the stroke it is and how far to the side."""
        if o.where is None:
            m = o.w * 1.45; C = o.C; ix = np.where((X > C[:, 0].min() - m) & (X < C[:, 0].max() + m))[0]; iy = np.where((Y > C[:, 1].min() - m) & (Y < C[:, 1].max() + m))[0]; o.S = np.s_[iy[0]:iy[-1] + 1, ix[0]:ix[-1] + 1] if len(ix) and len(iy) else None
            if o.S: gx, gy = GX[o.S], GY[o.S]; _, i = cKDTree(C).query(np.c_[gx.ravel(), gy.ravel()], distance_upper_bound=m * 1.35); i = np.minimum(i, len(C) - 1).reshape(gx.shape); dx, dy = gx - C[i, 0], gy - C[i, 1]; T = o.T[i]; u = -dx * T[..., 1] + dy * T[..., 0]; a = o.s[i] + dx * T[..., 0] + dy * T[..., 1]; a = a - o.skew * u; a = np.where(np.abs(u) > m, 1e3, a); o.where = a, u
            else: o.where = ()
        return o.where
    def ways(o, p):
        """Share of the path covered after share p of the time: a hand starts, runs and slows, unevenly."""
        a, b = o.ease; f = 1 - (1 - p ** a) ** b; return float(np.clip(f + .012 * np.sin(7 * p + o.L * 9) * p * (1 - p) * 4, 0, 1))


class Canvas:
    def __init__(o, h=None, col=None): o.h = (.006 * soft(.5, 31) if h is None else h).astype(np.float32).copy(); o.col = (np.ones(GX.shape + (3,)) * lin(BOARD) if col is None else col).astype(np.float32).copy(); o.laid = np.zeros(GX.shape, bool)
    def copy(o): c = Canvas(o.h, o.col); c.laid = o.laid.copy(); return c
    def strip(o, k, a, b):
        """The page as the blade meets it: rows along the stroke, columns across the blade."""
        s = k.sg[a:b, None] + k.skew * k.u[None]; j = np.clip(s, 0, k.L) / k.L * (len(k.C) - 1); i0 = np.clip(j.astype(int), 0, len(k.C) - 2); f = j - i0; over = (s - np.clip(s, 0, k.L))
        P = [k.C[i0, n] * (1 - f) + k.C[i0 + 1, n] * f for n in (0, 1)]; T = [k.T[i0, n] * (1 - f) + k.T[i0 + 1, n] * f for n in (0, 1)]; x = P[0] - T[1] * k.u + T[0] * over; y = P[1] + T[0] * k.u + T[1] * over; q = [(y - Y[0]) / D, (x - X[0]) / D]
        W_ = k.find(); H, Q = o.h, o.col
        if W_ and k.mine is not None: H, Q = H.copy(), Q.copy(); n = np.abs(W_[0] - k.sg[a]) < 4 * DS; H[k.S][n] -= k.mine[0][n]; Q[k.S][n] -= k.mine[1][n]             # as if this stroke had not begun, so that stopping and starting leaves no seam
        return map_coordinates(H, q, order=1, mode='nearest'), np.stack([map_coordinates(Q[..., n], q, order=1, mode='nearest') for n in range(3)], -1)
    def lay(o, k, p=1.):
        """Carry stroke k on until share p of its time has gone."""
        end = len(k.sg) if p >= 1 else int((k.pad + k.ways(p) * k.L) / DS); a = k.i
        if end <= a: return o
        old, oc = o.strip(k, a, end); new, nc = old.copy(), oc.copy(); Th, Tc = np.ones_like(old), np.ones_like(old); uu, w = k.uu, k.w; core = np.abs(uu) < .85; edge = [np.abs(uu + .88) < .08, np.abs(uu - .88) < .08]; low = gaussian_filter1d(old, w / DS * .25, axis=1, mode='nearest')
        if k.ref is None: k.ref = np.percentile(old[: int(.5 / DS)][:, core], 55)
        for n in range(end - a):
            i = a + n; s = k.sg[i]; f = old[n]; k.ref += (np.percentile(f[core], 55) - k.ref) * DS / .22; q = k.q; v = np.clip(s / k.L, 0, 1); up = step(k.L - .28, k.L - .03, s)
            on = step(k.half[i, 0] * 1.03, k.half[i, 0] * .97, np.abs(uu)) * step(-.012, .012, s - k.a0) * step(.012, -.012, s - k.a1); film = k.lift * (.22 + .95 * q / (q + .07)); fine = k.fine * (1 - k.mixg[i]) + k.fine2 * k.mixg[i]
            z = k.ref + k.flex * (low[n] - k.ref) + film * (1 + .16 * k.slow[i]) + k.grain * fine * (.45 + .55 * np.clip(q / .1, 0, 1)) + .008 * k.broad + k.tilt * uu * w - .016 * (1 - uu ** 2) + .05 * k.lumps[i] * film - k.press * step(0, .3, s)
            z += .55 * k.lift * np.exp(-((s - k.a0) / .07) ** 2) + k.lip * up * np.clip(q / .06, 0, 1.4) * (1 + .35 * k.lumps[i]) * np.exp(-((s - k.a1 + .035) / .06) ** 2)
            g = z - f; wet = step(-.35, .35, q / k.dry - .55 + .55 * k.tear[i] - np.clip(g / .10, 0, 1.5) * (1.4 - np.clip(q / .12, 0, 1.4))); cut = np.where(g < 0, -g, 0) * on; add = np.where(g > 0, np.minimum(g, q / DS * .5), 0) * wet * on; t = f - cut * np.maximum(k.wipe, .35 + .65 * np.clip(.4 + wet, 0, 1)) + add
            got = np.maximum(f - t, 0) * DS * k.keep; have = q + got + 1e-5; k.cq = k.cq + (oc[n] - k.cq) * np.clip(got / have * .8 * k.pick, 0, .9)[:, None]; q = np.maximum(q + got - add * DS, 0)
            cover = np.clip(np.where(g > 0, np.maximum(add / .010, k.wipe * .9 * on), np.maximum(.55 * wet, k.wipe * .985) * on), 0, 1)[:, None]; c = oc[n] * (1 - cover) + k.cq * (1 + .012 * fine[:, None]) * cover
            Th[n] = np.clip(np.where(np.abs(g) > 1e-4, (z - t) / np.where(np.abs(g) > 1e-4, g, 1), 1 - on), 0, 1); Tc[n] = 1 - cover[:, 0]
            for e, side in enumerate((-1, 1)):                                          # the rims
                qe = q[edge[e]].mean(); fat = np.clip(qe / .07, 0, 1.9); r = k.rim * fat * np.clip(1 + .38 * k.beads[e, i], .2, 2) * (1 + side * k.tilt * 3) * step(-.03, .06, s) * step(k.L - .04, k.L - .16, s); wd = .035 + .045 * np.sqrt(fat); x = (uu * side - k.half[i, 0]) * w; bell = np.where(x < 0, np.exp(-(x / (wd * .8)) ** 2), np.sqrt(np.clip(1 - (x / (wd * 1.15)) ** 2, 0, 1)))
                foot = np.where(x > 0, f, t); top = foot + (r + np.clip(z[np.argmin(np.abs(x))] - foot, 0, .06) * (x > 0)) * bell; m = (r > .002) * (top > t) * (bell > .02); t = np.where(m, top, t); cr = k.cq[np.argmin(np.abs(x + .06))]; over = np.where(m & (x > -.01), np.clip((top - f) / .012, 0, 1), 0); c = c + (cr - c) * over[:, None]; Tc[n] *= 1 - over; q = q - q * edge[e] * np.clip(r * wd * DS * 1.4 / (qe * w * .16 + 1e-4), 0, .2)
            q = gaussian_filter1d(q, 1.1, mode='constant'); k.q = np.where(np.abs(uu) < 1.05, q, 0); k.cq = gaussian_filter1d(k.cq, .22, axis=0, mode='nearest'); new[n], nc[n] = t, c; k.zb = z
        k.i = end; W_ = k.find()
        if not W_: return o
        s, u = W_; m = (s >= k.sg[a] - DS / 2) & (s < k.sg[end - 1] + DS / 2); at = [np.clip((s[m] - k.sg[a]) / DS, 0, end - a - 1), (u[m] - k.u[0]) / DS]; get = lambda v: map_coordinates(v, at, order=1, mode='nearest'); H = o.h[k.S]; dh = H[m] * (get(Th) - 1) + get(new - old * Th); H[m] += dh; k.mine = k.mine or (np.zeros(s.shape, np.float32), np.zeros(s.shape + (3,), np.float32)); k.mine[0][m] = dh; L_ = o.laid[k.S]; L_[m] |= np.abs(dh) > .004; Q = o.col[k.S]; keep = get(Tc); dc = np.stack([Q[m][:, n] * (keep - 1) + get(nc[..., n] - oc[..., n] * Tc) for n in range(3)], -1); Q[m] += dc; k.mine[1][m] = dc  # what shows through is the page itself, at its own sharpness; return o
    def show(o, *live):
        """The page now, with the wave of icing standing in front of each blade still at work."""
        h, col = o.h.copy(), o.col.copy()
        for k in live:
            W_ = k.find()
            if not W_ or k.i <= 0 or k.i >= len(k.sg): continue
            s0 = k.sg[k.i]; s, u = W_; q = gaussian_filter1d(k.q, 5) * (1 + .16 * k.fold[k.i]); size = step(-.10, .25, s0) * step(k.L + .02, k.L - .45, s0) ** .5; A = np.sqrt(np.maximum(q, 0) * k.wave) * size * np.clip(1.12 - 1.1 * np.abs(k.uu) ** 3, 0, 1); A = gaussian_filter1d(A, 6); B = 1.15 * A * (1 + .16 * k.lumps[k.i]) + .02
            m = (s > s0 - .22) & (s < s0 + B.max() + .02) & (np.abs(u) < 1.35 * k.w); x = (u[m] - k.u[0]) / DS; a, b, zb = (np.interp(x, np.arange(len(k.u)), v) for v in (A, B, k.zb)); d = s[m] - s0; f = h[k.S][m]
            ahead = np.sqrt(np.clip(1 - (np.clip(d, 0, 9) / b) ** 2, 0, 1)); back = np.exp(-(np.clip(-d, 0, 9) / (.03 + .16 * a)) ** 2); crease = 1 + .05 * np.sin(d / b * 9 + 3 * np.interp(x, np.arange(len(k.u)), k.fold[k.i])) * step(.05, .4, d / b); top = np.where(d > 0, f * .55 + np.minimum(zb, f + .1) * .45 + a * ahead * crease, f + a * .92 * back); on = (top > f) & (a > .012) & ((d <= 0) | (ahead > 0)); H = h[k.S]; v = H[m]; v[on] = top[on]; H[m] = v
            c = np.stack([np.interp(x, np.arange(len(k.u)), k.cq[:, n]) for n in range(3)], -1); Q = col[k.S]; v = Q[m]; mix = np.clip((top - f) / .02, 0, 1)[:, None] * on[:, None]; Q[m] = v + (c - v) * mix
        return gaussian_filter(h, .011 / D), np.clip(col, 0, 1)


def film(canvas, plan, n, fps, lead=0):
    """plan: (stroke, second it starts, seconds it takes), in the order laid. Gives the page at each of n frames. Strokes under way at once are advanced in small turns."""
    for f in range(n):
        t1 = f / fps; t0 = t1 - 1 / fps
        for t in np.linspace(t0, t1, 4)[1:]:
            for k, a, d in plan:
                if t > a and k.i < len(k.sg): canvas.lay(k, min(1, (t - a) / d))
        yield canvas.show(*[k for k, a, d in plan if a < t1 < a + d])
def shade(h, col, k=4):
    """A quick look without the renderer: light from the top left."""
    h, col = h[::k, ::k], col[::k, ::k]; gy, gx = np.gradient(h, D * k); N = np.dstack([-gx, -gy, np.ones_like(h)]); N /= np.linalg.norm(N, axis=2)[..., None]; l = np.array([-.5, .62, .6]); l /= np.linalg.norm(l); d = np.clip(N @ l, 0, 1); hv = l + (0, 0, 1); hv /= np.linalg.norm(hv); sp = np.clip(N @ hv, 0, 1) ** 40
    b = int(.5 / D / k); return (np.clip((col * (.45 + .85 * d[..., None]) + .10 * sp[..., None]), 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)[::-1][b:-b, b:-b]
