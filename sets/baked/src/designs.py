"""The cakes. Each entry returns tiers plus a decorate(roots) function."""
from cake import *
FLAT = lambda T, c: np.broadcast_to(rgb(c), T.shape + (3,))
P = lambda T, *p: np.broadcast_to(np.array(p, float), T.shape + (3,))


def flutes(n, twist, amp, c0, c1):
    def f(T, Z, R, H):
        q = n * T / 2 + twist * Z / H * n / 2 + .5 * np.sin(Z / H * np.pi * 2)
        rib = np.abs(np.cos(q)) ** .8
        c = mix(FLAT(T, c0), rgb(c1), step(0, 1, rib))
        return amp * (rib - .75), c, P(T, .24, .35, .5)
    return f


def marble(c0, c1, c2, seed=0):
    """mirror glaze poured in three colours"""
    N = 512; a, b, c, d = (noise(N, k, seed + i, N, (1, .7)) for i, k in enumerate((2, 2.5, 5, 14)))
    S = lambda F, x, y: ndi.map_coordinates(F, [(y % 1) * N, (x % 1) * N], order=1, mode="grid-wrap")
    def look(x, y, sl=2):
        g = 1.25 * S(a, x, y) + .55 * S(c, x + .05 * S(b, x, y), y) + .10 * S(d, x, y)
        q = np.sin(TAU * (sl * x + 2.6 * y) + 2.1 * g); q2 = np.sin(TAU * (sl * x + 5 * y) + 3.0 * g + 1)
        w = .10 + .16 * np.clip(S(b, y, x) + .5, 0, 2)
        vein = np.where(q > 0, 1, .0) * step(1 - w * 1.1, 1 - w * .35, q) + .55 * step(.93, .995, q2) * step(-.4, .4, q)
        return np.clip(vein, 0, 1), step(.15, -.95, q)
    def f(T, Z, R, H):
        vein, pool = look(T / TAU, Z * .16)
        col = mix(mix(FLAT(T, c0), rgb(c2), pool), rgb(c1), np.clip(vein, 0, 1))
        return .002 * np.sin(T * 5 + Z * 3), col, P(T, .05, 1, .3)
    def top(r, T):
        vein, pool = look(.5 + r * np.cos(T) * .16, .5 + r * np.sin(T) * .16, 1)
        return mix(mix(FLAT(T, c0), rgb(c2), pool), rgb(c1), np.clip(vein, 0, 1)), P(T, .05, 1, .3)
    return f, top


def pearls(ro, R, z, r, m, a0, a1, n=None, bump=None):
    b = ball(r, m, 24); b.location = (0, 0, -9)
    n = n or int(TAU * R / (2 * r)); s = TAU / n
    for i in range(n):
        a = a0 + (i + .5) * s; k = "slice" if a < a1 else "rest"
        for p in (k, "whole"): put(inst(b, (R * math.cos(a), R * math.sin(a), z)), ro[p])


def spheres(ro, items, a0, a1):
    """items: (azimuth deg, radius from axis, z of support, size, material)"""
    lib = {}
    for az, d, z, s, m in items:
        a = rad(az)
        if m.name not in lib: lib[m.name] = ball(1, m, 64); lib[m.name].location = (0, 0, -99)
        k = "slice" if a0 < (a - a0) % TAU + a0 < a1 else "rest"
        for p in (k, "whole"): put(inst(lib[m.name], (d * math.cos(a), d * math.sin(a), z + s), 0, s), ro[p])


