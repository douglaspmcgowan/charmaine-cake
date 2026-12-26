"""cakes_b.py: tiered cakes and covered single tiers."""
from kit import *
from cakes_a import cake, WHITE, BLACK, monogram, leaf, eyes, butterfly, giftlet
CAKES = __import__('cakes_a').CAKES
def eye5(r, m, eye): return group([lay(cutout([petals5(r)], .03, m), (0, 0, 0), 0, 0), ball(r * .25, (0, 0, .02), eye, (1, 1, .6))])
def dots(r, z0, z1, m, size, per, rows, r2=None, flat=.5):
    for j in range(rows):
        for i in range(per): f = (j + .5) / rows; ball(size, on(r + ((r2 or r) - r) * f, (i + (j % 2) * .5) / per * TAU, z0 + (z1 - z0) * f), m)

@cake('001', el=20)
def shirt():
    t, b, w = fon('#17a398'), fon(BLACK), fon(WHITE); board(1.62, edge=True); tier(1.15, .92, 0, w, .1)
    for i in range(24): wrap(cutout([rect(TAU * 1.15 / 24 * 1.0, .72)], .02, t if i % 2 else b, .004), 1.15, i / 24 * TAU, .38, .008)
    tier(.95, 1.2, .92, w, .16);
    for i in range(40):
        for j in range(9):
            th = (i + (j % 2) * .5) / 40 * TAU; d = abs((th + PI) % TAU - PI)
            if d > .82: ball(.017, on(.955, th, 1.02 + j * .115), t)
    for q in range(1, 8):
        for i in range(int(q * 8)): a = i / (q * 8) * TAU; ball(.016, (q * .105 * math.sin(a), -q * .105 * math.cos(a), 2.12), t)
    for sx in (-1, 1): wrap(cutout([[(sx * .07, -.5), (sx * .07, .42), (sx * .78, .42), (sx * .78, -.5)][::sx]], .02, w), .955, 0, 1.45); wrap(cutout([rect(.1, 1.0)], .02, fon('#ece7db')), .97, sx * .60, 1.45); wrap(cutout([rrect(.24, .28, .03), rrect(.14, .18, .02)], .04, b), .99, sx * .60, 1.06)
    wrap(cutout([rect(.13, 1.02)], .025, w), .975, 0, 1.45)
    for sx in (-1, 1):
        for i in range(3):
            for j in range(5): ball(.024, on(.985, sx * (.17 + i * .11), 1.05 + j * .13 + (i % 2) * .06), t)
        P = [(sx * .0, -.10), (sx * .30, -.02), (sx * .74, .22), (sx * .58, .56), (sx * .02, .16)]; wrap(cutout([P[::sx]], .035, t), .99, 0, 1.70)
        for k in range(3): u = .12 + k * .29; a = np.array([.06 + .64 * u, -.05 + .27 * u]); c = np.array([.05 + .51 * u, .14 + .38 * u]); d = .06; Q = [(sx * a[0], a[1]), (sx * (a[0] + d), a[1] + d * .4), (sx * (c[0] + d), c[1] + d * .6), (sx * c[0], c[1])]; wrap(cutout([Q[::sx]], .015, w, .003), 1.025, 0, 1.70)
    tube([(0, 0, 2.0), (0, 0, 2.75)], .022, fon('#f3ead2'))
    M = smoothpts([(0, .06), (.18, .17), (.36, .10), (.55, -.02), (.72, .05), (.70, .16), (.82, .06), (.74, -.10), (.55, -.17), (.3, -.15), (.1, -.09), (0, -.05), (-.1, -.09), (-.3, -.15), (-.55, -.17), (-.74, -.10), (-.82, .06), (-.70, .16), (-.72, .05), (-.55, -.02), (-.36, .10), (-.18, .17)], 6); stand(cutout([M], .12, b, .045), (0, 0, 2.8))

