from cakery import *
def area(loc, target, size, e, c):
    d = bpy.data.lights.new("a", "AREA"); d.shape = "RECTANGLE"; d.size, d.size_y = size; d.energy = e; d.color = c; o = link(bpy.data.objects.new("a", d)); o.location = loc
    o.rotation_euler = (Vector(loc) - Vector(target)).to_track_quat("Z", "Y").to_euler(); return o
def world(c, e):
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; b = w.node_tree.nodes["Background"]; b.inputs[0].default_value = (*c, 1); b.inputs[1].default_value = e
import fcntl, time, tempfile
class Turn:
    """shared render lock: taken only while rendering, given back after 45 s so others get a go"""
    path = os.environ.get("RENDER_LOCK"); f = None; t0 = 0
    @classmethod
    def take(k):
        if k.path and not k.f: k.f = open(k.path, "a"); fcntl.flock(k.f, fcntl.LOCK_EX); k.t0 = time.time()
    @classmethod
    def give(k, force=False):
        if k.f and (force or time.time() - k.t0 > 40): k.f.close(); k.f = None; time.sleep(0 if force else 3)
def studio():
    world((.5, .42, .36), .15); area((-3, -2, 3), (0, 0, .5), (1.6, 1.6), 160, (1, .84, .62)); area((3, 1.5, 2.5), (0, 0, .5), (1, 2), 60, (.7, .82, 1)); area((1.5, -4, 1.5), (0, 0, .5), (2, 2), 22, (1, .85, .7))
    box(20, 20, .1, (0, 0, -.05), wood(((.3, "#2a0f08"), (.55, "#43190c"), (.8, "#1d0905")), s=.5), 0); box(20, .1, 8, (0, 3, 3), fond("#33493b"), 0)
def shoot_at(tg, dist, out, W, H, spp, az=0, el=12, lens=60, fstop=None, focus=None, border=None, exposure=.35):
    S = bpy.context.scene; cd = bpy.data.cameras.new("c"); cd.lens = lens; co = link(bpy.data.objects.new("c", cd)); S.camera = co; tg = Vector(tg); a, e = math.radians(az), math.radians(el)
    co.location = tg + dist*Vector((math.sin(a)*math.cos(e), -math.cos(a)*math.cos(e), math.sin(e))); co.rotation_euler = (co.location - tg).to_track_quat("Z", "Y").to_euler()
    if fstop: cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop; cd.dof.focus_distance = focus or dist*.93
    S.render.engine = "CYCLES"; c = S.cycles; c.device = "CPU"; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.max_bounces = 6; c.transparent_max_bounces = 24; c.sample_clamp_indirect = 5
    S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"; S.view_settings.exposure = exposure
    S.render.resolution_x, S.render.resolution_y = W, H; S.render.filepath = out; S.render.use_persistent_data = True
    Turn.take(); t = time.time(); bpy.ops.render.render(write_still=True); Turn.give(); print("RENDER", out, round(time.time() - t), "s", flush=True); return co

def cakeside(y0, y1, R): return None
def revolve_profile(rz):
    """rz: list of (r,z) outline from bottom to top; returns inside(R,Z)"""
    p = np.array(rz, float); 
    return lambda R, Z, x, y: (R < np.interp(Z, p[:, 1], p[:, 0], left=0, right=0)) & (Z > p[0, 1] + .004) & (Z < p[-1, 1])
def stand(m, r=.5, h=.3, top=.03):
    return lathe([(.001, 0), (r*.62, 0), (r*.60, .03), (r*.25, .07), (r*.13, h*.45), (r*.20, h*.62), (r*.12, h*.75), (r*.32, h - top - .02), (r*.98, h - top), (r, h - top*.5), (r*.98, h), (.001, h)], m, 100, 200)

