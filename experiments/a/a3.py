"""a3.py: a ball of fondant is set down, pressed flat and pushed outward a few times until it fills the board. None is lost: the rise in the middle is dough that was left thick. python a3.py sim|look|clip"""
import sys; from dough import *
N, FPS = 40, 12; SIM = 36; LAND = 29.4; K = 6; Z0 = -T; h, col, _ = bare('fondant'); PINK = pink(); gx, gy = GX[::K, ::K], GY[::K, ::K]; dx = D * K; HT = np.maximum(gaussian_filter(h, .02 / D)[::K, ::K] - Z0, .03).astype(f32).copy(order='C'); VOL = float(HT.sum()) * dx * dx
def early():
    """The same amount of dough before the button is raised and the folds are pressed in: one even sheet with the rise in it."""
    far = step(.12, .40, pill(*BUTTON)); rise = step(3.4, 2.4, np.abs(GY + 1.0)) * far; a = gaussian_filter(gaussian_filter(h, .06 / D) * rise, .24 / D)[::K, ::K]; q = .02 * soft(.7, 33)[::K, ::K]; return [a + (VOL / (dx * dx) - a.sum()) / a.size + q - q.mean()]
CX, CY = .06, -1.15; SET, FLAT = .34, .80; ease = lambda a, b, t: float(step(a, b, t)); R0 = (VOL * 3 / 4 / np.pi) ** (1 / 3)
def squashed(e):
    """A ball squeezed between two flats to a height of 2e: how wide the flat part gets when the amount of dough stays the same."""
    return max(0., float(max(np.roots([2 * np.pi * e, np.pi ** 2 * e * e, 4 / 3 * np.pi * e ** 3 - VOL]).real)))
half = lambda t: R0 - (R0 - .90) * ease(SET, FLAT, t) ** .9 * 1.0 - .03 * np.exp(-((t - SET) / .05) ** 2)
lumpy = lambda a: 1 + .035 * np.cos(2 * a + .7) + .022 * np.cos(3 * a + 2.1) + .012 * np.cos(5 * a + .4) + .008 * np.cos(8 * a + 1.9)
PRESS = [(.80, 1.12, [(0, -.3), (-.15, .3), (-.1, 1.1)], 1.15), (.96, 1.24, [(.1, -2.2), (.05, -2.7), (-.1, -3.4)], 1.05), (1.15, 1.46, [(.2, .4), (.5, 1.4), (1.0, 2.6)], 1.15), (1.28, 1.58, [(-.3, .5), (-.8, 1.5), (-1.3, 2.7)], 1.15), (1.36, 1.64, [(.4, -2.8), (.9, -3.2), (1.7, -4.0)], 1.0), (1.46, 1.74, [(-.4, -2.8), (-1.0, -3.3), (-1.8, -4.0)], 1.0),
         (1.60, 1.95, [(.4, 1.8), (1.1, 3.0), (1.9, 4.3)], 1.25), (1.72, 2.05, [(-.4, 1.9), (-1.1, 3.1), (-1.9, 4.3)], 1.25), (1.84, 2.12, [(.6, .2), (1.3, .4), (2.1, .6)], 1.0), (1.92, 2.18, [(-.6, .2), (-1.3, .5), (-2.1, .8)], 1.0), (1.98, 2.3, [(.0, 2.6), (.1, 3.5), (.2, 4.5)], 1.3), (2.06, 2.32, [(.6, -1.6), (1.4, -1.6), (2.2, -1.5)], .9), (2.12, 2.38, [(-.6, -1.6), (-1.4, -1.6), (-2.2, -1.5)], .9), (2.14, 2.45, [(0, -3.0), (.2, -3.6), (.2, -4.3)], 1.2)]