def hero(a0, a1):
    glaze_, top = marble("#b00a3c", "#ffe3e4", "#5e0424", 4)
    A = dict(z=0, R=1.25, H=1.25, ext=flutes(30, .62, .075, "#efd9d2", "#fffaf6"), nt=2600, nz=300, round=.10, skincol="#fff8f2",
             layers=[("sponge", "gold", .27), ("jam", "#a00526", .035), ("straw", "#fff6e6", .29), ("sponge", "gold", .24), ("jam", "#a00526", .035), ("cream", "#fff6e6", .06), ("sponge", "gold", .22)])
    B = dict(z=1.25, R=.80, H=1.15, ext=glaze_, topcol=top, round=.13, skincol="#c50f47", skin=.024,
             layers=[("sponge", "choc", .20), ("jam", "#ffab12", .055), ("cream", "#fff3e0", .05), ("sponge", "choc", .19), ("rasp", "#f59ab2", .20), ("sponge", "choc", .19), ("jam", "#ffab12", .05)])

    def deco(ro):
        pearl = mat("#f6e9e2", rough=.16, sss=.3, scale=.03, coat=1); gold = mat("#d99a3a", rough=.22, sss=0); gold.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1
        rasp = candy("#b3093d"); choc = candy("#2a0d08"); yolk = candy("#ffae0a"); pink = candy("#ff8fae"); milk = candy("#fff4ec")
        for m, n in ((pearl, "pearl"), (gold, "gold"), (rasp, "rasp"), (choc, "choc"), (yolk, "yolk"), (pink, "pink"), (milk, "milk")): m.name = n
        pearls(ro, .835, 1.283, .033, pearl, a0, a1)
        z = 1.25
        it = [(160, 1.01, z, .20, rasp), (183, 1.06, z, .125, yolk), (199, 1.03, z, .165, milk), (215, 1.10, z, .085, gold), (226, 1.03, z, .13, choc), (238, 1.08, z, .07, pink), (247, 1.04, z, .095, rasp),
              (255.5, 1.09, z, .045, gold), (192, .97, z + .27, .085, gold), (172, 1.0, z + .33, .105, pink), (206, .98, z + .28, .055, yolk), (138, 1.03, z, .15, pink), (118, 1.04, z, .18, yolk), (95, 1.05, z, .14, rasp), (70, 1.04, z, .17, milk), (45, 1.05, z, .12, choc), (24, 1.05, z, .15, rasp), (5, 1.08, z, .08, gold), (-8, 1.05, z, .11, pink), (-20, 1.08, z, .06, yolk), (-29, 1.07, z, .035, gold)]
        spheres(ro, it, a0, a1)
        for p in ("rest", "whole"):
            peony(.60, ("#e0386a", "#ff9db4", "#ffd9dc", "#fff1ec"), ro[p], (-.36, .32, 2.44), (rad(8), rad(-10), 0), 5)
            peony(.30, ("#ffb000", "#ffd257", "#fff0bd"), ro[p], (-.60, -.42, 2.33), (rad(38), rad(-44), 1), 8, "#7a2b10")
    return [A, B], deco


# ---------- the catalog ----------
def facets(nt, nz, amp, dark, light, seam, H0, seed=0):
    """cut like a gemstone: a jittered triangle net, flat between its corners"""
    rng = np.random.default_rng(seed); off = rng.uniform(-1, 1, (nz + 2, nt)); tone = rng.random((nz + 2, nt, 2))
    def f(T, Z, R, H):
        v = Z / H * nz; row = np.clip(np.floor(v), 0, nz - 1).astype(int); y = np.clip(v - row, 0, 1); odd = row % 2 == 1
        u = T / TAU * nt; q = np.where(odd, u - .5 + .5 * y, u - .5 * y); i = np.floor(q).astype(int); x = q - i
        lo = lambda k: off[row, (i + k) % nt]; hi = lambda k: off[row + 1, (i + k) % nt]
        up = np.where(odd, x >= y, x <= 1 - y)
        w = np.where(odd, np.where(up, [1 - x, x - y, y], [1 - y, y - x, x]), np.where(up, [1 - y - x, x, y], [1 - y, 1 - x, x + y - 1]))
        h = np.where(odd, np.where(up, [lo(0), lo(1), hi(1)], [lo(0), hi(0), hi(1)]), np.where(up, [lo(0), lo(1), hi(0)], [lo(1), hi(0), hi(1)]))
        d = (w * h).sum(0); e = w.min(0); t = np.where(up, tone[row, i % nt, 0], tone[row, i % nt, 1])
        g = step(.035, .02, e)
        c = mix(mix(FLAT(T, dark), rgb(light), t ** 2), rgb(seam), g)
        return amp * d - .006 * g, c, mixp(P(T, .16, .9, .1), (.25, .3, 0), g)
    return f


