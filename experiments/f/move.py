"""move.py: what the three page changes share: the one cake that lifts out of the icing and floats off, the print it leaves, and words appearing along the line the nozzle takes."""
import sys, os, math; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H_, '..'), H_]
import common as c, numpy as np, bpy, scene, kit
from mathutils import Matrix, Vector
from scipy.ndimage import gaussian_filter, distance_transform_edt, map_coordinates
from scene import D, X, Y, GX, GY, lin, step, soft, BUTTON, CREAM, ACCENT, BASE, TIP
BW, BD, BH = 1.85, 1.60, .07                                                     # the board under the cake, in the cake's own units
S0, S1 = .6237, .6010; AZ = math.radians(34)                                    # its size on the two pages, and the way it faces


def rhythm(t, keys):
    """A hand's timing: values at chosen seconds, joined without corners (monotone cubic, so it never swings past)."""
    from scipy.interpolate import PchipInterpolator; a, b = zip(*keys); return float(PchipInterpolator(a, b)(np.clip(t, a[0], a[-1])))


class Cake:
    """Where the cake is at each second. Lifted along its own upright, one corner coming free first, then left to drift to its place on the gallery page, turning."""
    def __init__(o, up=((0, 0), (.10, 0), (.18, -.025), (.36, .015), (.58, .16), (.82, .46), (1.08, .60), (1.6, .42), (2.2, .10), (2.75, 0), (3, 0)), go=((0, 0), (.6, 0), (1.1, .22), (1.7, .68), (2.3, .94), (2.8, 1), (3, 1)),
                 peel=((0, 0), (.12, 0), (.22, -.4), (.45, 5.5), (.72, 6.), (1.05, 1.5), (1.4, -1.2), (1.9, .5), (2.4, 0), (3, 0)), turn=((0, 0), (.6, 0), (1.2, 2.5), (2.0, 8), (2.6, 11), (3, 12)), clear=.35):
        o.up, o.go, o.peel, o.turn, o.clear = up, go, peel, turn, clear
    def at(o, t, sink=0.):
        g = rhythm(t, o.go); tip = TIP + (24 - TIP) * g; s = S0 + (S1 - S0) * g; a = Vector((0, BASE[1], BASE[2])).lerp(Vector((0, -.8628, .8213 + o.clear)), g); u = rhythm(t, o.up); r = math.radians(-90 + tip); n = Vector((0, -math.sin(r), math.cos(r))); a = a + n * u + Vector((0, 0, .5 * max(u, 0)))
        p = math.radians(rhythm(t, o.peel)); axis = Vector((.75, .66, 0)).normalized()  # it tips over the corner that sticks longest
        return Matrix.Translation(a) @ Matrix.Rotation(r, 4, 'X') @ Matrix.Rotation(AZ + math.radians(rhythm(t, o.turn)), 4, 'Z') @ Matrix.Rotation(p, 4, axis) @ Matrix.Scale(s, 4) @ Matrix.Translation((0, 0, sink))
    def put(o, t, sink=0.):
        """Build the cake there. The board starts a little lower in the icing than the cake's foot, and is drawn up against it as the icing lets go."""
        had = set(bpy.context.scene.objects); scene.cake(0, at=(0, .10, 1.25)); e = [q for q in bpy.context.scene.objects if q not in had and q.name.startswith('hang')][0]; e.matrix_world = o.at(t)
        for q in bpy.context.scene.objects:
            if q not in had and q.type in ('MESH', 'CURVE') and q.data.materials and q.data.materials[0].name.startswith('board') and sink: q.location.z += sink
        bpy.context.view_layer.update()


def buried(t): return rhythm(t, ((0, -.6), (.10, -.4), (.18, -.15), (.36, -.06), (.62, 0), (3, 0)))   # how far the board is still down in the icing, below the cake's foot
def slab(M, z=0.):
    """The board's upper face (or z below it) as a height over the page: height, and how far inside the board's outline each point is (cake units, negative outside)."""
    R = np.array(M); n = R[:3, 2] / np.linalg.norm(R[:3, 2]); o = (R @ np.array([0, 0, z, 1]))[:3]; zz = o[2] - (n[0] * (GX - o[0]) + n[1] * (GY - o[1])) / n[2]; I = np.linalg.inv(R); lx = I[0, 0] * GX + I[0, 1] * GY + I[0, 2] * zz + I[0, 3]; ly = I[1, 0] * GX + I[1, 1] * GY + I[1, 2] * zz + I[1, 3]
    return zz, np.minimum(BW - np.abs(lx), BD - np.abs(ly))


class Words:
    """Letters laid by scene.pipe on a finished surface, then shown as far as the nozzle has got, with the drop that is just leaving it."""
    def __init__(o, h, col, text, size, x, y, c_, fat, seed=0, sink=.52):
        P = []; z = np.zeros(h.shape, np.float32); h1, c1, w = scene.pipe(h, col, z, text, size, x, y, c_, fat, P, .1, 1., sink, seed); on = w > 0; d, near = distance_transform_edt(~on, return_indices=True); foot = d * D < size * .16
        o.when = np.where(foot, w[tuple(near)], 9.); o.dh = np.where(foot, np.maximum(h1 - h, 0), 0) * step(size * .16, size * .10, d * D); o.m = np.where(foot, 1, 0)[..., None] * np.clip(np.abs(c1 - col).max(-1, keepdims=True) * 0 + step(1.6, .2, d)[..., None], 0, 1); o.c = lin(c_); S = scene.pen(text, size, x, y); T = sum(len(s) for s in S); done = 0; o.way = []
        for s, (W, _, _) in zip(S, P): o.way.append((.1 + .9 * done / T, .1 + .9 * (done + len(s)) / T, W)); done += len(s)
    def lay(o, h, col, p):
        """p: share of the words written."""
        if p <= 0: return h, col
        t = .1 + .9 * p; b = step(-.0005, .003, t - o.when) if p < 1 else (o.when < 2) * 1.; H = h + o.dh * b; C = col + (o.c - col) * o.m * b[..., None]
        if p < 1:
            for a, z, W in o.way:
                if a <= t < z:
                    x, y, zz, R = W[int((t - a) / (z - a) * (len(W) - 1))]; R *= 1.22; r = np.hypot(GX - x, GY - y) / R; v = np.where(r < 1, zz + R * .25 + R * np.sqrt(np.clip(1 - r ** 2, 0, 1)), -9); q = v > H; H = np.where(q, v, H); C = np.where(q[..., None], o.c, C)
        return H, C


def pages(name, n, draw, fps, a):
    """look: a strip of small quick frames. all: the film itself, a bit at a time."""
    if a and a[0] == 'look':
        F = [int(q) for q in a[1].split(',')]; w = int(a[2]) if len(a) > 2 else 208; d = f'{name}-look{w}'; c.clip(d, n, draw, fps, w=w, samples=4, only=F, budget=95); F = [i for i in F if os.path.exists(f'{c.WORK}/{d}/{i:03d}.png')]; c.contact(d, F, f'{c.WORK}/{name}-look.png'); print('looked', F)
    else: c.clip(name, n, draw, fps)
