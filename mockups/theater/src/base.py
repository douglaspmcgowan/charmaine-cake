"""The Endless Table: every picture on the page, path traced with one parallel camera so that
anything can slide sideways over the table and still sit on it.
python table.py <job> [ppu scale] [samples]"""
from pastry import *
T0 = 16.0                                   # camera height in degrees
L = 8.0                                     # one length of table
OCC = {  # cloth, piping, accent, dark accent, sponge, jam, wall
    "birthday": ("#ea8198", "#fdeed8", "#d5506f", "#b0122f", "#efbb62", "#9c0f25", "#8c2340"),
    "christening": ("#a9c8dd", "#fbf6ec", "#7fa9c6", "#f3e2b4", "#f4cf86", "#43245c", "#2f5f80"),
    "wedding": ("#f7ecdc", "#fff8ec", "#eac7b6", "#e2c08a", "#7d1519", "#a51a33", "#5f7153"),
    "shower": ("#f6cf72", "#fff4df", "#a9c283", "#8fae62", "#5b2b15", "#e3a51c", "#c4674c"),
}


class Line:
    """a straight edge that behaves like a cake outline, so all the piping works along it"""
    def __init__(s, y=0.): s.L, s.y = L, y
    def at(s, d):
        d = np.asarray(d, float); o, z = np.ones_like(d), np.zeros_like(d)
        return np.stack([d, z + s.y], -1), np.stack([o, z], -1), np.stack([z, -o], -1)
    wall, frame = Outline.wall, Outline.frame


def begin():
    reset(); s = bpy.context.scene; s.cycles.max_bounces = 5; s.cycles.adaptive_threshold = .04
    s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"; s.view_settings.exposure = .52
    for n in s.world.node_tree.nodes:
        if n.type == "BACKGROUND": n.inputs[1].default_value = .30
        if n.type == "VECT_MATH": n.inputs[1].default_value = Vector((-.62, -.55, .56)).normalized()
        if n.type == "VALTORGB":
            for e, c in zip(n.color_ramp.elements, ((.80, .60, .56, 1), (1.1, .95, .86, 1), (6, 5.6, 5.0, 1))): e.color = c
    o = bpy.data.objects["sun"]; o.data.energy = 3.3; o.data.angle = math.radians(20); o.data.color = (1, .94, .85); o.rotation_euler = Vector((-.80, -.62, .72)).to_track_quat("Z", "Y").to_euler()
    d = bpy.data.lights.new("rim", "SUN"); d.energy = 1.3; d.angle = math.radians(16); d.color = (1, .86, .78); r = bpy.data.objects.new("rim", d); s.collection.objects.link(r); r.rotation_euler = Vector((.75, .75, .62)).to_track_quat("Z", "Y").to_euler()
    materials()


def tone(occ):
    c, p, a, d, sp, jam, w = OCC[occ]
    M.update(cloth=ic(c, bump=.05, bscale=3, rough=.40, sss=.7, scale=.10), wall=ic(w, bump=.05, bscale=5, rough=.55), pipe=ic(p), acc=ic(a), deep=ic(d, rough=.3))


def shot(name, x0, x1, y0, y1, ppu, spp, elev=T0, dof=0, focus=0):
    """x is along the table, y is up the screen, both in table units"""
    s = bpy.context.scene; e = math.radians(elev); c = bpy.data.cameras.new("cam"); c.type = "ORTHO"; c.ortho_scale = max(x1 - x0, y1 - y0); c.clip_end = 300
    o = bpy.data.objects.new("cam", c); s.collection.objects.link(o); s.camera = o; v = Vector((0, -math.cos(e), math.sin(e))); up = Vector((0, math.sin(e), math.cos(e)))
    o.location = v * 60 + up * (y0 + y1) / 2 + Vector(((x0 + x1) / 2, 0, 0)); o.rotation_euler = (math.radians(90 - elev), 0, 0)
    s.render.resolution_x, s.render.resolution_y = round((x1 - x0) * ppu), round((y1 - y0) * ppu); s.render.resolution_percentage = 100
    s.cycles.samples = spp; s.render.image_settings.color_mode = "RGBA"; s.render.filepath = f"{OUT}/{name}.png"; locked()


def catcher(vertical=False, y=0.):
    o = wall(60)
    if vertical: o.rotation_euler = (math.pi / 2, 0, 0); o.location.y = y
    return o


def tile():
    """copies to the left and right, so shadows and light carry across the joins"""
    for o in [x for x in bpy.context.scene.objects if x.type == "MESH" and not x.hide_render]:
        for k in (-L, L): c = o.copy(); c.location.x += k; bpy.context.scene.collection.objects.link(c)