def mixp(a, b, t): return a + (np.array(b, float) - a) * t[..., None]


def ruffles(rows, amp, c0, c1, c2, seed=0):
    ph = np.random.default_rng(seed).uniform(0, TAU, (rows + 3, 4))
    def f(T, Z, R, H):
        z = Z / H * rows; d = 0 * T; s0 = 0 * T
        wave = .16 * np.sin(T * 5 + 1.0) + .10 * np.sin(T * 13 + 2) + .16 * np.sin(T * 31 + 2.2 * np.sin(T * 4))
        k = np.floor(z + wave * .55).astype(int); s = z + wave * .55 - k; k = np.clip(k, 0, rows + 1)
        p = ph[k]
        w = np.sin(T * 34 + p[..., 0] + 1.1 * np.sin(T * 7 + p[..., 1])) + .25 * np.sin(T * 55 + p[..., 2])
        open_ = (1 - s) ** 1.5
        d = amp * open_ * (.78 + .27 * w * step(1, .1, s)) * step(0, .05, s)
        c = mix(FLAT(T, c0), rgb(c1), step(.05, .8, open_)); c = mix(c, rgb(c2), step(.25, 1.05, Z / H) * .85)
        return d - .3 * amp, c, P(T, .42, .12, .55)
    return f


def quilt(nt, nz, amp, c0, c1):
    def f(T, Z, R, H):
        u = T / TAU * nt; v = Z / H * nz
        a, b = u + v / 2 * 1.0, u - v / 2
        p = (np.abs(np.sin(np.pi * a)) * np.abs(np.sin(np.pi * b))) ** .42
        return amp * (p - .6), mix(FLAT(T, c0), rgb(c1), step(0, 1, p)), P(T, .27, .3, .5)
    return f


def scales(nt, nz, amp, cols):
    """overlapping sugar petals, each lifted at its lower lip"""
    rng = np.random.default_rng(3); tone = rng.uniform(-1, 1, (nz + 4, nt))
    def f(T, Z, R, H):
        d = np.full(T.shape, -.02); c = FLAT(T, cols[0]).copy(); done = np.zeros(T.shape, bool)
        for k in range(nz + 2, -1, -1):  # upper rows lie over lower ones
            zc = (k + .35) / nz * H; u = T / TAU * nt + .5 * (k % 2); i = np.floor(u).astype(int) % nt; x = (u % 1 - .5) * 2
            y = (zc - Z) / (H / nz)          # 0 at the row line, grows downward
            lip = 1.30 * np.sqrt(np.clip(1 - (np.abs(x) / 1.0) ** 2.3, 0, 1))
            q = y / (lip + 1e-6); ins = (y > -1.1) & (y < lip) & ~done
            h = amp * (.18 + .82 * np.clip(q, 0, 1) ** 1.6) + .035 * (1 - x ** 2) - .012 * step(.86, 1, q) + .004 * np.cos(x * 16) * np.clip(q, 0, 1)
            t = np.clip(k / nz + .06 * tone[k, i], 0, .999) * (len(cols) - 1); j = t.astype(int)
            C = np.array([rgb(z_) for z_ in cols]); cc = C[j] + (C[np.minimum(j + 1, len(cols) - 1)] - C[j]) * (t - j)[..., None]
            cc = cc * (1 - .25 * step(.35, -.2, q))[..., None]
            d = np.where(ins, h, d); c = np.where(ins[..., None], cc, c); done |= ins
        return d - .03, c, P(T, .30, .35, .55)
    return f


