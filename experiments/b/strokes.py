"""strokes.py: a palette knife that really moves icing. Used by every clip in which something is painted.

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
from scipy.ndimage import gaussian_filter, map_coordinates, gaussian_filter1d, grey_closing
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
    grain: depth of the drag lines. lip: ridge left where the knife lifts. level: the blade never rides higher than this,
    so it cuts into a heap instead of climbing it (0 scrapes down to the board). push: the blade is angled, so icing slides along it towards +u (left of travel; minus for right) and is left there as
    a bank (needs reach of about 2.2). feed: load it never falls below. wave: how much of the load shows in front of the blade. ease: hand's rhythm."""
    def __init__(o, path, w=.6, load=.25, tone='#f0a5b3', tone2=None, lift=.06, tilt=0., skew=0., flex=.35, rim=.035, dry=.022, grain=.004, lip=.05, wave=.7, seed=0, ease=(1.25, 1.5), keep=.92, press=0., level=9., push=0., reach=1.45, feed=0.):
        o.C = curve(path); o.w, o.lift, o.tilt, o.skew, o.flex, o.rim, o.dry, o.grain, o.lip, o.wave, o.ease, o.keep, o.press, o.level, o.push, o.reach, o.feed = w, lift, tilt, skew, flex, rim, dry, grain, lip, wave, ease, keep, press, level, push, reach, feed
        r = np.random.default_rng(seed + 1000); C = o.C; o.T = np.gradient(C, axis=0); o.T /= np.linalg.norm(o.T, axis=1)[:, None]; o.s = np.r_[0, np.cumsum(np.hypot(*np.diff(C, axis=0).T))]; o.L = o.s[-1]; dT = np.gradient(o.T, o.s, axis=0); o.bend = gaussian_filter1d(o.T[:, 0] * dT[:, 1] - o.T[:, 1] * dT[:, 0], 4, mode='nearest')
        o.u = np.arange(-reach * w, reach * w + DS, DS); o.uu = o.u / w; nu = len(o.u); o.pad = .25; o.sg = np.arange(-o.pad, o.L + o.pad, DS); ns = len(o.sg)
        wide = w / DS; o.half = 1 + .035 * line(r, ns, 30)[:, None] * (1, )                                           # the blade rocks, so the width changes
        o.fine = .6 * line(r, nu, 1.3) + .8 * line(r, nu, 3.2); o.broad = line(r, nu, wide * .22); o.fine2 = .6 * line(r, nu, 1.3) + .8 * line(r, nu, 3.2); o.mixg = step(-.8, .8, line(r, ns, 45))
        o.slow = line(r, ns, 28); o.quick = line(r, ns, 7); o.tear = .75 * cloth(r, (ns, nu), (20, 2.6)) + .75 * cloth(r, (ns, nu), (12, 8)); o.beads = np.stack([.85 * line(r, ns, 26) + .28 * line(r, ns, 7) for _ in (0, 1)]); o.lumps = cloth(r, (ns, nu), (12, wide * .13)); o.fold = cloth(r, (ns, nu), (7, wide * .16))
        o.a0 = .07 * w * o.broad + .012 * o.fine + w * (.30 * np.abs(o.uu) ** 3.5 + r.uniform(-.2, .2) * o.uu); o.a1 = o.L - .06 - .035 * w / .6 * np.abs(line(r, nu, wide * .12)) - .012 * o.fine2 - w * (.26 * np.clip(np.abs(o.uu), 0, 1.2) ** 3 + r.uniform(-.2, .2) * o.uu)
        o.q = load * np.clip(1 + .28 * o.broad, .25, 2) * step(1.06, .9, np.abs(o.uu)); c1, c2 = lin(tone), lin(tone2 or tone); m = step(-.5, .9, line(r, nu, wide * .16))[:, None]; o.cq = c1 * (1 - m) + c2 * m; o.cq = o.cq * (1 + .02 * o.fine[:, None]); o.i = 0; o.ref = None; o.zb = np.zeros(nu); o.seen = None
    def near(o, a, b):
        """The part of the page beside the path between a and b: how far along the stroke each point is, and how far to the side. A path may cross itself."""
        m = o.w * o.reach; e = abs(o.skew) * m + .06; i0, i1 = np.searchsorted(o.s, [a - e, b + e]); i0 = min(max(i0 - 2, 0), len(o.s) - 4); i1 = max(min(i1 + 2, len(o.s)), 4); C, T, g = o.C[i0:i1], o.T[i0:i1], o.s[i0:i1]
        t = m + .3; ix = np.where((X > C[:, 0].min() - t) & (X < C[:, 0].max() + t))[0]; iy = np.where((Y > C[:, 1].min() - t) & (Y < C[:, 1].max() + t))[0]
        if not len(ix) or not len(iy): return None
        S = np.s_[iy[0]:iy[-1] + 1, ix[0]:ix[-1] + 1]; gx, gy = GX[S], GY[S]; _, i = cKDTree(C).query(np.c_[gx.ravel(), gy.ravel()], distance_upper_bound=t * 1.5); far = (i == len(C)).reshape(gx.shape); i = np.minimum(i, len(C) - 1).reshape(gx.shape); dx, dy = gx - C[i, 0], gy - C[i, 1]
        u = -dx * T[i, 1] + dy * T[i, 0]; return S, np.where(far | (np.abs(u) > m), 1e3, g[i] + dx * T[i, 0] + dy * T[i, 1] - o.skew * u), u
    def ways(o, p):
        """Share of the path covered after share p of the time: a hand starts, runs and slows, unevenly."""
        if callable(o.ease): return float(np.clip(o.ease(p), 0, 1))
        a, b = o.ease; f = 1 - (1 - p ** a) ** b; return float(np.clip(f + .012 * np.sin(7 * p + o.L * 9) * p * (1 - p) * 4, 0, 1))