@cake('009', el=11, az=-12)
def mask():
    t, w, s = fon('#5cc4b8'), fon('#f6efe2'), silver(); ring(1.5, [(-1.5, 0), (-.1, 0), (0, -.03), (.02, -.1), (0, -.2), (-.06, -.24), (-1.5, -.24)], s); pearls(1.5, -.05, s, .035); pearls(1.49, -.2, s, .05)
    tier(1.2, .95, 0, t, .08); tier(.9, .95, .95, t, .08); tier(.65, .85, 1.9, t, .07)
    for k in range(9): a = k / 9 * TAU; [ball(.014, on(.655 + .0, a + x * .5, 2.62 - 1.6 * x * x), s) for x in np.linspace(-.5, .5, 13)]
    def f(U, W):
        x, y = (U - .5) * 2, (W - .5) * 2; X = x * .70 * np.sqrt(np.clip(1 - (np.abs(y) * .93) ** 2.4, 0, 1)) * (1 - .16 * np.clip(-y, 0, 1)); Y = y * .92; g = lambda a, b, sx, sy: np.exp(-((X - a) / sx) ** 2 - ((Y - b) / sy) ** 2); Z = .42 * (1 - np.abs(x) ** 2.6) ** .7
        Z = Z + .11 * g(0, -.06, .11, .24) + .10 * g(0, -.22, .13, .10) - .10 * (g(-.24, .10, .13, .08) + g(.24, .10, .13, .08)) + .05 * (g(-.24, .10, .10, .05) + g(.24, .10, .10, .05)) + .055 * (g(-.24, .27, .17, .05) + g(.24, .27, .17, .05)) + .06 * (g(-.3, -.2, .15, .14) + g(.3, -.2, .15, .14)) + .055 * g(0, -.46, .16, .045) + .06 * g(0, -.54, .12, .04) - .05 * g(0, -.495, .15, .014) + .07 * g(0, -.76, .13, .1); return X, -Z, Y
    P = lambda x, y: tuple(float(v) for v in f(np.array(x / 2 + .5), np.array(y / 2 + .5))); parts = [grid(f, 120, 150, w)]
    for sx in (-1, 1): p = P(sx * .42, .10); parts += [ball(1, (sx * .25, p[1] + .035, .105), mat('gloss', '#17151a'), (.155, .06, .085)), tube([(sx * .25 + .14 * math.cos(a), p[1] - .022 - .03 * math.sin(a), .105 + .075 * math.sin(a)) for a in np.linspace(.1, PI - .1, 16)], .026, t)]
    lip = P(0, -.52); parts += [grid(lambda U, W: ((U - .5) * .40, lip[1] - .025 - .05 * np.sin(U * PI) * np.sin(W * PI), -.475 + (W - .5) * .14 * np.sin(U * PI) ** .8 + .02 * np.cos((U - .5) * 9) * (W > .5) * np.sin(U * PI)), 30, 14, t, uv=False)]
    rim = [P(x, y) for x, y in [(1, math.sin(a)) if math.cos(a) > 0 else (-1, math.sin(a)) for a in np.linspace(-PI / 2, PI * 1.5, 150)]]; rim = [(.70 * 1.02 * math.cos(a) * (1 - .16 * max(0, -math.sin(a))), .0, .95 * math.sin(a)) for a in np.linspace(0, TAU, 120, endpoint=False)]; parts += [piped(rim, .11, w, 9, 12, closed=True)] + [ball(.038, (p[0] * .9, -.13, p[2] * .9), fon('#fdf9f0')) for p in rim[::3]]
    for sx in (-1, 1): parts += [tube([(sx * x, P(sx * x / .70, y / .92)[1] - .012, y) for x, y in scr], .017, w) for scr in ([(.05 + .22 * (1 - t_) * math.cos(t_ * 7), .55 + .2 * (1 - t_) * math.sin(t_ * 7)) for t_ in np.linspace(0, .9, 40)], [(.38 + .1 * (1 - t_) * math.cos(t_ * 6 + 2), .36 + .13 * (1 - t_) * math.sin(t_ * 6 + 2)) for t_ in np.linspace(0, .9, 30)])]
    parts += [ball(.02, P(x, y), s) for x, y in ((0, .75), (.3, .62), (-.3, .62), (.6, .3), (-.6, .3), (.55, -.2), (-.55, -.2), (.45, -.35), (-.45, -.35))]
    parts += [grid(lambda U, W: (lambda q: (q[0], q[1] - .006, q[2]))(f(.5 + (U - .5) * .97, .70 + .245 * W + .05 * np.sin(U * PI))), 60, 24, fon('#8fd6cc'), uv=False)]
    net = lambda u0, v0, u1, v1: tube([(P(u, v)[0], P(u, v)[1] - .012, P(u, v)[2]) for u, v in zip(np.linspace(u0, u1, 16), np.linspace(v0, v1, 16) + .10 * (1 - np.linspace(-1, 1, 16) ** 2))], .013, w, res=2)
    for i in range(8): u = -.95 + i * .24; parts += [net(u, .40, min(.96, u + .75), .90), net(-u, .40, max(-.96, -u - .75), .90)]          # lace over the forehead
    group(parts, (0, -1.0, 1.22), (-.14, 0, 0), 1.08)
    for sx in (-1, 1):
        for i in range(3): r = ribbon([(sx * .4, -1.32, .55), (sx * (.7 + i * .06), -1.36 - i * .04, .46 - i * .06), (sx * (1.02 + i * .05), -1.15, .42 - i * .16), (sx * (1.28 - i * .1), -.98, .28 - i * .17)], .3 - i * .04, w, .015, (0, .2, 1), [.4, .8, 1, .9]); sub(r)
        for i in range(4): a = .40 + i * .30; feather((sx * .72, .32 + .05 * i, 1.55), sx * a, 1.12 + .1 * math.sin(i * 2), w)
