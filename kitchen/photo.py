"""Photoreal study: a piped buttercream cake, cut open, shot like food photography.
usage: STYLE=photo|hyper|porcelain|film|clay|paint PASS=|normal|albedo photo.py out.png width height samples"""
import sys
from kit import *
from mathutils import Matrix
out, W, H_, SPP = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
STYLE, PASS = os.environ.get("STYLE", "photo"), os.environ.get("PASS", "")
FILM, CLAY, CHINA, HYPER, PAINT = (STYLE == k for k in ("film", "clay", "porcelain", "hyper", "paint"))
FINE = 0 if FILM else .35 if CHINA else .6 if HYPER else 1        # how much natural irregularity survives
rng = np.random.default_rng(4)
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
R, H, CUT = 1.0, 1.02, math.radians(37)          # tier radius, height, half-angle of the missing slice

# ---------- materials ----------
def butter(c, bump=.22, scatter=.05):
    """whipped butter: scattering, waxy sheen, trapped air bubbles, slight grain"""
    if CHINA: return mat("#f6f3ee", rough=.07, sss=.25, scale=.03, coat=1, spec=.6)
    if FILM: return mat(c, rough=.36, sss=1.0, scale=scatter * 2.2, spec=.45, coat=.25)
    if CLAY: return mat(c, rough=.74, sss=.25, scale=.012, bump=.9, bscale=9, spec=.25)
    m = mat(c, rough=.43, sss=1.0, scale=scatter, spec=.42)
    n, l = m.node_tree.nodes, m.node_tree.links; p = n["Principled BSDF"]
    co = n.new("ShaderNodeTexCoord")
    a = n.new("ShaderNodeTexNoise"); a.inputs["Scale"].default_value = 34; a.inputs["Detail"].default_value = 7; a.inputs["Roughness"].default_value = .62
    v = n.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 46; v.inputs["Randomness"].default_value = 1
    r = n.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = .06; r.inputs["From Max"].default_value = .17
    b1 = n.new("ShaderNodeBump"); b1.inputs["Strength"].default_value = bump; b1.inputs["Distance"].default_value = .02
    b2 = n.new("ShaderNodeBump"); b2.inputs["Strength"].default_value = .16; b2.inputs["Distance"].default_value = .012
    for x in (a, v): l.new(co.outputs["Object"], x.inputs["Vector"])
    l.new(a.outputs[0], b1.inputs["Height"]); l.new(v.outputs["Distance"], r.inputs["Value"]); l.new(r.outputs[0], b2.inputs["Height"])
    l.new(b1.outputs[0], b2.inputs["Normal"]); l.new(b2.outputs[0], p.inputs["Normal"])
    q = n.new("ShaderNodeMapRange"); q.inputs["To Min"].default_value = .32; q.inputs["To Max"].default_value = .58
    l.new(a.outputs[0], q.inputs["Value"]); l.new(q.outputs[0], p.inputs["Roughness"])
    if HYPER: q.inputs["To Min"].default_value = .16; q.inputs["To Max"].default_value = .30; b1.inputs["Strength"].default_value = bump * .4; b2.inputs["Strength"].default_value = .04; p.inputs["Coat Weight"].default_value = .45
    return m
PINK, IVORY = {"porcelain": ("#f3e6da", "#f3dcb8"), "hyper": ("#e8557d", "#ffe3c4"), "film": ("#ff8fae", "#fff0d6"), "clay": ("#e07c8c", "#f0dfbf"), "paint": ("#f191a8", "#fff1d2")}.get(STYLE, ("#e98299", "#f3dcb8"))
JAM, SPONGE = {"film": ("#d81f3f", "#ffcf6a"), "clay": ("#a82335", "#d9a45a")}.get(STYLE, ("#8e0d22", "#efb95f"))
pink, ivory, rose = butter(PINK, .10), butter(IVORY, .16, .011), butter(PINK, .16, .011)

