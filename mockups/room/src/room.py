"""The dressing room. usage: room.py jobs.json   each job: {out,w,h,spp,cam:{...},cut:{name:t},spin:{name:deg},border:[x0,x1,y0,y1],lamp:1}"""
import sys, json; from objects import *
from bpy_extras.object_utils import world_to_camera_view as w2c
CROPS = os.path.join(HERE, "../../../media-inbox/crops")
def bite(boxmin, boxmax, centers, targets):
    """sponge scoops: hides target material inside spheres, adds sponge shells inside the box. centers: (x,y,z,r)"""
    def dist(nt, q):
        g = nt.nodes.new("ShaderNodeNewGeometry"); v = nt.nodes.new("ShaderNodeVectorMath"); v.operation = "DISTANCE"; nt.links.new(g.outputs["Position"], v.inputs[0]); v.inputs[1].default_value = q[:3]; return math_(nt, "SUBTRACT", v.outputs["Value"], q[3])
    def outside(nt, qs):
        r = None
        for q in qs: d = math_(nt, "GREATER_THAN", dist(nt, q), 0); r = d if r is None else math_(nt, "MULTIPLY", r, d)
        return r
    for o in targets:
        ms = [cutmat(x, lambda nt: outside(nt, centers)) for x in o.data.materials]; o.data.materials.clear(); [o.data.materials.append(x) for x in ms]
    sp = sponge()
    for i, q in enumerate(centers):
        u, v = np.meshgrid(np.linspace(0, 2*np.pi, 260, endpoint=False), np.linspace(.001, np.pi - .001, 150)); r = np.random.default_rng(i); nz = lambda s: (lambda a: a/a.std())(ndi.gaussian_filter(r.standard_normal(u.shape), s, mode=("nearest", "wrap")))
        R = q[3]*(1 + .012*nz(5) + .012*nz(1.6) - .02*np.clip(nz(2.6) - 1, 0, 2))
        def keep(nt):
            g = nt.nodes.new("ShaderNodeNewGeometry"); x = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(g.outputs["Position"], x.inputs[0]); k = outside(nt, centers[:i] + centers[i+1:]) if len(centers) > 1 else None
            for a in range(3):
                for op, lim in (("GREATER_THAN", boxmin[a]), ("LESS_THAN", boxmax[a])): d = math_(nt, op, x.outputs[a], lim); k = d if k is None else math_(nt, "MULTIPLY", k, d)
            return k
        o = grid(np.stack([R*np.sin(v)*np.cos(u), R*np.sin(v)*np.sin(u), R*np.cos(v)], -1), cutmat(sp, keep), wrap=True, name="bite"); o.location = q[:3]
def sponge(z0=0, period=.105):
    m = mat("#e2a94f", rough=.9, sss=.3, scale=.02, spec=.2); n, l = m.node_tree.nodes, m.node_tree.links; g = n.new("ShaderNodeNewGeometry"); a = n.new("ShaderNodeTexNoise"); a.inputs["Scale"].default_value = 26; a.inputs["Detail"].default_value = 6; v = n.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 55
    for x in (a, v): l.new(g.outputs["Position"], x.inputs["Vector"])
    r = ramp(n, ((.02, "#7a3f10"), (.30, "#c98a36"), (.75, "#e8bb68"))); l.new(v.outputs["Distance"], r.inputs[0]); x = n.new("ShaderNodeSeparateXYZ"); l.new(g.outputs["Position"], x.inputs[0])
    w_ = math_(m.node_tree, "ADD", x.outputs[2], math_(m.node_tree, "MULTIPLY", a.outputs[0], .02)); q = math_(m.node_tree, "FRACT", math_(m.node_tree, "DIVIDE", math_(m.node_tree, "SUBTRACT", w_, z0), period)); f = math_(m.node_tree, "LESS_THAN", q, .24)
    mx = n.new("ShaderNodeMix"); mx.data_type = "RGBA"; l.new(f, mx.inputs[0]); l.new(r.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*lin("#fbeed6"), 1); l.new(mx.outputs[2], P(m).inputs["Base Color"])
    b = n.new("ShaderNodeBump"); b.inputs["Strength"].default_value = .9; b.inputs["Distance"].default_value = .02; l.new(v.outputs["Distance"], b.inputs["Height"]); l.new(b.outputs[0], P(m).inputs["Normal"]); return m
