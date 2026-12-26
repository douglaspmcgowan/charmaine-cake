"""The Cake Theater: curtain, arch, stage, backcloths, biscuit scenery and icing controls.
python theater.py <job>[:arg,arg] [scale] [samples]
Wall pieces are modelled flat (x across, y up, z at the viewer) and seen from straight above, or stood
on the stage and seen from 16 degrees up. One sun, upper left, for everything."""
import bakery
from bakery import *

IVORY, PIST, DEEP, GOLD, CHOC = "#fbf0dc", "#84a452", "#5f7f3a", "#dba24a", "#3a190d"
SW = os.environ.get("CK_FONT", "Swash.ttf")


def gold(c="#e0a548", rough=.30, bump=.12, bscale=22):
    """biscuit painted with edible gold: metal, but crumbly"""
    m = mat(c, rough=rough, sss=0, bump=bump, bscale=bscale); m.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = .82; return m


def house(exposure=.52):
    begin(); tone("wedding"); bpy.context.scene.view_settings.exposure = exposure
    M.update(iv=ic(IVORY), pis=ic(PIST, bump=.05, bscale=4, rough=.42), pisl=ic("#a3c070"), deepg=ic(DEEP), gold=gold(), gbis=gold("#d99a3e", .42, .5, 26), choc=mat(CHOC, rough=.12, sss=.05, scale=.03, coat=.5, bump=.02, bscale=3), apr=ic("#ee8a4a"))


def flatlight(exposure=.80, warm=(1, .94, .85), power=3.3, amb=.30):
    """same sun, for work seen from straight above"""
    house(exposure); s = bpy.context.scene; o = bpy.data.objects["sun"]; o.rotation_euler = Vector((-.62, .70, .78)).to_track_quat("Z", "Y").to_euler(); o.data.color = warm; o.data.energy = power; bpy.data.objects["rim"].data.energy = .5
    for n in s.world.node_tree.nodes:
        if n.type == "VECT_MATH": n.inputs[1].default_value = Vector((-.5, .6, .62)).normalized()
        if n.type == "BACKGROUND": n.inputs[1].default_value = amb


def grid(x0, x1, y0, y1, cell):
    W, H = round((x1 - x0) / cell), round((y1 - y0) / cell); return np.meshgrid(x0 + (np.arange(W) + .5) * cell, y1 - (np.arange(H) + .5) * cell)


def nz(shape, k, seed, aniso=(1, 1)): n = max(shape); return noise(n, k, seed, aniso=aniso)[:shape[0], :shape[1]]


def mix(a, b, k): a, b = np.array(lin(a)), np.array(lin(b)); k = np.clip(k, 0, 1)[..., None]; return a * (1 - k) + b * k


def vmat(rough=.45, **k): return mat("#ffffff", rough=rough, sss=.45, scale=.08, attr="col", spec=.4, **k)


# ---------- the curtain ----------
HW, HT = 5.75, 6.0                 # half width, height of the cloth
FOLDS = 11


def cloth_at(u, v, t):
    """u 0 at the wing, 1 at the centre; v 0 at the top, 1 at the hem; t 0 shut, 1 open"""
    lag = lambda d: np.clip((t - d) / (1 - d), 0, 1); s = lambda q: q * q * (3 - 2 * q); tie = .60
    top, mid, bot = 1 - .50 * s(lag(0)), 1 - .885 * s(np.clip(t * 1.06, 0, 1)), 1 - .80 * s(lag(.10))
    w = np.where(v < tie, 1 - s(np.clip(v / tie, 0, 1)) ** .8, 0); w2 = np.where(v >= tie, s(np.clip((v - tie) / (1 - tie), 0, 1)) ** .8, 0)
    c = mid + (top - mid) * w + (bot - mid) * w2
    ph = 2 * np.pi * (FOLDS * u + .34 * np.sin(5.1 * u + 1.6 * v) + .16 * np.sin(17 * u) + .06 * np.sin(9 * v + 13 * u)) + math.pi * .1
    amp = np.minimum(.21 + .26 * (1 - c), .36) * (.55 + .45 * np.clip(v * 5, 0, 1)); cinch = np.exp(-((v - tie) / .10) ** 2) * s(t); amp = amp * (1 - .45 * cinch)
    f = .5 + .5 * np.sin(ph); f = f ** .8 * (.80 + .20 * np.sin(23 * u + 1))
    x = -HW + (HW + .02) * c * u + .22 * c * HW / FOLDS * np.sin(2 * ph) * .55
    z = HT * (1 - v) + .55 * s(lag(.05)) * u ** 1.5 * v * (1 - .55 * cinch) + .03
    y = -amp * f - .16 * cinch
    return np.stack([x, y, z], -1)