# ---------- piping with a real open-star profile ----------
def pipe(path, radius, lobes=8, depth=.34, twist=0, m=None, seed=0, up=(0, 0, 1), rough=.012):
    P = np.asarray(path, float); N = len(P); r = np.broadcast_to(radius, (N,)); g = np.random.default_rng(seed)
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
    A = np.zeros_like(P); a = np.array(up, float); a -= T[0] * (a @ T[0]); A[0] = a / (np.linalg.norm(a) + 1e-9)
    for i in range(1, N): a = A[i-1] - T[i] * (A[i-1] @ T[i]); A[i] = a / (np.linalg.norm(a) + 1e-9)
    B = np.cross(T, A); seg = lobes * 16; ph = np.linspace(0, 2*np.pi, seg, endpoint=False)[None]
    q = lobes * (ph - np.linspace(0, twist, N)[:, None]) / 2
    ridge = 1 - depth * np.sqrt(np.sin(q) ** 2 + .012) * (.92 + .16 * ndi.gaussian_filter(g.standard_normal((N, seg)), (7, 1), mode=("nearest", "wrap")) * 4)
    soft = ndi.gaussian_filter(g.standard_normal((N, seg)), (9, 9), mode=("nearest", "wrap")); soft /= soft.std()
    tear = np.abs(np.cos(q)) ** 10 * np.clip(ndi.gaussian_filter(g.standard_normal((N, seg)), (1.3, 1), mode=("nearest", "wrap")) * 4, -1, .5)
    K = r[:, None] * (ridge + (.022 * soft + rough * 2.2 * tear) * FINE + (.045 * soft if CLAY else 0))
    Vv = P[:, None] + K[..., None] * (np.cos(ph)[..., None] * A[:, None] + np.sin(ph)[..., None] * B[:, None])
    i = np.arange(N-1)[:, None] * seg; j = np.arange(seg); k = (j+1) % seg
    return mesh("pipe", Vv.reshape(-1, 3), np.stack([i+j, i+k, i+seg+k, i+seg+j], -1).reshape(-1, 4), m)
def p_shell(m, seed):
    g = np.random.default_rng(seed); t = np.linspace(0, 1, 120); f = g.normal(1, .05, 4)
    prof = np.sin(np.pi * t ** (.50 * f[0])) ** .62 * (1 - .42 * t)
    z = .30 + .30 * np.sin(np.pi * np.clip(t * 1.1, 0, 1) ** .62) * f[1] - .22 * t
    return pipe(np.c_[.56 - 1.24 * t * f[2], .03 * np.sin(3 * t) * g.normal(), z], .47 * prof + .004, 9, .33, twist=g.normal() * .25, m=m, seed=seed)
def p_kiss(m, seed, turns=2.35):
    g = np.random.default_rng(seed); t = np.linspace(0, 1, 460); a = t * turns * 2 * np.pi + g.random() * 6; k = (1 - t) ** .85
    rr = .30 * k; lean = g.normal(0, .035, 2)
    P = np.c_[rr * np.cos(a) + lean[0] * t**2, rr * np.sin(a) + lean[1] * t**2, .17 + .80 * t ** 1.12]
    r = .245 * (.16 + .84 * k) * np.clip((1 - t) * 7, .0, 1) ** .55 * np.clip(t * 22, 0, 1) ** .5 + .002
    return pipe(P, r, 7, .40, twist=turns * 3.0, m=m, seed=seed)
def variants(f, m, n): 
    v = [f(m, 10 + i) for i in range(n)]
    for o in v: o.location = (0, 0, -50)
    return v
def put(o, a, r, z, s, spin=0, tilt=0, lift=0):
    """stand a wall-modelled piece on the side of the tier. a=0 faces the camera (-Y)"""
    out_ = Vector((math.sin(a), -math.cos(a), 0)); tan = Vector((math.cos(a), math.sin(a), 0))
    M = Matrix((tan, Vector((0, 0, 1)), out_)).transposed().to_4x4()
    M = M @ Matrix.Rotation(-tilt, 4, "X") @ Matrix.Rotation(spin, 4, "Z") @ Matrix.Scale(s, 4)
    M.translation = out_ * (r + lift) + Vector((0, 0, z)); c = o.copy(); c.matrix_world = M; S.collection.objects.link(c); return c
def gap(a, pad=0): a = (a + np.pi) % (2*np.pi) - np.pi; return abs(a) < CUT + pad