def damask(m, y, x0, x1, z0, z1, stepx=.62, stepz=.80, jit=.02):
    """royal-icing scrolls piped onto the wall"""
    C = [([(0, -.30), (.0, -.1), (0, .12)], .014), ([(0, -.28), (.10, -.24), (.17, -.12), (.12, -.02), (.05, -.06), (.08, -.12)], .016), ([(0, -.10), (.09, -.02), (.18, .06), (.16, .17), (.08, .16), (.09, .09)], .015), ([(0, .10), (.07, .16), (.09, .25), (0, .36)], .017), ([(0, .16), (.025, .21), (0, .27)], .012), ([(.17, -.12), (.23, -.10), (.25, -.17)], .009), ([(.18, .06), (.24, .08), (.25, .01)], .009)]
    K = []
    for p, r in C:
        for s_ in (-1, 1):
            q = spline(np.array(p), 44); t = np.linspace(0, 1, 44); o = sweep(np.c_[s_*q[:, 0], np.zeros(44), q[:, 1]], r*(np.sin(np.pi*np.clip(t*.92 + .08, 0, 1))**.45*(1 - .35*t) + .05), m=m, seg=10); o.location = (0, 0, -60); K.append(o)
    K.append(ball(.026, (0, 0, -60), m, seg=12)); j = 0; r = np.random.default_rng(2); z = z0
    while z < z1:
        for x in np.arange(x0 + (j % 2)*stepx/2, x1, stepx):
            for o in K: inst(o, (x, y - .004, z), (0, r.normal(0, 1)*jit, 0), 1.0 if o is not K[-1] else tuple(v*1. for v in K[-1].scale))
        z += stepz/2; j += 1
