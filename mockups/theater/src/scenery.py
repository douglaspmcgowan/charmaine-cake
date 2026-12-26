"""Backcloths, biscuit flats, frames, plaques and icing controls."""
import theater as T_
from theater import *


def polar(X, Y, cx, cy): return np.arctan2(Y - cy, X - cx), np.hypot(X - cx, Y - cy)


def cloud(x, y, s, ms, seed=0, z=0.):
    """a heap of swirled buttercream, flat underneath"""
    rng = np.random.default_rng(seed); n = 13
    for i in range(n):
        a = i / (n - 1); r = s * (.34 + .30 * math.sin(math.pi * a) + rng.uniform(-.05, .07)); px = x + s * 1.75 * (a - .5) * 2; py = y + s * .62 * math.sin(math.pi * a) * rng.uniform(.35, 1.0)
        o = ms[i % len(ms)]; place(o, at(px, py, z + .10 * s * (i % 3), rng.uniform(0, 6)) @ Matrix.Scale(r / .4, 4))
    for i in range(7): place(ms[i % len(ms)], at(x + s * 1.5 * (i / 6 - .5) * 2, y - .05 * s, z + .22 * s, i * 1.7) @ Matrix.Scale(s * .95, 4))


def swirls(ms_col, n=3): return [hide(rosette(m, .42, seed=i)) for i, m in enumerate(ms_col)] + [hide(kiss(m, .40, .42, seed=i)) for i, m in enumerate(ms_col)]


def biscuit(draw, w, h, cell, ice, x, y, z=0., tilt=0., seed=1, inset=.07, H=.12):
    """iced biscuit laid on the backcloth"""
    n0 = set(bpy.context.scene.objects); zt = cookie(shape(w, h, cell, draw), cell, ice, inset, H, seed, -w / 2, h / 2); bpy.context.view_layer.update()
    for o in set(bpy.context.scene.objects) - n0: o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(tilt, 4, "Z") @ o.matrix_world
    return zt


def starpoly(r, r2, n=5, a0=math.pi / 2): return [(k * math.cos(a0 + i * math.pi / n), k * math.sin(a0 + i * math.pi / n)) for i in range(2 * n) for k in [(r, r2)[i % 2]]]
def star(s, cell=.008): return lambda d, q: d.polygon([q(x, y + s) for x, y in starpoly(s * .96, s * .50)], fill=255)


BW, BH = 5.8, 5.4
def back(name, k, spp): shot("back_" + name, -BW, BW, 0, BH, 100 * k, spp, elev=90)