class Canvas:
    def __init__(o, h=None, col=None): o.h = (.006 * soft(.5, 31) if h is None else h).astype(np.float32).copy(); o.col = (np.ones(GX.shape + (3,)) * lin(BOARD) if col is None else col).astype(np.float32).copy(); o.laid = np.zeros(GX.shape, bool)
    def copy(o): c = Canvas(o.h, o.col); c.laid = o.laid.copy(); return c
    def strip(o, k, a, b):
        """The page as the blade meets it: rows along the stroke, columns across the blade."""
        s = k.sg[a:b, None] + k.skew * k.u[None]; j = np.clip(s, 0, k.L) / k.L * (len(k.C) - 1); i0 = np.clip(j.astype(int), 0, len(k.C) - 2); f = j - i0; over = (s - np.clip(s, 0, k.L))
        P = [k.C[i0, n] * (1 - f) + k.C[i0 + 1, n] * f for n in (0, 1)]; T = [k.T[i0, n] * (1 - f) + k.T[i0 + 1, n] * f for n in (0, 1)]; x = P[0] - T[1] * k.u + T[0] * over; y = P[1] + T[0] * k.u + T[1] * over; q = [(y - Y[0]) / D, (x - X[0]) / D]
        return map_coordinates(o.h, q, order=1, mode='nearest'), np.stack([map_coordinates(o.col[..., n], q, order=1, mode='nearest') for n in range(3)], -1)
    def lay(o, k, p=1.):
        """Carry stroke k on until share p of its time has gone."""
        end = len(k.sg) if p >= 1 else int((k.pad + k.ways(p) * k.L) / DS); a = k.i
        if end <= a: return o
        more = min(end + 12, len(k.sg)); old, oc = o.strip(k, a, more)
        if k.seen: n = min(len(k.seen[0]), len(old)); old[:n], oc[:n] = k.seen[0][:n], k.seen[1][:n]                # just ahead of the blade it uses what it saw before, not the edge of what it has laid
        k.seen = old[end - a:].copy(), oc[end - a:].copy(); old, oc = old[:end - a], oc[:end - a]
        new, nc = old.copy(), oc.copy(); hid = np.zeros(old.shape, np.float32); uu, w = k.uu, k.w; core = np.abs(uu) < .85; ends = [np.argmin(np.abs(uu + .95)), np.argmin(np.abs(uu - .95))]; edge = [np.abs(uu + .88) < .08, np.abs(uu - .88) < .08]; low = gaussian_filter1d(old, w / DS * .25, axis=1, mode='nearest'); 
        if k.ref is None: k.ref = np.percentile(old[: int(.5 / DS)][:, core], 55)
        for n in range(end - a):
            i = a + n; s = k.sg[i]; f = old[n]; here = np.percentile(f[core], 55); cap = k.level + .45 * (1 - step(0, .55, s)); k.ref += (min(here, cap) - k.ref) * DS / .22; J = np.clip(1 - np.interp(s, k.s, k.bend) * k.u, .02, 5); q = k.q; v = np.clip(s / k.L, 0, 1); up = step(k.L - .28, k.L - .03, s)
            on = step(k.half[i, 0] * 1.03, k.half[i, 0] * .97, np.abs(uu)) * step(-.012, .012, s - k.a0) * step(.012, -.012, s - k.a1); film = k.lift * (.22 + .95 * q / (q + .07)); fine = k.fine * (1 - k.mixg[i]) + k.fine2 * k.mixg[i]
            z = k.ref + k.flex * (np.minimum(low[n], max(k.ref, cap)) - k.ref) + .35 * max(0, here - cap) * uu ** 2 + film * (1 + .16 * k.slow[i]) + k.grain * fine * (.45 + .55 * np.clip(q / .1, 0, 1)) + .008 * k.broad + k.tilt * uu * w - .016 * (1 - uu ** 2) + .05 * k.lumps[i] * film - k.press * step(0, .3, s)
            z += .55 * k.lift * np.exp(-((s - k.a0) / .07) ** 2) + k.lip * up * np.clip(q / .06, 0, 1.4) * (1 + .35 * k.lumps[i]) * np.exp(-((s - k.a1 + .035) / .06) ** 2)
            g = z - f; wet = step(-.35, .35, q / k.dry - .55 + .55 * k.tear[i] - np.clip(g / .10, 0, 1.5) * (1.4 - np.clip(q / .12, 0, 1.4))); cut = np.where(g < 0, -g, 0) * on; add = np.where(g > 0, np.minimum(g, q / DS * .5 / J), 0) * wet * on; t = f - cut * (.35 + .65 * np.clip(.4 + wet, 0, 1)) + add
            got = np.maximum(f - t, 0) * DS * k.keep * J; have = q + got + 1e-5; k.cq = k.cq + (oc[n] - k.cq) * np.clip(got / have * .8, 0, 1)[:, None]; q = np.maximum(q + got - add * DS * J, 0)
            cover = np.clip(np.where(g > 0, add / .010, .55 * wet * on), 0, 1)[:, None]; c = oc[n] * (1 - cover) + k.cq * (1 + .012 * fine[:, None]) * cover; hide = cover[:, 0]
            for e, side in enumerate((-1, 1)):
                if k.push * side > 0: continue
                #                                        # the rims
                qe = q[edge[e]].mean(); fat = np.clip(qe / .07, 0, 1.9) * step(.012, .05, qe); r = k.rim * fat * np.clip(.9 + .55 * k.beads[e, i], .05, 2.2) * (1 + side * k.tilt * 3) * step(-.02, .07, s - k.a0[ends[e]]) * step(.0, -.12, s - k.a1[ends[e]]); wd = .035 + .045 * np.sqrt(fat); x = (uu * side - k.half[i, 0]) * w; bell = np.where(x < 0, np.exp(-(x / (wd * .8)) ** 2), np.sqrt(np.clip(1 - (x / (wd * 1.15)) ** 2, 0, 1)))
                foot = np.where(x > 0, f, t); top = foot + (r + np.clip(z[np.argmin(np.abs(x))] - foot, 0, .06) * (x > 0)) * bell; m = (r > .002) * (top > t) * (bell > .02); t = np.where(m, top, t); cr = k.cq[np.argmin(np.abs(x + .06))]; b = np.where(m & (x > -.01), np.clip((top - f) / .012, 0, 1), 0); c = c + (cr - c) * b[:, None]; hide = 1 - (1 - hide) * (1 - b); q = q - q * edge[e] * np.clip(r * wd * DS * 1.4 / (qe * w * .16 + 1e-4), 0, .2)
            if k.push:                                                                 # what slides off the end of an angled blade stays behind as a bank
                q = np.maximum(q, k.feed * on); d = int(np.sign(k.push)); j = min(abs(k.push), 1); e = np.argmin(np.abs(uu - d * .97)); area = q[e] * j; q = q + j * (np.roll(q, d) - q); k.cq = k.cq + j * (np.roll(k.cq, d, 0) - k.cq); wd = .06 + 1.15 * np.sqrt(area); x = (uu * d - k.half[i, 0]) * w; bank = np.where(x > -.02, np.clip(1 - (np.maximum(x, 0) / wd) ** 1.7, 0, 1), 0); bank *= area / max((bank * J).sum() * DS, 1e-6)
                t = t + bank; b = np.clip(bank / .015, 0, 1); c = c + (k.cq[e] - c) * b[:, None]; hide = 1 - (1 - hide) * (1 - b)
            q = gaussian_filter1d(q, 1.1, mode='constant'); k.q = np.where(np.abs(uu) < 1.05, q, 0); k.cq = gaussian_filter1d(k.cq, .22, axis=0, mode='nearest'); new[n], nc[n], hid[n] = t, c, hide; k.zb = z
        k.i = end; W_ = k.near(k.sg[a], k.sg[end - 1])
        if not W_: return o
        S, s, u = W_; m = (s >= k.sg[a] - DS / 2) & (s < k.sg[end - 1] + DS / 2); at = [np.clip((s[m] - k.sg[a]) / DS, 0, end - a - 1), (u[m] - k.u[0]) / DS]; take = lambda v: map_coordinates(v, at, order=1, mode='nearest'); H, Q, L_ = o.h[S], o.col[S], o.laid[S];
        w = take(step(0, .004, np.abs(new - old)).astype(np.float32)); dh = (take(new) - H[m]) * w; H[m] += dh; L_[m] |= np.abs(dh) > .004                   # what is laid replaces what was there, so nothing sharp below shows through
        w = take(hid)[:, None]; dc = np.stack([take(nc[..., n] - oc[..., n] * (1 - hid)) for n in range(3)], -1) - Q[m] * w; Q[m] += dc; return o
    def show(o, *live):
        """The page now, with the wave of icing standing in front of each blade still at work."""
        h, col = o.h.copy(), o.col.copy()
        for k in live:
            if k.i <= 0 or k.i >= len(k.sg): continue
            W_ = k.near(k.sg[k.i] - .75, k.sg[k.i] + 1.4)
            if not W_: continue
            s0 = k.sg[k.i]; S, s, u = W_; q = gaussian_filter1d(k.q, .13 * k.w / DS) * (1 + .16 * k.fold[k.i]); size = step(-.10, .25, s0) * step(k.L + .02, k.L - .45, s0) ** .5; A = np.sqrt(np.maximum(q, 0) * k.wave) * size * np.clip(1 - (np.abs(k.uu) / 1.22) ** 4, 0, 1) ** .6; A = gaussian_filter1d(A, 8); B = 1.05 * gaussian_filter1d(A * (1 + .10 * k.lumps[k.i]), 5) + .02
            m = (s > s0 - .75) & (s < s0 + B.max() + .02) & (np.abs(u) < min(1.35, k.reach) * k.w); x = (u[m] - k.u[0]) / DS; crest = .34 * B + .07 * k.w * gaussian_filter1d(k.fold[k.i], 8); a, b, zb, cr = (np.interp(x, np.arange(len(k.u)), v) for v in (A, B, k.zb, crest)); d = s[m] - s0 - cr; b = np.maximum(b - cr, .02); f = h[S][m]
            ahead = np.sqrt(np.clip(1 - (np.clip(d, 0, 9) / b) ** 2, 0, 1)); back = 1 - step(0, 1, np.clip(-d, 0, 9) / (.07 + .85 * a)); crease = 1 + .035 * np.sin(d / b * 9 + 3 * np.interp(x, np.arange(len(k.u)), k.fold[k.i])) * step(.05, .4, d / b); top = np.where(d > 0, f * .55 + np.minimum(zb, f + .1) * .45 * ahead + a * ahead * crease + f * .45 * (1 - ahead), f + (a + .45 * np.clip(zb - f, 0, .1)) * back); on = (top > f) & (a > .012) & ((d <= 0) | (ahead > 0)); H = h[S]; lump = np.zeros(H.shape, np.float32); lump[m] = np.where(on, top - f, 0); was = f.copy(); full = H + lump; near = step(.02, .5, gaussian_filter((lump > .015).astype(np.float32), .05 / D)); H[:] = full * (1 - near) + gaussian_filter(full, .045 / D) * near; top = H[m]; f = was; on = top > f + .002  # icing has no corners
           
            c = np.stack([np.interp(x, np.arange(len(k.u)), k.cq[:, n]) for n in range(3)], -1); Q = col[S]; v = Q[m]; mix = step(.0, .05, top - f)[:, None]; Q[m] = v + (c - v) * mix
        return settle(h, col)


