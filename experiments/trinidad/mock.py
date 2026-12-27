"""mock.py: two ways Trinidad could show in the site, modelled in its own fondant. Pictures to choose from; the site does not use them.

EXP_WORK=DIR python mock.py chaconia|pan OUT.png [WIDTH] [SAMPLES]
chaconia: the national flower as a sugar spray laid beside the home page's cake. pan: the occasions as the notes of a steelpan, dished into the page.
"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'c'))
from common import *
import bpy, math, hands; BUTTON = scene.BUTTON = (0, -3.15, 1.28, .36, .20)
from scipy.ndimage import gaussian_filter, map_coordinates
BROWN = '#5a2413'; q = np.random.default_rng(5)
def at(h, x, y): return map_coordinates(h, [(np.atleast_1d(y) - Y[0]) / D, (np.atleast_1d(x) - X[0]) / D], order=1, mode='nearest')
def words(h, pieces, c, size, sink=.35):
    """Ropes of fondant resting on whatever is under them."""
    hs = gaussian_filter(h, .02 / D); return [(np.c_[p['xy'], at(hs, p['xy'][:, 0], p['xy'][:, 1]) + p['r'] * (1 - sink), p['r']], c, size) for p in pieces]


def petal(P0, turn, L, wide, lift, tint, roll=0.):
    """One bract: cut from a thin sheet, pressed down the middle with a tool, its tip drawn to a point and lifted."""
    u, v = np.meshgrid(np.linspace(0, 1, 34), np.linspace(-1, 1, 19)); w = wide * np.sin(np.pi * np.clip(u, 0, 1) ** .72) ** .8 * (1 - .12 * u); x = u * L; y = v * w
    veins = .5 + .5 * np.cos((np.abs(v) * 5 - u * 9) * 2); z = lift * u ** 1.2 - .30 * L * u ** 3 + .20 * wide * np.abs(v) ** 1.7 - .035 * wide * veins * np.sin(np.pi * u) + .05 * wide * np.sin(u * 7 + tint * 9) * v ** 2
    y, z = y * math.cos(roll) - z * math.sin(roll), y * math.sin(roll) + z * math.cos(roll); c, s = math.cos(turn), math.sin(turn); V = np.dstack([P0[0] + x * c - y * s, P0[1] + x * s + y * c, P0[2] + z])
    red, deep = lin('#dc2f22'), lin('#a81612'); k = np.clip(.75 * (1 - u) ** 2 + .35 * np.exp(-(v / .10) ** 2) + .25 * tint, 0, 1)[..., None]; o = mesh(V, red * (1 - k) + deep * k, scene.icing('fondant'), 'petal')
    m = o.modifiers.new('thick', 'SOLIDIFY'); m.thickness = .020; m.offset = 0; b = o.modifiers.new('soft', 'BEVEL'); b.width = .007; b.segments = 2; b.limit_method = 'ANGLE'
def floret(p, turn, k):
    """The small yellow flower between the bracts: a thin tube that opens in five."""
    Q = np.array([math.cos(turn), math.sin(turn), .75]); m = scene.icing('fondant', '#f2b705'); tip = p + Q * k; kit.tube([tuple(p), tuple(p + Q * k * .5), tuple(tip)], 1, m, radii=[.010, .012, .017])
    for i in range(5): a = i * 1.257 + turn; kit.ball(.021, tuple(tip + (.022 * math.cos(a), .022 * math.sin(a), .004)), m, s=(1, 1, .55))
    kit.ball(.011, tuple(tip + (0, 0, .02)), scene.icing('fondant', '#d8261c'))
def spray(h, way, n=34, big=.74, side=1):
    """A bare stem, then bracts in pairs, larger at the bottom and small at the tip, each lapping the next."""
    t = np.linspace(0, 1, 160)[:, None]; A, B, C, E = np.array(way, float); S = (1 - t) ** 3 * A + 3 * t * (1 - t) ** 2 * B + 3 * t * t * (1 - t) * C + t ** 3 * E; T = np.gradient(S, axis=0); z = at(gaussian_filter(h, .12 / D), S[:, 0], S[:, 1]) + .055 + .05 * np.sin(np.pi * t[:, 0]) + .06 * t[:, 0]
    kit.tube([(*S[i], z[i]) for i in range(0, 160, 3)], 1, scene.icing('fondant', '#8d2a1c'), radii=[.040 * (1 - .65 * i / 160) for i in range(0, 160, 3)])
    for i in range(n - 1, -1, -1):
        f = .13 + .86 * i / (n - 1); k = int(f * 159); a = math.atan2(T[k, 1], T[k, 0]); L = big * (1 - .52 * f) * q.uniform(.92, 1.08); s = 1 if i % 2 else -1; p = (*S[k], z[k] + .02 + (.05 if i % 3 == 0 else .010 * (i % 3)))
        petal(p, a + (s * (1.02 - .55 * f) if i % 3 else s * .30) + q.uniform(-.14, .14), L, L * q.uniform(.25, .29), L * q.uniform(.20, .42), q.uniform(0, 1), s * q.uniform(-.12, .12))
        if i % 2 == 0 and f < .93: floret(np.array(p) + (0, 0, .05), a - s * .5 + q.uniform(-.3, .3), .17 * (1 - .3 * f))
    petal((*S[-1], z[-1] + .02), math.atan2(T[-1, 1], T[-1, 0]), big * .42, big * .11, .06, .3)


NOTES = [('Birthday', 90, .92), ('Wedding', 30, .92), ('Christmas', -30, .98), ('Communion', -90, 1.0), ('Christening', 210, .98), ('Baby shower', 150, 1.0)]
def pan():
    """A pan's playing face: a shallow bowl beaten into the sheet, a rounded rim, and in it the notes, each a dent hammered round and pushed up again."""
    h, col, _ = bare('fondant', 'cakes'); cx, cy, R = 0, -.05, 1.86; dx, dy = GX - cx, GY - cy; r = np.hypot(dx, dy) + .010 * soft(.5, 31); btn = pill(*BUTTON) > .12; flat = gaussian_filter(h, .10 / D)
    bowl = -.42 * np.clip(1 - (r / R) ** 2, 0, 1) ** .9; rim = .10 * np.exp(-((r - R - .02) / .085) ** 2); g = flat * step(R + .3, R, r) + h * step(R, R + .3, r) + bowl + rim; g -= .004 * soft(.10, 33) * step(R, R - .2, r) * 1.2; yellow = np.zeros(GX.shape)
    for i, (_, a, k) in enumerate(NOTES + [('All', 0, 0)]):
        t = math.radians(a); ro = 1.20 if k else 0; px, py = cx + ro * math.cos(t), cy + ro * math.sin(t); hw, hh = (.60, .42) if k else (.38, .33); e = np.sqrt(((GX - px) / hw) ** 2 + ((GY - py) / hh) ** 2) + .02 * soft(.3, 50 + i)
        d = (e - 1) * min(hw, hh); g += -.050 * np.exp(-(d / .040) ** 2) + .10 * np.sqrt(np.clip(1 - np.clip(e, 0, 1) ** 2.6, 0, 1)); 
        if not k: yellow = step(.015, -.015, d)
    col = col * (1 - yellow[..., None]) + lin(ACCENT) * yellow[..., None]; return gaussian_filter(g, .012 / D), col, (cx, cy)


