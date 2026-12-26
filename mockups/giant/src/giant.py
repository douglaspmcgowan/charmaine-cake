"""The giant cake. One Blender scene, several shots.
usage: giant.py joint0..joint4 | hero | orbit | cut  out  width samples [frame,frame]"""
import sys, os, math
MODE, out, W, SPP = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
FR = [int(x) for x in sys.argv[5].split(",")] if len(sys.argv) > 5 else None
KIT = "/home/user/charmaine-cake/kitchen"; sys.path.insert(0, KIT)
src = open(KIT + "/photo.py").read()
a = src.index("# ---------- tier wall"); i0 = src.index("def inside("); i1 = src.index("# ---------- decoration"); c0 = src.index("def cherry("); c1 = src.index("nK = 10"); l0 = src.index("def lathe("); l1 = src.index("lathe([(.001")
sys.argv = ["photo.py", out, "100", "100", "4"]
KEEP = (out, W, SPP); exec(src[:a]); out, W, SPP = KEEP
ins = src[i0:i1].split("inside(-1, 1)")[0].replace("(sign, seed)", "(sign, seed, flip=1)").replace("- math.sin", "-math.sin").replace("-math.sin(a) * sign, 0])", "-math.sin(a) * sign, 0]) * flip").replace("F if sign < 0 else", "F if sign*flip < 0 else")
exec(ins); exec(src[c0:c1]); exec(src[l0:l1])
def samp(n, u, v): return ndi.map_coordinates(n, [(v % 1) * 512, (u % 1) * 512], order=1, mode="wrap")
ELEV = math.radians(13)
RS = [.62, .76, .88, 1.0]; HS = [.80, .85, .90, .95]; ZB = [2.70, 1.85, .95, 0.0]
COL = ["#f4e7d3", "#e98299", "#8fc7c9", "#f3cf6b"]
CHOC = mat("#2a0f08", rough=.13, sss=.12, scale=.02, coat=1, spec=.6)
PEARL = mat("#fff4e6", rough=.2, sss=.5, scale=.05, coat=.8)
SEQ = MODE in ("orbit", "cut")

def grid(V, m, closed=False, name="g"):
    h, w = V.shape[:2]; i = np.arange(h * w).reshape(h, w)
    if closed: j = np.roll(i, -1, 1); F = np.stack([i[:-1], j[:-1], j[1:], i[1:]], -1)
    else: F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1)
    return mesh(name, V.reshape(-1, 3), F.reshape(-1, 4), m)

def tier(R, H, z0, m, k, lo=0, hi=2 * np.pi, amp=1):
    """rounded, hand-smoothed wall and top"""
    n = int(1500 * (hi - lo) / 6.283) + 1; A = np.linspace(lo, hi, n); ny = noise(512, 46, 3 + k, aniso=(9, 1)); nb = noise(512, 5, 5 + k)
    b = .06; pr = [(R, z) for z in np.linspace(0, H - b, 260)] + [(R - b + b * np.cos(q), H - b + b * np.sin(q)) for q in np.linspace(0, np.pi / 2, 30)] + [(r, H) for r in np.linspace(R - b, 0, 60)]
    pr = np.array(pr); s = np.r_[0, np.cumsum(np.hypot(*np.diff(pr, axis=0).T))]
    U, Vv = np.meshgrid(A / 6.28318 * 3, s / 1.6)
    d = (.0024 * samp(ny, U, Vv) + .006 * samp(nb, U, Vv)) * np.clip(pr[:, :1] / .45, 0, 1) * amp
    r = pr[:, :1] + d; z = pr[:, 1:] + np.where(pr[:, :1] < R - b / 2, d, 0) + z0
    return grid(np.stack([r * np.sin(A), -r * np.cos(A), np.broadcast_to(z, r.shape)], -1), m)

