"""The Cake Museum: rooms built from cake, path traced from inside each room.

x is right, y is the way forward, z is up. A room runs from y = 0 to y = D and its far wall
has an arch cut through it. The page puts these pictures back on a plain box of the
same size (camera projection), so the walk has true depth.
python museum.py room:birthday ppt samples      (ppt: pixels per unit tangent)"""
import sys, os, math, fcntl, time
from extras import *
import table as T_
W2, D, HT = 5.8, 11.0, 6.5                 # half width, depth, height
DOOR, SPRING = 1.35, 2.75                  # half width of the arch, height where the curve starts
EYE = 2.1; TANH = .80                      # texture cameras: height, half field as a tangent
CAMS = (-3.4, 3.8)                         # texture camera positions along y
PLINTH = (-2.75, 5.4)                      # where the showpiece stands (mirrored in every other room)
FRAMES = (-4.85, -3.12, 3.12, 4.85); FZ = 2.86
# wall, piping, accent, deep, sponge, jam, runner, tile a, tile b
ROOMS = {
    "foyer": ("#f1dfbd", "#fff8ea", "#dba54a", "#2f5d46", "#efbb62", "#9c0f25", "#2f6a4e", "#f0c878", "#5b2b15"),
    "birthday": ("#f0b52e", "#fff6e4", "#ee8058", "#c23c22", "#efbb62", "#9c0f25", "#cf4a2c", "#f0c878", "#5b2b15"),
    "christening": ("#7fabd0", "#fbf8f0", "#dcebf3", "#2f5f8e", "#f4cf86", "#43245c", "#2f5f8e", "#f6dc9c", "#4a3568"),
    "wedding": ("#9dbb80", "#fffaf0", "#f2d9c6", "#d9a441", "#7d1519", "#fff0d8", "#f4e6cf", "#f3e3bd", "#7d1519"),
    "shower": ("#b294d4", "#fff8ee", "#f3c04a", "#6b479b", "#e8979c", "#e3a51c", "#6b479b", "#f3d08a", "#8a5fb0"),
    "order": ("#5e2f1a", "#fbeed6", "#d99a4e", "#a5122c", "#5b2b15", "#a5122c", "#f1dfbd", "#d79a52", "#451d0d"),
}
SIDE = {"foyer": 0, "birthday": -1, "christening": 1, "wedding": -1, "shower": 1, "order": 0}
NEXT = {"foyer": "Crafty Cakes", "birthday": "Christening cakes", "christening": "Wedding cakes", "wedding": "Baby shower cakes", "shower": "Order a cake", "order": "Order a cake"}
NOW = {}


def turn_lock():
    """one render, one turn of the shared lock"""
    f = open(os.environ["CK_LOCK"], "a"); fcntl.flock(f, fcntl.LOCK_EX); t = time.time(); bpy.ops.render.render(write_still=True); f.close()
    print("shot", bpy.context.scene.render.filepath.split("/")[-1], round(time.time() - t, 1), flush=True)


class Wall(Line):
    """a straight wall: d runs along it, z up it, w out into the room"""
    def __init__(s, p0, t, length): s.p0, s.t, s.L, s.n = np.array(p0, float), np.array(t, float), length, np.array([t[1], -t[0]], float)
    def at(s, d):
        d = np.asarray(d, float)[..., None]; o = np.ones_like(d); return s.p0 + s.t * d, o * s.t, o * s.n
    def mat(s, w=0):
        m = Matrix(((s.t[0], 0, s.n[0]), (s.t[1], 0, s.n[1]), (0, 1, 0))).to_4x4(); m.translation = Vector((*(s.p0 + s.n * w), 0)); return m
    def put(s, objs, w=0, d=0, z=0):
        for o in (objs if isinstance(objs, (list, tuple)) else [objs]): o.matrix_world = s.mat(w) @ Matrix.Translation((d, z, 0)) @ o.matrix_world


def row(wl, d0, d1, z, w, m, L_=.42, R=.17, on="wall", flip=False, gap=.78, seed=0, lobes=8, up=False):
    """a run of shells along part of a wall (or up it)"""
    ms = [hide(shell(m, L=L_, R=R, lobes=lobes, seed=k)) for k in range(3)]; rng = np.random.default_rng(seed + 5); n = max(2, round(abs(d1 - d0) / (L_ * gap)))
    for i in range(n):
        q = d0 + (d1 - d0) * (i + .5) / n; a = (math.pi if flip else 0) + rng.normal(0, .02); k = 1 + rng.normal(0, .02)
        place(ms[i % 3], wl.frame(z, q, w, on, a + math.pi / 2, k) if up else wl.frame(q, z, w, on, a, k))


