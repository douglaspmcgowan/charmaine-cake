"""letters.py: the six kinds of lettering on the home page.

slot PYTHON letters.py c1-loose|c2-neat|c3-chunky|c4-ropes|c5-cutouts|c6-pressed name|button|close|final|save
name, button and close are quick looks without the cake. final is 624 wide with it, for one or more styles joined by commas:
  FAR_LIMIT=100 ./far c/letters.py c1-loose,c5-cutouts final     then     ./slot PYTHON c/letters.py c1-loose,c5-cutouts save
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from common import *
import hands; from scipy.ndimage import gaussian_filter, gaussian_filter1d as blur, map_coordinates; from PIL import Image
BROWN = '#5a2413'; BX, BY = BUTTON[:2]
STYLE = {'c1-loose': ('frosting', 'loose', 1.98), 'c2-neat': ('frosting', 'neat', 1.98), 'c3-chunky': ('frosting', 'chunky', 2.0), 'c4-ropes': ('fondant', 'ropes', 1.98), 'c5-cutouts': ('fondant', None, 2.02), 'c6-pressed': ('fondant', 'pressed', 1.95)}


def rows(style):
    """The strokes: the name in cream, the button in brown."""
    k, hand, bw = STYLE[style]; a, b = hands.name(hand); return [(a + b, CREAM), (hands.write(hand, 'See the cakes', BX, BY - .03, bw, seed=3), BROWN)]
at = lambda F, x, y, o=1: map_coordinates(F, [(np.asarray(y) - Y[0]) / D, (np.asarray(x) - X[0]) / D], order=o, mode='nearest')


def lay(h, strokes, sink, melt, stiff):
    """Each stroke comes to rest on the page's ridges or on a stroke laid before it. sink: how much of its thickness is below the surface. melt: how far one stroke settles into another. stiff: how many thicknesses it takes to bend."""
    hs = gaussian_filter(h, .02 / D); top = np.full(h.shape, -9., np.float32); out = []
    for s in strokes:
        xy, r = s['xy'], s['r']; n = len(r); R = float(np.median(r)); ds = np.hypot(*np.diff(xy, axis=0).T).mean() + 1e-9; lag = int(3.0 * R / ds); z = np.zeros(n); own = []
        off = [(0, 0), (.5, 0), (-.5, 0), (0, .5), (0, -.5)]; page = np.max([at(hs, xy[:, 0] + a * R, xy[:, 1] + b * R) for a, b in off], 0); ground = .5 * page + .5 * np.mean([at(hs, xy[:, 0] + a * R, xy[:, 1] + b * R) for a, b in off], 0); old = np.max([at(top, xy[:, 0] + a * R, xy[:, 1] + b * R, 0) for a, b in off[:1] + off[1:]], 0)
        for i in range(n):                                                           # a stroke can also cross itself
            if i > lag:
                j = np.arange(0, i - lag, 2); d2 = (xy[j, 0] - xy[i, 0]) ** 2 + (xy[j, 1] - xy[i, 1]) ** 2; m = d2 < (r[j] * .8) ** 2
                if m.any(): old[i] = max(old[i], (z[j][m] + r[j][m] * .85).max())
            z[i] = ground[i] + max(0, old[i] - ground[i]) * (1 - melt) if old[i] > -5 else ground[i]
        w = stiff * R / ds; hi = z.copy()
        if n > 8:
            for _ in range(3): hi = np.maximum(blur(hi, w, mode='nearest'), z - (.25 * R))
            z = blur(hi, w * .4, mode='nearest')
        z = z + r * (1 - 2 * sink) * .85; out.append(np.c_[xy, z, r])
        for (px, py), zz, rr in list(zip(xy, z, r))[::2]:
            k = int(rr / D) + 1; cx, cy = (px - X[0]) / D, (py - Y[0]) / D; ix, iy = int(round(cx)), int(round(cy)); b = np.s_[iy - k:iy + k + 1, ix - k:ix + k + 1]; g = np.arange(-k, k + 1); d = 1 - (((g + ix - cx)[None] ** 2 + (g + iy - cy)[:, None] ** 2) * (D / rr) ** 2); top[b] = np.maximum(top[b], np.where(d > 0, zz + .85 * rr * np.sqrt(np.clip(d, 0, 1)), -9))
    return out, top