def skirt(R, z1, depth, maskf, thick, m, w=2600, h=420):
    """a poured or draped layer clinging to the wall: maskf(angle, drop) -> bool, z1 is its top"""
    A = np.linspace(-1.75, 1.75, w); D = np.linspace(-.02, depth, h); AA, DD = np.meshgrid(A, D)
    M = maskf(AA, DD); cell = depth / h; asp = (3.5 * R / w) / cell
    d = ndi.distance_transform_edt(np.pad(M, ((60, 0), (0, 0)), mode="edge"), sampling=(cell, 3.5 * R / w))[60:]
    t = np.clip(d / (thick * 1.5), 0, 1); H_ = thick * np.sqrt(1 - (1 - t) ** 2); H_ = ndi.gaussian_filter(H_, (2.0, 2.0 / asp))
    rr = R + H_ - .002; V = np.stack([rr * np.sin(A), -rr * np.cos(A), z1 - DD], -1)
    v = V.reshape(-1, 3); i = np.arange(h * w).reshape(h, w); f = np.stack([i[1:, :-1], i[1:, 1:], i[:-1, 1:], i[:-1, :-1]], -1).reshape(-1, 4)
    ok = ndi.binary_dilation(M, iterations=2).ravel(); f = f[ok[f].all(1)]; return mesh("skirt", v, f, m)

ang = lambda a: (a + np.pi) % (2 * np.pi) - np.pi
def ring(vs, r, z, s, step, spin=0, tilt=0, n=None, per=0, keep=None, front=True, lift=0):
    n = n or round(2 * np.pi * r / step); p = n // per if per else n; g = [(rng.integers(len(vs)), *rng.normal(0, 1, 5)) for _ in range(p)]
    for i in range(n):
        a = (i + .5) / n * 2 * np.pi; q = g[i % p]
        if front and abs(ang(a)) > 1.95: continue
        if keep and not keep(a): continue
        put(vs[q[0]], a + q[1] * .003, r, z + q[2] * .0025 * s * 8, s * (1 + q[3] * .035), spin=spin + q[4] * .05, tilt=tilt + q[5] * .04, lift=lift)
def swags(R, zt, nS, layers, bow, phase=0, keep=None, front=True):
    gs = {}
    for vs, dz, drop, s, m_ in layers:
        g = [(rng.integers(len(vs)), *rng.normal(0, 1, 3)) for _ in range(m_)]
        for q in range(nS):
            for j in range(m_):
                u = (j + .5) / m_; a = (q + u) / nS * 2 * np.pi + phase
                if (front and abs(ang(a)) > 1.95) or (keep and not keep(a)): continue
                put(vs[g[j][0]], a, R - .008, zt - dz - drop * (1 - (2 * u - 1) ** 2) + g[j][1] * .003 * R, s * (1 + g[j][2] * .05), spin=math.atan(drop * 4 * (2 * u - 1) / (2 * np.pi * R / nS)) + g[j][3] * .06)
    for q in range(nS):
        a = q / nS * 2 * np.pi + phase
        if (front and abs(ang(a)) > 1.95) or (keep and not keep(a)): continue
        put(bow[0][0], a, R - .012, zt - bow[1], bow[2], spin=.7)

iv = butter("#f3dcb8", .16, .011); rose = butter("#e98299", .16, .011); blue = butter("#a9d8d8", .16, .011); choc = butter("#4a1d12", .16, .008)
sh, ki = variants(p_shell, iv, 7), variants(p_kiss, iv, 5); shp = variants(p_shell, rose, 5); shb = variants(p_shell, blue, 4); kic = variants(p_kiss, choc, 4)
bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, location=(0, 0, -50)); pe = bpy.context.object; bpy.ops.object.shade_smooth(); pe.data.materials.append(PEARL)
pg = inst(pe, (0, 0, -50), m=gold)
pearls = lambda o, R, z, s, n, lift=0: [put(o, i / n * 2 * np.pi, R, z, s, lift=lift) for i in range(n) if abs(ang(i / n * 2 * np.pi)) < 1.95]

