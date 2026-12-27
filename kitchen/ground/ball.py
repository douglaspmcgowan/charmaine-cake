"""ball.py: a ball of fondant is set down, pressed flat, pushed outward palm by palm until it fills the board, and smoothed. The dough is worked out by experiments/a/dough.c, as in the approved clip (experiments/a/a3.py).
New here: every push leaves a hollow with a bank in front of it and a track behind it; the smoother then takes the tracks out and leaves the finished surface, pass by pass.

  run.sh ball.py ball sim | look FRAMES OUT.png [WIDTH] | draw | encode"""
from reel import *; sys.path.insert(0, ROOT + '/experiments/a')
from dough import *
import smoother
N = 48; K = 6; Z0 = -T; h, col = bare('fondant')[:2]; PINK = pink(); gx, gy = GX[::K, ::K], GY[::K, ::K]; dx = D * K; HT = np.maximum(gaussian_filter(h, .02 / D)[::K, ::K] - Z0, .03).astype(f32).copy(order='C'); VOL = float(HT.sum()) * dx * dx
SET, FLAT = .34, .80; SWEEP, LAND, DOWN = 2.62, 3.08, 3.80; SIM = int(3.6 * FPS)
def early():
    """The same amount of dough before the button is raised: one even sheet with the rise in it."""
    far = step(.12, .40, pill(*BUTTON)); rise = step(3.4, 2.4, np.abs(GY + 1.0)) * far; a = gaussian_filter(gaussian_filter(h, .06 / D) * rise, .24 / D)[::K, ::K]; q = .02 * soft(.7, 33)[::K, ::K]; return [a + (VOL / (dx * dx) - a.sum()) / a.size + q - q.mean()]
CX, CY = .06, -1.15; ease = lambda a, b, t: float(step(a, b, t)); R0 = (VOL * 3 / 4 / np.pi) ** (1 / 3)
def squashed(e): return max(0., float(max(np.roots([2 * np.pi * e, np.pi ** 2 * e * e, 4 / 3 * np.pi * e ** 3 - VOL]).real)))
half = lambda t: R0 - (R0 - .90) * ease(SET, FLAT, t) ** .9 * 1.0 - .03 * np.exp(-((t - SET) / .05) ** 2)
lumpy = lambda a: 1 + .035 * np.cos(2 * a + .7) + .022 * np.cos(3 * a + 2.1) + .012 * np.cos(5 * a + .4) + .008 * np.cos(8 * a + 1.9)
PRESS = [(.78, 1.22, [(.0, -.5), (-.05, .1), (-.1, 1.2)], 1.30), (1.12, 1.48, [(.1, -1.8), (.05, -2.5), (-.1, -3.6)], 1.15), (1.36, 1.72, [(.1, .5), (.5, 1.5), (1.2, 2.9)], 1.25), (1.54, 1.90, [(-.1, .6), (-.7, 1.6), (-1.4, 3.0)], 1.25), (1.74, 2.06, [(.4, -2.6), (.9, -3.2), (1.7, -4.2)], 1.05), (1.86, 2.18, [(-.4, -2.6), (-1.0, -3.3), (-1.8, -4.2)], 1.05),
         (2.02, 2.36, [(.3, 1.9), (.9, 3.1), (1.7, 4.5)], 1.3), (2.14, 2.48, [(-.3, 2.0), (-.9, 3.2), (-1.7, 4.5)], 1.3), (2.34, 2.64, [(.4, .3), (1.2, .5), (2.2, .7)], 1.1), (2.38, 2.68, [(-.4, .3), (-1.2, .6), (-2.2, .9)], 1.1)]
def path(P, s): P = np.array(P, float); s = np.asarray(s, float)[..., None]; return (1 - s) ** 2 * P[0] + 2 * s * (1 - s) * P[1] + s * s * P[2]
def make():
    H0, = cached('ballearly', early); e = half(FLAT); a = squashed(e); ang = np.arctan2(gy - CY, gx - CX); d = np.hypot(gx - CX, gy - CY) / lumpy(ang); H = np.where(d < a, 2 * e, np.where(d < a + e, e + np.sqrt(np.clip(e * e - (d - a) ** 2, 0, None)), 0)); H = gaussian_filter(H, .7); H = (H * VOL / (H.sum() * dx * dx)).astype(f32).copy(); L = lib(); out = []; tick = 1 / FPS / 8; g = [np.asarray(q, float) for q in (gx, gy)]
    for i in range(SIM):
        t = i / FPS; out.append(H.copy())
        for m in range(8):
            u0 = t + m * tick
            if u0 < FLAT: continue
            k = ease(2.45, 2.8, u0); HX = (H0 * (1 - k) + HT * k).astype(f32); C = np.full(H.shape, 9., f32); G = np.full(H.shape, 1e-3) + 60 * ease(2.3, 2.6, u0); vx = np.zeros(H.shape, f32); vy = vx.copy()
            for q, (a0, b0, P, r) in enumerate(PRESS):
                if not a0 < u0 < b0: continue
                s = (u0 - a0) / (b0 - a0); c, c1 = path(P, s ** 1.6), path(P, min(1, s + .02) ** 1.6); V = (c1 - c) / (.02 * (b0 - a0)); rr = np.hypot((g[0] - c[0]), (g[1] - c[1])) / r; down = step(0, .55, s) * step(1, .86, s); tilt = .10 * ((g[0] - c[0]) * np.cos(q * 2.4) + (g[1] - c[1]) * np.sin(q * 2.4))
                C = np.minimum(C, HX - .02 + 1.6 * (1 - down) + .42 * rr ** 2 + np.maximum(tilt, -.03)); G += 48 * down * np.exp(-(rr / 1.5) ** 2); f = np.exp(-(rr / .9) ** 2) * down * .55; vx += (f * V[0]).astype(f32); vy += (f * V[1]).astype(f32)
            touch = step(-.25, .05, H - C); vx = (vx * touch).astype(f32); vy = (vy * touch).astype(f32); C = C.astype(f32); G = G.astype(f32)
            L.flow(I_(H.shape[0]), I_(H.shape[1]), F_(dx), ptr(H, F_), ptr(C, F_), ptr(vx, F_), ptr(vy, F_), ptr(G, F_), ptr(HX, F_), F_(40.), F_(.02), F_(.35), F_(tick), F_(1e-5))
    return [np.array(out)]