def along(wl, pts, m, L_, R, w, jitter=.02, flip=False, lobes=8):
    """shells along any line drawn on a wall, given as (d, z)"""
    P = np.asarray(pts, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; n = round(s[-1] / (L_ * .78)); ms = [hide(shell(m, L=L_, R=R, lobes=lobes, seed=k)) for k in range(3)]; rng = np.random.default_rng(9)
    for i in range(n):
        q = (i + .5) / n * s[-1]; e = [np.interp([q - .03, q + .03], s, P[:, k]) for k in (0, 1)]; a = math.atan2(e[1][1] - e[1][0], e[0][1] - e[0][0])
        place(ms[i % 3], wl.frame(np.interp(q, s, P[:, 0]), np.interp(q, s, P[:, 1]), w, spin=a + (math.pi if flip else 0) + rng.normal(0, jitter), scale=1 + rng.normal(0, .02)))


def arch(hw, spring, z0=0., cx=0., n=60):
    a = np.linspace(math.pi, 0, n); return np.vstack([[cx - hw, z0], [cx - hw, spring], np.c_[cx + hw * np.cos(a), spring + hw * np.sin(a)][1:-1], [cx + hw, spring], [cx + hw, z0]])


def dense(P, step=.03):
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; u = np.arange(0, s[-1], step); return np.c_[np.interp(u, s, P[:, 0]), np.interp(u, s, P[:, 1])]


def swag(wl, d0, d1, z, drop, seed=0, small=False):
    """layers of ruffle, a string of icing and a rosette at each end"""
    k = .62 if small else 1; t = np.linspace(0, 1, 260); d = d0 + (d1 - d0) * t; zz = z - drop * (1 - np.abs(2 * t - 1) ** 2.1); env = (.45 + .55 * np.sin(np.pi * t) ** .7)
    for wd, m, dw in ((.46, "pipe", .03), (.31, "acc", .09), (.18, "pipe", .14)): ruffle(wl, M[m], d, zz, wd * k * env, seed=seed + int(wd * 100), w=dw * k, lam=.17 * k)
    sweep(wl.wall(d, zz - .52 * k * env, .13 * k + .04 * np.sin(np.pi * t)), .024 * k, 5, .4, m=M["pipe"], name="string")


def crust(w, z1, z0, c, centres, seed=3, cell=.0125): return T_.crumb(z1, z0, c[4], c[5], "#fdf0da", 0, centres, seed=seed, w=w, cell=cell)


def floor(c):
    """chequered sponge, each square a cut face, with buttercream between"""
    x0, y0, s, cell = -W2, -4.0, 1.45, .0145; w, h = 2 * W2, D + 4 + .9; nx, ny = round(w / cell), round(h / cell); X, Y = np.meshgrid(x0 + (np.arange(nx) + .5) * cell, y0 + h - (np.arange(ny) + .5) * cell)
    nz = lambda k, q: noise(ny, k, q, m=nx); fx, fy = (X - x0) / s, (Y - y0) / s; dark = (np.floor(fx) + np.floor(fy)) % 2 > .5; e = np.minimum(np.abs(fx - np.round(fx)), np.abs(fy - np.round(fy))) * s + .012 * nz(30, 1)
    por = np.zeros_like(X)
    for dens, dep, q in ((9, 1., 1), (60, .65, 2), (330, .38, 3)):
        d_ = worley(ny, int(dens * w * h), q, m=nx)[0] * cell; rad = 1 / math.sqrt(dens) * (.38 + .13 * nz(40, 20 + q)); por = np.maximum(por, dep * np.sqrt(np.clip(1 - (d_ / np.maximum(rad, .001)) ** 2, 0, 1)) * (nz(24, 30 + q) > -.35))
    por = ndi.gaussian_filter(por, .7); fl = .5 * nz(180, 40) + .4 * nz(420, 41); cream_ = (e < .062) & (np.abs(X) > .97); H = -.045 * por + .008 * fl; H = np.where(cream_, .045 * np.sqrt(np.clip(1 - (e / .075) ** 2, 0, 1)) + .004 * nz(60, 8), H); H = ndi.gaussian_filter(H, .6)
    C = np.where(dark[..., None], np.array(lin(c[8])), np.array(lin(c[7]))); C = C * (1 + .10 * nz(9, 6))[..., None]; k = np.clip(por * .55, 0, 1)[..., None]; C = C * (1 - k) + C * np.array([.55, .42, .32]) * k; C = C * (1 + np.clip(.16 * fl, -.3, .5))[..., None]; C = np.where(cream_[..., None], np.array(lin("#fdf0da")), np.clip(C, 0, 1))
    field(H, cell, mat("#ffffff", rough=.62, sss=.4, scale=.04, attr="col", spec=.4), x0, y0 + h, colors=C, name="floor")
    # fondant carpet with a piped edge
    r = 1.0; cell = .03; ny = round(h / cell); nx = round(2 * r / cell); H = np.full((ny, nx), .070) + .006 * noise(ny, 14, 4, m=nx); x = (np.arange(nx) + .5) * cell - r; H *= np.clip((r - np.abs(x)) / .05, 0, 1)[None] ** .5; field(H, cell, ic(c[6], bump=.05, bscale=4, rough=.36), -r, y0 + h, name="carpet")
    for sx in (-1, 1): l = Wall((sx * r, y0), (0, 1), h); row(l, 0, h, .02, 0, M["pipe"], .40, .15, on="top"); row(l, 0, h, .06, -sx * .24, M["acc"], .22, .075, on="top", flip=True)


def fondant_wall(wl, d0, d1, cut=None, seed=0, hem=1.50, panels=(), top=HT):
    """a sheet of rolled fondant hung on the cake, its hem cut in scallops"""
    cell = .0165; nx, nz = round((d1 - d0) / cell), round((top - 1.0) / cell); X, Z = np.meshgrid(d0 + (np.arange(nx) + .5) * cell, top - (np.arange(nz) + .5) * cell); m = Z > hem - .26 * np.abs(np.sin(np.pi * X / .725)) ** .8
    if cut is not None: m &= ~cut(X, Z)
    m |= Z > top - .02; dist = ndi.distance_transform_edt(np.pad(m, ((8, 0), (8, 8)), mode="edge"))[8:, 8:-8] * cell; H = .11 * np.sqrt(np.clip(1 - (1 - np.clip(dist / .09, 0, 1)) ** 2, 0, 1)) + .012 * noise(nz, 3, seed + 1, m=nx) + .003 * noise(nz, 16, seed + 2, m=nx)
    for (cx, z0, z1, hw, kind) in panels:                                    # sunk panels with an arched head
        sp = z1 - hw if kind == "arch" else z1; q = np.maximum(np.abs(X - cx) - hw, np.maximum(z0 - Z, np.where(kind == "arch", np.where(Z > sp, np.hypot(X - cx, Z - sp) - hw, -9), Z - z1))); H = H - .06 * np.clip(-q / .06, 0, 1) ** 2 * (3 - 2 * np.clip(-q / .06, 0, 1))
    o = field(np.where(m, H, 0), cell, M["cloth"], d0, top, cut=ndi.binary_dilation(m), name="fondant"); wl.put(o)


def column(wl, d, z0, z1, r=.21, m="pipe"):
    """barley-sugar twist in icing, with a rosette capital"""
    p = np.c_[np.zeros(260), np.linspace(z0 + .30, z1 - .34, 260), np.zeros(260)]; o = sweep(p, r, 6, .42, twist=(z1 - z0) * 2.6, seg=96, m=M[m], name="column", wobble=.006); wl.put(o, .14, d)
    for z, R in ((z0 + .10, r * 1.55), (z0 + .27, r * 1.25), (z1 - .32, r * 1.25), (z1 - .14, r * 1.6)):
        o = lathe([(.001, -.10), (R * .8, -.10), (R, -.05), (R, .05), (R * .8, .10), (.001, .10)], M["pipe"], 48, "ringmould"); o.matrix_world = Matrix.Translation((*(wl.p0 + wl.t * d + wl.n * .14), z))
    ro = hide(rosette(M["acc"], r * 1.05, seed=2)); place(ro, wl.frame(d, z1 - .10, .14 + r * 1.35)); place(hide(ball(M["gold"], r * .26, 20)), wl.frame(d, z1 - .10, .14 + r * 2.2)); b = hide(ball(M["gold"], .035, 16))
    for i in range(11): a = math.pi * (i / 10); place(b, Matrix.Translation((*(wl.p0 + wl.t * (d - r * 1.5 * math.cos(a)) + wl.n * (.14 + r * 1.5 * math.sin(a))), z0 + .27)))


def cornice(wl, d0, d1, n):
    """tier edges, stacked upside down along the top of the wall"""
    z = HT; row(wl, d0, d1, z - .14, .10, M["pipe"], .62, .26); row(wl, d0, d1, z - .50, .12, M["acc"], .34, .13, flip=True); g = hide(ball(M["gold"], .045, 16)); k = round((d1 - d0) / .16)
    for i in range(k): place(g, wl.frame(d0 + (d1 - d0) * (i + .5) / k, z - .68, .13))
    s = (d1 - d0) / n; ro = [hide(rosette(M["pipe"], .22, seed=i)) for i in range(2)]; ch = hide(ball(M["deep"], .075, 24))
    for i in range(n): swag(wl, d0 + i * s, d0 + (i + 1) * s, z - .84, .30, seed=i, small=True)
    for i in range(n + 1): place(ro[i % 2], wl.frame(d0 + i * s, z - .86, .14)); place(ch, wl.frame(d0 + i * s, z - .86, .32))


def doorway(wl, c, closed=False):
    """an arch cut through the wall, so the cut shows the layers"""
    P = dense(arch(DOOR, SPRING), .02); ln = len(P) * .02; o = T_.crumb(.80, 0, c[4], c[5], "#fdf0da", 0, (.28, .58), seed=8, w=ln, cell=.0125); me = o.data; v = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3)
    s = np.arange(len(P)) * .02; px, pz = np.interp(v[:, 0], s, P[:, 0]), np.interp(v[:, 0], s, P[:, 1]); T = np.gradient(ndi.gaussian_filter1d(P, 3, axis=0, mode="nearest"), axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); nx, nz = np.interp(v[:, 0], s, T[:, 1]), np.interp(v[:, 0], s, -T[:, 0]); h = -v[:, 1]
    q = np.c_[px + nx * h, D + v[:, 2], pz + nz * h].astype(np.float32); me.vertices.foreach_set("co", q.ravel()); me.update(); me.flip_normals()
    c0 = W2; pa = dense(arch(DOOR + .20, SPRING, .1, c0)); pb = dense(arch(DOOR + .47, SPRING, .1, c0)); along(wl, pa[::-1], M["pipe"], .46, .20, .10); along(wl, pb, M["acc"], .27, .10, .10); b = hide(ball(M["gold"], .04, 16))
    for p in dense(arch(DOOR + .03, SPRING, .1, c0), .13): place(b, wl.frame(p[0], p[1], .12))
    if closed: mesh("niche", [(-2, D + .8, 0), (2, D + .8, 0), (2, D + .8, 5), (-2, D + .8, 5)], [(0, 1, 2, 3)], ic(c[6], bump=.05, bscale=5))


