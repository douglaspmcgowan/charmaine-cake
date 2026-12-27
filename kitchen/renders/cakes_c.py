"""cakes_c.py: the sculpted cakes, first half."""
from kit import *
from cakes_a import cake, WHITE, BLACK, monogram, pillow, eyes, leaf
from cakes_b import eye5, crown
CAKES = __import__('cakes_a').CAKES
def dome(r, h, z, m, e=2.3, disp=None, base=.0, nu=160, nv=60):       # a rounded, carved shape
    def f(U, W): th = (U - .5) * TAU; t = W * PI / 2; q = r * np.cos(t) ** (2 / e) + (disp(th, W) if disp else 0) * np.cos(t); return q * np.sin(th), -q * np.cos(th), z + h * np.sin(t) ** (2 / e)
    return grid(f, nu, nv, m)
def star6(r):                                                         # a cut snowflake
    P = []
    for i in range(6):
        for q, a in ((.22, -30), (.52, -9), (.60, -20), (.74, -17), (.70, -6), (1, -5), (1, 5), (.70, 6), (.74, 17), (.60, 20), (.52, 9)): b = math.radians(i * 60 + 90 + a); P.append((r * q * math.cos(b), r * q * math.sin(b)))
    return P

@cake('003', el=22, az=0)
def hat():
    w, g = fon(WHITE), gold(); wv = lambda th: .05 * np.sin(th * 5 + 1) + .03 * np.sin(th * 9)
    def brim(U, W): th = U * TAU; q = .9 + 1.05 * W + .045 * np.abs(np.sin(th * 13)) * (W > .97); return q * np.sin(th), -q * np.cos(th), .12 + wv(th) * W ** 1.5 + .012 * np.sin(th * 40 + W * 6) * W
    grid(brim, 420, 40, g, thick=.06); dome(1.27, 1.36, .12, w, 2.35); rope([on(1.31, a, .2) for a in np.linspace(0, TAU, 90, endpoint=False)], .05, g, 3, True)
    prof = lambda t: (1.27 * math.cos(t) ** (2 / 2.35), .12 + 1.36 * math.sin(t) ** (2 / 2.35))
    for j, (t, n) in enumerate(((.18, 17), (.40, 16), (.64, 14), (.90, 11), (1.16, 7), (1.42, 3))):
        (r, z), (r1, z1) = prof(t), prof(t + .01); tilt = PI / 2 - math.atan2(r - r1, z1 - z)
        for i in range(n): a = (i + (j % 2) * .5) / n * TAU; place(cutout([circle(.085)], .035, gold('#8a5a1c')), r, a, z, tilt, 0, .012)
    for x, c in ((-.27, w), (0, g), (.27, w)): put(rose(.22, c), on(1.40, x / 1.2, .24), (.75, 0, x))
    for a in (-1.5, -1.3): put(rose(.2, w), on(1.40, a, .26), (.6, 0, a))

