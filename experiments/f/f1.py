"""f1.py: home to gallery in frosting. The knife scrapes the old words off and lays pink over the place, works the cake's print smooth, renews the button, and the new words are piped. Everything else is never touched.
python f1.py sim | look FRAMES [WIDTH] | all"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from move import *; from knife import Canvas, Stroke, shade
N, FPS = 36, 12; bx, by, hw, hh = BUTTON; CAKE = Cake()
def plan():
    """(stroke, when it starts, how long it takes, how much of the hill it presses down)"""
    return [(Stroke(P, w, load, t1, t2, seed=s, **o), a, d, k) for P, w, load, t1, t2, s, a, d, k, o in [
        ([(-2.75, 2.94), (-.3, 3.10), (2.75, 3.02)], .50, .36, '#f0a5b3', '#ec98a9', 5, .26, .56, 0, dict(lift=.045, press=.02, wipe=1, pick=3, flex=.08, rim=.026, skew=.16, wave=.8)),
        ([(2.75, 2.42), (.2, 2.27), (-2.75, 2.34)], .47, .34, '#f1abb8', '#eea0b0', 6, .70, .52, 0, dict(lift=.045, press=.02, wipe=1, pick=3, flex=.08, rim=.026, skew=-.18, wave=.8)),
        ([(-2.75, 2.70), (-.4, 2.80), (2.75, 2.71)], .37, .34, '#f0a5b3', '#f1abb8', 12, 1.12, .44, 0, dict(lift=.05, wipe=1, flex=.12, rim=.024, skew=.2, wave=.8)),
        ([(2.6, -.55), (1.1, -1.75), (-.7, -1.95), (-2.6, -.95)], .58, .42, '#ec98a9', '#f3b2bd', 7, .98, .52, .62, dict(lift=.05, rim=.04, skew=-.2)),
        ([(-2.6, -1.62), (-.5, -2.2), (1.2, -2.08), (2.6, -1.2)], .46, .32, '#f0a5b3', '#f3b2bd', 8, 1.32, .46, .6, dict(lift=.045, rim=.035, skew=.2)),
        ([(-2.5, .55), (-.6, -.75), (1.1, -.85), (2.6, .15)], .60, .40, '#f1abb8', '#ec98a9', 9, 1.62, .44, .6, dict(lift=.045, rim=.035, skew=.15)),
        ([(bx - hw - .02, by - .03), (bx, by + .05), (bx + hw + .12, by + .01)], hh * 1.05, .34, ACCENT, None, 10, 1.72, .42, 0, dict(lift=.075, press=.03, wipe=1, pick=2, rim=.05, flex=.05, lip=.05, grain=.005))]]
def sim():
    h0, c0, _ = c.full('frosting', 'home'); flat = c.bare('frosting', 'gallery')[0]; hill = np.maximum(gaussian_filter(c.bare('frosting', 'home')[0] - flat, .10 / D), 0); cv = Canvas(h0 - hill, c0); P = plan(); left = np.ones(h0.shape, np.float32); opened = np.zeros(h0.shape, np.float32); out = []
    M0 = CAKE.at(0); zp, ins = slab(M0, -.16); ins = ins + .022 * soft(.12, 71); pull = .006 * np.maximum(soft(.03, 72), 0) ** 2 + .014 * soft(.16, 73); edge = np.exp(-((ins + .05) / .085) ** 2) * (1 + .5 * soft(.12, 74)) * .055
    def tick(t):
        nonlocal left, opened
        M = CAKE.at(t); zb, inn = slab(M, buried(t)); free = gaussian_filter(((inn > 0) & (zb > cv.h + hill * left + .012)).astype(np.float32), 2.) * (t < 1.2); g = np.maximum(opened, step(.15, .85, free)) if t < 1.2 else opened; d = g - opened
        if d.max() > 1e-3: dep = step(-.02, .10, ins); full = cv.h + hill * left; tgt = np.maximum(zp, h0 - .13) + pull; cv.h += (d / np.maximum(1 - opened, 1e-3) * ((np.minimum(tgt, full) - full) * dep)).astype(np.float32); opened = g
        lip = rhythm(t, ((0, 0), (.2, 0), (.6, 1), (3, 1))); cv.h += (edge * (lip - tick.lip) * step(-1.5, -.4, GY * -1 - 2.2)).astype(np.float32) if lip > tick.lip else 0; tick.lip = lip
        f = np.ones(h0.shape, np.float32)
        for k, a, dd, press in P:
            if press and t > a:
                W_ = k.find(); s, u = W_; front = k.ways(min(1, (t - a) / dd)) * k.L; m = press * np.exp(-(u / (1.35 * k.w)) ** 2) * step(-.30, .12, front - s) * (s < 50); q = np.ones(h0.shape, np.float32); q[k.S] = 1 - m; f *= gaussian_filter(q, 3)
        f = f * (1 - .55 * rhythm(t, ((0, 0), (.9, 0), (2.2, 1), (3, 1)))); left = np.minimum(f, left)
        for k, a, dd, _ in P:
            if t > a and k.i < len(k.sg): cv.lay(k, min(1, (t - a) / dd))
    tick.lip = 0
    for n in range(N):
        for t in ((n - .5) / FPS, n / FPS):
            if t > 0: tick(t)
        h, col = cv.show(*[k for k, a, d, _ in P if a < n / FPS < a + d]); out += [(h + hill * left).astype(np.float32), col.astype(np.float32)]
    h, col = out[-2:]; words = [(Words(h, col, 'Crown on a pillow', .47, 0, 2.75, CREAM, 1.12), ((1.46, 0), (1.78, .28), (1.88, .345), (2.2, .72), (2.28, .76), (2.54, 1))), (Words(h, col, 'Back home', .40, bx, by - .02, '#5a2413', .9, 9, .45), ((2.2, 0), (2.42, .44), (2.5, .5), (2.75, 1)))]
    for n in range(N):
        for w, k in words: out[2 * n], out[2 * n + 1] = w.lay(out[2 * n], out[2 * n + 1], rhythm(n / FPS, k))
    return [a[::2, ::2] for a in out]
def draw(i, f): F = c.cached('f1-sim', sim); kit.reset(37); h, col = F[2 * i], F[2 * i + 1]; c.mesh(np.dstack([GX[::2, ::2], GY[::2, ::2], h]), col, scene.icing('frosting')); t = i / FPS; CAKE.put(t, buried(t))
def strip(name, F, pick, k=2):
    from PIL import Image; import knife; D0 = knife.D; knife.D = D0 * 2; a = [shade(F[2 * i], F[2 * i + 1], k) for i in pick]; knife.D = D0; Image.fromarray(np.hstack([np.pad(q, ((0, 0), (0, 6), (0, 0)), constant_values=255) for q in a])).save(name)
if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'sim':
        import time; t = time.time(); f = f'{c.WORK}/f1-sim.npz'; os.path.exists(f) and os.remove(f); F = c.cached('f1-sim', sim); print('sim', time.time() - t); strip(c.WORK + '/f1-a.png', F, [0, 5, 8, 10, 12, 14, 16]); strip(c.WORK + '/f1-b.png', F, [18, 20, 22, 24, 27, 30, 35])
    else: pages('f1-scrape-repaint', N, draw, FPS, a)