def back_birthday(k, spp):
    """apricot and butter fondant in rays, with a string of iced pennants"""
    flatlight(.66, (1, .90, .74), 3.5); X, Y = grid(-BW, BW, 0, BH, .011); a, r = polar(X, Y, 0, .55); n = 26; p = a / (2 * np.pi) * n; f = np.abs(np.sin(np.pi * p)); w = np.clip(r * 2 * np.pi / n, .05, 1.2); H = .30 * w * f ** .5 + .006 * nz(X.shape, 14, 2) + .012 * np.sin(r * 9 + 2 * nz(X.shape, 5, 4)) * f
    odd = (np.floor(p) % 2) > .5; C = np.where(odd[..., None], mix("#ef8f45", "#e2703a", r / 7), mix("#ffe3a6", "#fbd088", r / 7)); field(H, .011, vmat(.45, bump=.05, bscale=4), -BW, BH, colors=C)
    b = hide(ball(M["gold"], .05, 18))
    for i in range(n // 2 + 1):
        th = i * 2 * np.pi / n
        for q in np.arange(1.2, 7.5, .24): x, y = q * math.cos(th), .55 + q * math.sin(th); abs(x) < BW and y < BH and place(b, at(x, y, .02))
    cols = ["#b0122f", "#fbf0dc", "#93b065", "#fbf0dc", "#5a2a18", "#ffd676"]
    def flag(d, q): d.polygon([q(-.30, .74), q(.30, .74), q(0, .06)], fill=255)
    for s, y0, dr in ((0, 4.75, .75), (1, 4.05, .9)):
        for side in (-1, 1):
            t = np.linspace(0, 1, 9)[:-1] + 1 / 16; x0, x1 = (side * 6.1, side * .0) if s == 0 else (side * 6.1, side * 2.9)
            u = np.linspace(0, 1, 160); yy = lambda u: y0 + (.35 if s == 0 else .2) - dr * 4 * u * (1 - u) * (1 if s == 0 else .8); sweep(np.c_[x0 + (x1 - x0) * u, yy(u), .30 + 0 * u], .035, 5, .4, twist=40, m=M["iv"], name="string")
            for i, q in enumerate(t if s == 0 else t[::2]): a_ = math.atan2(yy(q + .01) - yy(q - .01), (x1 - x0) * .02) + (math.pi if side > 0 else 0); biscuit(flag, .66, .80, .008, ic(cols[(i + (side > 0) * 3 + s) % 6]), x0 + (x1 - x0) * q, yy(q) - .36, .22, a_ if abs(a_) < 1.2 else a_ - math.pi, seed=i, inset=.05, H=.09)
    back("birthday", k, spp)


def back_christening(k, spp):
    """morning sky in palette-knife icing, buttercream clouds, a gilded sun"""
    flatlight(.70, (1, .97, .92), 3.1, .36); X, Y = grid(-BW, BW, 0, BH, .011); n = nz(X.shape, 7, 3, (2.2, .45)); n2 = nz(X.shape, 26, 5, (2.6, .35)); H = .035 * n + .016 * n2 - .02 * np.abs(nz(X.shape, 10, 8, (2.2, .4))); field(H, .011, vmat(.42), -BW, BH, colors=mix("#fbe9c8", "#8fbcdb", (Y - .7) / 3.6 + .06 * n))
    def sun(d, q): d.polygon([q(x, y + 1.5) for x, y in starpoly(1.44, 1.10, 14)], fill=255)
    biscuit(sun, 3, 3, .010, ic("#ffdf8e"), 0, 3.05, .05, 0, 4, .20, .14); ro = hide(shell(M["gold"], L=.20, R=.08))
    for i in range(30): a = i / 30 * 2 * np.pi; place(ro, at(.80 * math.cos(a), 3.05 + .80 * math.sin(a), .20, a + math.pi / 2))
    for i in range(14): a = i / 14 * 2 * np.pi + np.pi / 2; [place(hide(ball(M["gold"], .035, 14)), at(q * math.cos(a), 3.05 + q * math.sin(a), .22)) for q in (.98, 1.08, 1.18)]
    w = swirls([ic("#fffaf0"), ic("#fdf4e6"), ic("#f1f3f4")]); pk = swirls([ic("#fdf1ea"), ic("#f8e6dc")])
    for x, y, s, m, sd in ((-4.4, 3.9, .75, w, 1), (4.3, 4.2, .8, w, 2), (-2.7, 2.35, .62, pk, 3), (2.9, 2.6, .70, w, 4), (-5.0, 1.7, .9, w, 5), (5.1, 1.75, .85, pk, 6), (0, 1.75, .70, w, 9), (-1.7, 4.75, .45, pk, 7), (2.0, 4.85, .42, w, 8)): cloud(x, y, s, m, sd, .05)
    for i, (x, y, s) in enumerate(((-3.4, 4.9, .22), (3.0, 3.75, .20), (-1.9, 3.5, .17), (5.1, 3.2, .2), (-5.2, 2.9, .18), (1.75, 4.2, .15))): biscuit(star(s), 2 * s, 2 * s, .006, ic("#ffe9b0"), x, y, .06, i * .4, i, .035, .07)
    back("christening", k, spp)


def back_wedding(k, spp):
    """a rose arch at dusk, on a trellis of piped lines"""
    flatlight(.60, (1, .86, .84), 3.2, .30); X, Y = grid(-BW, BW, 0, BH, .011); n = nz(X.shape, 6, 3, (1.8, .5)); field(.03 * n + .008 * nz(X.shape, 40, 5, (2.4, .35)), .011, vmat(.45), -BW, BH, colors=np.where((Y < 2.6)[..., None], mix("#f6c9a8", "#c9809a", (Y - .6) / 2), mix("#c9809a", "#6f4a7c", (Y - 2.6) / 2.8)))
    iv = ic("#f6dfd6")
    for s in (-1, 1):
        for i in range(-10, 14):
            t = np.linspace(0, 1, 60); p = np.c_[i * .62 + s * (t * 6 - 3), t * 6 - .2, .03 + .028 * (s > 0) + 0 * t]; k_ = (np.abs(p[:, 0]) < 6) & ((p[:, 0] / 2.72) ** 2 + ((p[:, 1] - 1.0) / 3.35) ** 2 > 1); g = np.where(k_)[0]
            if len(g) < 4: continue
            for run in np.split(g, np.where(np.diff(g) > 1)[0] + 1):
                if len(run) > 3: sweep(p[run], .040, 5, .35, m=iv, name="net")
    be = hide(ball(M["gold"], .045, 16)); R = [rose([ic(a), ic(b), ic(c), ic(d)], .46, i) for i, (a, b, c, d) in enumerate((("#8f1f45", "#b03a63", "#cd6388", "#e39ab0"), ("#d9809c", "#e6a4b8", "#f0c6cf", "#f8e2df"), ("#fbf0dc",) * 4, ("#e08b6d", "#eaa98c", "#f3c6ae", "#f9e0d0")))]; lv = leaf(ic("#6f8f56"), .42); rng = np.random.default_rng(4)
    for i in range(46):
        a = math.pi * (-.06 + 1.12 * (i + .5) / 46); j = rng.normal(0, .13); x, y = (2.75 + j) * math.cos(a), 1.0 + (3.38 + j) * math.sin(a); s = rng.uniform(.75, 1.15)
        place(R[i * 7 % 4], at(x, y, .10 + .1 * rng.random(), i, rng.uniform(-.3, .3)) @ Matrix.Scale(s, 4)); [place(lv, at(x + .1 * math.cos(q), y + .1 * math.sin(q), .06, q) @ Matrix.Scale(1.1, 4)) for q in (a + 1.2 + rng.normal(0, .5), a - 1.6 + rng.normal(0, .5))]
    for x in np.linspace(-1.9, 1.9, 11):
        top = 1.0 + 3.3 * math.sqrt(1 - (x / 2.75) ** 2); l = .55 + .5 * abs(math.sin(x * 4))
        for q in np.arange(.2, l, .085): place(be if round(q * 100) % 3 else be, at(x, top - q, .08))
        place(R[2], at(x, top - l - .08, .10, x) @ Matrix.Scale(.36, 4))
    for i in range(26): x = rng.uniform(3.2, 5.7) * (1 if i % 2 else -1); y = .9 + rng.random() ** 1.6 * 3.6; place(R[i % 4], at(x, y, .1, i) @ Matrix.Scale(rng.uniform(.5, .9), 4)); place(lv, at(x, y, .06, i)); place(lv, at(x, y, .06, i + 2.6))
    back("wedding", k, spp)


def back_shower(k, spp):
    """blueberry night: a moon biscuit, stars on sugar strings, lilac clouds"""
    flatlight(.58, (.92, .92, 1), 2.9, .30); X, Y = grid(-BW, BW, 0, BH, .011); n = nz(X.shape, 6, 3, (1.6, .6)); a, r = polar(X, Y, 0, 3.0); sw = .5 + .5 * np.sin(r * 7 + 1.2 * n); field(.03 * n + .030 * sw, .011, vmat(.38), -BW, BH, colors=mix("#7a78c4", "#23285f", r / 4.6 + .05 * n) * (1 - .12 * sw[..., None]))
    def moon(d, q): d.ellipse([*q(-1.45, 3.05), *q(1.45, .15)], fill=255); d.ellipse([*q(-.62, 3.02), *q(1.72, .68)], fill=0)
    biscuit(moon, 3.2, 3.2, .010, ic("#ffe7a8"), .1, 3.15, .08, -.25, 4, .10, .18)
    be = hide(ball(M["pearl"], .030, 14)); gb = hide(ball(M["gold"], .042, 14)); rng = np.random.default_rng(6)
    for i, (x, y, s) in enumerate(((-4.7, 3.5, .34), (-3.5, 2.5, .26), (-2.35, 3.7, .30), (2.4, 3.55, .30), (3.55, 2.55, .34), (4.8, 3.6, .27), (.75, 3.2, .22), (-5.3, 2.3, .2), (5.35, 2.2, .22))):
        for q in np.arange(y + s, BH + .1, .085): place(be, at(x, q, .06))
        biscuit(star(s), 2 * s, 2 * s, .007, ic(("#ffe7a8", "#fbf0dc", "#c9c4ec")[i % 3]), x, y, .10, rng.normal(0, .2), i, .045, .09)
    for i in range(150): x, y = rng.uniform(-BW, BW), rng.uniform(1.3, BH); place(be if i % 3 else gb, at(x, y, .06) @ Matrix.Scale(rng.uniform(.5, 1.1), 4))
    l = swirls([ic("#b9b3e4"), ic("#d3cdf0"), ic("#a19ad6")]); w = swirls([ic("#ece6f6"), ic("#d3cdf0")])
    for x, y, s, m, sd in ((-4.8, 1.55, .95, l, 1), (4.7, 1.5, .95, l, 2), (-2.4, 1.45, .75, w, 3), (2.4, 1.5, .75, w, 4), (0, 1.40, .75, l, 5), (-1.35, 2.25, .42, w, 6), (1.7, 4.6, .42, l, 7)): cloud(x, y, s, m, sd, .05)
    back("shower", k, spp)


# ---------- biscuit scenery ----------
def flat_(name, w, h, base, zones, k, spp, extra=None, cell=None, x=(0, 0)):
    """a big biscuit in several icings, standing up on two rosettes"""
    house(.56); cell = cell or max(w, h) / 1000; n0 = set(bpy.context.scene.objects); z = cookie(shape(w, h, cell, base), cell, None, .1, .16, len(name), -w / 2, h)
    whole = ndi.binary_erosion(shape(w, h, cell, base) > .5, iterations=round(.085 / cell))
    for i, (dr, c) in enumerate(zones):
        m = (shape(w, h, cell, dr) > .5) & whole; H, cut = puff(m.astype(float), cell, .055, .055, 2.2); H = H + .003 * nz(H.shape, 20, i) * cut; field(np.where(cut, z + .0 + H, z - .05), cell, ic(c, rough=.36, bump=.03) if isinstance(c, str) else ic(c[0], rough=.12, coat=.4), -w / 2, h, cut=ndi.binary_dilation(cut))
    if extra: extra(z + .05)
    bpy.context.view_layer.update(); upright([o for o in bpy.context.scene.objects if o not in n0 and not o.hide_render], 5); ki = [hide(kiss(M["iv"], .23, .26, seed=i)) for i in range(3)]
    for i, q in enumerate((-.62, -.36, .36, .62)): place(ki[i % 3], at(q * w * .55, -.18 + .06 * (i % 2), 0, i))
    catcher(); shot("flat_" + name, -w / 2 - .35, w / 2 + .65, -.40, h + .15, 120 * k, spp)


def flat_tent(k, spp):
    w, h = 2.7, 3.5
    def base(d, q): d.polygon([q(-1.28, 1.95), q(0, 3.12), q(1.28, 1.95), q(1.12, 1.55), q(1.12, .04), q(-1.12, .04), q(-1.12, 1.55)], fill=255); d.polygon([q(-.09, 3.0), q(-.09, 3.45), q(.55, 3.27), q(.09, 3.12)], fill=255)
    top = lambda i: lambda d, q: d.polygon([q(0, 3.02), q(-1.2 + i * .48, 1.98), q(-1.2 + (i + .92) * .48, 1.98)], fill=255)
    def scal(i): return lambda d, q: (d.rectangle([*q(-1.2 + i * .48, 1.93), *q(-1.2 + (i + .92) * .48, 1.76)], fill=255), d.ellipse([*q(-1.2 + i * .48, 1.92), *q(-1.2 + (i + .92) * .48, 1.56)], fill=255))
    wall = lambda i: lambda d, q: d.rectangle([*q(-1.02 + i * .34, 1.50), *q(-1.02 + (i + .9) * .34, .10)], fill=255)
    door = lambda d, q: (d.pieslice([*q(-.40, 1.42), *q(.40, .62)], 180, 360, fill=255), d.rectangle([*q(-.40, 1.02), *q(.40, .10)], fill=255))
    nodoor = lambda f: lambda d, q: (f(d, q), d.pieslice([*q(-.46, 1.48), *q(.46, .56)], 180, 360, fill=0), d.rectangle([*q(-.46, 1.02), *q(.46, .0)], fill=0))
    A, B = "#b0122f", "#fbf0dc"; Z = [(top(i), (A, B)[i % 2]) for i in range(5)] + [(scal(i), (B, A)[i % 2]) for i in range(5)] + [(nodoor(wall(i)), (A, B)[i % 2]) for i in range(6)] + [(door, "#3f1c10"), (lambda d, q: d.polygon([q(-.0, 3.38), q(-.0, 3.12), q(.46, 3.26)], fill=255), "#ffcf66")]
    def ex(z): sh = [hide(shell(M["gold"], L=.17, R=.065, seed=i)) for i in range(3)]; path_pipe([(-1.2, 1.955), (1.2, 1.955)], sh, .12, z, False); path_pipe([(-.44, .1), (-.44, 1.02), (-.31, 1.33), (0, 1.46), (.31, 1.33), (.44, 1.02), (.44, .1)], sh, .12, z - .02, False)
    flat_("tent", w, h, base, Z, k, spp, ex)


def flat_balloons(k, spp):
    w, h = 2.5, 3.9; bl = ((-.52, 2.55, .62, "#ef8f45"), (.55, 2.78, .60, "#b0122f"), (.02, 3.18, .60, "#ffcf66"), (.10, 2.10, .52, "#93b065"))
    def base(d, q):
        for x, y, r, c in bl: d.ellipse([*q(x - r, y + r * 1.1), *q(x + r, y - r * 1.1)], fill=255)
        d.polygon([q(-.7, 2.2), q(.8, 2.4), q(.22, .8), q(-.22, .8)], fill=255); d.rounded_rectangle([*q(-.72, 1.02), *q(.72, .04)], 40, fill=255)
    Z = []
    for i, (x, y, r, c) in enumerate(bl):
        def f(d, q, i=i, x=x, y=y, r=r):
            d.ellipse([*q(x - r * .93, y + r * 1.03), *q(x + r * .93, y - r * 1.03)], fill=255)
            for x2, y2, r2, _ in bl[i + 1:]: d.ellipse([*q(x2 - r2 - .02, y2 + r2 * 1.1 + .02), *q(x2 + r2 + .02, y2 - r2 * 1.1 - .02)], fill=0)
        Z.append((f, (c,)))
    Z += [(lambda d, q: d.rectangle([*q(-.62, .94), *q(-.12, .12)], fill=255), "#fbf0dc"), (lambda d, q: d.rectangle([*q(.12, .94), *q(.62, .12)], fill=255), "#fbf0dc"), (lambda d, q: d.rectangle([*q(-.10, .94), *q(.10, .12)], fill=255), "#ef8f45")]
    def ex(z):
        for x, y, r, c in bl[:3]: sweep(spline([(x, y - r * 1.05, z - .02), (x * .5, 1.5, z - .01), (0, 1.0, z)], 60), .022, m=M["iv"], name="string") if abs(x) > .1 else None
        sweep(spline([(.10, 1.55, z), (.04, 1.25, z), (0, 1.0, z)], 40), .022, m=M["iv"], name="string"); place(hide(rosette(M["apr"], .26)), at(0, 1.0, z - .02)); place(hide(ball(M["gold"], .06)), at(0, 1.0, z + .14))
        for x, y, r, c in bl: hl = ball(M["iv"], .10, 20); hl.location = (x - r * .42, y + r * .50, z - .04); hl.scale = (.7, 1.25, .35); hl.rotation_euler = (0, 0, -.5)
    flat_("balloons", w, h, base, Z, k, spp, ex)


def flat_chapel(k, spp):
    w, h = 2.4, 4.1
    def base(d, q): d.polygon([q(-1.1, .04), q(-1.1, 1.75), q(-.55, 2.3), q(-.55, 2.75), q(0, 3.62), q(.55, 2.75), q(.55, 2.3), q(1.1, 1.75), q(1.1, .04)], fill=255); d.rounded_rectangle([*q(-.075, 4.05), *q(.075, 3.4)], 10, fill=255); d.rounded_rectangle([*q(-.24, 3.90), *q(.24, 3.75)], 10, fill=255)
    win = lambda x, y, r, l: lambda d, q: (d.ellipse([*q(x - r, y + r), *q(x + r, y - r)], fill=255), d.rectangle([*q(x - r, y), *q(x + r, y - l)], fill=255))
    def body_(d, q):
        d.polygon([q(-1.0, .1), q(-1.0, 1.70), q(-.46, 2.2), q(-.46, 2.60), q(.46, 2.60), q(.46, 2.2), q(1.0, 1.70), q(1.0, .1)], fill=255)
        for x, y, r, l in ((0, .98, .36, 1), (-.68, 1.12, .19, .5), (.68, 1.12, .19, .5)): d.ellipse([*q(x - r, y + r), *q(x + r, y - r)], fill=0); d.rectangle([*q(x - r, y), *q(x + r, y - l)], fill=0)
        d.ellipse([*q(-.27, 2.25), *q(.27, 1.71)], fill=0)
    Z = [(body_, "#fdf6ea"), (lambda d, q: d.polygon([q(-.50, 2.66), q(0, 3.50), q(.50, 2.66)], fill=255), "#8fbcdb"), (win(0, .98, .30, .84), "#5f3a22"), (win(-.68, 1.12, .14, .46), ("#ffc94f",)), (win(.68, 1.12, .14, .46), ("#ffc94f",)), (lambda d, q: d.ellipse([*q(-.21, 2.19), *q(.21, 1.77)], fill=255), ("#8fbcdb",))]
    def ex(z):
        sh = [hide(shell(M["gold"], L=.15, R=.058, seed=i)) for i in range(3)]; path_pipe([(-1.0, 1.72), (-.48, 2.22)], sh, .11, z, False); path_pipe([(.48, 2.22), (1.0, 1.72)], sh, .11, z, False); path_pipe([(-.46, 2.63), (.46, 2.63)], sh, .11, z, False); a = np.linspace(0, 2 * np.pi, 40)[:-1]; path_pipe(np.c_[.25 * np.cos(a), 1.98 + .25 * np.sin(a)], [hide(ball(M["gold"], .03, 14))], .08, z)
        r = [rose([M["iv"]] * 4, .22, 2), rose([ic("#8fbcdb"), ic("#b9d3e4"), M["iv"], M["iv"]], .20, 3)]; lv = leaf(ic("#9db58c"), .22)
        for i, x in enumerate((-.92, -.62, -.40, .42, .66, .94)): place(r[i % 2], at(x, .20 + .07 * (i % 2), z, i)); place(lv, at(x, .28, z, 1 + i)); place(lv, at(x, .28, z, 2.4 + i))
    flat_("chapel", w, h, base, Z, k, spp, ex)


def flat_cloud(k, spp):
    w, h = 2.6, 3.3
    def base(d, q):
        for x, y, r in ((-.68, 2.15, .50), (-.10, 2.45, .66), (.60, 2.2, .54)): d.ellipse([*q(x - r, y + r), *q(x + r, y - r)], fill=255)
        d.rounded_rectangle([*q(-1.15, 2.2), *q(1.13, 1.66)], 60, fill=255); d.rounded_rectangle([*q(-.10, 1.8), *q(.10, .04)], 10, fill=255); d.rounded_rectangle([*q(-.6, .34), *q(.6, .04)], 40, fill=255)
        for x, y, s in ((-.62, 1.05, .38), (.62, .95, .38)): d.polygon([q(x + a, y + b) for a, b in starpoly(s, s * .55)], fill=255); d.rectangle([*q(x - .05, 1.8), *q(x + .05, y)], fill=255)
    cl = lambda d, q: ([d.ellipse([*q(x - r, y + r), *q(x + r, y - r)], fill=255) for x, y, r in ((-.68, 2.15, .42), (-.10, 2.45, .58), (.60, 2.2, .46))], d.rounded_rectangle([*q(-1.05, 2.15), *q(1.03, 1.74)], 50, fill=255))
    st = lambda x, y: lambda d, q: d.polygon([q(x + a, y + b) for a, b in starpoly(.29, .16)], fill=255)
    def ex(z): m = [hide(rosette(ic(c), .26, seed=i)) for i, c in enumerate(("#fffaf0", "#eaf1f5"))]; [place(m[i % 2], at(x, y, z - .03, i)) for i, (x, y) in enumerate(((-.78, 2.2), (-.42, 2.05), (-.35, 2.55), (.02, 2.2), (.1, 2.72), (.42, 2.4), (.42, 2.0), (.78, 2.15), (-.02, 1.92), (-.8, 1.90), (.82, 1.88)))]; [place(hide(ball(M["gold"], .035, 14)), at(s * .62, y, z)) for s in (-1, 1) for y in np.arange(1.42, 1.75, .09)]
    flat_("cloud", w, h, base, [(cl, "#fdf8ee"), (st(-.62, 1.05), "#ffdf8e"), (st(.62, .95), "#ffdf8e")], k, spp, ex)


def topiary(k, spp):
    """sugar rose tree in a ribbed sponge pot"""
    house(.54); g = [hide(rosette(ic(c), .21, seed=i)) for i, c in enumerate(("#7f9c5c", "#6c8a4a", "#93b065"))]; R = [rose([ic("#a8325c"), ic("#c4557c"), ic("#dc86a2"), ic("#f0c6cf")], .27, 1), rose([M["iv"]] * 4, .25, 2), rose([ic("#d9809c"), ic("#e6a4b8"), ic("#f0c6cf"), M["iv"]], .26, 3)]
    pot = circle(.50); body(pot, 0, .72, ic("#f3e0c4"), .06); border(pot, 0, M["iv"], .24, .10, w=.04); border(pot, .72, M["gold"], .20, .085, w=-.02); swag_ruffles(pot, 6, .62, .16, ic("#d9a0b4"), .14, w=.03, lam=.09); ring(pot, hide(ball(M["gold"], .045)), 6, .62, .08); sweep(np.c_[0 * np.linspace(0, 1, 60), 0 * np.linspace(0, 1, 60), np.linspace(.6, 3.2, 60)], .075, 6, .35, twist=14, m=mat("#5a2f18", rough=.5), name="trunk")
    for cz, r, n in ((1.72, .56, 90), (2.95, .42, 60)):
        ball(ic("#5f7f3a"), r, 40).location = (0, 0, cz)
        for i in range(n):
            y = 1 - 2 * (i + .5) / n; th = i * 2.39996; rr = math.sqrt(1 - y * y); v = Vector((rr * math.cos(th), rr * math.sin(th), y)); m = Matrix.Translation(Vector((0, 0, cz)) + v * r * .97) @ v.to_track_quat("Z", "Y").to_matrix().to_4x4(); place(R[i % 3] if i % 4 == 0 else g[i % 3], m @ Matrix.Scale(.95 if i % 4 else .85, 4))
    catcher(); shot("flat_topiary", -.95, 1.3, -.40, 3.65, 120 * k, spp)


def flat_balloon(k, spp):
    w, h = 2.5, 4.0; cx, cy, r = 0, 2.75, 1.15
    def base(d, q): d.ellipse([*q(-r, cy + r), *q(r, cy - r)], fill=255); d.polygon([q(-.98, 2.2), q(.98, 2.2), q(.36, 1.25), q(-.36, 1.25)], fill=255); d.polygon([q(-.36, 1.3), q(.36, 1.3), q(.32, .5), q(-.32, .5)], fill=255); d.rounded_rectangle([*q(-.42, .95), *q(.42, .30)], 30, fill=255); d.ellipse([*q(-1.0, .62), *q(-.1, .02)], fill=255); d.ellipse([*q(.1, .62), *q(1.0, .02)], fill=255); d.rectangle([*q(-.8, .3), *q(.8, .04)], fill=255)
    env = lambda d, q: (d.ellipse([*q(-r + .09, cy + r - .09), *q(r - .09, cy - r + .09)], fill=255), d.polygon([q(-.92, 2.12), q(.92, 2.12), q(.30, 1.34), q(-.30, 1.34)], fill=255))
    X_ = [-1.2, -.80, -.36, .36, .80, 1.2]
    def gore(i):
        def f(d, q):
            env(d, q); t = np.linspace(0, 1, 40); prof = np.interp(t, [0, .45, 1], [1, 1, .30]); L_ = [(X_[i] * math.sin(np.pi * min(1, .06 + a * .62)) * p * 1.05 + .012, cy + r - a * 2.6) for a, p in zip(t, prof)]; R_ = [(X_[i + 1] * math.sin(np.pi * min(1, .06 + a * .62)) * p * 1.05 - .012, cy + r - a * 2.6) for a, p in zip(t, prof)]
            d.polygon([q(-3, 9), *[q(*p) for p in L_], q(-3, -9)], fill=0); d.polygon([q(3, 9), *[q(*p) for p in R_], q(3, -9)], fill=0)
        return f
    Z = [(gore(i), ("#8c86d0", "#fbf0dc", "#ffdf8e", "#fbf0dc", "#8c86d0")[i]) for i in range(5)] + [(lambda d, q: d.rounded_rectangle([*q(-.34, .88), *q(.34, .40)], 20, fill=255), "#c98a45")]
    def ex(z):
        sh = [hide(shell(M["gold"], L=.15, R=.058, seed=i)) for i in range(3)]; path_pipe([(-.32, 1.31), (.32, 1.31)], sh, .11, z, False); path_pipe([(-.36, .90), (.36, .90)], [hide(shell(M["iv"], L=.17, R=.07))], .12, z, False)
        for s in (-1, 1): sweep(np.array([(s * .27, 1.28, z), (s * .29, 1.1, z), (s * .31, .92, z)]), .022, m=M["iv"], name="string")
        u = np.linspace(-1, 1, 60); 
        for j in range(4): sweep(np.c_[-.92 + (j + .5) * .46 + u * .23, 2.62 + .17 * u ** 2 - .05, z + .02 + 0 * u], .030, 5, .3, m=M["gold"], name="string")
        for j in range(5): place(hide(flower(M["iv"], M["gold"], .10)), at(-.92 + j * .46, 2.76, z))
        cl = [hide(rosette(ic(c), .22, seed=i)) for i, c in enumerate(("#ece6f6", "#c9c4ec"))]; [place(cl[i % 2], at(x, y, z - .02, i)) for i, (x, y) in enumerate(((-.78, .26), (-.5, .38), (-.42, .16), (-.14, .20), (.14, .22), (.42, .38), (.5, .16), (.78, .26)))]
    flat_("airship", w, h, base, Z, k, spp, ex)


def flat_stars(k, spp):
    """a bedside mobile: stars and a small moon on twisted sugar canes"""
    w, h = 2.4, 3.5; S = ((-.62, 1.75, .46), (.10, 2.72, .62), (.76, 1.5, .40))
    def base(d, q):
        for x, y, s in S: d.polygon([q(x + a, y + b) for a, b in starpoly(s, s * .56)], fill=255); d.polygon([q(x - .07, y), q(x + .07, y), q(x * .55 + .07, .3), q(x * .55 - .07, .3)], fill=255)
        for x, r in ((-.6, .36), (0, .42), (.6, .36)): d.ellipse([*q(x - r, .04 + r * 1.5), *q(x + r, .04 - r * .5)], fill=255)
    Z = [((lambda x, y, s: lambda d, q: d.polygon([q(x + a, y + b) for a, b in starpoly(s * .80, s * .43)], fill=255))(*s), c) for s, c in zip(S, ("#c9c4ec", "#ffdf8e", "#fbf0dc"))]
    def ex(z):
        for x, y, s in S:
            for i in range(5): a = math.pi / 2 + i * 2 * math.pi / 5; place(hide(ball(M["gold"], .035, 14)), at(x + s * .50 * math.cos(a), y + s * .50 * math.sin(a), z))
        cl = [hide(rosette(ic(c), .26, seed=i)) for i, c in enumerate(("#ece6f6", "#c9c4ec", "#b9b3e4"))]; [place(cl[i % 3], at(x, y, z - .05, i)) for i, (x, y) in enumerate(((-.72, .22), (-.42, .42), (-.36, .16), (0, .52), (.02, .20), (.38, .42), (.36, .15), (.72, .22)))]
    flat_("stars", w, h, base, Z, k, spp, ex)


# ---------- frame, plaques ----------
FR = dict(w=3.0, h=3.85, win=2.02, wy=2.15)
def frame(k, spp):
    """gilded biscuit picture frame, hung on two ropes of pulled sugar"""
    house(.56); w, h = FR["w"], FR["h"]; cell = .0075; n0 = set(bpy.context.scene.objects)
    def f(d, q): d.rounded_rectangle([*q(-w / 2 + .10, h - .42), *q(w / 2 - .10, .14)], 60, fill=255); d.ellipse([*q(-.72, h - .02), *q(.72, h - 1.2)], fill=255); [d.ellipse([*q(x - .26, y + .26), *q(x + .26, y - .26)], fill=255) for x in (-w / 2 + .30, w / 2 - .30) for y in (.34, h - .62)]; d.ellipse([*q(-.9, .8), *q(.9, .06)], fill=255)
    z = cookie(shape(w, h, cell, f), cell, M["gbis"], .10, .17, 3, -w / 2, h); W = FR["win"]; e = W + .22; m, y0 = .06, FR["wy"]
    np_ = shape(2.3, .62, cell, lambda d, q: d.rounded_rectangle([*q(-1.1, .58), *q(1.1, .04)], 50, fill=255)); H, c = puff(np_, cell, .07, .07, 1.5); field(H + z - .02, cell, M["iv"], -1.15, .785, cut=ndi.binary_dilation(c))   # name plate
    # smooth ivory bed for the picture, then two borders round it
    bed = shape(W + .40, W + .40, cell, lambda d, q: d.rounded_rectangle([*q(-W / 2 - .17, W + .37), *q(W / 2 + .17, .03)], 40, fill=255)); H, c = puff(bed, cell, .08, .08, 1.5); field(H + z - .03, cell, M["iv"], -(W + .40) / 2, y0 + (W + .40) / 2, cut=ndi.binary_dilation(c))
    sh = [hide(shell(M["iv"], L=.24, R=.10, seed=i)) for i in range(4)]; sm = [hide(shell(M["pisl"], L=.15, R=.06, seed=i)) for i in range(3)]; path_pipe(rrect(W + .34, W + .34, .10, y0), sh, .175, z + .0); path_pipe(rrect(W + .11, W + .11, .06, y0), sm, .108, z + .02)
    place(rose([ic("#a8325c"), ic("#c4557c"), ic("#dc86a2"), ic("#f0c6cf")], .33, 1), at(0, h - .34, z)); lv = leaf(M["deepg"], .36); [place(lv, at(s * .12, h - .36, z - .02, a)) for s, a in ((1, -.15), (-1, math.pi + .15), (1, .65), (-1, math.pi - .65))]
    sc = [scroll(M["iv"], .55, s) for s in (-1, 1)]; [place(sc[i], at(s * .56, h - .52, z, s * .5)) for i, s in enumerate((-1, 1))]; ro = hide(rosette(M["iv"], .20)); [place(ro, at(x, y, z - .02)) for x in (-w / 2 + .30, w / 2 - .30) for y in (.34, h - .62)]; [place(hide(ball(M["cherry"], .065, 24)), at(x, y, z + .14)) for x in (-w / 2 + .30, w / 2 - .30) for y in (.34, h - .62)]
    bpy.context.view_layer.update(); upright([o for o in bpy.context.scene.objects if o not in n0 and not o.hide_render], 0)
    for s in (-1, 1): q = np.linspace(0, 1, 500); a = 2 * np.pi * 26 * q; [sweep(np.c_[s * 1.2 + .038 * np.cos(a + p), -.12 + .038 * np.sin(a + p), 3.05 + 4.9 * q], .042, 5, .4, m=M[m_], name="rope") for p, m_ in ((0, "iv"), (np.pi, "pisl"))]
    shot("ropes", -1.65, 1.65, 3.6, 4.6, 130 * k, spp, elev=0); [setattr(o, "hide_render", True) for o in bpy.context.scene.objects if o.name.startswith("rope")]
    shot("frame", -1.65, 1.65, -.05, 3.95, 150 * k, spp, elev=0)


SIGNS = dict(birthday=("Birthday cakes", "#9c0f25"), christening=("Christening cakes", "#2c587a"), wedding=("Wedding cakes", "#7a2549"), shower=("Baby shower cakes", "#3b3a86"), other=("Celebration cakes", "#4c6a28"))
def title(occ, k, spp):
    """title plaque that hangs in front of the shut curtain"""
    house(.58); w, h = 6.2, 2.3; cell = .0125; t, c = SIGNS[occ]
    def f(d, q): d.rounded_rectangle([*q(-w / 2 + .30, h - .26), *q(w / 2 - .30, .26)], 60, fill=255); d.ellipse([*q(-1.7, h - .10), *q(1.7, .10)], fill=255); [d.ellipse([*q(x - .52, 1.67), *q(x + .52, .63)], fill=255) for x in (-w / 2 + .56, w / 2 - .56)]
    n0 = set(bpy.context.scene.objects); z = cookie(shape(w, h, cell, f), cell, M["iv"], .20, .20, 5, -w / 2, h); o = text_puff(t, SW, 4.6 if len(t) < 16 else 4.9, ic(c, rough=.16), .10, 1100); o.location = (0, h / 2 - .02, z)
    d = shape(w, h, cell, f); g = [hide(shell(M["gold"], L=.17, R=.066, seed=i)) for i in range(3)]; from PIL import Image as I_
    D = ndi.distance_transform_edt(d > .5) * cell; ang = np.linspace(0, 2 * np.pi, 900, endpoint=False); H_, W_ = D.shape; pts = []
    for a in ang:
        r = np.arange(0, 3.4, cell / 2); px = (r * math.cos(a) + w / 2) / cell; py = (h / 2 - r * math.sin(a)) / cell; ok = (px >= 0) & (px < W_) & (py >= 0) & (py < H_); v = D[py[ok].astype(int), px[ok].astype(int)]; i = np.where(v > .33)[0]; pts.append((r[i[-1]] * math.cos(a), h / 2 + r[i[-1]] * math.sin(a)))
    P = ndi.gaussian_filter1d(np.array(pts), 9, axis=0, mode="wrap"); path_pipe(P, g, .125, z)
    r = [rose([ic("#a8325c"), ic("#c4557c"), ic("#dc86a2"), ic("#f0c6cf")], .26, 1), rose([M["iv"]] * 4, .24, 2)]; lv = leaf(M["deepg"], .28)
    for s in (-1, 1): place(r[0], at(s * 2.62, h / 2 + .06, z, s)); place(r[1], at(s * 2.56, h / 2 - .24, z, s)); [place(lv, at(s * 2.62, h / 2, z - .03, a)) for a in (1.6, 2.6, -1.8, .4)]
    bpy.context.view_layer.update(); upright([o for o in bpy.context.scene.objects if o not in n0 and not o.hide_render], 0); shot("title_" + occ, -3.15, 3.15, -.05, 2.35, 120 * k, spp, elev=0)


def logo(k, spp):
    """the name of the house on a gilded biscuit, for the middle of the arch"""
    house(.58); w, h = 4.3, 1.62; cell = .0085
    def f(d, q): d.rounded_rectangle([*q(-w / 2 + .32, h - .22), *q(w / 2 - .32, .22)], 60, fill=255); d.ellipse([*q(-1.35, h - .08), *q(1.35, .08)], fill=255); [d.ellipse([*q(x - .40, 1.21), *q(x + .40, .41)], fill=255) for x in (-w / 2 + .42, w / 2 - .42)]
    n0 = set(bpy.context.scene.objects); z = cookie(shape(w, h, cell, f), cell, M["gbis"], .06, .18, 5, -w / 2, h); a = ndi.binary_erosion(shape(w, h, cell, f) > .5, iterations=round(.17 / cell)); H, c = puff(a.astype(float), cell, .07, .08, 2.2); field(np.where(c, z - .02 + H, z - .08), cell, mat("#4a2012", rough=.12, sss=.05, coat=.6), -w / 2, h, cut=ndi.binary_dilation(c))
    o = text_puff("Crafty Cakes", SW, 3.02, ic("#fdf1da", rough=.3), .08, 1100); o.location = (0, h / 2 - .02, z + .05); [place(hide(rosette(M["iv"], .17)), at(s * 1.77, h / 2, z)) or place(hide(ball(M["cherry"], .07, 24)), at(s * 1.77, h / 2, z + .14)) for s in (-1, 1)]
    bpy.context.view_layer.update(); upright([o for o in bpy.context.scene.objects if o not in n0 and not o.hide_render], 0); c_ = catcher(True, .02); shot("logo", -2.3, 2.3, -.14, 1.72, 150 * k, spp, elev=0)


# ---------- controls, from straight above ----------
def controls(k, spp):
    flatlight(.80); cell = .009; cr, ch, pi = ic("#fdf1de", bump=.03), mat("#43200f", rough=.13, sss=.05, scale=.03, coat=.6), ic("#a9c47a", bump=.03); choc = ic("#4a2314", rough=.22, bump=.02)
    def ticket(w, h): return shape(w, h, cell, lambda d, q: (d.rounded_rectangle([*q(-w / 2 + .03, h - .03), *q(w / 2 - .03, .03)], 14 / .5 * .9, fill=255), [d.ellipse([*q(x - .13, h / 2 + .13), *q(x + .13, h / 2 - .13)], fill=0) for x in (-w / 2, w / 2)]))
    def tick(ice, seed): return lambda: cookie(ticket(2.6, .86), cell, ice, .085, .13, seed, -1.3, .43)
    moved(-3.1, 2.0, tick(cr, 1)); moved(0, 2.0, tick(ch, 4)); moved(3.1, 2.0, tick(pi, 6))
    def well():
        w, h = 2.6, .86; a = shape(w, h, cell, lambda d, q: d.rounded_rectangle([*q(-w / 2 + .03, h - .03), *q(w / 2 - .03, .03)], 40, fill=255)); H1, c = puff(a, cell, .09, .10, 1.5); d = ndi.distance_transform_edt(a > .5) * cell; e = np.clip((d - .13) / .05, 0, 1); H1 = H1 - .075 * e * e * (3 - 2 * e); field(H1, cell, ic("#fff6e6", bump=.02), -w / 2, h / 2, cut=ndi.binary_dilation(c))
    moved(-3.1, .85, well)
    def disc(draw):
        def f():
            w = 1.02; z = cookie(shape(w, w, cell, lambda d, q: [d.ellipse([*q(.405 * math.cos(i * math.pi / 8) - .085, .51 + .405 * math.sin(i * math.pi / 8) + .085), *q(.405 * math.cos(i * math.pi / 8) + .085, .51 + .405 * math.sin(i * math.pi / 8) - .085)], fill=255) for i in range(16)] + [d.ellipse([*q(-.44, .95), *q(.44, .07)], fill=255)]), cell, None, .10, .13, 8, -w / 2, w / 2)
            a = shape(w, w, cell, lambda d, q: d.ellipse([*q(-.36, .87), *q(.36, .15)], fill=255)); H, c = puff(a, cell, .07, .07, 2); field(H + z - .02, cell, ch, -w / 2, w / 2, cut=ndi.binary_dilation(c))
            for p in draw: sweep(spline(p, 60), .044 * np.clip(np.sin(np.linspace(0, np.pi, 60)) * 4 + .45, 0, 1), m=cr, name="line").location = (0, 0, z + .06)
        return f
    moved(-1.0, .85, disc([[(.09, .20, 0), (-.05, .05, 0), (-.11, 0, 0), (-.05, -.05, 0), (.09, -.20, 0)]])); moved(.2, .85, disc([[(-.09, .20, 0), (.05, .05, 0), (.11, 0, 0), (.05, -.05, 0), (-.09, -.20, 0)]]))
    place(hide(cherry(M["cherry"], M["stem"], .20)), at(2.45, .85, 0, .5, -.9)); place(hide(ball(M["gold"], .13, 32)), at(3.15, .85, 0)); moved(3.95, .85, lambda: rosette(M["iv"], .30)); moved(1.4, .85, lambda: rosette(ic("#c4557c"), .30))
    for t, w, x, m in (("The stage", 1.75, -3.2, choc), ("Gallery", 1.36, -1.2, choc), ("Order a cake", 2.36, 1.1, choc)): o = text_puff(t, SW, w, m, .06); o.location = (x, -.35, 0)
    catcher(); shot("controls", -4.5, 4.5, -.85, 2.55, 180 * k, spp, elev=90)


def wafer(k, spp):
    """programme: a wafer with its waffle showing all round a sheet of royal icing; cut into nine for any size"""
    flatlight(.78); s = 4.8; cell = .012; a = shape(s, s, cell, lambda d, q: d.rounded_rectangle([*q(-s / 2 + .10, s - .10), *q(s / 2 - .10, .10)], 14, fill=255)); H, c = puff(a, cell, .05, .10, 1.2); X, Y = grid(-s / 2, s / 2, -s / 2, s / 2, cell); p = .20; g = np.minimum(np.abs((X / p) % 1 - .5), np.abs((Y / p) % 1 - .5)); rid = np.clip((g - .05) / .12, 0, 1); rid = 1 - np.clip((np.minimum(np.abs((X / p + .5) % 1 - .5), np.abs((Y / p + .5) % 1 - .5)) - .08) / .14, 0, 1)
    d = ndi.distance_transform_edt(a > .5) * cell; H = H + .045 * rid * (d > .10) + .004 * nz(H.shape, 60, 3); col = mix("#c98a45", "#eebd77", .25 + .65 * rid + .12 * nz(H.shape, 30, 6)); field(H, cell, vmat(.7, bump=.25, bscale=40), -s / 2, s / 2, cut=ndi.binary_dilation(c), colors=col)
    b = shape(s, s, cell, lambda d, q: d.rounded_rectangle([*q(-s / 2 + .52, s - .52), *q(s / 2 - .52, .52)], 22, fill=255)); H2, c2 = puff(b, cell, .10, .10, 1.8, 2.2); field(np.where(c2, .10 + H2 + .0012 * nz(H.shape, 5, 3), 0), cell, ic("#fdf3e1", bump=.02), -s / 2, s / 2, cut=ndi.binary_dilation(c2))
    be = [hide(shell(M["iv"], L=.17, R=.07, seed=i)) for i in range(3)]; e = s / 2 - .56
    for r in range(4):
        R_ = Matrix.Rotation(r * math.pi / 2, 4, "Z")
        for i in range(28): place(be[i % 3], R_ @ at((i + .5) / 28 * 3.5 - 1.75, e, .16))
        place(hide(rosette(M["iv"], .20, seed=r)), R_ @ at(e - .02, e - .02, .13)); place(hide(ball(M["gold"], .055, 24)), R_ @ at(e - .02, e - .02, .26))
    catcher(); shot("wafer", -2.4, 2.4, -2.4, 2.4, 130 * k, spp, elev=90)


def frontlogo(k, spp): logo(k, spp)