def stack(only=None):
    """decorated tiers. only: which tier indexes to build"""
    for k in range(4):
        if only and k not in only: continue
        R, H, z = RS[k], HS[k], ZB[k]; top = z + H
        tier(R, H, z, butter(COL[k], .10 if k in (1, 3) else .05), k, amp=(.55, 1, .6, .9)[k])
        if k == 0:
            ring(sh, R + .005, z + .05, .105, .105); pearls(pg, R + .004, z + .128, .0125, 150)
            ring(sh, R - .04, top + .002, .085, .088, tilt=.75)
            swags(R, top - .075, 9, [(sh, 0, .13, .052, 13), (sh, .015, .18, .026, 22)], (ki[:1], 0, .085))
        if k == 1:
            ring(sh, R - .005, z + .06, .125, .125); ring(shp, R, z + .155, .07, .073)
            ring(sh, R - .045, top + .003, .092, .095, tilt=.75)
            swags(R, top - .08, 11, [(sh, .0, .19, .062, 12), (shp, -.004, .105, .046, 13), (sh, .012, .245, .028, 24)], (ki[1:2], 0, .105))
        if k == 2:
            nS = 13; z1 = top - .035
            f = lambda A, D: D < .10 + .085 * np.abs(np.sin(A * nS / 2)) ** .75
            skirt(R, z1, .24, f, .016, butter("#f6ead8", .04))
            for i in range(-260, 261):
                a = i / 260 * 1.75; put(pe, a, R, z1 - (.10 + .085 * abs(math.sin(a * nS / 2)) ** .75), .0085, lift=.012)
            for i in range(-4, 5): put(ki[(i + 8) % 5], i * 2 * np.pi / nS, R, z1 - .085, .072, lift=.012)
            ring(shb, R - .04, top + .003, .092, .095, tilt=.75)
            n = 74; pearls(pe, R + .012, z + .036, .0355, n); pearls(pe, R + .006, z + .085, .016, 160); ring(shb, R + .002, z + .135, .062, .066)
        if k == 3:
            g = np.random.default_rng(8); N = 46; ce = (np.arange(N) - N / 2 + g.normal(0, .16, N)) * 3.5 / N; L = .09 + .185 * g.random(N) ** 1.3; w = .0185 + .006 * g.random(N)
            def f(A, D):
                M = D < .055 + .010 * np.sin(A * 9) + .006 * np.sin(A * 23)
                for c, l, q in zip(ce, L, w):
                    x = np.abs(A - c) * R; bulb = q * (.86 + .30 * np.clip((D - l * .5) / (l * .5), 0, 1))
                    M |= (x < bulb + .020 * np.exp(-np.maximum(D - .055, 0) / .016)) & (D < l) | (x ** 2 + (D - l) ** 2 < (q * 1.18) ** 2)
                return M
            skirt(R, top - .035, .42, f, .019, CHOC); 
            pr = [(R + .017, top - .037), (R + .012, top - .012), (R - .03, top + .012), (R - .1, top + .014), (.5, top + .012)]; lathe(pr, CHOC, 300)
            ring(ki, R + .055, z + .0, .15, .155, tilt=1.25)
            ring(kic, R + .012, z + .180, .085, .098)
J = lambda s: float(rng.normal(0, s))
def topper():
    z = ZB[0] + HS[0]; n = 9
    for q in range(n):
        a = (q + .5) / n * 2 * np.pi; o = ki[q % 5].copy(); o.scale = (.19 * (1 + J(.04)),) * 3; x, y = .43 * math.sin(a), -.43 * math.cos(a); o.location = (x, y, z - .005); o.rotation_euler = (0, 0, J(2)); S.collection.objects.link(o)
        c = cherry(q); c.scale = (.066 * (1 + J(.05)),) * 3; c.location = (x, y, z + .165); c.rotation_euler = (J(.2), J(.2), J(3))
    f = bpy.data.fonts.load(os.path.dirname(os.path.abspath(__file__)) + "/lily.ttf"); gm = mat("#ffc75a", rough=.34); gm.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = .72
    for t, zz, sz in (("Crafty", .62, .36), ("Cakes", .36, .36)):
        c = bpy.data.curves.new("t", "FONT"); c.body = t; c.font = f; c.size = sz; c.align_x = "CENTER"; c.extrude = .010; c.bevel_depth = .009; c.bevel_resolution = 5; c.resolution_u = 14
        o = bpy.data.objects.new("t", c); S.collection.objects.link(o); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (-.02 if t == "Crafty" else .05, -.02, z + zz); c.materials.append(gm)
    for x in (-.24, .26): sweep(np.array([(x, .0, z - .1), (x, .0, z + .2), (x, .0, z + .44)]), .011, m=gm)
