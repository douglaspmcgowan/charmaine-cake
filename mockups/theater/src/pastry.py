"""Pastry school: outlines, over-piping, sugar flowers, the studio, and the knife.

Z is up and the camera looks from -Y with a big softbox at upper left.
"""
import sys, os, math, fcntl
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from mathutils import Matrix

PINK, CREAM, BUTTER, PIST = "#f08ea2", "#fff0db", "#f9d67c", "#b4c98e"
M = {}
FONT = os.environ.get("CK_FONT", "Pacifico.ttf")


def ic(c, **k):
    """piping icing"""
    return mat(c, **{**dict(rough=.46, sss=.5, scale=.08, bump=.10, bscale=14, spec=.40), **k})


def materials():
    M.clear()
    M.update(pink=ic(PINK), rose=ic("#df5c78"), blush=ic("#f7b9c1"), cream=ic(CREAM), butter=ic(BUTTER), pist=ic(PIST), leaf=ic("#8fae62"), red=ic("#b80a24", rough=.3))
    for k, c in dict(pink="#f3a0ae", blush="#f9c9cd", cream=CREAM, butter="#fae09a", pist="#c3d3a0").items(): M["w" + k] = ic(c, bump=.06, bscale=5, rough=.42)
    c = mat("#a00012", rough=.08, sss=.30, scale=.10, coat=1); c.node_tree.nodes["Principled BSDF"].inputs["Coat Roughness"].default_value = .03
    M["cherry"] = c
    M["stem"] = mat("#5d7a26", rough=.5, sss=.1)
    M["ribbon"] = mat("#bd0720", rough=.34, sss=.05, scale=.03, sheen=.4)
    p = mat("#f7efe6", rough=.16, sss=.1, scale=.03, coat=.8); p.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = .6
    M["pearl"] = p
    M["milk"] = mat("#fff6ee", rough=.12, sss=.5, scale=.12, coat=.6)


HOLD = {"f": None, "t": 0}


def locked():
    """render under the shared lock; quick images share one turn of up to 60 seconds"""
    import time
    if not HOLD["f"]: HOLD["f"] = open(os.environ.get("CK_LOCK", "/tmp/ck.lock"), "a"); fcntl.flock(HOLD["f"], fcntl.LOCK_EX); HOLD["t"] = time.time()
    t = time.time(); bpy.ops.render.render(write_still=True); now = time.time(); print("shot", bpy.context.scene.render.filepath.split("/")[-1], round(now - t, 1), flush=True)
    if now + (now - t) + 4 - HOLD["t"] > 50: HOLD["f"].close(); HOLD["f"] = None


# ---------- outlines ----------
class Outline:
    """closed counter-clockwise curve with arc-length lookup; everything is piped along one"""
    def __init__(s, xy):
        xy = np.asarray(xy, float)
        c = np.vstack([xy, xy[:1]]); d = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]
        s.L = d[-1]; s.n = n = 1440; u = np.linspace(0, s.L, n, endpoint=False)
        s.P = np.c_[np.interp(u, d, c[:, 0]), np.interp(u, d, c[:, 1])]
        t = ndi.gaussian_filter1d(np.roll(s.P, -1, 0) - np.roll(s.P, 1, 0), 6, axis=0, mode="wrap")
        s.T = t / np.linalg.norm(t, axis=1, keepdims=True); s.N = np.c_[s.T[:, 1], -s.T[:, 0]]

    def at(s, d):
        u = np.asarray(d, float) / s.L * s.n; i = np.floor(u).astype(int); f = (u - i)[..., None]
        g = lambda A: A[i % s.n] * (1 - f) + A[(i + 1) % s.n] * f
        return g(s.P), g(s.T), g(s.N)

    def wall(s, d, z, w):
        """arc length, height, distance out of the wall -> xyz"""
        p, t, n = s.at(d)
        return np.c_[p + n * np.asarray(w)[..., None], np.broadcast_to(z, len(p))]

    def frame(s, d, z, w=0, on="wall", spin=0, scale=1, tilt=0):
        """matrix that stands a kit part on the wall or on the top"""
        p, t, n = (a[0] for a in s.at(np.array([d])))
        T, U, N = Vector((*t, 0)), Vector((0, 0, 1)), Vector((*n, 0))
        x, y, k = (T, U, N) if on == "wall" else (T, -N, U)
        m = Matrix((x, y, k)).transposed().to_4x4(); m.translation = Vector((*(p + n * w), z))
        return m @ Matrix.Rotation(tilt, 4, "X") @ Matrix.Rotation(spin, 4, "Z") @ (Matrix.Diagonal((*scale, 1)) if isinstance(scale, tuple) else Matrix.Scale(scale, 4))