@cake('004', el=80, az=0)
def skull():
    w, k = fon('#faf6ec'), fon(BLACK); board(1.55, '#e9dfcf', True); S = 1.0
    def edge(th): c, s = np.cos(th), np.sin(th); up = np.clip(s, 0, 1); return 1.05 * (1 + .06 * np.cos(2 * th)) * (1 - .075 * np.clip(-s * 3, 0, 1) * np.exp(-((np.abs(c) - .86) / .16) ** 2)) * (1 + .26 * np.abs(s) ** 3) * (1 - .05 * np.clip(-s, 0, 1) * np.abs(c))
    def H(x, y): th = np.arctan2(y, x); q = np.hypot(x, y) / edge(th); h = .62 * np.clip(1 - q ** 5, 0, 1) ** .5; g = lambda a, b, r: np.exp(-(((x - a) ** 2 + (y - b) ** 2) / r ** 2) ** 1.5); return h - .06 * (g(-.40, .12, .26) + g(.40, .12, .26)) - .05 * g(0, -.27, .15) + .05 * g(0, -.72, .4)
    def f(U, W): th = U * TAU; q = (1 - W) * edge(th); x, y = q * np.cos(th), q * np.sin(th); return x, y, H(x * .9999, y * .9999)
    grid(f, 180, 70, w)
    def press(o, x, y, rot=0, lift=.012): o = apply(o); cut_long(o, .06); V = verts(o); c, s = math.cos(rot), math.sin(rot); X = V[:, 0] * c - V[:, 1] * s + x; Y = V[:, 0] * s + V[:, 1] * c + y; set_verts(o, np.stack([X, Y, H(X, Y) + V[:, 2] + lift], -1)); return o
    def line(P, wd=.02, m=k): P = [(x, y, float(H(np.array(x), np.array(y))) + wd * .6) for x, y in P]; tube(P, wd, m, radii=[.4 + .6 * math.sin(max(.05, i / (len(P) - 1)) * PI) ** .5 for i in range(len(P))])
    rd, bl, or_, ye, pu = [fon(c) for c in ('#d92b3a', '#2a9fc4', '#e8842a', '#f2c230', '#7a57b8')]
    for sx, c in ((-1, bl), (1, bl)):
        press(cutout([scallop(.30, 14, .12)], .035, or_), sx * .42, .12); press(cutout([circle(.21)], .03, k), sx * .42, .12, 0, .035); press(cutout([petals5(.18, 6)], .03, c), sx * .42, .12, .2, .06); press(cutout([circle(.06)], .03, or_), sx * .42, .12, 0, .09)
    press(cutout([[(x, -y * 1.0) for x, y in heart(.17)][::-1]], .04, k), 0, -.29); press(cutout([petals5(.33, 6, .55)], .04, rd), 0, .82); press(cutout([circle(.085)], .03, ye), 0, .82, 0, .045)
    press(cutout([rrect(1.02, .38, .16, 0, 0)], .03, fon('#a9682c')), 0, -.74); press(cutout([rrect(.93, .30, .12)], .03, k), 0, -.74, 0, .025)
    for i in range(6):
        for j in range(2): press(cutout([rrect(.132, .125, .035)], .05, w), -.362 + i * .145, -.675 - j * .135, 0, .05)
    for sx in (-1, 1):
        for i in range(8): ball(.022, (sx * (.62 - .012 * i * i * .5), -.22 - i * .085, H(np.array(sx * .6), np.array(-.22 - i * .085)) + .01), k, (1, 1, .6))
        for i in range(9): a = PI * .22 + i / 8 * PI * 1.0 + (PI if sx < 0 else 0) * 0; ball(.018, (.22 * math.cos(a * 1.0) if sx > 0 else -.22 * math.cos(a), -.25 + .24 * math.sin(a) , H(np.array(.1), np.array(-.1)) + .0), k, (1, 1, .6))
        line([(sx * (.86 - x), .55 + y) for x, y in scroll(.15, 1.2, -1)]); line([(sx * (.62 + x), .75 + y) for x, y in scroll(.12, 1.1)]); line([(sx * (.24 + x), 1.05 + y * .7) for x, y in scroll(.13, 1.3)]); line([(sx * (.80 - x), -.18 + y) for x, y in scroll(.11, 1.2, -1)]); line([(sx * (.24 + x), -1.02 + y) for x, y in scroll(.12, 1.3)]); line([(sx * (.42 - x), -1.07 + y * .8) for x, y in scroll(.09, 1.3)])
        press(cutout([petals5(.16)], .03, ye), sx * .83, .42 + .1); press(cutout([petals5(.15)], .03, pu), sx * .88, -.1); press(cutout([petals5(.11)], .03, rd), sx * .16, .42, .3); press(cutout([petals5(.085)], .03, rd), sx * .64, -.0 - .12, .3)
        for a in (-.5, 0, .5): press(cutout([[(-.03, 0), (0, .1), (.03, 0), (0, -.06)]], .025, pu), sx * (.40 + a * .16), .60, -a)
    press(cutout([[(-.055, 0), (0, .11), (.055, 0), (0, -.11)]], .03, bl), 0, .33)
    cs = [rd, bl, ye, or_, pu]
    for i in range(34): a = i * 2.4; q = 1.24 + .24 * ((i * .618) % 1); x, y = q * math.cos(a), q * math.sin(a); abs(math.hypot(x, y) / float(edge(np.array(math.atan2(y, x))))) > 1.12 and lay(cutout([petals5(.085)], .025, cs[i % 5]), (x, y, 0), a)