def macaron(col, fill, s=1):
    """shell, frilly foot, ganache, foot, shell; axis is Z, radius 1"""
    m = mat(col, rough=.40, sss=.35, scale=.03, bump=.10, bscale=70); g = glaze(fill)
    n = 260; th = np.linspace(0, TAU, n + 1); N1 = noise(64, 22, 5, n, (1, 1)); e = empty("mac")
    a = np.linspace(0, np.pi / 2, 40); r1 = .95 * np.cos(a) ** .55; z1 = .30 + .36 * np.sin(a) ** 1.15
    t = np.linspace(0, 1, 24); r0 = .93 + .075 * np.sin(np.pi * t) ** .6; z0 = .10 + .20 * t
    rr = np.r_[0, .9, r0, r1]; zz = np.r_[.10, .10, z0, z1]; w = np.r_[0, 0, np.sin(np.pi * t) ** .5, 0 * a]
    wob = np.zeros((len(rr), n)); wob[2:26] = (N1[:24] * .028 + np.abs(noise(24, 10, 8, n)) * -.012); wob = wob * w[:, None]
    wob = np.c_[wob, wob[:, :1]]
    R = rr[:, None] + wob; T = np.broadcast_to(th, R.shape); Z = np.broadcast_to(zz[:, None], R.shape)
    i = np.arange(R.size).reshape(R.shape); f = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    top = mesh("mt", np.stack([R * np.cos(T), R * np.sin(T), Z], -1).reshape(-1, 3), f, m); put(top, e)
    b = inst(top); b.rotation_euler = (np.pi, 0, .7); put(b, e)
    h = np.linspace(-1, 1, 20); q = .82 + .09 * np.sqrt(np.clip(1 - h ** 2, 0, 1)); R = q[:, None] * np.ones(n + 1); Z = (h * .125)[:, None] * np.ones(n + 1); T = np.broadcast_to(th, R.shape)
    i = np.arange(R.size).reshape(R.shape); f = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    put(mesh("mf", np.stack([R * np.cos(T), R * np.sin(T), Z], -1).reshape(-1, 3), f, g), e); e.scale = (s,) * 3
    return e


def metal(c="#dc9c3c", r=.2):
    g = mat(c, rough=r, sss=0); g.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1; g.name = "gold"; return g


