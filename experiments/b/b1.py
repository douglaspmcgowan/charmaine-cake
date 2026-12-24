"""b1.py: the page is iced stroke by stroke. python b1.py [look | FRAME,FRAME… | all]"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as c, numpy as np
from strokes import Canvas, Stroke, film, shade
from scene import BUTTON, ACCENT
A, B, C_, D_, E = '#f0a5b3', '#ec98a9', '#f4b5c0', '#e98fa2', '#f1abb8'; N, FPS = 36, 10
import hashlib; HERE = os.path.dirname(os.path.abspath(__file__)); TAG = lambda f: hashlib.md5(b''.join(open(os.path.join(HERE, x), 'rb').read() for x in ('strokes.py', f))).hexdigest()[:6]                 # a new simulation when the code changes
def plan():
    bx, by, hw, hh = BUTTON; big = dict(rim=.05, lift=.075, lip=.07)
    return [(Stroke(P, w, load, t1, t2, seed=i + 1, **{**big, **o}), a, d) for i, (P, w, load, t1, t2, a, d, o) in enumerate([
        ([(-2.5, -.55), (0, .45), (2.5, 1.75)], .95, .50, A, C_, .12, .60, dict(skew=.16)),
        ([(2.5, 3.15), (.2, 2.45), (-2.5, 1.25)], .95, .50, B, A, .54, .56, dict(skew=-.24, tilt=.03)),
        ([(-2.5, -1.2), (-.2, -1.25), (2.5, -.1)], .90, .44, E, C_, .92, .50, dict(skew=.12)),
        ([(2.5, 4.1), (0, 3.95), (-2.6, 3.25)], .95, .44, C_, B, 1.18, .46, dict(skew=-.2, tilt=-.02)),
        ([(-2.5, -2.05), (.2, -2.75), (2.6, -2.05)], .95, .46, A, D_, 1.44, .48, dict(skew=.22)),
        ([(2.5, -4.1), (.1, -4.0), (-2.6, -3.55)], .92, .48, E, A, 1.74, .48, dict(skew=-.2, tilt=.03)),
        ([(-1.55, 2.15), (-1.95, .2), (-1.0, -1.45), (.6, -1.65), (2.6, -.25)], .66, .95, C_, E, 2.02, .74, dict(tilt=.05, skew=-.15, lift=.13, flex=.12, wave=.5, rim=.06)),
        ([(-2.45, 2.62), (0, 2.80), (2.4, 2.72)], .88, .48, A, E, 2.42, .46, dict(lift=.08, rim=.03, grain=.0028, flex=.15)),
        ([(-.9, -4.75), (.9, -4.3), (2.55, -3.1)], .56, .46, C_, B, 2.70, .36, dict(lift=.10, flex=.12, skew=.2)),
        ([(bx - hw, by - .05), (bx, by + .07), (bx + hw + .1, by + .01)], hh * 1.02, .72, ACCENT, None, 3.02, .36, dict(lift=.17, rim=.05, flex=.05, lip=.05, grain=.005, dry=.006, wave=.3))])]
def frames():
    out = []
    for h, col in film(Canvas(), plan(), N, FPS): out += [h[::2, ::2], col[::2, ::2]]
    return out
def draw(i, f): F = c.cached('b1-sim-' + TAG('b1.py'), frames); c.kit.reset(37); h, col = F[2 * i], F[2 * i + 1]; c.mesh(np.dstack([c.GX[::2, ::2], c.GY[::2, ::2], h]), col, c.scene.icing('frosting'))
def strip(name, F, pick, k=2):
    from PIL import Image; import strokes; D0 = strokes.D; strokes.D = D0 * 2; a = [shade(F[2 * i], F[2 * i + 1], k) for i in pick]; strokes.D = D0; Image.fromarray(np.hstack([np.pad(q, ((0, 0), (0, 6), (0, 0)), constant_values=255) for q in a])).save(name)
if __name__ == '__main__':
    m = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if m == 'look':
        import time; t = time.time(); F = c.cached('b1-sim-' + TAG('b1.py'), frames); print(time.time() - t); strip(c.WORK + '/look.png', F, [3, 5, 8, 11, 14, 18]); strip(c.WORK + '/look2.png', F, [21, 24, 27, 30, 33, 35])
    else: c.clip('b1-strokes', N, draw, FPS, only=None if m == 'all' else [int(q) for q in m.split(',')])
