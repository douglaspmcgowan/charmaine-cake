"""Couture cakes that really cut: every tier is an outside skin r(theta, z) plus two textured cut faces."""
import fcntl
from food import *
LOCK = os.environ.get("RENDER_LOCK", "")
TAU = 2 * np.pi
rad = math.radians


# ---------- parts ----------
def put(o, parent):
    o.parent = parent; return o


def empty(name):
    o = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(o); return o


def outer(t, T, Z):
    """radius of a tier's skin with a rounded shoulder"""
    R, H, c = t["R"], t["H"], t.get("round", .07)
    q = np.clip((Z - (H - c)) / c, 0, 1)
    base = R - c + c * np.sqrt(np.clip(1 - q ** 2, 0, 1))
    d, col, pr = t["ext"](T % TAU, Z, R, H)
    fade = np.sqrt(np.clip(1 - q ** 2, 0, 1))
    return base + d * fade, col, pr


def skin(t, a0, a1, m, z0=0, z1=None, nt=None, nz=None, grow=0, top=True):
    H = t["H"]; z1 = H if z1 is None else z1
    c = t.get("round", .07)
    nt = nt or int(t.get("nt", 1500) * (a1 - a0) / TAU) + 2
    nz = nz or t.get("nz", 420)
    th = np.linspace(a0, a1, nt)
    if z1 >= H:  # denser around the shoulder
        z = np.r_[np.linspace(z0, H - c, nz, endpoint=False), H - c + c * np.sin(np.linspace(0, np.pi / 2, 40))]
    else: z = np.linspace(z0, z1, nz)
    T, Z = np.meshgrid(th, z)
    R, col, pr = outer(t, T, Z); R = R + grow
    v = np.stack([R * np.cos(T), R * np.sin(T), Z + t["z"]], -1)
    if top and z1 >= H:
        k = np.linspace(1, 0.0005, 160)[1:, None]
        r = R[-1][None] * k; TT = np.broadcast_to(th, r.shape)
        zz = np.full(r.shape, H) + t.get("topz", lambda r, T: 0 * r)(r, TT)
        v2 = np.stack([r * np.cos(TT), r * np.sin(TT), zz + t["z"]], -1)
        if "topcol" in t: c2, p2 = t["topcol"](r, TT)
        else: c2 = np.broadcast_to(col[-1][None], v2.shape); p2 = np.broadcast_to(pr[-1][None], v2.shape)
        v = np.concatenate([v, v2]); col = np.concatenate([col, c2]); pr = np.concatenate([pr, p2])
    h, w = v.shape[:2]
    i = np.arange(h * w).reshape(h, w)
    f = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    o = mesh("skin", v.reshape(-1, 3), f, m, colors=np.clip(col, 0, 1).reshape(-1, 3), smooth=not t.get("flat"))
    return prm(o, pr)


def strawberry(X, Y, s, seed):
    """a cut strawberry, tip up, half height s. returns mask, height, colour"""
    y = Y / s; x = X / s
    wd = .86 * np.sqrt(np.clip(1 - np.clip(np.abs(y + .15) / np.where(y > -.15, 1.12, .82), 0, 1) ** np.where(y > -.15, 1.7, 2.6), 0, 1))
    q = np.abs(x) / (wd + 1e-6)
    d = (1 - q) * wd
    m = step(0, .05, d)
    ang = np.arctan2(y + .25, x); rr = np.hypot(x, y + .25)
    core = np.exp(-(np.hypot(x * 2.6, (y + .05) * 1.05)) ** 2 * 2.2)
    fib = np.clip(np.cos(ang * 34 + 2 * np.sin(rr * 9 + seed)), 0, 1) ** 3 * step(.16, .38, rr) * step(.07, .24, d)
    c = mix(np.broadcast_to(rgb("#e3202b"), X.shape + (3,)), rgb("#ff7466"), step(.1, .6, d) * .6)
    c = mix(c, rgb("#ffe6da"), np.clip(core * 1.0, 0, .92)); c = mix(c, rgb("#ffd9cb"), fib * .42)
    ring = np.exp(-((core - .42) / .1) ** 2); c = mix(c, rgb("#f0555a"), ring * .45)
    c = mix(rgb("#b80718") * np.ones(X.shape + (3,)), c, step(.03, .13, d))
    return m, s * (.13 * np.sqrt(np.clip(d * 2.2, 0, 1)) - .03 * core + .012 * fib), c


