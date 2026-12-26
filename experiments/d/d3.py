"""d3-placed: the finished parts, set down one after another by a hand that isn't shown. Each arrives a little tilted, touches with one edge, is let down flat and pressed home; what it lands on gives and comes back. python d3.py [frames]"""
import d1; from d1 import *
from mathutils import Vector
d1.LAND, d1.PRESS = .50, []
CUSHION, CORD, BODY, STRAPS, TOP, LILY = .50, .92, 1.36, [1.72, 1.98, 1.85, 2.13], 2.44, 2.78; CORN = [1.18, 1.08, 1.60, 1.52]; LOOSE3 = [2.32, 2.24, 2.62, 2.54]; GIVE = [(BODY, .11), (LILY, .03)] + [(a, .025) for a in STRAPS]


def hand(t, land, tilt, axis, pivot, press=.05, high=HIGH, quick=.42):
    """Down from above, held a moment just clear, one edge down, then the rest, then pushed in and let go."""
    u = after(t, land - quick, quick - .07); z = (high - .16) * (1 - u) ** 2.4 + .16 * (1 - ease((t - land + .08) / .10)); z -= press * bump(t, land, .07, .16); a = tilt * (1 - ease((t - land + .04) / .13)) * (.55 + .45 * (1 - u)) if t < land + .2 else 0
    return Matrix.Translation((0, 0, z)) @ Matrix.Translation(pivot) @ Matrix.Rotation(a, 4, Vector(axis)) @ Matrix.Translation(-Vector(pivot)), t > land - quick
def set_(ps, how, dip=0):
    M, on = how
    for p in ps: p.show(on); p.o.matrix_basis = Matrix.Translation((0, 0, dip)) @ M @ p.m
def give(t, x, y):
    g = sum(d * ring_down(t, a - .02, 2.5, 7) for a, d in GIVE); return -g * np.exp(-((x * 1.35) ** 2 + (y * 1.2) ** 2) / .45) * s01((1 - np.maximum(np.abs(x), np.abs(y))) / .10), g
def draw(i, _=0):
    if not STATE: STATE['S'] = Stage()
    S = STATE['S']; t = i / FPS; nestling(S, t); S.hang.location.z = scene.BASE[2] - .42 * (1 - ease((t - CUSHION) / .32))
    sq = .10 * float(ring_down(t, CUSHION - .01, 2.6, 7)); far = t > 3.25                    # the cushion is soft: it flattens when it lands and fills out again
    for p, uv in ((S.top, S.uv), (S.bot, S.uvb)):
        V = p.V.copy()
        if not far: V *= (1 + sq * .45, 1 + sq * .45, 1 - sq); V[:, 2] += give(t, *uv)[0].ravel() * (p is S.top)
        p.verts(V)
    M, on = hand(t, CUSHION, .20, (.3, 1, 0), (-1.4, 0, 0), .0); [(p.show(on), setattr(p.o, 'matrix_basis', M @ p.m)) for p in (S.top, S.bot)]
    for p in S.dots: p.show(on); p.o.matrix_basis = Matrix.Translation((0, 0, float(give(t, np.array(p.at[0] / 1.4), np.array(p.at[1] / 1.2))[0]) - sq * p.at[2])) @ M @ p.m
    dip = -float(give(t, np.zeros(1), np.zeros(1))[1]) if not far else 0
    M, on = hand(t, CORD, .30, (1, .35, 0), (0, -1.2, .36), 0)                               # the cord is a soft ring: the side still in the air hangs a little
    near_ = np.array(S.hang.matrix_world.to_3x3().inverted() @ Vector((0, 0, 1))); near_ = near_ * 1.1 * float(1 - ease((t - CORD + .28) / .16))     # held towards the reader until it is over the cushion, so the page doesn't hide it
    for r in S.rope:
        P = r.P[:, :3].copy(); air = 1 - ease((t - CORD + .06) / .12); air = float(air)
        if air > 0: lag = np.sin(np.arctan2(P[:, 1], P[:, 0]) * 2 + .6); P[:, 2] += air * (.16 * lag - .10 * (P[:, 0] / 1.4) ** 2); P[:, :2] *= 1 + .05 * air
        r.points(P + near_); r.show(on); r.o.matrix_basis = M @ r.m
    for c, a in zip(S.corner, CORN): p = c[0].at; set_(c, hand(t, a, .35, (-p[1], p[0], 0), tuple(p), .05))
    set_([S.ring, S.navy] + [a['ruby'] for a in S.arms], hand(t, BODY, .19, (1, -.5, 0), (.25, .6, 0), .05)); order = [0, 2, 1, 3]
    for q, a in enumerate(S.arms):
        th = .55 + q * PI / 2; c, n = math.cos(th), math.sin(th); b = STRAPS[q]; set_(a['tubes'] + a['pearls'], hand(t, b, -.30, (n, -c, 0), (.6 * c, .6 * n, .1), .03))
        b = 2.30 + .10 * [0, 3, 2, 1][q]; th += PI / 4; ps = [a['fleur']] + [x for tb, bs in a['side'] for x in [tb] + bs]; M, on = hand(t, b, 0, (0, 0, 1), (0, 0, 0), 0); z = M.translation.z; out = .35 * min(1, z / .16); set_(ps, (Matrix.Translation((out * math.sin(th), -out * math.cos(th), 0)) @ M, on))
    set_([S.cap], hand(t, TOP, 0, (0, 1, 0), (0, 0, 1.2), .03)); set_([S.crest], hand(t, LILY, .30, (0, 1, 0), (0, 0, 1.25), .035))
    for i_, (p, a) in enumerate(zip(S.loose, LOOSE3)): set_([p], hand(t, a, .7 * (-1) ** i_, (1, .4, 0), tuple(p.at), .02))
    m = S.gm.copy(); m.translation.z += dip; S.g.matrix_basis = m
    bpy.context.view_layer.update()
if __name__ == '__main__':
    a = sys.argv[1:]; clip('d3-placed', NF, draw, FPS, only=[int(q) for q in a[0].split(',')] if a else None)
