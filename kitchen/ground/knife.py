"""knife.py: icing spread by one palette knife, from one big dollop. The film and the finished surface are the same piece of work: the surface is what the last stroke leaves.

  python knife.py tall|wide plan OUT.png      quick grey-shaded strips, no Blender
Strokes are written down in PLAN as a person would do them. plough.c moves the icing.
"""
import os, sys, math, ctypes, subprocess, numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.environ.get('EXP_WORK', '/tmp')
step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
lin = lambda c: np.array([((int(c[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 for i in (1, 3, 5)])
TRACE = None                                                                   # strokes.py sets this to watch every blade step
PINK, YELLOW, BOARD = lin('#f0a3b2'), lin('#f6c445'), lin('#f7ece0'); TIP = math.radians(22)
def lib():
    so = f'{WORK}/plough-{int(os.path.getmtime(HERE + "/plough.c"))}.so'
    if not os.path.exists(so): subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math', '-shared', '-fPIC', '-o', so + '.part', HERE + '/plough.c', '-lm'], check=True); os.replace(so + '.part', so)
    f = ctypes.CDLL(so).step_blade; P = np.ctypeslib.ndpointer(np.float32, flags='C'); d = ctypes.c_double; i = ctypes.c_int; f.argtypes = [P, P, P, i, i] + [d] * 12 + [i, P, P, P, d, d]; f.restype = d; return f


class Shape:
    """A place to ice: its size, where the cake will stand, the button, and the strokes. Times are in seconds."""
    def __init__(s, name, D):
        s.name, s.D = name, D
        # A line of the plan is one of: 'pipe' (a swirl of icing is piped: t0, t1, x, y, half across, half down, height), 'knife' (t0, t1, path, half the blade, height above the wanted surface at the start and at the end, turn of the blade, icing already on the knife), 'mound' (the heap the cake stands in, piped as a swirl).
        if name == 'tall':
            s.W, s.H, s.cake, s.button = 3.9, 8.44, (0, -1.40), (0, -3.15); w = 1.14; s.ledge = (1.30, .80, .46, .62)
            s.plan = [('pipe', .0, .42, .02, .10, 1.50, 1.85, 1.25),
                ('knife', .50, .80, [(-.55, -1.1), (-.80, 1.6), (-.92, 5.0)], w, (.34, .03), .10, 0), ('knife', .90, 1.20, [(.55, -1.0), (.86, 1.6), (.96, 5.0)], w, (.26, .03), -.09, 0),
                ('knife', 1.30, 1.58, [(-.50, .9), (-.80, -1.6), (-.92, -5.0)], w, (.24, .02), .09, 0), ('knife', 1.68, 1.94, [(.50, .8), (.82, -1.6), (.96, -5.0)], w, (.16, .02), -.10, 0),
                *[('knife', 2.02 + .29 * i, 2.02 + .29 * i + .255, [(-x * 3.1, y0), (0, y1), (x * 3.1, y2)], hw, (0, 0), k, ld) for i, (y0, y1, y2, x, hw, k, ld) in enumerate([(3.30, 3.62, 3.35, 1, 1.06, .12, .26), (1.62, 1.95, 2.02, -1, 1.00, -.10, .26), (.38, .02, .22, 1, 1.05, .09, .30), (-1.95, -1.52, -1.62, -1, 1.05, -.12, .42), (-3.40, -3.62, -3.30, 1, 1.20, .10, .55)])],
                ('mound', 3.54, 3.98)]
            s.yellow = (4.08, 4.34, [(-1.30, -3.19), (0, -3.10), (1.34, -3.14)], .36)
        else:
            s.W, s.H, s.cake, s.button = 13.4, 5.6, (2.0, -1.20), (-2.0, -1.55); w = 1.62; s.ledge = (1.42, 1.05, .50, .85)
            s.plan = [('pipe', .0, .45, -.10, .0, 1.95, 3.25, 1.75),
                ('knife', .53, .93, [(1.2, 1.15), (-3, 1.45), (-7.6, 1.40)], w, (.42, .03), .10, 0), ('knife', 1.03, 1.42, [(-.9, 1.05), (3, 1.42), (7.6, 1.40)], w, (.34, .03), -.09, 0),
                ('knife', 1.52, 1.92, [(1.1, -1.10), (-3, -1.42), (-7.6, -1.40)], w, (.30, .02), -.09, 0), ('knife', 2.02, 2.40, [(-.9, -1.05), (3, -1.42), (7.6, -1.40)], w, (.24, .02), .10, 0),
                *[('knife', 2.48 + .38 * i, 2.48 + .38 * i + .34, [(-x * 7.7, y0), (0, y1), (x * 7.7, y2)], hw, (0, 0), k, .95) for i, (y0, y1, y2, x, hw, k) in enumerate([(2.12, 2.36, 2.22, 1, 1.75, .10), (.22, -.16, .10, -1, 1.12, -.10), (-2.20, -2.36, -2.12, 1, 1.75, .08)])],
                ('mound', 3.66, 4.12)]
            s.yellow = (4.22, 4.48, [(-3.30, -1.59), (-2, -1.50), (-.66, -1.54)], .36)
        B = .5; s.X = np.arange(-s.W / 2 - B, s.W / 2 + B, D); s.Y = np.arange(-s.H / 2 - B, s.H / 2 + B, D); s.GX, s.GY = np.meshgrid(s.X, s.Y); s.end = s.yellow[1]
    def soft(s, size, seed): a = gaussian_filter(np.random.default_rng(seed).standard_normal((len(s.Y) // 4 + 1, len(s.X) // 4 + 1)), size / s.D / 4, mode='wrap'); a /= a.std(); return map_coordinates(a, np.meshgrid(np.arange(len(s.Y)) / 4, np.arange(len(s.X)) / 4, indexing='ij'), order=1, mode='nearest')
    def hill(s):
        """The ledge the cake stands on: half round, flat on top as seen from a little above, a soft lip, and tapering back into the wall under it. Shaped for the round foot of a cake stand (cake 025)."""
        (R, Q, z0, L), E, lip, D = s.ledge, TIP, .10, s.D; lean = s.soft(.55, 43); x, y = s.GX - s.cake[0] + .035 * s.soft(.7, 44), s.GY - s.cake[1] + .022 * lean; c = np.sqrt(1 - np.clip(np.abs(x) / R, 0, 1) ** 2.1); front = -Q * math.sin(E) * c
        top = np.maximum(z0 - np.maximum(y, front) / math.tan(E), 0); under = np.maximum(front - y, 0); q = np.clip(np.maximum(under - lip * (.6 + .4 * c), 0) / (.12 + L * c ** 1.3 * (1 + .06 * lean)), 0, 1); h = top * (1 - q ** 1.7) ** 1.5 * (np.abs(x) < R)
        a, b = gaussian_filter(h, .050 / D), gaussian_filter(h, .17 / D); return b + (a - b) * step(.05, .70, b)                    # rounded by the fingers on top, and run softly into the wall
    def round_foot(s, x, y):
        """How far a spot is from the edge of the ledge, seen from here: below 0 inside."""
        R, Q = s.ledge[:2]; e = np.hypot(x / R, (y + .08) / (Q * math.sin(TIP) * 1.25)) + 1e-6; return (e - 1) * np.hypot(x, y) / e
    def mound(s):
        x, y = s.GX - s.cake[0], s.GY - s.cake[1]; d = s.round_foot(x, y) + .05 * s.soft(.8, 33); a = np.arctan2(y, x); turns = 3.4; r = (d + .74) / 2.0; lane = (1 - r) * turns - a / 2 / np.pi; n = np.floor(lane + 1); f = lane + 1 - n; up = s.hill() * 1.02; rope = np.clip(1 - (2 * f - 1) ** 2, 0, 1) ** .6
        return up + (.12 * rope - .03) * step(.02, .30, up), np.clip((n + a / 2 / np.pi + .5) / (turns + 1), 0, 1)
def curve(P, n=400):
    P = np.array(P, float); t = np.linspace(0, 1, n)[:, None]
    if len(P) == 3: C = (1 - t) ** 2 * P[0] + 2 * t * (1 - t) * (2 * P[1] - (P[0] + P[2]) / 2) + t ** 2 * P[2]
    else:
        from scipy.interpolate import CubicSpline; k = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; C = CubicSpline(k / k[-1], P)(t[:, 0])
    L = np.r_[0, np.cumsum(np.hypot(*np.diff(C, axis=0).T))]; g = np.linspace(0, L[-1], n); return np.c_[np.interp(g, L, C[:, 0]), np.interp(g, L, C[:, 1])], L[-1]
def slump(h, D, times=3, wide=.030):
    """Icing does not hold a sharp cliff: steep places settle, the rest stays."""
    for _ in range(times): gy, gx = np.gradient(h, D); a = step(.45, 1.5, gaussian_filter(np.hypot(gx, gy), .012 / D)); a = gaussian_filter(a, .02 / D); h = h + (gaussian_filter(h, wide / D) - h) * a
    return gaussian_filter(h, .007 / D).astype(np.float32)
def pace(v): return .55 * v + .45 * (v * v * (3 - 2 * v))                             # sets off and stops gently
def tone(v): return PINK * np.exp(np.array([.55, 1.25, 1.0]) * v[..., None])         # deeper or paler, the same pink
def swirl(s, x0, y0, rx, ry, top):
    """Icing piped in a flat spiral from the outside in: how high it stands, and how far along the rope each spot is (0 to 1)."""
    x, y = (s.GX - x0) / rx, (s.GY - y0) / ry; a = np.arctan2(y, x) + .12 * s.soft(.9, 31); r = np.hypot(x, y) * (1 + .03 * np.sin(3 * a + 1)); turns = 2.6; lane = (1 - r) * turns - a / 2 / np.pi; n = np.floor(lane + 1); f = lane + 1 - n; at = np.clip((n + a / 2 / np.pi + .5) / (turns + 1), 0, 1); rope = np.sqrt(np.clip(1 - (2 * f - 1) ** 2 * .93, 0, 1))
    h = top * np.clip(1 - np.minimum(r, 1) ** 2.6, 0, 1) ** .75 * (.72 + .28 * rope); return np.where(r < 1, h, 0), np.where(r < .10, 1, at)
def work(name, D, times, keep):
    """Ice the whole thing. keep(i, shape, height, colour, blade) is called at each of `times`."""
    s = Shape(name, D); blade = lib(); blade = TRACE.wrap(blade, s) if TRACE else blade; nx, ny = len(s.X), len(s.Y); q = np.random.default_rng(5); coat = .090 + .010 * s.soft(1.1, 3); Z = coat.astype(np.float32); c = tone(0 * coat).astype(np.float32); h = np.zeros((ny, nx), np.float32); put = 0.; todo = list(enumerate(times)); skip = TRACE.skip if TRACE else 0; h, c, Z, put = TRACE.load(q, h, c, Z, put) if skip else (h, c, Z, put); vol = lambda: float(h.sum() * D * D)
    def look(t, show):
        while todo and todo[0][1] <= t + 1e-9: i, tt = todo.pop(0); hh, cc, pose = show(tt); keep(i, s, hh, cc, pose)
    still = lambda t: (h, c, None)
    for n, job in enumerate(s.plan + [('gold', *s.yellow[:3], s.yellow[3], (.115, .100), .0, .38)]):
        if n < skip: continue
        look(job[1], still); t0, t1 = job[1:3]
        if TRACE: TRACE.job(n, job, h, c, Z, put, q)
        if job[0] in ('pipe', 'mound'):
            up, at = swirl(s, *job[3:]) if job[0] == 'pipe' else s.mound(); shade_ = tone(.05 * s.soft(.3, 8 + n) + .03 * np.sin(at * 40)); base0 = h; under = step(.0, .12, up)[..., None][..., 0] if job[0] == 'mound' else 0 * up; flat = h + (gaussian_filter(h, .16 / D) - h) * under; soft = lambda f: gaussian_filter(up * step(-.02, .05, f * 1.07 - at), .018 / D)
            def show(t): e = soft(pace((t - t0) / (t1 - t0))); return h + (flat - h) * step(0, .06, e) + e, c + (shade_ - c) * step(.0, .05, e)[..., None], None
            look(t1 - 1e-6, show); e = soft(1.); c = (c + (shade_ - c) * step(.0, .05, e)[..., None]).astype(np.float32); h = slump(h + (flat - h) * step(0, .06, e) + e, D).astype(np.float32); put += float(e.sum() * D * D); continue
        P, w, lift, skew, load = job[3:]; gold = job[0] == 'gold'; C, L = curve(P); M = max(24, round(2 * w / (1.6 * D))); u = np.linspace(-1, 1, M); fine = lambda size: (lambda a: a / a.std())(gaussian_filter(q.standard_normal(M + 160), size / (2 * w / M))[80:-80]); nick = .6 * fine(.016) + .8 * fine(.045); broad = gaussian_filter(q.standard_normal(3 * M), M / 7)[M:2 * M]; broad /= broad.std()
        given = (load * (1 + .25 * broad).clip(.3) * (1 + .5 * u ** 4 - .6 * u ** 16)).astype(np.float32); A = given.copy(); B = (np.tile(YELLOW, (M, 1)) * (1 + .02 * nick[:, None]) if gold else tone(.05 * broad + .025 * nick)).astype(np.float32); put += float(given.sum() * 2 * w / M)
        if gold: Z = gaussian_filter(h, .10 / D).astype(np.float32)
        N = int(L / (D * .8)); wander = gaussian_filter(q.standard_normal(N + 400), 90)[200:-200]; wander /= wander.std() + 1e-9; other = .6 * fine(.016) + .8 * fine(.045); turn_ = gaussian_filter(q.standard_normal(N + 400), 120)[200:-200]; turn_ = turn_ / (turn_.std() + 1e-9); jag = gaussian_filter(q.standard_normal(N + 400), 26)[200:-200]; jag /= jag.std() + 1e-9; prof0 = .008 * broad + .055 * step(.72, 1, np.abs(u)) ** 1.5; last = None; g = np.linspace(0, L, len(C)); on = lambda d: np.array([np.interp(np.clip(d, 0, 1) * L, g, C[:, j]) for j in (0, 1)])
        for k in range(N + 1):
            v = k / N; f = pace(v); p = on(f); T = on(f + .02) - on(f - .02); T /= np.hypot(*T); th = math.atan2(T[1], T[0]) + math.pi / 2 + skew + .05 * math.sin(v * 5 + n); b = np.array([math.cos(th), math.sin(th)])
            down = .16 * step(.95, 1, v) ** 2; prof = (prof0 + (.0040 if lift[1] == 0 else .0062) * (nick * math.cos(.6 * turn_[min(k, N - 1)]) + other * math.sin(.6 * turn_[min(k, N - 1)])) + lift[0] + (lift[1] - lift[0]) * step(0, .75, v) + .009 * wander[min(k, N - 1)] + down).astype(np.float32); pose = (*p, *b, w, *T)
            if last is not None: blade(h, c, Z, nx, ny, s.X[0], s.Y[0], D, *last, *p, *lastb, *b, w * (1 + .022 * wander[k - 1] + .010 * jag[k - 1]), M, A, B, prof, .03, 2.5 if not gold else 1.2)
            last, lastb = p, b; look(t0 + (t1 - t0) * v, lambda t: (*roll(s, h, c, pose, A, B), pose))
        # the knife lifts: part of the roll stays behind as a soft lip, the rest goes away on the blade
        drop = .5 if not gold else .8; hv, cv = roll(s, h, c, pose, A * drop, B, .55); h = slump(hv, D); c = cv.astype(np.float32); print(n, job[0], 'left on the knife', round(float(A.mean()), 3), 'icing', round(vol(), 2), 'put down', round(put, 2), flush=True)
    if TRACE: TRACE.job(-1, None, h, c, Z, put, q)
    look(1e9, still); return s, h, c


def roll(s, h, c, pose, A, B, low=1.):
    """The icing the blade is pushing along, as it looks: a soft roll ahead of the blade."""
    px, py, bx, by, w, tx, ty = pose; nx_, ny_ = -by, bx
    if nx_ * tx + ny_ * ty < 0: nx_, ny_ = -nx_, -ny_
    M = len(A); smooth = gaussian_filter(A, M / 40); r = np.sqrt(smooth.clip(0) / 1.75); r = r * (1 + .10 * np.sin(np.linspace(0, 9, M) + 7 * px + 5 * py) * step(.05, .2, r)); R = float(r.max()) * 1.7 + .05; ext = w + .05 + R; ix = np.where(np.abs(s.X - px) < ext)[0]; iy = np.where(np.abs(s.Y - py) < ext)[0]
    if len(ix) < 2 or len(iy) < 2 or r.max() < .01: return h.copy(), c.copy()
    S = np.s_[iy[0]:iy[-1] + 1, ix[0]:ix[-1] + 1]; gx, gy = s.GX[S] - px, s.GY[S] - py; u = gx * bx + gy * by; f = gx * nx_ + gy * ny_; m = ((u + w) / (2 * w) * (M - 1)); rr = np.interp(m.ravel(), np.arange(M), r).reshape(m.shape) * step(1.05, .92, np.abs(u) / w); q = f / np.maximum(.6 * np.tanh(rr * 2.4), 1e-4)
    dome = np.where((q > 0) & (q < 1), np.sqrt(np.clip(1 - (2 * q - .75).clip(-1, 1.25) ** 2 / 1.5625, 0, 1)), 0) * rr * 1.05 * low; dome = np.where(rr > .012, dome, 0); hh, cc = h.copy(), c.copy(); hh[S] = h[S] + dome; k = step(.0, .03, dome)[..., None]; mm = np.clip(m, 0, M - 1).astype(int); cc[S] = c[S] * (1 - k) + B[mm] * k; return hh, cc
def shade(s, h, c, w=260):
    """A quick look, light from the upper left."""
    k = max(1, round(s.W / s.D / w)); h2 = gaussian_filter(h, k * .5)[::k, ::k]; cc = c[::k, ::k]; bare = step(.012, .002, h2)[..., None]; cc = cc * (1 - bare) + BOARD * bare; gy, gx = np.gradient(h2, s.D * k); N = np.dstack([-gx, -gy, np.ones_like(h2)]); N /= np.linalg.norm(N, axis=2)[..., None]; l = np.array([-.45, .6, .66]); l /= np.linalg.norm(l); d = np.clip(N @ l, 0, 1); hv = l + (0, 0, 1); hv /= np.linalg.norm(hv); ao = np.clip(1 + (h2 - gaussian_filter(h2, .12 / s.D / k)) * 2.2, .5, 1.15)
    m = int(.5 / s.D / k); return (np.clip(cc * ((.38 + .85 * d) * ao)[..., None] + .16 * (np.clip(N @ hv, 0, 1) ** 60)[..., None], 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)[::-1][m:-m, m:-m]
def film(name, n, fps, D=.0065, thin=2):
    """The surface at every frame of the film, kept small: height in a float, colour in bytes. The last frame is the finished thing."""
    d = f'{WORK}/knife-{name}'; os.makedirs(d, exist_ok=True)
    def keep(i, s, h, c, pose):
        bare = step(.010, .002, gaussian_filter(h, .008 / D))[..., None]; c = c * (1 - bare) + BOARD * bare; k = slice(None, None, thin); np.savez(f'{d}/{i:03d}.npz', h=slump(h, D, 2)[k, k], c=(np.clip(gaussian_filter(c, (1, 1, 0))[k, k], 0, 1) ** .5 * 255).astype(np.uint8))
    s, h, c = work(name, D, [.10 + i / fps for i in range(n)], keep); fill(name, fps); return s
def fill(name, fps):
    """The middle of the piped swirl is closed by its last turn, as it is when the bag is pulled away; without this a hole down to the board shows until the knife comes."""
    s = Shape(name, .0065); job = s.plan[0]; assert job[0] == 'pipe'; t0, t1, x0, y0, rx, ry = job[1:7]; first = next(j[1] for j in s.plan if j[0] == 'knife'); d = f'{WORK}/knife-{name}'
    for i, f in enumerate(sorted(os.listdir(d))):
        t = .10 + i / fps
        if t > first + .12: break
        z = np.load(f'{d}/{f}'); h, c = z['h'].copy(), z['c'].copy(); X, Y = s.GX[::2, ::2], s.GY[::2, ::2]; r = np.hypot((X - x0) / rx, (Y - y0) / ry); ring = (r > .22) & (r < .34)
        on = step(t1 - .30, t1 - .02, np.float64(t)) * float((h[ring] > .1).mean() > .9); top = float(np.median(h[ring])) * 1.04; plug = top * np.clip(1 - (r / .36) ** 2, 0, 1) ** .5 * on; m = gaussian_filter(step(-.04, .04, plug - h), 2); low = gaussian_filter(np.maximum(h, plug), 5); h2 = h + (low - h) * m
        pink = np.median(c[ring], axis=0); c2 = c + (pink - c) * (m * (r < .4))[..., None]; print(name, f, 'filled', round(float((h2 - h).max()), 2)); np.savez(f'{d}/{f}', h=h2.astype(h.dtype), c=c2.astype(np.uint8))
def finished(name, D=.0065):
    """The finished surface, whole: without the yellow, with it, and with it pushed in."""
    f = f'{WORK}/knife-{name}-end.npz'
    if not os.path.exists(f):
        got = {}; s = Shape(name, D); t = s.yellow[0] - .001
        s, h, c = work(name, D, [t], lambda i, s, h, c, pose: got.update(h=h.copy(), c=c.copy())); np.savez(f, bh=got['h'], bc=got['c'], h=h, c=c)
    z = np.load(f); return Shape(name, D), z['bh'], z['bc'], z['h'], z['c']
def pushed(s, h, c, bh):
    """The yellow stroke with a fingertip's push in it."""
    y = step(.08, .42, gaussian_filter(c[..., 1] - c[..., 2], .7)); x0, y0 = s.button; near = gaussian_filter(y, .05 / s.D); return h - (.07 * y + .05 * np.exp(-((s.GX - x0 - .1) / .55) ** 2 - ((s.GY - y0) / .28) ** 2) * near) * step(.0, .06, h - bh + .02)
def scenery(s, h, c, thin, w, samples, kind='frosting'):
    """The surface under the site's lamps. The tall one keeps the lamps of the home page; the wide one has them far off, so that the light is the same from side to side."""
    import bpy, scene, kit; from common import mesh
    if s.name == 'wide': c = c * (1 - step(.20, .42, c[..., 1] - c[..., 2])[..., None] * (1 - np.array([.86, .84, .35])))      # far lamps wash the yellow out; this brings it to the tall one's
    kit.reset(37); k = slice(None, None, thin); gx, gy = s.GX[k, k], s.GY[k, k]; mesh(np.dstack([gx, gy, h]), c, scene.icing(kind))
    if s.name == 'tall': sc = scene.lights(w, samples)
    else: import page; sc = page.far_lamps(); cam = sc.camera.data; cam.lens = 24 * 24 / s.H
    sc.render.resolution_x, sc.render.resolution_y = w, round(w * s.H / s.W / 2) * 2; sc.cycles.samples = samples; sc.render.use_border = False; return sc
if __name__ == '__main__' and sys.argv[2] == 'film': film(sys.argv[1], int(sys.argv[3]), int(sys.argv[4]))
elif __name__ == '__main__' and sys.argv[2] == 'draw':                              # NAME draw WIDTH SAMPLES DIR frames...: pictures of the film, until the time is up
    import time, reel, bpy, bins; from PIL import Image; name, w, sam, out = sys.argv[1], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]; os.makedirs(out, exist_ok=True); t0 = time.time(); most = 10; kind = 'fondant' if name.endswith('fondant') else 'frosting'; thin = 1 if kind == 'fondant' else 2; s = Shape(name.split('-')[0], .013 if kind == 'fondant' else .0065); have = sorted(f[:3] for f in os.listdir(f'{WORK}/knife-{name}') if f.endswith('.npz')); todo = sys.argv[6].split(',') if len(sys.argv) > 6 else have[::3] + [f for i, f in enumerate(have) if i % 3]
    for i in todo:
        f = f'{out}/{int(i):03d}.png'; b = f + '.busy'
        if os.path.exists(f) or os.path.exists(b) and time.time() - os.path.getmtime(b) < 125: continue
        if time.time() - t0 + most * 1.25 > 108: print('run again', round(most)); sys.exit()
        open(b, 'w').close(); t = time.time(); z = np.load(f'{WORK}/knife-{name}/{int(i):03d}.npz'); sc = scenery(s, z['h'], (z['c'] / 255.) ** 2, thin, w, sam, kind); sc.render.filepath = f + '.part.png'; bpy.ops.render.render(write_still=True); a = bins.heal(np.asarray(Image.open(f + '.part.png').convert('RGB'), np.float32) / 255); Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(f + '.part.png'); os.replace(f + '.part.png', f); os.remove(b); most = max(most, time.time() - t)
    print('ALL DRAWN' if all(os.path.exists(f'{out}/{int(i):03d}.png') for i in todo) else 'others at work')
elif __name__ == '__main__':
    from PIL import Image; name, what, out = sys.argv[1:4]; D = float(os.environ.get('GRID', .013)); s = Shape(name, D); n = 24; T = list(np.linspace(.2, s.end, n - 1)) + [s.end + .2]; pics = {}
    def keep(i, s, h, c, pose): pics[i] = shade(s, h, c, 230 if name == 'tall' else 520)
    s, h, c = work(name, D, T, keep); a = [Image.fromarray(pics[i]) for i in range(n)]; across = 8 if name == 'tall' else 4; W, H = a[0].size; o = Image.new('RGB', ((W + 6) * across, (H + 6) * -(-n // across)), 'white'); [o.paste(p, ((W + 6) * (i % across), (H + 6) * (i // across))) for i, p in enumerate(a)]; o.save(out); Image.fromarray(shade(s, h, c, 780 if name == 'tall' else 1600)).save(out.replace('.png', '-end.png'))