def skin(P, squash=.85, n=22, press=None):
    """The outside of one stroke, with round ends: points and faces."""
    xy, z, r = P[:, :2], P[:, 2], P[:, 3]
    if len(P) > 12: xy = blur(xy, 1.5, axis=0, mode='nearest')
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(xy, axis=0).T))]; T = np.gradient(xy, axis=0); T /= np.hypot(*T.T)[:, None] + 1e-9; N = np.c_[-T[:, 1], T[:, 0]]
    cap = np.sin(np.linspace(.12, np.pi / 2, 7)[:-1]); back = np.cos(np.linspace(.12, np.pi / 2, 7)[:-1])                       # domes at both ends
    C = np.vstack([xy[0] - T[0] * (back * r[0])[:, None], xy, xy[-1] + T[-1] * (back[::-1] * r[-1])[:, None]]); Z = np.r_[np.full(6, z[0]), z, np.full(6, z[-1])]; Rr = np.r_[cap * r[0], r, cap[::-1] * r[-1]]; M = np.vstack([np.repeat(N[:1], 6, 0), N, np.repeat(N[-1:], 6, 0)])
    a = np.linspace(0, 2 * np.pi, n, endpoint=False); u, v = np.cos(a), np.sin(a) * squash
    if press is not None: q = np.r_[np.full(6, press[0]), press, np.full(6, press[-1])][:, None]; vv = np.broadcast_to(v, (len(C), n)); lim = squash * (1 - q); k = .10; vv = lim - k * np.logaddexp(0, (lim - vv) / k); uu = u * (1 + .35 * q)                      # a fingertip leaves a slight flat and the rope spreads
    else: vv, uu = v[None], u[None]
    V = np.dstack([C[:, None, 0] + M[:, None, 0] * uu * Rr[:, None], C[:, None, 1] + M[:, None, 1] * uu * Rr[:, None], Z[:, None] + vv * Rr[:, None]]); m = len(C); i = np.arange(m * n).reshape(m, n); j = np.roll(i, -1, 1); F = [tuple(f) for f in np.stack([i[:-1], i[1:], j[1:], j[:-1]], -1).reshape(-1, 4)]; return V.reshape(-1, 3), F + [tuple(i[0]), tuple(i[-1][::-1])]
def bends(P):
    """A stroke in pieces, parted where it turns back on itself, so each piece has its own round end there."""
    xy = P[:, :2]; k = 3; n = len(P)
    if n < 20: return [P]
    A, B = xy[k:-k] - xy[:-2 * k], xy[2 * k:] - xy[k:-k]; c = (A * B).sum(1) / (np.hypot(*A.T) * np.hypot(*B.T) + 1e-12); cuts = []; i = 0
    while i < len(c):
        if c[i] < .25: j = i + int(np.argmin(c[i:i + 2 * k + 2])); cuts.append(j + k); i = j + 3 * k
        else: i += 1
    e = [0, *cuts, n - 1]; return [P[a:b + 1] for a, b in zip(e, e[1:]) if b - a > 2]