def plaque(wl, txt, z, w, h, ink, foyer=False):
    n0 = set(bpy.context.scene.objects); cell = .011
    def f(d, q): d.rounded_rectangle([*q(-w / 2 + .05, h - .09), *q(w / 2 - .05, .09)], h * .30 / cell * 2, fill=255); d.ellipse([*q(-w * .30, h - .01), *q(w * .30, .01)], fill=255)
    top = cookie(shape(w, h, cell, f), cell, ic("#fdf3e2", bump=.03), .10, .15, 5, -w / 2, h); o = text_puff(txt, os.environ["CK_FONT"] if foyer else HAND, w * (.74 if foyer else .68), ic(ink, rough=.24, bump=.02), .07); o.location = (0, h / 2, top - .02)
    fl = [flower(M["acc"], M["gold"], h * .13), flower(M["pipe"], M["deep"], h * .10)]
    for s in (-1, 1): place(fl[0], at(s * (w / 2 - .30), h / 2 + .07, top)); place(fl[1], at(s * (w / 2 - .38), h / 2 - .13, top))
    bpy.context.view_layer.update(); wl.put([o for o in bpy.context.scene.objects if o not in n0 and not o.hide_render], .12, W2, z - h / 2)


def ceiling(c):
    n0 = set(bpy.context.scene.objects); l = Wall((-W2, -4), (1, 0), 2 * W2); m = Matrix(((1, 0, 0, 0), (0, 1, 0, 0), (0, 0, -1, HT), (0, 0, 0, 1)))   # drawn face up, then turned over
    H = np.full((160, 130), .0) + .01 * noise(160, 4, 3, m=130); f = field(H, .1, ic(c[1] if c[0] != "#5e2f1a" else c[0], bump=.04), -6.5, 11.9, name="ceil"); f.matrix_world = m
    sh = [hide(shell(M["pipe"], L=.5, R=.17, seed=i)) for i in range(2)]; ro = [hide(rosette(M["acc"], .46, seed=1)), hide(rosette(M["pipe"], .46, seed=2))]; g = hide(ball(M["gold"], .10, 20)); xs = np.linspace(-W2, W2, 6); ys = np.arange(-3.6, 11.5, 2.4)
    for i, x in enumerate(xs[1:-1]):
        for k in range(38): place(sh[k % 2], m @ at(x, -3.9 + k * .39, .0, math.pi / 2))
    for y in ys:
        for k in range(30): place(sh[k % 2], m @ at(-W2 + .2 + k * .39, y, 0))
    for i in range(5):
        for j, y in enumerate(ys[:-1]): x = (xs[i] + xs[i + 1]) / 2; place(ro[(i + j) % 2], m @ at(x, y + 1.2, 0, i + j)); place(g, m @ at(x, y + 1.2, .34))
    for o in set(bpy.context.scene.objects) - n0: o.visible_shadow = o.visible_diffuse = False


def frame_parts(m0, empty=False):
    """a carved frame, entirely piped: biscuit moulding, two rows of shells, corner scrolls"""
    w, h, win = 1.62, 1.86, 1.10; cell = .0085; cy = h / 2; n0 = set(bpy.context.scene.objects)
    a = shape(w, h, cell, lambda d, q: (d.rounded_rectangle([*q(-w / 2 + .06, h - .06), *q(w / 2 - .06, .06)], .16 / cell * 2, fill=255), d.ellipse([*q(-.36, h - .005), *q(.36, h - .5)], fill=255), d.ellipse([*q(-.36, .5), *q(.36, .005)], fill=255)))
    cookie(a, cell, None, H=.17, seed=4, x0=-w / 2, y0=h)
    b = shape(w, h, cell, lambda d, q: d.rounded_rectangle([*q(-win / 2 - .02, cy + win / 2 + .02), *q(win / 2 + .02, cy - win / 2 - .02)], .06 / cell * 2, fill=255)); H, c_ = puff(b, cell, .03, .03, 1.2); field(H + .165, cell, M["cloth"], -w / 2, h, cut=ndi.binary_dilation(c_), name="mount")
    sh = [hide(shell(M["pipe"], L=.20, R=.085, seed=i)) for i in range(4)]; ac = [hide(shell(M["acc"], L=.14, R=.055, seed=i)) for i in range(4)]
    path_pipe(rrect(win + .27, win + .27, .10, cy), sh, .142, .14); path_pipe(rrect(win + .06, win + .06, .06, cy), ac, .098, .16, seed=3); g = hide(ball(M["gold"], .022, 12)); P = rrect(win + .37, win + .56, .12, cy); P = np.vstack([P, P[:1]])
    for p in dense(P, .075): place(g, at(p[0], p[1], .15))
    co = [hide(rosette(M["pipe"], .16, seed=i)) for i in range(2)]
    for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))): place(co[i % 2], at(sx * (win / 2 + .13), cy + sy * (win / 2 + .13), .20, i)); place(hide(ball(M["gold"], .035, 16)), at(sx * (win / 2 + .13), cy + sy * (win / 2 + .13), .34))
    for y in (h - .13, .13): place(hide(rosette(M["acc"], .15, seed=int(y * 9))), at(0, y, .15)); place(hide(ball(M["gold"], .045, 20)), at(0, y, .27))
    bpy.context.view_layer.update(); new = [o for o in bpy.context.scene.objects if o not in n0 and not o.hide_render]
    for o in new: o.matrix_world = m0 @ o.matrix_world
    return new


def barrier(x, y, w=2.5):
    """sugar rope between two sugar-stick posts"""
    n0 = set(bpy.context.scene.objects); st = mat("#fff6e8", rough=.14, coat=1, sss=.3)
    for sx in (-1, 1):
        o = lathe([(.001, 0), (.21, 0), (.23, .03), (.21, .07), (.10, .10), (.055, .16), (.055, .92), (.09, .95), (.09, 1.0), (.001, 1.02)], st, 60); o.location = (x + sx * w / 2, y, 0)
        a = np.linspace(0, 14 * np.pi, 300); s = sweep(np.c_[.056 * np.cos(a), .056 * np.sin(a), np.linspace(.17, .92, 300)], .02, m=M["stripe"], seg=10); s.location = o.location; b = ball(M["gold"], .11, 30); b.location = (x + sx * w / 2, y, 1.10)
        r = hide(rosette(M["pipe"], .10)); 
    t = np.linspace(-1, 1, 700); z = .94 - .36 * (1 - t ** 2); a = 2 * np.pi * 13 * t
    for ph in (0, 2 * np.pi / 3, 4 * np.pi / 3): sweep(np.c_[x + t * (w / 2 - .05), y + .042 * np.cos(a + ph), z + .042 * np.sin(a + ph)], .047, 5, .35, m=M["ropec"], seg=30, name="rope")
    return list(o for o in bpy.context.scene.objects if o not in n0 and not o.hide_render)


