"""spread.py: the frosting films. The first strokes are the approved ones from experiments/b; the last coat is the home page's own strokes, in their own order, so the film ends on that very icing.

  run.sh spread.py dollop|strokes sim | look FRAMES OUT.png [WIDTH] | draw | encode"""
from reel import *; sys.path.insert(0, ROOT + '/experiments/b')
import pickle, coat, b1, b2
from strokes import Canvas, Stroke, slump
from scipy.ndimage import gaussian_filter
name = sys.argv[1]; N = 48
if name == 'dollop': START, FIRST, OPEN, STEEP = b2.dollop, b2.plan()[:6], 2.05, 1.0
else: START, FIRST, OPEN, STEEP = Canvas, b1.plan()[:6], 2.0, None
GAP, LONG, KEEP = .082, .36, 16; BTN = OPEN + GAP * (KEEP - 1) + .10


t_ = np.radians(scene.TIP); x_, y_ = GX, GY - scene.BASE[1]; e_ = np.hypot(x_ / 1.36, y_ / (1.36 * np.sin(t_))) + 1e-6; d_ = (e_ - 1) * np.hypot(x_, y_) / e_; d_ = d_ + .07 * soft(.45, 21) * step(0, .4, d_)
HILL = np.maximum(.16 * np.logaddexp(0, (scene.BASE[2] - y_ / np.tan(t_)) / .16), 0) * (1 - step(-.05, 1.45, d_)); W_ = step(0, .5, HILL)
ROUGH = .055 * np.sin(d_ * 15 + np.arctan2(y_, x_) * 2.2 + 1.1 * soft(.7, 23)) * step(.02, .25, d_) * step(1.2, .5, d_) * step(0, .5, HILL + .25 * (1 - step(-.05, 1.45, d_))) + .11 * np.exp(-((d_ - .05) / .10) ** 2) * (1 + .35 * soft(.25, 25)) * step(1.4, -.2, y_)
def raised(h, up, made):
    """scene.nest, as far as it has got: how much of the hill has been pushed up at each spot, and where the last coat has been laid."""
    g = h * (1 - .45 * W_ * up) + HILL * up + ROUGH * made; w = W_ * np.maximum(up, made); return gaussian_filter(g, .02 / D) * w + g * (1 - w)


def sim(budget=95):
    t0 = time.time(); d = f'{WORK}/{name}-sim'; os.makedirs(d, exist_ok=True); st = f'{d}/state.pkl'; keep, lone, tv, fh, fc, _ = coat.finish(KEEP)
    if os.path.exists(st): i0, can, first, last, made = pickle.load(open(st, 'rb'))
    else:
        last = []
        for q, (i, r) in enumerate(keep):
            yellow = q == len(keep) - 1; o = dict(load=.72, lift=.17, rim=.05, flex=.05, dry=.006, wave=.3, grain=.005) if yellow else dict(load=.30, lift=.05, rim=.03, lip=.04, wave=.62, flex=.3, skew=[-.15, .15, 0][q % 3])
            last.append([Stroke(r['path'], r['w'] * (1 if yellow else .97), tone=r['tone'], seed=300 + i, **o), BTN if yellow else OPEN + GAP * q, .40 if yellow else LONG])
        i0, can, first, made = 0, START(), FIRST, np.zeros(GX.shape, 'f4')
        print('hill is right', float(np.abs(raised(fh, 1., 1.) - scene.nest(fh.astype(float), fc, 'frosting')).max()))
    def own(q, k):
        """Behind the blade lies the finished icing."""
        i, r = keep[q]; f = k.sg[min(k.i, len(k.sg) - 1)] / k.L if k.i < len(k.sg) else 2; f -= .03; S_ = r['S']; m = r['a'] * step(f + .012, f - .012, r['v']); can.h[S_] += (r['h'] - can.h[S_]) * m; can.col[S_] += (r['col'] - can.col[S_]) * m[..., None]; made[S_] = np.maximum(made[S_], m)
        m = np.where(lone == i, step(f + .02, f - .02, tv), 0); s = np.where(m > 0);
        if len(s[0]): b = np.s_[s[0].min():s[0].max() + 1, s[1].min():s[1].max() + 1]; m = m[b]; can.h[b] += (fh[b] - can.h[b]) * m; can.col[b] += (fc[b] - can.col[b]) * m[..., None]; made[b] = np.maximum(made[b], m)
    for f in range(i0, N):
        if time.time() - t0 > budget: pickle.dump((f, can, first, last, made), open(st + '.part', 'wb')); os.replace(st + '.part', st); print(name, f, 'of', N, 'run again'); return
        t1 = f / FPS
        for t in np.linspace(t1 - 1 / FPS, t1, 4)[1:]:
            for k, a, dur in first:
                if t > a and k.i < len(k.sg): can.lay(k, min(1, (t - a) / dur))
            for q, (k, a, dur) in enumerate(last):
                if t > a and k.i < len(k.sg): can.lay(k, min(1, (t - a) / dur)); own(q, k)
        if STEEP and t1 < OPEN + .2: slump(can, STEEP)
        if t1 > max(a + dur for _, a, dur in first):                        # nothing laid later may lie over the last coat
            for q, (k, a, dur) in enumerate(last):
                if k.i > 0: own(q, k)
        live = [k for k, a, dur in first + last if a < t1 < a + dur]; h, col = can.show(*live); g = gaussian_filter(can.h, .012 / D); q = step(.03, .01, np.abs(h - g)) * made; h = h + (g - h) * q; col = col + (can.col - col) * q[..., None]
        on = gaussian_filter((np.abs(can.col - lin(b1.strokes.BOARD if hasattr(b1, 'strokes') else '#fbf1e2')).sum(2) > .15).astype('f4'), .10 / D); up = np.maximum(gaussian_filter(made, .10 / D) ** .7, on * .85 * step(.55, 2.3, t1)); up = np.where(made > .999, 1, up)
        np.savez(f'{d}/{f:03d}.part.npz', h=raised(h, up, made)[::2, ::2].astype('f4'), c=col[::2, ::2].astype('f2')); os.replace(f'{d}/{f:03d}.part.npz', f'{d}/{f:03d}.npz')
    print(name, 'ALL WORKED OUT', 'left to go', float(np.abs(can.h - fh)[80:-80, 80:-80].max()), float(made[80:-80, 80:-80].min()))
DONE = int(np.ceil((BTN + .40) * FPS)) + 1
def build(i):
    if i >= DONE: return False
    z = np.load(f'{WORK}/{name}-sim/{i:03d}.npz'); mesh(np.dstack([GX[::2, ::2], GY[::2, ::2], z['h']]), z['c'].astype('f4'), scene.icing('frosting'))
if __name__ == '__main__':
    m = sys.argv[2]
    if m == 'sim': sim()
    if m == 'look': f = [int(q) for q in sys.argv[3].split(',')]; w = int((sys.argv[5:] or [156])[0]); frames(name, N, build, f, w, 4 if w < 300 else 10) and strip(name, f, sys.argv[4], w)
    if m == 'draw': frames(name, N, build)
    if m == 'encode': encode(name, N, int((sys.argv[3:] or [18])[0]))