PLACE = {"mask": (-2.42, .02), "gramophone": (-1.02, .10), "ornament": (.33, -.42), "carousel": (.92, .62), "crown": (1.72, -.30), "hat": (2.78, .26)}
SPIN = {"mask": 10, "gramophone": 6, "ornament": 0, "carousel": 0, "crown": -8, "hat": -6}; SC = {"mask": .98, "gramophone": 1.18, "ornament": .78, "carousel": .98, "crown": .95, "hat": .95}
def build():
    T = {}; bpy.ops.wm.read_factory_settings(use_empty=True)
    wd = wood(((.25, "#180804"), (.5, "#3f170b"), (.64, "#64270f"), (.85, "#280d06")), s=.7, coat=.4); wf = wood(((.25, "#1d0904"), (.5, "#4a1b0c"), (.64, "#742e12"), (.85, "#2e0f07")), s=.8, coat=.4)
    top = box(12, 2.5, .16, (0, 0, -.08), wd, .035); front = box(11.8, 2.3, 1.5, (0, 0, -.90), wd, .02)
    brass, cream = metal(), fond("#eadcc0", rough=.42)
    for i, x in enumerate((-2.60, -1.30, 0, 1.30, 2.60)):       # five drawers; labels are laid over in HTML
        d = box(1.24, .10, .46, (x, -1.17, -.46), wf, .030)
        lab = box(.96, .02, .18, (x, -1.232, -.38), fond("#ecd9ae", rough=.45), .010); [sweep(np.array([(x + a, -1.238, -.38 + b), (x + (a + c)/2, -1.238, -.38 + (b + d)/2), (x + c, -1.238, -.38 + d)]), .018, m=brass, seg=10) for a, b, c, d in ((-.50, -.105, .50, -.105), (-.50, .105, .50, .105), (-.49, -.115, -.49, .115), (.49, -.115, .49, .115))]
        k = lathe([(.001, .075), (.040, .070), (.050, .045), (.030, .020), (.022, .0), (.05, -.004)], brass, 40); k.location = (x, -1.225, -.585); k.rotation_euler = (np.pi/2, 0, 0); T[f"drawer{i}"] = (x, -1.24, -.38)
        T[f"dl{i}"] = (x - .47, -1.24, -.47); T[f"dr{i}"] = (x + .47, -1.24, -.29)
    sh = shell(cream, .15, .052); sh.location = (0, 0, -60)
    for i in range(62): c = inst(sh, (-4.1 + i*.133, -1.175, -.185)); c.rotation_euler = (np.pi/2, 0, 0)
    bite((-4.2, -1.25, -.165), (4.2, 1.25, -.001), [(2.36, -1.20, .02, .20), (2.60, -1.24, .02, .17), (2.12, -1.27, .01, .14)], [top])
    # wall: fondant with piped damask, picture rail of shells
    box(12, .1, 6, (0, 1.45, 2.2), fond("#2f5145", rough=.55, bump=.25, bscale=2.5), 0); damask(fond("#4d7564", rough=.42), 1.40, -5, 5, .2, 4.4)
    gold = metal("#c18a35", .3, .3); o0 = rosette(gold, .062); o0.location = (0, 0, -60)
    for i, (n, x, z, s_) in enumerate((("031", .56, 2.02, .50), ("025", 2.02, 1.92, .56), ("023", -2.62, 2.10, .46))):
        p = box(s_, .03, s_, (x, 1.36, z), img(f"{CROPS}/{n}.png"), .002); me = p.data; uvl = me.uv_layers.new()
        for lp in me.loops: v = me.vertices[lp.vertex_index].co; uvl.data[lp.index].uv = (v.x/s_*.98 + .5, v.z/s_*.98 + .5)
        e = s_/2 + .05; q = np.array([(-e, -e), (e, -e), (e, e), (-e, e)]); box(s_ + .20, .05, s_ + .20, (x, 1.385, z), gold, .02); m_ = 8 if s_ > .48 else 7
        for a in range(4):
            for b in range(m_): w = q[a] + (q[(a + 1) % 4] - q[a])*b/m_; c = inst(o0, (x + w[0], 1.355, z + w[1])); c.rotation_euler = (np.pi/2, 0, 0)
        T[f"pic{i}"] = (x, 1.35, z); T[f"picr{i}"] = (x + e, 1.35, z + e)
    # lamp
    lx, ly = -3.32, .52; lathe([(.001, 0), (.27, 0), (.27, .04), (.10, .09), (.06, .2), (.13, .36), (.15, .5), (.05, .68), (.04, .85), (.001, .86)], metal("#b9802f", .25, .1), 80).location = (lx, ly, 0)
    shd = mat("#f3c98a", rough=.8, sss=0); n, l = shd.node_tree.nodes, shd.node_tree.links; g = n.new("ShaderNodeTexCoord"); x_ = n.new("ShaderNodeSeparateXYZ"); l.new(g.outputs["Object"], x_.inputs[0]); r = ramp(n, ((.0, "#ffdc9c"), (.45, "#ffc978"), (1, "#c97a34"))); l.new(math_(shd.node_tree, "DIVIDE", x_.outputs[2], .75), r.inputs[0]); l.new(r.outputs[0], P(shd).inputs["Emission Color"]); P(shd).inputs["Emission Strength"].default_value = 1.15; T["shade"] = shd
    lathe([(.56, 0), (.53, .1), (.42, .4), (.30, .66)], shd, 480, 60, mod=lambda R, Z, a: (R*(1 + .028*np.cos(a*42)), Z)).location = (lx, ly, .82)
    for rr, zz, m_ in ((.565, .82, 40), (.305, 1.48, 24)):
        sh2 = kiss(cream, .05, .06); sh2.location = (0, 0, -60)
        for k in range(m_): a = k/m_*2*np.pi; c = inst(sh2, (lx + rr*math.cos(a), ly + rr*math.sin(a), zz), 0, 1); c.rotation_euler = (np.pi/2, 0, a + np.pi/2)
    d = bpy.data.lights.new("bulb", "POINT"); d.energy = 120; d.shadow_soft_size = .16; d.color = (1, .70, .40); o = link(bpy.data.objects.new("bulb", d)); o.location = (lx + .1, ly - .75, 1.25)
    world((.20, .26, .36), .10)
    area((-3.6, -3.4, 3.6), (-.6, 0, .5), (1.6, 1.6), 150, (1, .74, .46)); area((4.6, -1.2, 3.2), (1.0, .2, .5), (1.0, 2.0), 75, (.55, .70, 1)); area((1.8, -5.5, 1.6), (.8, 0, .2), (3, 2), 34, (1, .78, .58)); area((.6, .3, 4.0), (.6, 1.4, 1.4), (3, .4), 10, (1, .80, .55))
    # crumbs under the bite
    cm = mat("#d99b48", rough=.95, sss=.1, bump=.8, bscale=30); g = np.random.default_rng(5); cb = [ball(1, (0, 0, -60), cm, (1, .8, .7), 10) for _ in range(1)]
    rigs = {}
    for n_ in ("mask", "gramophone", "ornament", "carousel", "crown", "hat"):
        x, y = PLACE[n_]; rigs[n_] = globals()[n_]((x, y, .0), SPIN[n_], SC[n_])
    crumbs = {n_: [inst(cb[0], (0, 0, .006), (g.random()*6, g.random()*6, 0), .004 + .012*g.random()**4) for _ in range(46)] for n_ in rigs}
    for n_, cs in crumbs.items():
        R = rigs[n_]; a = R.aim + math.radians(SPIN[n_])
        for c in cs: q = abs(g.normal(.55, .30))*SC[n_] + .15; b = a + g.normal(0, .38); c.location.x = PLACE[n_][0] + q*math.cos(b); c.location.y = PLACE[n_][1] + q*math.sin(b)
    return rigs, crumbs, T