@cake('005', el=19, az=-14)
def gramophone():
    g = woodgrain('#8a2f1c', '#3c0d0a'); m = mat('wood', img=g); d = mat('wood', '#4a120d'); k, s = mat('gloss', '#121014'), silver(); board(2.1, m=mat('silver', '#c6c9d0')); W, D, H = 2.5, 1.9, 1.0
    slab(W, D, H, .06, m, .04); slab(W + .12, D + .12, .13, .0, d, .03)
    for x0, y0, a, b in ((0, -D / 2 + .05, W, .1), (0, D / 2 - .05, W, .1), (-W / 2 + .05, 0, .1, D), (W / 2 - .05, 0, .1, D)): o = slab(a, b, .16, H + .04, m, .025, n=8); o.location = (x0, y0, 0)
    slab(W - .24, D - .24, .04, H + .05, k, .01); lay(cutout([circle(.66, 80)], .09, mat('silver', '#b9bcc4')), (-.12, .02, H + .13)); rec = [lay(cutout([circle(.63, 80)], .05, k), (-.12, .02, H + .21))]
    for q in np.arange(.26, .62, .035): tube([(-.12 + q * math.cos(a), .02 + q * math.sin(a), H + .249) for a in np.linspace(0, TAU, 70, endpoint=False)], .006, k, True, res=2)
    lay(cutout([circle(.21)], .03, fon('#e8722a')), (-.12, .02, H + .24)); ball(.03, (-.12, .02, H + .29), s); pearls(.655, H + .14, s, .024) and None
    tube([(.82, .45, H + .1), (.82, .45, H + .34), (.75, .3, H + .37), (.42, -.12, H + .33), (.22, -.24, H + .29)], .045, s, kind='NURBS'); ball(.11, (.82, .47, H + .2), s, (1, 1, 1.4)); o = slab(.13, .2, .07, 0, s, .02, n=3); put(o, (.2, -.27, H + .25), (0, 0, -.9))
    lid = [slab(W, .12, 1.75, 0, m, .03)]; n = lid[0]; V = verts(n); l = n.data.uv_layers['UV']; idx = np.empty(len(n.data.loops), np.int32); n.data.loops.foreach_get('vertex_index', idx); l.data.foreach_set('uv', np.stack([V[:, 0] / W + .5, V[:, 2] / 1.75], -1)[idx].astype(np.float32).ravel()); group(lid, (0, D / 2 + .06, H + .06), (-.2, 0, 0))
    for sx in (-1, 1): tube([(sx * (W / 2 - .08), .1, H + .15), (sx * (W / 2 - .08), D / 2 + .16, H + 1.0)], .02, s)
    y = -D / 2 - .01
    for sx in (-1, 1):
        stand(cutout([rrect(.62, .62, .2)], .04, k), (sx * .8, y, .55)); [tube([(sx * .8 - .27 + u - v, y - .035, .55 - .27 + u + v - .0) for u, v in ((a, b), (c, e))], .012, gold('#d8bf7a')) for q in np.linspace(.03, .51, 9) for a, b, c, e in ((q if q < .27 else .27 + (q - .27), 0, 0, 0),) if False]
        for i in range(-4, 5):
            for t in (-1, 1): L = .29 - abs(i) * .012; c = i * .075; P = [(x, t * (x - c)) for x in np.linspace(-.29, .29, 30) if abs(t * (x - c)) < .29]; len(P) > 1 and tube([(sx * .8 + p[0], y - .03, .55 + p[1]) for p in (P[0], P[-1])], .013, gold('#e0c47c'))
    stand(cutout([rrect(.66, .74, .1)], .06, s), (0, y, .56)); stand(cutout([rrect(.5, .24, .04)], .04, mat('gloss', '#bfe8f5', glow=.5)), (0, y - .035, .72)); [stand(cutout([circle(.075)], .1, k), (sx * .2, y - .05, .4)) for sx in (-1, 1)]; [ball(.022, (x, y - .05, .4), k) for x in (-.07, 0, .07)]

@cake('006', el=20)
def baseball():
    b, w, o = fon('#2338a0'), fon('#fbf5ea'), fon('#ee6a24'); lay(cutout([circle(1.8)], .08, w), (0, 0, -.04), 0, 0)
    for i in range(56): a = i / 56 * TAU; tube([on(1.2, a, .012), on(1.79, a, .012)], .016, b)
    tier(1.22, 1.35, 0, b, .12); wrap(cutout([circle(.45), circle(.41)], .04, o), 1.225, 0, .66); wrap(cutout([circle(.41)], .02, w), 1.225, 0, .66)
    sky = [(-.38, -.05)] + [(x, y) for x0, h, w_ in ((-.36, .08, .07), (-.28, .16, .07), (-.2, .12, .06), (-.13, .24, .07), (-.05, .19, .08), (.04, .29, .06), (.11, .15, .07), (.19, .21, .07), (.27, .12, .1)) for x, y in ((x0, h), (x0 + w_, h))] + [(.38, -.05)]; wrap(cutout([sky], .015, b, .004), 1.245, 0, .66); [tube([on(1.262, x / 1.24, .66 - .27 + .1 * math.sin(abs(x) * 9)) for x in np.linspace(-.3, .3, 40)], .012, o)]
    g, _ = wire('Baseball', .22, .02, o, 1); [wrap(q, 1.275, 0, .60) for q in g]
    for a in (-1.35, 1.35): wrap(cutout([rrect(.36, .42, .03)], .04, w), 1.225, a, .78); wrap(cutout([rrect(.28, .34, .03)], .02, b), 1.26, a, .78); wrap(text('8', .3, o, 'bold', .03), 1.275, a, .78)
    c = (.3, .1, 1.35 + .4); ball(.4, c, w);
    for s in (-1, 1):
        P = [np.array(c) + .403 * np.array([s * (.62 - .27 * math.cos(t) ** 2), 0, 0]) + .403 * math.sqrt(1 - (.62 - .27 * math.cos(t) ** 2) ** 2) * np.array([0, -math.cos(t), math.sin(t)]) for t in np.linspace(-1.5, 1.9, 60)]; tube(P, .007, fon('#c22530'))
        for i in range(3, 58, 3): p = P[i]; [tube([p, p + np.array([q * .05, 0, .03])], .009, fon('#c22530'), res=2) for q in (-1, 1)]
    wd = mat('wood', '#a85a2e'); n = 30; group([tube([(x, 0, 0) for x in np.linspace(-.95, .95, n)], .16, wd, radii=[(1.1 if t < .45 else 1.1 - .75 * min(1, (t - .45) / .3)) * (min(1, .5 + t * 12)) for t in np.linspace(0, 1, n)], res=8), ball(.1, (.96, 0, 0), wd, (.5, 1, 1))], (-.28, -.55, 1.35 + .165), (0, .02, -.12))