# ---------- showpieces, each on a plinth that is itself a tier ----------
def plinth(c, h=1.22, R=1.0):
    a = circle(R); b = circle(R * .93); body(circle(R * 1.12), 0, .20, M["wcream"]); body(b, .2, h - .36, ic(c[0], bump=.05)); body(circle(R * 1.08), h - .17, .17, M["wcream"], edge=.06)
    border(circle(R * 1.12), 0, M["pipe"], .26, .10, w=.04); border(b, .2, M["acc"], .22, .09, w=.03); n = 9; swag_ruffles(b, n, h - .24, .22, M["pipe"], .19, w=.02, lam=.08); swag_ruffles(b, n, h - .24, .22, M["acc"], .11, w=.06, lam=.08, seed=5); border(b, h - .18, M["pipe"], .22, .085, w=.03, on="wall", flip=True); ring(b, [hide([rosette(M["pipe"], .085)])], n, h - .26, .05); ring(b, hide(ball(M["gold"], .035)), n, h - .26, .13); dots(circle(R * 1.08), h - .085, M["gold"], .022, 1.5, w=.0); return h


URN = [(.30, 0), (.42, .02), (.44, .08), (.36, .14), (.20, .22), (.17, .30), (.22, .38), (.42, .50), (.68, .74), (.86, 1.05), (.92, 1.36), (.86, 1.62), (.66, 1.82), (.46, 1.94), (.38, 2.06), (.38, 2.20), (.46, 2.30), (.58, 2.36), (.60, 2.41), (.56, 2.45)]
def urn():
    """a Greek vase, down to the handles, made of cake"""
    P = spline(np.array(URN), 220); top = P[-1, 1]; prof = np.vstack([P, [[.001, top + .015]]]); F = ic("#f7e6cd", bump=.05, bscale=5, rough=.34); lathe(np.vstack([[[.001, 0]], prof]), F, 240, "body")
    R = lambda z: float(np.interp(z, P[:, 1], P[:, 0])); o = lambda z: circle(R(z)); p, a, dp, g = M["pipe"], M["acc"], M["deep"], M["gold"]
    def band(z, m, w=.06): q = np.linspace(z - w, z + w, 9); lathe(np.c_[np.interp(q, P[:, 1], P[:, 0]) + .016 * np.sqrt(np.clip(1 - ((q - z) / w) ** 2, 0, 1)) + .002, q], m, 240, "urnband")
    band(1.40, ic("#cf4a2c", bump=.03, rough=.3), .19); band(1.65, g, .025); band(1.16, g, .025); band(2.10, ic("#cf4a2c", rough=.3), .045)
    for z, n, m in ((1.735, 0, p), (.42, 0, p)): border(o(z), z, m, .17, .062, w=.0, on="wall")
    # palmettes on the band, gadroons below
    ring(o(1.36), fleur(p, .42), 12, 1.30, .012); dots(o(1.52), 1.525, p, .016, 1.5, w=.01)
    c = o(.80); k = 26
    for i in range(k):
        q = np.linspace(.50, 1.05, 40); rr = np.interp(q, P[:, 1], P[:, 0]); t = i * 2 * np.pi / k; sweep(np.c_[(rr + .004) * np.cos(t), (rr + .004) * np.sin(t), q], .050 * np.sin(np.linspace(.12, np.pi, 40)) ** .6 * np.interp(rr, [.4, .9], [.62, 1.15]), m=a if i % 2 else p, seg=14, name="gadroon")
    border(circle(.44), .0, p, .17, .065, w=.02); border(circle(.58), 2.40, p, .20, .08, w=-.03)
    for s in (-1, 1):
        q = spline([(s * .40, 0, 2.16), (s * .62, 0, 2.34), (s * .92, 0, 2.28), (s * 1.08, 0, 2.02), (s * 1.02, 0, 1.78), (s * .80, 0, 1.70)], 160); sweep(q, .058, 6, .4, twist=16, m=p, name="handle"); r = rosette(a, .13); r.matrix_world = Matrix.Translation((s * .97, -.09, 2.24)) @ Matrix.Rotation(math.pi / 2, 4, "X")
    z = top; ki = [hide(kiss(p, .13, .19, seed=i)) for i in range(2)]; ch = CH(.085)
    for i in range(7): q = i / 7 * circle(.36).L; place(ki[i % 2], circle(.36).frame(q, z, 0, "top", i)); place(ch[i % 4], circle(.36).frame(q, z + .15, 0, "top", i * 1.9, tilt=.08))
    for i, (x, y) in enumerate(((-.17, -.03), (-.03, .13), (.17, .17))): candle(x, y, z, .46 + .04 * (i % 2), .036, ("#ee8058", "#fff2dc", "#7fabd0")[i])


def cut_urn(direction=26, angle=52, apex=.05):
    """slice a turned shape: the knife from pastry.py, with a face that follows the outline"""
    P = spline(np.array(URN), 400); n0 = set(bpy.context.scene.objects); hold, Dn = knife([], direction, angle, apex=apex); a0, half = math.radians(direction - 90), math.radians(angle / 2); A = Dn * apex; cell = .009; H = P[-1, 1] + .01
    c = ROOMS["birthday"]
    for si, s in enumerate((1, -1)):
        u = np.array([math.cos(a0 + s * half), math.sin(a0 + s * half)]); inw = np.array([math.cos(a0 + s * (half - math.pi / 2)), math.sin(a0 + s * (half - math.pi / 2))]); nx, nz = int(.94 / cell), int(H / cell); X, Z = np.meshgrid((np.arange(nx) + .5) * cell, (np.arange(nz) + .5) * cell); Ro = np.interp(Z, P[:, 1], P[:, 0]) - apex * .9
        f = lambda k, q: noise(nz, k, q + si * 50, m=nx); lay = .30; warp = .014 * f(3, 1) + .006 * f(16, 2); g = (Z + warp - .10) / lay; k_ = (g - np.floor(g)) * lay; cr = (k_ < .062); jm = (k_ >= .062) & (k_ < .098); coat = Ro - X < .055 + .008 * f(9, 3); low = (Z < .44) | (Z > 2.0); cr = (cr | coat | low); jm = jm & ~cr
        por = np.zeros_like(X)
        for dens, dep, q in ((60, 1., 1), (300, .6, 2), (1200, .35, 3)): d_ = worley(nz, int(dens * nz * nx * cell ** 2), q + 9 * si, m=nx)[0] * cell; por = np.maximum(por, dep * np.sqrt(np.clip(1 - (d_ / (1 / math.sqrt(dens) * (.42 + .12 * f(14, 9 + q))).clip(.001)) ** 2, 0, 1)) * (f(9, 30 + q) > -.3))
        hgt = np.where(jm, .012 + .006 * f(20, 6), np.where(cr, .008, -.030 * por + .005 * f(60, 7))); hgt = ndi.gaussian_filter(hgt, .7); b = np.array(lin(c[4])); C = b * (1 - .45 * por[..., None] * np.array([.7, 1, 1.15])) * (1 + .10 * f(50, 5))[..., None]; C = np.where(cr[..., None], np.array(lin("#fbeeda")), C); C = np.where(jm[..., None], np.array(lin(c[5])), np.clip(C, 0, 1)); keep = X < Ro - .004
        for ins in (False, True):
            sg = -1 if ins else 1; V = np.dstack([A + u * X[..., None] + inw * (sg * hgt)[..., None], Z]).reshape(-1, 3); i = np.arange(nx * nz).reshape(nz, nx); F = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); F = F[keep.ravel()[F].all(1)]
            m = mat("#ffffff", rough=.6, sss=.4, scale=.04, attr="col", spec=.35); o = mesh("sponge", V, F, m, colors=C.reshape(-1, 3))
            if ins: o.parent = hold
    return hold, Dn


