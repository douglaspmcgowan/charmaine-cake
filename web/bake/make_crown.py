"""make_crown.py: the crown cake (036) made three ways. python make.py 036 timelapse|covered|moulded [--home]

moulded    the approved one: a ball pressed into the pillow, then dressed (experiments/d/d1.py)
timelapse  stop motion: a different handled shape in every picture, seams scored before they are pressed, cord half round, white fondant before the gold is brushed on
covered    a buttercream block, a sheet of blue fallen over it by its own weight, smoothed down and tucked, then dressed
"""
from make_film import *
import inspect
import stage, d1, scene
from stage import pillow, seams, volume, disc, HT, MID, Q
from make_recipe import painted, noise3
from common import bare, sheet
PI, TAU = math.pi, math.tau


class Crown(stage.Stage):
    def __init__(s, home):
        kit.reset(37); s.k = 2; s.home = home
        if home: h, col, _ = bare('frosting'); s.page = sheet(gaussian_filter(h, .10 / scene.D), col, 'frosting', 4)     # only the hill: no knife ridges, so the film sits on either kind of icing
        was = kit.link; n = [0]
        def link(o, *a, **q): o['n'] = n[0]; n[0] += 1; return was(o, *a, **q)
        kit.link = link; scene.kit.link = link; scene.put('home') if home else render.ALL['036'][0](); kit.link = was; scene.kit.link = was; bpy.context.view_layer.update()
        L = sorted([o for o in bpy.context.scene.objects if 'n' in o], key=lambda o: o['n']); s.g = next(o for o in L if o.name == 'g'); P = [stage.Part(o, o['n']) for o in L if o.type in ('MESH', 'CURVE')]; s.all = P; s.board = None
        if home: s.hang = next(o for o in L if o.name.startswith('hang'))
        else:
            s.hang = was(bpy.data.objects.new('hang', None)); s.board = P[0]; P = P[1:]
            for o in L:
                if o.parent is None: o.parent = s.hang
        i = iter(P); nx = lambda: next(i); s.top, s.bot = nx(), nx(); s.dots = []; p = nx()
        while p.ball: s.dots.append(p); p = nx()
        s.rope = [p, nx()]; s.corner = [(nx(), nx()) for _ in range(4)]; s.loose = [nx() for _ in range(4)]; s.ring, s.navy = nx(), nx(); s.arms = []; p = nx()
        for q in range(4):
            a = dict(tubes=[p, nx(), nx()], pearls=[]); p = nx()
            while p.ball: a['pearls'].append(p); p = nx()
            a['fleur'] = p; a['ruby'] = nx(); a['side'] = [(nx(), [nx() for _ in range(4)]) for _ in (0, 1)]; s.arms.append(a); p = nx()
        s.cap, s.crest = p, nx(); assert next(i, None) is None
        s.gm = s.g.matrix_basis.copy(); s.hm = s.hang.matrix_basis.copy(); U = lambda nu, nv: np.meshgrid(np.linspace(-1, 1, nu + 1), np.linspace(-1, 1, nv + 1)); s.uv, s.uvb = U(150, 130), U(80, 70); bpy.context.view_layer.update()
        T, B = pillow(*s.uv, 1), pillow(*s.uvb, -1); s.vol = d1.V0 = volume(T[:3], B[:3])
    def wobble(s, i, live):
        r = np.random.default_rng(400 + i); s.hang.matrix_basis = Matrix.Translation(r.normal(0, .006, 3) * (1, 1, 0) * live) @ s.hm @ Matrix.Rotation(float(r.normal(0, .007)) * live, 4, 'Z')
    def rest(s):
        """Everything where it ends up."""
        for p in s.all: p.show(True); p.o.matrix_basis = p.m
        for p in (s.top, s.bot, s.navy): p.verts(p.V)
        for a in s.arms: a['fleur'].verts(a['fleur'].V)
        for p in s.rope: p.points(p.P[:, :3]); p.o.data.splines[0].use_cyclic_u = True
        for a in s.arms: [t.points(t.P[:, :3]) for t in a['tubes'] + [x for x, _ in a['side']]]
        s.g.matrix_basis = s.gm.copy(); s.hang.matrix_basis = s.hm.copy()
    def crown_on(s, on): [p.show(on) for p in s.whole()]
    def whole(s): return [s.ring, s.navy, s.cap, s.crest] + [x for a in s.arms for x in a['tubes'] + a['pearls'] + [a['fleur'], a['ruby']] + [y for t, b in a['side'] for y in [t] + b]]
    def cord(s, u, tail=.75, seed=0, shift=0.):
        """The cord as far as it has been laid (u of the way round), its cut end curling away on the table."""
        c0 = (s.rope[0].P[:, :3] + s.rope[1].P[:, :3]) / 2; n = len(c0)
        for r in s.rope: r.show(u > 0); r.o.data.splines[0].use_cyclic_u = u >= 1
        if u >= 1 or u <= 0: [r.points(r.P[:, :3]) for r in s.rope]; return
        c = int(u * (n - 1)); P, T, A, B = kit.frames(c0, True); ds = np.linalg.norm(np.roll(c0, -1, 0) - c0, axis=1).mean(); new = c0.copy(); A2, B2 = A.copy(), B.copy(); m = n - 1 - c; t0 = T[c]; out = np.array([t0[1], -t0[0], 0]); out /= np.linalg.norm(out); out *= np.sign(out @ c0[c]); v = t0.copy(); p = c0[c].copy(); a_ = A[c].copy(); q = np.random.default_rng(seed); bend = q.uniform(.7, 1.3); k = int(tail / ds)
        for j in range(m):
            if j < k: d = j * ds; ang = bend * min(1, d / .5) * 1.1 + .5 * math.sin(d * 4 + seed) * min(1, d / .4); v = t0 * math.cos(ang) + out * math.sin(ang) + np.array([0, 0, -1.3 * min(1, d / .12) * (p[2] > .085)]); v /= np.linalg.norm(v); p = p + v * ds; p[2] = max(p[2], .075)
            a_ = a_ - v * (a_ @ v); a_ /= np.linalg.norm(a_); new[c + 1 + j] = p; A2[c + 1 + j] = a_; B2[c + 1 + j] = np.cross(a_, v)
        for r in s.rope: o = r.P[:, :3] - c0; al, be = (o * A).sum(1), (o * B).sum(1); W = new + A2 * al[:, None] + B2 * be[:, None]; w = np.exp(-((np.arange(n) - c) / 14.) ** 2)[:, None] * .02; r.points(W + w * (0, 0, 1))
    def paint(s, parts, v):
        for p in parts: p.o['paint'] = float(np.clip(v, 0, 1)); p.o.update_tag()
    def golds(s): return dict(cord=s.rope + [x for c in s.corner for x in c], ring=[s.ring] + [a['fleur'] for a in s.arms], straps=[t for a in s.arms for t in a['tubes']], crest=[s.cap, s.crest], bits=s.loose + s.dots)