@cake('007', el=30, az=-24)
def bible():
    w, l, g = fon('#fbf6ea'), fon('#8f7fc4'), gold(); board_sq(3.5, 3.0); W, D, H = 2.6, 1.9, .62
    def edges(d, i):
        for y in range(256): c = R.randint(-26, 18); d.line([0, y, 512, y], fill=(214 + c, 196 + c, 168 + c))
    p = mat('fondant', img=paint(8, 256, '#ddd', edges)); o = slab(W - .16, D - .14, H, .06, p, .05, n=40); V = verts(o); a = o.data.uv_layers['UV']; idx = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get('vertex_index', idx); a.data.foreach_set('uv', np.stack([V[:, 0] * 0 + .5, V[:, 2] / .66], -1)[idx].astype(np.float32).ravel())
    slab(W, D, .08, 0, w, .03); slab(W, D, .09, H + .05, w, .035); ribbon([(-W / 2 - .03 - .07 * math.sin(t * PI), 0, .04 + (H + .05) * t) for t in np.linspace(0, 1, 16)], D, w, .06, (0, 1, 0)); T = H + .14
    s = slab(.34, D + .02, .03, T, w, .012, n=20); s.location = (-W / 2 + .42, 0, 0); [ball(.035, (-W / 2 + .42, y, T + .05), fon('#fdf8ee', rough=.2)) for y in (-.6, 0, .6)]
    rail = [ball(.024, (-.55 + 1.3 * t, .55 + .0 * t - .25 * math.sin(t * PI), T + .02), fon('#5c4a99', rough=.2)) for t in np.linspace(0, 1, 34)]; cx = [tube([(.45, .0, T + .03), (.75, -.28, T + .03)], .035, g), tube([(.5, -.2, T + .035), (.7, -.02, T + .035)], .03, g)]
    from cakes_b import bootie
    for i, x in enumerate((-.50, .06)): bootie((x, .5, T + .01), .60, w, None, .35);
    def cloth(U, W_): x = .72 + .62 * U + .06 * np.sin(W_ * 5) ; s = W_ * 2.5; y = .75 - np.minimum(s, 1.72); over = np.clip(s - 1.72, 0, 9); y = y - .10 * np.sin(np.clip(over / .3, 0, 1) * PI / 2) - .22 * np.clip(over - .55, 0, 1); z = T + .03 + .02 * np.sin(U * 9 + s * 2) - np.clip(over, 0, T - .02) + .03 * np.sin(U * 14 + 1) * np.clip(over * 3, 0, 1) * 0; y = y - .045 * (1 + np.sin(U * 13)) * np.clip(over * 2.5, 0, 1); return x, y, z
    grid(cloth, 60, 90, w, thick=.03, uv=False); [ball(.035, (.74 + .62 * t, -1.36 - .045 * (1 + math.sin(t * 13)), .05), g) for t in np.linspace(0, 1, 16)]
    for i in range(6): o = slab(.26, .26, .24, 0, l, .04, n=5); o.location = (-1.15 + i * .30, -1.2 - .02 * i, 0); o.rotation_euler = (0, 0, .1 * math.sin(i * 3)); tube([(-1.15 + i * .30, -1.345 - .02 * i, .07), (-1.15 + i * .3, -1.345 - .02 * i, .18)], .015, g); tube([(-1.19 + i * .30, -1.345 - .02 * i, .14), (-1.11 + i * .3, -1.345 - .02 * i, .14)], .015, g)

