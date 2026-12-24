"""a2.py: a heavy sheet is lowered on to the board, buckles, and is smoothed outward from the middle by palms. python a2.py sim|try|clip"""
import sys; from dough import *
N, FPS = 40, 12; SIM = 36; LAND = 29.4                                           # frames, frames simulated, when the yellow shows
h, col, _ = bare('fondant'); U = kept('under3', lambda: [under(h)])[0]; PINK = pink()
DX = .05; SX, SY = 4.62, 9.3                                                       # what the sheet covers in the end
def maps(SX=SX, narrow=.985, slack=1.03):
    """rest: the sheet on the table before it is picked up. final: where each bit of it ends."""
    ys = np.linspace(-SY / 2, SY / 2, 600); xs = np.linspace(-1.9, 1.9, 40); hs = gaussian_filter(h, .1 / D); g = np.stack([at(hs, xs, np.full(40, y)) for y in ys]); s = np.r_[0, np.cumsum(np.sqrt(np.diff(ys)[:, None] ** 2 + np.diff(g, axis=0) ** 2).mean(1))]; Ls = s[-1]
    ny, nx = round(Ls / DX) + 1, round(SX / DX) + 1; b = np.linspace(0, Ls, ny); a = np.linspace(-1, 1, nx); yb = np.interp(b, s, ys); A, B = np.meshgrid(a, np.linspace(-1, 1, ny)); r = np.random.default_rng(3); w1 = lambda n, s: (lambda q: q / q.std())(gaussian_filter(r.standard_normal(n), s, mode='nearest'))
    left, right, foot, head = w1(ny, 15), w1(ny, 13), w1(nx, 14), w1(nx, 12); ex = (left[:, None] * (A < 0) + right[:, None] * (A > 0)) * np.abs(A) ** 3 * .035; ey = (foot * (B < 0) + head * (B > 0)) * np.abs(B) ** 6 * .05
    round_ = np.sqrt(1 - .34 * B ** 8) * A, np.sqrt(1 - .28 * A ** 8)                # soft corners
    fx = round_[0] * SX / 2 + ex; fy = yb[:, None] * round_[1] + ey; final = np.dstack([fx, fy, at(h, fx, fy) - T / 2]); rest = np.dstack([round_[0] * SX / 2 * narrow + ex, (b[:, None] - Ls / 2) * round_[1] * slack + ey, 0 * fx]); return rest, final, Ls
rest, final, LS = maps(); A, B = rest[..., 0], rest[..., 1]; ease = lambda a, b, t: float(step(a, b, t))
# palms: when they start and stop, and the way they go. They press, slide outward and lift
PALMS = [(1.45, 1.85, [(0, -1.5), (-.2, -.2), (-.5, 1.5)], .75), (1.60, 2.05, [(.3, -.9), (.6, 1.2), (.7, 2.9)], .75), (1.80, 2.15, [(-.2, -1.6), (-1.2, -1.5), (-2.3, -1.2)], .7), (1.88, 2.25, [(.2, -1.7), (1.2, -1.6), (2.3, -1.5)], .7), (1.98, 2.40, [(0, -2.2), (0, -3.0), (-.4, -4.3)], .8), (1.86, 2.26, [(0, .6), (-1.1, 1.3), (-2.3, 2.0)], .85), (2.05, 2.45, [(-.3, 1.2), (-1.0, 2.8), (-1.6, 4.4)], .85), (2.2, 2.5, [(.9, -2.6), (1.4, -3.4), (2.1, -4.2)], .8), (2.2, 2.55, [(.3, 2.6), (.6, 3.6), (1.0, 4.5)], .85)]
def palm(t):
    t = 1.45 + (t - 1.32) / 1.22
    k = np.zeros(A.shape)
    for a, b, P, s in PALMS:
        if a < t < b: u = (t - a) / (b - a); e = u * u * (3 - 2 * u); P = np.array(P, float); c = (1 - e) ** 2 * P[0] + 2 * e * (1 - e) * P[1] + e * e * P[2]; k = np.maximum(k, np.exp(-(((final[..., 0] - c[0]) ** 2 + (final[..., 1] - c[1]) ** 2) / s ** 2) ** 1.5) * min(1, 6 * u, 6 * (1 - u)))
    return k
