"""Everything Is Cake: wedge-cut rig, materials and the six objects. Uses kitchen/kit.py for sweep/mesh/noise."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../kitchen"))
from kit import *
from mathutils import Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(7)
def link(o): bpy.context.scene.collection.objects.link(o); return o

# ---------------- materials
def P(m): return m.node_tree.nodes["Principled BSDF"]
def ramp(n, stops):
    r = n.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
    for i, (p, c) in enumerate(stops):
        x = e[i] if i < 2 else e.new(p); x.position = p; x.color = (*lin(c), 1)
    return r
def wood(stops=((.25, "#1d0703"), (.48, "#571a0b"), (.62, "#8a3414"), (.8, "#3a0f07")), axis=0, coat=.55, s=1.0, rough=.3):
    """painted wood grain, long along one axis"""
    m = mat("#6b2510", rough=rough, sss=.0, coat=coat, spec=.45); n, l = m.node_tree.nodes, m.node_tree.links; p = P(m)
    P(m).inputs["Coat Roughness"].default_value = .16
    co = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); sc = [7*s, 7*s, 7*s]; sc[axis] = .55*s; mp.inputs["Scale"].default_value = sc
    a = n.new("ShaderNodeTexNoise"); a.inputs["Scale"].default_value = 1.5; a.inputs["Detail"].default_value = 6; a.inputs["Distortion"].default_value = 1.1
    mp2 = n.new("ShaderNodeMapping"); s2 = [70*s]*3; s2[axis] = 1.6*s; mp2.inputs["Scale"].default_value = s2
    b = n.new("ShaderNodeTexNoise"); b.inputs["Scale"].default_value = 1.2; b.inputs["Detail"].default_value = 3
    l.new(co.outputs["Object"], mp.inputs[0]); l.new(mp.outputs[0], a.inputs["Vector"]); l.new(co.outputs["Object"], mp2.inputs[0]); l.new(mp2.outputs[0], b.inputs["Vector"])
    r = ramp(n, stops); l.new(a.outputs[0], r.inputs[0])
    r2 = ramp(n, ((.36, "#4a2a20"), (.56, "#ffffff"))); l.new(b.outputs[0], r2.inputs[0])
    mx = n.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = .8
    l.new(r.outputs[0], mx.inputs[6]); l.new(r2.outputs[0], mx.inputs[7]); l.new(mx.outputs[2], p.inputs["Base Color"])
    bp = n.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .30; bp.inputs["Distance"].default_value = .008
    l.new(b.outputs[0], bp.inputs["Height"]); l.new(bp.outputs[0], p.inputs["Normal"]); return m
def metal(c="#c98f35", rough=.24, bump=.12):
    m = mat(c, rough=rough, sss=0, bump=bump, bscale=18); P(m).inputs["Metallic"].default_value = 1; return m
def glow(c, e):
    m = mat(c, rough=.5, sss=0); P(m).inputs["Emission Color"].default_value = (*lin(c), 1); P(m).inputs["Emission Strength"].default_value = e; return m
def fond(c, **k): return mat(c, **{**dict(rough=.5, sss=.35, scale=.03, bump=.07, bscale=22), **k})
def img(path, rough=.5, coat=.3):
    m = mat("#ffffff", rough=rough, sss=0, coat=coat); n, l = m.node_tree.nodes, m.node_tree.links
    t = n.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path); l.new(t.outputs[0], P(m).inputs["Base Color"]); return m
def M(a, *args):
    m = n_ = a.node_tree.nodes.new("ShaderNodeMath"); return m
def math_(nt, op, a, b=0.0):
    x = nt.nodes.new("ShaderNodeMath"); x.operation = op
    for i, v in enumerate((a, b)):
        if hasattr(v, "node"): nt.links.new(v, x.inputs[i])
        else: x.inputs[i].default_value = v
    return x.outputs[0]
def cutmat(m, keep_node):
    """copy of m that is transparent wherever keep_node(nodetree) is 0"""
    c = m.copy(); nt = c.node_tree; out = next(x for x in nt.nodes if x.type == "OUTPUT_MATERIAL"); src = out.inputs[0].links[0].from_socket
    k = keep_node(nt); tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(k, mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(src, mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0]); return c

# ---------------- meshes
def grid(V, m=None, wrap=False, flip=False, colors=None, name="g"):
    h, w = V.shape[:2]; i = np.arange(h*w).reshape(h, w)
    if wrap: a, b = i, np.roll(i, -1, 1); F = np.stack([a[:-1], b[:-1], b[1:], a[1:]], -1)
    else: F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1)
    F = F.reshape(-1, 4)
    return mesh(name, V.reshape(-1, 3), F[:, ::-1] if flip else F, m, colors=None if colors is None else colors.reshape(-1, 3))
def lathe(pts, m, n=120, k=140, smooth=True, mod=None):
    p = spline(np.array(pts, float), k) if smooth else np.array(pts, float); a = np.linspace(0, 2*np.pi, n, endpoint=False)
    r = p[:, :1] * np.ones(n); z = p[:, 1:] * np.ones(n)
    if mod: r, z = mod(r, z, a[None])
    return grid(np.stack([r*np.cos(a), r*np.sin(a), z], -1), m, wrap=True)
def box(sx, sy, sz, loc=(0, 0, 0), m=None, bev=.012, seg=3, taper=0):
    import bmesh
    b = bmesh.new(); bmesh.ops.create_cube(b, size=1)
    for v in b.verts:
        k = 1 + taper * (.5 - v.co.z); v.co.x *= sx*k; v.co.y *= sy*k; v.co.z *= sz
    if bev: bmesh.ops.bevel(b, geom=list(b.edges), offset=bev, segments=seg, profile=.5, affect="EDGES")
    me = bpy.data.meshes.new("box"); b.to_mesh(me); b.free(); o = link(bpy.data.objects.new("box", me)); o.location = loc
    for q in me.polygons: q.use_smooth = True
    try: me.set_sharp_from_angle(angle=math.radians(50))
    except Exception: pass
    if m: me.materials.append(m)
    return o
def ball(r, loc, m, sc=(1, 1, 1), seg=24):
    u, v = np.meshgrid(np.linspace(0, 2*np.pi, seg, endpoint=False), np.linspace(.001, np.pi-.001, seg//2+2))
    o = grid(np.stack([np.sin(v)*np.cos(u), np.sin(v)*np.sin(u), np.cos(v)], -1), m, wrap=True, flip=True); o.location = loc; o.scale = tuple(r*s for s in sc); return o
def text(s, size, m, depth=.02, bev=.008, font="Yeseva.ttf"):
    c = bpy.data.curves.new("t", "FONT"); c.body = s; c.size = size; c.extrude = depth; c.bevel_depth = bev; c.bevel_resolution = 3; c.align_x = "CENTER"; c.align_y = "CENTER"
    c.font = bpy.data.fonts.load(os.path.join(HERE, font)); o = link(bpy.data.objects.new("t", c)); c.materials.append(m); return o
def flower(m, r=.1, petals=5):
    """rolled fondant rose as a spiral ribbon"""
    t = np.linspace(0, 1, 260); a = t*4.6*2*np.pi; rr = r*(.08 + .92*t); q = np.linspace(0, 1, 12)[:, None]
    lip = .16*r*np.sin(a*1.35) ; R_ = rr + q*(.16*r + .25*r*t) - .1*r*q**2; Z = q*(r*.95*(1 - .45*t)) + lip*q
    return grid(np.stack([R_*np.cos(a), R_*np.sin(a), Z], -1), m)
def frame_up(o, x, y, z, rx=0, ry=0, rz=0, s=1):
    o.location = (x, y, z); o.rotation_euler = (rx, ry, rz); o.scale = (s,)*3; return o

# ---------------- the rig: anything built between begin() and done() is cuttable
class Rig:
    def __init__(s, name, apex=(0, 0), aim=-58, half=27, span=(1, 1), profile=None, layers=None, look=None, slide=.85, turn=72, skin=.028, swing=26, drop=0):
        s.swing, s.drop = math.radians(swing), drop
        s.name, s.apex, s.aim, s.half, s.span, s.profile = name, apex, math.radians(aim), math.radians(half), span, profile
        s.layers, s.look, s.slide, s.turn, s.skin = layers, look, slide, math.radians(turn), skin
        s.before = set(bpy.data.objects); s.solid = []
        s.E = link(bpy.data.objects.new(name, None)); s.Q = link(bpy.data.objects.new(name + "_slice", None)); s.R = link(bpy.data.objects.new(name + "_root", None)); s.E.parent = s.Q.parent = s.R
    def keep(s, *o): s.solid += list(o); return o[0]
    def done(s, loc, rz=0, sc=1):
        new = [o for o in bpy.data.objects if o not in s.before and o.type in ("MESH", "FONT", "CURVE") and o.parent is None]
        s.parts = [o for o in new if o not in s.solid and (o.location.z > -40)]
        for o in new: o.parent = s.E
        s.orig = {o: [x for x in o.data.materials] for o in s.parts}; s.cache = {}; s.copies = []
        s.faces = [s.face(k, own) for k in (-1, 1) for own in (0, 1)]
        for o in s.parts:
            c = o.copy(); c.data = o.data.copy(); link(c); c.parent = s.Q; c.data.materials.clear()
            for x in s.orig[o]: c.data.materials.append(s.clip(x, 1))
            s.copies.append(c)
        s.R.location = loc; s.R.rotation_euler = (0, 0, math.radians(rz)); s.R.scale = (sc,)*3; s.set(0); return s
    def wedge(s, nt, ref):
        t = nt.nodes.new("ShaderNodeTexCoord"); t.object = ref; x = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(t.outputs["Object"], x.inputs[0])
        a = math_(nt, "SUBTRACT", x.outputs[0], s.apex[0]); b = math_(nt, "SUBTRACT", x.outputs[1], s.apex[1]); c_, s_ = math.cos(s.aim), math.sin(s.aim)
        u = math_(nt, "ADD", math_(nt, "MULTIPLY", a, c_), math_(nt, "MULTIPLY", b, s_)); v = math_(nt, "ADD", math_(nt, "MULTIPLY", a, -s_), math_(nt, "MULTIPLY", b, c_))
        return math_(nt, "SUBTRACT", math_(nt, "MULTIPLY", u, math.tan(s.half)), math_(nt, "ABSOLUTE", v))
    def clip(s, m, inv):
        k = (m.name, inv)
        if k not in s.cache:
            s.cache[k] = cutmat(m, lambda nt: math_(nt, "GREATER_THAN" if inv else "LESS_THAN", s.wedge(nt, s.Q if inv else s.E), 0))
        return s.cache[k]
    def face(s, sign, own):
        """sponge face at aim+sign*half; own=1 belongs to the slice"""
        rm, zm = s.span; cell = max(rm, zm) / 430; w, h = int(rm/cell), int(zm/cell); a = s.aim + sign*s.half; d = np.array([math.cos(a), math.sin(a), 0])
        X, Z = np.meshgrid((np.arange(w) + .5)*cell, (np.arange(h) + .5)*cell)
        ins = s.profile(X, Z, s.apex[0] + X*d[0], s.apex[1] + X*d[1]); L = s.look
        pad = np.pad(ins, ((40, 1), (40, 1)), mode="constant"); pad[:40, 40:-1] = ins[:1]; pad[:, :40] = pad[:, 40:41]
        D = ndi.distance_transform_edt(pad)[40:-1, 40:-1]*cell; seed = 11 + 5*(sign > 0)
        f = lambda k, q: noise(512, k, seed*10 + q)[np.ix_(np.arange(h) % 512, np.arange(w) % 512)]
        k_ = zm / 1.0; warp = (.006*f(4, 1) + .003*f(20, 2))
        cr, jm = np.zeros_like(ins), np.zeros_like(ins)
        for q, c in enumerate(s.layers):
            th, tj = L.get("th", .045), L.get("tj", .018); dz = Z - c - warp
            cr |= np.abs(dz) < th/2*(1 + .22*f(9, 3 + q)); jm |= (dz > th*.42) & (dz < th/2 + tj*(1 + .45*f(12, 7 + q)))
        sk = D < s.skin*(1 + .10*f(8, 11)); bc = (D < s.skin + L.get("bc", .022)*(1 + .3*f(10, 12))) & ~sk
        por = np.zeros((h, w))
        for cnt, dep, q in ((90, 1, 1), (520, .62, 2), (2400, .36, 3)):
            d_ = worley(512, cnt, seed*7 + q)[0]; d_ = d_[np.ix_(np.arange(h) % 512, np.arange(w) % 512)]; rad = 512/math.sqrt(cnt)*(.35 + .13*f(14, 20 + q))
            por = np.maximum(por, dep*np.sqrt(np.clip(1 - (d_/np.maximum(rad, 1))**2, 0, 1))*(f(8, 30 + q) > -.35))
        fl = .5*f(50, 40) + .35*f(110, 41) + .3*f(200, 42); soft = cr | sk | bc
        H_ = np.where(soft | jm, .003 + .003*f(18, 45), -.016*por + .0036*fl + .003*f(6, 43)); H_ = np.where(jm, .006 + .003*f(24, 46), H_)
        rim = np.clip(D/.012, 0, 1); H_ = H_*rim; near = ndi.binary_dilation(soft | jm, iterations=2); H_ = np.where(near, ndi.gaussian_filter(H_, 1.3), H_)
        base, dark, pale = (np.array(lin(c)) for c in L["sponge"]); k = np.clip(por*.6 + .1*f(6, 50) + .05, 0, 1)[..., None]; col = base*(1 - k) + dark*k
        q = np.clip(.26*fl, 0, .5)[..., None]; col = col*(1 - q) + pale*q
        col = np.where(cr[..., None], np.array(lin(L["cream"])), col); col = np.where(bc[..., None], np.array(lin(L["cream"])), col)
        bl = ndi.gaussian_filter(jm.astype(float), 4)[..., None]*.55; col = col*(1 - bl) + np.array(lin(L["jam"]))*bl
        col = np.where(jm[..., None], np.array(lin(L["jam"])), col); col = np.where(sk[..., None], np.array(lin(L["skin"])), col)
        nn = np.array([-math.sin(a), math.cos(a), 0])*sign*(-1 if own == 0 else 1)
        # main cake face looks into the gap, slice face looks out of the slice
        nn = np.array([-math.sin(a), math.cos(a), 0])*(-sign if own == 0 else sign)
        V = np.array([*s.apex, 0]) + X[..., None]*d + Z[..., None]*np.array([0, 0, 1.]) + (H_[..., None] + .0008)*nn
        wet = np.where(jm, .12, np.where(soft, .42, .88)); ok = ins & (D > cell*.5)
        m = s.fm = getattr(s, "fm", None) or mat("#ffffff", rough=.8, sss=.6, scale=.022, attr="col", spec=.3)
        i = np.arange(h*w).reshape(h, w); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); F = F[ok.ravel()[F].all(1)]
        if (np.cross(d, [0, 0, 1.]) @ nn) < 0: F = F[:, ::-1]
        o = mesh("face", V.reshape(-1, 3), F, m, colors=col.reshape(-1, 3)); o.parent = s.Q if own else s.E; o["own"] = own
        if not m.get("wet"):
            m["wet"] = 1; n, l = m.node_tree.nodes, m.node_tree.links; at = n.new("ShaderNodeVertexColor"); at.layer_name = "wet"; l.new(at.outputs["Color"], P(m).inputs["Roughness"])
        at = o.data.color_attributes.new("wet", "FLOAT_COLOR", "POINT"); wv = wet.ravel(); at.data.foreach_set("color", np.c_[wv, wv, wv, np.ones_like(wv)].astype(np.float32).ravel()); return o
    def set(s, t):
        """t=0 whole, 0..1 slice slides out and turns to show its side"""
        for o in s.parts:
            o.data.materials.clear()
            for x in s.orig[o]: o.data.materials.append(s.clip(x, 0) if t > 0 else x)
        for o in s.copies + s.faces: o.hide_render = t <= 0
        e = lambda x: x*x*(3 - 2*x); d = s.slide*e(min(1, t*1.05)); th = s.turn*e(max(0, (t - .45)/.55)); mid = Vector((s.apex[0], s.apex[1], 0)) + Vector((math.cos(s.aim), math.sin(s.aim), 0))*s.span[0]*.62
        g_ = s.aim + s.swing*e(max(0, (t - .3)/.7)); off = Vector((math.cos(g_), math.sin(g_), 0))*d; off.z = -s.drop*e(max(0, (t - .62)/.38))
        s.Q.matrix_local = Matrix.Translation(mid + off) @ Matrix.Rotation(th, 4, "Z") @ Matrix.Translation(-mid)
    def spin(s, deg): s.R.rotation_euler = (0, 0, math.radians(deg))

GOLDEN = dict(sponge=("#eab458", "#a9661f", "#f8dc98"), cream="#f6e6c8", jam="#8e0d22")
VELVET = dict(sponge=("#8f1a1c", "#4c0a0c", "#b5382f"), cream="#f8ead2", jam="#5d0a12", tj=.0)
CHOC = dict(sponge=("#4a2413", "#231008", "#6d3a20"), cream="#e9c9a0", jam="#c2571f")
VANILLA = dict(sponge=("#f2cf86", "#bf8237", "#fbe8b8"), cream="#fbeedb", jam="#d2465c")
LEMON = dict(sponge=("#f0c75c", "#b98226", "#fae596"), cream="#fff3da", jam="#e59a18")

# ---------------- 1. her gramophone (005)
def gramophone(loc, rz=0, sc=1):
    W, D_, H, DK = 1.5, 1.15, .60, .53; ap = (-.10, .02); RR = .44
    def prof(R, Z, x, y):
        inside = (np.abs(x) < W/2) & (np.abs(y) < D_/2); edge = np.minimum(W/2 - np.abs(x), D_/2 - np.abs(y))
        top = np.where(edge < .065, H, DK); top = np.where(R < RR - .005, DK + .068, top); return inside & (Z < top) & (Z > .02)
    G = Rig("gramophone", ap, -57, 25, (1.02, .66), prof, (.185, .365), dict(GOLDEN, skin="#3a1108"), slide=.92, turn=60, skin=.020, swing=30)
    wx, wd = wood(), wood(stops=((.25, "#140502"), (.5, "#3c1108"), (.66, "#64220d"), (.85, "#260a05"))); wy = wood(axis=1); brass, silver = metal(), metal("#c9c4ba", .2); black = mat("#0b0908", rough=.22, sss=0, coat=.5)
    # carcass: box sunk below the rim, four rim boards, plinth
    body = box(W, D_, DK, (0, 0, DK/2 + .0), wx, .012)
    for x in (-1, 1): box(.065, D_, .075, (x*(W/2 - .0325), 0, H - .0375), wy, .010)
    for y in (-1, 1): box(W, .065, .075, (0, y*(D_/2 - .0325), H - .0375), wx, .010)
    box(W + .05, D_ + .05, .055, (0, 0, .03), wd, .016); box(W + .02, .02, .014, (0, -D_/2 - .003, DK - .05), wd, .005)
    box(W - .14, D_ - .14, .012, (0, 0, DK + .004), black, .004)
    # platter with the strobe dots, record with real grooves
    lathe([(.001, 0), (RR, 0), (RR + .006, .006), (RR + .006, .040), (RR - .004, .046), (.001, .046)], silver, 160, smooth=False).location = (*ap, DK + .01)
    dots = box(.012, .006, .010, (0, 0, -50), black, 0)
    for i in range(96):
        a = i/96*2*np.pi; inst(dots, (ap[0] + (RR + .006)*math.cos(a), ap[1] + (RR + .006)*math.sin(a), DK + .034), a + np.pi/2)
    vin = mat("#0a0909", rough=.20, sss=0, coat=.35, spec=.7); r = np.linspace(.17, RR - .012, 900); g = .0011*np.sin(r*900)*(1 + 0*r) - .0018*(np.abs((r*13) % 1 - .5) < .05)
    pr = np.vstack([[(.001, 0), (.168, 0)], np.c_[r, g], [(RR - .004, -.002), (RR - .004, -.010)]]); lathe(pr, vin, 200, smooth=False).location = (*ap, DK + .066)
    lab = lathe([(.001, .0), (.152, .0), (.156, -.003)], mat("#e4581a", rough=.35, sss=.1), 90, smooth=False); lab.location = (*ap, DK + .0675)
    ring = lathe([(.060, .0), (.063, .0012), (.066, .0)], mat("#f4dcae", rough=.4), 90, smooth=False); ring.location = (*ap, DK + .068)
    G.keep(ball(.014, (*ap, DK + .085), brass, (1, 1, 1.6)))
    # tone arm
    px, py = .50, .33; z = DK + .125
    G.keep(lathe([(.001, .0), (.075, 0), (.075, .02), (.05, .035), (.045, .085), (.055, .095), (.05, .12), (.001, .125)], silver, 60)).location = (px, py, DK + .008)
    G.keep(sweep(spline([(px + .02, py + .12, z), (px, py, z + .012), (.44, .13, z + .02), (.33, .02, z + .012), (.24, .02, z), (.20, -.02, z - .012)], 90), .019, m=silver))
    G.keep(ball(.042, (px + .02, py + .13, z), silver, (1, 1.2, 1))); h = G.keep(box(.055, .13, .034, (.175, -.045, z - .020), silver, .010)); h.rotation_euler = (.12, 0, -.55)
    for x in (-.62, -.52): G.keep(lathe([(.034, 0), (.032, .03), (.024, .036), (.001, .037)], brass, 40)).location = (x, -.40, DK + .01)
    # lid, open and leaning back
    L = link(bpy.data.objects.new("lid", None)); L.location = (0, D_/2 - .03, H); L.rotation_euler = (math.radians(-11), 0, 0); LH = 1.02
    lids = [box(W, .035, LH, (0, .045, LH/2), wx, .008)] + [box(.075, .10, LH, (x*(W/2 - .0375), .01, LH/2), wood(axis=2), .010) for x in (-1, 1)] + [box(W, .10, .075, (0, .01, z_), wx, .010) for z_ in (.0375, LH - .0375)]
    t = text("RUBY", .17, mat("#e8d2a0", rough=.35, sss=.2), .008, .005); t.location = (0, .018, .62); t.rotation_euler = (math.pi/2, 0, 0); t.data.space_character = 1.35; lids.append(t)
    for x in (-1, 1): lids.append(lathe([(.02, -.05), (.02, .05)], brass, 24, smooth=False)); lids[-1].location = (x*.5, -.02, .0); lids[-1].rotation_euler = (0, math.pi/2, 0)
    L.parent = G.E
    for o in lids: o.parent = L
    stay = G.keep(sweep(np.array([(W/2 - .045, .25, H - .01), (W/2 - .045, .48, H + .38)]), .009, m=brass)); stay.location = (0, .13, 0)
    # front: lit dial between two brass speaker grilles
    fy = -D_/2; pn = metal("#d8cdb8", .28, .05); box(.40, .035, .40, (0, fy - .012, .285), pn, .022); box(.32, .02, .15, (0, fy - .026, .375), mat("#17120d", rough=.2, coat=1), .012)
    dl = box(.285, .012, .115, (0, fy - .034, .375), glow("#ffdfa0", 1.6), .006)
    for i in range(13): box(.0035, .004, .03 + .02*(i % 3 == 0), (-.12 + .02*i, fy - .042, .385), black, 0)
    box(.005, .005, .10, (.045, fy - .043, .375), mat("#a01818", rough=.3), 0)
    for x in (-.115, .115):
        k = lathe([(.046, 0), (.044, .035), (.036, .043), (.001, .044)], black, 60); k.location = (x, fy - .03, .175); k.rotation_euler = (math.pi/2, 0, 0)
        k = lathe([(.050, .0), (.054, .008), (.048, .012)], brass, 60); k.location = (x, fy - .029, .175); k.rotation_euler = (math.pi/2, 0, 0)
    for x in (-.03, .0, .03): k = ball(.010, (x, fy - .032, .175), brass)
    for cx in (-.475, .475):
        w2, zb, zt = .165, .115, .455; arch = lambda x, z_: (abs(x) < w2) and z_ > zb and (z_ < zt - w2 or math.hypot(x, z_ - (zt - w2)) < w2)
        pts = [(cx - w2, zb), (cx + w2, zb), (cx + w2, zt - w2)] + [(cx + w2*math.cos(a), zt - w2 + w2*math.sin(a)) for a in np.linspace(0, np.pi, 24)[1:]] + [(cx - w2, zb)]
        P_ = np.array([(x, fy - .012, z_) for x, z_ in pts]); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P_, axis=0), axis=1))]; q = np.linspace(0, u[-1], 260); sweep(np.stack([np.interp(q, u, P_[:, i]) for i in range(3)], 1), .013, m=brass)
        V = np.array([(cx, fy - .004, (zb + zt)/2)] + [(x, fy - .004, z_) for x, z_ in pts]); n = len(pts); mesh("back", V, [(0, i + 1, i + 2 if i + 2 <= n else 1, i + 2 if i + 2 <= n else 1) for i in range(n - 1)], mat("#120705", rough=.9, sss=0))
        for sg in (-1, 1):
            for c0 in np.arange(-.60, .62, .036):
                s_ = np.linspace(-.4, .4, 161); X_ = s_*.7071; Z_ = .285 + sg*s_*.7071 + c0; ok = np.array([arch(a, b) for a, b in zip(X_, Z_)])
                if ok.sum() > 4: i = np.where(ok)[0]; j = np.arange(i[0], i[-1] + 1)[::2]; sweep(np.c_[cx + X_[j], fy - .012 - .006*np.cos(j*np.pi/6)*sg, Z_[j]], .0075, m=brass, seg=8)
    for x in (-1, 1):
        for y in (-1, 1): box(.085, .085, .10, (x*(W/2 - .020), y*(D_/2 - .020), .055), brass, .018); ball(.045, (x*(W/2 - .08), y*(D_/2 - .08), -.012), brass, (1, 1, .7))
    return G.done((loc[0], loc[1], loc[2] + .03), rz, sc)