what, out = sys.argv[1:3]; w = int(sys.argv[3]) if len(sys.argv) > 3 else 390; n = int(sys.argv[4]) if len(sys.argv) > 4 else 16; kit.reset(37)
if what == 'chaconia':
    h, col, _ = bare('fondant'); a, b = hands.name('ropes'); L = words(h, a + b, CREAM, .55) + words(h, hands.write('ropes', 'See the cakes', BUTTON[0], BUTTON[1] - .03, 1.95, seed=3), BROWN, .35)
    sheet(h, col, 'fondant', 1); scene.ropes(L, 'fondant'); scene.put('home'); spray(h, [(2.25, -1.55), (1.3, -2.35), (-.2, -2.55), (-1.55, -1.85)])
else:
    h, col, (cx, cy) = pan(); L = words(h, hands.write('ropes', 'Cakes', 0, 3.02, 2.1, seed=1), CREAM, .55) + words(h, hands.write('ropes', 'Order a cake', BUTTON[0], BUTTON[1] - .03, 1.95, seed=3), BROWN, .35)
    for i, (s, a, k) in enumerate(NOTES + [('All', 0, 0)]): t = math.radians(a); ro = 1.20 if k else 0; L += words(h, hands.write('ropes', s, cx + ro * math.cos(t), cy + ro * math.sin(t), k or .40, seed=20 + i), BROWN, .30)
    sheet(h, col, 'fondant', 1); scene.ropes(L, 'fondant')
shoot(out, w, n); print('DONE', out)
