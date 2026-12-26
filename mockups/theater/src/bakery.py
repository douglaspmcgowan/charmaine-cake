"""Cakes, props, cookie cards and icing controls for the table."""

from pastry import *
from base import *
from base import tone, begin, shot, catcher, Line, OCC
from PIL import Image, ImageDraw, ImageFont
HAND = os.environ.get("CK_FONT", "Swash.ttf")
CH = lambda r, n=4, s=0: [hide(cherry(M["cherry"], M["stem"], r, seed=i + s)) for i in range(n)]


def board(R, m): lathe(np.vstack([[.001, .06], spline([(R - .1, .06), (R, .055), (R + .02, .03), (R, .0)], 20)]), m, 200, "stand")["keep"] = 1


def candle(x, y, z, h=.62, r=.052, c="#f7b9c1", seed=0):
    m = mat(c, rough=.22, sss=.6, scale=.06, coat=.5); p = np.c_[np.zeros(80), np.zeros(80), np.linspace(0, h, 80)]; o = sweep(p, r, 5, .30, twist=9, m=m, name="candle"); o.location = (x, y, z)
    w = sweep(spline([(0, 0, h - .01), (.004, 0, h + .04), (.014, 0, h + .085)], 12), .008, m=mat("#2a1a14", rough=.9), name="wick"); w.location = (x, y, z)


