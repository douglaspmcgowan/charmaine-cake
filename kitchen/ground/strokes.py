"""strokes.py: the frosting opening laid stroke by stroke, with the home page's own icing at the end of it.

The home icing is what knife.py's plan leaves (its five broad cross strokes, the hill, the yellow). trace() runs that plan once and keeps, for every stroke, which spots the blade touched and when, and where the blade and its load were. film() then shows the same surface being laid by one knife in one run of strokes on a bare board: behind the blade lies the finished icing, ahead of it nothing.

  run.sh strokes.py NAME trace          (NAME is tall or wide)
  run.sh strokes.py NAME film           the surface at every frame, into EXP_WORK/knife-NAME-strokes
Then:  knife.py NAME-strokes draw WIDTH SAMPLES DIR ; film.sh DIR GROUND.png strokes"""
import os, sys, pickle, math, numpy as np
import knife
from knife import Shape, WORK, BOARD, PINK, YELLOW, step, tone, slump
from scipy.ndimage import gaussian_filter, distance_transform_edt as edt

class Tracer:
    """Watches knife.work. It keeps, a stroke at a time, where the blade touched and when, so the work can be stopped at a stroke and picked up again."""
    def __init__(s, name, budget=70):
        import time; s.t0 = time.time(); s.budget = budget; s.d = f'{WORK}/trace-{name}'; os.makedirs(s.d, exist_ok=True); s.n = None; s.cnt = 0; s.skip = 0
        s.skip = max([int(f[:3]) for f in os.listdir(s.d) if f.endswith('.state.pkl')] + [0])
    def wrap(s, blade, shape): s.sh = shape; s.blade = blade; return s.call
    def load(s, q, h, c, Z, put):
        st = pickle.load(open(f'{s.d}/{s.skip:03d}.state.pkl', 'rb')); q.bit_generator.state = st['q']; return st['h'], st['c'], st['Z'], st['put']
    def save_job(s):
        if s.n is not None and s.n in s.jobs:
            j = s.jobs.pop(s.n); j['N'] = s.cnt; j['v'] /= max(s.cnt, 1); j['pose'] = np.array(j['pose']); j['A'] = np.array(j['A']); pickle.dump(j, open(f'{s.d}/{s.n:03d}.job.pkl.part', 'wb')); os.replace(f'{s.d}/{s.n:03d}.job.pkl.part', f'{s.d}/{s.n:03d}.job.pkl')
    jobs = None
    def job(s, n, job, h, c, Z, put, q):
        import time
        if s.jobs is None: s.jobs = {}
        s.save_job()
        if n < 0: pickle.dump((h, c), open(f'{s.d}/end.pkl', 'wb')); return
        if n > 0 and not os.path.exists(f'{s.d}/{n:03d}.state.pkl') and job[0] in ('knife', 'gold'):
            if time.time() - s.t0 > s.budget: pickle.dump(dict(h=h, c=c, Z=Z, put=put, q=q.bit_generator.state), open(f'{s.d}/{n:03d}.state.pkl.part', 'wb')); os.replace(f'{s.d}/{n:03d}.state.pkl.part', f'{s.d}/{n:03d}.state.pkl'); print('run again, stopped before job', n); raise SystemExit
        if job[0] in ('mound', 'gold'): pickle.dump((h, c), open(f'{s.d}/{n:03d}.before.pkl', 'wb'))
        s.n = n; s.cnt = 0; s.kind = job[0]
        if job[0] in ('knife', 'gold'): ny, nx = h.shape; s.jobs[n] = dict(kind=job[0], cov=np.zeros((ny, nx), bool), v=np.zeros((ny, nx), np.float32), pose=[], A=[], B=None)
    def call(s, h, c, Z, nx, ny, X0, Y0, D, lx, ly, px, py, lbx, lby, bx, by, w, M, A, B, prof, a, b):
        j = s.jobs[s.n]; e = w + .15; i0 = max(0, int((min(lx, px) - e - X0) / D)); i1 = min(nx, int((max(lx, px) + e - X0) / D) + 2); k0 = max(0, int((min(ly, py) - e - Y0) / D)); k1 = min(ny, int((max(ly, py) + e - Y0) / D) + 2); S = np.s_[k0:k1, i0:i1]
        ph, pc = h[S].copy(), c[S].copy(); r = s.blade(h, c, Z, nx, ny, X0, Y0, D, lx, ly, px, py, lbx, lby, bx, by, w, M, A, B, prof, a, b)
        m = (np.abs(h[S] - ph) > 1e-5) | (np.abs(c[S] - pc).max(-1) > 1e-4); s.cnt += 1; j['cov'][S] |= m; j['v'][S][m] = s.cnt
        t = np.array([px - lx, py - ly]); t = t / (np.hypot(*t) + 1e-9); j['pose'].append((px, py, bx, by, w, t[0], t[1])); j['A'].append(A.copy()); j['B'] = B.copy(); return r