def dough(S, w, cor, t=1.2, dents=(), stretch=(1, 1), bumps=.03, seed=0, seam=None, keep=1.):
    """The blue lump on its way to being a pillow. w: how square; cor: how far each corner has been pinched out; t: d1's clock for the ball slumping; dents: x, y, width, depth."""
    out = []
    for (x, y), sg in ((S.uv, 1), (S.uvb, -1)):
        L = d1.lump(x, y, sg, t); X, Y, Z, k = pillow(x, y, sg); lw = np.full(x.shape, float(w))
        for c, (sx, sy) in zip(cor, ((1, -1), (-1, -1), (1, 1), (-1, 1))): m = d1.s01(x * sx) ** 1.7 * d1.s01(y * sy) ** 1.7; lw = lw * (1 - m) + m * (w * .5 + (1 - w * .5) * c)
        out.append([L[0] * stretch[0] * (1 - lw) + X * lw, L[1] * stretch[1] * (1 - lw) + Y * lw, L[2] * (1 - lw) + Z * lw, k, lw])
    x, y = S.uv
    if keep: dome = d1.s01(1 - np.abs(x) ** 3) * d1.s01(1 - np.abs(y) ** 3); C = lambda c: volume((out[0][0], out[0][1], out[0][2] + c * dome), out[1][:3]); v0, v1 = C(0), C(.1); out[0][2] += float(np.clip((S.vol - v0) / (v1 - v0) * .1, -.45, .45)) * dome * keep
    X, Y, Z, k, lw = out[0]; in_ = d1.s01((1 - np.maximum(np.abs(x), np.abs(y))) / .15)
    for px, py, r, d in dents: e = np.hypot((x - px) * 1.2, y - py) / r; Z = Z - d * np.exp(-e ** 2 * 2.2) * in_ + d * .30 * np.exp(-((e - 1.35) / .35) ** 2) * in_
    if bumps:
        for q in (0, 1): V = np.stack(out[q][:3], -1).reshape(-1, 3); b = noise3(V, 1.5, seed + 9).reshape(out[q][0].shape); g = 1 + bumps * b * (1 - .6 * out[q][4]); out[q][0] = out[q][0] * g; out[q][1] = out[q][1] * g
        Z = Z + bumps * .5 * noise3(np.stack([X, Y, Z * 0], -1).reshape(-1, 3), 2.2, seed + 3).reshape(Z.shape) * in_
    if seam: Z = Z + seam(x, y, k)
    S.top.verts(np.dstack([out[0][0], out[0][1], np.maximum(Z, 0)]).reshape(-1, 3)); S.bot.verts(np.dstack(out[1][:3]).reshape(-1, 3))