def berry(X, Y, s, seed):
    """a raspberry sliced off centre: juicy drupelets around a small pale hollow"""
    y = Y / s; x = X / s * 1.06
    rng = np.random.default_rng(int(abs(seed) * 1000) % 99991)
    pts = [(rr * math.cos(TAU * (k + o) / n + rng.normal(0, .07)), rr * math.sin(TAU * (k + o) / n + rng.normal(0, .07)) * 1.02 - .02)
           for n, rr, o in ((11, .74, 0), (6, .40, .3)) for k in range(n)]
    d, i = cKDTree(np.array(pts)).query(np.c_[x.ravel(), y.ravel()], k=2)
    d0 = d[:, 0].reshape(X.shape); d1 = d[:, 1].reshape(X.shape); sh = rng.uniform(.75, 1.2, len(pts))[i[:, 0]].reshape(X.shape)
    m = step(.26, .215, d0); dome = np.sqrt(np.clip(1 - (d0 / .25) ** 2, 0, 1)); seam = step(0, .10, d1 - d0)
    r = np.hypot(x, y + .02)
    hol = step(.20, .10, r); m = np.maximum(m, step(.5, .4, r))
    h = s * (.26 * dome * (.45 + .55 * seam)) - s * .12 * hol
    c = mix(rgb("#6d0222") * np.ones(X.shape + (3,)), rgb("#d3103f"), seam * (.35 + .65 * dome)) * sh[..., None]
    c = mix(c, rgb("#ff6f8c"), step(.75, 1, dome) * .22); c = mix(c, rgb("#d8899a"), hol * .7)
    return m, h, c


