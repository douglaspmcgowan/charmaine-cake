"""The showpieces.   python cakes.py <name> [scale] [samples] [spin degrees] [cut 0..1]"""
from pastry import *

CH = lambda r, n=4, s=0: [hide(cherry(M["cherry"], M["stem"], r, seed=i + s)) for i in range(n)]


def hero():
    """Six tier Lambeth. Returns the tiers for the knife."""
    c = [circle(r) for r in (2.45, 2.0, 1.72, 1.30, 1.06, .66)]
    zs = [0, 1.55, 2.10, 3.55, 4.02, 5.25, 6.25]; cols = ["wpink", "wcream", "wblush", "wbutter", "wcream", "wpink"]; sp = ["#fbe5b2", "#f0a0ac", "#fbe5b2", "#f0a0ac", "#fbe5b2", "#f0a0ac"]
    stand(0, 3.05, M["milk"])
    for i, o in enumerate(c): body(o, zs[i], zs[i + 1] - zs[i], M[cols[i]], seed=i)
    B = [bow(M["ribbon"], .62), bow(M["ribbon"], .46)]; pearl = hide(ball(M["pearl"], .05, 20)); pl = hide(ball(M["pearl"], .032, 16))
    ros = [rose([M["rose"], M["rose"], M["pink"], M["blush"]], .27, 1), rose([M["butter"], M["butter"], M["cream"], M["cream"]], .23, 2), rose([M["pink"], M["pink"], M["blush"], M["cream"]], .25, 3)]
    lv = leaf(M["leaf"], .34); fl = [flower(M["cream"], M["pearl"], .10), flower(M["butter"], M["pearl"], .09)]

    # tier 1: triple ruffle swags, drop strings, bows and cherries
    a = c[0]; n = 12
    border(a, 0, M["cream"], .56, .25, w=.12); border(a, .30, M["pink"], .28, .105, w=.05, on="wall", flip=True); dots(a, .42, M["pearl"], .026, 1.15, w=.02)
    for wd, col, dw, lm in ((.36, "cream", .02, .13), (.27, "blush", .06, .12), (.18, "cream", .10, .105)): swag_ruffles(a, n, 1.32, .42, M[col], wd, w=dw, lam=lm, seed=int(wd * 100))
    garland(a, n, 1.36, .38, M["pink"], .062, w=.10); strings(a, n, 1.30, .74, M["cream"], .015, w=.04); strings(a, n, 1.30, .84, M["rose"], .012, w=.04); strings(a, n, 1.30, .93, M["cream"], .012, w=.04)
    border(a, 1.55, M["cream"], .44, .185, w=-.08); border(a, 1.45, M["pink"], .22, .082, w=.02, on="wall")
    ring(a, [B[0], [hide(rosette(M["cream"], .17))]], n, 1.28, .12);
    for i in range(n // 2): place(CH(.125, 1, i)[0], a.frame((2 * i + 1) * a.L / n, 1.27, .24, spin=i))
    ring(a, fl[1], n, .60, .02, phase=.5); ring(a, pl, n * 2, .56, .02, phase=.5)
    # tier 2: a low band of net and pearls
    b = c[1]; lattice(b, 1.80, 2.02, M["rose"], .010, .115); border(b, 1.55, M["pink"], .40, .165, w=.10); dots(b, 1.79, M["pearl"], .030, 1.1, w=.02)
    border(b, 2.10, M["cream"], .34, .14, w=-.06); dots(b, 2.02, M["cream"], .024, 1.1, w=.012)
    # tier 3: heart cameos in scroll frames, extension work
    d = c[2]; n = 8
    border(d, 2.10, M["cream"], .42, .175, w=.09); dots(d, 2.36, M["pink"], .030, 1.05, w=.02)
    curtain(d, n * 2, 2.92, .10, .46, M["cream"], w=.0); strings(d, n * 2, 2.93, .10, M["rose"], .015, w=.0); dots(d, 2.45, M["cream"], .026, 1.05, w=.10)
    hp = heart_plaque(M["cherry"], M["pearl"], .20); s1, s2 = scroll(M["cream"], .52, 1), scroll(M["cream"], .52, -1)
    ring(d, hp, n, 3.10, .03, every=2)
    for i in range(n):
        q = i * d.L / n
        if i % 2:
            place(ros[1 + (i // 2) % 2], d.frame(q, 3.14, -.02, spin=i, scale=.62))
            for sg in (0, 1): place(lv, d.frame(q + (.10 if sg else -.10), 3.13, .0, spin=-.35 if sg else math.pi + .35, scale=.72))
            for sg in (-1, 1): place(pl, d.frame(q + sg * .33, 3.03, .02)); place(pl, d.frame(q + sg * .40, 3.08, .02))
            continue
        place(s1, d.frame(q - .22, 3.16, .015, spin=.5)); place(s2, d.frame(q + .22, 3.16, .015, spin=-.5))
        place(pearl, d.frame(q, 3.38, .03)); place(pl, d.frame(q - .10, 3.39, .02)); place(pl, d.frame(q + .10, 3.39, .02))
    border(d, 3.55, M["pink"], .38, .16, w=-.07); border(d, 3.47, M["cream"], .19, .07, w=.02, on="wall")
    # tier 4: ruffle collar
    e = c[3]; ring_ruffle(e, 3.98, M["butter"], .26, 3, .15, w=.0); ring_ruffle(e, 3.86, M["cream"], .22, 4, .14, w=.02); rope_ring(e, 4.0, M["cream"], .042, .19, w=.03); border(e, 3.55, M["cream"], .34, .14, w=.10)
    # tier 5: swags again, finer
    f = c[4]; n = 9
    border(f, 4.02, M["pink"], .34, .14, w=.07); dots(f, 4.25, M["pearl"], .024, 1.1, w=.015)
    for wd, col, dw in ((.25, "pink", .02), (.17, "cream", .05)): swag_ruffles(f, n, 5.06, .32, M[col], wd, w=dw, lam=.095, seed=int(wd * 90))
    garland(f, n, 5.09, .29, M["blush"], .043, w=.06); strings(f, n, 5.04, .54, M["rose"], .011); strings(f, n, 5.04, .62, M["pink"], .011)
    border(f, 5.25, M["cream"], .30, .125, w=-.06); border(f, 5.17, M["pink"], .16, .06, w=.015, on="wall"); ring(f, [hide([rosette(M["cream"], .105)])], n, 5.03, .05); ring(f, hide(ball(M["cherry"], .055)), n, 5.03, .14)
    # tier 6: upright scrolls
    g = c[5]; n = 6; border(g, 5.25, M["cream"], .28, .115, w=.06); lattice(g, 5.42, 6.10, M["cream"], .008, .115); border(g, 6.25, M["cream"], .26, .11, w=-.05); garland(g, n, 6.10, .20, M["cream"], .042, w=.02); strings(g, n, 6.06, .36, M["rose"], .011, w=.02)
    ring(g, [hide([rosette(M["blush"], .09)])], n, 6.05, .04); ring(g, pearl, n, 6.05, .13)
    # flowers resting on the ledges, spiralling up
    rng = np.random.default_rng(8)
    for (o, z, w, m, off) in ((a, 1.83, -.06, 7, .25), (d, 3.79, -.05, 6, .3), (f, 5.42, -.05, 5, .6)):
        for i in range(m):
            q = (i + off) * o.L / m
            place(ros[i % 3], o.frame(q, z, w, "top", rng.uniform(0, 6), 1.1 if o is a else .8, tilt=.75))
            
            for sg, tl in ((-1, math.pi + .5), (1, -.5)):
                place(lv, o.frame(q + sg * .17, z + .02, w + .04, "top", tl, .85, tilt=.6)); place(fl[i % 2], o.frame(q + sg * .36, z + .04, w + .02, "top", i, tilt=.6))
    # crown
    k = hide(kiss(M["cream"], .20, .32)); ch = CH(.125)
    for i in range(7): place(k, circle(.40).frame(i * 2.513 / 7, 6.25, 0, "top", i)); place(ch[i % 4], circle(.40).frame(i * 2.513 / 7, 6.46, 0, "top", i * 1.7))
    n0 = len(bpy.context.scene.objects); kk = hide(kiss(M["pink"], .30, .52)); place(kk, at(0, 0, 6.28)); place(CH(.24, 1, 3)[0], at(0, 0, 6.66))
    for o in list(bpy.context.scene.objects)[n0:]: o["keep"] = 1
    return [(c[i], zs[i], zs[i + 1] - zs[i], sp[i]) for i in range(6)]


def heart_cake():
    """two stacked hearts, lettered"""
    o, u = heart(1.95), heart(1.22); up = 1.15; stand(0, 2.75, M["milk"], foot=False); body(o, 0, 1.15, M["wpink"]); body(u, up, .85, M["wcream"])
    border(o, 0, M["cream"], .50, .22, w=.10); border(o, .27, M["pink"], .24, .09, w=.04, on="wall", flip=True); n = 18
    for wd, col, dw in ((.31, "cream", .02), (.22, "blush", .05), (.14, "cream", .08)): swag_ruffles(o, n, .98, .27, M[col], wd, w=dw, lam=.105, seed=int(wd * 100))
    garland(o, n, 1.00, .25, M["pink"], .048, w=.07); strings(o, n, .96, .48, M["cream"], .013); strings(o, n, .96, .56, M["rose"], .011)
    ring(o, [hide([rosette(M["cream"], .125)])], n, .95, .06); ring(o, hide(ball(M["cherry"], .068)), n, .95, .17)
    border(o, up, M["cream"], .42, .18, w=-.09); border(o, 1.07, M["pink"], .20, .072, w=.02, on="wall")
    ch = CH(.135); k = hide(kiss(M["blush"], .165, .22)); m = 20
    for i in range(m): place(k, o.frame(i * o.L / m, up, -.36, "top", i)); place(ch[i % 4], o.frame(i * o.L / m, up + .15, -.36, "top", i * 2.1, tilt=.1))
    border(u, up, M["pink"], .36, .15, w=.07); n = 14; curtain(u, n, 1.80, .09, .40, M["cream"]); strings(u, n, 1.81, .09, M["rose"], .014, w=0); dots(u, 1.39, M["cream"], .024, 1.05, w=.10)
    ring(u, fleur(M["cream"], .55), n, 1.72, .02); border(u, 2.0, M["cream"], .36, .15, w=-.08); border(u, 1.93, M["pink"], .17, .062, w=.015, on="wall"); border(u, 2.0, M["pink"], .20, .08, w=-.28, flip=True)
    t = text_puff("Sweet", FONT, .86, M["red"], .05); t.location = (-.02, .20, 2.002); t = text_puff("heart", FONT, .80, M["red"], .05); t.location = (.03, -.16, 2.002)
    place(bow(M["ribbon"], .80), at(0, -2.16, .80, 0, math.radians(74)))
    r = [rose([M["rose"], M["rose"], M["pink"], M["blush"]], .27, 1), rose([M["butter"], M["butter"], M["cream"], M["cream"]], .23, 2)]; lv = leaf(M["leaf"], .34)
    for s in (-1, 1):
        for j, (dd, sc) in enumerate(((0, 1), (.42, .85), (-.40, .8))):
            place(r[j % 2], o.frame(s * (o.L * .245 + dd), up + .30, -.18, "top", j, sc, tilt=.45)); place(lv, o.frame(s * (o.L * .245 + dd) + .2, up + .24, -.10, "top", -1.5, .9))


def gown():
    """ruffles only: five tiers cut like a ball gown, butter melting into cream"""
    stand(0, 2.45, M["milk"]); R0, H = 1.95, 5.6; N = 27; A, B = np.array(lin("#f3bf52")), np.array(lin("#fff1dc"))
    prof = lambda z: .52 + 1.38 * (1 - z / H) ** 1.35
    zz = np.linspace(0, H, 30); lathe(np.vstack([np.c_[prof(zz) - .06, zz], [[.001, H]]]), M["wbutter"], 128, "core")
    for i in range(N):
        t = i / (N - 1); z = .34 + (H - .36) * t; o = circle(prof(z) - .02 + .07 * (1 if i % 5 == 4 else 0))
        m = ic(tuple(A * (1 - t) ** 1.3 + B * (1 - (1 - t) ** 1.3))); ring_ruffle(o, z, m, .36 - .10 * t, i, .25 - .10 * t, flare=.50, amp=.42, thick=.016)
        if i % 5 == 4: rope_ring(o, z + .01, M["cream"], .036, .16, w=.02); dots(o, z + .085, M["pearl"], .026, 1.12, w=.01)
    # a waterfall of roses down the front
    rs = [rose([M["butter"]] * 2 + [M["cream"]] * 2, .30, 1), rose([M["rose"], M["rose"], M["pink"], M["blush"]], .30, 2), rose([M["pink"], M["blush"], M["blush"], M["cream"]], .28, 3), rose([M["cream"]] * 4, .26, 4)]; lv = leaf(M["leaf"], .36); fl = flower(M["cream"], M["pearl"], .13)
    rng = np.random.default_rng(3); pts = []
    for i in range(400):
        t = rng.uniform(0, 1); z = .35 + 5.0 * t; a = -.85 + 1.55 * t + rng.normal(0, .13 + .10 * (1 - t)); p = np.array([a * prof(z), z])
        if all(np.hypot(*(p - q[0])) > .37 for q in pts): pts.append((p, a, z))
    for i, (p, a, z) in enumerate(pts):
        o = circle(prof(z)); place(rs[i % 4], o.frame(a * prof(z), z, .10, "wall", i * 1.3, .8 + .35 * rng.random(), tilt=-.25))
        for s in (0, 1): place(lv, o.frame(a * prof(z) + rng.normal(0, .1), z + .02, .06, "wall", rng.uniform(0, 6.28), .85))
        place(fl, o.frame(a * prof(z) + rng.normal(0, .28), z + rng.normal(0, .28), .22, "wall", i, .9))
    k = hide(kiss(M["cream"], .17, .27)); c = circle(.36)
    for i in range(8): place(k, c.frame(i * c.L / 8, H, 0, "top", i))
    place(rose([M["butter"], M["butter"], M["cream"], M["cream"]], .46, 7), at(0, 0, H + .06))


def garden():
    """pistachio, basket weave and a garden of sugar roses"""
    c = [circle(1.95), circle(1.42), circle(.92)]; zs = [0, 1.45, 2.75, 3.85]; stand(0, 2.55, M["milk"])
    for i, w in enumerate(("wpist", "wcream", "wpist")): body(c[i], zs[i], zs[i + 1] - zs[i], M[w], seed=i)
    o = c[0]; n = 36; st = o.L / n; rows = 8; hh = 1.26 / rows
    post = hide(sweep(np.c_[np.zeros(30), np.linspace(.1, 1.40, 30), np.full(30, .045)], .046, 6, .42, m=M["pist"], name="post")); t = np.linspace(-1, 1, 40)
    wv = [hide(sweep(np.c_[t * st * .64, 0 * t, .030 + .075 * np.sqrt(np.clip(1 - t ** 2 * .92, 0, 1))], .070, 7, .42, m=M["pist"], name="weave", wobble=.008, seed=k)) for k in range(4)]
    for i in range(n):
        place(post, o.frame(i * st, 0, 0))
        for j in range(rows):
            if (i + j) % 2 == 0: place(wv[(i + j * 3) % 4], o.frame(i * st, .16 + (j + .5) * hh, 0))
    border(o, 0, M["cream"], .44, .185, w=.14); rope_ring(o, 1.45, M["cream"], .055, .23, w=.05)
    o = c[1]; n = 10; border(o, 1.45, M["pist"], .38, .155, w=.08); dots(o, 1.72, M["pearl"], .028, 1.1, w=.015)
    for wd, col, dw in ((.27, "pist", .02), (.18, "cream", .05)): swag_ruffles(o, n, 2.55, .36, M[col], wd, w=dw, lam=.105, seed=int(wd * 100))
    garland(o, n, 2.58, .33, M["blush"], .05, w=.06); strings(o, n, 2.54, .60, M["leaf"], .012); strings(o, n, 2.54, .69, M["pink"], .012); ring(o, [hide([rosette(M["cream"], .115)])], n, 2.52, .05); ring(o, hide(ball(M["cherry"], .06)), n, 2.52, .15)
    border(o, 2.75, M["cream"], .34, .14, w=-.07); border(o, 2.67, M["pist"], .18, .066, w=.02, on="wall")
    o = c[2]; n = 8; border(o, 2.75, M["cream"], .32, .13, w=.07); curtain(o, n, 3.55, .12, .52, M["cream"]); strings(o, n, 3.56, .12, M["pink"], .014, w=0); dots(o, 3.02, M["cream"], .024, 1.05, w=.10); ring(o, fleur(M["cream"], .6), n, 3.50, .02)
    border(o, 3.85, M["cream"], .30, .125, w=-.06)
    rs = [rose([M["rose"], M["rose"], M["pink"], M["blush"]], .34, 1), rose([M["butter"], M["butter"], M["cream"], M["cream"]], .30, 2), rose([M["pink"], M["blush"], M["blush"], M["cream"]], .32, 3), rose([M["cream"]] * 4, .30, 4)]; lv = leaf(M["leaf"], .40); fl = [flower(M["cream"], M["pearl"], .13), flower(M["butter"], M["pearl"], .12)]; ch = CH(.13)
    def bed(o, z, w, k, sc=1, off=0):
        for i in range(k):
            q = (i + off) * o.L / k; place(rs[(i * 3 + k) % 4], o.frame(q, z, w, "top", i * 1.7, sc, tilt=.55))
            h = q + .5 * o.L / k; place(lv, o.frame(h - .08, z + .02, w + .05, "top", -1.0, sc)); place(lv, o.frame(h + .08, z + .02, w + .05, "top", -2.1, sc)); place(fl[i % 2], o.frame(h, z + .16, w + .04, "top", i, sc, tilt=.5))
            if i % 3 == 1: place(ch[i % 4], o.frame(h, z + .10, w - .04, "top", i))
    bed(c[0], 1.55, -.22, 15); bed(c[1], 2.83, -.22, 11, .9, .4)
    bed(circle(.70), 3.93, 0, 7); bed(circle(.34), 4.10, 0, 4, .95, .3); place(rs[0], at(0, 0, 4.32))


CAKES = {  # build, studio settings
    "hero": (hero, dict(w=1040, h=1240, target=(0, 0, 3.08), dist=26, elev=9, fov=20.6, floor=-.94)),
    "heart": (heart_cake, dict(w=880, h=960, target=(0, -.12, .78), dist=16, elev=55, fov=21.5, floor=-.17, back="#f2a9b9")),
    "gown": (gown, dict(w=880, h=1120, target=(0, 0, 2.62), dist=22, elev=8, fov=20.5, floor=-.94, back="#ee9fae")),
    "garden": (garden, dict(w=880, h=1120, target=(0, 0, 1.90), dist=18, elev=15, fov=20.5, floor=-.94, back="#f7c3c4")),
}
WEDGE = 42   # direction of the slice, degrees right of the camera at spin 0


def bake(name, cut=False):
    reset(); materials(); fn, st = CAKES[name]; tiers = fn(); h = knife(tiers, WEDGE, 46) if cut else None; studio(**st); return h


def pull(h, t):
    """slide the wedge out of the cake, t in 0..1"""
    e = t * t * (3 - 2 * t); out = min(1, t / .55); out = out * out * (3 - 2 * out) * 1.55; turn_ = max(0, (t - .3) / .7); turn_ = turn_ * turn_ * (3 - 2 * turn_)
    D = Vector((*h[1], 0)); piv = D * 1.5; R_ = Matrix.Rotation(math.radians(30) * turn_, 4, "Z")
    h[0].matrix_world = Matrix.Translation(D * out + Vector((.62, .10, 0)) * turn_) @ Matrix.Translation(piv) @ R_ @ Matrix.Translation(-piv)
    bpy.context.scene.camera.data.shift_x = .055 * e


if __name__ == "__main__":
    v = sys.argv[1:] + [None] * 5; f = lambda x, d: d if x is None else float(x)
    cut = f(v[4], -1); h = bake(v[0], cut >= 0)
    if h: pull(h, cut)
    turn(f(v[3], 0)); save(v[0] + ("" if v[3] is None else f"_{v[3]}") + ("" if cut < 0 else f"_c{v[4]}"), f(v[1], 1), int(f(v[2], 24)))