def circle(R):
    a = np.linspace(0, 2 * np.pi, 720, endpoint=False) - np.pi / 2
    return Outline(np.c_[R * np.cos(a), R * np.sin(a)])


def heart(R):
    t = np.linspace(0, 2 * np.pi, 1440, endpoint=False)
    x = 16 * np.sin(t) ** 3; y = 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)
    p = Outline(np.c_[-x, y + 2] / 16 * R).P
    for k in (0, 1): p[:, k] = ndi.gaussian_filter1d(p[:, k], 24, mode="wrap")
    return Outline(p)


def place(o, m):
    for x in (o if isinstance(o, (list, tuple)) else [o]):
        c = x.copy(); c.hide_render = False; c.matrix_world = m; bpy.context.scene.collection.objects.link(c)


def hide(o):
    """keep a master part out of the picture; place() makes the visible copies"""
    for x in (o if isinstance(o, (list, tuple)) else [o]): x.hide_render = True
    return o


def at(x, y, z, a=0, tilt=0): return Matrix.Translation((x, y, z)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(tilt, 4, "X")


# ---------- structure ----------
def body(out, z0, h, m, edge=.09, seed=0, rough=.0035):
    q = np.linspace(0, np.pi / 2, 10)
    prof = np.array([(0, z) for z in np.linspace(z0, z0 + h - edge, 60)] + [(edge * (1 - np.cos(a)), z0 + h - edge + edge * np.sin(a)) for a in q[1:]])
    n = 480; d = np.linspace(0, out.L, n, endpoint=False)
    nz = ndi.zoom(noise(512, 9, seed, aniso=(3.0, .6)), (len(prof) / 512, n / 512), order=1, mode="wrap")
    P, T, N = out.at(d); w = -prof[:, :1] + rough * nz * np.clip(1 - prof[:, :1] / edge, 0, 1)
    v = np.concatenate([P[None] + N[None] * w[..., None], np.broadcast_to(prof[:, None, 1:], (len(prof), n, 1))], -1).reshape(-1, 3)
    last = v[-n:]; c = last.mean(0); g = c + (last - c)[None] * np.linspace(1, .001, 16)[1:, None, None]
    v = np.vstack([v, g.reshape(-1, 3)]); r = len(prof) + 15
    i = np.arange(r - 1)[:, None] * n; j = np.arange(n); k = (j + 1) % n
    mesh("body", v, np.stack([i + j, i + k, i + n + k, i + n + j], -1).reshape(-1, 4), m)


def border(out, z, m, L=.42, R=.20, w=0, on="top", flip=False, lobes=8, phase=0, jitter=.012, gap=.80, tilt=0):
    """row of shells all the way round"""
    n = max(3, round(out.L / (L * gap))); step = out.L / n
    ms = [hide(shell(m, L=L, R=R, lobes=lobes, seed=k)) for k in range(3)]; rng = np.random.default_rng(abs(int(z * 100)) + n)
    for i in range(n): place(ms[i % 3], out.frame((i + phase) * step, z, w, on, (math.pi if flip else 0) + rng.normal(0, jitter), 1 + rng.normal(0, jitter), tilt))


def dots(out, z, m, r, gap=1.0, w=0):
    n = round(out.L / (2 * r * gap)); b = hide(ball(m, r, 20))
    for i in range(n): place(b, out.frame(i * out.L / n, z, w))


def ring(out, part, n, z, w=0, phase=0, on="wall", spin=0, dspin=0, scale=1, every=1, skip=None):
    """n copies of a part (or of several, in turn) spaced round the cake"""
    P = part if isinstance(part, list) and part and isinstance(part[0], (list, tuple)) else [part]
    for i in range(n):
        if i % every: continue
        place(P[i % len(P)], out.frame((i + phase) * out.L / n, z, w, on, spin + dspin * i, scale))


def rope_ring(out, z, m, r=.06, pitch=.26, w=.02):
    x = np.linspace(0, out.L, 2600); a = 2 * np.pi * np.round(out.L / pitch) * x / out.L
    for ph in (0, np.pi): sweep(out.wall(x, z + r * .9 * np.sin(a + ph), w + r * .9 * np.cos(a + ph)), r, 5, .4, m=m, name="rope")


def swag_curve(out, i, n, z, drop, N=140, phase=0):
    t = np.linspace(0, 1, N); return (i + phase + t) * out.L / n, z - drop * (1 - np.abs(2 * t - 1) ** 2.1), t


def strings(out, n, z, drop, m, r=.018, w=.03, phase=0):
    for i in range(n):
        d, zz, t = swag_curve(out, i, n, z, drop, phase=phase)
        sweep(out.wall(d, zz, w + r + .03 * np.sin(np.pi * t)), r, m=m, seg=12, name="string")


def garland(out, n, z, drop, m, r=.10, w=.0, phase=0, lobes=7, waves=11):
    """fat zigzag scallop from a star tip"""
    for i in range(n):
        d, zz, t = swag_curve(out, i, n, z, drop, N=360, phase=phase); a = 2 * np.pi * waves * t
        rr = r * (.45 + .55 * np.sin(np.pi * t) ** .8)
        sweep(out.wall(d + rr * .5 * np.cos(a), zz + rr * .55 * np.sin(a), w + rr * (.75 + .25 * np.cos(a))), rr * .72, lobes, .42, seg=lobes * 9, m=m, name="garland", wobble=.01, seed=i)


def ruffle(out, m, d, z, wid, flare=.55, lam=.16, amp=.42, w=.02, seed=0, thick=.014, closed=False, Q=8):
    """petal-tip ruffle: attached along (d, z), skirt falls and ripples outward"""
    d = np.asarray(d, float); N = len(d)
    wid = np.broadcast_to(np.asarray(wid, float), (N,)); z = np.broadcast_to(np.asarray(z, float), (N,))
    rng = np.random.default_rng(seed)
    nz = ndi.gaussian_filter1d(rng.standard_normal(N), N / 60, mode="wrap" if closed else "nearest"); nz /= nz.std() + 1e-9
    arc = np.r_[0, np.cumsum(np.hypot(np.diff(d), np.diff(z)))]
    if closed: lam = out.L / round(out.L / lam)
    ph = 2 * np.pi * arc / lam + (.7 * nz if closed else .7 * nz * (np.minimum(np.arange(N), np.arange(N)[::-1]) / 20).clip(0, 1))
    q = np.linspace(0, 1, Q)[None]; A = amp * (1 + .15 * np.roll(nz, 7))[:, None]
    fold = np.sin(ph)[:, None]; curl = np.sin(2 * ph)[:, None]
    zz = z[:, None] - wid[:, None] * q * (.92 + .10 * fold * q)
    ww = w + wid[:, None] * (flare * q ** 1.3 + A * q ** 1.2 * fold * .75)
    dd = d[:, None] - lam * .30 * q ** 1.3 * curl
    return sheet(out.wall(dd.ravel(), zz.ravel(), ww.ravel()).reshape(N, Q, 3), m, thick, "ruffle", closed)


def swag_ruffles(out, n, z, drop, m, wid=.2, phase=0, seed=0, w=.02, lam=.13, **k):
    for i in range(n):
        d, zz, t = swag_curve(out, i, n, z, drop, N=240, phase=phase)
        ruffle(out, m, d, zz, wid * (.45 + .55 * np.sin(np.pi * t) ** .7), seed=seed + i, w=w, lam=lam, **k)


def ring_ruffle(out, z, m, wid, seed=0, lam=.18, **k):
    N = int(out.L / lam * 18); ruffle(out, m, np.linspace(0, out.L, N, endpoint=False), z, wid, seed=seed, lam=lam, closed=True, **k)


def lattice(out, z0, z1, m, r=.011, cell=.15, w=.012):
    """string-work net round a band"""
    n = round(out.L / cell); st = out.L / n; h = z1 - z0; t = np.linspace(0, 1, 14); k = max(1, round(h / cell))
    for s_, ww in ((1, w), (-1, w + r * 1.3)):
        for i in range(n): sweep(out.wall(i * st + s_ * t * k * st, z0 + h * t, np.full(14, ww + r * .5)), r, m=m, seg=8, name="net")


def curtain(out, n, z, drop, length, m, r=.0085, gap=.045, w=.0, phase=0):
    """extension work: hair-fine strings from a scallop down to a bridge"""
    t = np.linspace(0, 1, 16); s = hide(sweep(np.c_[0 * t, -t, .10 * t ** 1.5 + .012], r, m=m, seg=8, name="hair")); k = round(out.L / gap)
    for i in range(k):
        d = i * out.L / k; u = (d * n / out.L - phase) % 1; top = z - drop * (1 - abs(2 * u - 1) ** 2.1)
        place(s, out.frame(d, top, w, scale=(1, top - (z - length), 1)))


def scroll(m, s=1.0, hand=1, lobes=6, r=.055):
    """C scroll with a curled head, tapering tail; local wall space"""
    t = np.linspace(0, 1, 170); a = 3.6 * np.pi * (1 - t) ** 1.5; rr = .05 + .42 * t ** 1.4
    p = np.c_[rr * np.cos(a) - .47, rr * np.sin(a), 0 * t]
    R_ = r * np.interp(t, [0, .05, .35, .8, 1], [.5, .95, 1, .55, .06])
    p[:, 2] = R_ * .7 + .05 * (1 - t) ** 3; p[:, 0] *= hand
    return hide(sweep(p * s, R_ * s, lobes, .42, m=m, name="scroll", wobble=.006))


def fleur(m, s=1.0):
    """three shells pulled to one point"""
    o = []
    for a, l in ((0, 1.0), (.80, .74), (-.80, .74)):
        x = shell(m, L=.46 * s * l, R=.072 * s, lobes=6); x.data.transform(Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "Z") @ Matrix.Translation((.30 * s * l, 0, 0))); o.append(x)
    return hide(o)