def solid(skins, m, melt=None, soft=4, name='letters'):
    V, F, k = [], [], 0
    for v, f in skins: V.append(v); F += [tuple(int(q) + k for q in g) for g in f]; k += len(v)
    me = bpy.data.meshes.new(name); me.from_pydata(np.vstack(V).tolist(), [], F); me.materials.append(m); me.shade_smooth(); o = kit.link(bpy.data.objects.new(name, me))
    if melt:
        bpy.context.view_layer.objects.active = o; r = o.modifiers.new('melt', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = melt; r.use_smooth_shade = True; f = o.modifiers.new('soft', 'SMOOTH'); f.iterations = soft
    return o
def foot(h, col, top, R, lift=.35):
    """Icing the letters push aside: the page rises a little against them, in its own colour, and dips under them."""
    from scipy.ndimage import distance_transform_edt as edt; on = top > h; d = edt(~on) * D; return np.where(on, h - .01, h + lift * R * np.clip(1 + .8 * scene.soft(.10, 41), 0, 2.2) * np.exp(-(d / (.40 * R)) ** 2))


def piped(style):
    kind, hand, _ = STYLE[style]; h, col, _ = bare(kind); fr = kind == 'frosting'
    for strokes, c in rows(style):
        R = np.median(np.concatenate([s['r'] for s in strokes])); q = np.random.default_rng(8)
        if fr:
            P, top = lay(h, strokes, .24, .30, 1.1); sk = [skin(b) for p in P for b in bends(p)]; h = foot(h, col, top, R, .10 if hand == 'chunky' else .15); solid(sk, icing2('piping', c), melt=R * .12, soft=3)
        else:
            P, top = lay(h, strokes, .13, .22, 2.2); sk = []
            for p in P: n = len(p); w = blur(q.standard_normal(n + 40), 26)[20:-20]; w = w / (w.std() + 1e-9); sk.append(skin(p, .92, 26, np.clip(.13 + .13 * w, 0, .42) if n > 30 else np.full(n, .15)))
            h = foot(h, col, top, R, .06); solid(sk, icing2('fondant', c))
    return h, col, kind
def shade(c): return lin(c) * ((.83, .815, .78) if c == CREAM else 1)                      # real icing gives back about four fifths of the light; any more and its shape burns out
def icing2(kind, c):
    m = scene.icing(kind, c); b = m.node_tree.nodes['Principled BSDF'].inputs; b['Base Color'].default_value = (*shade(c), 1); b['Subsurface Weight'].default_value = .22; b['Subsurface Scale'].default_value = .025                                # letters are thin: less light gets lost in them
    if c == BROWN: b['Subsurface Weight'].default_value = .12
    return m


def cutouts(style):
    """Letters cut from a thin sheet, laid on and patted down, so they follow what is under them."""
    h, col, _ = bare('fondant'); q = np.random.default_rng(6); d = .0042
    for pieces, c, (x0, x1, y0, y1), T in [(hands.cut("Charmaine's", 0, 3.02, 3.52) + hands.cut('Cakes', 0, 2.33, 1.95, 1), CREAM, (-1.9, 1.9, 1.95, 3.45), .062), (hands.cut('See the cakes', BX, BY - .02, 2.02, 2), BROWN, (-1.1, 1.1, BY - .3, BY + .3), .040)]:
        S, who = hands.cut_mask(pieces, x0, x1, y0, y1, d); n = lambda s: (lambda a: a / a.std())(gaussian_filter(q.standard_normal(S.shape), s / d)); S = gaussian_filter(S, .0045 / d); gx, gy = np.meshgrid(x0 + (np.arange(S.shape[1]) + .5) * d, y0 + (np.arange(S.shape[0]) + .5) * d)
        E = T * .62 * (1 + .25 * n(.09)); t = np.clip(S / E, 0, 1); prof = .34 + .66 * np.sqrt(1 - (1 - t) ** 2); thick = T * (1 + q.normal(0, .06, len(pieces)))[who] * (1 + .10 * n(.10)); z = at(gaussian_filter(h, .035 / D), gx, gy) - .004 + thick * prof
        z = np.where(S > 0, z, z - thick * .34 - .02 + np.maximum(S, -.03) * 3); keep = S > -.02
        o = mesh(np.dstack([gx, gy, z]), shade(c), icing2('fondant', c), 'cut'); me = o.data; import bmesh; b = bmesh.new(); b.from_mesh(me); b.verts.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.verts[i] for i in np.where(~keep.ravel())[0]], context='VERTS'); b.to_mesh(me); b.free()
        full = np.full(h.shape, -9.); ix, iy = (X > x0 + d) & (X < x1 - d), (Y > y0 + d) & (Y < y1 - d); full[np.ix_(iy, ix)] = map_coordinates(S, [(GY[np.ix_(iy, ix)] - y0) / d - .5, (GX[np.ix_(iy, ix)] - x0) / d - .5], order=1); h = h - .010 * np.exp(-(np.minimum(full, 0) / .025) ** 2)     # patting them down dents the sheet
    return h, col, 'fondant'