# ---------- tier wall: smoothed with a bench scraper, not perfectly ----------
nA, nZ = 1500, 380
A_ = np.linspace(CUT - .006, 2*np.pi - CUT + .006, nA); ny = noise(512, 46, 3, aniso=(9, 1)); nb = noise(512, 5, 5)
def samp(n, u, v): return ndi.map_coordinates(n, [(v % 1) * 512, (u % 1) * 512], order=1, mode="wrap")
prof = []; b = .07
for z in np.linspace(0, H - b, nZ - 120): prof.append((R, z))
for q in np.linspace(0, np.pi/2, 40): prof.append((R - b + b*np.cos(q), H - b + b*np.sin(q)))
for r_ in np.linspace(R - b, .0, 80): prof.append((r_, H))
prof = np.array(prof); s_ = np.r_[0, np.cumsum(np.hypot(*np.diff(prof, axis=0).T))]
U, Vv = np.meshgrid(A_ / (2*np.pi) * 3, s_ / 1.6); d = (.0030 * samp(ny, U, Vv) + .0075 * samp(nb, U, Vv)) * np.clip(prof[:, :1] / .45, 0, 1) * FINE
rr = prof[:, :1] + d * (prof[:, :1] > .2); zz = prof[:, 1:] + np.where(prof[:, :1] < R - b/2, d, 0)
vv = np.stack([rr*np.sin(A_), -rr*np.cos(A_), np.broadcast_to(zz, rr.shape)], -1).reshape(-1, 3)
i = np.arange(len(prof)*nA).reshape(len(prof), nA)
mesh("wall", vv, np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), pink)