# ---------------- 2. crown on a tasselled pillow (036)
def crown(loc, rz=0, sc=1):
    A, B, HH, zc = .66, .58, .235, .25
    def uv(x, y):
        u, v = x/A, y/B
        for _ in range(8): u = x/(A*(1 - .15*(1 - np.clip(v, -1, 1)**2))); v = y/(B*(1 - .15*(1 - np.clip(u, -1, 1)**2)))
        return u, v
    def height(u, v, quilt=True):
        e = np.clip((1 - np.abs(u)**2.6)*(1 - np.abs(v)**2.6), 0, 1); h = HH*e**.40
        if quilt:
            for s_ in (-1, 1): h = h - .016*np.exp(-(((u*A*6.2 + s_*v*B*6.2) % 1 - .5)/.10)**2)*np.clip(e*3, 0, 1)
        return h
    prof = lambda R, Z, x, y: (np.abs(uv(x, y)[0]) < 1) & (np.abs(uv(x, y)[1]) < 1) & (np.abs(Z - zc) < height(*uv(x, y)))
    G = Rig("crown", (.06, -.16), -48, 27, (.72, .52), prof, (.17, .31), dict(VANILLA, skin="#5fb3cf"), slide=.62, turn=64)
    blue, gold, navy, pearl = fond("#4fa9c9", rough=.45), metal("#d09a3c", .27, .2), fond("#101d5c", rough=.6, sheen=.6), mat("#f3ead8", rough=.2, sss=.3, coat=.6)
    u, v = np.meshgrid(np.sin(np.linspace(-1, 1, 260)*np.pi/2), np.sin(np.linspace(-1, 1, 260)*np.pi/2)); X = u*A*(1 - .15*(1 - v**2)); Y = v*B*(1 - .15*(1 - u**2)); h = height(u, v)
    grid(np.stack([X, Y, zc + h], -1), blue); grid(np.stack([X, Y, zc - h], -1), blue, flip=True)
    pr = ball(1, (0, 0, -50), pearl, seg=16); gb = ball(1, (0, 0, -50), gold, seg=16)
    for i in range(-9, 10):                                     # a gold bead at each crossing
        for j in range(-9, 10):
            a, b = (i + .5), (j + .5); x = (a + b)/2/6.2; y = (a - b)/2/6.2; U, V = uv(np.array(x), np.array(y))
            if abs(U) < .93 and abs(V) < .93: inst(gb, (x, y, zc + float(height(U, V))), 0, .011)
    t = np.linspace(-1, 1, 120); edge = [np.c_[A*t, -B*(1 - .15*(1 - t**2))], np.c_[A*(1 - .15*(1 - t**2)), B*t], np.c_[-A*t, B*(1 - .15*(1 - t**2))], np.c_[-A*(1 - .15*(1 - t**2)), -B*t]]
    for e_ in edge: sweep(np.c_[e_, np.full(120, zc)], .026, 3, .45, twist=34, m=gold)
    for sx in (-1, 1):                                          # tassels lie on the shelf
        for sy in (-1, 1):
            x, y = sx*A*1.0, sy*B*1.0; dx, dy = sx*.6, sy*.8; ball(.045, (x, y, zc - .01), gold)
            sweep(spline([(x, y, zc), (x + dx*.10, y + dy*.08, zc - .10), (x + dx*.16, y + dy*.14, .10)], 40), .014, 3, .4, twist=14, m=gold); ball(.040, (x + dx*.17, y + dy*.15, .085), gold)
            for k in range(26):
                a = k/26*2*np.pi; q = np.array([x + dx*.18, y + dy*.16, .07]); s_ = .045*(1 + .2*math.sin(k*2.3)); sweep(spline([q + [.016*math.cos(a), .016*math.sin(a), 0], q + [s_*math.cos(a) + dx*.07, s_*math.sin(a) + dy*.07, -.03], q + [1.4*s_*math.cos(a) + dx*.2, 1.4*s_*math.sin(a) + dy*.2, -.055]], 14), .0085, m=gold, seg=6)
    cx, cy, cz, r = -.02, .12, zc + HH - .035, .27
    K = []; add = lambda o: (K.append(o), o)[1]
    add(lathe([(r - .02, 0), (r + .012, .0), (r + .018, .02), (r + .004, .035), (r + .004, .085), (r + .018, .10), (r + .012, .115), (r - .02, .115)], gold, 120)).location = (cx, cy, cz)
    add(lathe([(r - .015, .02), (r - .005, .2), (r - .02, .34), (r*.6, .43), (.001, .45)], navy, 100, mod=lambda R, Z, a: (R*(1 + .02*np.cos(a*8)), Z))).location = (cx, cy, cz)
    for k in range(4):
        a = k*np.pi/2 + np.pi/4; d = np.array([math.cos(a), math.sin(a)]); pth = spline([(d[0]*q, d[1]*q, w_) for q, w_ in ((r, .08), (r*1.32, .26), (r*1.2, .44), (r*.65, .55), (.02, .53))], 90) + [cx, cy, cz]
        add(sweep(pth, .030, m=gold, up=(d[1], -d[0], 0)))
        for p_ in pth[4::5]: add(inst(pr, tuple(p_ + np.array([d[0]*.022, d[1]*.022, .022])), 0, .0165))
    for k in range(34):
        a = k/34*2*np.pi; add(inst(pr, (cx + (r + .02)*math.cos(a), cy + (r + .02)*math.sin(a), cz + .012), 0, .013))
    for k in range(8):
        a = k/8*2*np.pi - np.pi/2; add(ball(.026, (cx + (r + .006)*math.cos(a), cy + (r + .006)*math.sin(a), cz + .06), mat(("#a3101f", "#e9b64a")[k % 2], rough=.12, sss=.4, coat=1), (1, 1, 1.1)))
    top = np.array([cx, cy, cz + .55]); add(ball(.04, tuple(top), gold)); F = lambda pts, rad: add(sweep(spline([tuple(top + p_) for p_ in np.array(pts, float)], 50), rad, m=gold))
    b_ = np.sin(np.linspace(0, np.pi, 50))**.7; F([(0, 0, .03), (0, 0, .12), (0, 0, .24), (0, 0, .30)], .040*b_ + .004); F([(0, 0, .06), (.06, 0, .15), (.12, 0, .16), (.13, 0, .10)], .024*b_ + .004); F([(0, 0, .06), (-.06, 0, .15), (-.12, 0, .16), (-.13, 0, .10)], .024*b_ + .004); F([(-.07, 0, .07), (0, 0, .075), (.07, 0, .07)], .014)
    fr = np.array([cx, cy - r + .0, cz + .24])
    for s_ in (-1, 0, 1): add(ball(.024, tuple(fr + [s_*.045, .0, .02*(s_ == 0)]), gold, (.8, .5, 1.5)))
    G.keep(*K); return G.done(loc, rz, sc)

