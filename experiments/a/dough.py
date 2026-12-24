"""dough.py: fondant as a thick heavy sheet. A solver (dough.c), and the solid it is drawn as."""
import sys, os, ctypes, subprocess
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(A, '..'))
from common import *
from scipy.ndimage import gaussian_filter, map_coordinates, grey_erosion, spline_filter
T = .14                                                                            # how thick the sheet is
f32 = np.float32; ptr = lambda a, t: a.ctypes.data_as(ctypes.POINTER(t)); F_, I_ = ctypes.c_float, ctypes.c_int
def kept(name, make):
    """Like cached, but the numbers can also travel as text beside the scripts (pack), for a computer that cannot build dough.c."""
    t = f'{A}/{name}_data.py'
    if not os.path.exists(f'{WORK}/{name}.npz') and os.path.exists(t):
        import base64, io; z = np.load(io.BytesIO(base64.b85decode(open(t).read()))); return cached(name, lambda: [z[f'a{i}'] / 65535. * (z[f'r{i}'][1] - z[f'r{i}'][0]) + z[f'r{i}'][0] for i in range(len(z.files) // 2)])
    return cached(name, make)
def pack(name):
    import base64, io; b = io.BytesIO(); d = {}
    for i, a in enumerate(cached(name, None)): lo, hi = float(a.min()), float(a.max()) + 1e-6; d[f'a{i}'] = np.round((a - lo) / (hi - lo) * 65535).astype(np.uint16); d[f'r{i}'] = np.array([lo, hi])
    np.savez_compressed(b, **d); open(f'{A}/{name}_data.py', 'w').write(base64.b85encode(b.getvalue()).decode())
class Par(ctypes.Structure):
    _fields_ = [('ny', I_), ('nx', I_), ('nf', I_), ('di', ctypes.POINTER(I_)), ('dj', ctypes.POINTER(I_)), ('L', ctypes.POINTER(F_)), ('ks', ctypes.POINTER(F_)), ('kc', ctypes.POINTER(F_)), ('nb', I_), ('bs', ctypes.POINTER(I_)), ('kb', ctypes.POINTER(F_)), ('fy', I_), ('fx', I_), ('x0', F_), ('y0', F_), ('fd', F_), ('floor', ctypes.POINTER(F_)), ('half', F_), ('mu', F_), ('stick', F_),
                ('cyl', I_), ('cy', F_), ('cz', F_), ('cr', F_), ('cvy', F_), ('cw', F_), ('skew', F_), ('g', F_), ('dt', F_), ('drag', F_), ('visc', F_), ('self', F_), ('collide', I_)]
def lib():
    so, c = f'{WORK}/dough.so', f'{A}/dough.c'
    if not os.path.exists(so) or os.path.getmtime(so) < os.path.getmtime(c): subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math', '-fno-finite-math-only', '-shared', '-fPIC', '-o', f'{so}.{os.getpid()}', c, '-lm'], check=True); os.replace(f'{so}.{os.getpid()}', so)
    return ctypes.CDLL(so)
FAM = [(0, 1), (1, 0), (1, 1), (1, -1), (0, 2), (2, 0)]
class Sheet:
    """rest: (rows, cols, 3) the sheet lying flat. floor: heights on scene's grid."""
    def __init__(s, rest, floor, g=26., dt=1 / 900, mu=.5, stick=.6, drag=1.2, visc=.12, bend=((1, .5), (3, .30)), ks=(.9, .9, .35, .35, .1, .1), kc=(.9, .9, .35, .35, .25, .25), collide=1):
        s.x = rest.astype(f32).copy(order='C'); s.v = np.zeros_like(s.x); ny, nx = rest.shape[:2]; s.shape = ny, nx; s.L = lengths(rest); s.L0 = s.L.copy(); s.fl = floor.astype(f32).copy(order='C')
        s.di, s.dj = np.array(FAM, np.int32).T.copy(); s.ks, s.kc = np.array(ks, f32), np.array(kc, f32); s.bs = np.array([b[0] for b in bend], np.int32); s.kb = np.array([b[1] for b in bend], f32)
        s.di, s.dj = np.ascontiguousarray(s.di), np.ascontiguousarray(s.dj)
        s.p = Par(ny, nx, len(FAM), ptr(s.di, I_), ptr(s.dj, I_), ptr(s.L, F_), ptr(s.ks, F_), ptr(s.kc, F_), len(s.bs), ptr(s.bs, I_), ptr(s.kb, F_), *floor.shape, X[0], Y[0], D, ptr(s.fl, F_), T / 2, mu, stick, 0, 0, 0, 0, 0, 0, 0, g, dt, drag, visc, T * .92, collide); s.lib = lib()
    def run(s, seconds, goal=None, pull=None, hold=None):
        goal = s.x if goal is None else goal; goal = np.ascontiguousarray(goal, f32); pull = None if pull is None else np.ascontiguousarray(pull, f32); hold = None if hold is None else np.ascontiguousarray(hold, np.uint8)
        s.lib.run(ctypes.byref(s.p), ptr(s.x, F_), ptr(s.v, F_), ptr(goal, F_), pull is not None and ptr(pull, F_) or None, hold is not None and ptr(hold, ctypes.c_ubyte) or None, max(1, round(seconds / s.p.dt)))
def lengths(R):
    ny, nx = R.shape[:2]; out = np.ones((len(FAM), ny, nx), f32)
    for q, (di, dj) in enumerate(FAM):
        a = R[:ny - di, max(0, -dj):nx - max(0, dj)]; b = R[di:, max(0, dj):nx + min(0, dj)]; out[q, :ny - di, max(0, -dj):nx - max(0, dj)] = np.linalg.norm(b - a, axis=-1)
    return out

at = lambda a, x, y, order=1: map_coordinates(a, [(np.asarray(y) - Y[0]) / D, (np.asarray(x) - X[0]) / D], order=order, mode='nearest')
def under(h):
    """The board as it is before the sheet comes: bare, with the rise the cake will stand on and the pad for the button already on it."""
    n = int(.34 / D); low = grey_erosion(h[::4, ::4], size=(n // 4, n // 4)); low = np.repeat(np.repeat(low, 4, 0), 4, 1)[:h.shape[0], :h.shape[1]]; far = step(.10, .35, pill(*BUTTON)); near = step(4.0, 2.6, np.abs(GY + 1.2)) ; k = 1 - far * (1 - near); return gaussian_filter(gaussian_filter(h, .05 / D) * k + gaussian_filter(low, .16 / D) * (1 - k), .05 / D) - T

def fine(n, T, L, k):
    """Sample positions along an edge-to-edge line of n points: k times denser, and dense at both ends so the edge can be round."""
    e = T / 2 * (1 - np.cos(np.linspace(0, np.pi / 2, 7))); dx = L / (n - 1); m = np.linspace(e[-1], L - e[-1], (n - 1) * k); return np.r_[e[:-1], m, L - e[:-1][::-1]] / dx
def solid(mid, col, T=T, k=3, size=None, tops=None, mat=None, smooth=.6, name='sheet'):
    """The sheet as one closed solid: two skins and a round edge. col(x, y, z, material u, v) gives the colour. tops(P) may move the upper skin last of all."""
    ny, nx = mid.shape[:2]; Lx, Ly = size; v, u = fine(ny, T, Ly, k), fine(nx, T, Lx, k); V, U = np.meshgrid(v, u, indexing='ij'); m = np.dstack([gaussian_filter(mid[..., c], smooth, mode='nearest') if smooth else mid[..., c] for c in range(3)])
    if smooth: m += (mid - m) * 0                                                   # the edge may draw in a hair; it does not show
    C = np.dstack([map_coordinates(m[..., c].astype(float), [V, U], order=3, mode='nearest') for c in range(3)]); dv, du = np.gradient(C, v, axis=0), np.gradient(C, u, axis=1); N = np.cross(du, dv); N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9
    d = np.minimum(np.minimum(U, nx - 1 - U) * Lx / (nx - 1), np.minimum(V, ny - 1 - V) * Ly / (ny - 1)); r = np.sqrt(np.clip(1 - np.clip(1 - d / (T / 2), 0, 1) ** 2, 0, 1))[..., None] * T / 2
    top, bot = C + N * r, C - N * r
    if tops is not None: old = top.copy(); top = tops(top, U / (nx - 1), V / (ny - 1)); bot = bot + top - old
    return skins(top, bot, col(top, U / (nx - 1), V / (ny - 1)), mat or scene.icing('fondant'), name)
def skins(top, bot, c, mat, name='sheet'):
    ny, nx = top.shape[:2]; n = ny * nx; i = np.arange(n).reshape(ny, nx); j = i + n; j[0], j[-1], j[:, 0], j[:, -1] = i[0], i[-1], i[:, 0], i[:, -1]; q = lambda i: np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); F = np.r_[q(i), q(j)[:, ::-1]].astype(np.int32); Q = np.r_[top.reshape(-1, 3), bot.reshape(-1, 3)].astype(f32)
    me = bpy.data.meshes.new(name); me.vertices.add(len(Q)); me.vertices.foreach_set('co', Q.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype=np.int32)); me.update(calc_edges=True); me.shade_smooth()
    c = np.broadcast_to(c, top.shape).reshape(-1, 3); a = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[np.r_[c, c], np.ones(2 * n)].astype(f32).ravel()); me.materials.append(mat); return kit.link(bpy.data.objects.new(name, me))

BOARD = lin('#fbf1e2')
def pink():
    """The sheet's own colour everywhere: the finished colour without the yellow."""
    return lin(GROUND) * (1 + .035 * soft(.8, 10)[..., None])
def board(u):
    """Bare board, running on past the picture so the lamps never see an edge."""
    sheet(u, np.broadcast_to(BOARD, u.shape + (3,)), 'fondant', 5)
def no_pad(h, grow=.16):
    """The finished icing as it would lie if nothing were under it where the button goes."""
    q = h[::4, ::4].copy(); hole = pill(*BUTTON)[::4, ::4] < grow; q[hole] = np.interp(GY[::4, ::4][hole], [-4., -2.3], [-.04, .05]); 
    for _ in range(4000): m = (np.roll(q, 1, 0) + np.roll(q, -1, 0) + np.roll(q, 1, 1) + np.roll(q, -1, 1)) / 4; q[hole] = m[hole]
    f = map_coordinates(q, [np.arange(h.shape[0])[:, None] / 4 + 0 * GX, np.arange(h.shape[1])[None] / 4 + 0 * GX], order=1, mode='nearest'); return np.where(pill(*BUTTON) < grow, f, h)
def button(t, h, col, ground):
    """A lump of yellow fondant is set on the sheet and pressed out, left end first, until it is the button. t: 0 in the air, .2 landed, 1 finished. The dough is the same amount all through. ground: heights it sits on."""
    bx, by, hw, hh = BUTTON; e = .05; go = lambda a, b: float(step(a, b, t)); l, r, w = go(.24, .56), go(.52, .90), go(.30, .95); done = go(.80, 1.); up = 1.5 * (1 - np.clip(t / .2, 0, 1) ** 1.6)
    xl, xr, hy = bx - .60 - (hw + e - .60) * l, bx + .66 + (hw + e - .66) * r, .33 + (hh + e - .33) * w; rho = np.r_[np.linspace(0, .8, 28), 1 - .2 * np.cos(np.linspace(0, np.pi / 2, 22))[1:]]
    mid, half = (xl + xr) / 2, (xr - xl) / 2; q = np.linspace(0, 1, 361) * (4 * (half - hy) + 2 * np.pi * hy); a, k = half - hy, np.pi * hy                                  # walk round the outline: right end, top, left end, foot
    right, topside, left = q < k, (q >= k) & (q < k + 2 * a), (q >= k + 2 * a) & (q < 2 * k + 2 * a); u = np.where(right, q / hy - np.pi / 2, np.where(topside, np.pi / 2, np.where(left, (q - 2 * a) / hy - np.pi / 2, 1.5 * np.pi))); axis = mid + np.where(right, a, np.where(topside, a - (q - k), np.where(left, -a, -a + (q - 2 * k - 2 * a)))); c, s = np.cos(u), np.sin(u)
    lump = 1 + (.03 * np.sin(2 * u + 1) + .02 * np.sin(5 * u)) * (1 - done); R = rho[:, None]; px = mid + (axis - mid) * R + hy * c * R * lump; py = by + hy * s * R * lump
    side = step(-.35, .35, (px - mid) / half); tall = (.50 * (1 - l) + .20 * l) * (1 - side) + (.50 * (1 - max(r, .25 * l)) + .20 * max(r, .25 * l)) * side; dome = (1 - R ** (2.3 + 5 * w)) .clip(0) ** .5; g = at(ground, px, py); rim = .30 * tall * (1 - done); top = g + rim + (tall - rim) * dome + up; dent = .035 * np.exp(-((px - (xl + .55)) / .35) ** 2 - ((py - by) / .22) ** 2) * l * (1 - go(.6, .9)) + .03 * np.exp(-((px - (xr - .5)) / .33) ** 2 - ((py - by - .03) / .2) ** 2) * r * (1 - done)
    top = top - dent; end = at(h, px, py) + .003; top = top + (end - top) * done; tuck = 1 - .10 * (1 - done) * R ** 2; low = g + up + rim * R ** 6 - .01 * done; low[-1] = top[-1]; bot = np.dstack([mid + (px - mid) * np.where(R < 1, tuck, 1), by + (py - by) * np.where(R < 1, tuck, 1), low]); y = np.dstack([np.minimum(at(col[..., i], bx + 0 * px, py * 0 + by), 1) for i in range(3)])
    # a disc drawn as two skins, closed at the rim
    n = len(rho); top3, bot3 = np.dstack([px, py, top]), bot; P = np.r_[top3, bot3[::-1][1:]]; return mesh(P, np.r_[y, y[::-1][1:]], scene.icing('fondant'), 'button')