@cake('012', el=20)
def pizza():
    bl, rd, gr, sv, k, w, ye = fon('#2546a6'), fon('#d22b34'), fon('#35803a'), mat('lustre', '#b9bcc2'), fon(BLACK), fon(WHITE), fon('#f3cf3a'); dough = mat('cake', '#e8b987'); lay(cutout([circle(1.75)], .1, fon('#c93a26')), (0, 0, -.05), 0, 0); [tube([on(1.74, a, .05) for a in np.linspace(0, TAU, 100, endpoint=False)], .14, dough, True)]
    ch = fon('#f6dc8a')
    for i in range(150): a, q = R.random() * TAU, R.uniform(1.15, 1.6); tube([on(q, a, .04), on(q + R.uniform(-.1, .1), a + R.uniform(-.09, .09), .06)], .022, ch, res=2)
    for i in range(16): a = i / 16 * TAU; lay(cutout([circle(.13)], .04, rd), on(1.4 + .08 * (i % 2), a, .05)); i % 2 and tube([on(1.35 + .16 * math.cos(t), a + .2 + .13 * math.sin(t), .07) for t in np.linspace(0, PI, 12)], .03, gr)
    tier(1.05, 1.15, 0, bl, .08); tier(.82, .72, 1.15, w, .04); n = 12
    for j in range(4):
        for i in range(n): wrap(cutout([rrect(TAU * .82 / n - .035, .145, .02)], .04, rd), .82, (i + (j % 2) * .5) / n * TAU, 1.27 + j * .172)
    wrap(cutout([rrect(.42, .72, .02)], .03, k), 1.055, 0, .38); [wrap(cutout([rrect(.2, h, .02)], .02, k), 1.055, a, h / 2 + .01) for a, h in ((-.36, .55), (.36, .6), (-.62, .4), (.62, .45), (.9, .6), (-.9, .55))]; [wrap(cutout([rect(.045, .045)], .015, ye if (i + j) % 3 else w), 1.075, a + dx, .12 + .11 * j) for a, h in ((-.36, 4), (.36, 5), (.62, 3), (-.62, 3), (.9, 5), (-.9, 4)) for j in range(h) for i, dx in enumerate((-.045, .045))]
    wrap(cutout([circle(.17)], .04, w), 1.06, 0, .84); wrap(cutout([circle(.17), circle(.145)], .03, k), 1.085, 0, .84); [tube([on(1.12, 0, .84), on(1.12, x, z)], .012, k) for x, z in ((.0, .94), (.07, .82))]; wrap(text('4', .34, ye, 'bold', .03), 1.085, 0, .38); wrap(cutout([[(.16 * math.cos(a), .16 * math.sin(a)) for a in np.linspace(.9, TAU - .9, 24)] + [(.05 + .13 * math.cos(a), .13 * math.sin(a)) for a in np.linspace(TAU - 1.1, 1.1, 24)]], .03, ye), 1.055, -.62, .78); [ball(.022, on(1.06, R.uniform(-1.5, 1.5), R.uniform(.72, 1.02)), w if i % 2 else ye) for i in range(26)]
    ring(.84, [(-.1, 1.86), (.06, 1.87), (.07, 1.94), (-.1, 1.96)], sv); lay(cutout([circle(.78)], .04, k), (0, 0, 1.88))
    for i, c in enumerate(('#d22b34', '#6b3fa0', '#e8762a', '#2546a6')):
        a = (i - 1.5) * .60; p = on(.62, a * 1.1, 2.13); g = fon('#4f9e3c'); b = fon(c); ball(.27, p, g, (1, .9, 1.0)); rm = [(p[0] + .274 * math.cos(t), p[1] + .25 * math.sin(t), p[2] + .06) for t in np.linspace(0, TAU, 30, endpoint=False)]; tube(rm, .065, b, True); d = np.array([math.sin(a), -math.cos(a), 0]); sd = np.array([math.cos(a), math.sin(a), 0])
        for s in (-1, 1): e = np.array(p) + d * .29 + sd * s * .09 + np.array([0, 0, .065]); ball(.052, e, fon('#ffffff')); ball(.024, e + d * .042, k); h = np.array(p) + d * .33 + sd * s * .17; tube([h + np.array([0, 0, -.06]), h + d * .09 + np.array([0, 0, -.12]), h + d * .06 + np.array([0, 0, -.27])], .035, g)
        tube([np.array(p) + d * .248 + sd * x + np.array([0, 0, -.11 + 3 * x * x]) for x in np.linspace(-.08, .08, 10)], .009, k)
    group([cutout([circle(.88)], .14, sv, .03)] + [put(cutout([rrect(.12, .5, .05)], .05, sv, .01), (x, 0, -.08)) for x in (-.45, -.15, .15, .45)], (0, .16, 2.74), (.42, 0, 0)); [tube([(x, .5, 1.9), (x, .5, 2.75)], .035, sv) for x in (-.4, .4)]
    for i, (a, q) in enumerate(((-.75, 2.35), (-.27, 2.4), (.27, 2.4), (.75, 2.35))): cupcake(on(q, a, 0), .34, mat('cake', '#e2b06a'), mat('cream', '#2fa6d6' if i % 2 else '#d9e24a'))

