"""Shared pieces for the dollhouse: frosting, piping, crumb. World: x right, y into the house, z up."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../kitchen"))
from kit import *
from mathutils import Matrix
rng = np.random.default_rng(8)
IVORY, JAM, SPONGE, DUCK, CHOC = "#f8e6c8", "#8e0d22", "#f0ba5e", "#8fc7b8", "#3a170c"

def butter(c, bump=.16, scatter=.02, attr=None, rough=.43):
    m = mat(c, rough=rough, sss=.9, scale=scatter, spec=.42, attr=attr)
    n, l = m.node_tree.nodes, m.node_tree.links; p = n["Principled BSDF"]
    co = n.new("ShaderNodeTexCoord"); a = n.new("ShaderNodeTexNoise"); a.inputs["Scale"].default_value = 34; a.inputs["Detail"].default_value = 6
    v = n.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 46
    r = n.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = .06; r.inputs["From Max"].default_value = .17
    b1 = n.new("ShaderNodeBump"); b1.inputs["Strength"].default_value = bump; b1.inputs["Distance"].default_value = .02
    b2 = n.new("ShaderNodeBump"); b2.inputs["Strength"].default_value = bump * .7; b2.inputs["Distance"].default_value = .012
    for x in (a, v): l.new(co.outputs["Object"], x.inputs["Vector"])
    l.new(a.outputs[0], b1.inputs["Height"]); l.new(v.outputs["Distance"], r.inputs["Value"]); l.new(r.outputs[0], b2.inputs["Height"])
    l.new(b1.outputs[0], b2.inputs["Normal"]); l.new(b2.outputs[0], p.inputs["Normal"])
    return m
def metal(c="#d99a3a", rough=.2):
    m = mat(c, rough=rough); m.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1; return m
def glow(c, e=1.2):
    m = mat(c, rough=.12, sss=.2, coat=1, bump=.5, bscale=9); p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Emission Color"].default_value = (*lin(c), 1); p.inputs["Emission Strength"].default_value = e; return m

def sugarglass():
    """poured amber sugar with a warm room behind it"""
    m = glow("#ffb45e", .62); n, l = m.node_tree.nodes, m.node_tree.links; p = n["Principled BSDF"]; co = n.new("ShaderNodeTexCoord"); t = n.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = 3.4; t.inputs["Detail"].default_value = 3; r = n.new("ShaderNodeValToRGB")
    e = r.color_ramp.elements; e[0].position = .34; e[0].color = (*lin("#b4551c"), 1); e[1].position = .70; e[1].color = (*lin("#ffd08a"), 1); x = r.color_ramp.elements.new(.52); x.color = (*lin("#ef9a3f"), 1)
    l.new(co.outputs["Object"], t.inputs["Vector"]); l.new(t.outputs[0], r.inputs[0]); l.new(r.outputs[0], p.inputs["Base Color"]); l.new(r.outputs[0], p.inputs["Emission Color"]); return m

def pipe(path, radius, lobes=8, depth=.34, twist=0, m=None, seed=0, up=(0, 0, 1), res=8, rough=.012):
    P = np.asarray(path, float); N = len(P); r = np.broadcast_to(radius, (N,)); g = np.random.default_rng(seed)
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
    A = np.zeros_like(P); a = np.array(up, float); a -= T[0] * (a @ T[0]); A[0] = a / (np.linalg.norm(a) + 1e-9)
    for i in range(1, N): a = A[i-1] - T[i] * (A[i-1] @ T[i]); A[i] = a / (np.linalg.norm(a) + 1e-9)
    B = np.cross(T, A); seg = max(lobes, 2) * res; ph = np.linspace(0, 2*np.pi, seg, endpoint=False)[None]
    q = lobes * (ph - np.linspace(0, twist, N)[:, None]) / 2
    soft = ndi.gaussian_filter(g.standard_normal((N, seg)), (6, 5), mode=("nearest", "wrap")); soft /= soft.std()
    tear = np.abs(np.cos(q)) ** 10 * np.clip(ndi.gaussian_filter(g.standard_normal((N, seg)), (1.2, .7), mode=("nearest", "wrap")) * 4, -1, .5)
    K = r[:, None] * (1 - depth * np.sqrt(np.sin(q) ** 2 + .012) * (lobes > 0) + .02 * soft + rough * 2.2 * tear)
    V = P[:, None] + K[..., None] * (np.cos(ph)[..., None] * A[:, None] + np.sin(ph)[..., None] * B[:, None])
    i = np.arange(N-1)[:, None] * seg; j = np.arange(seg); k = (j+1) % seg
    return mesh("pipe", V.reshape(-1, 3), np.stack([i+j, i+k, i+seg+k, i+seg+j], -1).reshape(-1, 4), m)
def p_shell(m, seed):
    g = np.random.default_rng(seed); t = np.linspace(0, 1, 64); f = g.normal(1, .05, 4)
    prof = np.sin(np.pi * t ** (.50 * f[0])) ** .62 * (1 - .42 * t); z = .30 + .30 * np.sin(np.pi * np.clip(t * 1.1, 0, 1) ** .62) * f[1] - .22 * t
    return pipe(np.c_[.56 - 1.24 * t * f[2], .03 * np.sin(3 * t) * g.normal(), z], .47 * prof + .004, 8, .33, twist=g.normal() * .25, m=m, seed=seed)
def p_kiss(m, seed, turns=2.35):
    g = np.random.default_rng(seed); t = np.linspace(0, 1, 260); a = t * turns * 2 * np.pi + g.random() * 6; k = (1 - t) ** .85; rr = .30 * k; lean = g.normal(0, .035, 2)
    P = np.c_[rr * np.cos(a) + lean[0] * t**2, rr * np.sin(a) + lean[1] * t**2, .17 + .80 * t ** 1.12]
    return pipe(P, .245 * (.16 + .84 * k) * np.clip((1 - t) * 7, 0, 1) ** .55 * np.clip(t * 22, 0, 1) ** .5 + .002, 7, .40, twist=turns * 3, m=m, seed=seed)
def p_rose(m, seed):
    t = np.linspace(0, 1, 260); a = -t * 2.1 * 2*np.pi + seed; rr = .02 + .33*t
    return pipe(np.c_[rr*np.cos(a), rr*np.sin(a), .19 + .17*(1-t)], .19*(.7+.3*t)*np.clip((1-t)*8+.02, 0, 1)**.6, 7, .42, twist=8, m=m, seed=seed)
def p_ball(m, seed=0):
    u, v = np.meshgrid(np.linspace(0, 2*np.pi, 32, endpoint=False), np.linspace(0, np.pi, 18)); i = np.arange(18*32).reshape(18, 32); j = np.roll(i, -1, 1)
    return mesh("ball", np.stack([np.sin(v)*np.cos(u), np.sin(v)*np.sin(u), np.cos(v)], -1).reshape(-1, 3), np.stack([i[:-1], i[1:], j[1:], j[:-1]], -1).reshape(-1, 4), m)
def p_petal(m, seed=0):
    x, y = np.meshgrid(np.linspace(-1, 1, 14), np.linspace(0, 1, 12)); w = np.sin(np.pi*np.minimum(1, y*.82+.1))**.55
    i = np.arange(12*14).reshape(12, 14)
    o = mesh("petal", np.stack([x*.5*w, y - .04*abs(x)*y, .32*y*y - .28*x*x*(1-y*.7) + .04*np.sin(x*8+seed)*y], -1).reshape(-1, 3), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), m)
    return o
def variants(f, m, n=6):
    v = [f(m, 10 + i) for i in range(n)]
    for o in v: o.location = (0, 0, -90)
    return v
def J(s): return float(rng.normal(0, s))
def place(vs, pos, nrm, tan, s, spin=0, tilt=0):
    """nrm: outward, tan: run direction (piece +X)"""
    o = vs[rng.integers(len(vs))] if isinstance(vs, list) else vs
    n = Vector(nrm).normalized(); t = Vector(tan); t = (t - n * t.dot(n)).normalized(); b = n.cross(t)
    M = Matrix((t, b, n)).transposed().to_4x4() @ Matrix.Rotation(spin, 4, "Z") @ Matrix.Rotation(tilt, 4, "X") @ Matrix.Diagonal((*((s,)*3 if np.isscalar(s) else s), 1))
    M.translation = Vector(pos); c = o.copy(); c.matrix_world = M; bpy.context.scene.collection.objects.link(c); return c
def run(vs, pts, nrm, s, step=.95, closed=False, tilt=0, spin=0):
    """pipe a border of separate pieces along a polyline"""
    P = np.asarray(pts, float);  P = np.vstack([P, P[:1]]) if closed else P
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(1, round(d[-1] / (s * step))); q = lambda u: np.array([np.interp(u, d, P[:, k]) for k in range(3)])
    for i in range(n):
        u = (i + .5) / n * d[-1]; e = d[-1] / n * .4; t = q(min(u+e, d[-1])) - q(max(u-e, 0)); place(vs, q(u) + rng.normal(0, s*.02, 3), nrm, -t, s * (1 + J(.04)), spin + J(.05), tilt + J(.04))

def sheet(origin, du, dv, nrm, U, V, H, m, keep=None, col=None, wet=None, flip=False):
    """height sheet on any plane"""
    o, a, b, n = (np.asarray(x, float) for x in (origin, du, dv, nrm))
    P = o + U[..., None]*a + V[..., None]*b + H[..., None]*n; h, w = U.shape; i = np.arange(h*w).reshape(h, w)
    F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); F = F[:, ::-1] if flip else F; P = P.reshape(-1, 3); c = None if col is None else col.reshape(-1, 3); wt = None if wet is None else wet.ravel()
    if keep is not None:
        k = keep.ravel(); F = F[k[F].all(1)]; used = np.zeros(len(P), bool); used[F] = True; re = np.cumsum(used)-1; P = P[used]; F = re[F]; c = c[used] if c is not None else None; wt = wt[used] if wt is not None else None
    ob = mesh("sheet", P, F, m, colors=c)
    if wt is not None: at = ob.data.color_attributes.new("wet", "FLOAT_COLOR", "POINT"); at.data.foreach_set("color", np.c_[wt, wt, wt, np.ones_like(wt)].astype(np.float32).ravel())
    return ob
def crumbmat():
    m = mat("#ffffff", rough=.8, sss=.7, scale=.025, attr="col", spec=.3); n, l = m.node_tree.nodes, m.node_tree.links
    at = n.new("ShaderNodeVertexColor"); at.layer_name = "wet"; l.new(at.outputs["Color"], n["Principled BSDF"].inputs["Roughness"]); return m
N0 = 1024
_c = {}
def nz(k, s, X, Z, per=1.0, aniso=(1, 1)):
    key = (k, s, aniso)
    if key not in _c: _c[key] = noise(N0, k, s, aniso=aniso).astype(np.float32)
    return ndi.map_coordinates(_c[key], [(Z/per % 1)*N0, (X/per % 1)*N0], order=1, mode="wrap")
def pores_tile(seed):
    key = ("p", seed)
    if key not in _c:
        q = np.zeros((N0, N0), np.float32); f = lambda k, s: noise(N0, k, seed*10+s)
        for cnt, dep, s in ((320, 1., 1), (1800, .66, 2), (8000, .40, 3)):
            d, _ = worley(N0, cnt, seed*7+s); rad = N0/math.sqrt(cnt)*(.36+.13*f(16, 20+s)); q = np.maximum(q, dep*np.sqrt(np.clip(1-(d/np.maximum(rad, 1))**2, 0, 1))*(f(9, 30+s) > -.35))
        _c[key] = ndi.gaussian_filter(q, .7)
    return _c[key]
def crumb(X, Z, lay, seed=1, coat=None, sponge=SPONGE, dark="#b36f26", pale="#fbe2a4", cream=IVORY, jam=JAM, coatc=DUCK):
    """height, colour and wetness of a cut face. lay: (centre, cream thickness, jam thickness); coat: distance to the frosted outside"""
    f = lambda k, s: nz(k, seed*10+s, X, Z); warp = .006*f(5, 1) + .0025*f(22, 2); cr = np.zeros_like(X, bool); ja = cr.copy(); edge = np.full_like(X, 9.)
    for q, (c, th, tj) in enumerate(lay):
        dz = Z - c - warp; cr |= np.abs(dz) < th/2*(1+.26*f(9, 3)); ja |= (dz > th/2*.8) & (dz < th/2 + tj*(1+.45*f(12, 7)))
        edge = np.minimum(edge, np.minimum(np.abs(dz+th/2), np.abs(dz-th/2-tj)))
    co = np.zeros_like(cr) if coat is None else coat < .036 + .004*f(12, 11)
    p = ndi.map_coordinates(pores_tile(seed), [(Z % 1)*N0, (X % 1)*N0], order=1, mode="wrap"); fl = .5*f(60, 40)+.35*f(130, 41)+.3*f(260, 42)
    soft = cr | co; hs = -.026*p + .0046*fl + .005*f(7, 43); H = np.where(ja, .008+.004*f(26, 46), np.where(soft, .005+.0025*f(10, 45), hs))
    b, d, w = (np.array(lin(x)) for x in (sponge, dark, pale)); k = np.clip(p*.62+.10*f(6, 50)+.05, 0, 1)[..., None]; col = b*(1-k)+d*k; q = np.clip(.28*fl, 0, .5)[..., None]; col = col*(1-q)+w*q
    t = np.clip(1-edge/.016, 0, 1)[..., None]*.42; col = col*(1-t)+np.array(lin("#c07a34"))*t
    bl = ndi.gaussian_filter(ja.astype(float), 3)[..., None]*.7; col = col*(1-bl)+np.array(lin("#a81f33"))*bl
    for mk, c in ((cr, cream), (ja, jam), (co, coatc)): col = np.where(mk[..., None], np.array(lin(c)), col)
    return H, col, np.where(ja, .10, np.where(soft, .42, .86))

def lathe(pts, m, n=64, at=(0, 0, 0), k=60):
    p = spline(np.array(pts), k); a = np.linspace(0, 2*np.pi, n, endpoint=False); v = np.stack([p[:, :1]*np.cos(a), p[:, :1]*np.sin(a), np.broadcast_to(p[:, 1:], (k, n))], -1).reshape(-1, 3)
    i = np.arange(k*n).reshape(k, n); j = np.roll(i, -1, 1); o = mesh("lathe", v, np.stack([i[:-1], j[:-1], j[1:], i[1:]], -1).reshape(-1, 4), m); o.location = at; return o
def box(c, s, m, bev=.01, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c, rotation=rot); o = bpy.context.object; o.scale = s; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    b = o.modifiers.new("b", "BEVEL"); b.width = bev; b.segments = 4; bpy.ops.object.shade_smooth(); o.data.materials.append(m); return o
def text(s, font, size, m, loc, rot, fat=.012, ext=.004):
    cu = bpy.data.curves.new("t", "FONT"); cu.body = s; cu.font = bpy.data.fonts.load(font); cu.size = size; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.bevel_depth = fat; cu.bevel_resolution = 5; cu.extrude = ext; cu.resolution_u = 10
    o = bpy.data.objects.new("t", cu); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; cu.materials.append(m); return o
def area(loc, target, size, e, c):
    d = bpy.data.lights.new("a", "AREA"); d.shape = "RECTANGLE"; d.size, d.size_y = size; d.energy = e; d.color = c; o = bpy.data.objects.new("a", d); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (Vector(loc)-Vector(target)).to_track_quat("Z", "Y").to_euler(); o.visible_camera = False; return o
def cycles(spp, look=True, exposure=.55):
    S = bpy.context.scene; S.render.engine = "CYCLES"; c = S.cycles; c.device = "CPU"; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .04; c.use_denoising = True; c.max_bounces = 6; c.sample_clamp_indirect = 5
    S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"; S.view_settings.exposure = exposure
def depth_pass(path, w, h):
    """view depth in world units, float32 .npy, first row at the top"""
    S = bpy.context.scene; m = bpy.data.materials.new("d"); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear(); cd = n.new("ShaderNodeCameraData"); e = n.new("ShaderNodeEmission"); o = n.new("ShaderNodeOutputMaterial")
    l.new(cd.outputs["View Z Depth"], e.inputs[0]); l.new(e.outputs[0], o.inputs[0]); prev = S.view_layers[0].material_override; S.view_layers[0].material_override = m
    sv = (S.world, prev, S.cycles.samples, S.cycles.use_denoising, S.cycles.max_bounces, S.cycles.filter_width, S.view_settings.view_transform, S.view_settings.look, S.view_settings.exposure, S.render.film_transparent, S.render.resolution_x, S.render.resolution_y, S.cycles.time_limit)
    cam = S.camera.data; dof = cam.dof.use_dof; cam.dof.use_dof = False; S.cycles.samples = 1; S.cycles.use_denoising = False; S.cycles.max_bounces = 0; S.cycles.filter_width = .01
    S.view_settings.view_transform = "Raw"; S.view_settings.look = "None"; S.view_settings.exposure = 0; S.render.film_transparent = True; S.world = None
    S.render.resolution_x, S.render.resolution_y = w, h; S.render.image_settings.file_format = "OPEN_EXR"; S.render.image_settings.color_depth = "32"; S.render.image_settings.color_mode = "RGBA"; S.render.filepath = path + ".exr"; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(path + ".exr"); a = np.empty(w*h*4, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, 4)[::-1]; np.save(path + ".npy", np.where(a[..., 3] > .5, a[..., 0], 0)); cam.dof.use_dof = dof; bpy.data.images.remove(im)
    S.world, S.view_layers[0].material_override, S.cycles.samples, S.cycles.use_denoising, S.cycles.max_bounces, S.cycles.filter_width, S.view_settings.view_transform, look, S.view_settings.exposure, S.render.film_transparent, S.render.resolution_x, S.render.resolution_y, S.cycles.time_limit = sv
    S.view_settings.look = look; S.render.image_settings.file_format = "PNG"; S.render.image_settings.color_depth = "8"

# ---------- turns on the shared renderer: build off the lock, hold it under a minute per turn, let others in between
import fcntl, time as _t
LOCK = "/tmp/claude-0/s/586347289971/scratchpad/render.lock"
def turns(jobs):
    """jobs: (label, expected seconds, function). As many as fit in 55 seconds are done per turn."""
    jobs = list(jobs)
    while jobs:
        with open(LOCK, "a") as f, open(LOCK + ".dollhouse", "a") as mine:      # only one of our jobs queues at a time
            a = _t.time(); fcntl.flock(mine, fcntl.LOCK_EX); fcntl.flock(f, fcntl.LOCK_EX); b = _t.time(); done = []
            while jobs and (not done or _t.time()-b+jobs[0][1] < 55): n, _, j = jobs.pop(0); j(); done.append(n)
            print(f"waited {b-a:.0f} s, held {_t.time()-b:.0f} s: {' '.join(done)}", flush=True)
        _t.sleep(1)