def heart_plaque(m, bead, s=.3):
    """glossy heart cameo with a pearl edge"""
    c = heart(s * .92); n = 260; g = np.linspace(-s * 1.25, s * 1.25, n); X, Y = np.meshgrid(g, -g)
    from PIL import Image, ImageDraw
    im = Image.new('L', (n, n)); ImageDraw.Draw(im).polygon([((x / s / 1.25 + 1) / 2 * n, (1 - y / s / 1.25) / 2 * n) for x, y in c.P], fill=255); a = np.asarray(im) / 255.
    h, cut = puff(a, g[1] - g[0], s * .55, s * .26, 1.5, 2.2)
    o = [field(h, g[1] - g[0], m, cut=ndi.binary_dilation(cut), name="plaque")]
    c = heart(s); k = round(c.L / (s * .17)); P = c.at(np.arange(k) * c.L / k)[0]
    for p in P: b = ball(bead, s * .085, 16); b.data.transform(Matrix.Translation((*p, s * .06))); o.append(b)
    return hide(o)


def bow(m, s=1.0, tails=True):
    """satin ribbon bow in local wall space (x right, y up, z out)"""
    o = []
    for k in (-1, 1):
        p = spline([(0, 0, .10), (k * .22, .16, .20), (k * .52, .30, .24), (k * .74, .16, .20), (k * .66, -.06, .12), (k * .34, -.09, .10), (0, 0, .12)], 90)
        t = np.linspace(0, 1, 90); side = np.c_[.10 * k * np.ones(90), -.35 * np.cos(np.pi * t), np.ones(90)]
        o.append(ribbon(p * s, .30 * (np.sin(np.pi * t) ** .55 * .85 + .22) * s, side, m, thick=.018 * s, cup=.16, name="loop"))
        if tails:
            p = spline([(0, 0, .08), (k * .14, -.24, .14), (k * .30, -.52, .08), (k * .34, -.80, .13), (k * .46, -1.05, .07)], 70); t = np.linspace(0, 1, 70)
            o.append(ribbon(p * s, (.10 + .13 * t) * s, np.c_[np.ones(70), np.full(70, .35 * k), .5 * np.sin(5 * t + k)], m, thick=.016 * s, cup=.10, name="tail"))
    p = spline([(0, .13, .10), (0, .10, .24), (0, 0, .28), (0, -.10, .24), (0, -.13, .10)], 40)
    o.append(ribbon(p * s, .19 * s, [1, 0, 0], m, thick=.03 * s, cup=-.12, name="knot"))
    return hide(o)