def feather(p, lean, L, m):                                          # an ostrich plume: long soft barbs that droop at the ends
    q = [(math.sin(lean) * L * t + math.copysign(.22, lean) * t * t, .05 * t, math.cos(lean) * L * t - .34 * t ** 3) for t in np.linspace(0, 1, 34)]; o = [tube(q, .12, m, radii=[.12 + math.sin(min(1, k / 33 * 1.08) * PI) ** .7 for k in range(34)])]
    for i in range(3, 34, 2):
        d = np.array(q[i]) - np.array(q[i - 1]); d /= np.linalg.norm(d); b = np.array(q[i])
        for s in (-1, 1): n = np.array([d[2], 0, -d[0]]) * s; ln = .21 * math.sin((i + 2) / 36 * PI) ** .5; o.append(tube([b, b + (n * .55 + d * .45) * ln, b + (n * .95 + d * .62) * ln + (0, 0, -.05), b + (n * 1.12 + d * .5) * ln + (0, 0, -.13)], .034, m, radii=[1, 1.1, .8, .25], res=2, kind='NURBS'))
    return group(o, p)

@cake('021', el=15)
def flowerbomb():
    b, w, pl = fon(BLACK), fon(WHITE), fon('#fdf8ec', rough=.22); stand_china(1.42, .42, ribbonc=BLACK, wavy=False); tier(1.14, 1.05, 0, b, .09); band(1.145, .34, .62, w, .02); band(1.15, .40, .56, b, .02); band(1.14, .9, .97, w, .02)
    tier(.82, 1.25, 1.05, w, .1, disp=quilt(14, 5, .022)); pearls(.87, 1.11, pl, .05)
    wrap(cutout([circle(.17), circle(.12)], .04, b, .012), .83, .28, 1.62); ball(.05, on(.86, .28, 1.62), b)
    big = lambda r: flower(w, r, ((9, 1, .3), (8, .82, .62), (6, .55, 1.0)), stamens(r * 1.1, b, 14, .07), .3, .3, .42)
    for x, y, z, r in ((0, -.18, 2.36, .42), (-.42, .1, 2.33, .36), (.36, .22, 2.33, .36)): put(big(r), (x, y, z), (.15, 0, 0))
    place(big(.34), 1.17, .62, .5, 1.3, 0, .06)
    for a0, a1, s in ((-1.0, -.35, .75), (-.9, -.45, .6), (.75, 1.25, .55)):
        n = 34; [ball(.036, on(.86, a0 + (a1 - a0) * i / n, 2.28 - 4 * s * (i / n) * (1 - i / n)), pl) for i in range(n + 1)]