def scored(a, b, deep=.38, w=.028):
    """Where the seams will go, drawn on with the back of a knife."""
    def f(x, y, k):
        z = 0
        for on, v, u in ((a, x * 2.5 + y * 2., x * 2. - y * 2.5), (b, x * 2.5 - y * 2., x * 2. + y * 2.5)): i = np.rint(v); wob = .03 * np.sin(i * 7.3) + .02 * np.sin(u * 1.5 + i); z = z - on * Q * deep * np.exp(-((v + wob - i) / w) ** 2) * (np.abs(u) < 4 + np.sin(i * 5))
        return z * k
    return f
def pressed(a, b, more=None): return lambda x, y, k: seams(x, y, k, lambda d, i, v: np.full(np.shape(v), float((a, b)[d]))) + (more(x, y, k) if more else 0)


# ---------------------------------------------------------------- the stop motion
TL = 35
def timelapse(S, i):
    S.rest(); live = 0 if i >= TL - 2 else 1; S.wobble(i, live)
    if i >= TL - 2: S.paint([p for v in S.golds().values() for p in v], 1); return
    r = np.random.default_rng(60 + i); hide = lambda ps: [p.show(False) for p in ps]; off = lambda x, y, a, tip=0: Matrix.Translation((x, y, 0)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(tip, 4, 'Y')
    # the blue: nine pictures of somebody working it
    B = [dict(w=0, cor=(0,) * 4, t=.56, bumps=.05, keep=.3), dict(w=.0, cor=(0,) * 4, t=1.1, dents=[(-.1, .1, .3, .26), (.32, -.2, .22, .16)], stretch=(1.12, .92), bumps=.07), dict(w=.26, cor=(0, .2, 0, 0), dents=[(-.45, -.35, .26, .20), (.35, .35, .24, .17), (.5, .0, .16, .10)], stretch=(.95, 1.15), bumps=.08),
         dict(w=.45, cor=(.1, .3, 0, .2), dents=[(.45, -.45, .24, .20), (.12, -.52, .20, .13)], stretch=(1.2, .95), bumps=.07), dict(w=.62, cor=(1.12, .3, .2, .1), dents=[(.72, -.62, .16, .10), (-.3, .3, .3, .10)], bumps=.055), dict(w=.78, cor=(.95, 1.10, .3, .3), dents=[(-.70, -.62, .16, .09), (.2, .1, .26, .08)], bumps=.045),
         dict(w=.90, cor=(1.02, .94, 1.08, .95), dents=[(.65, .60, .16, .07), (-.25, -.3, .24, .06)], bumps=.03), dict(w=1, cor=(1,) * 4, dents=[(.1, -.35, .2, .022), (-.4, .2, .22, .018)], bumps=.012), dict(w=1, cor=(1,) * 4, bumps=.006, seam=scored(1, 0)), dict(w=1, cor=(1,) * 4, bumps=.004, seam=scored(1, 1)), dict(w=1, cor=(1,) * 4, bumps=0, seam=pressed(1, 0, scored(0, 1)))]
    if i < len(B): dough(S, **{**dict(seed=i * 11, keep=1 if i < 7 else .4 if i == 7 else 0), **B[i]})
    turn = [.35, -.5, .22, .42, -.16, .10, -.05, .02][i] if i < 8 else 0; M = off(.05 * math.sin(i * 2.1) * (i < 7), .05 * math.cos(i * 1.7) * (i < 7), turn)
    for p in (S.top, S.bot): p.o.matrix_basis = M @ p.m
    if S.board and i < 1: S.board.o.matrix_basis = Matrix.Rotation(.06, 4, 'Z') @ S.board.m
    # white cord, a side and a bit at a time; an ornament at each corner once the cord has passed it
    C = {11: .17, 12: .42, 13: .67, 14: .90}; S.cord(0 if i < 11 else C.get(i, 1), seed=i); order = [0, 2, 3, 1]; have = 0 if i < 14 else 2 if i == 14 else 4
    for j, k in enumerate(order):
        for p in S.corner[k]: p.show(j < have); p.o.matrix_basis = (Matrix.Translation((r.normal(0, .03), r.normal(0, .02), .01)) @ Matrix.Translation(p.m.translation) @ Matrix.Rotation(r.normal(0, .3), 4, 'Y') @ Matrix.Translation(-p.m.translation) if i < 16 and j >= have - 2 else Matrix()) @ p.m
    # the crown, plain white over its purple
    if i < 16: hide(S.whole())
    tip = {16: (.10, -.05, .30, .05), 17: (.03, .02, -.10, 0)}.get(i, (0, 0, 0, 0)); S.g.matrix_basis = S.gm @ off(*tip)
    for q, a in enumerate(S.arms): a['fleur'].show(i >= 19 + (q % 2)); a['fleur'].verts(a['fleur'].V + (np.array([0, 0, .03 if i == 19 + (q % 2) else 0])))
    if i < 17: hide([S.navy])
    elif i < 20:
        V = S.navy.V; c = np.array([0, 0, .56]); e = (V - c) / (.70, .70, .52); L = np.linalg.norm(e, axis=1, keepdims=True) + 1e-6; m = (.12, .55, .85)[i - 17]; ball = c + e / L * np.minimum(L, 1) ** .7 * ((.55, .52, .60), (.60, .62, .50), (.66, .64, .48))[i - 17]; W = ball * (1 - m) + V * m; W += e / L * noise3(e, 1.5, 70 + i)[:, None] * .05 * (1 - m)
        for p in ((-.5, -.8, .3), (.6, -.7, .2)): p = np.array(p) / np.linalg.norm(p); W -= e / L * (.10 * (1 - m) * np.exp(-((e / L - p) ** 2).sum(1) / .05))[:, None]
        S.navy.verts(W); S.navy.o.matrix_basis = off(.02, 0, .3 * (1 - m), .10 * (1 - m)) @ S.navy.m
    up = {0: (20, 21, 23), 2: (20, 22, 23), 1: (21, 23, 24), 3: (21, 23, 24)}                           # when each strap is stood in the ring, half bent, bent over
    for q, a in enumerate(S.arms):
        t0, t1, t2 = up[q]; p = 1 if i >= t2 else .60 if i >= t1 else .0; [t.show(i >= t0) for t in a['tubes']]; L = d1.strap(p, -.10 + .08 * math.sin(i * 3 + q)); th = .55 + q * PI / 2 + (.05 * math.sin(i * 5 + q) if p < 1 else 0); c, n = math.cos(th), math.sin(th)
        for x, w in zip(a['tubes'], (-.055, 0, .055)): x.points(x.P[:, :3] if p >= 1 else np.c_[L[:, 0] * c - w * n, L[:, 0] * n + w * c, L[:, 1]])
        pr = a['pearls']; h = len(pr) // 2; go = 28 + (q % 2) + .0; k = 0 if i < go else .55 if i == go else 1
        for j, p in enumerate(pr): f = (j % h) / h; new = i == go or (i == go + 1 and f > .55); p.show(f < k); p.move(r.normal(0, .010, 3) if new else (0, 0, 0))
        a['ruby'].show(i >= 30); a['ruby'].move((0, 0, .03 * r.random()) if i == 30 else (0, 0, 0))
        for j, (tb, bs) in enumerate(a['side']): tb.show(i >= 30 + j); [b.show(i >= 31 + (j == 1)) for b in bs]
    T_ = {24: .20, 25: -.09}.get(i, 0); lean = Matrix.Translation((0, 0, 1.2)) @ Matrix.Rotation(T_, 4, 'Y') @ Matrix.Translation((0, 0, -1.2))
    for p in (S.cap, S.crest): p.show(i >= 24); p.o.matrix_basis = lean @ p.m
    # gold, brushed over the white
    for key, t0, d in (('cord', 25, 2.4), ('ring', 26.4, 1.4), ('straps', 26, 2), ('crest', 27, 1.4)): S.paint(S.golds()[key], (i - t0 + .3) / d)
    S.paint(S.golds()['bits'], 1)
    for n, p in enumerate(sorted(S.dots, key=lambda p: p.at[0] * .8 + p.at[1] * .3)): t0 = 28 + 3 * n / len(S.dots); p.show(i >= t0); p.move(r.normal(0, .016, 3) * (1, 1, 0) if i - t0 < 1 else (0, 0, 0))
    for n, p in enumerate(S.loose): t0 = (31, 32, 32, 31)[n]; p.show(i >= t0); p.move((.05, -.03, 0) if i == t0 else (0, 0, 0), Matrix.Rotation(.5 if i == t0 else 0, 3, 'Z'))


# ---------------------------------------------------------------- under a sheet
CV, CFPS, TR = 48, 11, 22; SX, SY, OVER = 2.08, 1.86, 1.34; HALF = np.array([1.20, 1.03]); TALL = 1.30
def block(sgn=1, nu=96, nv=40, grow=0.):
    """The cake itself, carved to a loaf with soft edges."""
    a, t = np.meshgrid(np.linspace(0, TAU, nu + 1), np.linspace(0, 1, nv + 1)); p = lambda v, e: np.sign(v) * np.abs(v) ** e; el = t * PI / 2; cz = p(np.sin(el), .62); r = p(np.cos(el), .42); return np.stack([(HALF[0] + grow) * r * p(np.cos(a), .55), (HALF[1] + grow) * r * p(np.sin(a), .55), (TALL + grow) * cz], -1)
def ironed(A):
    """Fondant is thick: no pinches or beads along a fold. Smooths each step without letting it shrink."""
    A = A.astype(np.float64)
    for k in range(24):
        P = np.pad(A, ((0, 0), (1, 1), (1, 1), (0, 0)), mode='reflect', reflect_type='odd'); m = (P[:, :-2, 1:-1] + P[:, 2:, 1:-1] + P[:, 1:-1, :-2] + P[:, 1:-1, 2:]) / 4; A = A + (m - A) * (.6 if k % 2 == 0 else -.61)
    return A.astype(np.float32)
def fall():
    """Blender's own cloth, heavy and stiff like rolled fondant, let go over the block. Kept as a grid for every step."""
    f = f'{WORK}/fall-6.npz'
    if os.path.exists(f): return ironed(np.load(f)['a'])
    kit.reset(1); P = block(); nv, nu = P.shape[:2]; F = [(j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i) for j in range(nv - 1) for i in range(nu - 1)]; b = kit.mesh(P.reshape(-1, 3), F); kit.weld(b); fl = kit.mesh([(-6, -6, 0), (6, -6, 0), (6, 6, 0), (-6, 6, 0)], [(0, 1, 2, 3)])
    for o in (b, fl): o.modifiers.new('c', 'COLLISION'); o.collision.thickness_outer = .02; o.collision.cloth_friction = 12
    n, m = 44, 40; x, y = np.meshgrid(np.linspace(-SX, SX, n), np.linspace(-SY, SY, m)); V = np.stack([x + .10, y - .06, TALL + .045 + .02 * np.sin(x * 2 + y)], -1).reshape(-1, 3); F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(m - 1) for i in range(n - 1)]; o = kit.mesh(V, F); c = o.modifiers.new('cloth', 'CLOTH'); s = c.settings; s.quality = 8; s.mass = 1.5; s.tension_stiffness = s.compression_stiffness = 70; s.shear_stiffness = 45; s.bending_stiffness = 34; s.tension_damping = s.compression_damping = 14; s.bending_damping = 4.; s.air_damping = 1.5; q = c.collision_settings; q.distance_min = .02; q.use_self_collision = False; c.point_cache.frame_end = 70; out = []; sc = bpy.context.scene; sc.frame_end = 70
    for i in range(1, 61):
        sc.frame_set(i); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); a = np.empty(n * m * 3, np.float32); e.data.vertices.foreach_get('co', a); out.append(a.reshape(m, n, 3))
    np.savez(f, a=np.array(out)); return ironed(np.array(out))