def christening_cake():
    W, B, z = M["wcream"], M["cloth"], 0; blue = ic("#8db4d6", bump=.05); I = ic("#fdf7ec", bump=.05); a, b, e = circle(1.18), circle(.84), circle(.52); h1, h2, h3 = .84, .78, .62; body(a, z, h1, blue); body(b, z + h1, h2, I, seed=3); body(e, z + h1 + h2, h3, blue, seed=5); G = M["gold"]
    border(a, z, I, .32, .135, w=.06); border(a, z + h1, I, .28, .11, w=-.05); border(b, z + h1, blue, .26, .10, w=.05); border(b, z + h1 + h2, I, .24, .095, w=-.05); border(e, z + h1 + h2, I, .22, .09, w=.04); border(e, z + h1 + h2 + h3, I, .22, .085, w=-.05)
    # white relief on blue, like jasperware
    n = 10; ring(a, fleur(I, .55), n, z + .24, .01, phase=.5); swag_ruffles(a, n, z + h1 - .12, .20, I, .15, w=.015, lam=.075); strings(a, n, z + h1 - .12, .32, I, .010); ring(a, [hide([rosette(I, .075)])], n, z + h1 - .13, .03); ring(a, hide(ball(G, .03)), n, z + h1 - .13, .10); dots(a, z + .20, I, .018, 1.3, w=.01)
    curtain(b, 12, z + h1 + h2 - .12, .08, .40, I); strings(b, 12, z + h1 + h2 - .11, .08, blue, .014, w=0); dots(b, z + h1 + .24, G, .016, 1.3, w=.01); ring(e, fleur(I, .36), 8, z + h1 + h2 + .22, .01)
    zt = z + h1 + h2 + h3; rs = [rose([I] * 4, .26, 1), rose([blue, blue, I, I], .25, 5)]; lv = leaf(ic("#a9c0a4"), .26)
    for i in range(5): q = i / 5 * circle(.24).L; place(rs[i % 2], circle(.24).frame(q, zt + .11, 0, "top", i, 1, tilt=.5)); place(lv, circle(.36).frame((q + .15) * 1.5, zt + .10, .02, "top", -1.5, .9))
    place(rs[0], at(0, 0, zt + .24)); rb = mat("#fbf3e6", rough=.34, sss=.05, scale=.03, sheen=.4); place(bow(rb, .46), b.frame(0, z + h1 + .12, .05))


def wedding_cake():
    I, G, B = ic("#fdf3e4", bump=.05), M["gold"], ic("#f0cdb9"); c = [circle(r) for r in (1.16, .88, .63, .40)]; hs = [.70, .72, .66, .58]; zs = [0]
    for i, (o, h) in enumerate(zip(c, hs)): body(o, zs[-1], h, I, seed=i); zs.append(zs[-1] + h)
    for i, o in enumerate(c): border(o, zs[i], I, .28 - .03 * i, .115 - .012 * i, w=.05 - .01 * i); dots(o, zs[i] + .16 - .02 * i, G, .016, 1.2, w=.012); border(o, zs[i + 1], I, .21, .085, w=-.04)
    n = 12
    for wd, m, dw in ((.20, I, .02), (.135, B, .04), (.08, I, .065)): swag_ruffles(c[0], n, zs[1] - .11, .20, m, wd, w=dw, lam=.075, seed=int(wd * 100))
    ring(c[0], hide(ball(G, .036)), n, zs[1] - .12, .10); ring(c[0], [hide([rosette(I, .08)])], n, zs[1] - .12, .03); lattice(c[1], zs[1] + .21, zs[2] - .10, I, .0075, .09); garland(c[1], 10, zs[2] - .10, .16, I, .033, w=.025); ring(c[1], hide(ball(G, .032)), 10, zs[2] - .12, .065)
    curtain(c[2], 12, zs[3] - .11, .06, .34, I); dots(c[2], zs[2] + .21, I, .018, 1.05, w=.08); garland(c[3], 7, zs[4] - .08, .16, I, .028, w=.016)
    rs = [rose([B, B, B, I], .265, 1), rose([I] * 4, .265, 2), rose([ic("#e9a98f"), B, B, I], .25, 3)]; lv = leaf(ic("#7f9a66"), .27); rng = np.random.default_rng(6)
    for j, (o, zz, m, a0) in enumerate(((c[0], zs[1], 6, -.10), (c[1], zs[2], 5, .22), (c[2], zs[3], 4, .50))):
        for i in range(m): q = (a0 + (i - m / 2) * .30 / (o.L / 5.5)) * o.L / 3.2; place(rs[(i + j) % 3], o.frame(q, zz + .09, -.08, "top", i * 1.3, 1.02 - .06 * j, tilt=.65)); place(lv, o.frame(q + .14, zz + .05, 0, "top", -1.4, .9)); place(lv, o.frame(q - .13, zz + .05, 0, "top", -1.9, .8))
    for i in range(5): place(rs[i % 3], circle(.20).frame(i / 5 * circle(.20).L, zs[4] + .12, .02, "top", i, .95, tilt=.5)); place(lv, circle(.31).frame(i / 5 * circle(.31).L + .2, zs[4] + .10, .02, "top", -1.5, .85))
    place(rs[1], at(0, 0, zs[4] + .26))


def shower_cake():
    H = 2.1; prof = lambda q: .42 + .70 * (1 - q) ** 1.15; A, B = np.array(lin("#8a63bb")), np.array(lin("#fff2dc")); zz = np.linspace(0, H, 30); lathe(np.vstack([np.c_[prof(zz / H) - .06, zz], [[.001, H]]]), M["wcream"], 128, "core"); N = 15
    for i in range(N): u = i / (N - 1); ring_ruffle(circle(prof(u) - .02), .22 + (H - .24) * u, ic(tuple(A * (1 - u) ** 1.2 + B * (1 - (1 - u) ** 1.2))), .27 - .06 * u, i, .18 - .055 * u, flare=.5, amp=.42, thick=.014)
    Y = ic("#f3c04a"); rs = [rose([Y, Y, M["cream"], M["cream"]], .26, 1), rose([M["cream"]] * 4, .26, 2), rose([ic("#c9aee6"), ic("#d8c4ee"), ic("#e8dcf4"), M["cream"]], .26, 3)]; lv = leaf(ic("#7f9a66"), .28); rng = np.random.default_rng(4)
    for i in range(6): o = circle(.33); q = i / 6 * o.L; place(rs[i % 3], o.frame(q, H + .02, 0, "top", i, 1, tilt=.5)); place(lv, circle(.45).frame(q * 1.36 + .2, H + .02, 0, "top", -1.5, .9))
    for i in range(3): place(rs[(i + 1) % 3], at(.13 * math.cos(i * 2.1), .13 * math.sin(i * 2.1), H + .13, i))
    for i, (a, u) in enumerate([(.62, .30), (.34, .48), (.60, .62), (.22, .74), (.05, .92), (.86, .16), (.38, .12)]): o = circle(prof(u)); place(rs[i % 3], o.frame(a * prof(u), u * H, .10, "wall", i, .9, tilt=-.3)); place(lv, o.frame(a * prof(u) + .14, u * H - .04, .08, "wall", rng.uniform(-1, .5), .8)); place(lv, o.frame(a * prof(u) - .14, u * H + .02, .08, "wall", rng.uniform(2.4, 4), .8))