def sim():
    """The sheet is brought in over two forearms lying askew under it, gathered, hanging at both sides. It is let down, and the arms leave it, one a little after the other."""
    s = Sheet(rest, U, visc=.16, mu=1.1, stick=2.2, drag=1.6, bend=((1, .9), (2, .55), (3, .15)), ks=(.8, .8, .3, .3, .1, .1), kc=(.6, .6, .2, .2, .05, .05)); LF = lengths(final); th = np.radians(62); ax, ay = np.cos(th), np.sin(th)                      # the way the forearms point
    al, ac = A * ax + B * ay, -A * ay + B * ax                                      # along the arms, and across them
    ARM = [(-1.05, .0, .3), (1.15, .13, 1.7)]; q = np.random.default_rng(8); ua = np.linspace(-6, 6, 400); rip = np.zeros(400)
    for lam, amp in ((1.9, .19), (1.25, .11), (2.9, .14)): rip += amp * np.sin(ua * 2 * np.pi / lam + q.uniform(0, 6.3) + .5 * np.sin(ua * .7))
    TIGHT, NEAR = .74, .56
    def way(t): e = 1 - (1 - np.clip(t / 1.0, 0, 1)) ** 2.2; return np.array([5.3 * (1 - e) + .05, .2 + 1.5 * (1 - e)])
    def arms(t):
        g = s.x.copy(); k = np.zeros(A.shape); o = way(t)
        for a0, late, ph in ARM:
            z = 2.35 - 1.15 * ease(.45 + late, 1.10 + late, t) + .10 * np.sin(al * .55 + ph); lo = al * TIGHT; cr = a0 * NEAR + (ac - a0) * .8; m = np.abs(ac - a0) < .8; zz = z + np.interp(al + .5 * ac, ua, rip) - .7 * (ac - a0) ** 2
            for c, v in enumerate((o[0] + lo * ax - cr * ay, o[1] + lo * ay + cr * ax, zz)): g[..., c] = np.where(m, v, g[..., c])
            let = 1.0 + late + .05 * np.sin(al + ph); k += 70 * np.exp(-((ac - a0) / .24) ** 2) * step(let + .12, let, t)
        return g, k
    o = way(0); lo, cr = al * TIGHT, ac * NEAR; s.x[..., 0] = o[0] + lo * ax - cr * ay; s.x[..., 1] = o[1] + lo * ay + cr * ax; s.x[..., 2] = 2.35 + np.interp(al + .5 * ac, ua, rip) - .5 * np.maximum(np.abs(ac) - 1.1, 0) ** 1.3 - .35 * np.cos(np.clip(ac / 1.1, -1, 1) * np.pi / 2)
    out = []; w = np.zeros(A.shape); t = -.5; tick = 1 / FPS / 8; n = 0
    while len(out) < SIM:
        if n % 8 == 0 and t >= -1e-6: out.append(s.x.copy()); W.append(w.copy())
        g, k = arms(max(t, 0)); p = palm(t); w = np.minimum(1, w + p * tick * 9); last = ease(2.3, 2.85, t); w = np.maximum(w, last); s.L[:] = s.L0 * (1 - w) + LF * w
        if t > 1.05: s.kc[:4] = .22, .22, .08, .08; s.p.visc, s.p.mu, s.p.stick = .3, 1.6, 4.
        if t < 1.3: s.run(tick, g, k)
        else: s.run(tick, final, 22 * p + 5 * w * w + 24 * last)
        s.L0 += (1 - np.exp(-(1.0 if t > .9 else 0) * tick)) * np.clip(lengths(s.x) - s.L0, -1, 0)            # dough does not spring back
        t += tick; n += 1
    return out
W = []
def make(): o = sim(); return [np.array(o), np.array(W)]
def draw(i, _, sim=lambda: kept('a2sim', make), wide=SX):
    """The sheet as it was worked out; over the last frames its edges go on out of the picture, the pad's mark is smoothed away, and the button is pressed on."""
    kit.reset(37); t = i / FPS
    if i >= 38: sheet(h, col, 'fondant'); return
    P, w = sim(); j = min(i, SIM - 1); fin = step(2.0, 2.7, t); flat = step(2.0, 2.32, t); on = float(np.clip((i - LAND) / (38 - LAND), 0, 1)); near = 1 - step(.08, .75, pill(*BUTTON)); hp = kept('nopad', lambda: [no_pad(h)])[0]; under_ = hp + (h - hp) * step(.75, 1, on) * step(.0, .06, pill(*BUTTON)); grow = float(step(2.12, 2.44, t)); board(U - .3 * near if i > 26 else U)
    look = lambda u, v: map_coordinates(w[j], [v * (w.shape[1] - 1), u * (w.shape[2] - 1)], order=1)
    def tops(q, u, v): q[..., 0] *= 1 + .14 * grow; q[..., 1] *= 1 + .08 * grow; k = at(near, q[..., 0], q[..., 1]); e = look(u, v) ** 2 * (fin + (flat - fin) * k); e = np.maximum(e, grow); q[..., 2] += e * (at(under_, q[..., 0], q[..., 1]) - q[..., 2]); return q
    def paint(q, u, v): return np.dstack([at(PINK[..., c], (u - .5) * 4.4, (v - .5) * 9) for c in range(3)])
    solid(P[j], paint, size=(wide, LS), tops=tops, k=2)
    if i > LAND: button(on, h, col, under_)
if __name__ == '__main__':
    m = sys.argv[1]
    if m in ('sim', 'look'): t = time.time(); P, w = kept('a2sim', make); print(P.shape, time.time() - t, np.isfinite(P).all(), [(round(float(p[..., 2].max()), 2), round(float(np.abs(p - final).max()), 2)) for p in P[::3]])
    if m == 'look': f = [int(a) for a in sys.argv[2].split(',')]; clip('a2p', N, draw, w=150, samples=4, only=f); contact('a2p', f, f'{WORK}/a2p.png')
    if m == 'try': f = [int(a) for a in sys.argv[2].split(',')]; clip('a2-drape', N, draw, FPS, only=f); contact('a2-drape', f, f'{WORK}/a2.png')
    if m == 'far': clip('a2-far2', N, draw, only=range(26, 38), budget=95)
    if m == 'clip': clip('a2-drape', N, draw, 10, budget=95)