def curtain_half(t, side):
    n, m = 640, 170; u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m), indexing="ij"); V = cloth_at(u, v, t); q = noise(640, 10, 4)[:n, :m]; V[..., 1] += .010 * q
    g = lambda P: np.concatenate([P[..., :1] * (-1 if side > 0 else 1), P[..., 1:]], -1); flip = (lambda P: P) if side < 0 else (lambda P: P[::-1])
    o = sheet(flip(g(V)), M["pis"], .06, "curtain"); o.modifiers.remove(o.modifiers["b"])
    # piped edges: a fat shell border and a finer one down the leading edge, a fringe of shells along the hem, gold pearls between
    def pipe(P, unit, step, off, roll=0., sc=1., follow=True):
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = pipe.n.setdefault(id(unit) + round(sc * 100), max(1, round(LEN(P) / step)))
        for i in range(n):
            q = (i + .5) / n * d[-1]; at_ = lambda w: np.array([np.interp(w, d, P[:, k_]) for k_ in range(3)]); a, b = at_(q - .03), at_(q + .03); th = math.atan2(b[2] - a[2], b[0] - a[0]) if follow else 0.; c = at_(q) + off; mx = -1 if side > 0 else 1
            place(unit[i % len(unit)], Matrix.Diagonal((mx, 1, 1, 1)) @ Matrix.Translation(c) @ Matrix.Rotation(math.pi / 2, 4, "X") @ Matrix.Rotation(th + roll, 4, "Z") @ Matrix.Scale(sc * (1 + .04 * math.sin(i * 7.3)), 4))
    pipe.n = {}; LEN = lambda P: np.linalg.norm(np.diff(P, axis=0), axis=1).sum()
    big = [hide(shell(M["iv"], L=.34, R=.145, seed=i)) for i in range(4)]; sm = [hide(shell(M["pisl"], L=.21, R=.085, seed=i)) for i in range(3)]; fr = [hide(shell(M["iv"], L=.40, R=.115, seed=9 + i)) for i in range(3)]; b = [hide(ball(M["gold"], .036, 14))]
    vv = np.linspace(.0, .965, 400); lead = lambda u_: cloth_at(np.full(400, u_), vv, t)
    pipe(lead(.985), big, .27, (.02, -.10, 0)); pipe(lead(.985) - [.20, 0, 0], sm, .165, (0, -.12, 0), math.pi); pipe(lead(.985) - [.32, 0, 0], b, .10, (0, -.16, 0))
    uu = np.linspace(0, .97, 1400); hem = lambda v_: cloth_at(uu, np.full(1400, v_), t); k_ = max(.35, np.ptp(hem(.95)[:, 0]) / HW)
    pipe(hem(.952), fr, .205 / 1, (0, -.06, 0), math.pi / 2, follow=False); pipe(hem(.905), sm, .165, (0, -.09, 0)); pipe(hem(.875), b, .10, (0, -.08, 0))