def tower():
    """macarons stacked to a point"""
    cs = [ic(c, rough=.6, bump=.12, bscale=40) for c in ("#9dbb80", "#f0c454", "#f6e6d0", "#7fabd0", "#ee9a78", "#b294d4")]; fl = ic("#fff2dc"); base = [hide(lathe([(.001, .13), (.10, .127), (.18, .10), (.215, .05), (.222, .03), (.20, .01), (.001, 0)], c, 60, "shell")) for c in cs]; mid = hide(lathe([(.001, -.02), (.19, -.02), (.205, 0), (.19, .02), (.001, .02)], fl, 48, "mid")); rng = np.random.default_rng(1); H = 2.45; lathe([(.72, 0), (.36, 1.2), (.02, H)], ic("#f6e6d0"), 60)
    for r in range(11):
        u = r / 11; R = .80 * (1 - u) + .05; n = max(3, round(2 * np.pi * R / .40))
        for i in range(n): a = (i + .5 * (r % 2)) / n * 2 * np.pi; m = Matrix.Translation((R * math.cos(a), R * math.sin(a), .18 + H * u * .96)) @ Matrix.Rotation(a + math.pi / 2, 4, "Z") @ Matrix.Rotation(math.radians(24) + rng.normal(0, .06), 4, "X"); b = base[(i * 2 + r) % 6]; place(b, m @ Matrix.Translation((0, 0, .02))); place(b, m @ Matrix.Rotation(math.pi, 4, "X") @ Matrix.Translation((0, 0, .02))); place(mid, m)
    place(rose([M["cream"]] * 4, .40, 3), at(0, 0, H - .02))


CAKE = {"foyer": tower, "birthday": urn, "christening": christening_cake, "wedding": wedding_cake, "shower": shower_cake, "order": lambda: border(circle(.86), 0, M["pipe"], .22, .085, w=0)}


# ---------- pictures ----------
def visible():
    return [o for o in bpy.context.scene.objects if o.type == "MESH" and not o.hide_render]


def group(f, x, y, z=0, a=0):
    n0 = set(bpy.context.scene.objects); f(); bpy.context.view_layer.update(); new = [o for o in bpy.context.scene.objects if o not in n0 and not o.hide_render]
    for o in new:
        if o.parent is None: o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(a, 4, "Z") @ o.matrix_world
    return new


def snap(name, cx, cy, cz, ppt, spp, box, tiles=1):
    """perspective picture looking straight ahead; box is (x0, x1, z0, z1) as tangents"""
    s = bpy.context.scene; c = bpy.data.cameras.new("cam"); c.sensor_fit = "HORIZONTAL"; x0, x1, z0, z1 = box; w, h = x1 - x0, z1 - z0; c.sensor_width = 36; c.lens = 36 / w; c.shift_x = (x0 + x1) / 2 / w; c.shift_y = (z0 + z1) / 2 / w; c.clip_start = .05; c.clip_end = 200
    o = bpy.data.objects.new("cam", c); s.collection.objects.link(o); s.camera = o; o.location = (cx, cy, cz); o.rotation_euler = (math.pi / 2, 0, 0); s.render.resolution_x, s.render.resolution_y = round(w * ppt), round(h * ppt); s.render.resolution_percentage = 100; s.cycles.samples = spp; s.render.image_settings.color_mode = "RGBA"; s.render.use_persistent_data = tiles > 1
    if tiles == 1: s.render.use_border = False; s.render.filepath = f"{OUT}/{name}.png"; turn_lock(); return
    s.render.use_border = s.render.use_crop_to_border = True; s.render.border_min_x, s.render.border_max_x = 0, 1; p = .03
    for i in range(tiles): s.render.border_min_y, s.render.border_max_y = max(0, i / tiles - p), min(1, (i + 1) / tiles + p); s.render.filepath = f"{OUT}/{name}~{i}.png"; turn_lock()
    s.render.use_border = False


def gold():
    g = mat("#e0a33c", rough=.20, sss=0); g.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1; M["gold"] = g


def light():
    begin(); s = bpy.context.scene; s.cycles.max_bounces = 4; s.cycles.diffuse_bounces = 3; s.cycles.adaptive_threshold = .05; s.view_settings.exposure = float(os.environ.get("EXPO", ".62")); o = bpy.data.objects["sun"]; o.data.energy = 3.0; o.data.angle = math.radians(26); o.rotation_euler = Vector((-.50, -.80, 1.05)).to_track_quat("Z", "Y").to_euler(); bpy.data.objects["rim"].data.energy = .35
    for n in s.world.node_tree.nodes:
        if n.type == "BACKGROUND": n.inputs[1].default_value = .42
    g = mat("#e0a33c", rough=.20, sss=0); g.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1; M["gold"] = g


def paint(occ):
    c = ROOMS[occ]; NOW["c"] = c; M.update(cloth=ic(c[0], bump=.05, bscale=3, rough=.42, sss=.6, scale=.08), pipe=ic(c[1]), acc=ic(c[2]), deep=ic(c[3], rough=.28), wcream=ic("#fdf1de", bump=.05), stripe=mat("#2f6a4e", rough=.14, coat=1, sss=.2), ropec=ic("#c23c22", rough=.24)); return c


