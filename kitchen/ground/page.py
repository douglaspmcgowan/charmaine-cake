"""page.py: the icing that runs behind every page but home. 7.8 x 16.88 units, and it joins itself on all four sides.

  run.sh page.py KIND surface        work out the icing (kept in EXP_WORK)
  run.sh page.py KIND look OUT.png   a quick look without the renderer, two by two
  run.sh page.py KIND draw           draw it in pieces; run again until it says ALL DRAWN
  run.sh page.py KIND pack           take the light and the marks apart and write web/assets/ground/KIND-page.bin

Same icing, colours and lamps as kitchen/scene/scene.py. The lamps there are near, so one side of the picture is brighter; here they are moved off to infinity, as bright as they are in the middle of the home page.
"""
import sys, os, math, time; ROOT = os.environ['CAKE_ROOT']; sys.path[:0] = [ROOT + '/kitchen/scene', ROOT + '/experiments', ROOT + '/kitchen/ground']
import numpy as np, scene
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
TW, TH = 7.8, 16.88; NX, NY = 1200, 2597; D = scene.D; PX, PY = 1560, 3376
scene.X = -TW / 2 + np.arange(NX) * TW / NX; scene.Y = -TH / 2 + np.arange(NY) * TH / NY; scene.GX, scene.GY = np.meshgrid(scene.X, scene.Y)      # soft() wraps round, so on this grid it repeats
X, Y, GX, GY, soft, step, lin = scene.X, scene.Y, scene.GX, scene.GY, scene.soft, scene.step, scene.lin
WORK = os.environ['EXP_WORK']; WG = lambda a, s: gaussian_filter(a, (s, s, 0) if a.ndim == 3 else s, mode='wrap')
wrapx = lambda d: (d + TW / 2) % TW - TW / 2
wrapy = lambda d: (d + TH / 2) % TH - TH / 2
def scatter(q, n, jitter=.8):
    """n places spread evenly over the tile, in a mixed order, so nothing bunches up."""
    c = max(1, round(math.sqrt(n * TW / TH))); r = max(1, round(n / c)); P = [((i + .5 + (j % 2) * .5 + q.uniform(-.5, .5) * jitter) / c * TW - TW / 2, (j + .5 + q.uniform(-.5, .5) * jitter) / r * TH - TH / 2) for i in range(c) for j in range(r)]; q.shuffle(P); return P


def fondant():
    """The recipe of scene.fondant: thick and thin from the pin, flats left by the smoother with a faint edge where each pass stopped, long shallow waves from palms, a few fingertips, pinholes."""
    q = np.random.default_rng(77); base = .028 * soft(.75, 1) + .013 * soft(.30, 2) + .0030 * soft((.05, .16), 3)
    for i, (cx, cy) in enumerate(scatter(q, 14)):
        t, L, w = q.uniform(-.42, .48), q.uniform(1.7, 2.7), q.uniform(.60, .95); dx, dy = wrapx(GX - cx), wrapy(GY - cy)
        u, v = dx * np.cos(t) + dy * np.sin(t), -dx * np.sin(t) + dy * np.cos(t); v = v + .07 * u * u * q.choice([-1, 1]) + .03 * soft(.5, 80 + i); e = np.maximum(np.abs(u) / L, np.abs(v) / w)
        base += -.015 * step(1.04, .86, e) + .010 * np.exp(-((e - 1.05) / .07) ** 2) * step(.0, .9, soft(.6, 90 + i) + .35)
    for cx, cy in scatter(q, 46): r, a, k = q.uniform(.10, .17), q.uniform(.007, .014), q.uniform(.8, 1.3); base -= a * np.exp(-((wrapx(GX - cx) / r) ** 2 + (wrapy(GY - cy) / (r * k)) ** 2))
    base += .013 * np.sin(2 * np.pi * (3 * GY / TH * 2 + GX / TW) + 1.5 * soft(1.4, 41)) * (.6 + .4 * soft(1.3, 42)) + .008 * np.sin(2 * np.pi * (3 * GX / TW - 2 * GY / TH) + 1.6 * soft(1.2, 43))
    h = WG(base, .030 / D); pits = np.zeros(h.shape)
    for _ in range(430): pits[q.integers(NY), q.integers(NX)] += q.uniform(.3, 1.)
    r = .011 / D; h = h - .010 * np.minimum(WG(pits, r) * 2 * np.pi * r * r, 1.2); return h, lin(scene.GROUND) * (1 + .020 * soft(.8, 10)[..., None])