def cat(name, a0, a1):
    both = ("rest", "whole")
    if name == "ruby":     # chocolate gemstone, red velvet inside
        t = dict(R=1, H=1.3, ext=facets(14, 5, .085, "#1d0a07", "#45190f", "#e8a840", 1.3, 4), nt=2200, nz=560, round=.05, topcol=lambda r, T: (FLAT(T, "#2a0f0a"), P(T, .12, .9, .1)), skincol="#2a0f0a", butter="#fff3e2", skin=.035, crust=.075,
                 layers=[("sponge", "velvet", .2), ("cream", "#fff3e2", .075)] * 4 + [("sponge", "velvet", .2)])
        def deco(ro):
            g = metal(); ch = candy("#2a0d08"); r = candy("#b3093d"); r.name = "r"; ch.name = "c"
            spheres(ro, [(150, .62, 1.3, .20, r), (192, .72, 1.3, .13, ch), (215, .78, 1.3, .075, g), (112, .72, 1.3, .13, g), (85, .8, 1.3, .08, r)], a0, a1)
            for p in both: peony(.62, ("#ffd9b8", "#fff0e2", "#fffaf4", "#fffdfa"), ro[p], (-.12, .30, 1.36), (rad(16), rad(-6), .4), 11)
        return t, deco, "#e8a01c"
    if name == "silk":     # yolk ruffles, chequerboard inside
        t = dict(R=1, H=1.3, ext=ruffles(10, .13, "#e58a00", "#ffc02e", "#fff0c8"), nt=2600, nz=640, round=.09, skincol="#ffc53a", butter="#fff3df", skin=.03,
                 layers=[("sponge", "choc/vanilla", .27, .215), ("cream", "#fff3df", .03)] * 3 + [("sponge", "choc/vanilla", .27, .215)])
        def deco(ro):
            for p in both:
                peony(.66, ("#ff9d00", "#ffc02e", "#ffe08a", "#fff3cf"), ro[p], (-.10, .34, 1.36), (rad(18), rad(-8), 0), 21, "#5a1d0c")
                peony(.34, ("#ffe9c9", "#fffaf0", "#ffffff", "#ffffff"), ro[p], (-.72, -.18, 1.36), (rad(16), rad(-34), 1), 23)
        return t, deco, "#4a1a10"
    if name == "quilt":    # pistachio cushions, raspberries inside
        t = dict(R=1, H=1.3, ext=quilt(16, 4, .075, "#8fae5c", "#cfe0a2"), nt=2000, nz=420, round=.12, skincol="#c4d894", butter="#fffaf0", skin=.035,
                 layers=[("sponge", "pistachio", .26), ("jam", "#a00526", .03), ("rasp", "#fffaf0", .22), ("sponge", "pistachio", .24), ("jam", "#a00526", .03), ("cream", "#fffaf0", .05), ("sponge", "pistachio", .24)])
        def deco(ro):
            g = metal(); b = ball(.034, g, 24); b.location = (0, 0, -9)
            for j in range(0, 5):
                for i in range(16):
                    a = TAU * (i + .5 * (j % 2)) / 16; z = 1.3 * j / 4
                    if j in (0, 4): continue
                    k = "slice" if a0 < (a - a0) % TAU + a0 < a1 else "rest"
                    for p in (k, "whole"): put(inst(b, (.965 * math.cos(a), .965 * math.sin(a), z)), ro[p])
            rm = mat("#b80a3a", rough=.24, sss=.5, scale=.03, coat=.7); rb = raspberry(.135, rm); rb.location = (0, 0, -9); rng = np.random.default_rng(2)
            for i in range(34):   # a crown of fruit around the rim
                a = a1 + .12 + (TAU - (a1 - a0) - .24) * (i % 20 + .5 * (i // 20)) / 19.5; d = .80 - .20 * (i // 20) + rng.normal(0, .015)
                for p in both: put(inst(rb, (d * math.cos(a), d * math.sin(a), 1.40 + .04 * (i // 20)), tuple(rng.uniform(-.7, .7, 2)) + (rng.uniform(0, 6),)), ro[p])
            for p in both: peony(.44, ("#ff9db4", "#ffd0d8", "#fff0ee", "#ffffff"), ro[p], (-.10, .16, 1.42), (rad(10), 0, 0), 31)
        return t, deco, "#a30d3f"
    if name == "petal":    # sugar petal scales, confetti inside
        t = dict(R=1, H=1.3, ext=scales(18, 7, .085, ["#a3063a", "#d92a62", "#ff7d9e", "#ffc4cd", "#fff1ec"]), nt=2400, nz=640, round=.06, skincol="#ff8fab", butter="#fff6ea", skin=.03,
                 topcol=lambda r, T: (FLAT(T, "#fff1ec"), P(T, .3, .3, .5)),
                 layers=[("sponge", "vanilla+", .28), ("cream", "#ffb3c4", .06)] * 3 + [("sponge", "vanilla+", .28)])
        def deco(ro):
            for p in both:
                for (x, y, z, rx, ry, s, c, f) in ((-.38, .10, 1.56, 78, -20, .29, "#ffb21a", "#7a2b10"), (.06, .42, 1.58, 72, 25, .29, "#d92a62", "#fff1e0"), (-.10, -.0, 0, 0, 0, 0, "", ""), (-.55, .50, 1.55, 80, 60, .27, "#a9bf62", "#a00526")):
                    if s: e = macaron(c, f, s); e.location = (x, y, z); e.rotation_euler = (rad(rx), 0, rad(ry)); e.parent = ro[p]
            m = mat("#f6e9e2", rough=.16, sss=.3, scale=.03, coat=1); g = metal(); m.name = "p"
            y = candy("#ffae0a"); y.name = "y"; k = candy("#ff8fae"); k.name = "k"
            spheres(ro, [(200, .70, 1.3, .12, m), (222, .76, 1.3, .07, g), (178, .82, 1.3, .08, k), (110, .76, 1.3, .12, m), (75, .74, 1.3, .13, y), (50, .8, 1.3, .07, g), (30, .72, 1.3, .10, k), (237, .8, 1.3, .045, y)], a0, a1)
        return t, deco, "#f3e3df"