@cake('022', el=27, az=24)
def burgundy():
    m, pl = fon('#8e1522'), fon('#fbf3e6', rough=.2); board(1.6, m=m); b = 1.86
    def q(V):
        k = np.clip((V[:, 2]) / 1.05, 0, 1); side = np.maximum(np.abs(V[:, 0]), np.abs(V[:, 1])); u = np.where(np.abs(V[:, 0]) > np.abs(V[:, 1]), V[:, 1], V[:, 0]); a = (u * 2.15 + k * 1.5 + .5) % 1; c = (u * 2.15 - k * 1.5 + .5) % 1; g = lambda t: np.exp(-(np.minimum(t, 1 - t) / .05) ** 2); d = .03 * np.maximum(g(a), g(c)) * (V[:, 2] < .98); V[:, :2] *= (1 - d / b * 2 * 1.0)[:, None]; return V
    slab(b, b, 1.12, 0, m, .1, n=90, disp=q)
    for s in range(4):
        for i in range(-4, 5):
            for j in range(4):
                if (i + j) % 2: continue
                u, z = i * .2325 * 1.0, .02 + j * .35
                if abs(u) < .9 and z < 1.09: p = Matrix.Rotation(s * PI / 2, 3, 'Z') @ Vector((u, -b / 2 - .0, z + .02)); ball(.026, p, pl)
    monogram('B', 1.1, 1.12, 0, 0); write('Happy', .34, pl, (0, -.33, 1.145)); write('Birthday', .34, pl, (0, -.70, 1.145))

@cake('002', el=17)
def yellowruffles():
    y, w, s = fon('#f4c412'), fon(WHITE), mat('glitter', '#cfd2d6'); board(1.75, '#23306a'); tier(1.0, 1.35, 0, y, .1, .9)
    for k in range(8):
        z = 1.3 - k * .165; r = .93 + k * .035
        for i in range(17): a = (i + (k % 2) * .5 + R.uniform(-.15, .15)) / 17 * TAU; p = petal(.36, .26, y, .3, .5, .16, 0, .012, R.random() * 50); place(p, r, a, z + .06, 2.45 + R.uniform(-.12, .12), 0, .0)
    tier(.82, 1.12, 1.35, w, .09); band(.822, 1.37, 1.56, s, .03)
    wrap(cutout([scallop(.33, 16, .1)], .04, y), .85, .12, 1.62); wrap(cutout([circle(.25)], .03, w), .89, .12, 1.62); write('L', .36, silver(), 0, on_=(.925, .12, 1.62))
    for i in range(46): q = .74 * math.sqrt(i / 46); a = i * 2.4; put(flower(y, .2, ((6, 1, .45), (5, .7, .95)), None, .25, .3, .5), (q * math.cos(a), q * math.sin(a), 2.47 + .08 * (1 - q)), (R.uniform(-.3, .3), R.uniform(-.3, .3), a))

@cake('016', el=17)
def booties():
    p, w, s = fon('#f08cb4'), fon(WHITE), mat('lustre', '#d4d7dc'); board(1.75); pearls(1.36, .06, w, .065); tier(1.28, 1.05, 0, p, .1, disp=quilt(14, 4, .03)); pearls(1.08, 1.12, s, .05)
    tier(1.02, .72, 1.05, p, .06); band(1.02, 1.13, 1.32, mat('glitter', '#c9ccd2'), .02); tier(.98, .62, 1.75, w, .12, disp=quilt(16, 2, .025)); pearls(.99, 1.79, w, .04)
    put(bow(.72, p, False, fat=.85), (0, -1.2, 1.38), (-.08, 0, 0)); lay(cutout([circle(.55)], .05, p), (0, 0, 2.39)); [ball(.055, (.55 * math.cos(a), .55 * math.sin(a), 2.41), p) for a in np.linspace(0, TAU, 32, endpoint=False)]
    for sx in (-1, 1): bootie((sx * .24, -.05, 2.42), .42, p, s, sx * .22)
def bootie(p, s, m, bm=None, a=0, strap=None):
    def f():
        def g(U, W): th = U * TAU; x, y = np.sin(th), -np.cos(th); toe = np.clip(y * -1, -1, 1); L = np.where(y < 0, 1.0, .5); W2 = np.clip(W / .45, 0, 1); body = np.sin(np.minimum(1, W2 * .5 + .5) * PI) ** .4; up = np.clip((W - .45) / .55, 0, 1); rx = .40 * (.92 + .16 * np.sin(W2 * PI)) * (1 - .22 * up * (1 - .6 * up)); ry = np.where(y < 0, (.98 * (1 - W2 ** 2.2 * .62)), .42) * (1 - 0 * up); return rx * x, ry * y, .42 * W2 + .62 * up
        o = grid(g, 60, 40, m, wrapu=True, thick=.05, uv=False)
        P = [(.33 * math.sin(t), -.38 * math.cos(t) if math.cos(t) > 0 else -.42 * math.cos(t), 1.05) for t in np.linspace(0, TAU, 40, endpoint=False)]; tube(P, .06, m, True); lay(cutout([smoothpts([(0, -1.02), (.36, -.75), (.42, -.2), (.4, .25), (0, .46), (-.4, .25), (-.42, -.2), (-.36, -.75)], 6)], .1, m, .04), (0, 0, .05), 0, 0); ball(1, (0, -.52, .2), m, (.39, .5, .26))
        if bm: put(bow(.3, bm, True), (0, -.55, .62), (-.6, 0, 0))
    return group(new(f), p, (0, 0, a), s)