# ---------- centrepieces ----------
def birthday(k, spp, parts="all"):
    begin(); tone("birthday"); a, b = circle(1.42), circle(.98); board(1.72, M["milk"]); z, h1, h2 = .06, 1.12, .86; p = M["pipe"]
    CB = mat("#4a2012", rough=.24, sss=.12, scale=.04, coat=.35, bump=.04, bscale=4); AP = ic("#ee8a4a"); M.update(rose=AP, wpink=ic("#f6b27c")); body(a, z, h1, CB, rough=.006); body(b, z + h1, h2, ic("#fbe6cf", bump=.06, bscale=5), seed=2, rough=.005)
    border(a, z, p, .40, .18, w=.08); border(a, z + .23, M["rose"], .20, .08, w=.03, on="wall", flip=True); n = 10
    for wd, m, dw in ((.27, p, .02), (.19, M["rose"], .05), (.12, p, .08)): swag_ruffles(a, n, z + .98, .30, m, wd, w=dw, lam=.105, seed=int(wd * 100))
    garland(a, n, z + 1.0, .27, M["wpink"], .05, w=.07); strings(a, n, z + .96, .52, p, .012); ring(a, [hide([rosette(p, .125)])], n, z + .96, .05); ring(a, hide(ball(M["cherry"], .062)), n, z + .96, .16)
    border(a, z + h1, p, .34, .14, w=-.07); border(b, z + h1, M["rose"], .30, .125, w=.06); dots(b, z + h1 + .22, M["pearl"], .024, 1.1, w=.015)
    n = 8; garland(b, n, z + h1 + .70, .22, M["rose"], .045, w=.03); strings(b, n, z + h1 + .68, .36, p, .012); ring(b, [hide([rosette(p, .10)])], n, z + h1 + .68, .03); border(b, z + h1 + h2, p, .30, .125, w=-.06)
    ki = [hide(kiss(p, .17, .24, seed=i)) for i in range(3)]; ch = CH(.115); zt = z + h1 + h2
    for i in range(9): q = (i + .5) / 9 * circle(.68).L; place(ki[i % 3], circle(.68).frame(q, zt, 0, "top", i)); place(ch[i % 4], circle(.68).frame(q, zt + .19, 0, "top", i * 1.9, tilt=.08))
    for i, (x, y) in enumerate(((-.26, .12), (.02, -.16), (.28, .10), (0, .30))): candle(x, y, zt, .58 + .05 * (i % 2), c=("#f7b9c1", "#fae09a", "#bcd8e6", "#c3d3a0")[i])
    w = (-2.05, 2.05, -.75, 3.45, 165 * k, spp)
    if parts in ("all", "whole"): catcher(); shot("cake_birthday", *w)
    if parts in ("all", "cut"):
        for o in [o for o in bpy.context.scene.objects if o.is_shadow_catcher]: bpy.data.objects.remove(o)
        # candles and top cherries stay with the cake: the slice is taken from under them
        hold, Dn = knife([(a, z, h1, "#f3c56c"), (b, z + h1, h2, "#f3c56c")], 26, 50, apex=.16, fillings=("#fdf0da", "#a5122c"))
        wedge = [o for o in bpy.context.scene.objects if o.parent == hold]
        for o in wedge: o.hide_render = True
        cat = catcher(); shot("cut_cake", *w)
        for o in bpy.context.scene.objects:
            if o.type == "MESH" and o not in wedge and o != cat: o.hide_render = True
        for o in wedge: o.hide_render = False
        piv = Vector((*Dn, 0)) * .85; cat.location.z = .0
        for i in range(8):
            hold.matrix_world = Matrix.Translation(piv) @ Matrix.Rotation(math.radians(56 * i / 7), 4, "Z") @ Matrix.Translation(-piv); bpy.context.view_layer.update()
            shot(f"slice_{i}", piv.x - 1.25, piv.x + 1.25, piv.y * math.sin(math.radians(T0)) - .62, piv.y * math.sin(math.radians(T0)) + 2.95, 150 * k, max(8, spp * 2 // 3))
def birthday_whole(k, spp): birthday(k, spp, "whole")
def birthday_cut(k, spp): birthday(k, spp, "cut")


def christening(k, spp):
    begin(); tone("christening"); z = .72; g = bpy.data.objects; before = set(g); stand(.94, 1.95, M["milk"])
    for o in set(g) - before: o.matrix_world = Matrix.Diagonal((1, 1, .76, 1)) @ o.matrix_world
    W, B = ic("#fbf7f0", bump=.05), M["acc"]; blue = ic("#b9d3e4", bump=.05); a, b = circle(1.45), circle(.95); h1, h2 = 1.05, .98
    body(a, z, h1, blue); body(b, z + h1, h2, W, seed=3); border(a, z, W, .36, .155, w=.07); curtain(a, 14, z + .86, .10, .44, W); strings(a, 14, z + .87, .10, B, .015, w=0); dots(a, z + .38, W, .024, 1.05, w=.10); ring(a, fleur(W, .5), 14, z + .80, .02)
    border(a, z + h1, W, .32, .13, w=-.06); border(b, z + h1, blue, .30, .12, w=.06); n = 9
    for wd, m, dw in ((.25, blue, .02), (.16, W, .05)): swag_ruffles(b, n, z + h1 + .80, .27, m, wd, w=dw, lam=.095, seed=int(wd * 90))
    garland(b, n, z + h1 + .82, .24, W, .045, w=.06); strings(b, n, z + h1 + .78, .46, B, .012); ring(b, [hide([rosette(W, .10)])], n, z + h1 + .78, .05); ring(b, hide(ball(M["pearl"], .05)), n, z + h1 + .78, .14); border(b, z + h1 + h2, W, .28, .115, w=-.05)
    zt = z + h1 + h2; rs = [rose([W] * 4, .30, i) for i in range(2)] + [rose([blue, blue, W, W], .28, 5)]; lv = leaf(ic("#a9c0a4"), .32)
    for i in range(6): q = i / 6 * circle(.42).L; place(rs[i % 3], circle(.50).frame(q * .50 / .42, zt + .16, 0, "top", i, 1.1, tilt=.5)); place(lv, circle(.62).frame((q + .22) * .62 / .42, zt + .16, .05, "top", -1.5, 1))
    lathe([(.001, .30), (.4, .26), (.62, .10), (.7, -.05)], W, 60).location = (0, 0, zt); place(rs[0], at(0, 0, zt + .30, 0)); rb = mat("#8fb4cf", rough=.34, sss=.05, scale=.03, sheen=.4); place(bow(rb, .62), a.frame(0, z + h1 - .10, .08))
    for i, (q, s) in enumerate(((-.62, .9), (-.95, .75), (.62, .85), (.98, .7))): place(rs[i % 3], a.frame(q, z + h1 + .08, -.14, "top", i, s, tilt=.6)); place(lv, a.frame(q + .16, z + h1 + .06, -.05, "top", -1.4, .8))
    catcher(); shot("cake_christening", -2.15, 2.15, -.75, 3.65, 150 * k, spp)


def wedding(k, spp):
    begin(); tone("wedding"); I, G, B = ic("#fbf1e2", bump=.05), mat("#d9a751", rough=.22), M["acc"]; G.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1
    c = [circle(r) for r in (1.42, 1.10, .80, .52)]; hs = [.92, .92, .84, .74]; z = .06; board(1.68, M["milk"]); zs = [z]
    for i, (o, h) in enumerate(zip(c, hs)): body(o, zs[-1], h, I, seed=i); zs.append(zs[-1] + h)
    for i, o in enumerate(c): border(o, zs[i], I, .34 - .03 * i, .145 - .012 * i, w=.07 - .01 * i); dots(o, zs[i] + .19 - .02 * i, G, .020, 1.12, w=.015); border(o, zs[i + 1], I, .26, .105, w=-.05)
    n = 12
    for wd, m, dw in ((.25, I, .02), (.17, B, .05), (.10, I, .08)): swag_ruffles(c[0], n, zs[1] - .13, .26, m, wd, w=dw, lam=.095, seed=int(wd * 100))
    garland(c[0], n, zs[1] - .11, .23, I, .042, w=.06); strings(c[0], n, zs[1] - .14, .44, I, .011); ring(c[0], hide(ball(G, .045)), n, zs[1] - .15, .13); ring(c[0], [hide([rosette(I, .10)])], n, zs[1] - .15, .04)
    lattice(c[1], zs[1] + .26, zs[2] - .12, I, .009, .115); garland(c[1], 10, zs[2] - .12, .20, I, .04, w=.03); ring(c[1], hide(ball(G, .04)), 10, zs[2] - .15, .08)
    curtain(c[2], 12, zs[3] - .14, .08, .42, I); dots(c[2], zs[2] + .27, I, .022, 1.05, w=.10); strings(c[2], 12, zs[3] - .13, .08, B, .013, w=0); garland(c[3], 7, zs[4] - .10, .20, I, .035, w=.02); strings(c[3], 7, zs[4] - .10, .33, I, .010)
    rs = [rose([ic("#a8325c"), ic("#c4557c"), ic("#dc86a2"), ic("#eab4c2")], .33, 1), rose([I] * 4, .33, 2), rose([ic("#d9809c"), ic("#e6a4b8"), ic("#f0c6cf"), I], .31, 3)]; lv = leaf(ic("#93a87c"), .34); fl = flower(I, G, .10); rng = np.random.default_rng(6)
    for j, (o, zz, m, a0) in enumerate(((c[0], zs[1], 6, -.10), (c[1], zs[2], 5, .22), (c[2], zs[3], 4, .50))):   # sugar roses winding up the front
        for i in range(m):
            q = (a0 + (i - m / 2) * .30 / (o.L / 6.9)) * o.L / 3.2; place(rs[(i + j) % 3], o.frame(q, zz + .11, -.10, "top", i * 1.3, 1.02 - .06 * j, tilt=.65)); place(lv, o.frame(q + .17, zz + .06, .0, "top", -1.4, .9)); place(lv, o.frame(q - .16, zz + .06, .0, "top", -1.9, .8)); place(fl, o.frame(q + .16, zz + .02, .06, "wall", i))
    for i in range(5): place(rs[i % 3], circle(.26).frame(i / 5 * circle(.26).L, zs[4] + .15, .03, "top", i, .95, tilt=.5)); place(lv, circle(.40).frame(i / 5 * circle(.40).L + .2, zs[4] + .13, .03, "top", -1.5, .85))
    place(rs[1], at(0, 0, zs[4] + .32)); catcher(); shot("cake_wedding", -1.95, 1.95, -.70, 4.15, 150 * k, spp)


def shower(k, spp):
    begin(); tone("shower"); z = .72; g = bpy.data.objects; before = set(g); stand(.94, 1.9, M["milk"])
    for o in set(g) - before: o.matrix_world = Matrix.Diagonal((1, 1, .76, 1)) @ o.matrix_world
    H = 2.15; prof = lambda q: .60 + .80 * (1 - q) ** 1.1; A, B = np.array(lin("#5f63b8")), np.array(lin("#fbeedd")); zz = np.linspace(0, H, 30); lathe(np.vstack([np.c_[prof(zz / H) - .07, z + zz], [[.001, z + H]]]), M["wcream"], 128, "core")
    N = 13
    for i in range(N): u = i / (N - 1); o = circle(prof(u) - .02); ring_ruffle(o, z + .26 + (H - .28) * u, ic(tuple(A * (1 - u) ** 1.2 + B * (1 - (1 - u) ** 1.2))), .32 - .08 * u, i, .22 - .07 * u, flare=.5, amp=.42, thick=.016)
    rs = [rose([M["butter"]] * 2 + [M["cream"]] * 2, .33, 1), rose([M["cream"]] * 4, .32, 2), rose([ic("#c8a6dc"), ic("#d9c0e6"), ic("#e9d9f0"), M["cream"]], .33, 3)]; lv = leaf(M["leaf"], .36); rng = np.random.default_rng(4)
    for i in range(7): o = circle(.50); q = i / 7 * o.L; place(rs[i % 3], o.frame(q, z + H + .02, 0, "top", i, 1, tilt=.5)); place(lv, circle(.62).frame(q + .25, z + H + .02, 0, "top", -1.5, .9))
    for i in range(3): place(rs[(i + 1) % 3], at(.17 * math.cos(i * 2.1), .17 * math.sin(i * 2.1), z + H + .16, i))
    pts = [(.62, .30), (.34, .48), (.60, .62), (.22, .74), (.05, .92), (.86, .16), (.38, .12)]
    for i, (a, u) in enumerate(pts): o = circle(prof(u)); place(rs[i % 3], o.frame(a * prof(u), z + u * H, .12, "wall", i, .85, tilt=-.3)); place(lv, o.frame(a * prof(u) + .16, z + u * H - .05, .10, "wall", rng.uniform(-1, .5), .8)); place(lv, o.frame(a * prof(u) - .16, z + u * H + .02, .10, "wall", rng.uniform(2.4, 4), .8))
    catcher(); shot("cake_shower", -2.1, 2.1, -.75, 3.75, 150 * k, spp)


def heartcake(k, spp):
    begin(); tone("birthday"); from pastry import heart; o = heart(1.35); R = ic("#c22440", bump=.05, rough=.34); body(o, .06, .95, R); board(1.62, M["milk"]); p = M["pipe"]
    border(o, .06, p, .36, .155, w=.07); n = 14; swag_ruffles(o, n, .86, .22, p, .20, w=.02, lam=.10, seed=3); swag_ruffles(o, n, .86, .22, M["blush"], .12, w=.06, lam=.09, seed=9); strings(o, n, .84, .40, p, .012); ring(o, [hide([rosette(p, .09)])], n, .83, .05); border(o, 1.01, p, .34, .14, w=-.08); border(o, 1.01, M["blush"], .18, .07, w=-.27, flip=True)
    ch = CH(.13); ki = hide(kiss(p, .17, .22))
    for i in range(14): place(ki, o.frame(i * o.L / 14, 1.01, -.42, "top", i)); place(ch[i % 4], o.frame(i * o.L / 14, 1.17, -.42, "top", i * 2.1, tilt=.1))
    for i, x in enumerate((-.22, 0, .22)): candle(x, .1 + .05 * (i % 2), 1.01, .6 + .06 * (i % 2), c=("#fae09a", "#f7b9c1", "#fae09a")[i])
    catcher(); shot("cake_heart", -1.9, 1.9, -.70, 2.35, 140 * k, spp)


# ---------- sweets and sugarwork ----------
def treats(k, spp):
    begin(); tone("birthday")
    def group(x0, f): n0 = set(bpy.context.scene.objects); f(); [setattr(o.location, "x", o.location.x + x0) for o in set(bpy.context.scene.objects) - n0 if o.parent is None]
    def cups():
        cs = [ic("#f7b9c1"), ic("#fff2dc"), ic("#f9dc8c"), ic("#bcd8e6"), ic("#c3d3a0")]; wr = mat("#5b2b15", rough=.6, sss=.1, bump=.2); ch = CH(.11); a = np.linspace(0, 2 * np.pi, 240, endpoint=False)
        for i, (x, y) in enumerate(((-.78, .35), (0, .55), (.78, .35), (-.42, -.35), (.42, -.35))):
            q = np.linspace(0, 1, 14)[:, None]; r = (.25 + .10 * q) * (1 + .045 * np.sign(np.sin(a * 24)) * np.abs(np.sin(a * 24)) ** .6); o = sheet(np.stack([r * np.cos(a), r * np.sin(a), np.broadcast_to(q * .42, r.shape)], -1), wr, .015, "wrap"); o.location = (x, y, 0); o2 = lathe([(.001, .41), (.2, .41), (.33, .39)], mat("#e2a552", rough=.8, sss=.2), 60); o2.location = (x, y, 0)
            c = kiss(cs[i], .37, .62, seed=i); c.location = (x, y, .36); place(ch[i % 4], at(x, y, .90, i * 1.7))
    group(0, cups)
    def tower():
        cs = [ic(c, rough=.6, bump=.12, bscale=40) for c in ("#ee9fb0", "#f7dc97", "#b9d0a0", "#f6e6d0", "#b5cfe0")]; fl = ic("#fff2dc"); base = [lathe([(.001, .13), (.10, .127), (.18, .10), (.215, .05), (.222, .03), (.20, .01), (.001, .0)], c, 60, "shell") for c in cs]; mid = hide(lathe([(.001, -.02), (.19, -.02), (.205, 0), (.19, .02), (.001, .02)], fl, 48, "mid")); [hide(b) for b in base]; rng = np.random.default_rng(1); H = 2.35; stand(.17, 1.05, M["milk"], foot=False)
        lathe([(.70, .17), (.36, 1.3), (.02, .17 + H)], ic("#f0a7b4"), 60)
        for r in range(10):
            u = r / 10; R = .80 * (1 - u) + .06; n = max(3, round(2 * np.pi * R / .40)); 
            for i in range(n):
                a = (i + .5 * (r % 2)) / n * 2 * np.pi; m = Matrix.Translation((R * math.cos(a), R * math.sin(a), .34 + H * u * .96)) @ Matrix.Rotation(a + math.pi / 2, 4, "Z") @ Matrix.Rotation(math.radians(24) + rng.normal(0, .06), 4, "X"); b = base[(i * 2 + r) % 5]; place(b, m @ Matrix.Translation((0, 0, .02))); place(b, m @ Matrix.Rotation(math.pi, 4, "X") @ Matrix.Translation((0, 0, .02))); place(mid, m)
        place(rose([M["cream"], M["blush"], M["blush"], M["cream"]], .42, 3), at(0, 0, .17 + H - .02))
    group(3.1, tower)
    def sticks():
        for x, y, h, c in ((-.42, .2, 1.75, "#d8456a"), (.10, -.1, 1.25, "#f3e3cc"), (.55, .25, 2.1, "#f0b13c")):
            m = mat(c, rough=.06, sss=0, coat=1); p = m.node_tree.nodes["Principled BSDF"]; p.inputs["Transmission Weight"].default_value = .72; p.inputs["IOR"].default_value = 1.35
            pr = [(.001, 0), (.24, 0), (.27, .03), (.23, .08), (.09, .13), (.06, .22), (.11, .32), (.06, .42), (.055, h * .55), (.09, h * .62), (.055, h * .70), (.06, h - .16), (.15, h - .05), (.17, h), (.10, h - .01), (.001, h - .02)]; o = lathe(np.vstack([pr[:1], spline(pr[1:], 160)]), m, 90); o.location = (x, y, 0); candle(x, y, h - .02, .66, .06, "#fbeede")
    group(5.75, sticks)
    def almonds():
        g = mat("#fbeee2", rough=.12, sss=.4, scale=.1, coat=.8); o = lathe([(.001, .52), (.35, .54), (.62, .66), (.76, .84), (.79, .84), (.68, .62), (.40, .47), (.12, .42), (.09, .22), (.30, .06), (.42, .03), (.42, 0), (.001, 0)], g, 140, scallop=(14, .06, 3)); rng = np.random.default_rng(3); cs = [mat(c, rough=.35, sss=.4, scale=.06) for c in ("#f4b6c2", "#fbf3e6", "#bcd6e6", "#f8dd94", "#c6d9ad")]; eg = [hide(ball(c, .135, 28)) for c in cs]
        for i in range(70):
            r = .60 * math.sqrt(rng.random()); a = rng.random() * 6.28; z = .74 + .34 * (1 - (r / .62) ** 2) * rng.random() + .06; place(eg[i % 5], Matrix.Translation((r * math.cos(a), r * math.sin(a), z)) @ Matrix.Rotation(rng.random() * 6, 4, "Z") @ Matrix.Rotation(rng.normal(0, .5), 4, "X") @ Matrix.Diagonal((1.35, .92, .72, 1)))
    group(8.2, almonds)
    catcher(); shot("treats_a", -1.45, 4.35, -.70, 3.05, 125 * k, spp); shot("treats_b", 4.75, 9.35, -.70, 3.05, 125 * k, spp)


def empty(k, spp):
    begin(); tone("shower"); stand(.94, 1.55, M["milk"]); o = circle(1.28); border(o, .94, M["blush"], .26, .105, w=0); rb = mat("#d5506f", rough=.34, sss=.05, scale=.03, sheen=.4); place(bow(rb, .62), circle(.18).frame(0, .52, .06))
    # a knife with a sugar blade and a chocolate handle, standing clear of the table for the page to move
    t = np.linspace(0, 1, 60); wd = .17 * np.clip((1 - t) * 9, 0, 1) ** .5; bl = sheet(np.stack([np.c_[7 - .17 + 0 * t, 0 * t, 3.0 - 2.5 * t], np.c_[7 - .17 + wd, -.02 + 0 * t, 3.0 - 2.5 * t], np.c_[7 - .17 + 2 * wd, 0 * t, 3.0 - 2.5 * t]], 1), M["pearl"], .02, "blade")
    c = mat("#3b1a0e", rough=.22, sss=.2, scale=.03, coat=.7); h = lathe(spline([(.001, 0), (.10, .02), (.125, .12), (.095, .3), (.115, .7), (.13, 1.0), (.09, 1.16), (.001, 1.18)], 90), c, 60); h.location = (7, 0, 2.98); h.scale = (1, .7, 1); f = lathe([(.001, 0), (.14, .0), (.16, .04), (.14, .08), (.001, .08)], M["butter"], 48); f.location = (7, 0, 2.95); f.scale = (1, .8, 1)
    shot("knife", 6.7, 7.3, .3, 4.2, 120 * k, spp, elev=4); catcher(); shot("empty", -1.85, 1.85, -.70, 1.75, 140 * k, spp)


# ---------- iced cookies ----------
def shape(w, h, cell, f):
    W, H = int(w / cell), int(h / cell); im = Image.new("L", (W * 2, H * 2)); f(ImageDraw.Draw(im), lambda x, y: ((x + w / 2) / cell * 2, (h - y) / cell * 2)); return np.asarray(im.resize((W, H), Image.LANCZOS)) / 255.


def cookie(mask, cell, m_icing, inset=.12, H=.15, seed=1, x0=None, y0=None):
    """baked edge, then flood icing with a rounded rim. Lies in XY, face up"""
    h, w = mask.shape; n = noise(1024, 26, seed)[:h, :w] if max(h, w) <= 1024 else np.zeros((h, w)); n2 = noise(1024, 120, seed + 1)[:h, :w]; big = noise(1024, 9, seed + 2)[:h, :w]
    m = ndi.gaussian_filter(mask, 2) + .03 * big * (mask > .02) > .5; H1, c = puff(m, cell, .10, H, 1.5); H1 = H1 + .006 * n * m + .004 * n2 * m
    d = ndi.distance_transform_edt(m) * cell; k = np.clip(1 - d / .16, 0, 1)[..., None] ** 1.4; C = np.array(lin("#e3a655")) * (1 - k) + np.array(lin("#a65c20")) * k; C = C * (1 + .07 * n + .05 * n2)[..., None]
    field(H1, cell, mat("#ffffff", rough=.82, sss=.3, scale=.03, attr="col", spec=.25, bump=.25, bscale=30), x0, y0, cut=ndi.binary_dilation(m, iterations=2), colors=np.clip(C, 0, 1), name="cookie")
    if m_icing is None: return H
    d2 = d + .012 * big; im = (d2 > inset).astype(float); H2, c2 = puff(im, cell, .075, .07, 2.2); field(np.where(c2, H - .02 + H2 + .0025 * big, H - .06), cell, m_icing, x0, y0, cut=ndi.binary_dilation(c2, iterations=1), name="icing"); return H + .05


def upright(objs, tilt=6, loc=(0, 0, 0)):
    """stand flat pieces up on the table, leaning back a little"""
    R_ = Matrix.Translation(loc) @ Matrix.Rotation(math.radians(90 - tilt), 4, "X")
    for o in objs: o.matrix_world = R_ @ o.matrix_world


def path_pipe(pts, unit, step, z, closed=True, jitter=.04, seed=0):
    P = np.asarray(pts, float); P = np.vstack([P, P[:1]]) if closed else P; s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; n = round(s[-1] / step); rng = np.random.default_rng(seed)
    for i in range(n):
        q = (i + .5) / n * s[-1]; e = [np.interp([q - .02, q + .02], s, P[:, k]) for k in (0, 1)]; a = math.atan2(e[1][1] - e[1][0], e[0][1] - e[0][0]); u = unit[i % len(unit)]
        place(u, Matrix.Translation((np.interp(q, s, P[:, 0]), np.interp(q, s, P[:, 1]), z)) @ Matrix.Rotation(a + math.pi + rng.normal(0, jitter), 4, "Z") @ Matrix.Scale(1 + rng.normal(0, .03), 4))


def rrect(w, h, r, cy=0, n=16):
    o = []
    for cx, cyy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        a = np.radians(np.linspace(a0, a0 + 90, n)); o.append(np.c_[cx + r * np.cos(a), cyy + cy + r * np.sin(a)])
    return np.vstack(o)


CARD = dict(w=2.5, h=3.32, win=1.92, wy=1.86)             # window centre height and size, in table units


def card(occ, k, spp):
    begin(); tone(occ); w, h = CARD["w"], CARD["h"]; cell = .008; n0 = set(bpy.context.scene.objects)
    def f(d, q):
        r = .30; d.rounded_rectangle([*q(-w / 2 + .04, h - .20), *q(w / 2 - .04, .04)], r / cell * 2, fill=255); a, b = q(-.62, h - .03), q(.62, h - 1.0); d.ellipse([*a, *b], fill=255)
    z = cookie(shape(w, h, cell, f), cell, ic("#fdf3e2", bump=.03), .13, .16, 3, -w / 2, h)
    sh = [hide(shell(M["pipe"] if occ != "wedding" else M["acc"], L=.17, R=.072, seed=i)) for i in range(4)]; ac = [hide(shell(M["acc"], L=.17, R=.072, seed=i)) for i in range(4)]
    path_pipe(rrect(CARD["win"] + .10, CARD["win"] + .10, .14, CARD["wy"]), ac, .118, z - .02)
    ro = hide(rosette(M["pipe"], .17)); r2 = hide(rosette(M["acc"], .20)); place(r2, at(0, h - .25, z - .02)); place(hide(ball(M["deep"], .07, 24)), at(0, h - .25, z + .13))
    for x in (-.30, .30): place(hide(ball(M["pearl"], .035, 16)), at(x, h - .20, z + .02))
    new = [o for o in bpy.context.scene.objects if o not in n0 and not o.hide_render]; bpy.context.view_layer.update(); upright(new)
    ki = [hide(kiss(M["pipe"], .20, .22, seed=i)) for i in range(2)]
    for i, x in enumerate((-1.0, -.72, .72, 1.0)): place(ki[i % 2], at(x, -.20 + .05 * (i % 2), 0, i))
    catcher(); shot(f"card_{occ}", -1.55, 1.55, -.45, 3.45, 160 * k, spp)


def sign(occ, k, spp):
    """a long cookie with the occasion piped across it"""
    begin(); tone(occ); w, h = 4.3, 1.55; cell = .0085; n0 = set(bpy.context.scene.objects); names = dict(birthday="Birthday cakes", christening="Christening cakes", wedding="Wedding cakes", shower="Baby shower cakes")
    def f(d, q): d.rounded_rectangle([*q(-w / 2 + .05, h - .12), *q(w / 2 - .05, .12)], .45 / cell * 2, fill=255); d.ellipse([*q(-1.35, h - .02), *q(1.35, .02)], fill=255)
    z = cookie(shape(w, h, cell, f), cell, ic("#fdf3e2", bump=.03), .13, .16, 5, -w / 2, h); word = text_puff(names[occ], HAND, 3.15, ic({"birthday": "#b0122f", "christening": "#2f5f80", "wedding": "#6b3a2a", "shower": "#55742f"}[occ], rough=.3), .075); word.location = (0, h / 2, z - .02)
    fl = [flower(M["acc"], M["pearl"], .15), flower(M["pipe"], M["deep"], .12)]
    for s in (-1, 1): place(fl[0], at(s * 1.86, h / 2 + .10, z)); place(fl[1], at(s * 1.80, h / 2 - .17, z))
    upright([o for o in bpy.context.scene.objects if o not in n0 and not o.hide_render] and (bpy.context.view_layer.update() or [o for o in bpy.context.scene.objects if o not in n0 and not o.hide_render])); ki = [hide(kiss(M["pipe"], .22, .26, seed=i)) for i in range(2)]
    for i, x in enumerate((-1.5, -1.2, 1.2, 1.5)): place(ki[i % 2], at(x, -.2 + .05 * (i % 2), 0, i))
    catcher(); shot(f"sign_{occ}", -2.35, 2.35, -.45, 1.85, 150 * k, spp)


# ---------- icing controls, seen from straight above ----------
def flat():
    begin(); tone("birthday"); s = bpy.context.scene; s.view_settings.exposure = .85; bpy.data.objects["sun"].rotation_euler = Vector((-.62, .70, .78)).to_track_quat("Z", "Y").to_euler(); bpy.data.objects["rim"].data.energy = .5
    for n in s.world.node_tree.nodes:
        if n.type == "VECT_MATH": n.inputs[1].default_value = Vector((-.5, .6, .62)).normalized()


def moved(x, y, f):
    n0 = set(bpy.context.scene.objects); f(); bpy.context.view_layer.update()
    for o in set(bpy.context.scene.objects) - n0:
        if not o.hide_render: o.matrix_world = Matrix.Translation((x, y, 0)) @ o.matrix_world


def ui(k, spp):
    flat(); cell = .009; cream_, rasp, choc = ic("#fdf1de", bump=.03), ic("#b0122f", rough=.22, bump=.02), ic("#4a2314", rough=.25, bump=.02)
    pill = lambda w, h, r: shape(w, h, cell, lambda d, q: d.rounded_rectangle([*q(-w / 2 + .03, h - .03), *q(w / 2 - .03, .03)], r / cell * 2, fill=255))
    def slab(w, h, r, ice, inset=.10, seed=1): return lambda: cookie(pill(w, h, r), cell, ice, inset, .13, seed, -w / 2, h / 2)
    moved(-3.1, 2.0, slab(2.6, .86, .36, cream_)); moved(0, 2.0, slab(2.6, .86, .36, rasp, seed=4)); moved(3.1, 2.0, slab(2.6, .86, .36, ic("#ee9fb0", bump=.03), seed=6))
    def well():
        w, h = 2.6, .86; a = pill(w, h, .20); H1, c = puff(a, cell, .09, .10, 1.5); d = ndi.distance_transform_edt(a > .5) * cell; H1 = H1 - .075 * np.clip((d - .13) / .05, 0, 1) ** 1.5 * (3 - 2 * np.clip((d - .13) / .05, 0, 1)); field(H1, cell, cream_, -w / 2, h / 2, cut=ndi.binary_dilation(c))
    moved(-3.1, .85, well)
    def disc(ice, draw):
        def f():
            w = 1.02; z = cookie(shape(w, w, cell, lambda d, q: d.ellipse([*q(-.48, .99), *q(.48, .03)], fill=255)), cell, ice, .10, .13, 8, -w / 2, w / 2)
            for p in draw: sweep(spline(p, 60), .048 * np.clip(np.sin(np.linspace(0, np.pi, 60)) * 4 + .45, 0, 1), m=choc, name="line").location = (0, 0, z + .01)
        return f
    moved(-1.0, .85, disc(cream_, [[(.13, .24, 0), (-.05, .06, 0), (-.13, 0, 0), (-.05, -.06, 0), (.13, -.24, 0)]])); moved(.2, .85, disc(cream_, [[(-.13, .24, 0), (.05, .06, 0), (.13, 0, 0), (.05, -.06, 0), (-.13, -.24, 0)]])); moved(1.4, .85, disc(cream_, [[(-.18, .18, 0), (0, 0, 0), (.18, -.18, 0)], [(-.18, -.18, .02), (0, 0, .03), (.18, .18, .02)]]))
    for i, m in enumerate((M["cherry"], M["pearl"])): place(CH(.20)[0] if i == 0 else hide(ball(M["pearl"], .13, 32)), at(2.45 + i * .7, .85, 0, .5, -.9 if i == 0 else 0))
    moved(3.95, .85, lambda: rosette(M["pink"], .30))
    for i, (t, w, m) in enumerate((("Crafty Cakes", 2.9, rasp), ("The table", 1.55, choc), ("Gallery", 1.22, choc), ("Order a cake", 2.0, choc))):
        x = (-2.8, -.35, 1.25, 3.1)[i]; o = text_puff(t, os.environ["CK_FONT"] if i == 0 else HAND, w, m, .06); o.location = (x, -.40, 0)
    catcher(); shot("ui", -4.5, 4.5, -1.0, 2.55, 190 * k, spp, elev=90)


def slab9(k, spp):
    """sheet of fondant with a piped edge, cut into nine for panels of any size"""
    flat(); s = 4.8; cell = .012; a = shape(s, s, cell, lambda d, q: d.rounded_rectangle([*q(-s / 2 + .10, s - .10), *q(s / 2 - .10, .10)], .30 / cell * 2, fill=255)); H, c = puff(a, cell, .12, .13, 1.5); field(H + .0015 * noise(400, 5, 3), cell, ic("#fdf1de", bump=.02), -s / 2, s / 2, cut=ndi.binary_dilation(c))
    sh = [hide(shell(M["pipe"], L=.27, R=.115, seed=i)) for i in range(4)]; ac = [hide(shell(M["pink"], L=.16, R=.066, seed=i)) for i in range(4)]; e = s / 2 - .22
    for a in range(4):
        R_ = Matrix.Rotation(a * math.pi / 2, 4, "Z")
        for i in range(22): x = (i + .5) / 22 * 4.0 - 2.0; place(sh[i % 2], R_ @ at(x, e, .08))
        for i in range(34): x = (i + .5) / 34 * 4.0 - 2.0; place(ac[i % 2], R_ @ at(x, e - .17, .10, math.pi))
        place(hide(rosette(M["pink"], .24, seed=a)), R_ @ at(e - .02, e - .02, .10)); place(hide(ball(M["cherry"], .07, 24)), R_ @ at(e - .02, e - .02, .25))
    catcher(); shot("slab", -2.4, 2.4, -2.4, 2.4, 130 * k, spp, elev=90)


def pelmet(k, spp):
    """the icing that hangs from the top of the page"""
    begin(); tone("birthday"); n = 600; x = np.linspace(0, L, n + 1); o = sheet(np.stack([np.c_[x, np.full(n + 1, -.05) + .004 * np.sin(2 * np.pi * x / 4 + z * 3), np.full(n + 1, z)] for z in np.linspace(.3, -.70, 30)]), ic("#fdf1de", bump=.03), .06, "cloth"); ln = Line(-.06)
    N = 8
    for wd, m, dw in ((.30, M["pink"], .02), (.21, M["pipe"], .06), (.12, M["pink"], .10)): swag_ruffles(ln, N, -.70, .24, m, wd, w=dw, lam=.11, seed=int(wd * 100))
    border(ln, -.68, M["pipe"], .27, .115, w=.06, on="wall"); strings(ln, N, -.72, .46, M["rose"], .014, w=.08); ring(ln, [hide([rosette(M["pipe"], .13)])], N, -.72, .12); ring(ln, hide(ball(M["cherry"], .06)), N, -.72, .24); dots(ln, -.56, M["pearl"], .020, 1.25, w=.03)
    tile(); catcher(True, .25); shot("pelmet", 0, 4, -1.45, .1, 170 * k, spp, elev=0)


def joint(k, spp):
    """a column of rosettes where one tablecloth meets the next"""
    begin(); tone("birthday"); cs = [M["pipe"], ic("#f9dfe0"), M["pipe"]]; ro = [hide(kiss(c, .25, .26, seed=i)) for i, c in enumerate(cs)]; rt = [hide(rosette(c, .27, seed=i)) for i, c in enumerate(cs)]
    for i in range(12): place(ro[i % 3], at(.05 * math.sin(i * 2), 5.05 - i * .43, 0, i)); 
    ln = Line(0)
    for i in range(4): place(rt[i % 3], ln.frame(.03 * math.sin(i * 3), -.16 - i * .36, .14, spin=i, scale=1 - .10 * i))
    place(hide(ball(M["cherry"], .08, 24)), ln.frame(0, -.16, .36)); shot("joint", -.5, .5, -1.75, 1.75, 130 * k, spp)