def settle(h, col):
    """Icing closes over cracks too narrow to stand open, and sharp edges soften."""
    n = int(.055 / D) | 1; k = np.hypot(*np.mgrid[-(n // 2):n // 2 + 1, -(n // 2):n // 2 + 1]) <= n / 2; g = gaussian_filter(h, 1.2); d = grey_closing(g[::2, ::2], footprint=k[::2, ::2]); d = np.clip(np.repeat(np.repeat(d, 2, 0), 2, 1)[:h.shape[0], :h.shape[1]] - g, 0, None); a = gaussian_filter(step(.004, .016, d), 1.5); w = np.exp(np.clip(-d / .006, -30, 0)); near = np.stack([gaussian_filter(col[..., n] * w, 4) for n in range(3)], -1) / (gaussian_filter(w, 4)[..., None] + 1e-6)
    return gaussian_filter(h + d * .85, .012 / D), np.clip(col + (near - col) * a[..., None], 0, 1)


def slump(c, most=1.1, times=30, k=6):
    """A heap too steep to stand sinks and spreads until its sides are no steeper than `most`. Volume is kept."""
    ny, nx = c.h.shape; a = c.h[::k, ::k].copy(); b = a.copy(); d = D * k
    for _ in range(times):
        for ax in (0, 1): g = np.diff(b, axis=ax); f = .22 * np.sign(g) * np.clip(np.abs(g) - most * d, 0, None); p = [(0, 0), (0, 0)]; p[ax] = (0, 1); q = [(0, 0), (0, 0)]; q[ax] = (1, 0); b += np.pad(f, p) - np.pad(f, q)
    if np.abs(b - a).max() > 1e-3: yy, xx = np.meshgrid(np.arange(ny) / k, np.arange(nx) / k, indexing='ij'); c.h += map_coordinates(b - a, [yy, xx], order=1, mode='nearest') * step(.14, .30, np.maximum(c.h, map_coordinates(b, [yy, xx], order=1, mode='nearest')))
    return c


def film(canvas, plan, n, fps, steep=None, first=0):
    """plan: (stroke, second it starts, seconds it takes), in the order laid. Gives the page at each of n frames. Strokes under way at once are advanced in small turns."""
    for f in range(first, n):
        t1 = f / fps; t0 = t1 - 1 / fps
        for t in np.linspace(t0, t1, 4)[1:]:
            for k, a, d in plan:
                if t > a and k.i < len(k.sg): canvas.lay(k, min(1, (t - a) / d))
        if steep: slump(canvas, steep)
        yield canvas.show(*[k for k, a, d in plan if a < t1 < a + d])
def filmed(work, name, make, n, fps, steep=None, bite=6):
    """The same, worked out a few frames at a time and kept in files, so that it can be broken off and carried on. make() gives (canvas, plan). Returns get(i): height and colour of frame i on every second point."""
    import os, pickle; at = lambda b: f'{work}/{name}-{b:02d}.pkl'; todo = [b for b in range(0, n, bite) if not os.path.exists(at(b))]
    if todo:
        b = todo[0]; canvas, plan = make() if b == 0 else pickle.load(open(at(b - bite), 'rb'))[1]
        for b in range(b, n, bite):
            out = [(h[::2, ::2].astype(np.float32), c[::2, ::2].astype(np.float32)) for h, c in film(canvas, plan, min(b + bite, n), fps, steep, b)]; pickle.dump((out, (canvas, plan)), open(at(b) + '.part', 'wb')); os.replace(at(b) + '.part', at(b)); print(name, b + len(out), 'icing', round(float(canvas.h.sum()) * D * D, 2), flush=True)
    kept = {}
    def get(i):
        b = i // bite * bite
        if b not in kept: kept.clear(); kept[b] = pickle.load(open(at(b), 'rb'))[0]
        return kept[b][i - b]
    return get
def shade(h, col, k=4):
    """A quick look without the renderer: light from the top left."""
    h, col = h[::k, ::k], col[::k, ::k]; gy, gx = np.gradient(h, D * k); N = np.dstack([-gx, -gy, np.ones_like(h)]); N /= np.linalg.norm(N, axis=2)[..., None]; l = np.array([-.5, .62, .6]); l /= np.linalg.norm(l); d = np.clip(N @ l, 0, 1); hv = l + (0, 0, 1); hv /= np.linalg.norm(hv); sp = np.clip(N @ hv, 0, 1) ** 40
    b = int(.5 / D / k); return (np.clip((col * (.45 + .85 * d[..., None]) + .10 * sp[..., None]), 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)[::-1][b:-b, b:-b]