@cake('013', el=17, az=-28)
def bag():
    w, g, k, rd = fon('#fbf7ef'), gold(), fon(BLACK), fon('#c8372c'); board(1.75, m=gold()); W, D, H = 1.75, 1.05, 1.85; slab(W, D, H, 0, w, .025, n=20); y = -D / 2 - .012; stand(cutout([star(.5)], .035, g), (-.05, y, 1.08))
    for x in (W / 2 + .01,): put(cutout([star(.3)], .03, g), (x, 0, 1.0), (PI / 2, 0, PI / 2))
    t = fon('#f3ead0')
    for i in range(46): p = petal(.5, .34, t if i % 3 else fon('#fffaf0'), .5, .5, .3, 0, .008, R.random() * 60); put(p, (R.uniform(-.7, .7), R.uniform(-.35, .35), H - .12), (R.uniform(.3, 1.4), R.uniform(-.3, .3), R.random() * TAU))
    for yy in (-D / 2 + .05, D / 2 - .1): rope([(-.42 * math.cos(a) * 1.0, yy - .02 * math.sin(a), H - .02 + .8 * math.sin(a) ** .8) for a in np.linspace(0, PI, 60)], .045, w, 5, False, 3)
    for x, yy, a in ((-.55, -1.12, .3), (.55, -1.18, -.2)): lay(cutout([rrect(.55, .34, .04)], .035, rd), (x, yy, 0), a); lay(cutout([star(.09)], .02, w), (x - .12, yy, .03), a); [tube([(x + .02, yy - .04 + d, .045), (x + .2, yy - .04 + d + .18 * math.sin(a), .045)], .012, w) for d in (0, .08)]

def LATCH(W, D, g): return [put(cutout([rrect(.13, .30, .03)], .04, g), (sx * .8, -D - .02, .05), (PI / 2, 0, 0)) for sx in (-1, 1)]
@cake('014', el=24, az=-22)
def briefcase():
    m, d, g = mat('leather', '#5d2a17'), mat('leather', '#3d180d'), gold(); board_sq(3.5, 3.1); W, D = 2.7, 1.7; slab(W, D, .62, 0, m, .07); slab(W - .16, D - .16, .02, .62, d, .01); lid = [slab(W, D, .5, 0, m, .08)]; V = verts(lid[0]); V[:, 1] -= D / 2; set_verts(lid[0], V); top = lid + [put(slab(.16, D + .02, .52, 0, d, .03), (sx * .75, -D / 2, 0)) for sx in (-1, 1)]; group([o for o in top] + LATCH(W, D, g), (0, D / 2 + .02, .66), (-.42, 0, 0))
    def note(d_, i): d_.rectangle([6, 6, 249, 113], outline='#4c7a55', width=4); d_.ellipse([98, 24, 158, 96], fill='#8fb394', outline='#4c7a55', width=3); [d_.text((x, y), '100', fill='#3f6b48', font=pfont(24, 'bold')) for x, y in ((14, 10), (190, 82))]; [d_.line([20, y, 88, y], fill='#a8c4a6', width=2) for y in range(48, 100, 9)]; [d_.line([168, y, 236, y], fill='#a8c4a6', width=2) for y in range(24, 74, 9)]
    n = mat('fondant', img=paint(256, 120, '#d9e6cf', note)); bd = fon('#f0e4c4')
    def stack(x, y, z, a=0, h=.12, t=0): o = slab(.5, .24, h, 0, n, .008, n=10); b = slab(.1, .245, h + .004, 0, bd, .006, n=4); group([o, b], (x, y, z), (t, 0, a))
    for i in range(5):
        for j in range(5): stack(-1.06 + i * .53, -.66 + j * .28, .62 + .0 * j, R.uniform(-.05, .05), .16); j < 3 and stack(-1.06 + i * .53 + R.uniform(-.03, .03), -.72 + j * .27, .78, R.uniform(-.12, .12), .13, .1 * (j == 0))
    for x, y, a in ((.75, -1.25, .35), (1.1, -1.12, -.2), (-.9, -1.3, -.25)): stack(x, y, 0, a, .13)
    stack(.8, -1.22, .13, -.1, .12)
    for sx in (-1, 1): stand(cutout([rrect(.24, .3, .04)], .05, g), (sx * .8, -D / 2 - .01, .47)); ball(.035, (sx * .8, -D / 2 - .05, .45), gold('#8a5a1c'))
    tube([(-.32, -D / 2, .36), (-.32, -D / 2 - .15, .33), (-.2, -D / 2 - .2, .3), (.2, -D / 2 - .2, .3), (.32, -D / 2 - .15, .33), (.32, -D / 2, .36)], .055, d, kind='NURBS'); [ball(.07, (sx * .32, -D / 2 - .02, .36), g) for sx in (-1, 1)]