class Sheet:
    """One grid that is first the fallen sheet and then the finished pillow with its edge tucked under."""
    def __init__(s, S, F):
        from scipy.ndimage import map_coordinates
        s.F = F; ext = np.linspace(-OVER, OVER, 202); eyt = np.linspace(-OVER, OVER, 176); s.x, s.y = np.meshgrid(ext, eyt); m, n = F.shape[1:3]; s.cj = np.stack([(s.y / OVER + 1) / 2 * (m - 1), (s.x / OVER + 1) / 2 * (n - 1)]); s.map = lambda a: np.stack([map_coordinates(a[..., k], s.cj, order=3, mode='nearest') for k in range(3)], -1)
        x, y = s.x, s.y; cx, cy = np.clip(x, -1, 1), np.clip(y, -1, 1); X, Y, Z, k = pillow(cx, cy, 1); over = np.maximum(np.maximum(np.abs(x), np.abs(y)) - 1, 0) / (OVER - 1); ux, uy = cx * (1 - .30 * over), cy * (1 - .30 * over); XB, YB, ZB, _ = pillow(ux, uy, -1); b = d1.s01(over / .06)[..., None]; s.end = np.stack([X, Y, Z], -1) * (1 - b) + np.stack([XB, YB, np.maximum(ZB, .012)], -1) * b; s.over = over; s.k = k; s.seamable = (over == 0)
        ny, nx = x.shape; i = np.arange(ny * nx).reshape(ny, nx); from common import mesh as grid_; s.o = grid_(s.end, (1, 1, 1), S.top.o.material_slots[0].material, 'cover'); s.o.parent = S.hang; mo = s.o.modifiers.new('thick', 'SOLIDIFY'); mo.thickness = .085; mo.offset = -1
        r = np.random.default_rng(8); a = np.arctan2(y, x); q = np.hypot(x, y); wob = .10 * np.sin(a * 3 + 1) + .07 * np.sin(a * 5 + 2)
        s.when = np.where(q < .75, .10 + .32 * q + .10 * np.cos(a - 1), .42 + .38 * ((a - (-2.2)) % TAU) / TAU + .12 * np.clip(q - .75, 0, 1) + wob * .4)          # palms over the top first, then round the sides from the front left
        s.r0 = np.stack([x * SX / OVER, y * SY / OVER], -1); s.q = np.maximum(np.abs(x), np.abs(y)); s.cutq = 1 + .07 * (OVER - 1); s.hemf = (np.arctan2(-y, x) + PI) / TAU
        s.pre = s.shape(x, y); cs = np.minimum(1, s.cutq / np.maximum(s.q, 1e-6)); s.clamped = s.shape(x * cs, y * cs); cs = np.maximum(1, s.cutq / np.maximum(s.q, 1e-6)); s.loop = s.shape(x * cs, y * cs)
        s.strip = grid_(s.pre, (1, 1, 1), S.top.o.material_slots[0].material, 'strip'); s.strip.parent = S.hang; mo = s.strip.modifiers.new('thick', 'SOLIDIFY'); mo.thickness = .085; mo.offset = -1; s.strip.hide_render = True
    def shape(s, x, y):
        """The sheet when it has been smoothed down: over the pillow, down its side, and the hem left lying out on the board to be cut off."""
        cx, cy = np.clip(x, -1, 1), np.clip(y, -1, 1); X, Y, Z, k = pillow(cx, cy, 1); XB, YB, ZB, _ = pillow(cx, cy, -1); over = np.maximum(np.maximum(np.abs(x), np.abs(y)) - 1, 0) / (OVER - 1); b = d1.s01(over / .06)[..., None]
        ang = np.arctan2(y, x); wid = .36 + .12 * np.sin(ang * 3 + 1) + .05 * np.sin(ang * 7 + 2); hem = np.stack([XB + (x - cx) * 1.4 * wid, YB + (y - cy) * 1.2 * wid, .03 + .014 * np.sin(ang * 5 + over * 9) * np.minimum(over * 12, 1) + 0 * XB], -1); return np.stack([X, Y, Z], -1) * (1 - b) + hem * b
    def at(s, fall_, press, seam, i, cutp=0., peel=0.):
        """fall_: which step of the fall; press: 0..1 how much has been smoothed; seam: 0..1 quilting."""
        f0 = int(fall_); a = s.F[min(f0, len(s.F) - 1)] * (1 - fall_ + f0) + s.F[min(f0 + 1, len(s.F) - 1)] * (fall_ - f0); A = s.map(a)
        if press > 0:
            w = d1.ease((press * 1.35 - s.when) / .26)[..., None]; w = gaussian_filter(w, (3, 3, 0)); E = s.pre; A = A * (1 - w) + E * w; bulge = (4 * w * (1 - w))[..., 0]; A[..., 2] += .008 * bulge
            fr = np.exp(-((press * 1.35 - s.when - .10) / .07) ** 2) * (s.over == 0); A[..., 2] -= .02 * fr * (np.cos(s.x * 5 + 2) * np.cos(s.y * 4.5 + 1) > .2)          # finger ends, just behind the palm
        if seam > 0: x, y = np.clip(s.x, -1, 1), np.clip(s.y, -1, 1); A[..., 2] += seams(x, y, s.k, lambda d, j, v: d1.ease((seam * 1.7 - (j + 4.5) / 9 * .8 - .35 * v - .25 * d) / .2)) * s.seamable
        if cutp > 0:                                                              # the knife goes round at the foot; what is cut off lies where it was
            cut = ((s.hemf - .30) % 1 < cutp) & (s.q > s.cutq); A = np.where(cut[..., None], s.clamped, A); B = np.where(cut[..., None], s.pre, s.loop)
            f = (s.hemf - .30) % 1; up = d1.s01((peel * 1.7 - f) / .35) * .16; out = s.pre[..., :2] - np.array([0, 0.]); out = out / (np.linalg.norm(out, axis=-1, keepdims=True) + 1e-6); B = B.copy(); B[..., 2] += up + .01 * (peel == 0); B[..., :2] += out * (up * 1.3)[..., None]; B[..., 0] -= 3.2 * d1.s01(peel - 1.)
            kit.set_verts(s.strip, B.reshape(-1, 3)); s.strip.hide_render = peel >= 2.5
        else: s.strip.hide_render = True
        kit.set_verts(s.o, A.reshape(-1, 3))