# ---------------- 3. polka-dot hat (003) on a stand
def hat(loc, rz=0, sc=1):
    h0 = .34; out = [(.44, h0), (.455, h0 + .06), (.47, h0 + .18), (.455, h0 + .30), (.40, h0 + .41), (.29, h0 + .49), (.15, h0 + .53), (.001, h0 + .54)]; sp = spline(np.array(out), 200)
    rad = lambda z: np.interp(z, sp[:, 1], sp[:, 0]); pf = lambda R, Z, x, y: (Z > h0 + .004) & (Z < h0 + .54) & (R < rad(Z))
    G = Rig("hat", (0, 0), -60, 28, (.52, .92), pf, (h0 + .15, h0 + .31), dict(CHOC, skin="#efe5d2"), slide=.86, turn=66, drop=.30)
    iv, gold = fond("#f1e8d8", rough=.42), metal("#c8923a", .30, .25)
    lathe(sp, iv, 160, 200)
    def wav(R, Z, a): k = np.clip((R - .42)/.36, 0, 1); return R*(1 + .035*k*np.cos(a*13 + 1)), Z + k*k*(.050*np.sin(a*7) + .028*np.sin(a*11 + 2)) - .03*k
    lathe([(.40, h0 + .012), (.52, h0 + .022), (.64, h0 + .012), (.76, h0 + .02), (.785, h0 + .012), (.76, h0 - .004), (.40, h0 - .012)], gold, 420, 160, mod=wav)
    sweep(np.array([(.468*math.cos(a), .468*math.sin(a), h0 + .055) for a in np.linspace(0, 2*np.pi, 160)]), .028, m=gold)
    dot = lathe([(.036, -.01), (.036, .004), (.030, .009), (.001, .010)], gold, 36); dot.location = (0, 0, -50)
    for i, (z, n) in enumerate(((h0 + .14, 14), (h0 + .25, 13), (h0 + .35, 11), (h0 + .435, 8), (h0 + .50, 4))):
        for k in range(n):
            a = (k + .5*(i % 2))/n*2*np.pi; r = float(rad(z)); j = float(np.gradient(sp[:, 0], sp[:, 1] + 1e-6*np.arange(200))[np.argmin(abs(sp[:, 1] - z))]); nv = Vector((math.cos(a), math.sin(a), -np.clip(j, -6, 3))).normalized()
            c = inst(dot, (r*math.cos(a), r*math.sin(a), z)); c.rotation_euler = nv.to_track_quat("Z", "Y").to_euler()
    for x, m_ in ((-.13, iv), (0, gold), (.13, iv)):
        a = -np.pi/2 + .10 + x*2.1; f = flower(m_, .068); f.location = (.515*math.cos(a), .515*math.sin(a), h0 + .062); f.rotation_euler = (1.05, 0, a + np.pi/2)
    s_ = G.keep(stand(wood(axis=2), .40, h0)); return G.done(loc, rz, sc)

