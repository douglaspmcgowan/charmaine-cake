"""Flat interface parts and the cut sponge. usage: parts.py sheet|sponge out.png width samples"""
import sys, os, math
MODE, OUTP, W0, SPP0 = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
KIT = "/home/user/charmaine-cake/kitchen"; sys.path.insert(0, KIT); src = open(KIT + "/photo.py").read()
sys.argv = ["photo.py", OUTP, "100", "100", "4"]; exec(src[:src.index("# ---------- tier wall")])
reset(power=0, world=.0); S = bpy.context.scene; S.cycles.samples = SPP0
def area(loc, target, size, e, c):
    d = bpy.data.lights.new("a", "AREA"); d.shape = "RECTANGLE"; d.size, d.size_y = size; d.energy = e; d.color = c; o = bpy.data.objects.new("a", d); S.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (Vector(loc) - Vector(target)).to_track_quat("Z", "Y").to_euler()
S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"; S.view_settings.exposure = .55
w = bpy.data.worlds.new("w2"); S.world = w; w.use_nodes = True; b = w.node_tree.nodes["Background"]; b.inputs[0].default_value = (.75, .62, .58, 1); b.inputs[1].default_value = .42
IV, PK, CH = "#f3dcb8", "#e98299", "#2a0f08"
import fcntl
def lock():
    if os.environ.get("DRY"): print("RENDER dry"); sys.exit()
    globals()["LK"] = open("/tmp/claude-0/s/586347289971/scratchpad/render.lock", "a"); fcntl.flock(LK, fcntl.LOCK_EX)
def sun(p, ang_=9):
    sd = bpy.data.lights.new("s", "SUN"); sd.energy = p; sd.angle = math.radians(ang_); sd.color = (1, .90, .77); so = bpy.data.objects.new("s", sd); S.collection.objects.link(so); so.rotation_euler = Vector((-.62, .62, .62)).to_track_quat("Z", "Y").to_euler()