def frosting():
    """scene.frosting's knife, on a board without edges: long easy strokes, most of them one way, laid over each other until nothing of the board shows."""
    q = np.random.default_rng(23); h = .05 * soft(.5, 1); col = np.ones(GX.shape + (3,)) * lin(scene.GROUND)
    def stroke(P, w, lift, load, c, drag=.35, tilt=0., seed=0, rim=.045, flat=1., fines=1.):
        P = np.array(P, float); t = np.linspace(0, 1, 260)[:, None]; C = (1 - t) ** 2 * P[0] + 2 * t * (1 - t) * P[1] + t ** 2 * P[2]; T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; Ln = s[-1]; m = w * 1.5
        sx, sy = TW / NX, TH / NY; ix = np.arange(math.floor((C[:, 0].min() - m - X[0]) / sx), math.ceil((C[:, 0].max() + m - X[0]) / sx)); iy = np.arange(math.floor((C[:, 1].min() - m - Y[0]) / sy), math.ceil((C[:, 1].max() + m - Y[0]) / sy)); S = np.ix_(iy % NY, ix % NX); assert len(ix) <= NX
        gx, gy = np.meshgrid(X[0] + ix * sx, Y[0] + iy * sy); _, i = cKDTree(C).query(np.c_[gx.ravel(), gy.ravel()]); i = i.reshape(gx.shape); dx, dy = gx - C[i, 0], gy - C[i, 1]; u = -dx * T[i, 1] + dy * T[i, 0]; along = s[i] + dx * T[i, 0] + dy * T[i, 1]
        r = np.random.default_rng(seed); line = lambda n, sm: (lambda a: a / a.std())(gaussian_filter(r.standard_normal(n), sm, mode='nearest')); uu = u / w; A = np.linspace(-m, Ln + m, 300); B = np.linspace(-1.3, 1.3, 220)
        uu = uu / (1 + .07 * np.interp(along, A, line(300, 14))); fine = np.interp(uu, B, line(220, 2.6)); broad = np.interp(uu, B, line(220, 12)); shift = np.interp(along, A, line(300, 26))
        old = h[S]; lay = old[(np.abs(uu) < .8) & (along > 0) & (along < Ln)]; z0 = np.percentile(lay, 62); v = np.clip(along / Ln, 0, 1)
        z = z0 + lift * (1 - .30 * v) + .0028 * fines * fine * (.6 + .4 * shift) + .016 * broad + tilt * uu * w + .010 * shift - .030 * (1 - uu ** 2) * flat
        z += rim * np.exp(-((np.abs(uu) - .93) / .10) ** 2) * (1 + .45 * np.interp(along, A, line(300, 5)))
        end = Ln - .05 - .07 * w * 3 * np.abs(broad) * .5 - .010 * fine; z += rim * .8 * np.exp(-((along - end + .07) / .06) ** 2); start = .012 * fine
        inside = step(1.06, .97, np.abs(uu)) * step(start - .05, start + .06, along) * step(end + .05, end - .02, along); left = load * (1 - drag * v ** 1.5) + .004 * fine; hold = step(-.012, .012, left - (z - old)); a = inside * np.where(z < old, 1, hold)
        h[S] = old + (z - old) * a; cc = lin(c) * (1 + .05 * broad + .03 * fine)[..., None]; pick = .16 * step(.1, 1, v) * step(-.3, 1.4, broad); cc = cc * (1 - pick[..., None]) + col[S] * pick[..., None]; col[S] = col[S] + (cc - col[S]) * a[..., None]
    tones = ['#efa1b0', '#ed9bac', '#f1a7b4', '#ec99aa', '#f0a4b2']; k = 0                # close together: words lie on this
    lean = .30 * soft(2.2, 61)                                                     # the hand turns as it works across the board, so no one direction shows when the tile repeats
    for n, turn, wide in ((40, 1.6, (.60, .80)), (70, 1.35, (.62, .98))):
        for cx, cy in scatter(q, n):
            c = np.array([cx, cy]); a = (0 if q.uniform() < .5 else math.pi) + lean[int((cy + TH / 2) / TH * NY) % NY, int((cx + TW / 2) / TW * NX) % NX] + q.uniform(-turn, turn); L = q.uniform(3.7, 5.0); d = np.array([math.cos(a), math.sin(a)]); b = np.array([-d[1], d[0]]) * q.uniform(-.6, .6); k += 1
            stroke([c - d * L / 2, c + b, c + d * L / 2], q.uniform(*wide), q.uniform(.006, .016), q.uniform(.12, .22), tones[q.integers(5)], seed=k, tilt=q.uniform(-.02, .02), fines=1.2, rim=q.uniform(.008, .018), flat=q.uniform(.2, .6))
    h, col = shut(h, col); h -= .8 * WG(h, .7 / D); return .72 * WG(h, .012 / D), np.clip(col, 0, 1)