def face(t, a, side, m, cell=.0024, seed=0, mm=.0138):
    """the freshly cut face at angle a; side=+1 if the missing cake is toward larger angles"""
    H, R = t["H"], t["R"]
    h, w = int(H / cell), int(R / cell)
    v_ = (np.arange(h) + .5) / h; u = (np.arange(w)) / (w - 1)
    U, Z = np.meshgrid(u, v_ * H)
    Rx, sc, sp = outer(t, np.full((h, 1), a), Z[:, :1])
    r = U * Rx
    n1 = noise(h, 7, seed + 90, w); wob = noise(h, 3.2, seed + 91, w)[:1] * .008 + noise(h, 16, seed + 92, w)[:1] * .004
    hgt = np.zeros((h, w)); col = np.zeros((h, w, 3)); pr = np.zeros((h, w, 3))
    cache = {}
    z = 0; bands = []
    total = sum(l[2] for l in t["layers"]); k = (H - t.get("crust", .085)) / total
    for i, l in enumerate(t["layers"]):
        lo, hi = z, z + l[2] * k
        wl = wob * (1 if i else 0); wh = np.roll(wob, 37 * i + 50, 1) * 1.0
        if i: wl = bands[-1][3]
        bands.append((l, lo, hi, wh)); 
        M = (Z >= lo + wl) & (Z < hi + wh) if i < len(t["layers"]) - 1 else (Z >= lo + wl)
        dl, dh = Z - lo - wl, hi + wh - Z
        d = np.minimum(dl, dh); kind = l[0]
        if kind == "sponge":
            names = l[1].split("/")
            for j, nm in enumerate(names):
                if nm not in cache:
                    cache[nm] = crumb(h, w, cell, mm, seed + 5, nm.replace("+", ""), funfetti="+" in nm)
                MM = M if len(names) == 1 else M & (((r / l[3]).astype(int) + i // 2 + j) % len(names) == 0)
                hh, cc = cache[nm]
                hgt[MM] = hh[MM]; col[MM] = cc[MM]; pr[MM] = (.82, 0, .4)
            # crumb near a filling is damp and stained
        elif kind == "jam":
            hh = .020 * np.sqrt(np.clip(d / (l[2] * k / 2), 0, 1)) + .004 * n1
            cc = rgb(l[1]) * (1 + .12 * n1[..., None])
            hgt[M] = hh[M]; col[M] = cc[M]; pr[M] = (.14, .8, .5)
        else:  # cream, fruit
            hh = .012 * np.clip(d / .03, 0, 1) ** .5 + .0011 * noise(h, 34, seed + 93, w, (.22, 1)) + .0045 * n1
            hh -= .8 * carve(h, w, cell, (.003, .008), .014, seed + 94)
            cc = np.broadcast_to(rgb(l[1]), (h, w, 3)) * (1 + .02 * n1[..., None])
            hh = hh.copy(); cc = cc.copy(); pp = np.full((h, w, 3), (.42, .08, .5))
            if kind in ("straw", "rasp"):
                s = l[2] * k * (.47 if kind == "straw" else .49); rng = np.random.default_rng(seed + i)
                x = s * rng.uniform(.6, 1.3)
                while x < R - .1 - s * .7:
                    fn = strawberry if kind == "straw" else berry
                    tl = rng.uniform(-.22, .22); X, Y = r - x, Z - (lo + hi) / 2 - wl * .5
                    ss = s * rng.uniform(.9, 1.0)
                    q, qh, qc = fn(X * np.cos(tl) + Y * np.sin(tl), -X * np.sin(tl) + Y * np.cos(tl), ss, x * 50)
                    hh = hh * (1 - q) + (qh + .008) * q; cc = mix(cc, qc, q)
                    pp = pp * (1 - q[..., None]) + np.array([.13, .75, .5]) * q[..., None]
                    x += s * rng.uniform(1.95, 2.35) * (.95 if kind == "straw" else 1)
            hgt[M] = hh[M]; col[M] = cc[M]; pr[M] = pp[M]
        z = hi
    # juice soaking into the crumb, and smears the knife pulled down out of each filling
    for i, (l, lo, hi, wh) in enumerate(bands):
        if l[0] == "sponge": continue
        wl = bands[i - 1][3] if i else 0
        below = lo + wl - Z; above = Z - hi - wh
        tint = rgb(l[1])
        st = noise(h, 40, seed + 70 + i, w, (1, .10)); reach = np.clip(.018 + .020 * st, 0, .07)
        isS = pr[..., 0] > .7
        if l[0] == "jam":
            q = (np.exp(-np.clip(below, 0, 9) / .016) * (below > 0) + np.exp(-np.clip(above, 0, 9) / .010) * (above > 0)) * isS
            col = mix(col, tint, q * .75); pr[..., 0] = pr[..., 0] * (1 - q * .5)
        else:
            q = step(0, .012, reach - below) * (below > 0) * isS * .75
            col = mix(col, tint, q); hgt = hgt * (1 - q * .8) + q * .004; pr[..., 0] -= q * .3
    # crust: buttercream, then the couture skin
    dd = np.minimum(Rx - r, (H - Z)); th = t.get("skin", .032); cr = t.get("crust", .085)
    b = step(cr + .004, cr - .004, dd + wob * .6); hb = .004 + .002 * n1
    hgt = hgt * (1 - b) + hb * b; col = mix(col, rgb(t.get("butter", "#fff3df")), b)
    pr = pr * (1 - b[..., None]) + np.array([.42, .08, .5]) * b[..., None]
    sk = step(th + .002, th - .002, dd)
    sc_ = rgb(t["skincol"]) if "skincol" in t else sc.mean(0).mean(0)
    hgt = hgt * (1 - sk) + .003 * sk; col = mix(col, sc_, sk)
    hgt *= step(0, .010, dd) * step(0, .02, r)
    ca, sa = np.cos(a), np.sin(a); nx, ny = -sa * side, ca * side
    P = np.stack([r * ca + hgt * nx, r * sa + hgt * ny, Z + t["z"]], -1)
    i = np.arange(h * w).reshape(h, w)
    f = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    if side > 0: f = f[:, ::-1]
    return prm(mesh("face", P.reshape(-1, 3), f, m, colors=np.clip(col, 0, 1).reshape(-1, 3)), pr)


def ball(r=1, m=None, seg=40):
    a = np.linspace(0, np.pi, seg // 2 + 1); b = np.linspace(0, TAU, seg, endpoint=False)
    A, B = np.meshgrid(a, b, indexing="ij")
    v = np.stack([np.sin(A) * np.cos(B), np.sin(A) * np.sin(B), np.cos(A)], -1).reshape(-1, 3) * r
    i = np.arange(seg // 2)[:, None] * seg; j = np.arange(seg); k = (j + 1) % seg
    f = np.stack([i + j, i + seg + j, i + seg + k, i + k], -1).reshape(-1, 4)
    return mesh("ball", v, f, m)


def petal(L, W, cup, curl, ruffle, seed, m, col0, col1):
    n = 46; u = np.linspace(-1, 1, n); v = np.linspace(0, 1, n)
    U, V = np.meshgrid(u, v); rng = np.random.default_rng(seed); ph = rng.uniform(0, 6, 4)
    q = np.where(V > .62, (V - .62) / .40, (.62 - V) / .68)
    wd = W * np.sqrt(np.clip(1 - q ** 2.2, 0.0, 1)) * (1 + .04 * np.sin(V * 11 + ph[2]))
    x = U * wd; y = L * V * (1 - .16 * U ** 2 * V + .035 * np.cos(U * 4.5 + ph[3]) * V)
    z = cup * (U ** 2 * wd * 1.0) + L * (cup * .5 * V ** 2 - curl * np.clip(V - .5, 0, 1) ** 2 * 2.0)
    e = np.clip(U ** 2 * V + V ** 5, 0, 1.2)
    z += ruffle * e * (np.sin(U * 5 + ph[0]) + .55 * np.sin(U * 9 + V * 5 + ph[1]))
    z += .004 * L * np.cos(U * 26 + ph[2]) * V * (1.05 - V)
    c = mix(np.broadcast_to(rgb(col0), U.shape + (3,)), rgb(col1), step(.0, .95, V + .18 * U ** 2))
    i = np.arange(n * n).reshape(n, n)
    f = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    o = mesh("petal", np.stack([x, y, z], -1).reshape(-1, 3), f, m, colors=c.reshape(-1, 3))
    s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .008
    return o


def peony(R, cols, parent, loc, tilt=(0, 0, 0), seed=0, heart="#ffb81c"):
    """a full sugar flower: ruffled heart, cupped petals, wide guard petals"""
    m = mat("#ffffff", rough=.38, sss=.6, scale=.05, attr="col", bump=.05, bscale=90)
    e = empty("peony"); e.parent = parent; e.location = loc; e.rotation_euler = tilt
    rng = np.random.default_rng(seed)
    rings = [(9, .34, 82, .55), (10, .48, 70, .5), (11, .64, 55, .42), (10, .82, 38, .34), (9, 1.0, 20, .25)]
    for q, (n, L, tl, cup) in enumerate(rings):
        for i in range(n):
            o = petal(L * R, L * R * rng.uniform(.40, .50), cup, .25 + .25 * (q > 2), .05 * R * rng.uniform(.8, 1.5), int(rng.integers(1e6)), m, cols[0], cols[min(q // 2 + 1, len(cols) - 1)])
            a = TAU * (i + .5 * (q % 2) + rng.uniform(-.12, .12)) / n
            o.rotation_mode = "ZXY"; o.rotation_euler = (rad(tl + rng.uniform(-7, 7)), 0, a)
            d = .05 * R * q
            o.location = (-np.sin(a) * d, np.cos(a) * d, .10 * R - .02 * R * q); o.parent = e
    g = mat(heart, rough=.45, sss=.4, scale=.03); b = ball(.030 * R, g, 12); b.location = (0, 0, -9)
    for i in range(46):
        a = i * 2.39996; r = .125 * R * math.sqrt(i / 46)
        put(inst(b, (r * math.cos(a), r * math.sin(a), R * (.36 - 1.2 * (r / R) ** 1))), e)
    return e


def raspberry(s, m):
    vs, fs, k = [], [], 0
    b = ball(1, None, 14); me = b.data
    bv = np.array([x.co[:] for x in me.vertices]); bf = np.array([p.vertices[:] if len(p.vertices) == 4 else (*p.vertices, p.vertices[-1]) for p in me.polygons])
    bpy.data.objects.remove(b)
    N = 54
    for i in range(N):
        y = 1 - 1.72 * (i + .5) / N; a = i * 2.39996; q = math.sqrt(max(0, 1 - y * y))
        p = np.array([q * math.cos(a), q * math.sin(a), y * 1.18]) * .80
        vs.append(bv * .235 + p); fs.append(bf + k); k += len(bv)
    return mesh("rasp", np.concatenate(vs) * s, np.concatenate(fs), m)


# ---------- assembly ----------
def build(tiers, a0, a1, extras=None, seed=0, cell=.0024):
    """returns dict of roots: whole (uncut), rest, slice. the slice spans a0..a1"""
    m = vmat(scale=.02, sss=.45); fm = vmat(scale=.012, sss=.4)
    root = {k: empty(k) for k in ("whole", "rest", "slice")}
    for i, t in enumerate(tiers):
        put(skin(t, a0, a0 + TAU, m), root["whole"])
        put(skin(t, a1, a0 + TAU, m), root["rest"]); put(skin(t, a0 + .003, a1 - .003, m), root["slice"])
        put(face(t, a1, -1, fm, cell, seed + i * 7 + 1), root["rest"]); put(face(t, a0, 1, fm, cell, seed + i * 7 + 2), root["rest"])
        put(face(t, a0, -1, fm, cell, seed + i * 7 + 3), root["slice"]); put(face(t, a1, 1, fm, cell, seed + i * 7 + 4), root["slice"])
    root["mat"] = m
    return root


def show(root, on):
    def rec(o):
        o.hide_render = not on; o.hide_viewport = not on
        for c in o.children: rec(c)
    rec(root)


def room(bg="#2b0812", floor="#3a0d18", key=1.0, rough=.16, f=(0, 0)):
    """a dark room with one big soft window, upper left"""
    reset(power=0)
    s = bpy.context.scene
    s.render.film_transparent = False
    s.view_settings.view_transform = "Khronos PBR Neutral"
    s.render.use_persistent_data = True
    n, l = s.world.node_tree.nodes, s.world.node_tree.links; n.clear()
    o = n.new("ShaderNodeOutputWorld"); b = n.new("ShaderNodeBackground"); b.inputs[0].default_value = (*lin(bg), 1); b.inputs[1].default_value = 1
    lp = n.new("ShaderNodeLightPath"); b2 = n.new("ShaderNodeBackground"); b2.inputs[0].default_value = (*lin("#17030a"), 1); mx = n.new("ShaderNodeMixShader")
    l.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); l.new(b.outputs[0], mx.inputs[1]); l.new(b2.outputs[0], mx.inputs[2])
    l.new(mx.outputs[0], o.inputs[0])

    def area(loc, to, size, e, c):
        d = bpy.data.lights.new("a", "AREA"); d.energy = e; d.color = c; d.shape = "RECTANGLE"; d.size, d.size_y = size
        ob = bpy.data.objects.new("a", d); s.collection.objects.link(ob); ob.location = loc
        ob.rotation_euler = (Vector(loc) - Vector(to)).to_track_quat("Z", "Y").to_euler(); return ob
    area((-5.2, -4.2, 6.2), (0, 0, 1.1), (3.4, 3.4), 620 * key, (1, .95, .88))
    area((5.0, 3.2, 3.8), (0, 0, 1.3), (1.4, 4.0), 230 * key, (1, .72, .78))
    area((2.6, -6.5, 2.0), (0, 0, 1.0), (4, 3), 150 * key, (1, .88, .82))
    if floor:
        me = bpy.data.meshes.new("floor"); a = 30
        me.from_pydata([(-a, -a, 0), (a, -a, 0), (a, a, 0), (-a, a, 0)], [], [(0, 1, 2, 3)])
        me.materials.append(mat(floor, rough=rough, sss=0, spec=.5))
        s.collection.objects.link(bpy.data.objects.new("floor", me))


def camera(az, el, dist, look, lens=70):
    s = bpy.context.scene
    c = s.camera
    if not c:
        c = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(c); s.camera = c
    c.data.lens = lens; a, e = rad(az), rad(el)
    L = Vector(look); c.location = L + dist * Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)))
    c.rotation_euler = (c.location - L).to_track_quat("Z", "Y").to_euler()


def snap(name, w, h, samples):
    s = bpy.context.scene; s.render.resolution_x, s.render.resolution_y = w, h
    b = os.environ.get('BORDER')
    if b: s.render.use_border = s.render.use_crop_to_border = True; s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = map(float, b.split(','))
    s.cycles.samples = samples; s.render.filepath = f"{OUT}/{name}.png"
    import time
    if LOCK and not TURN[0]: TURN[0] = open(LOCK, "w"); fcntl.flock(TURN[0], fcntl.LOCK_EX); TURN[1] = time.time()
    t = time.time(); bpy.ops.render.render(write_still=True); t = time.time() - t
    if LOCK and time.time() - TURN[1] + t > 58: release()


TURN = [None, 0]


def release():
    if TURN[0]: TURN[0].close(); TURN[0] = None


def knife():
    """blade lies in the local XZ plane, edge at z=0, tip at x=0, handle outward"""
    e = empty("knife")
    x = np.linspace(0, 1, 90); top = .34 * np.clip(x / .30, 0, 1) ** .55; edge = .05 * (1 - np.clip(x / .25, 0, 1)) ** 2
    k = np.linspace(0, 1, 14); X, K = np.meshgrid(x * 2.15 - .02, k, indexing="ij")
    Z = edge[:, None] + (np.maximum(top, edge + .002) - edge)[:, None] * K; Y = .013 * np.clip(K * 2.2, 0.02, 1)
    steel = mat("#f4f6fa", rough=.36, sss=0, spec=.5); steel.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1
    n, w = X.shape; i = np.arange(n * w).reshape(n, w)
    f = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    put(mesh("b1", np.stack([X, Y, Z], -1).reshape(-1, 3), f, steel), e); put(mesh("b2", np.stack([X, -Y, Z], -1).reshape(-1, 3), f[:, ::-1], steel), e)
    put(mesh("sp", np.concatenate([np.c_[X[:, -1], Y[:, -1], Z[:, -1]], np.c_[X[:, -1], -Y[:, -1], Z[:, -1]]]), np.array([(j, j + 1, n + j + 1, n + j) for j in range(n - 1)]), steel), e)
    gold = mat("#e0a144", rough=.2, sss=0); gold.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1
    hx = np.linspace(0, 1, 80); hr = .075 + .028 * np.sin(np.pi * hx) - .02 * np.exp(-((hx - .12) / .08) ** 2)
    hr *= np.sqrt(np.clip(1 - np.clip((hx - .94) / .062, 0, 1) ** 2, .001, 1))
    put(sweep(np.c_[2.2 + hx * 1.05, 0 * hx, .235 + .03 * np.sin(hx * 3)], hr, m=candy("#fff1e6")), e)
    put(sweep(np.c_[np.linspace(2.08, 2.24, 20), np.zeros(20), np.full(20, .235)], np.full(20, .09), m=gold), e)
    return e