def board(R=1.17, h=.32):
    tier(R, h, -h, butter("#8e1f3b", .05), 7, amp=.4); ring(sh, R - .035, .004, .082, .085, tilt=.75)

rng = np.random.default_rng(4); w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (.62, .48, .45, 1); bg.inputs[1].default_value = .16
def area(loc, target, size, e, c):
    d = bpy.data.lights.new("a", "AREA"); d.shape = "RECTANGLE"; d.size, d.size_y = size; d.energy = e; d.color = c; o = bpy.data.objects.new("a", d); S.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (Vector(loc) - Vector(target)).to_track_quat("Z", "Y").to_euler()
cd = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cd); S.collection.objects.link(co); S.camera = co
def look(p, t): co.location = p; co.rotation_euler = (Vector(p) - Vector(t)).to_track_quat("Z", "Y").to_euler()
S.render.engine = "CYCLES"; c = S.cycles; c.device = "CPU"; c.samples = SPP; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.max_bounces = 6; c.sample_clamp_indirect = 6
S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"; S.view_settings.exposure = .75
warm = (1, .93, .84)
import fcntl, time
LK = open("/tmp/claude-0/s/586347289971/scratchpad/render.lock", "a"); held = [0]
def turn():                                          # one minute at the shared stove, scene building stays outside
    if held[0] and time.time() - held[0] > 40: fcntl.flock(LK, fcntl.LOCK_UN); held[0] = 0; time.sleep(3)
    if not held[0]: fcntl.flock(LK, fcntl.LOCK_EX); held[0] = time.time()
def shootit(p, w_, h_):
    if os.environ.get("DRY"): print("RENDER dry", p); return
    turn(); S.render.resolution_x, S.render.resolution_y = w_, h_; S.render.filepath = p; t = time.time(); bpy.ops.render.render(write_still=True); print("RENDER", p, round(time.time() - t), "s", flush=True)

if MODE == "joints":
    S.render.film_transparent = True; stack(); topper(); board(); lamps = []
    for j in FR or range(5):
        for o in lamps: bpy.data.objects.remove(o)
        zs = [(3.17, 4.33), (2.22, 3.14), (1.34, 2.26), (.44, 1.42), (-.32, .52)][j]; zc = sum(zs) / 2; n0 = set(S.collection.objects)
        area((-3.6, -2.2, zc + 2.4), (0, 0, zc), (1.7, 2.8), 165, warm); area((3.2, 1.6, zc + 1.4), (0, 0, zc), (.8, 2.6), 60, (1, .84, .76)); area((1.9, -4.4, zc + .6), (0, 0, zc), (2.6, 2.2), 20, (1, .87, .8))
        lamps = [o for o in S.collection.objects if o not in n0]
        cd.type = "ORTHO"; cd.ortho_scale = 2.4; cd.clip_end = 60; d = Vector((0, -math.cos(ELEV), math.sin(ELEV))); look(tuple(Vector((0, 0, zc)) + d * 12), (0, 0, zc))
        S.render.use_border = S.render.use_crop_to_border = True
        for q, (x0, x1) in enumerate([(0, 1)]):
            S.render.border_min_x, S.render.border_max_x, S.render.border_min_y, S.render.border_max_y = x0, x1, 0, 1
            shootit(f"{out}{j}.png", W, round(W * (zs[1] - zs[0] + .28) / 2.4))
elif MODE == "hero":
    stack(); topper(); board()
    bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, -.32)); bpy.context.object.data.materials.append(mat("#3b1220", rough=.35, bump=.2, bscale=3))
    bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 11, 0), rotation=(math.pi / 2, 0, 0)); bpy.context.object.data.materials.append(mat("#5a2236", rough=.9))
    area((-4.6, -2.6, 5.6), (0, 0, 1.9), (2.4, 4.2), 520, warm); area((4.2, 3.0, 4.4), (0, 0, 2.2), (1.0, 4.4), 260, (1, .78, .70)); area((2.8, -7, 2.0), (0, 0, 1.6), (3.5, 3), 70, (1, .86, .78)); area((0, 8, .8), (0, 11, 2.2), (8, 3), 260, (1, .55, .5))
    cd.lens = 60; look((0, -17.2, 4.7), (0, 0, 1.93)); cd.dof.use_dof = True; cd.dof.aperture_fstop = .55; cd.dof.focus_distance = 16.5
    S.render.use_border = S.render.use_crop_to_border = True; S.render.border_min_y, S.render.border_max_y = 0, 1
    for q, (x0, x1) in enumerate([(0, 1)]): S.render.border_min_x, S.render.border_max_x = x0, x1; shootit(f"{out}.png", W, round(W * .625))