def covered(S, i0):
    tt = i0 - TR; i = i0 if i0 < TR else max(i0 - 4, TR - 1)                                  # four pictures stop the clock while the hem is cut off
    if not hasattr(S, 'cover'):
        F = fall_first; S.cover = Sheet(S, F); P = block(); nv, nu = P.shape[:2]; Fc = [(j * nu + a, j * nu + a + 1, (j + 1) * nu + a + 1, (j + 1) * nu + a) for j in range(nv - 1) for a in range(nu - 1)]; S.block = kit.mesh(P.reshape(-1, 3), Fc, kit.mat('cream', '#efe2c8', bump=1.4)); S.block.parent = S.hang; S.bv = P.reshape(-1, 3)
    S.rest(); end = i0 >= CV - 2; S.wobble(i // 2, 0 if end or 4 <= i < 26 else .7); r = np.random.default_rng(80 + i)
    hide = lambda ps: [p.show(False) for p in ps]; real = i >= 27; S.block.hide_render = i >= 14; S.cover.o.hide_render = real or i < 4; S.top.show(real); S.bot.show(real)
    if end: return
    if i < 14: V = S.bv.copy(); k = [1, 1, .55, .55, .2][min(i, 4)]; e = V / (HALF[0], HALF[1], TALL); V = V * (1 + .020 * k * noise3(V, 2.4, 5)[:, None]) + (e * np.sin(V[:, 2:3] * 13 + 2 * np.sin(V[:, :1] * 2)) * .012 * k); kit.set_verts(S.block, V); S.block.matrix_basis = Matrix.Rotation(.05 * (i < 2), 4, 'Z')
    if 4 <= i < 27: S.cover.at([15, 18, 21, 24, 28, 33, 39, 46, 53, 59][min(i - 4, 9)], d1.s01((i - 12) / 9.), d1.s01((i - 22) / 4.5), i, *(((.45, 0.), (1., 0.), (1., .6), (1., 1.5))[tt] if 0 <= tt < 4 else (1., 3.) if tt >= 4 else (0., 0.)))
    u = [(26, .13), (27, .27), (28, .30), (29, .46), (30, .62), (31, .66), (32, .84)]; c = 0
    for a, b in u: c = b if i >= a else c
    S.cord(1 if i >= 33 else c, seed=3, tail=.8)
    for j, k in enumerate((0, 2, 3, 1)):
        t0 = 31 + j; new = i == t0
        for p in S.corner[k]: p.show(i >= t0); p.o.matrix_basis = (Matrix.Translation((.02, -.03, .02)) @ Matrix.Translation(p.m.translation) @ Matrix.Rotation(.35, 4, 'Y') @ Matrix.Translation(-p.m.translation) if new else Matrix()) @ p.m
    # the crown was made on its own and is set down whole: on its edge, let down, pushed straight
    t = {33: (.16, .05, .34, .20), 34: (.10, .03, .30, .09), 35: (.05, .01, .16, 0), 36: (.05, .01, .16, 0), 37: (0, 0, -.05, 0)}.get(i, (0, 0, 0, 0)); S.crown_on(i >= 33); S.g.matrix_basis = S.gm @ Matrix.Translation((t[0], t[1], 0)) @ Matrix.Rotation(t[2], 4, 'Z') @ Matrix.Translation((.6, 0, 0)) @ Matrix.Rotation(t[3], 4, 'Y') @ Matrix.Translation((-.6, 0, 0))
    lean = Matrix.Translation((0, 0, 1.2)) @ Matrix.Rotation({38: .10, 39: .10, 40: -.03}.get(i, .12 if i < 38 else 0), 4, 'Y') @ Matrix.Translation((0, 0, -1.2))
    for p in (S.cap, S.crest): p.o.matrix_basis = lean @ p.m
    for n, p in enumerate(sorted(S.dots, key=lambda p: p.at[0] * .8 + p.at[1] * .3)): t0 = 35 + 5 * n / len(S.dots); p.show(i >= t0); p.move(r.normal(0, .016, 3) * (1, 1, 0) if i - t0 < 1 else (0, 0, 0))
    for n, p in enumerate(S.loose): t0 = (38, 41, 40, 39)[n]; p.show(i >= t0); p.move((.05, -.03, 0) if i == t0 else (0, 0, 0), Matrix.Rotation(.5 if i == t0 else 0, 3, 'Z'))


# ---------------------------------------------------------------- moulded, set down and pressed by hand
# d1.py (experiments) times everything in seconds and lets pieces fall from the sky. Here its pieces are re-timed and given hand heights.
HAND = 1.0                                                                                                   # the most any piece is held above where it lands
ARM_IN, BEND0 = 3.26, 4.12                                                                                   # when the first strap is stood at its foot; when the first is bent over
def recut(fn, *pairs):
    """The same function with some numbers changed, so experiments/d/d1.py is left as it was."""
    import textwrap; src = textwrap.dedent(inspect.getsource(fn))
    for a, b in pairs: assert a in src, a; src = src.replace(a, b)
    exec(src, d1.__dict__); return d1.__dict__[fn.__name__]
def by_hand():
    if getattr(d1, 'by_hand', 0): return
    d1.by_hand = 1; d1.NF = 62; d1.HIGH = HAND * .9
    d1.come = lambda t, land, d=.22, h=None: HAND * (1 - d1.after(t, land - d, d)) ** 2                    # lowered a short way, slowing as it touches
    d1.ROPE = (1.95, .85); d1.DOTS = 2.85; d1.GOLD = 3.20; d1.PURPLE = 3.72; d1.PQ = 4.00; d1.SIDE0 = 4.45; d1.PEARL = 4.35; d1.CREST = 4.95
    d1.SQUEEZE = [(3.84, .2, .16), (3.92, 2.6, .15), (4.00, -1.7, .17), (4.07, .6, .14)]; d1.LOOSE = [4.55, 4.78, 5.10, 4.92]
    d1.blue = recut(d1.blue, ('3.15', '4.6')); d1.dots = recut(d1.dots, ('2.10', 'DOTS'))
    d1.purple = recut(d1.purple, ('2.68', 'PQ'), ('t > 3.15', 't > 4.6'), ('PURPLE - .34', 'PURPLE - .22'), ('if t < 3 else r', 'if t < PQ + .5 else r'))
    d1.trims = recut(d1.trims, ('2.90', 'SIDE0'), ('GOLD - .34', 'GOLD - .22'))
    d1.cord = lambda S, t: corded(S, t); d1.gold = lambda S, t: dressed(S, t)
def corded(S, t):
    """The cord is laid from one corner, side by side, the hand stopping at each corner to press on its ornament. Its loose end lies on the cake."""
    a, d = d1.ROPE; s = float(np.clip((t - a) / d, 0, 1)); k = min(int(s * 4), 3); f = s * 4 - k; u = 1. if s >= 1 else (k + float(d1.ease(min(f / .84, 1)))) / 4
    S.cord(u, tail=.8, seed=3)
    for q, j in d1.PLACE.items():
        thr = (j + .10) / 4; on = u >= thr or u >= 1; lift = .06 * (1 - float(d1.s01((u - thr) / .05))) if u < 1 else 0.; r = np.random.default_rng(j)
        for p in S.corner[q]: p.show(on); p.o.matrix_basis = (Matrix.Translation((0, 0, lift)) @ Matrix.Translation(p.m.translation) @ Matrix.Rotation(float(r.normal(0, .25)) * (lift > 0), 4, 'Y') @ Matrix.Translation(-p.m.translation) if lift else Matrix()) @ p.m
def dressed(S, t):
    """The ring is lowered on; each strap is then brought in and stood at its foot, and later bent over and pressed at the top."""
    on = t > d1.GOLD - .22; z = d1.come(t, d1.GOLD); S.ring.show(on); S.ring.move((0, 0, z)); order = {0: 0, 2: 1, 1: 2, 3: 3}; top = np.r_[0, d1.AT]
    for q, a in enumerate(S.arms):
        k = order[q]; tin, tb = ARM_IN + .08 * k, BEND0 + .09 * k; lo = d1.come(t, tin, .16) * .5; u = float(np.clip((t - tb) / .28, 0, 1)); p = float(d1.ease(u)); th = .55 + q * PI / 2; c, n = math.cos(th), math.sin(th)
        flop = -.10 * float(d1.ring_down(t, tin, 3, 8)) + .05 * math.sin(q * 2.3)                              # a strap just let go of still sways
        L = d1.strap(p, flop); r = L[:, 0] + .22 * lo; zz = L[:, 1] + lo - .035 * float(d1.bump(t, tb + .22, .05, .16)) * top
        for x, w in zip(a['tubes'], (-.055, 0, .055)): x.show(t > tin - .16); x.points(x.P[:, :3] if p >= 1 and lo == 0 and t > tb + .5 else np.c_[r * c - w * n, r * n + w * c, zz])


def moulded(S, i):
    by_hand(); S.rest()
    if i >= d1.NF - 1: return
    t = i / d1.FPS; on = t > .02; S.top.show(on); S.bot.show(on); d1.blue(S, t); d1.dots(S, t); d1.cord(S, t); d1.gold(S, t); d1.purple(S, t); d1.trims(S, t)
WAYS = dict(timelapse=(timelapse, TL, 8, (-2.25, -2.4, 2.25, 2.4)), covered=(covered, CV, CFPS, (-2.3, -2.4, 2.3, 2.3)), moulded=(moulded, 62, d1.FPS, (-2.35, -2.4, 2.35, 1.6)))
def film(way, home, budget, only, samples, size):
    global fall_first
    fn, n, fps, box = WAYS[way]
    if way == 'covered': fall_first = fall()
    S = Crown(home)
    if home: f = Home(box, size / (box[2] - box[0]), S.page); name = 'home-' + way; meta = dict(id='036', way=way, box=dict(x0=box[0], y0=box[1], x1=box[2], y1=box[3], unit='100 css px, middle of the page, y up'), box_css=dict(left=round((box[0] + 1.95) * 100), top=round((4.22 - box[3]) * 100), width=round((box[2] - box[0]) * 100), height=round((box[3] - box[1]) * 100), page='390 x 844')); last = None
    else: f = Site('036', size); name = '036-' + way; meta = dict(id='036', way=way, box='the box of site/assets/cakes/036.webp'); last = f'{ROOT}/site/assets/cakes/036.webp'
    if way == 'timelapse': [painted(m) for m in {S.ring.o.material_slots[0].material, S.dots[0].o.material_slots[0].material}]
    make(name, n, f, lambda i: fn(S, i), fps, budget, only, samples, last=last, meta=meta)