def rose(ms, s=.3, seed=0, layers=((3, .15, .70, .10), (4, .40, .60, .42), (5, .64, .54, .75), (6, .90, .42, 1.15))):
    """petal-tip rose: a tight bud wrapped in cupped petals, each with a thin curled lip"""
    rng = np.random.default_rng(seed); o = [lathe([(.001, .60), (.05, .57), (.09, .45), (.12, .2), (.10, 0)], ms[0], 24, "bud")]
    for k, (n, R_, H, lean) in enumerate(layers):
        for i in range(n):
            a0 = i * 2 * np.pi / n + k * .7 + rng.normal(0, .08); half = np.pi / n * 1.5
            u, q = np.meshgrid(np.linspace(-1, 1, 15), np.linspace(0, 1, 11), indexing="ij")
            e = np.sqrt(np.clip(1 - np.abs(u) ** 2.6, 0, 1)); a = a0 + u * half
            h = H * q * (.45 + .55 * e) * (1 + rng.normal(0, .03)) + .02
            r = .10 + (R_ - .10) * (q ** (1.0 if k else .5)) * (.86 + .14 * e) + lean * .16 * np.clip(q - .62, 0, 1) ** 1.4 * 2.6 + .035 * u * (1 if k % 2 else -1)
            h -= lean * .26 * np.clip(q - .72, 0, 1) ** 1.5 * 2.6
            o.append(sheet(np.stack([r * np.cos(a), r * np.sin(a), h], -1), ms[min(k, len(ms) - 1)], .022, "petal"))
    for x in o: x.data.transform(Matrix.Scale(s, 4)); [setattr(md, "thickness", .022 * s) for md in x.modifiers if md.type == "SOLIDIFY"]
    return hide(o)