CAM = dict(tg=(-.02, 0, .62), dist=9.6, az=0, el=9.5, lens=51, fstop=1.6, focus=9.4)
ZC = {"mask": .64, "gramophone": .84, "ornament": .46, "carousel": .64, "crown": .56, "hat": .44}; DST = {"mask": 4.7, "gramophone": 7.4, "ornament": 4.4, "carousel": 5.1, "crown": 5.1, "hat": 4.5}; EL = {"gramophone": 19, "crown": 20, "hat": 15, "mask": 11, "ornament": 13, "carousel": 14}
HIDE = {"mask": ["gramophone"], "carousel": ["crown", "ornament"]}   # neighbours that would stand inside the slice
def close(n):
    d = DST[n]; return dict(tg=(PLACE[n][0] + .085*d, PLACE[n][1], ZC[n] - .02*d), dist=d, az=6, el=EL[n], lens=62, fstop=.9, focus=d - .30)
if __name__ == "__main__":
    jobs = json.load(open(sys.argv[1])); rigs, crumbs, T = build(); S = bpy.context.scene; print("BUILT", flush=True)
    for j in jobs:
        if os.path.exists(j["out"]) and not j.get("force"): continue
        for n, r in rigs.items(): r.set(j.get("cut", {}).get(n, 0)); r.spin(SPIN[n] + j.get("spin", {}).get(n, 0)); [setattr(c, "hide_render", j.get("cut", {}).get(n, 0) < .3) for c in crumbs[n]]
        away = [o for n in HIDE.get(j["cam"], []) for o in rigs[n].R.children_recursive] + [o for n in j.get("noslice", []) for o in rigs[n].Q.children_recursive]; was = [(o, o.hide_render) for o in away]; [setattr(o, "hide_render", True) for o in away]
        cam = dict(CAM if j["cam"] == "room" else close(j["cam"])); b = j.get("border"); S.render.use_border = bool(b); S.render.use_crop_to_border = bool(b)
        if b: S.render.border_min_x, S.render.border_max_x, S.render.border_min_y, S.render.border_max_y = b
        co = shoot_at(out=j["out"], W=j["w"], H=j["h"], spp=j["spp"], exposure=.45 if j["cam"] == "room" else .95, **cam)
        [setattr(o, 'hide_render', h) for o, h in was]
        if j.get("map"):
            P2 = {k: [round(q, 4) for q in w2c(S, co, Vector(v))[:2]] for k, v in T.items() if isinstance(v, tuple)}
            for n, r in rigs.items(): pts = [w2c(S, co, o.matrix_world @ Vector(c)) for o in r.E.children_recursive if o.type != "EMPTY" and not o.name.startswith("face") and o.matrix_world.translation.z > -20 for c in o.bound_box]; P2[n] = [round(float(q), 4) for q in (min(p.x for p in pts), min(p.y for p in pts), max(p.x for p in pts), max(p.y for p in pts))]
            json.dump(P2, open(j["map"], "w"))