NF = 20
def curtain(k, spp, frames=None):
    for i in (frames if frames is not None else range(NF)):
        house(.50); t = i / (NF - 1); curtain_half(t, -1); curtain_half(t, 1); catcher()
        o = mesh("dark", [(-9, .5, -1), (9, .5, -1), (9, .5, 8), (-9, .5, 8)], [(0, 1, 2, 3)], M["deep"]); o.is_holdout = True; o.visible_shadow = False
        shot(f"curtain_{i:02d}", -5.3, 5.3, -.20, 5.55, 100 * k, spp)
def curtain_test(k, spp): curtain(k, spp, (0, 7, 19))
def curtain_some(a, k, spp): curtain(k, spp, [int(x) for x in a.split("-")])


# ---------- the arch ----------
def drape(x0, x1, z, dr, m, w=.0, deep=.30, seed=0, tail=.0):
    """fondant swag: folds hang from two points and gather there"""
    u, q = np.meshgrid(np.linspace(0, 1, 170), np.linspace(0, 1, 110), indexing="ij"); a = 1 - np.abs(2 * u - 1) ** 2.0; rise = .10
    zz = z - q ** .9 * (rise + dr * a ** .85) - .05 * a; f = .5 + .5 * np.sin(2 * np.pi * (4.2 * q ** .9 + .12 * np.sin(np.pi * u + seed)) - 1.0); y = -w - deep * (.10 + .45 * np.sin(np.pi * u) ** .6 * (.35 + .65 * f) * np.clip(q * 5, .25, 1)) - .10 * q
    V = np.stack([x0 + (x1 - x0) * u, y, zz], -1); o = sheet(V, m, .04, "drape"); return V[:, -1]


def hang(P, unit, step, off=(0, -.03, 0), roll=0, jitter=.03, seed=0):
    """pipe units along a line on the wall, tails to the left"""
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(1, round(s[-1] / step)); rng = np.random.default_rng(seed)
    for i in range(n):
        q = (i + .5) / n * s[-1]; e = [np.interp([q - .02, q + .02], s, P[:, k]) for k in range(3)]; a = math.atan2(e[2][1] - e[2][0], e[0][1] - e[0][0]); c = [np.interp(q, s, P[:, k]) for k in range(3)]
        place(unit[i % len(unit)], Matrix.Translation(Vector(c) + Vector(off)) @ Matrix.Rotation(math.pi / 2, 4, "X") @ Matrix.Rotation(a + roll + rng.normal(0, jitter), 4, "Z"))


def valance(k, spp):
    """cornice, gilded biscuit fingers, pistachio swags; repeats every 4 units"""
    house(); ln = Line(-.06); n = 500; x = np.linspace(0, L, n + 1)
    sheet(np.stack([np.c_[x, np.full(n + 1, -.30) + .006 * np.sin(2 * np.pi * x / 4 + z * 3), np.full(n + 1, z)] for z in np.linspace(1.5, -.80, 50)]), ic(IVORY, bump=.03), .06, "cloth")
    sheet(np.stack([np.c_[x, np.full(n + 1, -.10), np.full(n + 1, z)] for z in np.linspace(-.80, -1.32, 8)]), M["pis"], .06, "cloth")
    sh = [hide(shell(M["iv"], L=.27, R=.115, seed=i)) for i in range(4)]; top = np.c_[x, np.full(n + 1, -.36), np.full(n + 1, -.80)]; hang(top, sh, .2, seed=2)
    rope_ring(Line(-.36), -.62, M["gold"], .026, .16)
    # sponge fingers dipped in gold, one after another like dentils
    a = np.linspace(0, 2 * np.pi, 40, endpoint=False); f = hide(sheet(np.stack([np.stack([.085 * r * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .6, .05 * r * np.sin(a), 0 * a + z], -1) for r, z in ((.02, 0), (.6, .01), (.9, .04), (1, .10), (1, .20), (1, .28), (.9, .34), (.6, .37), (.02, .38))]), M["gbis"], .002, "finger"))
    for i in range(32): place(f, Matrix.Translation(((i + .5) / 4, -.20, -1.27 + .004 * math.sin(i * 5))))
    ros = [hide(rosette(M["iv"], .24, seed=i)) for i in range(2)]; ch = hide(cherry(M["cherry"], M["stem"], .085, stem=False)); bead = hide(ball(M["gold"], .032, 14)); fr = [hide(shell(M["iv"], L=.17, R=.07, seed=i)) for i in range(4)]
    for j in range(-1, 5):
        for w, z, d, m_ in ((.02, -1.28, .62, M["iv"]), (.16, -1.24, .40, M["pis"])):
            e = drape(j * 2 - .02, j * 2 + 2.02, z, d, m_, w, seed=j % 2); hang(e, fr if w < .1 else [bead], .125 if w < .1 else .085, (0, -.04, 0), seed=j % 2)
    for j in range(5):
        for z, s in ((-1.27, 1), (-1.58, .72), (-1.81, .5)): place(ros[j % 2], ln.frame(j * 2, z, .34, spin=j % 2, scale=s))
        place(ch, ln.frame(j * 2, -1.30, .46)); place(bead, ln.frame(j * 2, -2.02, .32, scale=1.6))
    shot("valance", 0, 4, -2.30, 1.25, 150 * k, spp, elev=0)