def marks(t, H):
    """What the palms have done to the top by time t: the hollow under the hand that is down, the dough heaped in front of it, and the tracks of the ones before."""
    m = np.zeros(gx.shape); thick = np.minimum(1, H / .34); wob = soft(.45, 71)[::K, ::K]
    for q, (a0, b0, P, r) in enumerate(PRESS):
        if t <= a0: continue
        s = min(1, (t - a0) / (b0 - a0)); es = np.linspace(0, s ** 1.6, 40); C = path(P, es); wide = .52 * r; dd = np.hypot(gx[..., None] - C[:, 0], gy[..., None] - C[:, 1]); far = dd.min(-1) / wide * (1 + .10 * wob); start = step(0, .35, s)
        track = (-np.exp(-(far / .80) ** 2) + .42 * np.exp(-((far - 1.25) / .34) ** 2)) * start                                   # a shallow channel with soft banks
        m = m * (1 - .75 * start * np.exp(-(far / 1.1) ** 4)) + .085 * track
        down = step(0, .22, s) * step(1, .84, s)
        if down > 0:
            c = C[-1]; w = C[-1] - path(P, max(0, s ** 1.6 - .1)); w = w / (np.hypot(*w) + 1e-6); al, ac = (gx - c[0]) * w[0] + (gy - c[1]) * w[1], -(gx - c[0]) * w[1] + (gy - c[1]) * w[0]; al, ac = al / wide, ac / wide
            heel = np.exp(-((np.maximum(al, 0) / .62) ** 2 + (np.minimum(al, 0) / 1.05) ** 2 + (ac / .92) ** 2) ** 1.3); bank = np.exp(-((np.hypot(al, ac * .8) - 1.15) / .30) ** 2) * step(-.1, .8, al); m += down * (-.21 * heel + .14 * bank)
    m = m * thick; most = .68 * H + 1e-6; return np.where(m < 0, -most * np.tanh(-m / most), m)                                 # a palm never goes through to the board
def ball(t):
    """Set down from above, a little squat already, then pressed."""
    e = half(t); a = squashed(e) if t > SET else 0; e = R0 if t <= SET else e; z = Z0 + 3.6 * (1 - np.clip(t / SET, 0, 1) ** 1.5) * (t < SET); th = np.linspace(0, 2 * np.pi, 361); f = np.linspace(-np.pi / 2, np.pi / 2, 90); rho = np.r_[np.linspace(1e-3, a, 40)[:-1] if a > .01 else [], a + e * np.cos(f[::-1])]; zz = np.r_[np.full(39, 2 * e) if a > .01 else [], e + e * np.sin(f[::-1])]
    TH, RH = np.meshgrid(th, rho); ZZ = np.repeat(zz[:, None], 361, 1); x = CX + RH * lumpy(TH) * np.cos(TH); y = CY + RH * lumpy(TH) * np.sin(TH); n = .012 * (np.sin(x * 5 + ZZ * 4) + np.sin(y * 4.3 - ZZ * 5 + 1)); mesh(np.dstack([x, y, z + np.maximum(ZZ + n * step(0, .4, ZZ), 0)])[::-1], lin(GROUND) * 1.0, scene.icing('fondant'), 'ball')
def build(i):
    t = i / FPS
    if t >= DOWN: return False
    P, = cached('ballsim', make); sheet(np.full(GX.shape, Z0), np.broadcast_to(BOARD, GX.shape + (3,)), 'fondant', 12)
    if t < FLAT:
        if i > 0: ball(max(t, .02))
        return
    H = P[min(i, SIM - 1)].astype(float); H = np.maximum(gaussian_filter(H, .6) + marks(t, H) * step(.05, .2, H), 0); H = map_coordinates(H, [(GY - Y[0]) / dx, (GX - X[0]) / dx], order=1, mode='nearest'); H = gaussian_filter(H, .022 / D); z = Z0 + np.where(H < .035, -.05, H); on = float(np.clip((t - LAND) / (DOWN - LAND), 0, 1))
    if t > SWEEP - .01: end = smoother.finished(h, on); done, edge = smoother.passes(t - SWEEP); done = done * step(.0, .1, H); z += (end - z) * done + edge * step(.03, .1, H)
    if on > 0: button(on, h, col, z)
    sheet(z, PINK, 'fondant', 2)
if __name__ == '__main__':
    m = sys.argv[2]
    if m == 'sim': P, = cached('ballsim', make); print('ALL WORKED OUT', P.shape, [(round(i / FPS, 2), round(float(P[i].max()), 2), round(float((P[i][abs(gy) < 4.2] > .04).mean()), 2)) for i in range(9, SIM, 3)])
    if m == 'look': f = [int(q) for q in sys.argv[3].split(',')]; w = int((sys.argv[5:] or [156])[0]); frames('ball', N, build, f, w, 4 if w < 300 else 10) and strip('ball', f, sys.argv[4], w)
    if m == 'draw': frames('ball', N, build)
    if m == 'encode': encode('ball', N, int((sys.argv[3:] or [18])[0]))