def shut(h, col, wide=.22, most=.045):
    """Icing closes over a small gap left between strokes. Long creases stay: only gaps smaller than `most` are filled."""
    from scipy.ndimage import grey_closing, label
    n = int(wide / D / 2) | 1; k = np.hypot(*np.mgrid[-(n // 2):n // 2 + 1, -(n // 2):n // 2 + 1]) <= n / 2; p = 60; g = np.pad(WG(h, 1.2), p, mode='wrap'); d = grey_closing(g[::2, ::2], footprint=k); d = np.repeat(np.repeat(d, 2, 0), 2, 1)[:g.shape[0], :g.shape[1]] - g
    L, m = label(d > .016); size = np.bincount(L.ravel()) * D * D; size[0] = 9; on = (size < most)[L]; on = on[p:-p, p:-p]; d = d[p:-p, p:-p]; a = step(.15, .75, WG(on.astype(np.float32), 5)); print('gaps closed', m, round(float(on.mean()), 5))
    ok = 1 - on.astype(np.float32); near = np.stack([WG(col[..., c] * ok, 9) for c in range(3)], -1) / (WG(ok, 9)[..., None] + 1e-6); return h + np.clip(d, 0, None) * a * .95, col + (near - col) * a[..., None]


def surface(kind):
    f = f'{WORK}/page-{kind}.npz'
    if not os.path.exists(f): h, col = globals()[kind](); np.savez(f + '.part.npz', h=h.astype(np.float32), col=col.astype(np.float32)); os.replace(f + '.part.npz', f)
    z = np.load(f); return z['h'], z['col']
def far_lamps():
    """scene.lights with its three lamps far away: the same direction, softness and strength everywhere. The camera looks straight down everywhere too."""
    import bpy, kit
    sc = scene.lights(PX, 12)
    for o in [o for o in bpy.data.objects if o.type == 'LIGHT']:
        loc = o.location.copy(); r = loc.length; s = bpy.data.lights.new('sun', 'SUN'); s.color = o.data.color; s.angle = 2 * math.atan(1.128 * o.data.size / 2 / r); s.energy = {1500: 3.2314, 420: .9347, 260: .4845}[round(o.data.energy)]; q = kit.link(bpy.data.objects.new('sun', s)); q.rotation_euler = loc.to_track_quat('Z', 'Y').to_euler(); bpy.data.objects.remove(o)
    return sc
CX, CY, OVER = 3, 5, 20                                                             # pieces across and down; how far each runs on past its edge, in pixels
def piece(h, col, kind, x0, y0, x1, y1, out, samples=12):
    """Draw pixels x0..x1, y0..y1 of the endless picture (y down). It may run past the tile."""
    import bpy, kit; from common import mesh
    kit.reset(37); u = TW / PX; m = .9; lo, hi = x0 * u - TW / 2 - m, x1 * u - TW / 2 + m; top, bot = TH / 2 - y0 * u + m, TH / 2 - y1 * u - m
    ix = np.arange(math.floor((lo - X[0]) / TW * NX), math.ceil((hi - X[0]) / TW * NX)); iy = np.arange(math.floor((bot - Y[0]) / TH * NY), math.ceil((top - Y[0]) / TH * NY)); S = np.ix_(iy % NY, ix % NX); gx, gy = np.meshgrid(X[0] + ix * TW / NX, Y[0] + iy * TH / NY)
    mesh(np.dstack([gx, gy, h[S]]), col[S], scene.icing(kind)); sc = far_lamps(); c = sc.camera.data; c.type = 'ORTHO'; w, hh = x1 - x0, y1 - y0; c.sensor_fit = 'HORIZONTAL'; c.ortho_scale = w * u; sc.camera.location = ((x0 + x1) / 2 * u - TW / 2, TH / 2 - (y0 + y1) / 2 * u, 24)
    sc.render.resolution_x, sc.render.resolution_y = w, hh; sc.render.use_border = False; sc.cycles.samples = samples; sc.render.filepath = out + '.part.png'; bpy.ops.render.render(write_still=True); os.replace(out + '.part.png', out)
def draw(kind):
    t = time.time(); h = None; dx, dy = PX // CX, math.ceil(PY / CY); longest = 0; jobs = [(i, j) for j in range(CY) for i in range(CX)]
    for i, j in jobs:
        f = f'{WORK}/page-{kind}-{i}{j}.png'
        if os.path.exists(f) or os.path.exists(f + '.busy') and time.time() - os.path.getmtime(f + '.busy') < 130: continue
        if time.time() - t + longest * 1.15 > 108: print('run again', round(longest)); return
        open(f + '.busy', 'w').close(); t1 = time.time()
        if h is None: h, col = surface(kind)
        piece(h, col, kind, i * dx - OVER, j * dy - OVER, (i + 1) * dx + OVER, min(PY, (j + 1) * dy) + OVER, f); os.remove(f + '.busy'); longest = max(longest, time.time() - t1)
    print('ALL DRAWN' if all(os.path.exists(f'{WORK}/page-{kind}-{i}{j}.png') for i, j in jobs) else 'others at work')
def join(kind):
    """The pieces, each faded into the next over the strip they share, the outer ones into the far side."""
    from PIL import Image
    dx, dy = PX // CX, math.ceil(PY / CY); s = np.zeros((PY, PX, 3), np.float32); w = np.zeros((PY, PX, 1), np.float32); ramp = lambda n: np.clip((np.minimum(np.arange(n), np.arange(n)[::-1]) + .5) / (2 * OVER), 0, 1)
    for j in range(CY):
        for i in range(CX):
            a = np.asarray(Image.open(f'{WORK}/page-{kind}-{i}{j}.png').convert('RGB'), np.float32) / 255; k = (ramp(a.shape[0])[:, None] * ramp(a.shape[1])[None])[..., None]; S = np.ix_((np.arange(a.shape[0]) + j * dy - OVER) % PY, (np.arange(a.shape[1]) + i * dx - OVER) % PX); s[S] += a * k; w[S] += k
    return s / w


def pack(kind):
    from PIL import Image; import bins
    a = bins.heal(join(kind)); G = lambda v, s: gaussian_filter(v, (s, s, 0), mode='wrap'); mean = a.astype(np.float64).mean((0, 1)).astype(np.float32); broad = G(a, 170); a = a * (mean / broad) ** .85               # no part of the tile lighter than another
    low = G(a, 22); small = low.reshape(PY // 4, 4, PX // 4, 4, 3).mean((1, 3)); small = np.round(np.clip(small, 0, 1) * 255) / 255; up = bins.grow(small, 4); detail = np.clip(a / up - 1 + .5, 0, 1)
    h = surface(kind)[0]; hs = np.asarray(Image.fromarray(np.pad(h, 60, mode='wrap')[::-1]).resize((round((NX + 120) * PX / 4 / NX), round((NY + 120) * PY / 4 / NY)), Image.BICUBIC)); m = (hs.shape[0] - PY // 4) // 2, (hs.shape[1] - PX // 4) // 2; hs = hs[m[0]:m[0] + PY // 4, m[1]:m[1] + PX // 4]
    hs = gaussian_filter(hs, 3.5, mode='wrap') * 50; g = lambda ax: (np.roll(hs, -1, ax) - np.roll(hs, 1, ax)) / 2; slope = np.dstack([np.clip(g(1) / 4 + .5, 0, 1), np.clip(g(0) / 4 + .5, 0, 1), hs * 0])
    n = bins.write(f'{ROOT}/web/assets/ground/{kind}-page.bin', dict(low=bins.webp(small, lossless=True), detail=bins.webp(detail, int(os.environ.get('Q', 86))), slope=bins.webp(slope, lossless=True)), size=[TW, TH])
    f = bins.read(f'{ROOT}/web/assets/ground/{kind}-page.bin')[1]; c = np.clip(bins.grow(f['low'], 4) * (f['detail'] + .5), 0, 1); im = Image.fromarray((c * 255 + .5).astype(np.uint8)); im.save(f'{WORK}/page-{kind}.png'); im = im.resize((PX // 2, PY // 2), Image.LANCZOS); o = Image.new('RGB', (PX, PY)); [o.paste(im, (x, y)) for x in (0, PX // 2) for y in (0, PY // 2)]; o.save(f'{WORK}/page-{kind}-2x2.png'); print(kind, n, 'clipped', float((detail > .995).mean()), 'differs', float(np.abs(c - a).mean()))
if __name__ == '__main__':
    kind, what = sys.argv[1:3]
    if what == 'surface': t = time.time(); h, _ = surface(kind); print('surface', h.shape, h.min(), h.max(), h.std(), round(time.time() - t))
    if what == 'look':
        from PIL import Image; h, col = (np.tile(a, (2, 2) + (1,) * (a.ndim - 2))[::4, ::4] for a in surface(kind)); gy, gx = np.gradient(h, D * 4); N = np.dstack([-gx, -gy, np.ones_like(h)]); N /= np.linalg.norm(N, axis=2)[..., None]; l = np.array([-.5, .67, .55]); l /= np.linalg.norm(l); d = np.clip(N @ l, 0, 1); hv = l + (0, 0, 1); hv /= np.linalg.norm(hv); Image.fromarray((np.clip(col * (.45 + .85 * d[..., None]) + .1 * (np.clip(N @ hv, 0, 1) ** 40)[..., None], 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)[::-1]).save(sys.argv[3])
    if what == 'draw': draw(kind)
    if what == 'pack': pack(kind)