# ---------------- 4. Christmas ornament (015)
def ornament(loc, rz=0, sc=1):
    R0, zc = .52, .54; a = np.linspace(-1.35, np.pi/2 - .10, 60); sp = np.c_[R0*np.cos(a), zc + .96*R0*np.sin(a)]; pf = lambda R, Z, x, y: (R**2 + ((Z - zc)/.96)**2 < R0**2) & (Z > sp[0, 1])
    G = Rig("ornament", (0, 0), -60, 28, (.54, 1.06), pf, (.27, .45, .63, .81), dict(VELVET, skin="#a80f16"), slide=.74, turn=66)
    red, gold, iv = mat("#a50c14", rough=.17, sss=.25, scale=.03, coat=.7, bump=.06, bscale=7), metal("#b48a34", .28, .2), fond("#f5efe3")
    lathe(np.vstack([[(.001, sp[0, 1])], sp]), red, 180, 200); r1 = R0*1.0
    lathe([(r1 - .02, zc - .085), (r1 + .012, zc - .08), (r1 + .020, zc - .045), (r1 + .012, zc - .01), (r1 - .01, zc - .005)], gold, 160)
    fl = []
    for q in range(6):
        t = q*np.pi/3; d = np.array([math.cos(t), math.sin(t), 0]); pts = np.array([[0, 0, .012], [.045, 0, .014], [.095, 0, .008]]); rot = lambda p: np.c_[p[:, 0]*d[0] - p[:, 1]*d[1], p[:, 0]*d[1] + p[:, 1]*d[0], p[:, 2]]
        fl.append(sweep(spline(rot(pts), 26), .0125, m=iv, seg=10))
        for s_ in (-1, 1): fl.append(sweep(spline(rot(np.array([[.05, 0, .012], [.066, s_*.018, .012], [.08, s_*.032, .008]])), 16), .0095, m=iv, seg=8))
    for o in fl: o.location.z = -50
    for z, n, o_, s_ in ((zc + .30, 5, .3, .95), (zc + .10, 6, .0, 1.0), (zc - .24, 6, .55, .9)):
        for k in range(n):
            t = (k + o_)/n*2*np.pi - np.pi/2; r = R0*math.sqrt(max(0, 1 - ((z - zc)/(.96*R0))**2)); nv = Vector((r*math.cos(t), r*math.sin(t), (z - zc)/.92)).normalized(); ss = s_*(1 if (k + int(z*10)) % 2 else .72)
            for f in fl: c = inst(f, (r*math.cos(t), r*math.sin(t), z), 0, ss); c.rotation_euler = nv.to_track_quat("Z", "Y").to_euler()
    zt = zc + .96*R0*math.sin(np.pi/2 - .10) - .035
    G.keep(lathe([(.17, 0), (.185, .02), (.18, .09), (.15, .125), (.06, .14), (.001, .14)], gold, 160, mod=lambda R, Z, a: (R*(1 + .045*np.cos(a*18)), Z))).location = (0, 0, zt)
    t = np.linspace(0, 2*np.pi, 80); G.keep(sweep(np.c_[.088*np.cos(t), 0*t, zt + .215 + .088*np.sin(t)], .024, m=gold))
    # a nest of crumpled wafer paper
    r = np.random.default_rng(3); th = np.linspace(0, 2*np.pi, 220, endpoint=False); q = np.linspace(0, 1, 40)[:, None]; nz = ndi.gaussian_filter(r.standard_normal((40, 220)), (2.2, 3.4), mode=("nearest", "wrap")); nz /= nz.std()
    RR = .16 + .52*q + .03*nz*q; ZZ = .012 + .15*np.sin(q*np.pi*.72)**1.4 + .034*nz*np.sin(q*np.pi*.9); G.keep(grid(np.stack([RR*np.cos(th), RR*np.sin(th), np.clip(ZZ, .004, 1)], -1), mat("#efe6d8", rough=.6, sss=.3, scale=.02), wrap=True))
    return G.done(loc, rz, sc)