def leaf(m, s=.3):
    """leaf tip: ruffled, creased and pulled to a point (+X)"""
    t, q = np.meshgrid(np.linspace(0, 1, 40), np.linspace(-1, 1, 9), indexing="ij")
    w = .30 * np.sin(np.pi * t ** .7) ** .8 * (1 - t * .25); z = .10 + .22 * t * (1 - t) * 2 + .16 * np.abs(q) * w / .3 + .03 * np.sin(t * 26) * np.abs(q)
    return hide(sheet(np.stack([t, q * w, z], -1) * s, m, .05 * s, "leaf"))


def flower(m, c, s=.12):
    """five petal drop flower with a pearl"""
    o = []
    for i in range(5):
        u, q = np.meshgrid(np.linspace(-1, 1, 9), np.linspace(0, 1, 7), indexing="ij"); a = i * 2 * np.pi / 5 + u * .60 * (1 - .15 * q)
        r = .10 + .9 * q * np.sqrt(np.clip(1 - .55 * np.abs(u) ** 2.5, 0, 1)); o.append(sheet(np.stack([r * np.cos(a), r * np.sin(a), .10 + .28 * q ** 1.5 + .12 * np.abs(u) * q], -1) * s, m, .06 * s, "petal"))
    b = ball(c, .2 * s, 16); b.data.transform(Matrix.Translation((0, 0, .22 * s))); return hide(o + [b])