@cake('024', el=15)
def lacetiers():
    p, l, w, d = fon('#f0a1bd'), fon('#a99be0'), fon(WHITE), fon('#7a6bc4'); lay(cutout([circle(1.85)], .12, l), (0, 0, -.12), 0, 0); lay(cutout([circle(1.82)], .08, p), (0, 0, -.05), 0, 0); tier(1.2, 1.1, 0, p, .1); tier(.92, 1.15, 1.1, l, .1)
    n = 16
    for i in range(n):
        wrap(cutout([[(-.185, .7)] + [(.185 * math.cos(t), -.16 * math.sin(t) + .12) for t in np.linspace(PI, 0, 14)] + [(.185, .7)]], .02, fon('#b6a9ea')), .925, i / n * TAU, 1.12)
        a = i / n * TAU; [ball(.014, on(.95, a + .19 * math.cos(t), 1.24 - .155 * math.sin(t)), w) for t in np.linspace(.1, PI - .1, 9)]; wrap(cutout([petals5(.07)], .015, w), .945, a, 1.42); wrap(cutout([petals5(.05)], .015, w), .945, a + TAU / n / 2, 1.62); [ball(.012, on(.945, a + TAU / n / 2, 1.3 + j * .06), w) for j in range(4)]
    wrap(cutout([scallop(.42, 18, .09)], .03, w), 1.21, 0, .56); wrap(cutout([circle(.31)], .02, l), 1.24, 0, .56); wrap(cutout([circle(.27)], .02, w), 1.255, 0, .56); write('M', .42, l, 0, on_=(1.28, 0, .56))
    for sx in (-1, 1):
        for a in (.52, 1.15): wrap(cutout([rect(.14, .62)], .015, w), 1.205, sx * a, .72); wrap(cutout([rrect(.2, .22, .04)], .05, w), 1.22, sx * a, .32); wrap(cutout([heart(.1)], .02, p), 1.28, sx * a, .32)
        bootie((sx * 1.32, -.95, .04), .2, w, l, sx * .4)
    band(1.2, 0, .07, w, .03); monogram('H', 1.05, 2.25)

@cake('008', el=13)
def question():
    w, mi, g = fon(WHITE), fon('#a9d9bd'), gold(); board(1.6); [band(r, z + .0, z + .1, g, .03) for r, z in ((1.12, 0), (.92, .92), (.72, 1.84))]
    tier(1.12, .92, 0, w, .09); tier(.92, .92, .92, mi, .08, disp=quilt(14, 3, .022)); quilt_studs(.92, .92, .92, 14, 3, .02, g); tier(.72, .9, 1.84, w, .08)
    for r, z, n, h in ((1.12, 0, 9, .92), (.72, 1.84, 7, .9)):
        for i in range(n):
            a = (i + .25) / n * TAU; zz = z + h * (.62 if i % 2 else .36); q = .17 if i % 2 else .13; wrap(cutout([circle(q)], .025, mi), r, a, zz); wrap(cutout([circle(q * .62), circle(q * .4)] if i % 3 else [circle(q * .5)], .025, w if i % 3 else g), r + .025, a, zz)
    o = apply(text('?', 1.05, g, 'bold', .16, .03)); V = verts(o); stand(o, (.12, 0, 2.74 - V[:, 1].min() - .04)); put(bow(.26, g, True), (-.38, -.2, 2.9), (-.3, 0, .3))

@cake('010', el=13)
def silvertiers():
    w, gl = fon('#f7f4ee'), mat('glitter', '#c3c7ce'); s = silver(); board(1.62, m=mat('silver', '#c9ccd2')); z = 0
    for r, h in ((1.2, 1.05), (.92, .95), (.66, .85)):
        tier(r, h, z, w, .1); band(r + .002, z, z + .24, gl, .025); n = int(r * 9)
        for i in range(n): a = (i + .3) / n * TAU; p = on(r + .01, a, z + h * .68); gem(p, .088, a)
        z += h
    put(loops(.62, mat('lustre', '#cdd1d8'), 18, .2), (0, 0, z))