def make():
    H0, = kept('a3early', early); e = half(FLAT); a = squashed(e); ang = np.arctan2(gy - CY, gx - CX); d = np.hypot(gx - CX, gy - CY) / lumpy(ang); H = np.where(d < a, 2 * e, np.where(d < a + e, e + np.sqrt(np.clip(e * e - (d - a) ** 2, 0, None)), 0)); H = gaussian_filter(H, .7); H = (H * VOL / (H.sum() * dx * dx)).astype(f32).copy(); L = lib(); out, w = [], []; tick = 1 / FPS / 8; g = [np.asarray(q, float) for q in (gx, gy)]
    for i in range(SIM):
        t = i / FPS; out.append(H.copy())
        for m in range(8):
            u0 = t + m * tick
            if u0 < FLAT: continue
            k = ease(2.3, 2.65, u0); HX = (H0 * (1 - k) + HT * k).astype(f32); C = np.full(H.shape, 9., f32); G = np.full(H.shape, 1e-3) + 60 * ease(2.15, 2.5, u0) ; vx = np.zeros(H.shape, f32); vy = vx.copy()
            for q, (a0, b0, P, r) in enumerate(PRESS):
                if not a0 < u0 < b0: continue
                P = np.array(P, float); pos = lambda s: (1 - s) ** 2 * P[0] + 2 * s * (1 - s) * P[1] + s * s * P[2]; s = (u0 - a0) / (b0 - a0); es = s ** 1.6; c = pos(es); c1 = pos(min(1, (s + .02)) ** 1.6); V = (c1 - c) / (.02 * (b0 - a0)); rr = np.hypot((g[0] - c[0]), (g[1] - c[1])) / r; down = step(0, .55, s) * step(1, .86, s); tilt = .10 * ((g[0] - c[0]) * np.cos(q * 2.4) + (g[1] - c[1]) * np.sin(q * 2.4))
                C = np.minimum(C, HX - .02 + 1.6 * (1 - down) + .42 * rr ** 2 + np.maximum(tilt, -.03)); G += 48 * down * np.exp(-(rr / 1.5) ** 2); f = np.exp(-(rr / .9) ** 2) * down * .55; vx += (f * V[0]).astype(f32); vy += (f * V[1]).astype(f32)
            touch = step(-.25, .05, H - C); vx = (vx * touch).astype(f32); vy = (vy * touch).astype(f32); C = C.astype(f32); G = G.astype(f32)
            L.flow(I_(H.shape[0]), I_(H.shape[1]), F_(dx), ptr(H, F_), ptr(C, F_), ptr(vx, F_), ptr(vy, F_), ptr(G, F_), ptr(HX, F_), F_(40.), F_(.02), F_(.35), F_(tick), F_(1e-5))
    return [np.array(out)]
def ball(t):
    """Set down from above, a little squat already, then pressed."""
    e = half(t); a = squashed(e) if t > SET else 0; e = R0 if t <= SET else e; z = Z0 + 3.6 * (1 - np.clip(t / SET, 0, 1) ** 1.5) * (t < SET); th = np.linspace(0, 2 * np.pi, 361); m = 90; f = np.linspace(-np.pi / 2, np.pi / 2, m); rho = np.r_[np.linspace(1e-3, a, 40)[:-1] if a > .01 else [], a + e * np.cos(f[::-1])][:]; zz = np.r_[np.full(39, 2 * e) if a > .01 else [], e + e * np.sin(f[::-1])]
    TH, RH = np.meshgrid(th, rho); ZZ = np.repeat(zz[:, None], 361, 1); x = CX + RH * lumpy(TH) * np.cos(TH); y = CY + RH * lumpy(TH) * np.sin(TH); n = .012 * (np.sin(x * 5 + ZZ * 4) + np.sin(y * 4.3 - ZZ * 5 + 1)); mesh(np.dstack([x, y, z + np.maximum(ZZ + n * step(0, .4, ZZ), 0)])[::-1], lin(GROUND) * 1.0, scene.icing('fondant'), 'ball')
def draw(i, _):
    kit.reset(37); t = i / FPS
    if i >= 38: sheet(h, col, 'fondant'); return
    P, = kept('a3sim', make); sheet(np.full(GX.shape, Z0), np.broadcast_to(BOARD, GX.shape + (3,)), 'fondant', 12)
    if t < FLAT:
        if i > 0: ball(max(t, .02))
        return
    H = map_coordinates(gaussian_filter(P[min(i, SIM - 1)].astype(float), .6), [(GY - Y[0]) / dx, (GX - X[0]) / dx], order=1, mode='nearest'); H = gaussian_filter(H, .022 / D); fin = step(2.15, 2.8, t) * step(.0, .1, H); z = Z0 + np.where(H < .035, -.05, H)
    if i >= 26:                                                                     # the place for the button stays level until the yellow is pressed on to it
        hp = kept('nopad', lambda: [no_pad(h)])[0]; near = 1 - step(.08, .75, pill(*BUTTON)); on = float(np.clip((i - LAND) / (38 - LAND), 0, 1)); end = hp + (h - hp) * step(.75, 1, on) * step(.0, .06, pill(*BUTTON)); z += (end - z) * np.maximum(fin, step(2.08, 2.4, t) * near)
        if i > LAND: button(on, h, col, z)
    else: z += (h - z) * fin
    sheet(z, PINK, 'fondant', 2)
if __name__ == '__main__':
    m = sys.argv[1]
    if m in ('sim', 'look'): t0 = time.time(); P, = kept('a3sim', make); print('ball', R0, P.shape, time.time() - t0, [(round(float(p.sum() * dx * dx), 2), round(float(p.max()), 2), round(float((p[abs(gy) < 4.2] > .04).mean()), 2)) for p in P[8::3]])
    if m == 'look': f = [int(a) for a in sys.argv[2].split(',')]; clip('a3p', N, draw, w=150, samples=4, only=f, budget=60); contact('a3p', f, f'{WORK}/a3p.png')
    if m == 'clip': clip('a3-pressed-ball', N, draw, 10, budget=95)