# ---------- the inside ----------
def inside(sign, seed):
    w, h = 1000, 1020; g = np.random.default_rng(seed)
    x = (np.arange(w) + .5) / w * (R + .004); z = (np.arange(h) + .5) / h * (H + .003); X, Z = np.meshgrid(x, z)
    f = lambda k, s: noise(1024, k, seed*10 + s)[:h, :w]
    warp = .010 * f(5, 1) + .004 * f(22, 2)
    lay = [(.232, .056, .020), (.487, .062, .018), (.742, .054, .021)]           # centre, cream, jam (heights)
    cream_, jam_ = np.zeros_like(X, bool), np.zeros_like(X, bool)
    for q, (c, th, tj) in enumerate(lay):
        dz = Z - c - warp - .006 * np.sin(X * 7 + q * 2)
        cream_ |= np.abs(dz) < th/2 * (1 + .30 * f(9, 3 + q)); jam_ |= (dz > th/2*.8) & (dz < th/2 + tj * (1 + .5 * f(12, 7 + q)))
    coat = (X > R - .062 + .006 * f(12, 11)) | (Z > H - .062 + .006 * f(12, 12))
    # crumb: open bubbles of many sizes, torn walls between them, soft tooth marks of the knife
    pores = np.zeros((h, w))
    for cnt, dep, s in ((260, 1.0, 1), (1500, .62, 2), (7000, .36, 3)):
        d_, _ = worley(1024, cnt, seed*7 + s); d_ = d_[:h, :w]; rad = 1024 / math.sqrt(cnt) * (.36 + .13 * f(16, 20 + s))
        pores = np.maximum(pores, dep * np.sqrt(np.clip(1 - (d_ / np.maximum(rad, 1)) ** 2, 0, 1)) * (f(9, 30 + s) > -.35))
    pores = ndi.gaussian_filter(pores, .7)
    if FILM: pores = ndi.gaussian_filter(pores, 5) * 1.3
    fluff = (.15 if FILM else 1) * (.50 * f(60, 40) + .35 * f(130, 41) + .3 * f(260, 42))
    hs = -.030 * pores + .0052 * fluff + .006 * f(7, 43) + .0022 * np.sin(Z * 90 + 3 * f(4, 44))
    smear = noise(1024, 60, seed*3, aniso=(.12, 1))[:h, :w]
    hc = .006 + .0022 * smear + .003 * f(10, 45); hj = .010 + .005 * f(26, 46)
    soft = cream_ | coat
    Hh = np.where(jam_, hj, np.where(soft, hc, hs)); rim = np.clip(np.minimum((R - X) / .02, (H - Z) / .02), 0, 1); hc = hc * rim + .001
    Hh = np.where(jam_, hj, np.where(soft, hc, hs)); Hh = np.where(ndi.binary_dilation(soft | jam_, iterations=2) , ndi.gaussian_filter(Hh, 1.6), Hh)
    base = np.array(lin(SPONGE)); dark = np.array(lin("#b9762a")); pale = np.array(lin("#f9dd9a"))
    k = np.clip(pores * .62 + .10 * f(6, 50) + .05, 0, 1)[..., None]; col = base * (1 - k) + dark * k
    q = np.clip(.28 * fluff, 0, .5)[..., None]; col = col * (1 - q) + pale * q
    edge = np.min([np.abs(Z - c - s*(th/2 + tj*(s > 0))) for c, th, tj in lay for s in (-1, 1)], axis=0)
    toast = np.clip(1 - edge / .022, 0, 1)[..., None] * .42; col = col * (1 - toast) + np.array(lin("#c07a34")) * toast   # baked skin of each layer
    bleed = ndi.gaussian_filter(jam_.astype(float), 7)[..., None]; col = col * (1 - .75*bleed) + np.array(lin("#a81f33")) * .75*bleed
    col = np.where(cream_[..., None], lin(IVORY), col); col = np.where(jam_[..., None], np.array(lin(JAM)), col); col = np.where(coat[..., None], lin(PINK), col)
    a = sign * CUT; dr = np.array([math.sin(a), -math.cos(a), 0]); nn = np.array([-math.cos(a) * sign, -math.sin(a) * sign, 0])
    v = X[..., None] * dr + Z[..., None] * np.array([0, 0, 1.]) + Hh[..., None] * nn
    m = mat("#ffffff", rough=.8, sss=.75, scale=.035, attr="col", spec=.3); n, l = m.node_tree.nodes, m.node_tree.links
    at = n.new("ShaderNodeVertexColor"); at.layer_name = "wet"; l.new(at.outputs["Color"], n["Principled BSDF"].inputs["Roughness"])
    i = np.arange(h*w).reshape(h, w); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    o = mesh("inside", v.reshape(-1, 3), F if sign < 0 else F[:, ::-1], m, colors=col.reshape(-1, 3))
    wet = np.where(jam_, .10, np.where(soft, .42, .86)).ravel(); at = o.data.color_attributes.new("wet", "FLOAT_COLOR", "POINT")
    at.data.foreach_set("color", np.c_[wet, wet, wet, np.ones_like(wet)].astype(np.float32).ravel())
inside(-1, 1); inside(1, 2)

# ---------- decoration: every piece squeezed a little differently ----------
sh, ki = variants(p_shell, ivory, 9), variants(p_kiss, ivory, 6); shp = variants(p_shell, rose, 5)
J = lambda s: float(rng.normal(0, s))
def ring(vs, r, z, s, step, **k):
    n = round(2*np.pi*r/step)
    for i in range(n):
        a = (i + .5) / n * 2*np.pi + J(.004)
        if not gap(a, .02): put(vs[rng.integers(len(vs))], a, r, z + J(.003), s * (1 + J(.035)), spin=k.get("spin", 0) + J(.05), tilt=k.get("tilt", 0) + J(.04))
ring(sh, R - .02, .085, .150, .150); ring(shp, R - .01, .205, .088, .092)
ring(sh, R - .055, H + .005, .125, .128, tilt=.75)
nS = 9
for q in range(nS):                                # hanging swags, two layers, with a bead line below
    for vs, z0, drop, s, m_ in ((sh, .80, .25, .100, 11), (shp, .815, .145, .072, 13), (sh, .755, .325, .040, 24), (sh, .845, .045, .040, 15)):
        for j in range(m_):
            u = (j + .5) / m_; a = (q + u) / nS * 2*np.pi + CUT; z = z0 - drop * (1 - (2*u - 1) ** 2)
            if not gap(a, .03): put(vs[rng.integers(len(vs))], a, R - .012, z + J(.003), s*(1 + J(.05)), spin=math.atan(drop*4*(2*u - 1) / (2*np.pi/nS)) + J(.06))
    a = q / nS * 2*np.pi + CUT
    if not gap(a, .06): put(ki[q % 6], a, R - .02, .835, .165, spin=J(1))