@cake('015', el=16)
def ornament():
    rd, g, w = mat('lustre', '#c01822', rough=.28), gold(), fon('#fdf9f0'); rd = mat('gloss', '#c8121f'); r = 1.25; c = r * .93
    ball(1, (0, 0, c), rd, (r, r, r * .93), 64); ring(r, [(-.05, c - .12), (.02, c - .12), (.045, c - .08), (.02, c - .04), (.02, c + .04), (.045, c + .08), (.02, c + .12), (-.05, c + .12)], g); z = c + r * .9
    tier(.40, .32, z, g, .06, disp=lambda th, v: .03 * np.abs(np.sin(th * 14))); tube([(.19 * math.cos(a), 0, z + .48 + .22 * math.sin(a)) for a in np.linspace(0, TAU, 40, endpoint=False)], .06, g, True)
    for a, e, s in ((-.75, .62, .17), (.0, .8, .15), (.62, .55, .21), (1.25, .3, .16), (-.25, .32, .16), (-1.3, .22, .17), (.2, 1.1, .12), (-.6, -.5, .16), (.35, -.45, .17), (1.0, -.5, .14), (-1.2, -.42, .13), (1.8, .6, .16)):
        p = (r * math.cos(e) * math.sin(a), -r * math.cos(e) * math.cos(a), c + r * .93 * math.sin(e)); o = cutout([star6(s)], .045, w, .012); place(o, 0, a, 0, PI / 2 - e, .3 * a, 0); o.location = Vector(p) * 1.0 + Vector((math.cos(e) * math.sin(a), -math.cos(e) * math.cos(a), math.sin(e))) * .0
    P = lambda U, W: (1 + W * .95, U)
    def cloth(U, W): th = U * TAU; q = .5 + 1.55 * W + .12 * np.sin(th * 7) * W ** 2; return q * np.sin(th), -q * np.cos(th), .05 + (.16 * np.abs(np.sin(th * 4.5 + 2 * W)) + .07 * np.sin(th * 11 + 3)) * np.sin(W * PI) ** .8
    def flakes(d, i):
        for k in range(120): x, y = R.random() * 2048, R.random() * 512; s = R.uniform(22, 44); [d.line([x, y, x + s * math.cos(t) * 1.0, y + s * math.sin(t)], fill='#d22a35', width=7) for t in np.linspace(0, TAU, 6, endpoint=False)]
    grid(cloth, 300, 50, mat('fondant', img=paint(2048, 512, '#e4f0ef', flakes)), thick=.015)

@cake('017', el=25)
def stiletto():
    k, g, t, sk = mat('gloss', '#131116', rough=.35), gold(), fon('#1fb3c4'), fon('#d9a27c'); board(1.75, edge=True); tier(1.32, .95, 0, fon(BLACK), .07); rope([on(1.27, a, .97) for a in np.linspace(0, TAU, 100, endpoint=False)], .07, g, 2.6, True)
    band(1.325, 0, .2, t, .03); key(1.355, .1, .13, 46, t, 0)
    wrap(cutout([circle(.4)], .07, g, .03), 1.33, 0, .46); [tube([on(1.42, x / 1.4, .46 + y) for x, y in circle(.36, 60)], .014, g, True)]; f = [tube([on(1.43 + .01 * math.sin(i), (q * math.cos(a) + .035 * math.sin(q * 40 + i)) / 1.4, .48 + q * math.sin(a) + .03 * math.cos(q * 36 + i)) for q in np.linspace(.15, .33, 22)], .018, g, radii=np.linspace(1.1, .4, 22)) for i, a in enumerate(np.linspace(-.7, PI + .7, 17))]; [ball(1, on(1.415, 0, .47), g, (.125, .05, .16))]; [ball(.02, on(1.465, s * .036, .5), g) for s in (-1, 1)]; ball(.025, on(1.475, 0, .455), g, (.7, 1, 1.4)); ball(.03, on(1.465, 0, .39), g, (1.3, .6, .5))
    S = 1.0; path = lambda u: (1.02 - 1.72 * u, .98 + .03 + 1.12 * np.clip((u - .34) / .62, 0, 1) ** 1.25 - .06 * np.sin(np.clip((u - .9) / .1, 0, 1) * PI) * 0)
    wid = lambda u: .24 * (np.sin(np.clip(u / .5, 0, 1) * PI * .72 + .16) ** .8) * (u < .5) + (u >= .5) * (.24 * math.sin(PI * .72 + .16) ** .8 + (.15 - .24 * math.sin(PI * .72 + .16) ** .8) * np.clip((u - .5) / .3, 0, 1)) * np.sqrt(np.clip((1.02 - u) / .08, 0, 1).clip(0, 1))
    def sole(dz):
        def q(U, W): x, z = path(U); c = (W - .5) * 2; return x, c * wid(U) * 1.35, z + dz + .05 * c * c * (U > .4)
        return q
    parts = [grid(sole(.045), 60, 14, sk, thick=.03, uv=False), grid(sole(.0), 60, 14, k, thick=.07, uv=False)]
    x, z = path(np.array(.93)); parts.append(tube([(float(x) - .02 + .1 * t_ ** 2 * -.6, 0, float(z) - .02 - (float(z) - .96) * t_) for t_ in np.linspace(0, 1, 14)], .12, k, radii=[1.35, 1.0, .75, .6, .5, .45, .42, .4, .38, .37, .36, .36, .36, .38]))
    def strap(u0, u1, h):
        def q(U, W): u = u0 + (u1 - u0) * W; x, z = path(u); a = (U - .5) * PI * 1.02; return x + .02 * np.cos(a), np.sin(a) * (wid(u) * 1.35 + .04), z + .03 + h * np.cos(a) ** .8
        parts.append(grid(lambda U, W: tuple(np.nan_to_num(v) for v in q(U, W)), 40, 14, t, thick=.045, uv=False))
        for i in range(9):
            for j in range(2): a = (i - 4) * .34; pts = [(-.4, -.38), (-.4, .38), (.4, .38), (.4, -.12), (-.08, -.12), (-.08, .12), (.15, .12)]; L = [tuple(float(v) for v in q(np.array(.5 + (a + px * .27) / (PI * 1.02)), np.array(.28 + j * .44 + py * .36))) for px, py in pts]; parts.append(tube([(X, Y * 1.03, Z + .03) for X, Y, Z in L], .011, t, res=2))
    strap(.13, .33, .22); strap(.42, .64, .29); group(parts, (-.12, -.05, -.19), (0, 0, -.42), 1.2)