def build(occ):
    c = paint(occ); back = Wall((-W2, D), (1, 0), 2 * W2); left = Wall((-W2, -4), (0, 1), D + 4); right = Wall((W2, D), (0, -1), D + 4); floor(c); door = lambda X, Z: (np.abs(X - W2) < DOOR) & ((Z < SPRING) | (np.hypot(X - W2, Z - SPRING) < DOOR)); closed = occ == "order"
    fondant_wall(back, 0, 2 * W2, door, 1); hw = W2 - DOOR
    for sx, wl, d in ((0, back, 0), (1, back, W2 + DOOR)): o = crust(hw, 1.62, 0, c, (.46, .82, 1.18), seed=3 + sx); o.matrix_world = Matrix.Translation((-W2 + d, D, 0))
    for wl, sd in ((left, 5), (right, 6)):
        o = crust(D + 4, 1.62, 0, c, (.46, .82, 1.18), seed=sd, cell=.014); r = math.atan2(wl.t[1], wl.t[0]); o.matrix_world = Matrix.Translation((*wl.p0, 0)) @ Matrix.Rotation(r, 4, "Z")
        cs = [4 + 1.0, 4 + 4.0, 4 + 7.0, 4 + 10.0]; f = (lambda y: y) if wl is left else (lambda y: D + 4 - y); mids = [f(q) for q in (6.5, 9.5, 12.5)]
        fondant_wall(wl, 0, D + 4, None, sd, panels=[(m, 1.98, 4.75, .95, "arch") for m in mids])
        for q in cs: column(wl, f(q), 1.60, HT - .90)
        for j, m_ in enumerate(mids):
            along(wl, dense(arch(1.0, 3.80, 1.98, m_)), M["pipe"], .27, .10, .08); row(wl, m_ - 1.0, m_ + 1.0, 1.96, .08, M["pipe"], .27, .10); fl = fleur(M["pipe"], 1.0); place(fl, wl.frame(m_, 2.95, .05, scale=1.25)); place(fl, wl.frame(m_, 2.95, .05, spin=math.pi, scale=1.0)); sc = [scroll(M["pipe"], .62, k, r=.075) for k in (1, -1)]
            for k in (0, 1): place(sc[k], wl.frame(m_ + (.42 if k == 0 else -.42), 3.6, .05)); place(sc[1 - k], wl.frame(m_ + (.42 if k == 0 else -.42), 2.36, .05, spin=math.pi))
            place(hide(rosette(M["acc"], .24)), wl.frame(m_, 2.97, .10)); place(hide(ball(M["gold"], .07, 20)), wl.frame(m_, 2.97, .30))
        cornice(wl, 0, D + 4, 12); row(wl, 0, D + 4, 1.60, .10, M["pipe"], .34, .13); row(wl, 0, D + 4, .02, .06, M["pipe"], .40, .16, on="top")
    for a, b in ((0, W2 - DOOR - .5), (W2 + DOOR + .5, 2 * W2)): row(back, a, b, 1.60, .10, M["pipe"], .34, .13); row(back, a, b, .02, .06, M["pipe"], .40, .16, on="top")
    cornice(back, 0, 2 * W2, 9)
    for s in (-1, 1): column(back, W2 + s * 2.06, 1.60, HT - .90, .17)
    doorway(back, c, closed); plaque(back, NEXT[occ], 4.95, 4.0 if occ == "foyer" else 3.3, 1.12 if occ == "foyer" else .86, "#5a2413" if occ != "shower" else "#4b2c78", occ == "foyer")
    if occ == "foyer":
        for s in (-1, 1): swag(back, W2 + s * 3.95 - 1.45, W2 + s * 3.95 + 1.45, 4.55, .95, seed=3 + s); swag(back, W2 + s * 3.95 - 1.0, W2 + s * 3.95 + 1.0, 3.1, .6, seed=8 + s, small=True)
        ro = hide(rosette(M["pipe"], .34)); r2 = hide(ball(M["deep"], .11, 24))
        for s in (-1, 1):
            for q in (-1.45, 1.45): place(ro, back.frame(W2 + s * 3.95 + q, 4.55, .16)); place(r2, back.frame(W2 + s * 3.95 + q, 4.55, .42))
    else:
        for x in FRAMES if occ != "order" else (): 
            place(hide(rosette(M["acc"], .16)), back.frame(W2 + x, 4.16, .10)); place(hide(ball(M["gold"], .05, 16)), back.frame(W2 + x, 4.16, .24))
            for s in (-1, 1): t = np.linspace(0, 1, 30); sweep(back.wall(W2 + x + s * .55 * t, 4.14 - .36 * t ** .8, .13 + 0 * t), .032, 6, .4, twist=9, m=M["pipe"], name="hook")
    ceiling(c)