def column(k, spp):
    """barley twist of ivory icing with pistachio in the groove, on a little sponge plinth"""
    house(); N, S = 560, 200; z = np.linspace(0, 1, N); a = np.linspace(0, 2 * np.pi, S, endpoint=False); Zt, A = np.meshgrid(z, a, indexing="ij"); H0, H1 = 1.05, 5.05; tw = 2 * np.pi * 2.6 * Zt
    lob = np.abs(np.cos((A - tw) * 1.5)); R = .40 * (.70 + .34 * lob ** .55) * (1 - .10 * Zt) * (1 + .010 * noise(N, 12, 2)[:, :S]); V = np.stack([R * np.cos(A), R * np.sin(A), H0 + (H1 - H0) * Zt], -1); sheet(np.concatenate([V, V[:, :1]], 1), M["iv"], .01, "twist")
    bead = hide(ball(M["gold"], .036, 14))
    for g in range(3):      # pistachio piping lying in each groove, gold pearls on it
        q = np.linspace(0, 1, 420); th = 2 * np.pi * 2.6 * q + (g + .5) * 2 * np.pi / 3; r = .335 * (1 - .10 * q); sweep(np.c_[r * np.cos(th), r * np.sin(th), H0 + (H1 - H0) * q], .062, 6, .4, twist=60, m=M["pis"], name="groove")
        for q in np.linspace(.01, .99, 54): th = 2 * np.pi * 2.6 * q + (g + .5) * 2 * np.pi / 3; r = .405 * (1 - .10 * q); place(bead, Matrix.Translation((r * math.cos(th), r * math.sin(th), H0 + (H1 - H0) * q)))
    c = circle(.56); d = circle(.70); body(d, 0, .55, M["pis"], .07); body(c, .55, .42, M["iv"], .07); border(d, 0, M["iv"], .28, .12, w=.05); border(d, .55, M["iv"], .24, .10, w=-.05); border(c, .97, M["gold"], .20, .085, w=-.06); swag_ruffles(d, 8, .46, .15, M["iv"], .12, w=.03, lam=.09); ring(d, hide(ball(M["cherry"], .055)), 8, .44, .06); dots(c, .72, M["gold"], .03, 1.1, w=.02)
    e = circle(.46); body(e, H1 - .05, .30, M["gbis"], .08); border(e, H1 - .08, M["iv"], .22, .095, w=.03); f = circle(.62); body(f, H1 + .25, .22, M["gbis"], .07); border(f, H1 + .24, M["iv"], .22, .09, w=.02); sc = scroll(M["gold"], .52)
    for s in (-1, 1): place(scroll(M["gold"], .55, s), Matrix.Translation((s * .30, -.52, H1 + .10)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    ro = [rose([ic("#a8325c"), ic("#c4557c"), ic("#dc86a2"), ic("#f0c6cf")], .30, 1), rose([M["iv"]] * 4, .28, 2)]; lv = leaf(M["deepg"], .30)
    for i, (x, zz, s) in enumerate(((-.34, 1.12, 1), (.02, 1.20, .95), (.33, 1.08, .85), (-.12, H1 + .16, .8))): place(ro[i % 2], Matrix.Translation((x, -.50, zz)) @ Matrix.Rotation(1.0, 4, "X") @ Matrix.Scale(s, 4)); [place(lv, Matrix.Translation((x + .14 * b, -.50, zz - .06)) @ Matrix.Rotation(1.2, 4, "X") @ Matrix.Rotation(-.6 if b > 0 else -2.4, 4, "Z") @ Matrix.Scale(.8, 4)) for b in (-1, 1)]
    shot("column", -.95, .95, -.25, 5.55, 130 * k, spp, elev=6)


def floorstage(k, spp):
    """slabs of dark and white chocolate"""
    house(.44); w = 8 / 9; d = 5.2 / 4; g = np.linspace(-1, 1, 90); X, Y = np.meshgrid(g, g); e = np.maximum(np.abs(X), np.abs(Y)); H = .055 * np.clip((1 - e) / .035, 0, 1) ** .5 + .004 * np.sin(3 * X + 1) * np.cos(2 * Y)
    wh = mat("#f3dfbd", rough=.16, sss=.35, scale=.06, coat=.4, bump=.03, bscale=3); dk = mat("#4a2314", rough=.14, sss=.06, scale=.03, coat=.4, bump=.03, bscale=3); P = [hide(field(H, 2 * .498 / 90, m)) for m in (wh, dk)]; rng = np.random.default_rng(2)
    for i in range(-1, 11):
        for j in range(4): place(P[(i + j) % 2], Matrix.Translation(((i + .5) * w, .02 + (j + .5) * d, -.09)) @ Matrix.Rotation(rng.normal(0, .006), 4, "X") @ Matrix.Rotation(rng.normal(0, .006), 4, "Y") @ Matrix.Diagonal((w, d, 1, 1)))
    mesh("under", [(-9, 0, -.10), (17, 0, -.10), (17, 5.3, -.10), (-9, 5.3, -.10)], [(0, 1, 2, 3)], mat("#2a120a", rough=.3, sss=0)); shot("floor", 0, 16 / 9 * 4, -.02, 1.43, 100 * k, spp)


def front(k, spp):
    """edge of the stage: chocolate runs over a cut sponge; madeleines shade the footlights"""
    house(); crumb2(-.05, -2.75, .10); x = (np.arange(1000)) * .008; cell = .008; Z = -np.arange(330) * cell + .16; per = lambda s, k_: np.interp(x, np.linspace(0, L, 1000), noise(1000, k_, s)[0])
    # drips: rounded fingers of different lengths
    rng = np.random.default_rng(8); dr = np.full(1000, .24) + .03 * noise(1000, 9, 3)[0]; XX, ZZ = np.meshgrid(x, -Z); blob = np.zeros(XX.shape, bool)
    for i in range(17):
        c = (i + .5) / 17 * L + rng.normal(0, .07); l = rng.choice([.42, .7, .95, 1.25, .55]) * rng.uniform(.85, 1.15); w = rng.uniform(.085, .13); dd = np.minimum(np.abs(x - c), L - np.abs(x - c)); dr = np.maximum(dr, .24 + .26 * np.exp(-(dd / (w * 1.7)) ** 2))
        D = np.minimum(np.abs(XX - c), L - np.abs(XX - c)); blob |= (D < w * .78) & (ZZ < l); blob |= np.hypot(D, (ZZ - l) * .8) < w
    mask = (-Z[:, None] < dr[None]) | blob; mask = ndi.gaussian_filter(np.hstack([mask] * 3).astype(float), 5)[:, 1000:2000] > .5; pad = np.hstack([mask[:, -200:], mask, mask[:, :200]]); h, c = puff(pad, cell, .13, .15, 1.6, 2.0); h = h * (1 + .12 * np.pad(noise(1000, 14, 9)[:330], ((0, 0), (200, 200)), mode='wrap'));
    h, c = h[:, 200:1200], ndi.binary_dilation(c, iterations=1)[:, 200:1200]; h = np.hstack([h, h[:, :1]]); c = np.hstack([c, c[:, :1]]); o = field(h, cell, M["choc"], 0, .16, cut=c); o.matrix_world = Matrix.Translation((0, -.02, 0)) @ Matrix.Rotation(math.pi / 2, 4, "X")
    sheet(np.stack([np.c_[np.linspace(0, L, 200), np.full(200, y), np.full(200, z)] for y, z in ((.55, .12), (.3, .155), (.1, .165), (-.06, .15), (-.13, .08), (-.14, .0))]), M["choc"], .03, "lip")
    ln = Line(.16); border(ln, .15, M["iv"], .36, .15, w=0)
    # footlights: a madeleine stands behind... in front of each sugar lamp, ribs outwards
    a = np.linspace(-1.25, 1.25, 90); r = np.linspace(0, 1, 40); A, R = np.meshgrid(a, r, indexing="ij"); rim = .92 + .08 * np.abs(np.cos(A * 7.0)); X_ = .34 * R * rim * np.sin(A); Z_ = .42 * R * rim * np.cos(A); Y_ = -.17 * np.sqrt(np.clip(1 - R ** 2 * .98, 0, 1)) - .035 * np.abs(np.cos(A * 7.0)) * np.sin(np.pi * R ** .8)
    col = mix("#e9a94e", "#a35c1d", R ** 5 * .9 + .10 * np.random.default_rng(1).random(R.shape)); f = np.arange(R.size).reshape(R.shape); mad = hide(mesh("mad", np.stack([X_, Y_, Z_], -1).reshape(-1, 3), np.stack([f[:-1, :-1], f[1:, :-1], f[1:, 1:], f[:-1, 1:]], -1).reshape(-1, 4), mat("#ffffff", rough=.6, sss=.4, scale=.05, attr="col", bump=.4, bscale=40), colors=col.reshape(-1, 3)))
    amber = mat("#ffb53d", rough=.05, sss=0, coat=1); p = amber.node_tree.nodes["Principled BSDF"]; p.inputs["Emission Color"].default_value = (1, .55, .16, 1); p.inputs["Emission Strength"].default_value = 1.5; la = hide(ball(amber, .17, 30)); ch = [hide(cherry(M["cherry"], M["stem"], .13, seed=i)) for i in range(3)]; ki = [hide(kiss(M["iv"], .19, .20, seed=i)) for i in range(3)]
    for i in range(4):
        x_ = 1 + i * 2; place(la, at(x_, .30, .34)); place(mad, at(x_, .10, .14)); place(ki[i % 3], at(x_ + 1, .02, .17, i)); place(ch[i % 3], at(x_ + 1, .02, .32, i * 2.0))
        for q in (-.62, .62): place(ki[(i + 1) % 3], at(x_ + q, .06, .17, i, 0) @ Matrix.Scale(.62, 4)); place(hide(ball(M["gold"], .05, 20)), at(x_ + q, .06, .32))
    tile(); shot("front", 0, 8, -2.30, .82, 130 * k, spp)


def crumb2(z1, z0, ys):
    """two sponges in one cut face: pistachio above, chocolate below"""
    a = crumb(z1, z0, "#a9bf62", "#a30f24", "#fff2dc", ys, (-1.02, -1.98), seed=4); me = a.data; n = len(me.vertices); co = np.empty(n * 3); me.vertices.foreach_get("co", co); z = co.reshape(-1, 3)[:, 2]
    for at_ in ("col",):
        c = np.empty(n * 4); A = me.color_attributes[at_]; A.data.foreach_get("color", c); c = c.reshape(-1, 4); w = np.empty(n * 4); me.color_attributes["wet"].data.foreach_get("color", w); sp = (w.reshape(-1, 4)[:, 0] > .6)
        k = (z < -1.02) & (z > -1.98) & sp; c[k, :3] = c[k, :3] / np.array(lin("#a9bf62")) * np.array(lin("#4a2414")); k = (z < -1.98) & sp; c[k, :3] = c[k, :3] / np.array(lin("#a9bf62")) * np.array(lin("#f0c871")); A.data.foreach_set("color", np.clip(c, 0, 1).astype(np.float32).ravel())


def quilt(k, spp):
    """quilted pistachio fondant with a gold pearl at each crossing; the walls of the house. Repeats every 2 units"""
    flatlight(.62); cell = .01; X, Y = grid(-2, 4, -2, 4, cell); p = (X + Y) % 1; q = (X - Y) % 1; d = np.minimum(np.minimum(p, 1 - p), np.minimum(q, 1 - q)) / math.sqrt(2); H = .17 * (np.sin(np.pi * p) * np.sin(np.pi * q)) ** .42 - .02 * np.exp(-(d / .012) ** 2) + .003 * np.tile(noise(200, 8, 3), (3, 3))
    field(H, cell, ic("#87a65a", bump=.03, bscale=3), -2, 4); b = hide(ball(M["gold"], .045, 24)); w = hide(rosette(M["iv"], .11))
    for i in range(-5, 10):
        for j in range(-5, 10):
            if (i + j) % 2 == 0: place(b, at(i * .5, j * .5, .02))
    shot("quilt", 0, 2, 0, 2, 150 * k, spp, elev=90)


def balcony(k, spp):
    """front of one row of boxes; repeats every 4 units"""
    house(); ln = Line(0); n = 500; x = np.linspace(0, L, n + 1); sheet(np.stack([np.c_[x, np.full(n + 1, y), np.full(n + 1, z)] for y, z in [(.9, 0), (.5, .0), (.1, 0), (0, -.02), (-.03, -.08)] + [(-.03 - .10 * math.sin(q * math.pi), -.08 - .92 * q) for q in np.linspace(.05, 1, 20)]]), M["iv"], .06, "cloth")
    border(ln, .02, M["iv"], .30, .125, w=.05); border(ln, -1.02, M["iv"], .26, .11, w=.02, on="wall"); rope_ring(Line(-.10), -.90, M["gold"], .024, .16); bead = hide(ball(M["gold"], .030, 14)); ros = hide(rosette(M["iv"], .19)); ch = hide(cherry(M["cherry"], M["stem"], .075, stem=False))
    for j in range(8): e = drape(j - .01, j + 1.01, -.14, .34, M["pis"], .10, seed=j % 2, deep=.22); hang(e, [bead], .08, (0, -.03, 0)); place(ros, ln.frame(j, -.20, .22, spin=j)); place(ch, ln.frame(j, -.20, .32)); 
    fl = flower(M["iv"], M["gold"], .13)
    for j in range(8): place(fl, ln.frame(j + .5, -.72, .13)); [place(bead, ln.frame(j + .5 + q, -.72 + .03 * abs(q), .13)) for q in (-.28, -.21, .21, .28)]
    tile(); shot("balcony", 0, 4, -1.25, .32, 120 * k, spp, elev=10)


if __name__ == "__main__":
    import scenery
    for job in sys.argv[1].split("+"):
        j = job.split(":"); k = float(sys.argv[2]) if len(sys.argv) > 2 else 1; spp = int(sys.argv[3]) if len(sys.argv) > 3 else 20
        fn = globals().get(j[0]) or getattr(scenery, j[0], None) or getattr(bakery, j[0])
        for a in (j[1].split(",") if len(j) > 1 else [None]): fn(*([a] if a else []), k, spp)