def key(r, z, h, n, m, lift):
    for i in range(n): c = i / n * TAU; tube([on(r, c + x * h / r, z + y * h) for x, y in ((-.55, -.4), (-.55, .4), (.45, .4), (.45, -.2), (-.1, -.2), (-.1, .1), (.15, .1))], h * .07, m, res=2)

@cake('018', el=26, az=-16)
def makeup():
    p, g, k, s = fon('#5a2ca0'), gold(), mat('gloss', '#15131a'), silver(); board(1.95, edge=True); P = [(-.95, 0), (-.98, .5), (-.8, .9), (-.45, 1.18), (0, 1.27), (.45, 1.18), (.8, .9), (.98, .5), (.95, 0)]; O = smoothpts(P, 8, False); o = cutout([O], .85, p, .14); put(o, (-.35, .55, .02), (PI / 2, 0, 0)); Z = [(-.35 + x * 1.0, .55, .03 + y) for x, y in O]; ribbon([(x, y, z) for x, y, z in Z], .3, g, .03, (0, 1, 0)); tube([(x + (x + .35) * .02, y, z * 1.02) for x, y, z in Z], .028, gold('#a87722')); stand(cutout([heart(.24)], .06, g, .02), (-.35, .10, .58))
    lay(cutout([rrect(.62, .5, .05)], .06, k), (-.2, -.85, 0), .3); [lay(cutout([circle(.09)], .03, fon(c)), (-.2 + dx * math.cos(.3) - dy * math.sin(.3), -.85 + dx * math.sin(.3) + dy * math.cos(.3), .06), 0) for dx, dy, c in ((-.15, .11, '#8fd14a'), (.13, .11, '#f08a2a'), (-.15, -.11, '#ec5a9c'), (.13, -.11, '#4fb8e0'))]
    lay(cutout([rrect(.75, .24, .04)], .05, k), (.72, -.75, 0), -.2); [lay(cutout([rect(.12, .15)], .02, fon(c)), (.72 + (i - 2) * .14 * math.cos(-.2), -.75 + (i - 2) * .14 * math.sin(-.2), .05), -.2) for i, c in enumerate(('#7a4a34', '#a06a4a', '#c49a78', '#8a5c50', '#4a2a22'))]
    for x, y, c in ((-1.05, -.55, '#e0563a'), (.75, .02, '#e85a2a')): tier(.09, .22, 0, k, .01).location = (x, y, 0); tier(.075, .12, .22, g, .01).location = (x, y, 0); tier(.06, .16, .34, fon(c), .05).location = (x, y, 0)
    lay(cutout([circle(.2)], .07, g), (1.15, .1, 0)); group([tube([(0, 0, 0), (.45, 0, 0)], .045, k), tube([(.45, 0, 0), (.62, 0, 0)], .065, g), tube([(.62, 0, 0), (.75, 0, 0), (.86, 0, 0)], .1, k, radii=[.7, 1.05, .75])], (.75, .55, .1), (0, 0, .1)); lay(cutout([circle(.16), circle(.11)], .04, g), (.95, -1.25, 0))