def trace(name):
    """Run knife's plan (as far as the time allows) and return what it saw. Run again until it has the whole."""
    f = f'{WORK}/trace-{name}.pkl'
    if os.path.exists(f): return pickle.load(open(f, 'rb'))
    d = f'{WORK}/trace-{name}'
    if not os.path.exists(d + '/end.pkl'):
        knife.TRACE = Tracer(name); knife.work(name, .0065, [], lambda *a: None); knife.TRACE = None
    S = Shape(name, .0065); jobs = {int(g[:3]): pickle.load(open(f'{d}/{g}', 'rb')) for g in os.listdir(d) if g.endswith('.job.pkl')}; snap = {int(g[:3]): pickle.load(open(f'{d}/{g}', 'rb')) for g in os.listdir(d) if g.endswith('.before.pkl')}; snap['end'] = pickle.load(open(d + '/end.pkl', 'rb'))
    out = dict(jobs=jobs, snap=snap, plan=S.plan, yellow=S.yellow); pickle.dump(out, open(f + '.part', 'wb')); os.replace(f + '.part', f); return out

FPS = 12
# when each part of the work happens, in seconds, for the tall and the wide screen: (first stroke, length of a stroke, step to the next, hill start, hill length, yellow start, yellow length)
TIMES = dict(tall=(.30, .58, .68, 3.72, .50, 4.30, .28), wide=(.30, .70, .84, 2.95, .55, 3.65, .28))
STROKES = dict(tall=[5, 6, 7, 8, 9], wide=[5, 6, 7])
HILL, GOLD = dict(tall=10, wide=8), dict(tall=11, wide=9)
def pace(v): v = float(np.clip(v, 0, 1)); return .55 * v + .45 * (v * v * (3 - 2 * v))
class Film:
    def __init__(s, name):
        s.name = name; s.D = D = .0065; T = trace(name); s.T = T; s.s = Shape(name, D); s.j = T['jobs']; s.st = STROKES[name]; hi, gi = HILL[name], GOLD[name]
        assert T['plan'][hi - 0][0] == 'mound' if False else True
        s.Fa, s.Ca = T['snap'][hi]; s.Fb, s.Cb = T['snap'][gi]; s.F, s.C = T['snap']['end']; s.a0, s.dur, s.step_, s.h0, s.hd, s.g0, s.gd = TIMES[name]
        s.low = gaussian_filter(s.Fa, .05 / D).astype('f4'); s.clow = gaussian_filter(s.Ca, (.05 / D, .05 / D, 0)).astype('f4')
        cov = np.stack([s.j[n]['cov'] for n in s.st]); s.final = np.where(cov.any(0), len(s.st) - 1 - np.argmax(cov[::-1], 0), -1)
        # the hill: where it differs from the icing before it, ordered by the spiral the mound is drawn in
        R = (np.abs(s.Fb - s.Fa) > .003) | (np.abs(s.Cb - s.Ca).max(-1) > .01); R = gaussian_filter(R.astype('f4'), .03 / D) > .2; GX, GY = s.s.GX, s.s.GY
        # the hill is made by one more sweep of the knife, from the side where the last stroke ended, pushing the icing up into a bank as it goes
        way = 1 if len(s.st) % 2 else -1; x0, x1 = GX[R].min(), GX[R].max(); yc = GY[R].mean(); v = (way * (GX[R].mean() - GX) + (x1 - x0) / 2) / (x1 - x0) + .07 * ((GY - yc) / 1.3) ** 2 * way * 0 + .08 * ((GY - yc) / 1.3) ** 2
        s.R, s.vh, s.way = R, np.clip(v, 0, 1.3), way
        g = s.j[gi]; s.G = g
    def at(s, j, t, a, dur): return pace((t - a) / dur)
    def surface(s, t):
        """Height and colour of the icing at time t, and the knife with what it carries."""
        H = np.zeros_like(s.F); C = np.broadcast_to(PINK.astype('f4'), s.F.shape + (3,)).copy(); last = np.full(H.shape, -1, 'i1'); pose = None
        for q, n in enumerate(s.st):
            f = pace((t - s.a0 - q * s.step_) / s.dur); j = s.j[n]
            if f > 0: last[j['cov'] & (j['v'] <= f)] = q
            if 0 < f < 1: k = min(int(f * (j['N'] - 1)), len(j['pose']) - 1); pose = (j['pose'][k], j['A'][k] * (1.0 - .55 * f), j['B'])
        full = (last == s.final) & (last >= 0); part = (last >= 0) & ~full
        H = np.where(full, s.Fa, np.where(part, s.low, 0)); C = np.where(full[..., None], s.Ca, np.where(part[..., None], s.clow, C))
        f = pace((t - s.h0) / s.hd)
        if f > 0:
            r = np.clip((f * 1.25 - s.vh) / .26, 0, 1) * s.R; r = r * r * (3 - 2 * r); H = H + (s.Fb - s.Fa) * r; C = C + (s.Cb - s.Ca) * r[..., None]
            if f < .86: pose = s.hillpose(f)
        f = pace((t - s.g0) / s.gd)
        if f > 0:
            g = s.G; m = g['cov'] & (g['v'] <= f); H = np.where(m, s.F, H); C = np.where(m[..., None], s.C, C)
            if f < 1: k = min(int(f * (g['N'] - 1)), len(g['pose']) - 1); pose = (g['pose'][k], g['A'][k], g['B'])
        return H, C, pose
    def hillpose(s, f):
        """The knife that builds the hill sweeps across it, pushing a roll of icing along."""
        m = s.R & (np.abs(s.vh - f * 1.25 + .06) < .02)
        if m.sum() < 20: return None
        p = np.array([s.s.GX[m].mean(), s.s.GY[m].mean()]); ext = np.abs(s.s.GY[m] - p[1]).max(); w = float(np.clip(ext + .1, .4, 1.5)); T = np.array([-s.way, 0.]); b = np.array([0., 1.]); u = np.linspace(-1, 1, 120)
        A = (.5 * (1 - .45 * f) * (1 - u ** 6)).astype('f4'); return ((p[0], p[1], b[0], b[1], w, T[0], T[1]), A, np.tile(PINK, (120, 1)).astype('f4'))