def gem(p, s, a): o = ball(s, p, silver()); x = lay(cutout([circle(s * .8, 8)], s * .7, mat('china', '#dfe8f2'), s * .3)); place(x, 0, a, p[2], PI / 2, 0, 0); x.location = Vector(p) * 1.0 + Vector((math.sin(a), -math.cos(a), 0)) * s * .7; return o

@cake('026', el=15)
def goldcrown():
    p, g = fon('#f3a0c4'), gold(); w = fon(WHITE); board(1.7); tier(1.22, 1.1, 0, p, .1); pearls(1.26, .06, p, .06); tier(.9, .92, 1.1, p, .09); pearls(.93, 1.14, g, .035)
    for i in range(12):
        a = i / 12 * TAU
        for f in (-1, 1):
            flourish([(f * x, y) for x, y in smoothpts([(0, .16), (.09, .30), (.20, .46), (.22, .64), (.12, .74), (.04, .66), (.08, .57), (.13, .61)], 8, False)], 1.22, a, 0, .02, g); flourish([(f * x, y) for x, y in smoothpts([(.02, .19), (.16, .20), (.25, .28), (.23, .38), (.15, .37), (.16, .31)], 8, False)], 1.22, a, 0, .017, g); flourish([(f * x, y) for x, y in smoothpts([(.02, .78), (.10, .86), (.21, .84), (.23, .75), (.17, .72)], 8, False)], 1.22, a, 0, .015, g)
        [ball(q, on(1.235, a, z), g) for q, z in ((.035, .13), (.03, .80), (.022, .87), (.016, .93))]; wrap(cutout([[(0, .075), (.04, 0), (0, -.075), (-.04, 0)]], .02, g), 1.22, a, .42)
    dots(.9, 1.25, 1.95, g, .02, 26, 5); wrap(cutout([scallop(.27, 14, .1)], .03, w), .905, 0, 1.55); wrap(text('1', .42, g, 'serif', .04), .94, 0, 1.55)
    crown((0, 0, 2.02), .66, g)
def crown(p, r, g, h=1.05, n=5):
    def f():
        ring(r, [(-.02, 0), (.03, .02), (.03, .13), (-.02, .15)], g); pearls(r + .03, .15, g, .03)
        for i in range(n):
            a = i / n * TAU; k = 1 if i == 0 else .72; H = h * k; L = lambda P, w=.03: tube([on(r + .0 + .05 * y, a + x / r, .13 + y) for x, y in P], w, g)
            for s in (-1, 1): L([(s * .36 * math.sin(t * PI) ** .8 * (1 - .1 * t), H * .92 * t) for t in np.linspace(0, 1, 26)]); L([(s * .2 + s * x, H * .32 + y) for x, y in scroll(.13, 1.3, -1)], .022); L([(s * .12 - s * x * .9, H * .66 + y) for x, y in scroll(.09, 1.2, -1)], .02); L([(s * (.36 + .2 * (1 - t)), H * .5 * (1 - t) ** 1.5) for t in np.linspace(0, 1, 14)] if False else [(s * (.62 * r / .66 * TAU / n / 1.9 - x), .3 + y) for x, y in scroll(.12, 1.2, 1)], .02)
            L([(0, H * t) for t in np.linspace(0, .9, 10)], .02); ball(.055, on(r + .05 * H, a, .15 + H), g); [ball(.03, on(r + .05 * H, a + s * .09 / r, .1 + H), g) for s in (-1, 1)]; ball(.05, on(r + .04, a, .13 + H * .32), fon('#fdf3e4', rough=.2))
    return group(new(f), p)

