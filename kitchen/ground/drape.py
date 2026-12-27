"""drape.py: the fondant opening, a rolled sheet laid over the board from one side, settled, and smoothed flat by palms.

The finished surface is the one roll.py leaves (the flat sheet, the stand for the cake, the yellow). Nothing here spreads: the sheet is laid down by its leading edge (a thick, rounded edge, carried a little above the board, with a broad soft hump behind it), it settles into a few broad soft folds that stay where they were dropped, and each palm presses the folds out under it and leaves the finished sheet behind. Then the stand and the yellow are put on as in roll.py.

  run.sh drape.py NAME look OUT.png FRAMES      quick grey look, no Blender
  run.sh drape.py NAME film                     the surface at every frame, into EXP_WORK/knife-NAME-drape-fondant
Then:  knife.py NAME-drape-fondant draw WIDTH SAMPLES DIR ; film.sh DIR GROUND.png drape"""
import os, sys, math, numpy as np
from scipy.ndimage import gaussian_filter
import knife, roll
from knife import Shape, WORK, BOARD, YELLOW, step
T, FPS = .13, 12
# first time the sheet is carried, when it is down, when the stand is pressed on, how long, when the yellow is rolled, how long (seconds)
TIMES = dict(tall=dict(lay=(.30, 2.30), pal=(2.40, 4.00), gold=(4.35, 4.75)), wide=dict(lay=(.30, 2.20), pal=(2.30, 3.90), gold=(4.25, 4.65)))
sm = lambda a, b, x: step(a, b, x)
def eas(v): v = float(np.clip(v, 0, 1)); return .30 * v + .70 * v * v * (3 - 2 * v)
class Drape:
    def __init__(s, name):
        s.name = name; D = s.D = .013; s.s = S = Shape(name, D); e = np.load(f'{WORK}/knife-{name}-fondant-end.npz'); st = roll.stand(Shape(name, .0065), 1.)
        s.flat = (e['bh'] - st)[::2, ::2].astype('f4'); s.bh = e['bh'][::2, ::2].astype('f4'); s.F = e['h'][::2, ::2].astype('f4'); s.col = e['bc'][::2, ::2].astype('f4'); s.Fc = e['c'][::2, ::2].astype('f4'); s.t = TIMES[name]; s.Y = roll.plan(name)[4]
        GX, GY = S.GX, S.GY; s.tall = name == 'tall'; q = np.random.default_rng(12)
        # how far along the way it is laid each spot is, and how the leading edge is shaped
        s.dist = (GY.max() - GY) if s.tall else (GX - GX.min()); s.across = GX if s.tall else GY; L = s.dist.max(); s.L = L; A = s.across
        s.edge = .10 * np.sin(A * .55 + .7) + .04 * np.sin(A * 1.7 + 2.1) + .05 * S.soft(1.6, 61) + .10 * (A / (2.2 if s.tall else 5.5)) ** 2         # the front is not a ruler: it bows, wanders, and the middle trails
        s.amp = .62 + .38 * S.soft(1.6, 62)                                                          # the hump is not even from side to side
        # folds that stay where the sheet was dropped: a few broad ones, slanting, dying out across
        folds = np.zeros(GX.shape); spots = [(1.7, .70, .60), (3.6, .50, .72), (5.5, .78, .55), (7.3, .46, .70)] if s.tall else [(2.6, .66, .70), (5.8, .78, .60), (9.2, .50, .80), (12.2, .42, .70)]
        for k, (c, a, w) in enumerate(spots):
            slant = (.22 if k % 2 else -.17) * A + .10 * np.sin(A * 1.4 + k) ; reach = np.clip(.15 + 1.1 * S.soft(1.4, 70 + k) * .8 + .5, 0, 1) ** 1.2
            folds += a * reach * np.exp(-((s.dist - c - slant + .25 * S.soft(1.0, 80 + k)) / w) ** 2) * (1 + .22 * S.soft(1.3, 90 + k))
        s.folds = gaussian_filter(folds, .04 / D)
        # the palms: where each presses and slides (a curve of three points), when, and how big
        P = []
        if s.tall:
            for i in range(5):
                y = 3.75 - 1.85 * i
                for side in (-1, 1): P.append(([(.15 * side, y + .15), (1.15 * side, y - .25), (2.5 * side, y + .12)], 1.10))
        else:
            for i in range(7):
                x = -6.0 + 2.0 * i
                for side in (1, -1): P.append(([(x, .15 * side), (x + .3, 1.45 * side), (x, 3.0 * side)], 1.15))
        s.palms = P; a, b = s.t['pal']; n = len(P); s.pt = [(a + (b - a - .30) * i / (n - 1), a + (b - a - .30) * i / (n - 1) + .30) for i in range(n)]
    def pal(s, t):
        """How much of the sheet has been pressed flat (0 to 1), and the hollow under the hand that is down."""
        S = s.s; m = np.zeros(S.GX.shape, 'f4'); dip = np.zeros(S.GX.shape, 'f4')
        for (pts, r), (t0, t1) in zip(s.palms, s.pt):
            if t <= t0: continue
            u = float(np.clip((t - t0) / (t1 - t0), 0, 1)); P = np.array(pts, float); es = np.linspace(0, u * u * (3 - 2 * u), 14); C = (1 - es[:, None]) ** 2 * P[0] + 2 * es[:, None] * (1 - es[:, None]) * P[1] + es[:, None] ** 2 * P[2]
            q = np.minimum.reduce([np.hypot(S.GX - c[0], S.GY - c[1]) for c in C]); m = np.maximum(m, step(r * 1.15, r * .45, q))
            if u < 1: c = C[-1]; k = np.hypot(S.GX - c[0], S.GY - c[1]) / r; dip += (-.05 * np.exp(-(k / .8) ** 4) + .02 * np.exp(-((k - 1.12) / .3) ** 2)) * min(1, 4 * u) * min(1, 5 * (1 - u))
        return m, dip
    def lump(s, t):
        """The slope the cake stands on is not there until the palms that go over it press the sheet up into it."""
        i, j = (4, 7) if s.tall else (8, 11); t0, t1 = s.pt[i][0], s.pt[j][1]; g = eas((t - t0) / (t1 - t0)); return roll.stand(s.s, 1.) * g, g
    def rub(s, t):
        """The last smoothing pass: a hand rubs the creases (two overlapping strokes) and then the ridge, and wherever it has been the sheet is the finished home height. Returns the mask m (0 to 1), and the shallow press just ahead of the front."""
        if not hasattr(s, '_rg'):
            from scipy.ndimage import maximum_filter
            s._rub = True; s._R = None; H0, _ = s.surface(s.t['pal'][1]); s._R = 1; d0 = H0 - s.bh; s._rub = False
            wh = gaussian_filter(maximum_filter((d0 < -.02).astype('f4'), 25), .4 / s.D); s.wH = np.clip(wh * 2, 0, 1).astype('f4')
            s.band = np.clip(gaussian_filter(maximum_filter((np.abs(d0) > .012).astype('f4'), 15), .3 / s.D) * 1.5, 0, 1).astype('f4')
            s.q = (s.across + .35 * s.dist).astype('f4'); s.qa = s.across.astype('f4'); s._rg = 1
        W = .8; q, qa = s.q, s.qa; q0, q1 = float(q.min()) - 1.2, float(q.max()) + 1.2; a0, a1 = float(qa.min()) - 1.2, float(qa.max()) + 1.2; mid = .5 * (q0 + q1); ov = .12 * (q1 - q0)
        ease = lambda a, b: float(np.clip((t - a) / (b - a), 0, 1)) ** 1 * 1.0
        def sm3(x): return x * x * (3 - 2 * x)
        e1 = sm3(ease(3.34, 3.58)); e2 = sm3(ease(3.56, 3.78)); e3 = sm3(ease(3.76, 4.15))
        f1 = q0 + (mid + ov - q0) * e1; f2 = (mid - ov) + (q1 - (mid - ov)) * e2; f3 = a0 + (a1 - a0) * e3
        m1 = step(f1 + W, f1, q) if e1 > 0 else 0 * q
        m2 = step(f2 + W, f2, q) * step(mid - ov - .6, mid - ov, q) if e2 > 0 else 0 * q
        m3 = step(f3 + W, f3, qa) if e3 > 0 else 0 * q
        m = (1 - s.wH) * np.maximum(m1, m2) + s.wH * m3; dip = 0 * m
        for e, f, qq in ((e1, f1, q), (e2, f2, q), (e3, f3, qa)):
            if 0 < e < 1: dip = dip - .02 * np.exp(-((qq - f - .55 * W - .15) / .35) ** 2) * s.band * (1 - m)
        if t >= 4.15: m = np.ones_like(m); dip = 0 * m
        return m.astype('f4'), dip.astype('f4')
    def surface(s, t):
        S = s.s; a0, a1 = s.t['lay']; front = -1.3 + (s.L + 2.9) * eas((t - a0) / (a1 - a0)); d = front - s.dist - s.edge; on = d > 0
        L0, v = s.lump(t); L0 = L0 * (1 if t < s.pt[0][0] else 1)
        settle = 1 - .55 * float(step(a1, a1 + .7, t)); ramp = sm(.15, 1.5, d); hump = s.amp * (.85 * np.exp(-((d - .70) / .62) ** 2) + .16 * np.exp(-((d - 1.8) / .5) ** 2))
        top = s.flat + T + s.folds * ramp * settle + hump
        m, dip = s.pal(t); top = top + (s.flat + T - top) * m + dip * on
        rc = .13; cap = np.sqrt(np.clip(1 - (1 - np.clip(d / rc, 0, 1)) ** 2, 0, 1)); cloth = gaussian_filter(L0, .10 / s.D) * sm(0, .5, d)
        H = -T + np.where(on, np.maximum(np.maximum(top, .02) * cap + cloth, L0 * (1 - m * 0)), L0); C = np.where((on | (L0 > .02))[..., None], s.col, BOARD).astype('f4'); u = 0
        if t >= s.t['pal'][1]: H = s.bh + 0 * H if False else H
        if t > 3.34 and not getattr(s, '_rub', False):
            mr, dr = s.rub(t); H = H * (1 - mr) + s.bh * mr + dr * (1 - mr) * on; C = C * (1 - mr[..., None]) + s.col * mr[..., None]
        tg = s.t['gold']
        if t > tg[0]: v = float(np.clip((t - tg[0]) / (tg[1] - tg[0]), 0, 1)); u = roll.yellow(S, s.Y, v); H = s.bh + u; k = step(.004, .03, u)[..., None]; C = s.col * (1 - k) + YELLOW * k
        return H, C