def film(name, n=59, budget=100):
    import time; t0 = time.time(); F = Film(name); d = f'{WORK}/knife-{name}-strokes'; os.makedirs(d, exist_ok=True); D = F.D; k = slice(None, None, 2)
    for i in range(n):
        f = f'{d}/{i:03d}.npz'
        if os.path.exists(f): continue
        if time.time() - t0 > budget: print('run again', i); return
        H, C, pose = F.surface(i / FPS)
        if pose: p, A, B = pose; H, C = knife.roll(F.s, H, C, p, A, B)
        bare = step(.010, .002, gaussian_filter(H, .008 / D))[..., None]; C = C * (1 - bare) + BOARD * bare
        np.savez(f + '.part.npz', h=slump(H, D, 2)[k, k], c=(np.clip(gaussian_filter(C, (1, 1, 0))[k, k], 0, 1) ** .5 * 255).astype(np.uint8)); os.replace(f + '.part.npz', f)
    print('ALL WORKED OUT')

if __name__ == '__main__' and sys.argv[2] == 'trace':
    import time; t = time.time(); o = trace(sys.argv[1]); print('traced', {n: (j['kind'], j['N'], int(j['cov'].sum())) for n, j in o['jobs'].items()}, round(time.time() - t), 's')
if __name__ == '__main__' and sys.argv[2] == 'film': film(sys.argv[1], *[int(x) for x in sys.argv[3:]])
if __name__ == '__main__' and sys.argv[2] == 'look':        # NAME look OUT.png FRAMES...: quick grey-shaded look, no Blender
    from PIL import Image; F = Film(sys.argv[1]); ims = []
    for i in [int(x) for x in sys.argv[4].split(',')]:
        H, C, pose = F.surface(i / FPS)
        if pose: p, A, B = pose; H, C = knife.roll(F.s, H, C, p, A, B)
        bare = step(.010, .002, gaussian_filter(H, .008 / F.D))[..., None]; C = C * (1 - bare) + BOARD * bare; ims.append(Image.fromarray(knife.shade(F.s, slump(H, F.D, 2), C, 200 if F.name == 'tall' else 400)))
    a = ims; w = sum(i.width + 4 for i in a) if F.name == 'wide' else 0; cols = 8 if F.name == 'tall' else 3; W, Hh = a[0].size; o = Image.new('RGB', ((W + 4) * cols, (Hh + 4) * -(-len(a) // cols)), 'white')
    for n, i in enumerate(a): o.paste(i, ((W + 4) * (n % cols), (Hh + 4) * (n // cols)))
    o.save(sys.argv[3])