def cherry(seed):
    g = np.random.default_rng(seed); u, v = np.meshgrid(np.linspace(0, 2*np.pi, 96, endpoint=False), np.linspace(0, np.pi, 64))
    r = 1 - .30 * np.exp(-(v / .34) ** 2) - .05 * np.exp(-((v - np.pi) / .3) ** 2) - .035 * np.exp(-((u - np.pi) / .16) ** 2) * np.sin(v) + .012 * np.sin(2*u + g.random()*6) * np.sin(v)
    P = np.stack([r*np.sin(v)*np.cos(u), r*np.sin(v)*np.sin(u), .94*r*np.cos(v)], -1).reshape(-1, 3)
    i = np.arange(64*96).reshape(64, 96); j = np.roll(i, -1, 1)
    o = mesh("cherry", P, np.stack([i[:-1], i[1:], j[1:], j[:-1]], -1).reshape(-1, 4), cherry.m)
    b_ = g.uniform(-.7, .7, 2); st = spline([(0, 0, .62), (.03, 0, 1.2), (.16 + b_[0]*.4, b_[1]*.3, 2.0), (.5 + b_[0], b_[1], 2.75)], 60)
    t = np.linspace(0, 1, 60); s = sweep(st, .052 - .012*np.sin(np.pi*t) + .05*np.clip(t - .93, 0, 1)*14, m=cherry.s); s.parent = o; return o
cherry.m = mat("#7d0315", rough=.10, sss=.5, scale=.10, coat=1, spec=.6)
if CLAY: cherry.m = mat("#a3182a", rough=.6, sss=.2, bump=.8, bscale=5)
if FILM: cherry.m = mat("#e0122f", rough=.14, sss=.6, scale=.12, coat=1)
gold = mat("#d99a3a", rough=.17); gold.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1
if CHINA: cherry.m = gold
cherry.s = mat("#6d6a26", rough=.5, sss=.2, bump=.3)
nK = 10
for q in range(nK):
    a = (q + .5) / nK * 2*np.pi
    if gap(a, .12): continue
    o = ki[q % 6].copy(); o.scale = (.27 * (1 + J(.04)),)*3; x, y = .70*math.sin(a), -.70*math.cos(a); o.location = (x, y, H - .01); o.rotation_euler = (0, 0, J(2)); S.collection.objects.link(o)
    c = cherry(q); c.scale = ((.135 if FILM else .098) * (1 + J(.05)),)*3; c.location = (x + J(.008), y + J(.008), H + .245); c.rotation_euler = (J(.22), J(.22), J(3))

if CHINA or HYPER:                                 # gilded or pearled details
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, location=(0, 0, -50)); pe = bpy.context.object; bpy.ops.object.shade_smooth(); pe.data.materials.append(gold)
    for z, n, sz in ((.268, 150, .0115), (.885, 170, .0095)):
        for q in range(n):
            a = q / n * 2*np.pi
            if not gap(a, .01): inst(pe, ((R + .006)*math.sin(a), -(R + .006)*math.cos(a), z), 0, sz)
    for q in range(nS):
        a = q / nS * 2*np.pi + CUT
        if not gap(a, .06): inst(pe, ((R + .135)*math.sin(a), -(R + .135)*math.cos(a), .835), 0, .030)
# ---------- table, plate, crumbs ----------
def lathe(pts, m, n=200):
    p = spline(np.array(pts), 160); a = np.linspace(0, 2*np.pi, n, endpoint=False); v = np.stack([p[:, :1]*np.cos(a), p[:, :1]*np.sin(a), np.broadcast_to(p[:, 1:], (160, n))], -1).reshape(-1, 3)
    i = np.arange(160*n).reshape(160, n); j = np.roll(i, -1, 1); return mesh("lathe", v, np.stack([i[:-1], j[:-1], j[1:], i[1:]], -1).reshape(-1, 4), m)