def room(occ, k, spp):
    light(); t0 = time.time(); build(occ); shell_ = visible(); c = NOW["c"]; sd = SIDE[occ]; spots = [(-3.6, 6.6), (3.6, 6.6)] if occ == "foyer" else [(0, 7.2)] if occ == "order" else [(PLINTH[0] * -sd, PLINTH[1])]
    show = []
    for i, (x, y) in enumerate(spots):
        def both():
            h = plinth(c); new = group(CAKE[occ], 0, 0, h); q = {"christening": .86, "wedding": .88, "shower": .92}.get(occ, 1)
            for o in new:
                if o.parent is None: o.matrix_world = Matrix.Translation((0, 0, h)) @ Matrix.Scale(q, 4) @ Matrix.Translation((0, 0, -h)) @ o.matrix_world
        show.append(group(both, x, y))
    ex = []
    if occ not in ("foyer", "order"):
        for x in FRAMES: ex += frame_parts(Matrix.Translation((x, D - .11, FZ - .93)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
        for s in (-1, 1): ex += barrier(s * 3.98, D - 1.5, 2.9)
    if occ != "foyer": b_ = barrier(spots[0][0], spots[0][1] - 1.55, 2.3); NOW["nb"] = len(b_); ex += b_
    print("built", occ, round(time.time() - t0), "s", len(visible()), "objects", flush=True); stuff = sum(show, []) + ex
    for o in stuff: o.visible_camera = False
    parts = os.environ.get("PARTS", "ab s").split() ; parts = "".join(parts); n = int(os.environ.get("TILES", "2"))
    if "a" in parts: snap(f"{occ}_0", 0, CAMS[0], EYE, k, spp, (-TANH, TANH, -TANH, TANH), n)
    if "b" in parts: snap(f"{occ}_1", 0, CAMS[1], EYE, k, spp, (-TANH, TANH, -TANH, TANH), n)
    if "s" in parts:
        for o in shell_: o.visible_camera = False
        for o in show[0]: o.visible_camera = True
        sprite(f"cake_{occ}", *spots[0], k, spp)
        if occ == "birthday": NOW.update(show=show[0], spot=spots[0], shell=shell_); cut(k, spp)
        for o in show[0]:
            try: o.visible_camera = False
            except ReferenceError: pass
    if "f" in parts:
        for o in bpy.context.scene.objects: o.visible_camera = False
        for o in ex: o.visible_camera = True
        d = 4.6; x = FRAMES[2]; q = 1.0; snap(f"frame_{occ}", x, D - d, FZ, k * 2.1, spp, (-.92 / d, .92 / d, -1.04 / d, 1.04 / d))
        if occ == "birthday":
            for o in ex: o.visible_camera = o in ex[-NOW["nb"]:]
            y = spots[0][1] - 1.55; d = 3.6; snap("rope", spots[0][0], y - d, 1.7, k * 1.5, spp, (-1.5 / d, 1.5 / d, -1.95 / d, -.42 / d))


SHOT = dict(d=4.9, z=2.35, x0=-1.45, x1=1.45, z0=-.80, z1=4.35)            # the stop in front of a showpiece
def sprite(name, x, y, k, spp, **o):
    s = {**SHOT, **o}; d = s["d"]; snap(name, x, y - d, s["z"], k * 1.45, spp, (s["x0"] / d, s["x1"] / d, (s["z0"] - s["z"]) / d, (s["z1"] - s["z"]) / d))


def cut(k, spp):
    """rebuild the vase at the origin, slice it, then stand everything back on its spot"""
    x, y = NOW["spot"]; keep = set(o.name for o in bpy.context.scene.objects)
    for o in NOW["show"]: bpy.data.objects.remove(o)
    others = [o for o in bpy.context.scene.objects if o.type == "MESH" and not o.hide_render]
    for o in others: o["keep"] = 1
    pl = group(lambda: plinth(NOW["c"]), x, y)
    for o in pl: o["keep"] = 1
    n0 = set(bpy.context.scene.objects); urn()
    for o in set(bpy.context.scene.objects) - n0:
        if o.name.startswith(("candle", "wick")): o["keep"] = 1
    hold, Dn = cut_urn(); bpy.context.view_layer.update(); new = [o for o in bpy.context.scene.objects if o not in n0 and not o.hide_render]; wedge = [o for o in new if o.parent == hold]; base = Matrix.Translation((x, y, 1.22))
    for o in new:
        if o.parent is None: o.matrix_world = base @ o.matrix_world
    hold.matrix_world = base; bpy.context.view_layer.update()
    for o in wedge: o.hide_render = True
    sprite("urn_cut", x, y, k, spp); body_ = [o for o in new if o.type == "MESH" and o not in wedge] + pl
    for o in body_: o.visible_camera = False
    for o in wedge: o.hide_render = False
    piv = Vector((*Dn, 0)) * .5; N = 8
    for i in range(N):
        u = i / (N - 1); out = .7 * u; hold.matrix_world = base @ Matrix.Translation(piv + Vector((*Dn, 0)) * out) @ Matrix.Rotation(math.radians(58 * u), 4, "Z") @ Matrix.Translation(-piv); bpy.context.view_layer.update(); c_ = piv + Vector((*Dn, 0)) * out
        sprite(f"urn_slice_{i}", x, y, k, max(10, spp * 2 // 3), x0=c_.x - .85, x1=c_.x + 1.25, z0=.70, z1=4.80)


# ---------- biscuits, icing words and edges for the page ----------
def mui(k, spp):
    flat(); gold(); paint("foyer"); cell = .009; cr, gr, choc = ic("#fdf1de", bump=.03), ic("#1f5a40", rough=.22, bump=.02), ic("#4a2314", rough=.25, bump=.02)
    pill = lambda w, h, r: shape(w, h, cell, lambda d, q: d.rounded_rectangle([*q(-w / 2 + .03, h - .03), *q(w / 2 - .03, .03)], r / cell * 2, fill=255)); slab = lambda w, h, r, ice, seed=1: lambda: cookie(pill(w, h, r), cell, ice, .10, .13, seed, -w / 2, h / 2)
    moved(-3.1, 2.0, slab(2.6, .86, .36, cr)); moved(0, 2.0, slab(2.6, .86, .36, gr, 4))
    def well():
        w, h = 2.6, .86; a = pill(w, h, .20); H1, c = puff(a, cell, .09, .10, 1.5); d = ndi.distance_transform_edt(a > .5) * cell; q = np.clip((d - .13) / .05, 0, 1); H1 = H1 - .075 * q ** 1.5 * (3 - 2 * q); field(H1, cell, cr, -w / 2, h / 2, cut=ndi.binary_dilation(c))
    moved(3.1, 2.0, well)
    def disc(draw):
        def f():
            w = 1.02; z = cookie(shape(w, w, cell, lambda d, q: d.ellipse([*q(-.48, .99), *q(.48, .03)], fill=255)), cell, cr, .10, .13, 8, -w / 2, w / 2)
            for p in draw: sweep(spline(p, 60), .048 * np.clip(np.sin(np.linspace(0, np.pi, 60)) * 4 + .45, 0, 1), m=choc, name="line").location = (0, 0, z + .01)
        return f
    moved(-3.8, .85, disc([[(.13, .24, 0), (-.05, .06, 0), (-.13, 0, 0), (-.05, -.06, 0), (.13, -.24, 0)]])); moved(-2.6, .85, disc([[(-.13, .24, 0), (.05, .06, 0), (.13, 0, 0), (.05, -.06, 0), (-.13, -.24, 0)]]))
    place(hide(ball(M["gold"], .22, 48)), at(-1.2, .85, .2)); place(hide(rosette(M["pipe"], .34)), at(-.1, .85, 0)); place(hide(ball(M["gold"], .08, 24)), at(-.1, .85, .26))
    for i, (t, w, m) in enumerate((("Crafty Cakes", 2.9, gr), ("The rooms", 1.72, choc), ("Gallery", 1.22, choc), ("Order a cake", 2.0, choc))): o = text_puff(t, os.environ["CK_FONT"] if i == 0 else HAND, w, m, .06); o.location = ((-2.8, -.30, 1.45, 3.3)[i], -.40, 0)
    catcher(); snap_flat("ui", -4.5, 4.5, -1.0, 2.55, 190 * k, spp)


def snap_flat(name, x0, x1, y0, y1, ppu, spp, elev=90):
    T_.locked = turn_lock; shot(name, x0, x1, y0, y1, ppu, spp, elev=elev)


def biscuit(k, spp):
    """a butter biscuit with a scalloped edge and flood icing, cut into nine for labels of any size"""
    flat(); gold(); paint("foyer"); s = 4.8; cell = .0105; p = 3.63 / 11
    def f(d, q):
        d.rectangle([*q(-s / 2 + .22, s - .22), *q(s / 2 - .22, .22)], fill=255); r = .185
        for i in range(-6, 7):
            for a, b in ((i * p, s - .22), (i * p, .22), (-s / 2 + .22, s / 2 + i * p), (s / 2 - .22, s / 2 + i * p)): 
                if abs(a) < s / 2 and 0 < b < s: d.ellipse([*q(a - r, b + r), *q(a + r, b - r)], fill=255)
        for a in (-1, 1):
            for b in (.27, s - .27): d.ellipse([*q(a * (s / 2 - .27) - .25, b + .25), *q(a * (s / 2 - .27) + .25, b - .25)], fill=255)
    im = shape(s, s, cell, f); global noise; import extras as E_; z = E_.cookie(im, cell, None, H=.15, seed=4, x0=-s / 2, y0=s / 2); w = s - .98
    a = shape(s, s, cell, lambda d, q: d.rounded_rectangle([*q(-w / 2, s / 2 + w / 2), *q(w / 2, s / 2 - w / 2)], .16 / cell * 2, fill=255)); H, c = puff(a, cell, .07, .07, 1.5); field(H + .13, cell, ic("#fdf3e2", bump=.02), -s / 2, s / 2, cut=ndi.binary_dilation(c))
    b = hide(ball(ic("#7a4416", rough=.9), .030, 12)); g = hide(ball(M["gold"], .030, 16)); sh = [hide(shell(M["pipe"], L=.155, R=.06, seed=i)) for i in range(3)]
    for a in range(4):
        R_ = Matrix.Rotation(a * math.pi / 2, 4, "Z")
        for i in range(-5, 6): place(b, R_ @ at(i * p, s / 2 - .27, .145))
        for i in range(33): place(sh[i % 3], R_ @ at((i - 16) * p / 3, w / 2, .17))
        place(g, R_ @ at(w / 2 - .02, w / 2 - .02, .26))
    catcher(); snap_flat("biscuit", -2.4, 2.4, -2.4, 2.4, 130 * k, spp)


def edges(k, spp):
    """the cornice for the top of the page, and the cut foot of a wall, both repeating"""
    light(); paint("foyer"); M["acc"] = ic("#2f6a4e"); wl = Wall((0, 0), (1, 0), 8); cornice(wl, 0, 8, 8); field(np.full((60, 400), .05), .02, ic("#fdf1de", bump=.03), 0, HT + .02, name="board"); wl.put(bpy.data.objects["board"], 0); T_.tile(); snap_flat("pelmet", 0, 8, HT - 1.45, HT + .0, 130 * k, spp, 0)
    light(); c = paint("foyer"); wl = Wall((0, 0), (1, 0), 8); fondant_wall(wl, 0, 7.975, None, 1, top=2.4); o = crust(8, 1.62, 0, c, (.46, .82, 1.18)); row(wl, 0, 8, 1.60, .10, M["pipe"], .34, .13); row(wl, 0, 8, .02, .06, M["pipe"], .40, .16, on="top"); T_.tile(); snap_flat("foot", 0, 8, .0, 2.2, 130 * k, spp, 0)
    light(); paint("foyer"); wl = Wall((0, 0), (1, 0), 8); column(wl, 0, 0, 5.6, .21); snap_flat("column", -.45, .45, 0, 5.62, 110 * k, spp, 0)


if __name__ == "__main__":
    k = float(sys.argv[2]); spp = int(sys.argv[3]); f, a = (sys.argv[1] + ":").split(":")[:2]
    for x in a.split(","): globals()[f](*([x] if x else []), k, spp)