# ---------- the table ----------
def drop(x): return .60 + .80 * np.abs(np.sin(np.pi * x / 2)) ** .75


def cloth(m):
    """fondant rolled over the slab, falling in scallops with folds gathered at each point"""
    n = 1000; x = np.linspace(0, L, n + 1); rows = []; D = drop(x); nz = np.tile(noise(256, 3, 2, m=500), (1, 1)); wob = lambda v: nz[int(v * 40) % 256][(np.arange(n + 1) // 2) % 500]
    r = .13
    for y in np.linspace(5.2, r, 90): rows.append(np.c_[x, np.full(n + 1, y), .012 * wob(y)])
    for a in np.linspace(0, np.pi / 2, 14)[1:]: rows.append(np.c_[x, r - r * np.sin(a) + 0 * x, r * np.cos(a) - r + 0 * x])
    env = np.abs(np.sin(np.pi * x / 2))
    for q in np.linspace(0, 1, 150)[1:]:
        z = -r - (D - r) * q; ridge = (.5 + .5 * np.sin(2 * np.pi * (3.4 * q ** .85 + .06 * np.sin(np.pi * x)) - 1.2)) ** 1.3
        rows.append(np.c_[x, -(.03 + .10 * q + .115 * ridge * np.clip(q * 6, 0, 1) * (.35 + .65 * env)), z + .0 * x])
    V = np.stack(rows); o = sheet(V, m, .055, "cloth"); o.modifiers.remove(o.modifiers["b"]); return o


def crumb(z1, z0, sponge, jam, cream, ys, centres, seed=3, w=L, cell=.0085):
    """a cut face, repeating along x: open bubbles, torn walls, baked skins, wet jam"""
    W, H = round(w / cell), round((z1 - z0) / cell); X, Z = np.meshgrid((np.arange(W + 1)) * cell, z0 + (np.arange(H) + .5) * cell)
    f = lambda k, s: np.pad(noise(H, k * H / 512, seed * 10 + s, m=W), ((0, 0), (0, 1)), mode="wrap")
    warp = .020 * f(4, 1) + .008 * f(24, 2); cr, jm = np.zeros_like(X, bool), np.zeros_like(X, bool)
    for q, c in enumerate(centres):
        d = Z - c - warp; cr |= np.abs(d) < .070 * (1 + .22 * f(9, 3 + q)); jm |= (d > .052) & (d < .115 + .030 * f(14, 7 + q))
    por = np.zeros_like(X)
    for dens, dep, s in ((26, 1., 1), (150, .62, 2), (700, .36, 3)):
        cnt = int(dens * w * (z1 - z0)); d_ = np.pad(worley(H, cnt, seed * 7 + s, m=W)[0], ((0, 0), (0, 1)), mode="wrap") * cell; rad = 1 / math.sqrt(dens) * (.40 + .14 * f(16, 20 + s))
        por = np.maximum(por, dep * np.sqrt(np.clip(1 - (d_ / np.maximum(rad, .001)) ** 2, 0, 1)) * (f(9, 30 + s) > -.35))
    por = ndi.gaussian_filter(por, .7); fl = .5 * f(60, 40) + .35 * f(130, 41) + .3 * f(240, 42)
    hs = -.055 * por + .009 * fl + .014 * f(6, 43); hc = .012 + .008 * f(12, 45); hj = .028 + .014 * f(20, 46)
    Hh = np.where(jm, hj, np.where(cr, hc, hs)); Hh = np.where(ndi.binary_dilation(cr | jm, iterations=2), ndi.gaussian_filter(Hh, 1.6), Hh)
    b = np.array(lin(sponge)); dk, pl = b * np.array([.52, .38, .28]), np.clip(b * np.array([1.12, 1.25, 1.7]) + .02, 0, 1)
    k = np.clip(por * .62 + .1 * f(6, 50) + .05, 0, 1)[..., None]; C = b * (1 - k) + dk * k; q = np.clip(.26 * fl, 0, .5)[..., None]; C = C * (1 - q) + pl * q
    e = np.min([np.minimum(np.abs(Z - c - warp + .085), np.abs(Z - c - warp - .13)) for c in centres], 0); t = np.clip(1 - e / .035, 0, 1)[..., None] * .45; C = C * (1 - t) + dk * 1.15 * t
    bl = ndi.gaussian_filter(jm.astype(float), 7)[..., None] * .6; C = C * (1 - bl) + np.array(lin(jam)) * bl; C = np.where(cr[..., None], np.array(lin(cream)), C); C = np.where(jm[..., None], np.array(lin(jam)), C)
    v = np.stack([X, ys - Hh, Z], -1); m = mat("#ffffff", rough=.8, sss=.6, scale=.04, attr="col", spec=.3); n, l = m.node_tree.nodes, m.node_tree.links
    at_ = n.new("ShaderNodeVertexColor"); at_.layer_name = "wet"; l.new(at_.outputs["Color"], n["Principled BSDF"].inputs["Roughness"])
    i = np.arange(X.size).reshape(X.shape); o = mesh("crumb", v.reshape(-1, 3), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), m, colors=C.reshape(-1, 3))
    wet = np.where(jm, .10, np.where(cr, .42, .86)).ravel(); a = o.data.color_attributes.new("wet", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", np.c_[wet, wet, wet, np.ones_like(wet)].astype(np.float32).ravel()); return o


def table(occ, k, spp):
    begin(); tone(occ); c = OCC[occ]; ln = Line(); cloth(M["cloth"]); crumb(-.35, -3.4, c[4], c[5], "#fdf0da", .10, (-1.80, -2.62))
    border(ln, .0, M["pipe"], .40, .17, w=-.10); border(ln, .0, M["acc"], .24, .085, w=-.32, flip=True)
    rope_ring(Line(5.1), .02, M["pipe"], .07, .30)
    # icing follows the hem of every scallop
    rng = np.random.default_rng(5); sh = [hide(shell(M["pipe"], L=.27, R=.115, seed=i)) for i in range(4)]; bead = hide(ball(M["pearl"], .034, 16)); ros = [hide(rosette(M["pipe"], .27, seed=i)) for i in range(2)]; sm = hide(rosette(M["acc"], .15))
    t = np.linspace(0, 2, 400); arc = np.r_[0, np.cumsum(np.hypot(np.diff(t), np.diff(drop(t))))]; n = 15
    for j in range(4):
        for i in range(n):
            x = np.interp((i + .5) / n * arc[-1], arc, t); a = math.atan2(-(drop(x + .02) - drop(x - .02)), .04); place(sh[rng.integers(4)], ln.frame(j * 2 + x, -drop(x) + .02, .16, spin=a + (math.pi if x < 1 else 0) + rng.normal(0, .05), scale=1 + rng.normal(0, .04)))
        d = np.linspace(.06, 1.94, 90); sweep(ln.wall(j * 2 + d, -.26 - .46 * (1 - np.abs(d - 1) ** 2.2), .19 + .05 * np.sin(np.pi * d / 2)), .034, 5, .4, m=M["acc"], name="string")
        for d in np.linspace(.12, 1.88, 25): place(bead, ln.frame(j * 2 + d, -.22 - .27 * (1 - abs(d - 1) ** 2.2), .19))
        place(ros[j % 2], ln.frame(j * 2, -.34, .10, spin=j)); place(sm, ln.frame(j * 2, -.62, .12, spin=j)); place(hide(ball(M["deep"], .075, 24)), ln.frame(j * 2, -.36, .27)); place(bead, ln.frame(j * 2, -.80, .16, scale=1.6)); place(bead, ln.frame(j * 2, -.91, .16, scale=1.2))
    tile()
    for i in range(2): shot(f"table_{occ}_{i}", i * L / 2, (i + 1) * L / 2, -3.25, 1.62, 130 * k, spp)


def backdrop(occ, k, spp):
    """a wall of piped ruffles and gathered fondant, seen out of focus"""
    begin(); tone(occ); ln = Line(0); mesh("back", [(-9, .1, -1), (17, .1, -1), (17, .1, 7), (-9, .1, 7)], [(0, 1, 2, 3)], M["wall"]); x = np.linspace(0, L, 900)
    r3 = [hide(rosette(M["wall"], .47)) for _ in range(3)]
    for i in range(9): ring(ln, [r3[i % 3]], 10, .1 + i * .70, -.04, phase=.5 * (i % 2), dspin=1.3)
    garland(ln, 2, 4.95, 1.1, M["acc"], .16, w=.3); tile(); shot(f"wall_{occ}", 0, L, .2, 5.0, 60 * k, spp, elev=0)


if __name__ == "__main__":
    import extras
    j = sys.argv[1].split(":"); k = float(sys.argv[2]) if len(sys.argv) > 2 else 1; spp = int(sys.argv[3]) if len(sys.argv) > 3 else 20
    fn = globals().get(j[0]) or getattr(extras, j[0])
    for a in (j[1].split(",") if len(j) > 1 else [None]): fn(*([a] if a else []), k, spp)