lathe([(.001, -.012), (.9, -.012), (1.28, -.010), (1.40, .012), (1.52, .040), (1.545, .030), (1.45, -.03), (1.0, -.09), (.6, -.10)], mat("#f1ece4", rough=.12, sss=.1, coat=.8))
cm = mat("#e9b06a", rough=.9, sss=.15, scale=.01, bump=.8, bscale=30); cb = []
for s in range(6):
    u, v = np.meshgrid(np.linspace(0, 2*np.pi, 28, endpoint=False), np.linspace(.01, np.pi-.01, 18)); r = 1 + .30*ndi.gaussian_filter(np.random.default_rng(s).standard_normal(u.shape), 1.3, mode=("nearest", "wrap"))*3
    i = np.arange(18*28).reshape(18, 28); j = np.roll(i, -1, 1); o = mesh("crumb", np.stack([r*np.sin(v)*np.cos(u), r*np.sin(v)*np.sin(u), .7*r*np.cos(v)], -1).reshape(-1, 3), np.stack([i[:-1], i[1:], j[1:], j[:-1]], -1).reshape(-1, 4), cm); o.location = (0, 0, -50); cb.append(o)
for q in range({"film": 26, "porcelain": 60, "hyper": 60}.get(STYLE, 110)):
    a = rng.normal(0, .42); r = abs(rng.normal(.62, .36)) + .1; s = .006 + .020 * rng.random() ** 4
    if r < 1.38: c = inst(cb[q % 6], (r*math.sin(a), -r*math.cos(a), -.008 + s*.5), (rng.random()*6, rng.random()*6, 0), s)
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -.10)); f = bpy.context.object; f.data.materials.append(mat({"hyper": "#7a1238", "porcelain": "#16302f", "film": "#ffb9a0", "clay": "#5f8f8a", "paint": "#f6efe2"}.get(STYLE, "#43131f"), rough={"porcelain": .22, "hyper": .18}.get(STYLE, .6), bump=.25 if STYLE == "photo" else 0, bscale=3))
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 9, 0), rotation=(math.pi/2, 0, 0)); f = bpy.context.object; f.data.materials.append(mat({"hyper": "#c2305f", "porcelain": "#1d4441", "film": "#ffc8b0", "clay": "#7fb0a8", "paint": "#f8f3e8"}.get(STYLE, "#5d1f2e"), rough=.9))

# ---------- light and lens ----------
w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.55, .42, .40, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .10
def area(loc, target, size, e, c):
    d = bpy.data.lights.new("a", "AREA"); d.shape = "RECTANGLE"; d.size, d.size_y = size; d.energy = e; d.color = c; o = bpy.data.objects.new("a", d); S.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (Vector(loc) - Vector(target)).to_track_quat("Z", "Y").to_euler()
warm = (1, .93, .84)
bgn = w.node_tree.nodes["Background"]
if STYLE == "photo":
    area((-3.6, -1.0, 3.2), (0, 0, .6), (1.9, 2.6), 150, warm); area((3.0, 2.6, 2.6), (0, 0, .8), (.9, 2.2), 60, (1, .86, .78)); area((1.9, -4.2, 1.2), (0, 0, .5), (2.5, 2.0), 17, (1, .86, .78))
elif HYPER:                                        # perfume advert: glowing backdrop, hot rims, floating sugar pearls
    area((-3.2, -1.6, 3.4), (0, 0, .6), (1.4, 3.0), 170, (1, .92, .86)); area((3.2, 2.2, 2.2), (0, 0, .7), (.5, 3.2), 190, (1, .62, .45)); area((-3.0, 2.8, 1.8), (0, 0, .7), (.5, 3.2), 130, (1, .55, .78)); area((1.9, -4.2, 1.4), (0, 0, .5), (2.5, 2.0), 26, (1, .88, .84)); area((0, 6.5, 1.0), (0, 9, 1.6), (3, 3), 420, (1, .55, .45))
    for q in range(46):
        inst(pe, (rng.uniform(-3.4, 3.4), rng.uniform(1.2, 6), rng.uniform(.2, 3.4)), 0, rng.uniform(.012, .05))
