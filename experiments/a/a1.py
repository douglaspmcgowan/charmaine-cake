"""a1.py: a sheet wound on a plain wooden pin is unrolled down the board, hanging off the back of the pin and settling behind it, then smoothed. python a1.py sim|look|clip"""
import sys, a2; from a2 import *
N, FPS = 36, 12; SX = 4.34
rest, final, LS = maps(SX, .80, 1.0); A, B = rest[..., 0], rest[..., 1]; ny, nx = A.shape
S0 = np.linspace(LS, 0, ny); PIN = .31; TOP = SY / 2                                # how far each row is from the end that is laid first
ys = np.linspace(-SY / 2, SY / 2, ny); arc = np.interp(np.linspace(0, 1, 400), np.linspace(0, 1, ny), S0); yf = final[:, nx // 2, 1]   # row -> where it lies in the end
crest = np.array([U[:, 150:-150][max(0, i - 70):i + 70].max() for i in range(0, len(Y), 20)]); crest = gaussian_filter(crest, 3)
TT = np.array([0, .10, .45, .80, .98, 1.22, 1.45, 1.80, 1.95]); YY = np.array([5.9, 5.5, 3.3, 1.7, 1.25, -.35, -1.9, -4.6, -5.7])    # a push, a slower stretch while the hands shift, another push
from scipy.interpolate import PchipInterpolator; go = PchipInterpolator(TT, YY); skew = lambda t: .05 * np.sin(2.6 * t + .4)
def pin(t):
    y = float(go(min(t, 1.95))); floor = np.interp(y, Y[::20], crest); so = np.interp(y + .30, yf, S0); so = LS + (-SY / 2 - y - .3) if y + .30 < yf[0] else so; so -= -.62 * .9 if y > -4 else -.62 * .9
    so = max(so if y + .3 < yf[-1] else (yf[-1] - y - .3) + .56, .30); so = min(so, LS + .4); r = np.sqrt(PIN ** 2 + T * max(LS - so, 0) / np.pi) + T / 2; return y, floor + r + T / 2 + .34, so, r
def wound(t):
    """Where each row is while it is still on the pin."""
    y, z, so, r = pin(t); k = np.sqrt(PIN ** 2 + T * np.maximum(LS - S0, 0) / np.pi) + T / 2; d = np.maximum(S0 - so, 0); phi = (np.sqrt(PIN ** 2 + T * max(LS - so, 0) / np.pi) - np.sqrt(PIN ** 2 + T * np.maximum(LS - S0, 0) / np.pi)) * 2 * np.pi / T; g = np.empty(A.shape + (3,)); wob = .012 * np.sin(A * 3 + S0[:, None] * 2)
    k = k + 0; g[..., 0] = A; g[..., 1] = y + skew(t) * A + (k * np.cos(phi))[:, None]; g[..., 2] = z + (k * np.sin(phi))[:, None] + wob; tail = S0 < so
    g[tail, :, 1] = (y + r + skew(t) * A)[tail]; g[tail, :, 2] = z - (so - S0[tail])[:, None]; return g, tail
PALMS1 = [(1.62, 2.0, [(0, 3.4), (.9, 3.0), (2.0, 3.3)], .8), (1.70, 2.08, [(0, 2.6), (-1.0, 2.7), (-2.2, 2.4)], .8), (1.82, 2.18, [(.1, 1.0), (1.0, 1.1), (2.2, .8)], .85), (1.92, 2.28, [(-.1, .6), (-1.0, .7), (-2.2, .3)], .85), (2.04, 2.38, [(.2, -1.4), (1.1, -1.3), (2.2, -1.5)], .75), (2.12, 2.46, [(-.2, -1.6), (-1.1, -1.6), (-2.2, -1.7)], .75), (2.24, 2.58, [(-.1, -3.0), (.8, -3.2), (2.1, -3.6)], .85), (2.34, 2.66, [(.1, -3.2), (-.9, -3.3), (-2.1, -3.7)], .85)]
def palm(t):
    k = np.zeros(A.shape)
    for a, b, P, s in PALMS1:
        if a < t < b: u = (t - a) / (b - a); e = u * u * (3 - 2 * u); P = np.array(P, float); c = (1 - e) ** 2 * P[0] + 2 * e * (1 - e) * P[1] + e * e * P[2]; k = np.maximum(k, np.exp(-(((final[..., 0] - c[0]) ** 2 + (final[..., 1] - c[1]) ** 2) / s ** 2) ** 1.5) * min(1, 6 * u, 6 * (1 - u)))
    return k
def sim():
    LF = lengths(final); s = Sheet(rest, U, visc=.16, mu=1.1, stick=2.2, drag=1.6, bend=((1, .9), (2, .55), (3, .15)), ks=(.8, .8, .3, .3, .1, .1), kc=(.5, .5, .2, .2, .05, .05)); s.x[:] = wound(0)[0]; out, W = [], []; w = np.zeros(A.shape); t = -.3; tick = 1 / FPS / 24; n = 0
    while len(out) < N:
        if n % 24 == 0 and t >= -1e-6: out.append(s.x.copy()); W.append(w.copy())
        tt = max(t, 0) + tick; g, tail = wound(tt); y, z, so, r = pin(tt); y0, _, s0, _ = pin(max(t, 0)); s.p.cyl = 1; s.p.cy, s.p.cz, s.p.cr, s.p.skew = y, z, r - T / 2 - .015, skew(tt); s.p.cvy = (y - y0) / tick; s.p.cw = -(so - s0) / tick / r
        hold = np.broadcast_to(~tail[:, None], A.shape); p = palm(t); w = np.minimum(1, w + p * tick * 9); last = ease(2.3, 2.85, t); w = np.maximum(w, last); s.L[:] = s.L0 * (1 - w) + LF * w
        s.run(tick, np.where(hold[..., None], g, final), 22 * p + 5 * w * w + 24 * last, hold); t += tick; n += 1
    return out, W
def make(): o, w = sim(); return [np.array(o), np.array(w)]
def wood(t):
    y, z, so, r = pin(t); q = np.random.default_rng(2); th = np.linspace(0, 2 * np.pi, 160); xs = np.linspace(-4, 4, 260); g = gaussian_filter(q.standard_normal((260, 160)), (26, .9), mode='wrap'); g2 = gaussian_filter(q.standard_normal((260, 160)), (50, 6), mode='wrap'); g /= g.std(); g2 /= g2.std()
    spin = -np.sqrt(PIN ** 2 + T * max(LS - so, 0) / np.pi) * 2 * np.pi / T; TH, XS = np.meshgrid(th, xs); R = PIN - .004 + .0012 * g; c = lin('#d8ae78') * np.exp(.10 * g + .10 * g2)[..., None] * (1, .98, .94)
    m = scene.icing('fondant'); I = m.node_tree.nodes['Principled BSDF'].inputs; I['Subsurface Weight'].default_value = 0; I['Roughness'].default_value = .5; mesh(np.dstack([XS, y + skew(t) * XS + R * np.cos(TH - spin), z + R * np.sin(TH - spin)]), c, m, 'pin')
def draw(i, _):
    kit.reset(37); P, w = kept('a1sim', make); t = i / FPS
    if i >= 34: sheet(h, col, 'fondant'); return
    board(U); y = spray(np.clip((t - 2.1) / .65, 0, 1)); C = PINK * (1 - y[..., None]) + col * y[..., None]; wide = lambda a: map_coordinates(w[i], [a[1] * (w.shape[1] - 1), a[0] * (w.shape[2] - 1)], order=1)
    if t < 1.95: wood(t)
    def tops(q, u, v): e = wide((u, v)) ** 2 * step(1.9, 2.7, t); q[..., 2] += e * (at(h, q[..., 0], q[..., 1]) - q[..., 2]); return q
    def paint(q, u, v): return np.dstack([at(C[..., c], q[..., 0], q[..., 1]) for c in range(3)]) if t > 1.95 else np.dstack([at(PINK[..., c], (u - .5) * 4.4, (v - .5) * 9) for c in range(3)])
    solid(P[i], paint, size=(SX, LS), tops=tops, k=2)
if __name__ == '__main__':
    m = sys.argv[1]
    if m in ('sim', 'look'): t0 = time.time(); P, w = kept('a1sim', make); print(P.shape, time.time() - t0, np.isfinite(P).all(), [(round(float(p[..., 2].max()), 2), round(float(np.abs(p - final).max()), 2)) for p in P[::3]])
    if m == 'look': f = [int(a) for a in sys.argv[2].split(',')]; clip('a1p', N, draw, w=150, samples=4, only=f, budget=85); contact('a1p', f, f'{WORK}/a1p.png')
    if m == 'clip': clip('a1-rolling-pin', N, draw, 10, budget=95)