if MODE == "sheet":
    sun(3.1); area((-9, 9, 12), (0, 0, 0), (7, 7), 900, (1, .95, .9)); wall()
    iv, pk, ch = butter(IV, .16, .03), butter(PK, .16, .03), butter("#4a1d12", .16, .02)
    fond = butter("#f6ead8", .06, .05); gold = mat("#e8b04c", rough=.22); gold.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1
    pearl = mat("#fff4e6", rough=.2, sss=.5, scale=.05, coat=.8); choc = mat(CH, rough=.17, sss=.12, scale=.03, coat=.9); cook = mat("#ffffff", rough=.78, sss=.3, scale=.03, attr="col", bump=.35, bscale=9, spec=.25)
    sh, shp = variants(p_shell, iv, 7), variants(p_shell, pk, 5)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, location=(0, 0, -50)); pe = bpy.context.object; bpy.ops.object.shade_smooth(); pe.data.materials.append(pearl); go = inst(pe, (0, 0, -50), m=gold)
    rng = np.random.default_rng(2); J = lambda s: float(rng.normal(0, s))
    def even(P, step):
        P = np.vstack([P, P[:1]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = round(s[-1] / step); u = np.arange(n) / n * s[-1]
        q = np.stack([np.interp(u, s, P[:, k]) for k in (0, 1)], 1); d = np.roll(q, -1, 0) - np.roll(q, 1, 0); return q, np.arctan2(d[:, 1], d[:, 0])
    def pipe_round(cx, cy, P, vs, s, step, z=0):
        q, t = even(P, step)
        for (x, y), a in zip(q, t): inst(vs[rng.integers(len(vs))], (cx + x + J(.006), cy + y + J(.006), z), a + J(.06) + math.pi, s * (1 + J(.04)))
    def beads(cx, cy, P, o, r, z=0, k=2.0):
        for x, y in even(P, r * k)[0]: inst(o, (cx + x, cy + y, z + r * .5), 0, r)
    T = np.linspace(0, 2 * np.pi, 720, endpoint=False)
    oval = lambda a, b: np.c_[a * np.cos(T), b * np.sin(T)]
    def rrect(a, b, r):
        c = [(a - r, b - r, 0), (-a + r, b - r, 1), (-a + r, -b + r, 2), (a - r, -b + r, 3)]; return np.vstack([np.c_[x + r * np.cos(np.linspace(0, np.pi / 2, 40) + q * np.pi / 2), y + r * np.sin(np.linspace(0, np.pi / 2, 40) + q * np.pi / 2)] for x, y, q in c])
    def arch(a, b): 
        u = np.linspace(0, np.pi, 200); r = .18; k = np.linspace(0, np.pi / 2, 20)
        return np.vstack([np.c_[a * np.cos(u), b - a + a * np.sin(u)], np.c_[-a + r - r * np.cos(k), -b + r - r * np.sin(k)], np.c_[a - r + r * np.sin(k), -b + r - r * np.cos(k)]])
    def dens(P, n=1600): return even(P, 1)[0] if False else P
    from PIL import Image, ImageDraw
    def poly(P, X, Y):
        c = X[0, 1] - X[0, 0]; im = Image.new("L", X.shape[::-1]); ImageDraw.Draw(im).polygon([((x - X[0, 0]) / c, (Y[0, 0] - y) / c) for x, y in P], fill=1); return np.asarray(im) > 0
    def slab(cx, cy, w_, h_, fn, R, H, m, cell=.012, soft=1.6, power=2.0, extra=None, col=None):
        nx, ny_ = int(w_ / cell), int(h_ / cell); X, Y = np.meshgrid((np.arange(nx) + .5) * cell - w_ / 2, h_ / 2 - (np.arange(ny_) + .5) * cell)
        M = fn(X, Y); h, cut = puff(M, cell, R, H, soft, power)
        if extra is not None: h = h + extra(X, Y, h) * cut
        o = field(np.maximum(h, 0), cell, m, cut=ndi.binary_dilation(cut), colors=col(X, Y, h) if col else None); o.location = (cx, cy, 0); return o
    inside_ = lambda P: (lambda X, Y: poly(P, X, Y))
    ringm = lambda A, B: (lambda X, Y: inside_(A)(X, Y) & ~inside_(B)(X, Y))
    soften = lambda s, k=6: (lambda X, Y, h: s * noise(1024, k, 3)[:X.shape[0], :X.shape[1]] if max(X.shape) <= 1024 else 0 * X)
    # frames: 4 x 4.6 cells along the top row
    y0 = 2.55
    o1 = oval(1.42, 1.76); slab(-6, y0, 4, 4.6, ringm(oval(1.66, 2.0), oval(1.30, 1.64)), .16, .15, fond); beads(-6, y0, oval(1.66, 2.0), go, .062, .02); beads(-6, y0, oval(1.33, 1.67), go, .034, .10)
    pipe_round(-6, y0, oval(1.49, 1.83), sh, .17, .185, .10)
    a_ = arch(1.55, 1.95); slab(-2, y0, 4, 4.6, ringm(arch(1.60, 2.0), arch(1.28, 1.68)), .16, .12, fond); pipe_round(-2, y0, arch(1.56, 1.96), sh, .29, .30); pipe_round(-2, y0, arch(1.31, 1.71), shp, .17, .175, .06)
    sc = (1.74 + .11 * np.abs(np.sin(T * 9)) ** .8)[:, None] * np.c_[np.cos(T), np.sin(T)]
    slab(2, y0, 4, 4.6, ringm(sc, oval(1.32, 1.32)), .10, .11, fond); beads(2, y0, oval(1.36, 1.36), pe, .072, .05); beads(2, y0, sc * .955, pe, .032, .10); pipe_round(2, y0, oval(1.55, 1.55), variants(p_shell, butter("#a9d8d8", .16, .03), 4), .15, .16, .09)
    slab(6, y0, 4, 4.6, ringm(rrect(1.62, 1.62, .3), rrect(1.28, 1.28, .14)), .15, .13, choc)
    q, _ = even(rrect(1.52, 1.52, .28), .012); s_ = np.arange(len(q)) * .012; L = s_[-1] + .012; k_ = round(L / .33)
    for ph in (0, np.pi):
        a = s_ / L * k_ * 2 * np.pi + ph; d = np.roll(q, -1, 0) - np.roll(q, 1, 0); d /= np.linalg.norm(d, axis=1, keepdims=True); nn = np.c_[-d[:, 1], d[:, 0]]; r = .075
        P = np.c_[6 + q[:, 0] + nn[:, 0] * r * np.cos(a), y0 + q[:, 1] + nn[:, 1] * r * np.cos(a), .16 + r * np.sin(a)]; sweep(np.vstack([P, P[:3]]), .088, 5, .2, m=iv)
    # plaque, biscuit button, chocolate dock, round biscuit, smear, cherry, knife: lower rows
    slab(-5.4, -1.35, 5, 3.1, inside_(rrect(2.25, 1.32, .34)), .24, .20, fond, soft=2.5, extra=soften(.006)); beads(-5.4, -1.35, rrect(2.16, 1.23, .30), pe, .045, .13, 2.05)
    base, brown, pale = np.array(lin("#d99b4e")), np.array(lin("#9c5a20")), np.array(lin("#efc27e"))
    def bis(X, Y, h):
        n = noise(1024, 9, 5)[:X.shape[0], :X.shape[1]]; n2 = noise(1024, 60, 6)[:X.shape[0], :X.shape[1]]; k = np.clip(1 - h / .17 + .10 * n, 0, 1)[..., None]; c_ = base * (1 - k) + brown * k; q_ = np.clip(.18 + .16 * n + .07 * n2, 0, .5)[..., None]; return c_ * (1 - q_) + pale * q_
    crumbx = lambda X, Y, h: .005 * noise(1024, 40, 8)[:X.shape[0], :X.shape[1]] + .004 * noise(1024, 6, 9)[:X.shape[0], :X.shape[1]]
    def scal(P, step, d):
        q, t = even(P, .01); L = len(q) * .01; k = round(L / step); s_ = np.arange(len(q)) / len(q) * k * np.pi; return q + np.c_[np.sin(t), -np.cos(t)] * (d * np.abs(np.sin(s_)))[:, None]
    slab(-.1, -.85, 5, 2.0, inside_(scal(rrect(2.08, .66, .30), .235, .09)), .20, .19, cook, extra=crumbx, col=bis, soft=2)
    slab(4.0, -.85, 2.2, 2.2, inside_(scal(oval(.80, .80), .24, .09)), .20, .19, cook, extra=crumbx, col=bis, soft=2)
    slab(-.1, -2.65, 5, 1.6, inside_(rrect(2.28, .62, .12)), .16, .22, choc, power=1.6, extra=lambda X, Y, h: -.05 * ((np.abs(np.abs(X) - 2.10) < .018) & (np.abs(Y) < .46) | (np.abs(np.abs(Y) - .46) < .018) & (np.abs(X) < 2.1)))
    cherry_src = src[src.index("def cherry("):src.index("nK = 10")]; exec(cherry_src, globals()); globals()["gold"] = gold
    c = cherry(1); c.scale = (.36,) * 3; c.location = (6.6, -1.15, .34); c.rotation_euler = (.75, .15, .3)
    stk = noise(1024, 30, 4, aniso=(1, .05))
    def smear(X, Y):
        e = noise(1024, 60, 12, aniso=(.03, 1))[:X.shape[0], :1] * .16; return (np.abs(Y + .05 * np.sin(X * 1.5)) < 1.02 - .10 * np.abs(X / 2) ** 3) & (X > -1.72 + .4 * e) & (X < 1.66 + e)
    slab(4.3, -3.15, 4.2, 2.3, smear, .12, .10, butter("#e9e2dc", .08, .03), extra=lambda X, Y, h: .017 * stk[:X.shape[0], :X.shape[1]], soft=1.2)
    steel = mat("#d8dade", rough=.16); steel.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1; hand = mat("#5a2415", rough=.3, coat=.6, sss=.05)
    kn = np.array([(-6.9, -3.62), (-3.0, -3.62), (-2.6, -3.75), (-2.35, -4.0), (-2.6, -4.12), (-6.9, -4.12)]) + [4.7, 3.87]
    slab(-4.7, -3.87, 5, 1, inside_(kn), .22, .05, steel, soft=.6); slab(-7.3, -3.84, 1.5, .7, inside_(rrect(.62, .19, .13)), .19, .18, hand)
    S.render.use_border = S.render.use_crop_to_border = True; S.render.border_min_x, S.render.border_max_x = 0, 1
    for q, (y0_, y1_) in enumerate([(0, 1)]):
        lock(); S.render.border_min_y, S.render.border_max_y = y0_, y1_; shoot("x", 16, 10, W0 / 16, 0, 0.0); os.replace(OUT + "/x.png", OUTP + ".png"); fcntl.flock(LK, fcntl.LOCK_UN)
else:                                                 # torn sponge, vertically and horizontally periodic
    N_ = 1024; g = np.random.default_rng(3); sz = 10.24; cell = sz / N_; f = lambda k, s: noise(N_, k, 100 + s)
    Y, X = np.mgrid[0:N_, 0:N_] * cell; warp = .07 * f(3, 1) + .035 * f(18, 2)
    def band(c, th): d = (Y - c - warp + sz / 2) % sz - sz / 2; return np.abs(d) < th / 2 * (1 + .16 * f(8, int(c * 10)))
    cream_ = band(3.55, .85) | band(8.55, .80); jam = band(2.95, .42); gan = band(9.12, .36); dark_s = ((Y - warp) > 3.9) & ((Y - warp) < 8.4)
    pores = np.zeros((N_, N_))
    for cnt, dep, s in ((150, 1.0, 1), (900, .62, 2), (5200, .36, 3)):
        d_, _i = worley(N_, cnt, 7 + s); rad = N_ / math.sqrt(cnt) * (.36 + .13 * f(14, 20 + s)); pores = np.maximum(pores, dep * np.sqrt(np.clip(1 - (d_ / np.maximum(rad, 1)) ** 2, 0, 1)) * (f(8, 30 + s) > -.35))
    pores = ndi.gaussian_filter(pores, .8, mode="wrap"); fl = .5 * f(55, 40) + .35 * f(120, 41) + .3 * f(240, 42)
    soft = cream_ | jam | gan; hs = -.30 * pores + .045 * fl + .06 * f(6, 43); sm = noise(N_, 60, 9, aniso=(1, .12)); hc = .10 + .022 * sm + .05 * f(7, 45); hj = .08 + .055 * f(22, 46)
    H_ = np.where(jam | gan, hj, np.where(cream_, hc, hs)); H_ = np.where(ndi.binary_dilation(soft, iterations=3), ndi.gaussian_filter(H_, 2.2, mode="wrap"), H_)
    L = lambda h: np.array(lin(h)); D = dark_s[..., None]; base = np.where(D, L("#7a3a20"), L("#efb95f")); dk = np.where(D, L("#3d170c"), L("#b9762a")); pl = np.where(D, L("#a45c36"), L("#f9dd9a"))
    k = np.clip(pores * .62 + .10 * f(6, 50) + .05, 0, 1)[..., None]; col = base * (1 - k) + dk * k; q = np.clip(.28 * fl, 0, .5)[..., None]; col = col * (1 - q) + pl * q
    bl = ndi.gaussian_filter(jam.astype(float), 9, mode="wrap")[..., None] * .8; col = col * (1 - bl) + L("#a81f33") * bl
    for m_, c in ((cream_, "#f6e6cb"), (jam, "#8e0d22"), (gan, "#2a0f08")): col = np.where(m_[..., None], L(c), col)
    col = np.ascontiguousarray(col); wet = np.where(jam | gan, .10, np.where(cream_, .42, .86)); t = 1.25; idx = np.arange(int(-N_ * .06), int(N_ * 1.06)) % N_
    ext = lambda a: a[idx][:, idx]; m = mat("#ffffff", rough=.8, sss=.75, scale=.12, attr="col", spec=.3); n, l = m.node_tree.nodes, m.node_tree.links; at = n.new("ShaderNodeVertexColor"); at.layer_name = "wet"; l.new(at.outputs["Color"], n["Principled BSDF"].inputs["Roughness"])
    o = field(ext(H_), cell, m, colors=ext(col)); wv = ext(wet).ravel(); a = o.data.color_attributes.new("wet", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", np.c_[wv, wv, wv, np.ones_like(wv)].astype(np.float32).ravel())
    sun(3.0, 12); lock(); shoot("y", sz, sz, W0 / sz); os.replace(OUT + "/y.png", OUTP)
print("RENDER ok")
