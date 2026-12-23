"""stages.py: her black and white cake being made, as a run of pictures the page moves through while it scrolls.
python stages.py [--n 96] [--size 640] [--samples 8] [--out folder] [--from 0] [--step 1] [--only 12]
t runs 0 bare sponge, 1 filled, 2 iced, 3 covered, 4 striped, 5 flowered"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit
from cakes_a import WHITE, BLACK, monogram, leaf
sat = lambda x: min(1, max(0, x)); ease = lambda x: sat(x) ** 2 * (3 - 2 * sat(x))
TIERS = ((1.02, 1.08, 6), (.83, 1.0, 6), (.63, .95, 6)); START = -1.9          # the palette knife starts here and goes round

def cut_round(o, reveal):                                             # keep only the part of a tier the knife has already gone over; the front edge is a soft ridge of cream
    V = verts(o); ph = (np.arctan2(V[:, 0], -V[:, 1]) - START) % TAU; rr = np.hypot(V[:, 0], V[:, 1]); k = np.clip(1 - np.abs(ph - reveal + .05) / .06, 0, 1) * .03 - np.clip((ph - reveal + .03) / .03, 0, 1) * .09; g = np.clip(rr / .3, 0, 1); V[:, 0] *= 1 + k * g / np.maximum(rr, .3); V[:, 1] *= 1 + k * g / np.maximum(rr, .3); set_verts(o, V)
    import bmesh
    b = bmesh.new(); b.from_mesh(o.data); b.verts.ensure_lookup_table(); bmesh.ops.delete(b, geom=[v for v, p in zip(list(b.verts), ph) if p > reveal], context='VERTS'); b.to_mesh(o.data); b.free()
def strokes(s, soft_=1):                                                       # long flat pulls of the knife with a ridge where one ends
    def f(th, v):
        u = th / TAU; a = np.zeros(np.broadcast(th, v).shape)
        for i, (y, w, x, l) in enumerate(S[s]): d = (u - x) % 1; q = np.exp(-((v - y - .05 * np.sin(d * 9 + i)) / w) ** 4) * (d < l) * np.clip(d / .012, 0, 1); a = a * (1 - q) + q * (.004 + .030 * ((i * .618) % 1) + .024 * np.exp(-((l - d) / .02) ** 2) + .007 * noise(v * 46 + i * 9, d * 7))
        return (a - .016) * soft_
    return f
_r = np.random.default_rng(4); S = [[(_r.random(), _r.uniform(.12, .22), _r.random(), _r.uniform(.12, .34)) for _ in range(46)] for _ in range(3)]
def drape(r, h, z, m, q, hole=0):                                     # a sheet laid on top that falls down the side; what has not landed yet flares out in folds
    n, k = 260, 90; s = np.linspace(hole, r + h - .02, k); U = np.linspace(0, TAU, n + 1); d = h * q; R_, Z_, W_ = [], [], []; x, y, a = r, h, 0
    for i, c in enumerate(s):
        bev = .07
        if c <= r - bev: R_.append(c); Z_.append(h); W_.append(0); x, y = c, h; continue
        ds = c - s[i - 1]; gone = c - r; target = PI / 2 if gone < d else PI / 2 - ease((gone - d) / .28) * (1.15 - .5 * q); a += (target - a) * min(1, ds / .035); x += math.cos(a) * ds; y -= math.sin(a) * ds
        if gone < d: x = min(x, r + .014)
        R_.append(x); Z_.append(y); W_.append(sat((gone - d) / .5))
    R_, Z_, W_ = map(np.array, (R_, Z_, W_)); u, _ = np.meshgrid(U, s); f = np.sin(u * 9 + z * 3) + .4 * np.sin(u * 14 + 1); rr = R_[:, None] + .13 * W_[:, None] * f; zz = z + np.maximum(.004, Z_[:, None] - .05 * W_[:, None] * f)
    X = np.stack([rr * np.sin(u), -rr * np.cos(u), zz], -1).reshape(-1, 3); c = n + 1; F = [(j * c + i, (j + 1) * c + i, (j + 1) * c + i + 1, j * c + i + 1) for j in range(k - 1) for i in range(n)]; o = mesh(X, F, m); weld(o); return solid(o, .03, 1)
def knife(th, r, z0, h, out=0):                                       # an offset palette knife, held upright against the side
    st, wd = mat('silver', '#d8dade'), mat('wood', '#7a4322'); L = h + .25; b = cutout([[(-.085, .08), (-.05, .015), (0, 0), (.05, .015), (.085, .08), (.075, L), (-.075, L)]], .012, st); b = apply(b); V = verts(b); X = np.stack([V[:, 0], -V[:, 2], V[:, 1]], -1); set_verts(b, X); a = tube([(0, 0, L - .02), (0, -.05, L + .16), (0, -.05, L + .3)], .035, st); w = tube([(0, -.05, L + .28 + .8 * i / 14) for i in range(15)], .075, wd, radii=[.7, .95, 1, .95, .88, .85, .86, .9, .96, 1.02, 1.05, 1.04, .98, .8, .3], res=8)
    g = group([b, a, w]); rr = r + .035 + out; g.rotation_mode = 'XYZ'; return put(g, (rr * math.sin(th), -rr * math.cos(th), z0), (0, 0, th + .5))

def cake(t):
    stand_china(1.35, .62, ribbonc=BLACK); w, b, z = fon(WHITE), fon(BLACK), 0; lift = 1 - ease(t); cream = mat('cream', '#f6e4b9'); jam, held = mat('gloss', '#9c1129'), False
    for ti, (r, h, n) in enumerate(TIERS):
        up = TIERS[ti + 1][0] - .06 if ti < 2 else 0; lh = (h - .05) / 3; y0 = z + ti * .20 * lift
        if t < 3:
            for i in range(3):
                y = y0 + i * (lh + .015 + .085 * lift); s = 7 * ti + i
                tier(r - .055, lh - .03, y, mat('cake', ('#e8b963', '#e3b05c', '#eabd6a')[i], bump=1.3), .035, disp=lambda th, v, s=s: .016 * noise(np.sin(th) * 9 + s, np.cos(th) * 9 + v * 4) + .008 * noise(np.sin(th) * 26 + s, np.cos(th) * 26 + v * 11), nu=260, nv=20)
                q = ease(t * 1.8 - .15 - ti * .12 - i * .1)
                if i < 2 and q > .02: R0 = (r - .045) * q; tier(R0, .05, y + lh - .035, cream if i else jam, .024, disp=lambda th, v, s=s: .014 * np.sin(th * 5 + s) + .010 * np.sin(th * 13 + s * 2), nu=200, nv=6)
        k = (t - 1) * 1.55 - ti * .24
        q = (t - 2) * 1.6 - ti * .28
        if k > .01 and q < 1:
            o = tier(r - .008 - .024 * ease(q * 5), h - .006 - .02 * ease(q * 5), z, cream, .06, disp=strokes(ti, 1 - .95 * ease(q * 5)), nu=420, nv=90)
            if k < 1: cut_round(o, max(.08, ease(k) * TAU)); held or knife(START + ease(k) * TAU, r, z + .02, h, .0); held = True
        if q > 0:
            if q < 1: drape(r + .004 + .022 * (1 - q), h + .012, z + .5 * (1 - ease(q * 3.2)), w, ease((q - .22) / .78), up)
            else: tier(r, h, z, w, .07)
        for i in range(0, n, 2):
            e = ease((t - 3) * 1.7 - ti * .2 - i * .05); s = h / n; z0, z1 = z + i * s + (.012 if i == 0 else 0), z + (i + 1) * s
            if e > .999: band(r - .004, z0, z1, b, .02)
            elif e > .01: c = .008; ring(r - .004, [(-.02, z0), (.02 - c, z0), (.02, z0 + c), (.02, z1 - c), (.02 - c, z1), (-.02, z1)], b, a0=PI - e * TAU, a1=PI)
        z += h
    j = [0]
    def grow(g, r, th, zz, tilt, spin, lift=.05):                    # petals open one after another
        q = sat((t - 4) * 1.5 - j[0] * .045); j[0] += 1
        if q <= .01:
            for c in list(g.children): bpy.data.objects.remove(c)
            return bpy.data.objects.remove(g)
        C = list(g.children) or [g]
        for i, c in enumerate(C): e = ease(q * 2 - i / len(C)); c.scale = tuple(v * max(.001, e) for v in c.scale)
        place(g, r, th, zz, tilt, spin, lift)
    or_, ye, bl, gn = fon('#e2622a'), fon('#f6b91e'), fon('#23379a'), fon('#6f8f3a'); fl = lambda c, rr: flower(c, rr, ((7, 1, .3), (6, .8, .65), (5, .55, 1.05)), stamens(rr * 1.1, fon('#f7e08a') if c is not ye else fon('#e08a1c'), 18, .07), .2, .4, .5)
    if t > 4:
        grow(fl(bl, .36), 1.02, .78, .82, 1.15, .4, .06); grow(fl(ye, .31), .84, .62, 1.42, 1.15, 1, .06); grow(fl(bl, .36), .85, -.95, 2.22, 1.15, 0, .06); grow(fl(ye, .36), .66, -.42, 2.62, 1.15, .3, .06)
        for i in range(9): grow(leaf(or_, .56, .17, i), .60, -.92, 2.93, .5 + .1 * (i % 3), i / 9 * TAU)
        for th, z_, r in ((-.55, 2.0, .85), (.95, 1.18, .9), (.45, .62, 1.03), (-1.2, 2.55, .68)): [grow(leaf(gn, .3, .1, i), r, th, z_, 1.1, i * 2.1, .03) for i in range(3)]
        q = ease((t - 4.65) * 3.2)
        if q > .01: g = monogram('S', .95, z); g.location.z += (1 - q) * .7

if __name__ == '__main__':
    a = sys.argv[1:]; o = {'n': 96, 'size': 640, 'samples': 8, 'out': '.', 'from': 0, 'step': 1, 'only': ''}
    while a: k = a.pop(0)[2:]; o[k] = type(o[k])(a.pop(0))
    kit.reset(26); cake(5); kit.studio(size=64, samples=1, el=13, pad=1.2); (x, y, z), d = kit.studio.fit; N = o['n']
    for i in ([int(v) for v in o['only'].split(',')] if o['only'] else range(o['from'], N, o['step'])):
        p = f"{o['out']}/{i:02d}"
        if os.path.exists(p + '.webp') and not o['only']: continue
        t = 5 * i / (N - 1); kit.reset(26); cake(t); kit.studio(size=o['size'], samples=o['samples'], el=13, az=-150 * (1 - t / 5), fit=((0, 0, z), d * 1.05))(p); print('OK', i, flush=True)