def text_puff(txt, font, width, m, H=.07, px=900):
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(font, 260); b = f.getbbox(txt); im = Image.new("L", (b[2] - b[0] + 120, b[3] - b[1] + 120))
    ImageDraw.Draw(im).text((60 - b[0], 60 - b[1]), txt, 255, f); im = im.resize((px, round(px * im.height / im.width)), Image.LANCZOS)
    a = np.asarray(im) / 255.; cell = width / px; d = ndi.distance_transform_edt(a > .5) * cell
    h, cut = puff(a, cell, np.percentile(d[d > 0], 97), H, soft=1.2)
    return field(h, cell, m, cut=ndi.binary_dilation(cut), name="text")


def stand(z, R, m, foot=True):
    """milk glass cake stand, plate top at z"""
    pr = [(.01, z), (R * .90, z), (R * .955, z + .02), (R * .985, z + .08), (R, z + .07), (R, z - .02), (R * .97, z - .10), (R * .80, z - .13), (R * .30, z - .17)]
    if foot: pr += [(R * .17, z - .24), (R * .11, z - .38), (R * .10, z - .50), (R * .15, z - .58), (R * .13, z - .64), (R * .20, z - .74), (R * .42, z - .86), (R * .46, z - .90), (R * .46, z - .94), (.01, z - .94)]
    else: pr += [(.01, z - .17)]
    p = np.array(pr); o = lathe(np.vstack([p[:1], spline(p[1:], 160)]), m, 256, "stand"); o["keep"] = 1
    n = round(2 * np.pi * R / .26)
    for i in range(n):   # beaded rim
        b = ball(m, .062, 16); b["keep"] = 1; a = i * 2 * np.pi / n; b.location = (R * 1.005 * math.cos(a), R * 1.005 * math.sin(a), z + .03)