def frame(F, t):
    H, C = F.surface(t); return H, C
def film(name, n=59, budget=100):
    import time; t0 = time.time(); F = Drape(name); d = f'{WORK}/knife-{name}-drape-fondant'; os.makedirs(d, exist_ok=True)
    for i in range(n):
        f = f'{d}/{i:03d}.npz'
        if os.path.exists(f): continue
        if time.time() - t0 > budget: print('run again', i); return
        H, C = F.surface(i / FPS); b = gaussian_filter((H < -T + .004).astype('f4'), .8)[..., None]; C = C * (1 - b) + BOARD * b
        np.savez(f + '.part.npz', h=H.astype('f4'), c=(np.clip(C, 0, 1) ** .5 * 255).astype(np.uint8)); os.replace(f + '.part.npz', f)
    print('ALL WORKED OUT')
if __name__ == '__main__' and sys.argv[2] == 'film': film(sys.argv[1], *[int(x) for x in sys.argv[3:]])
if __name__ == '__main__' and sys.argv[2] == 'look':
    from PIL import Image; F = Drape(sys.argv[1]); ims = []
    for i in [int(x) for x in sys.argv[4].split(',')]: H, C = F.surface(i / FPS); ims.append(Image.fromarray(knife.shade(F.s, H + .13, C, 200 if F.tall else 400)))
    cols = 8 if F.tall else 3; W, Hh = ims[0].size; o = Image.new('RGB', ((W + 4) * cols, (Hh + 4) * -(-len(ims) // cols)), 'white')
    for n, i in enumerate(ims): o.paste(i, ((W + 4) * (n % cols), (Hh + 4) * (n // cols)))
    o.save(sys.argv[3])