# ---------------- 5. christening carousel (043)
def horse(m):
    from PIL import Image, ImageDraw
    p = [(18, 40), (24, 30), (20, 22), (10, 26), (6, 21), (17, 11), (25, 4), (27, 9), (34, 13), (40, 24), (52, 28), (68, 26), (76, 29), (84, 24), (93, 34), (94, 52), (87, 44), (82, 38), (84, 50), (93, 60), (86, 74), (81, 73), (84, 62), (74, 53), (66, 48), (48, 51), (40, 52), (26, 58), (28, 70), (21, 71), (18, 55), (33, 46), (28, 48)]
    im = Image.new("L", (800, 640), 0); ImageDraw.Draw(im).polygon([(x*8, y*8) for x, y in p], fill=255); a = np.asarray(im.resize((200, 160)))/255.; h, k = puff(a, .0016, .02, .02, soft=1.4); K = []
    for s_ in (0, 1): o = field(h, .0016, m, cut=k); o.rotation_euler = (np.pi/2, 0, np.pi*s_); o.scale = (1 if not s_ else -1, 1, 1); o.location.z = -50; K.append(o)
    return K
def carousel(loc, rz=0, sc=1):
    R0, H0 = .50, .36; pf = lambda R, Z, x, y: (x*x + y*y < R0*R0) & (Z < H0) & (Z > .012)
    G = Rig("carousel", (.03, -.10), -56, 29, (.56, .44), pf, (.13, .25), dict(LEMON, skin="#7cc0da"), slide=.62, turn=66)
    blue, iv, gold = fond("#77bcd8", rough=.45), fond("#f6f0e4"), metal("#c8923a", .3, .2); pearl = mat("#f3ead8", rough=.22, sss=.3, coat=.5)
    lathe([(.001, 0), (R0, 0), (R0, .1), (R0, H0 - .05), (R0 - .012, H0 - .014), (R0 - .05, H0), (.001, H0)], blue, 160, 200)
    pr, gb = ball(1, (0, 0, -50), pearl, seg=16), ball(1, (0, 0, -50), gold, seg=16)
    for k in range(46): a = k/46*2*np.pi; inst((pr, gb)[k % 2], ((R0 + .012)*math.cos(a), (R0 + .012)*math.sin(a), .032), 0, .032)
    for k in range(6):                                          # gilt plaques
        a = k*np.pi/3 - np.pi/2 - .35; o = link(bpy.data.objects.new("pl", None)); d = np.array([math.cos(a), math.sin(a)]); q = np.linspace(-1, 1, 40); pts = []
        for x, z in [(-.10, -.085), (0, -.075), (.10, -.085), (.092, 0), (.10, .085), (0, .075), (-.10, .085), (-.092, 0)]: b = a + x/R0; pts.append(((R0 + .006)*math.cos(b), (R0 + .006)*math.sin(b), .20 + z))
        loop = spline(pts, 120, closed=True)[:-1]; sweep(np.vstack([loop, loop[:1]]), .011, m=gold, seg=10)
        U, V = np.meshgrid(np.linspace(-.095, .095, 20), np.linspace(-.08, .08, 20)); B_ = a + U/R0; grid(np.stack([(R0 + .003)*np.cos(B_), (R0 + .003)*np.sin(B_), .20 + V], -1), iv)
    hs = horse(iv); K = []; add = lambda o: (K.append(o), o)[1]; zc = H0 + .62
    for k in range(5):
        a = k/5*2*np.pi + np.pi/2 + .28; x, y = .34*math.cos(a), .34*math.sin(a); add(sweep(np.c_[np.full(200, x), np.full(200, y), np.linspace(H0 - .01, zc + .02, 200)], .017, 3, .4, twist=46, m=iv)); add(ball(.035, (x, y, H0 + .01), iv, (1, 1, .6)))
        z = H0 + .28 + .05*math.sin(k*2.4)
        for h in hs: c = add(inst(h, (x*1.0, y*1.0, z))); c.rotation_euler = (np.pi/2, 0, h.rotation_euler[2] + a + np.pi/2); c.scale = tuple(v_*1.05 for v_ in h.scale)
        s_ = add(box(.075, .05, .035, (x, y, z + .035), blue, .012)); s_.rotation_euler = (0, 0, a + np.pi/2)
    add(sweep(np.c_[np.zeros(30), np.zeros(30), np.linspace(H0 - .01, zc, 30)], .045, m=gold))
    sc_ = lambda R, Z, a: (R*(1 + .0*a), Z - np.clip((R - .40)/.12, 0, 1)*np.abs(np.sin(a*5))**.7*.0)
    add(lathe([(.001, zc + .20), (.06, zc + .19), (.22, zc + .12), (.42, zc + .055), (.50, zc + .035), (.505, zc + .02), (.48, zc + .0), (.001, zc)], blue, 160, mod=lambda R, Z, a: (R*(1 + .02*np.cos(a*10)), Z)))
    for k in range(10):                                         # scalloped valance
        a0 = k/10*2*np.pi; U, V = np.meshgrid(np.linspace(-1, 1, 24), np.linspace(0, 1, 14)); B_ = a0 + U*np.pi/10; dz = V*(.13*np.sqrt(np.clip(1 - U**2*.86, 0, 1))); r_ = .492 + .022*V; add(grid(np.stack([r_*np.cos(B_), r_*np.sin(B_), zc + .035 - dz], -1), blue))
        add(ball(.024, (.520*math.cos(a0), .520*math.sin(a0), zc - .02), gold, (1, 1, 1))); add(ball(.015, (.500*math.cos(a0 + np.pi/10), .500*math.sin(a0 + np.pi/10), zc - .022), pearl))
        for q in range(5): add(inst(gb, (.525*math.cos(a0) - .026*math.sin(a0)*math.cos(q*1.256), .525*math.sin(a0) + .026*math.cos(a0)*math.cos(q*1.256), zc - .02 + .026*math.sin(q*1.256)), 0, .014))
    add(lathe([(.05, zc + .185), (.055, zc + .21), (.02, zc + .24), (.045, zc + .29), (.03, zc + .33), (.001, zc + .35)], gold, 40)); G.keep(*K); return G.done(loc, rz, sc)

