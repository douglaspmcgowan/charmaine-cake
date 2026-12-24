"""b2.py: one dollop, spread outward by swirling strokes until it fills the board. python b2.py [look | FRAME,FRAME… | all]"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as c, numpy as np, b1
from strokes import Canvas, Stroke, film, lin, step, soft, GX, GY, D
from scene import BUTTON, ACCENT
A, B, C_, D_, E = b1.A, b1.B, b1.C_, b1.D_, b1.E; N, FPS = 36, 10; MID = (.02, .25)
def dollop():
    """Icing dropped off a spoon: a round heap with a turned-over top and the folds it fell in."""
    o = Canvas(); x, y = GX - MID[0], GY - MID[1]; r = np.hypot(x, y * .94) * (1 + .05 * soft(.7, 51)); a = np.arctan2(y, x); R = 1.42; q = np.clip(r / R, 0, 1); body = 1.02 * (1 - q ** 2.3) ** .62
    turn = a + 2.6 * np.log(r / R + .10); fold = np.sin(turn) ; ridge = (.5 + .5 * fold) ** 1.6; body = body * (1 + .20 * (ridge - .4) * step(0, .25, q) * step(1.02, .75, q)) + .20 * np.exp(-((x - .10) ** 2 + (y - .06) ** 2) / .055); h = np.where(r < R, np.maximum(o.h, body), o.h)
    on = step(R + .004, R - .012, r)[..., None]; m = step(-.6, .8, fold + .4 * soft(.3, 52))[..., None]; o.col = (o.col * (1 - on) + (lin(A) * (1 - m) + lin(C_) * m) * on).astype(np.float32); o.h = c.scene.gaussian_filter(h, .02 / D).astype(np.float32); return o
def plan():
    bx, by, hw, hh = BUTTON; big = dict(rim=.06, lift=.085, lip=.05, wave=.55, flex=.2, keep=1., load=.24)
    return [(Stroke(P, w, tone=t1, tone2=t2, seed=i + 61, **{**big, **o}), a, d) for i, (P, w, t1, t2, a, d, o) in enumerate([
        ([(-.2, .75), (-1.15, -.8), (-.55, -2.6), (1.1, -3.75), (2.7, -3.75)], .90, A, C_, .28, .72, dict(level=.52)),
        ([(.25, -.25), (1.15, 1.3), (.6, 3.0), (-1.0, 3.95), (-2.7, 3.85)], .90, A, B, .66, .70, dict(level=.38)),
        ([(.1, .85), (-.35, -.8), (.7, -2.05), (2.7, -2.25)], .86, C_, A, 1.06, .56, dict(level=.26)),
        ([(-.1, -.35), (.45, 1.25), (-.5, 2.4), (-2.7, 2.35)], .86, B, A, 1.36, .56, dict(level=.17)),
        ([(-.6, -.55), (1.1, -.45), (1.72, 1.0), (1.55, 2.9), (.9, 4.8)], .84, A, E, 1.66, .60, dict(level=.10)),
        ([(.6, 1.0), (-1.1, .95), (-1.72, -.6), (-1.55, -2.6), (-.9, -4.8)], .84, E, C_, 1.94, .60, dict(level=.07)),
        ([(1.35, 1.75), (.35, .65), (-.5, -.2), (-1.3, -1.7)], .95, C_, A, 2.20, .44, dict(level=.06, load=.36, lift=.10, skew=.2)),
        ([(-1.35, 1.75), (-1.8, .1), (-.9, -1.4), (.7, -1.5), (2.7, .1)], .64, A, E, 2.42, .60, dict(load=.75, level=.10, lift=.13, flex=.12, wave=.5, tilt=.05, skew=-.15)),
        ([(-2.45, 2.62), (0, 2.80), (2.4, 2.72)], .88, A, E, 2.72, .42, dict(load=.44, lift=.07, rim=.03, grain=.0028, flex=.15)),
        ([(bx - hw, by - .05), (bx, by + .07), (bx + hw + .1, by + .01)], hh * 1.02, ACCENT, None, 3.05, .36, dict(load=.72, lift=.17, rim=.05, flex=.05, dry=.006, wave=.3, grain=.005))])]
def frames():
    out = []; o = dollop(); i = 0
    for h, col in film(o, plan(), N, FPS, steep=1.0):
        out += [h[::2, ::2], col[::2, ::2]]; i % 5 == 0 and print(i, 'icing', round(float(o.h.sum() * D * D), 2), flush=True); i += 1
    return out
def draw(i, f): F = c.cached('b2-sim-' + b1.TAG('b2.py'), frames); c.kit.reset(37); h, col = F[2 * i], F[2 * i + 1]; c.mesh(np.dstack([c.GX[::2, ::2], c.GY[::2, ::2], h]), col, c.scene.icing('frosting'))
if __name__ == '__main__':
    m = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if m == 'look':
        F = c.cached('b2-sim-' + b1.TAG('b2.py'), frames); b1.strip(c.WORK + '/look.png', F, [0, 4, 7, 9, 12, 15]); b1.strip(c.WORK + '/look2.png', F, [18, 21, 24, 27, 30, 35])
    else: c.clip('b2-dollop', N, draw, FPS, only=None if m == 'all' else [int(q) for q in m.split(',')])