else:                                                # one tier to circle and cut, 9-fold symmetric so 10 frames spin forever
    CUT = math.radians(20); R, H = 1.0, 1.02; root = bpy.data.objects.new("root", None); S.collection.objects.link(root); sl = bpy.data.objects.new("slice", None); S.collection.objects.link(sl); sl.parent = root
    have = set(S.collection.objects); wallm = butter(PINK, .10); st0 = rng.bit_generator.state
    def deco(keep):
        rng.bit_generator.state = st0; kw = dict(keep=keep, front=False)
        ring(sh, R - .02, .085, .150, 0, n=45, per=9, **kw); ring(shp, R - .01, .205, .088, 0, n=72, per=9, **kw); ring(sh, R - .055, H + .005, .125, 0, n=54, per=9, tilt=.75, **kw)
        swags(R, .835, 9, [(sh, .03, .24, .1, 11), (shp, .02, .14, .072, 13), (sh, .08, .32, .04, 24)], (ki[1:2], 0, .165), phase=math.pi / 9, **kw)
        for q in range(9):
            a = q / 9 * 2 * np.pi
            if keep and not keep(a): continue
            o = ki[1].copy(); o.scale = (.27,) * 3; o.location = (.68 * math.sin(a), -.68 * math.cos(a), H - .01); o.rotation_euler = (0, 0, a); S.collection.objects.link(o)
            ch = cherry(3); ch.scale = (.1,) * 3; ch.location = (.68 * math.sin(a), -.68 * math.cos(a), H + .245); ch.rotation_euler = (.12, .1, a)
    if MODE == "orbit": tier(R, H, 0, wallm, 3); deco(None)
    else:
        tier(R, H, 0, wallm, 3, CUT, 2 * np.pi - CUT); deco(lambda a: abs(ang(a)) >= CUT); inside(-1, 1); inside(1, 2)
    new = set(S.collection.objects) - have
    for o in new:
        if not o.parent and o.location.z > -40: o.parent = root
    if MODE == "cut":
        have = set(S.collection.objects); tier(R, H, 0, wallm, 3, -CUT, CUT); deco(lambda a: abs(ang(a)) < CUT); inside(-1, 1, -1); inside(1, 2, -1)
        for o in set(S.collection.objects) - have:
            if not o.parent and o.location.z > -40: o.parent = sl
    lathe([(.001, -.012), (.9, -.012), (1.28, -.010), (1.40, .012), (1.52, .040), (1.545, .030), (1.45, -.03), (1.0, -.09), (.6, -.10)], mat("#f1ece4", rough=.12, sss=.1, coat=.8))
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -.10)); bpy.context.object.is_shadow_catcher = True; S.render.film_transparent = True
    area((-3.6, -1.0, 3.2), (0, 0, .6), (1.9, 2.6), 150, warm); area((3.0, 2.6, 2.6), (0, 0, .8), (.9, 2.2), 60, (1, .86, .78)); area((1.9, -4.2, 1.2), (0, 0, .5), (2.5, 2.0), 24, (1, .86, .78))
    cd.lens = 85; look((0, -7.6, 3.3), (0, -.12, .50))
    for f in (FR or range(10)):
        if MODE == "orbit": root.rotation_euler = (0, 0, math.radians(4 * f))
        else:
            t = (f + 1) / 10; e = t * t * (3 - 2 * t); v = np.clip((t - .42) / .58, 0, 1); v = v * v * (3 - 2 * v); o = np.clip(t / .55, 0, 1); o = o * o * (3 - 2 * o); th = math.radians(78) * v; cx, cy = .10 * v, -.66 - 1.0 * o + .33 * v
            sl.rotation_euler = (0, 0, th); sl.location = (cx - math.sin(th) * .66, cy + math.cos(th) * .66, 0)
        shootit(f"{out}{f:02d}.png", W, round(W * .86))