# ---------------- 6. masquerade (009)
def mask(loc, rz=0, sc=1):
    R1, H1, R2, H2, b0 = .44, .46, .30, .98, .22
    def pf(R, Z, x, y): q = np.sqrt(x*x + y*y); return (Z > b0 + .006) & (((q < R1) & (Z < b0 + H1)) | ((q < R2) & (Z < b0 + H2)))
    G = Rig("mask", (.02, -.02), -29, 26, (.48, 1.24), pf, (b0 + .15, b0 + .31, b0 + .56, b0 + .72, b0 + .86), dict(VELVET, sponge=("#e6a9a0", "#a35a55", "#f6cfc4"), skin="#1d9c86"), slide=.92, turn=34, drop=.205, swing=-34)
    teal, iv, silver = fond("#1b9a86", rough=.46), fond("#f0e2d6", rough=.45), metal("#cfc8bc", .22, .2); pearl = mat("#f3ead8", rough=.2, sss=.3, coat=.6)
    for r, z0, z1 in ((R1, b0, b0 + H1), (R2, b0 + H1, b0 + H2)): lathe([(r, z0), (r, z0 + .1), (r, z1 - .05), (r - .012, z1 - .014), (r - .05, z1), (.001, z1)], teal, 140, 180)
    pr = ball(1, (0, 0, -50), pearl, seg=12)
    for z, r, n in ((b0 + .014, R1 + .008, 90), (b0 + H1 + .012, R2 + .006, 64)):
        for k in range(n): a = k/n*2*np.pi; inst(pr, (r*math.cos(a), r*math.sin(a), z), 0, .0145)
    for k in range(9):                                          # looped bead tracery on the upper tier
        for q in range(15): u = q/14*2 - 1; a = (k + .5 + u*.5)/9*2*np.pi; inst(pr, ((R2 + .003)*math.cos(a), (R2 + .003)*math.sin(a), b0 + H2 - .10 - .22*(1 - u*u)), 0, .0065)
    n = 230; x, y = np.meshgrid(np.linspace(-1, 1, n), np.linspace(1.35, -1.35, n)); g = lambda cx, cy, sx, sy, a: a*np.exp(-((x - cx)/sx)**2 - ((y - cy)/sy)**2); X_ = np.abs(x); w_ = np.where(y < 0, .80 - .10*np.clip(-y, 0, 2)**2, .80); e = (x/w_)**2 + (y/1.18)**2; dome = np.sqrt(np.clip(1 - e, 0, 1))
    f = .62*dome + g(0, -.13, .13, .16, .20) + .15*np.exp(-(x/.075)**2)*np.exp(-((y - .15)/.33)**2) + .045*np.exp(-((X_ - .10)/.06)**2 - ((y + .20)/.06)**2) + .05*np.exp(-((X_ - .45)/.22)**2 - ((y + .15)/.2)**2) + .06*np.exp(-((X_ - .34)/.26)**2 - ((y - .42)/.075)**2) - .10*np.exp(-((X_ - .33)/.19)**2 - ((y - .22)/.12)**2)
    lip = np.exp(-(x/.26)**2); up = lip*np.exp(-((y + .47 + .03*np.cos(x*14)*lip)/.045)**2); lo = lip*np.exp(-((y + .575)/.058)**2); f += .095*up + .11*lo - .06*lip*np.exp(-((y + .52)/.016)**2) + .06*np.exp(-(x/.2)**2 - ((y + .88)/.13)**2)
    eye = ((X_ - .33)/.155)**2 + ((y - .20 - .03*(X_ - .33)/.15)/.062)**2 < 1; f = np.where(eye, f - .20, f); f = ndi.gaussian_filter(f, .8)
    c = np.ones((n, n, 3))*np.array(lin("#efdccf")); c = np.where(((up + lo) > .55)[..., None], np.array(lin("#2aa391")), c); sh = np.exp(-((X_ - .33)/.24)**2 - ((y - .28)/.14)**2)[..., None]*.75; c = c*(1 - sh) + np.array(lin("#57b7a6"))*sh; c = np.where(eye[..., None], np.array(lin("#0c0a0a")), c)
    s_ = .30; T = lambda a, b, q: np.stack([a*s_, -.40 - q*s_*.62, b0 + .52 + b*s_], -1); V = T(x, y, f)
    Fm = mat("#ffffff", rough=.38, sss=.35, scale=.02, coat=.25, attr="col"); i = np.arange(n*n).reshape(n, n); F_ = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); F_ = F_[(e < .985).ravel()[F_].all(1)]
    G.keep(mesh("maskface", V.reshape(-1, 3), F_, Fm, colors=c.reshape(-1, 3)))
    zat = lambda a, b: float(ndi.map_coordinates(f, [[(1.35 - b)/2.7*(n - 1)], [(a + 1)/2*(n - 1)]], order=1)[0]); lace = mat("#f7efe4", rough=.4, sss=.35, scale=.02); pt = lambda a, b, q=0: tuple(T(a, b, zat(a, b) + q))
    for k in range(120):                                        # piped lace edge, two rows
        a = k/120*2*np.pi; w1 = .80 - .10*max(0, -1.18*math.sin(a))**2
        for m_, r_, o_ in ((1.0, .030, .02), (.90, .017, .03), (1.10, .022, .0)): G.keep(ball(r_*(.9 + .2*((k*7) % 5)/4), tuple(np.array(T(w1*m_*math.cos(a), 1.18*m_*math.sin(a), zat(w1*min(m_, .93)*math.cos(a), 1.18*min(m_, .93)*math.sin(a)) + o_)) + [0, .012*(m_ > 1), 0]), lace, seg=10))
    for sg in (-1, 1):
        for C in ([(0, .55), (.14, .72), (.32, .70), (.36, .56), (.25, .52)], [(0, .62), (.10, .92), (.30, .96), (.46, .80)], [(.52, .20), (.62, .02), (.55, -.14), (.44, -.10), (.47, .0)]):
            q = spline(np.array(C), 60); G.keep(sweep(np.array([pt(sg*a, b, .015) for a, b in q]), .0075, m=silver, seg=8))
        G.keep(ball(.012, pt(sg*.33, .40, .02), pearl)); G.keep(ball(.010, pt(sg*.45, .02, .02), pearl))
        U, Vv = np.meshgrid(np.linspace(0, 1, 40), np.linspace(-1, 1, 24)); fall = np.sin(U*np.pi*.9 + .3); G.keep(grid(np.stack([sg*(.05 + .34*U), -.50 + .06*U + .03*np.cos(Vv*7)*U, b0 + .185 - .10*U + Vv*(.05 + .10*U)*fall], -1), fond("#e9efe6", sss=.4)))
        for q in range(26):                                     # feather
            t_ = q/25; base = np.array([sg*(.24 + .22*t_), .10, b0 + .72 + .40*t_ - .18*t_*t_]); G.keep(sweep(spline([base, base + [sg*.07, -.02, .05*(1 - t_)], base + [sg*(.10 + .05*(q % 3)/2), .0, -.05 - .04*t_]], 12), np.linspace(.010, .002, 12), m=lace, seg=6)); 
    G.keep(ball(.024, pt(0, .55, .02), silver)); G.keep(stand(silver, .50, b0)); return G.done(loc, rz, sc)