elif CHINA:                                        # museum vitrine
    area((-3.0, -1.6, 3.6), (0, 0, .5), (1.1, 3.0), 105, (1, .96, .90)); area((3.2, 1.6, 2.4), (0, 0, .7), (.5, 3.0), 80, (.80, .92, 1)); area((1.7, -4.2, 1.2), (0, 0, .5), (2.2, 1.8), 15, (1, .90, .80)); area((0, 6.8, .6), (0, 9, 1.4), (2.5, 2), 120, (.75, .95, .9))
elif FILM:                                         # big soft sunny set
    bgn.inputs[0].default_value = (1, .82, .74, 1); bgn.inputs[1].default_value = .55
    area((-3.4, -2.6, 4.2), (0, 0, .5), (3.6, 3.6), 210, (1, .92, .80)); area((3.2, 2.4, 2.8), (0, 0, .8), (1.6, 2.6), 130, (1, .72, .80)); area((0, 6.2, 1.2), (0, 9, 1.6), (4, 3), 200, (1, .85, .7))
elif CLAY:                                         # tabletop stop-motion set, one small practical lamp
    bgn.inputs[0].default_value = (.7, .8, .85, 1); bgn.inputs[1].default_value = .22
    area((-3.0, -2.2, 3.6), (0, 0, .5), (.9, .9), 190, (1, .88, .70)); area((2.6, -3.6, 1.6), (0, 0, .5), (2, 2), 18, (.8, .92, 1))
elif PAINT:                                        # hard diner light with a clear blue shadow side
    bgn.inputs[0].default_value = (.62, .74, 1, 1); bgn.inputs[1].default_value = .62
    area((-4.2, -2.6, 4.0), (0, 0, .3), (.5, .5), 330, (1, .93, .78))
cd = bpy.data.cameras.new("c"); cd.lens = 85; co = bpy.data.objects.new("c", cd); S.collection.objects.link(co); S.camera = co
co.location = (-1.05, -6.3, 2.55); tg = Vector((0, 0, .60)); co.rotation_euler = (co.location - tg).to_track_quat("Z", "Y").to_euler()
cd.dof.use_dof = True; cd.dof.aperture_fstop = {"clay": .42, "film": 1.4, "porcelain": 1.2, "paint": 30}.get(STYLE, .85); cd.dof.focus_distance = (Vector((.1, -.80, .7)) - co.location).length
S.render.engine = "CYCLES"; c = S.cycles; c.device = "CPU"; c.samples = SPP; c.use_adaptive_sampling = True; c.adaptive_threshold = .025; c.use_denoising = True; c.max_bounces = 7; c.sample_clamp_indirect = 6
S.view_settings.view_transform = "AgX"
try: S.view_settings.look = "AgX - Medium High Contrast"
except Exception as e: print(e)
S.view_settings.exposure = {"film": .1, "paint": .35, "clay": .5}.get(STYLE, .55)
S.render.resolution_x, S.render.resolution_y = W, H_; S.render.filepath = out
if PASS:                                          # flat passes for the drawn styles
    cd.dof.use_dof = False; c.use_denoising = False; S.view_settings.view_transform = "Standard"; S.view_settings.look = "None"; S.view_settings.exposure = 0; c.max_bounces = 0
    for m in bpy.data.materials:
        if not m.node_tree: continue
        n, l = m.node_tree.nodes, m.node_tree.links; p = n["Principled BSDF"]; e = n.new("ShaderNodeEmission"); o_ = next(x for x in n if x.type == "OUTPUT_MATERIAL")
        if PASS == "normal":
            g = n.new("ShaderNodeNewGeometry"); v = n.new("ShaderNodeVectorMath"); v.operation = "MULTIPLY_ADD"; v.inputs[1].default_value = v.inputs[2].default_value = (.5,)*3; l.new(g.outputs["Normal"], v.inputs[0]); l.new(v.outputs[0], e.inputs[0])
        else:
            k = p.inputs["Base Color"]
            if k.links: l.new(k.links[0].from_socket, e.inputs[0])
            else: e.inputs[0].default_value = k.default_value
        l.new(e.outputs[0], o_.inputs["Surface"])
import time; t = time.time(); bpy.ops.render.render(write_still=True); print("RENDER", round(time.time() - t), "s")