# ---------- the knife ----------
def knife(tiers, direction, angle, apex=.30, fillings=("#fff1da", "#c9243f")):
    """Cut a wedge out of everything on the cake. Shader clip on every material, plus real
    sponge faces. Returns the wedge objects, to be moved together."""
    a0, half = math.radians(direction - 90), math.radians(angle / 2); D = np.array([math.cos(a0), math.sin(a0)]); A = D * apex
    nr = [np.array([math.cos(a0 + s * (half - math.pi / 2)), math.sin(a0 + s * (half - math.pi / 2))]) for s in (1, -1)]  # inward pointing... towards the wedge axis
    hold = bpy.data.objects.new("wedge", None); bpy.context.scene.collection.objects.link(hold)

    import bmesh
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); sc = bpy.context.scene.collection
    planes = [(Vector((*A, 0)), Vector((*v, 0))) for v in nr]; inner = {}

    def lined(m):
        """same icing, but where a cut could not be capped the hollow shows as icing too"""
        if m.name in inner: return inner[m.name]
        c = m.copy(); n, l = c.node_tree.nodes, c.node_tree.links; p = n["Principled BSDF"]; o = next(x for x in n if x.type == "OUTPUT_MATERIAL")
        e = n.new("ShaderNodeEmission"); e.inputs[0].default_value = p.inputs["Base Color"].default_value; e.inputs[1].default_value = .62
        g = n.new("ShaderNodeNewGeometry"); x = n.new("ShaderNodeMixShader"); l.new(g.outputs["Backfacing"], x.inputs[0]); l.new(p.outputs[0], x.inputs[1]); l.new(e.outputs[0], x.inputs[2]); l.new(x.outputs[0], o.inputs["Surface"])
        inner[m.name] = c; return c

    def piece(src, cuts, m, solid, parent):
        """cuts: [(plane, keep side)]; cut icing is closed so it reads solid"""
        bm = src.copy()
        for (co, no), side in cuts:
            r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, clear_inner=side > 0, clear_outer=side < 0, dist=1e-5)
            if solid:
                e = [x for x in r["geom_cut"] if isinstance(x, bmesh.types.BMEdge)]
                if e:
                    n = len(bm.faces); bmesh.ops.edgenet_fill(bm, edges=e); bm.faces.ensure_lookup_table()
                    for f in bm.faces[n:]: f.smooth = False
        if len(bm.faces):
            me = bpy.data.meshes.new("cut"); bm.to_mesh(me); me.materials.append(m); o = bpy.data.objects.new("cut", me); sc.objects.link(o); o.parent = parent
        bm.free()
    for o in [x for x in bpy.context.scene.objects if x.type == "MESH" and not x.hide_render and "keep" not in x]:
        W = np.array(o.matrix_world); bb = np.array(o.bound_box) @ W[:3, :3].T + W[:3, 3]; c = bb.mean(0); rad = np.linalg.norm(bb - c, axis=1).max() + .03
        sd = [(c[:2] - A) @ v for v in nr]
        if min(sd) < -rad: continue                                   # clear of the slice
        if min(sd) > rad: o.parent = hold; continue                   # wholly in the slice
        ev = o.evaluated_get(dg); me = ev.to_mesh(); bm = bmesh.new(); bm.from_mesh(me); bm.transform(o.matrix_world); ev.to_mesh_clear()
        m = lined(o.data.materials[0]); solid = o.name.split(".")[0] not in ("body", "core")
        piece(bm, [(planes[0], 1), (planes[1], 1)], m, solid, hold); piece(bm, [(planes[0], -1)], m, solid, None); piece(bm, [(planes[0], 1), (planes[1], -1)], m, solid, None)
        bm.free(); bpy.data.objects.remove(o)
    # sponge faces
    cell = .011
    for si, s in enumerate((1, -1)):
        u = np.array([math.cos(a0 + s * half), math.sin(a0 + s * half)]); inw = nr[si]
        for ti, (out, z0, h, sp) in enumerate(tiers):
            rr = np.linspace(0, 6, 3000); inside = np.array([np.hypot(*(A + u * r)) for r in rr])
            ang = np.arctan2(*(A + u[None] * rr[:, None]).T[::-1]); R_ = np.interp(ang % (2 * np.pi), *(lambda q: (np.sort(q), np.hypot(*out.P.T)[np.argsort(q)]))(np.arctan2(out.P[:, 1], out.P[:, 0]) % (2 * np.pi)))
            L = rr[inside < R_][-1] - .002
            nx, nz = int(L / cell), int(h / cell); X = (np.arange(nx) + .5) * L / nx; Z = z0 + (np.arange(nz) + .5) * h / nz
            nl = max(1, round(h / .36)); lh = (h - .075) / nl; X2, Z2 = np.meshgrid(X, Z)
            wv = .014 * np.interp(X, np.linspace(0, L, 20), np.random.default_rng(ti * 7 + si).standard_normal(20))
            f = ((Z2 + wv - z0) / lh); k = np.floor(f); f = (f - k) * lh
            fil = (f > lh - .105) & (k < nl - 1) | (k >= nl); jam = fil & (f < lh - .072) & (k < nl - 1); coat = (L - X2 < .07) | fil
            d1 = worley(max(nx, nz), max(nx, nz) ** 2 // 90, ti + 3)[0]; d1 = d1[:nz, :nx]
            d2 = worley(max(nx, nz), max(nx, nz) ** 2 // 18, ti + 13)[0]; d2 = d2[:nz, :nx]
            pit = np.clip(1 - d1 / 4.6, 0, 1) ** 1.2 * .030 * (noise(max(nx, nz), 14, ti)[:nz, :nx] > -.1) + np.clip(1 - d2 / 2.3, 0, 1) * .010
            soft = ndi.gaussian_filter(coat.astype(float), 1.2); hgt = -pit * (1 - soft) + .012 * soft + .005 * noise(max(nx, nz), 40, ti + 9)[:nz, :nx] * (1 - soft)
            base = np.array(lin(sp)); C = base * (1 - .30 * np.clip(pit / .03, 0, 1))[..., None] * (1 + .05 * noise(max(nx, nz), 60, 5)[:nz, :nx])[..., None]
            C = np.where(coat[..., None], np.array(lin(fillings[0])), C); C = np.where(jam[..., None] & (X2 < L - .07)[..., None], np.array(lin(fillings[1])), C)
            crust = ((f < .018) & ~coat); C = np.where(crust[..., None], base * np.array([.74, .60, .45]), C)
            for ins in (False, True):
                # remainder faces look into the gap, wedge faces look out of it
                sg = 1 if not ins else -1
                P = (A + u * X2[..., None]) + inw * (sg * hgt)[..., None]
                V = np.dstack([P, Z2]).reshape(-1, 3); i = np.arange(nx * nz).reshape(nz, nx)
                F = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
                m = mat("#ffffff", rough=.62, sss=.35, scale=.05, attr="col", spec=.3); o = mesh("sponge", V, F, m, colors=np.clip(C, 0, 1).reshape(-1, 3))
                if ins: o.parent = hold
    return hold, D


# ---------- studio ----------
RIG = {}


def studio(target, dist, elev, fov=26, floor=0, back=None, shift=(0, 0), power=1.0, az=0, w=900, h=1100, fstop=2.0):
    """back=None renders on glass (alpha + shadow) for the turntable"""
    s = bpy.context.scene; s.render.film_transparent = back is None; s.view_settings.view_transform = "Khronos PBR Neutral"; s.cycles.max_bounces = 4; s.cycles.adaptive_threshold = .06
    if back:
        r, D = 5, 9; t = np.linspace(0, np.pi / 2, 24)
        prof = [(-40, 0), (D - r, 0)] + [(D - r + r * math.sin(a), r - r * math.cos(a)) for a in t[1:]] + [(D, 40)]
        mesh("cyc", [(x, y, z + floor) for y, z in prof for x in (-60, 60)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(prof) - 1)], mat(back, rough=.85, sss=0, spec=.15))
    else:
        o = wall(60); o.location.z = floor
    for n in s.world.node_tree.nodes:
        if n.type == "BACKGROUND": n.inputs[1].default_value = .52
        if n.type == "VALTORGB":
            for e, c in zip(n.color_ramp.elements, ((.95, .58, .52, 1), (1.0, .84, .78, 1), (1.3, 1.22, 1.15, 1))): e.color = c
        if n.type == "VECT_MATH": RIG["dot"] = n
    bpy.data.objects["sun"].hide_render = True
    rig = bpy.data.objects.new("rig", None); s.collection.objects.link(rig); rig.location = target; RIG["rig"] = rig; k = dist / 14

    def area(loc, size, e, col, sy=None):
        L = bpy.data.lights.new("a", "AREA"); L.energy = e * power * k * k; L.size = size * k; L.color = col
        if sy: L.shape = "RECTANGLE"; L.size_y = sy * k
        o = bpy.data.objects.new("a", L); s.collection.objects.link(o); o.parent = rig
        o.location = Vector(loc) * k; o.rotation_euler = Vector(loc).to_track_quat("Z", "Y").to_euler()
    area((-6.0, -4.0, 6.0), 2.4, 640, (1, .955, .90), 3.4)
    area((6.5, -2.0, 2.5), 3.5, 55, (1, .80, .80))
    area((4.0, 5.0, 5.0), 2.5, 260, (1, .93, .88))
    c = bpy.data.cameras.new("cam"); c.sensor_fit = "VERTICAL"; c.sensor_height = 24; c.lens = 12 / math.tan(math.radians(fov) / 2); c.clip_end = 500; c.shift_x, c.shift_y = shift
    o = bpy.data.objects.new("cam", c); s.collection.objects.link(o); s.camera = o; o.parent = rig; e = math.radians(elev)
    v = Vector((0, -math.cos(e), math.sin(e))); o.location = v * dist; o.rotation_euler = v.to_track_quat("Z", "Y").to_euler()
    if back: c.dof.use_dof = True; c.dof.focus_distance = dist - 1.5 * k; c.dof.aperture_fstop = fstop
    s.render.resolution_x, s.render.resolution_y = w, h; s.render.use_persistent_data = True
    turn(az)


def turn(deg):
    """spin the cake by deg (really: walk camera and lights round it the other way)"""
    a = -math.radians(deg); RIG["rig"].rotation_euler = (0, 0, a)
    RIG["dot"].inputs[1].default_value = Matrix.Rotation(a, 3, "Z") @ Vector((-.6, -.55, .65)).normalized()


def save(name, scale=1, samples=24):
    s = bpy.context.scene; s.cycles.samples = samples; s.render.resolution_percentage = round(scale * 100)
    s.render.image_settings.color_mode = "RGBA" if s.render.film_transparent else "RGB"; s.render.filepath = f"{OUT}/{name}.png"
    locked()
