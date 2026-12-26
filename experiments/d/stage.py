"""stage.py: the crown cake taken apart. The real cake is built once and every vertex, curve and ball keeps its own identity; a moment of the making is each of them moved, so when nothing is moved it is exactly the finished cake."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from common import *
import math
from scipy.ndimage import gaussian_filter
PI = math.pi
s01 = lambda x: np.clip(x, 0, 1)
ease = lambda x: (lambda t: t * t * (3 - 2 * t))(s01(x))
def after(t, a, d): return s01((t - a) / d)
def bump(t, a, up, down): return ease((t - a) / up) * (1 - ease((t - a - up) / down))          # pressed in, then smoothed away
def ring_down(t, a, f=3.2, k=7.): u = np.maximum(t - a, 0); return np.exp(-k * u) * np.sin(2 * PI * f * u) * (t > a)   # what it lands on gives, and comes back
N, MID, HT, WD, DP, PP, EE, Q = 0, .24, 1.5, 2.8, 2.4, 4.6, .40, .06


class Part:
    def __init__(s, o, n):
        s.o, s.n, s.type = o, n, o.type; s.m = o.matrix_basis.copy(); s.mat = o.material_slots[0].material.name.split('.')[0] if o.material_slots else ''
        s.ball = o.name.startswith('ball')
        if s.type == 'MESH' and not s.ball: s.V = kit.verts(o)
        if s.type == 'CURVE' and o.data.dimensions == '3D': p = o.data.splines[0].points; a = np.empty(len(p) * 4, np.float32); p.foreach_get('co', a); s.P = a.reshape(-1, 4).astype(float)
        s.at = np.array(s.m.translation); s.dirty = False
    def verts(s, V): kit.set_verts(s.o, V)
    def points(s, P): s.o.data.splines[0].points.foreach_set('co', np.c_[P, np.ones(len(P))].astype(np.float32).ravel()); s.o.data.update_tag()
    def move(s, d=(0, 0, 0), rot=None, size=None):
        from mathutils import Matrix, Vector
        m = s.m.copy()
        if rot is not None: m = Matrix.Translation(s.m.translation) @ rot.to_4x4() @ Matrix.Translation(-s.m.translation) @ m
        if size is not None: m = m @ Matrix.Diagonal((*size, 1))
        m.translation = Vector(np.array(m.translation) + np.asarray(d, float)); s.o.matrix_basis = m
    def show(s, on): s.o.hide_render = not on


class Stage:
    """The page and the cake, once. Names of the parts follow the order in which cakes_a.pillow_crown makes them."""
    def __init__(s, k=2):
        kit.reset(37); s.k = k; h1, col, _ = bare('frosting'); h0, _, _ = bare('frosting', 'gallery'); s.h0, s.h1 = h0[::k, ::k], h1[::k, ::k]; s.gx, s.gy = GX[::k, ::k], GY[::k, ::k]; s.page = sheet(h1, col, 'frosting', k); was = kit.link; n = [0]
        def link(o, *a, **q): o['n'] = n[0]; n[0] += 1; return was(o, *a, **q)
        kit.link = link; scene.kit.link = link; scene.put('home'); kit.link = was; bpy.context.view_layer.update()
        L = sorted([o for o in bpy.context.scene.objects if 'n' in o], key=lambda o: o['n']); s.hang = next(o for o in L if o.name.startswith('hang')); s.g = next(o for o in L if o.name == 'g'); P = [Part(o, o['n']) for o in L if o.type in ('MESH', 'CURVE')]; s.all = P
        i = iter(P); nx = lambda: next(i); s.top, s.bot = nx(), nx(); s.dots = []; p = nx()
        while p.ball: s.dots.append(p); p = nx()
        s.rope = [p, nx()]; s.corner = [(nx(), nx()) for _ in range(4)]; s.loose = [nx() for _ in range(4)]; s.ring, s.navy = nx(), nx(); s.arms = []
        p = nx()
        for q in range(4):
            a = dict(tubes=[p, nx(), nx()], pearls=[]); p = nx()
            while p.ball: a['pearls'].append(p); p = nx()
            a['fleur'] = p; a['ruby'] = nx(); a['side'] = [(nx(), [nx() for _ in range(4)]) for _ in (0, 1)]; s.arms.append(a); p = nx()
        s.cap, s.crest = p, nx(); assert next(i, None) is None
        s.crown = [s.ring, s.navy, s.cap, s.crest] + [x for a in s.arms for x in a['tubes'] + a['pearls'] + [a['fleur'], a['ruby']] + [y for t, b in a['side'] for y in [t] + b]]; s.gm = s.g.matrix_basis.copy()
        # the pillow's own numbers: which spot of it each vertex is
        U = lambda nu, nv: np.meshgrid(np.linspace(-1, 1, nu + 1), np.linspace(-1, 1, nv + 1)); s.uv = U(150, 130); s.uvb = U(80, 70); s.scale = s.hang.matrix_world.to_scale()[0]
    def icing(s, h): V = np.dstack([s.gx, s.gy, h]).reshape(-1, 3).astype(np.float32); s.page.data.vertices.foreach_set('co', V.ravel()); s.page.data.update()


def pillow(x, y, sgn, sag=0.):
    X = x * WD / 2 * (1 - .10 * (1 - y * y) + .03 * np.abs(y)); Y = y * DP / 2 * (1 - .10 * (1 - x * x) + .03 * np.abs(x)); k = np.clip((1 - np.abs(x) ** PP) * (1 - np.abs(y) ** PP), 0, 1) ** EE; Z = HT * MID + sgn * k * HT * (.94 - MID); return X, Y, np.maximum(Z, 0), k
def seams(x, y, k, press):
    """The quilting: every seam is its own line, pressed along its length. press(direction, number, how far along 0..1) -> depth"""
    fa, fb = x * 2.5 + y * 2.0, x * 2.5 - y * 2.0; out = np.zeros(x.shape); G = []; D = []
    for w, (f, v) in enumerate(((fa, x * 2. - y * 2.5), (fb, x * 2. + y * 2.5))): i = np.rint(f); p = press(w, i, s01(v / 9 + .5)); G.append(np.exp(-((f - i) / .06) ** 2) * p); D.append(p); D.append(press(w, np.floor(f) + (f < i), s01(v / 9 + .5)))
    puff = np.sin((fa % 1) * PI) * np.sin((fb % 1) * PI) * np.minimum(D[0], D[2]); return -Q * np.maximum(*G) * k + .03 * np.clip(puff, 0, 1) * k
def disc(x, y): a, b = x * np.sqrt(1 - y * y / 2), y * np.sqrt(1 - x * x / 2); return np.arctan2(b, a), np.minimum(np.hypot(a, b), 1)
def volume(Xt, Bt):
    def v(P): X, Y, Z = P; J = np.gradient(X, axis=1) * np.gradient(Y, axis=0) - np.gradient(X, axis=0) * np.gradient(Y, axis=1); return (Z * J).sum()
    return v(Xt) - v(Bt)