@cake('011', el=26, az=-6)
def garden():
    gn, w, rd = mat('cream', '#3f8f3a'), fon('#fcf8ee'), fon('#e8437f'); board_sq(3.5, 3.5, m=gn, h=.12)
    def sky(d, i):
        a = np.linspace(0, 1, 300)[:, None, None]; A = np.array([96, 196, 232]) * (1 - a) + np.array([190, 230, 238]) * a; A = np.broadcast_to(A, (300, 1024, 3)).copy(); x = np.arange(1024); hill = (225 + 24 * np.sin(x / 1024 * TAU * 3) + 10 * np.sin(x / 1024 * TAU * 7)).astype(int); yy = np.arange(300)[:, None]; A[(yy > hill)] = [86, 158, 74]; h2_ = hill + 26 + (9 * np.sin(x / 70)).astype(int); A[(yy > h2_)] = [58, 128, 60]; i.paste(Image.fromarray(A.astype(np.uint8)))
    m = mat('fondant', img=paint(1024, 300, '#fff', sky)); y0 = .35
    def body(): tier(1.0, .85, 0, m, .1); tier(.78, 1.05, .85, m, .1)
    group(new(body), (0, y0, 0)); ye = fon('#f8c62c'); s = []
    s.append(wrap(cutout([circle(.17)], .035, ye), .785, 0, 1.45)); s += [wrap(cutout([[(.22, -.022), (.38 if i % 2 else .32, 0), (.22, .022)]], .02, ye), .785, 0, 1.45, rot=i / 12 * TAU) for i in range(12)]
    cl = lambda k=1: [(x * k, y * k) for x, y in smoothpts([(-.5, -.12), (-.6, .06), (-.42, .2), (-.24, .2), (-.08, .36), (.14, .32), (.24, .2), (.42, .24), (.58, .1), (.52, -.1), (.2, -.16), (-.2, -.16)], 6)]
    s += [wrap(cutout([cl(.42)], .06, w, .025), .785, -.95, 1.65), wrap(cutout([cl(.36)], .06, w, .025), .785, .2, 1.0), wrap(cutout([cl(.4)], .06, w, .025), .785, 1.0, 1.55)]; s += [stand(cutout([cl(1.05)], .14, w, .05), (0, 0, 2.15)), stand(text('3', .4, rd, 'bold', .04), (0, -.09, 2.24))]; s += [tube([(x, 0, 1.8), (x, 0, 2.1)], .02, w) for x in (-.3, .3)]; group(s, (0, y0, 0))
    for k in range(4):                                               # picket fence
        for i in range(9): x = -1.68 + i * .42; q = Matrix.Rotation(k * PI / 2, 3, 'Z'); o = cutout([[(-.05, 0), (.05, 0), (.05, .5), (0, .58), (-.05, .5)]], .04, w); p = q @ Vector((x, -1.68, 0)); stand(o, p, k * PI / 2)
        for z in (.18, .38): o = cutout([rect(3.36, .055)], .03, w); p = q @ Vector((0, -1.7, z)); stand(o, p, k * PI / 2)
    lay(cutout([smoothpts([(-.62, -1.6), (-.12, -1.6), (-.2, -1.1), (-.42, -.8), (-.38, -.55), (-.62, -.55), (-.72, -.85), (-.5, -1.2)], 6)], .03, fon('#c98a55')), (0, 0, 0)); h = lambda: [slab(.42, .34, .42, 0, fon('#f6c94a'), .03, n=5), stand(cutout([[(-.3, 0), (.3, 0), (0, .28)]], .42, fon('#d9572c')), (0, 0, .4)), stand(cutout([rrect(.13, .24, .06)], .03, fon('#8a4a2a')), (0, -.19, .12)), stand(cutout([circle(.05)], .02, fon('#a7dcf0')), (.12, -.18, .28))]; group(new(h), (-.5, -.72, 0), (0, 0, 0), 1.15)
    cs = [fon(c) for c in ('#f05a9c', '#fbf4e6', '#8a5fd0', '#f8c62c', '#ef5b3a')]
    for x, y in ((-1.35, -1.0), (-1.4, .3), (1.35, .4), (.45, -1.35), (1.2, -.4)):
        for i in range(9): put(eye5(.075, cs[i % 5], cs[3 if i % 5 != 3 else 1]), (x + R.uniform(-.2, .2), y + R.uniform(-.17, .17), .05 + .05 * R.random()), (R.uniform(-.4, .4), R.uniform(-.4, .4), 0))
    lay(cutout([rrect(.62, .5, .03)], .02, mat('fondant', img=None, c='#e23b3b')), (.98, -1.12, 0), .2); [ball(.07, (.98 + dx, -1.1 + dy, .06), c, (1, 1, .7)) for dx, dy, c in ((-.15, .05, cs[3]), (.1, .1, cs[1]), (.05, -.12, cs[0]))]