def pressed(style):
    """A rounded tool drawn through the soft sheet, then a small brush with colour run along the groove."""
    h, col, _ = bare('fondant'); h, col = h.copy(), col.copy()
    for strokes, c in rows(style):
        big = c == CREAM; R0 = np.median(np.concatenate([s['r'] for s in strokes])); paint = np.zeros(h.shape); q = np.random.default_rng(12); fib = scene.soft((.02, .10), 31); blot = scene.soft(.06, 32)
        for s in strokes:                                                            # each stroke pushes into what the last one left
            xy, r = s['xy'], s['r'] * 1.12; m = 6 * R0; ix = np.where((X > xy[:, 0].min() - m) & (X < xy[:, 0].max() + m))[0]; iy = np.where((Y > xy[:, 1].min() - m) & (Y < xy[:, 1].max() + m))[0]; B = np.s_[iy[0]:iy[-1] + 1, ix[0]:ix[-1] + 1]
            dd, i = scene.cKDTree(xy).query(np.c_[GX[B].ravel(), GY[B].ravel()]); dd = dd.reshape(GX[B].shape); rr = r[i].reshape(dd.shape); e = dd / rr; n = len(r); w = blur(q.standard_normal(n), 25, mode='nearest'); dep = (1 + .12 * w / (w.std() + 1e-9)) * (.72 + .28 * np.clip(np.minimum(np.arange(n), np.arange(n)[::-1]) / 8, 0, 1)) if n > 30 else np.full(n, .9); dep = dep[i].reshape(dd.shape)
            deep = R0 * 1.6 * dep; floor = gaussian_filter(h[B], .04 / D) - deep * np.clip(1 - (e * .97) ** 2.6, 0, 1) ** .6; T = np.gradient(xy, axis=0); T /= np.hypot(*T.T)[:, None] + 1e-9; side = (T[i, 0] * (GY[B].ravel() - xy[i, 1]) - T[i, 1] * (GX[B].ravel() - xy[i, 0])).reshape(dd.shape) / np.maximum(dd, 1e-6); lean = q.uniform(-.7, .7); push = R0 * .30 * dep * np.clip(1 + lean * side + .45 * blot[B], .1, 2) * np.exp(-((e - 1.1) / 1.25) ** 2) * (e > 1); h[B] = np.where(e < 1, np.minimum(h[B], floor), h[B] + push * (paint[B] < .3))
            paint[B] = np.maximum(paint[B], step(1.04, .74, e + .012 * fib[B] + .05 * blot[B]) * np.clip(.95 + .03 * fib[B], 0, 1))
        a = gaussian_filter(paint, .6)[..., None]; h = gaussian_filter(h, .7); col = col * (1 - a) + shade(c) * a
    return h, col, 'fondant'


MAKE = {'c5-cutouts': cutouts, 'c6-pressed': pressed}
def scene_for(style, k, cake=True):
    kit.reset(37); h, col, kind = MAKE.get(style, piped)(style); sheet(h, col, kind, k)
    if cake: scene.put('home')
if __name__ == '__main__':
    style, what, *more = sys.argv[1:]; t0 = time.time()
    if what in ('name', 'button', 'close'):
        scene_for(style, 1 if style == 'c6-pressed' else 2, False); print('built', round(time.time() - t0, 1), flush=True); shoot(f'{WORK}/{style}-{what}.png', *{'name': (390, 10, (0, .05, 1, .33)), 'button': (390, 10, (.1, .8, .9, .95)), 'close': (780, 14, (0, .06, .62, .32))}[what])
    elif what == 'final':                                                            # any number of styles, joined by commas
        for one in style.split(','): scene_for(one, 1); shoot(f'{WORK}/final-{one}.png', 624, 14); print(one, round(time.time() - t0, 1), flush=True)
    elif what == 'bands':                                                            # the name and the button alone; the cake between them comes from another hand's finished picture on the same icing
        scene_for(style, 1)
        for i, (a, b) in enumerate([(0, 430), (1060, 1350)]): shoot(f'{WORK}/band-{style}-{i}.png', 624, 24, (0, a / 1350, 1, b / 1350)); print('band', i, round(time.time() - t0, 1), flush=True)
    if what in ('final', 'save') and not os.environ.get('EXP_GPU'):
        for one in style.split(','): Image.open(f'{WORK}/final-{one}.png').convert('RGB').save(f'{OUT}/{one}.webp', quality=92)
