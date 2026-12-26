"""cakes_a.py: her cakes, modelled from the photographs in media-inbox. One function per cake, named by its number.
People's names on the real cakes are left off."""
from kit import *
CAKES = {}
def cake(id, **view):
    def d(f): CAKES[id] = (f, view); return f
    return d
WHITE, BLACK = '#f6f1e6', '#17151a'

BENT = {'S': [[(-.14, .10), (.09, .42), (.26, .70), (.35, .88), (.30, 1.01), (.19, .93), (.18, .72), (.27, .52), (.36, .30), (.29, .10), (.09, .0), (-.18, .06), (-.35, .25), (-.33, .47), (-.18, .57), (.0, .54), (.06, .45)]],
        'B': [[(-.02, .93), (-.08, .6), (-.13, .25), (-.2, .04), (-.34, .0), (-.4, .1), (-.31, .17)], [(-.42, .66), (-.36, .87), (-.14, 1.0), (.12, 1.0), (.28, .86), (.22, .66), (.0, .54), (-.06, .54), (.22, .49), (.36, .3), (.28, .08), (.06, .0), (-.1, .08)]]}
def monogram(ch, size, z, th=0, r=0):                                 # wire letters pushed into the top
    o, h = ([tube([(x * size, (y - .5) * size, 0) for x, y in smoothpts(P, 9, False)], .03, silver(), res=4) for P in BENT[ch]], size / 2) if ch in BENT else wire(ch, size * 1.35, .03, silver()); g = group(o, (r * math.sin(th), 0, z + h - .02), (PI / 2, 0, 0)); [tube([(x, 0, z - .1), (x, 0, z + (.02 if ch in BENT else .3 * h))], .012, silver()) for x in (-.05, .05)]; return g
def leaf(m, L=.4, w=.16, seed=0): return petal(L, w, m, .25, .15, .05, 1, .01, seed)

def blooms():                                                         # the run of flowers on 025, in the order they go on
    or_, ye, bl, gn = fon('#e2622a'), fon('#f6b91e'), fon('#23379a'), fon('#6f8f3a')
    big = lambda c, rr, k: flower(c, rr, ((8, 1, .16), (7, .84, .46), (6, .6, .82), (4, .38, 1.1)) if k else ((7, 1, .1), (6, .8, .42), (5, .52, .8)), stamens(rr * 1.05, fon('#f7e08a') if c is not ye else fon('#e08a1c'), 20, .07), .22, .34, .6)
    L = [(lambda: big(bl, .47, 1), 1.0, .72, .84, 1.2, .4, .05), (lambda: big(ye, .38, 0), .84, .50, 1.45, 1.2, 1, .05), (lambda: big(ye, .24, 0), .84, .12, 1.22, 1.3, 0, .04), (lambda: big(bl, .50, 1), .80, -.86, 2.12, 1.15, 0, .05), (lambda: big(ye, .44, 0), .64, -.18, 2.60, 1.15, .3, .05), (lambda: big(ye, .26, 0), .64, .34, 2.36, 1.3, 0, .04)]
    L += [(lambda i=i: petal(.66 if i % 2 else .58, .23, or_, .3, .22, .04, 1, .014, i), .58, -.86, 2.84, .62 + .12 * (i % 2), i / 7 * TAU, .06) for i in range(7)] + [(lambda: group(stamens(.3, fon('#f3b02a'), 9, .09)), .60, -.86, 2.90, .7, 0, .06)]
    for th, z_, r in ((-.42, 1.92, .85), (1.12, 1.24, .86), (.34, .62, 1.03), (.98, .44, 1.03)): L += [(lambda i=i: leaf(gn, .34, .12, i), r, th, z_, 1.2, i * 2.1, .03) for i in range(3)]
    return L
@cake('025', el=13, pad=1.1)
def striped(flowers=True):
    b, w, z = fon(BLACK), fon(WHITE), 0; stand_china(1.35, .62, ribbonc=BLACK)
    for r, h, n in ((1.02, 1.08, 6), (.83, 1.0, 6), (.63, .95, 6)):
        tier(r, h, z, w, .07)
        for i in range(0, n, 2): s = h / n; band(r - .004, z + i * s + (.012 if i == 0 else 0), z + (i + 1) * s, b, .02)
        z += h
    monogram('S', .95, z)
    for f, *a in blooms(): place(f(), *a)

@cake('036', el=33, az=-34)
def pillow_crown():
    bl, nv, g, iv = fon('#68b7d6'), fon('#1d2c86'), gold(), fon('#fdf6e2'); board_sq(3.7, 3.2, edge=False)
    pillow(2.8, 2.4, 1.5, bl, g, tassels=False, mid=.24, p=4.6, e=.40, q=.06)
    for sx in (-1, 1):
        for sy in (-1, 1): ball(.10, (sx * 1.44, sy * 1.24, .36), g); stand(cutout(fleur(.26), .05, g, .012), (sx * 1.46, sy * 1.30, .22), .5 * sx * -sy)
    for x, y in ((-.2, -1.45), (1.68, -.1), (-1.68, .1), (.9, -1.45)): lay(cutout(fleur(.20), .035, g, .008), (x, y, .0), R.uniform(0, 6))
    def crown():
        ring(.60, [(0, 0), (.06, .02), (.075, .1), (.06, .20), (0, .22), (-.03, .1), (0, 0)], g); tier(.50, 1.02, .05, nv, .22, .70)
        S = np.array(smoothpts([(.60, .10), (.76, .42), (.93, .74), (.86, 1.04), (.52, 1.20), (.0, 1.16)], 8, False))
        for q in range(4):
            th = .55 + q * PI / 2; c, n = math.cos(th), math.sin(th)
            for w in (-.055, 0, .055): tube([(r * c - w * n, r * n + w * c, z) for r, z in S], .062, g)
            for w in (-.085, .085):
                D = np.r_[0, np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))]
                for d in np.arange(.08, D[-1] - .1, .068): r, z = np.interp(d, D, S[:, 0]), np.interp(d, D, S[:, 1]); a, b = np.interp(d + .02, D, S[:, 0]) - r, np.interp(d + .02, D, S[:, 1]) - z; k = math.hypot(a, b); r += .05 * b / k; z -= .05 * a / k; ball(.032, (r * c - w * n, r * n + w * c, z), iv)
            wrap(cutout(fleur(.20), .035, g, .008), .60, th + PI / 4, .40, .0, slope=.2); ball(.055, on(.675, th + PI / 4, .11), fon('#c8202a'), (1, 1, 1))
            for sx in (-1, 1): tube([on(.60 + .2 * (z - .1), th + PI / 4 + sx * a, z) for a, z in ((.12, .26), (.24, .27), (.31, .36), (.34, .46))], .011, iv); [ball(.019, on(.68, th + PI / 4 + sx * .36 + dx, .50 + dz), iv) for dx, dz in ((-.035, 0), (.035, 0), (0, .035), (0, -.03))]
        ball(.10, (0, 0, 1.20), g); stand(cutout(fleur(.60), .12, g, .03), (0, 0, 1.52), -.45)
    group(new(crown), (0, 0, 1.33), s=1.06)
def pillow(w, d, h, m, g, tassels=True, quilted=True, dots=True, mid=.42, p=3.2, e=.55, q=.035):
    Q = q
    def f(sgn):
        def q(U, W):
            x, y = (U - .5) * 2, (W - .5) * 2; X = x * w / 2 * (1 - .10 * (1 - y * y) * 1.0 + .03 * np.abs(y)); Y = y * d / 2 * (1 - .10 * (1 - x * x) + .03 * np.abs(x)); k = np.clip((1 - np.abs(x) ** p) * (1 - np.abs(y) ** p), 0, 1) ** e; Z = h * mid + sgn * k * h * (.94 - mid)
            if sgn > 0 and quilted: a, b = (x * 2.5 + y * 2.0) % 1, (x * 2.5 - y * 2.0) % 1; gv = lambda t: np.exp(-(np.minimum(t, 1 - t) / .06) ** 2); Z = Z - Q * np.maximum(gv(a), gv(b)) * k + .03 * np.sin(a * PI) * np.sin(b * PI) * k
            if sgn < 0: Z = np.maximum(Z, .0)
            return X, Y, Z
        return q
    top = grid(f(1), 150, 130, m); grid(f(-1), 150, 130, m)
    if dots:
        for i in range(-6, 7):
            for j in range(-6, 7):
                if (i + j) % 2: continue
                x, y = i / 5, j / 4
                if abs(x) < .93 and abs(y) < .93: X, Y, Z = f(1)(np.array(x / 2 + .5), np.array(y / 2 + .5)); ball(.027, (float(X), float(Y), float(Z) + .012), g)
    E = [f(1)(np.array(a), np.array(b)) for a, b in [(t, 0) for t in np.linspace(0, 1, 40)] + [(1, t) for t in np.linspace(0, 1, 40)] + [(1 - t, 1) for t in np.linspace(0, 1, 40)] + [(0, 1 - t) for t in np.linspace(0, 1, 40)]]; E = [(float(a) * 1.01, float(b) * 1.01, float(c)) for a, b, c in E]; rope(E, .062, g, 4.2, True)
    if tassels:
        for sx in (-1, 1):
            for sy in (-1, 1):
                x, y = sx * w * .53, sy * d * .53; ball(.12, (x, y, h * .42), g); ring(.07, [(.0, 0), (.035, .03), (0, .06)], g).location = (x, y, h * .42 - .17)
                for i in range(22): a = i / 22 * TAU + R.random() * .2; q = R.uniform(.12, .22); tube([(x, y, h * .42 - .08), (x + .07 * math.cos(a), y + .07 * math.sin(a), h * .42 - .18), (x + q * math.cos(a), y + q * math.sin(a), .03)], .017, g, kind='NURBS')

def tiedye(w=1024, h=300, s=0):
    y, x = np.mgrid[0:h, 0:w]; u = np.cos(x / w * TAU) * 1.6, np.sin(x / w * TAU) * 1.6; v = y / h; C = np.array([[242, 122, 38], [240, 86, 120], [246, 190, 66], [88, 170, 92], [244, 140, 60]]); a = np.stack([noise(u[0] * 1.3 + i * 9.1 + v * .5, u[1] * 1.3 + v * 1.5 + i * 3.7, s + i) + (.12 if i in (0, 4) else 0) for i in range(5)], -1); a = np.exp(a * 5.5); a /= a.sum(-1, keepdims=True); return Image.fromarray((a @ C).clip(0, 255).astype(np.uint8))
@cake('031', el=20)
def daisies():
    w, ye, gn = fon('#fbf7ec'), fon('#f2a51c'), fon('#2f7a3c'); lay(cutout([circle(1.85)], .07, mat('fondant', img=tiedye(512, 512, 5))), (0, 0, -.035), 0, 0)
    o = bpy.context.scene.collection.objects[-1]; o = apply(o); V = verts(o); l = o.data.uv_layers.new(name='UV'); idx = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get('vertex_index', idx); l.data.foreach_set('uv', (V[:, :2] / 3.8 + .5)[idx].astype(np.float32).ravel())
    tier(1.22, 1.3, 0, mat('fondant', img=tiedye(s=1)), .12); tier(.85, 1.0, 1.3, mat('fondant', img=tiedye(s=3)), .1); rope([on(1.24, a, .45) for a in np.linspace(0, TAU, 90, endpoint=False)], .035, gn, 5, True); pearls(.89, 1.36, w, .05)
    for i in range(26): place(daisy(.19, w, ye, 11), 1.24, i / 26 * TAU, .2 + .02 * (i % 2), 1.25, i, .03)
    place(daisy(.42, w, ye), .95, .25, 1.55, 1.3, 0, .05); place(daisy(.38, w, ye), .87, .95, 1.95, 1.3, .2, .06); place(daisy(.22, w, ye), .87, .12, 2.05, 1.35, .4, .03); place(daisy(.22, w, ye), .87, .52, 2.28, 1.3, .1, .03); put(daisy(.42, w, ye), (0, 0, 2.31))

@cake('048', el=13)
def chevrons():
    g = fon('#55565f'); stand_china(1.7, .7); r = .98; tier(r, 1.95, 0, g, .07)
    n = 14; per = TAU / n
    def zig(z0, wd, m, lift=.0, amp=.2):
        P = []; k = 24
        def f(U, W): th = U * TAU; a = np.abs(((th / per) % 1) - .5) * 2; q = r + .024 + lift; return q * np.sin(th), -q * np.cos(th), z0 + amp * (a - .5) + (W - .5) * wd
        o = grid(f, n * k, 3, m, uv=False, thick=.024); soft(o, .008, 2)
    for z0, c, wd in ((1.36, '#f5e6ec', .2), (.95, '#e6a9c8', .22), (.54, '#e98cb4', .22)): zig(z0, wd, fon(c))
    for z0, c, wd in ((1.16, '#2b2a30', .2), (.75, '#2b2a30', .2), (.34, '#2b2a30', .2)):
        zig(z0, wd, fon(c), -.012)
        for i in range(n * 8): th = (i + .5) / (n * 8) * TAU; a = abs(((th / per) % 1) - .5) * 2; ball(.017, on(r + .026, th, z0 + .2 * (a - .5) + (.045 if i % 2 else -.045)), fon('#f7cf3d'))
    band(r, .0, .2, g, .025)
    place(flower(fon('#f1dc3c'), .56, ((8, 1, .22), (7, .86, .5), (6, .64, .85), (5, .4, 1.2)), stamens(.5, fon('#d9b21e'), 20, .06), .22, .42, .52), 1.0, .85, 1.5, 1.2, 0, .08)

@cake('034', el=24)
def giant_cupcake():
    li, pk, hot = mat('cream', '#b9a2e2'), fon('#e8559a'), fon('#e8337f'); board(2.55, edge=True); tier(.85, 1.0, 0, pk, .03, 1.12, lambda th, v: .055 * np.sin(th * 26), 312, 24)
    z = 1.0; tier(1.0, 1.0, z - .06, li, .5, .6)
    for rr, zz, n, s, t in ((.98, 1.18, 8, .60, 1.25), (.74, 1.66, 6, .60, .85), (.30, 2.02, 3, .56, .35)):
        for i in range(n): a = (i + (n % 2) * .5) / n * TAU + rr; o = rosette(s, li, (0, 0, 0), turns=2.6); place(o, rr, a, zz, t, R.uniform(0, 6), -.10)
    b = lambda p: butterfly(.17, hot, p)
    for a, zz, r in ((-.55, 2.25, .62), (.25, 1.9, .96), (.95, 1.75, 1.0), (-1.1, 1.65, 1.08)): b(on(r, a, zz))
    for ringr, n, off in ((2.10, 15, 0),):
        for i in range(n): cupcake(on(ringr, i / n * TAU + off, 0), .40, pk, li, lambda p: butterfly(.17, hot, p))

def butterfly(s, m, p):
    o = [put(petal(s, s * .55, m, .1, .1, .03, 0, .01), (0, 0, 0), (.5, 0, a)) for a in (.75, 2.2, -.75, -2.2)] + [ball(s * .12, (0, 0, .02), m, (.6, 2.4, .6))]; return group(o, p, (.4, 0, R.uniform(-.5, .5)))

@cake('023', el=17)
def bigtop():
    rd, wh, bl, ye, gn, gy = fon('#d8262b'), fon('#fbf4e6'), fon('#1d8fc6'), fon('#f8cf25'), fon('#8ecb2b'), fon('#8c8f98'); board(1.75, '#8ecb2b', m=gn); ring(1.75, [(0, -.07), (.03, -.05), (.03, -.02), (0, 0)], rd)
    tier(1.15, .95, 0, rd, .08); n = 8
    for i in range(n): a = (i + .5) / n * TAU; wrap(cutout([[(-.24, .84), (.24, .84), (.13, .02), (-.13, .02)]], .03, bl), 1.15, a, 0); wrap(cutout([star(.21)], .045, ye), 1.17, i / n * TAU, .45); ball(.075, on(1.12, a, .93), gn)
    tier(.66, .72, .95, wh, .03);
    for i in range(8): a = (i + .5) / 8 * TAU; wrap(cutout([[(-.12, 0), (.12, 0), (.2, .7), (-.2, .7)]], .04, rd if i % 2 else wh), .67, a, .96)
    wrap(cutout([[(-.17, 0), (.17, 0), (.03, .62), (-.03, .62)]], .02, fon('#1d1a1c')), .7, 0, .96)
    k = 16
    def cone(i):
        def f(U, W): a = (i + U) / k * TAU; q = .92 * (1 - W) ** .82 + .02; q = q * (1 - .03 * np.cos((U - .5) * PI) ** 2 * (1 - W)); return q * np.sin(a), -q * np.cos(a), 1.72 + .85 * W
        return grid(f, 8, 20, rd if i % 2 else wh, thick=.03, uv=False)
    [cone(i) for i in range(k)];
    for i in range(k): wrap(cutout([[(-.17, .1), (.17, .1)] + [(.17 * math.cos(t), -.12 * math.sin(t)) for t in np.linspace(0, PI, 14)]], .04, gn), .9, (i + .5) / k * TAU, 1.68, .02)
    stand(cutout([rect(.42, .5)], .07, ye), (0, 0, 2.78)); stand(text('1', .42, rd, 'bold', .05), (0, -.06, 2.78))
    for sx in (-1, 1):
        P = [(sx * .82, -.35, .9), (sx * 1.32, -.3, 2.6)]; tube(P, .055, wh); D = np.array(P[1]) - np.array(P[0]); tube([np.array(P[0]) + D * t + np.array([math.cos(t * 50) * .035, math.sin(t * 50) * .035, 0]) for t in np.linspace(0, 1, 260)], .032, bl); ball(.1, P[1], bl)
    cs = [rd, ye, gn, bl, fon('#f08a24'), fon('#7b3fa8')]
    for sx in (-1, 1):
        for i in range(5): t = (i + .5) / 5; x = 1.3 + (.24 - 1.3) * t; z = 2.6 - .25 * math.sin(t * PI) + .25 * t; stand(cutout([[(-.12, .06), (.12, .06), (0, -.2)]], .03, cs[(i + (sx > 0) * 2) % 6]), (sx * x, -.28, z), 0)
        tube([(sx * (1.3 - 1.06 * t), -.27, 2.67 - .25 * math.sin(t * PI) + .25 * t) for t in np.linspace(0, 1, 20)], .015, wh)
    elephant((0, -.86, .95), .52, gy); lion((.85, -1.45, 0), .5); ball(.17, (-1.05, -1.2, .17), fon('#6a35a8'))
def eyes(x, y, z, s, m=None): [ball(s, (sx * x, y, z), fon('#ffffff')) for sx in (-1, 1)]; [ball(s * .55, (sx * x, y - s * .7, z), mat('gloss', '#141218')) for sx in (-1, 1)]
def elephant(p, s, m):
    pk = fon('#c9a5ad')
    def f():
        ball(.42, (0, 0, .42), m, (1, .9, 1)); ball(.36, (0, -.12, .98), m); eyes(.13, -.45, 1.06, .05)
        for sx in (-1, 1): put(ball(.34, (0, 0, 0), m), (sx * .45, .02, 1.02), (0, 0, sx * -.35), (.33, .07, .34)); put(ball(.25, (0, 0, 0), pk), (sx * .47, -.04, 1.0), (0, 0, sx * -.35), (.22, .05, .23)); ball(.15, (sx * .26, -.42, .14), m, (1, 1.5, 1)); ball(.14, (sx * .36, -.3, .5), m, (.8, 1.2, 1))
        tube([(0, -.4, .92), (0, -.56, .75), (0, -.6, .5), (.02, -.68, .34), (.06, -.82, .36)], .11, m, radii=[1.1, 1, .85, .7, .6], kind='NURBS')
    group(new(f), p, (0, 0, 0), s)
def lion(p, s):
    a, b = fon('#e2a63f'), fon('#6b3a1a')
    def f():
        ball(.4, (.55, .1, .34), a, (1.7, .85, .85)); tube([(1.1, .1, .3), (1.5, -.1, .15), (1.7, -.3, .1)], .06, a, kind='NURBS'); ball(.12, (1.72, -.34, .1), b)
        [tube([(-.1 + .0 * i, -.05, .5), (-.1 + .3 * math.cos(t) * R.uniform(.9, 1.15), -.12 + .1 * R.random(), .5 + .3 * math.sin(t)), (-.1 + .5 * math.cos(t), -.02, .5 + .46 * math.sin(t))], .07, b, radii=[1, 1, .3], kind='NURBS') for i, t in enumerate(np.linspace(0, TAU, 30, endpoint=False))]
        ball(.32, (-.1, -.2, .5), a, (1, .85, .95)); eyes(.0, 0, 0, .001); [ball(.045, (-.1 + sx * .12, -.47, .57), mat('gloss', '#141218')) for sx in (-1, 1)]; [ball(.1, (-.1 + sx * .08, -.46, .4), fon('#f0c878'), (1, .7, .8)) for sx in (-1, 1)]; ball(.05, (-.1, -.53, .46), b); [ball(.12, (-.15 + sx * .28, -.42, .1), a, (1, 1.5, .8)) for sx in (-1, 1)]
    group(new(f), p, (0, 0, .15), s)

@cake('047', el=46, az=5)
def giftbox():
    g = lambda c: mat('gloss', c); W, D, H = 2.5, 2.2, 1.05; board_sq(3.1, 2.9); P_, W_, Y_, G_, B_ = '#f43f93', '#f8f3ea', '#f7b91c', '#8cc63a', '#1f9cc2'; cs = [P_, W_, Y_, B_, B_, B_, B_, W_, P_, P_, W_, Y_, G_, B_, B_, B_, B_, W_, P_, P_, W_, Y_, G_, B_, B_, B_, B_, Y_]
    def f(d, i):
        n = len(cs)
        for k, c in enumerate(cs): d.rectangle([k / n * 1024, 0, (k + 1) / n * 1024, 8], fill=c)
    slab(W, D, H, 0, mat('gloss', img=paint(1024, 8, '#fff', f)), .16, disp=lambda V: V + np.c_[np.zeros(len(V)), np.zeros(len(V)), .012 * np.sin(V[:, 0] * len(cs) / W * PI) ** 2])
    t = g('#25a3c6'); rb = lambda x: (H + .015) if abs(x) < W / 2 - .16 else H + .015 - .16 + math.sqrt(max(0, .16 ** 2 - (abs(x) - W / 2 + .16) ** 2))
    P = [(-W / 2 - .02, 0, z) for z in np.linspace(.02, H - .16, 8)] + [(x, 0, rb(x)) for x in np.linspace(-W / 2 - .0, W / 2 + .0, 60)] + [(W / 2 + .02, 0, z) for z in np.linspace(H - .16, .02, 8)]; ribbon(P, .34, t, .03, (0, 1, 0))
    b = bow(.88, t, False, fat=.85); put(b, (0, -.05, H + .2), (-1.0, 0, 0)); tag = lay(cutout([petals5(.36, 6, .82), circle(.035, 16, 0, -.27)], .04, fon('#f5e3a8')), (.45, .95, H + .32), .1); tag.rotation_euler = (.75, 0, -.1)

@cake('037', el=14)
def paris():
    pk, wh, g = fon('#f3a3bd'), fon('#fbf4ee'), gold(); stand_china(1.5, .5, wavy=False); tier(1.12, 1.2, 0, pk, .1)
    for i in range(17): ruffle(1.1, .02 + i * .068, pk, .1, .10, 46, .038)
    tier(.76, 1.1, 1.2, wh, .08); pearls(.79, 1.24, wh, .035)
    for i in range(22):
        for j in range(5): ball(.026, on(.763, (i + (j % 2) * .5) / 22 * TAU, 1.36 + j * .18), g, (1, 1, 1))
    wrap(text('BABY', .34, g, 'bold', .05), .78, 0, 1.92)
    eiffel((0, .1, 2.3), 1.35, g)
    for i, (x, y, z, s) in enumerate(((.36, -.12, 2.3, .24), (.32, -.1, 2.54, .19), (.55, .1, 2.3, .16))): giftlet((x, y, z), s, fon('#f7c5d5') if i % 2 == 0 else wh, wh if i % 2 == 0 else pk, i * .4)
def giftlet(p, s, m, r, a=0):
    def f(): slab(1, 1, .9, 0, m, .08, n=6); band_ = [slab(1.03, .18, .92, 0, r, .03, n=6), slab(.18, 1.03, .92, 0, r, .03, n=6)]; put(loops(.5, r, 8, .22), (0, 0, .9))
    group(new(f), p, (0, 0, a), s)
def eiffel(p, h, m):
    def f():
        prof = lambda z: .25 * math.exp(-z * 3.4) + .018
        for sx in (-1, 1):
            for sy in (-1, 1): tube([(sx * prof(z), sy * prof(z), z) for z in np.linspace(0, .97, 30)], .03, m, radii=np.linspace(1, .35, 30))
        for z, k in ((.27, 1.25), (.5, 1.3)): q = prof(z) * k; slab(q * 2.2, q * 2.2, .035, z, m, .008, n=3)
        for i in range(14):
            z0, z1 = i / 14 * .9 + (.05 if i else .12), (i + 1) / 14 * .9 + .05; a, b = prof(z0), prof(z1)
            for s in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                for k in (-1, 1): p0 = np.array([s[0] * a + (s[0] == 0) * a * k, s[1] * a + (s[1] == 0) * a * k, z0]); p1 = np.array([s[0] * b - (s[0] == 0) * b * k, s[1] * b - (s[1] == 0) * b * k, z1]); tube([p0, p1], .011, m)
        for s in range(4): a = s * PI / 2; tube([(math.cos(a) * .24 * 1 - math.sin(a) * .2 * math.cos(t), math.sin(a) * .24 + math.cos(a) * .2 * math.cos(t), .02 + .2 * math.sin(t)) for t in np.linspace(0, PI, 16)], .016, m)
        tube([(0, 0, .9), (0, 0, 1.06)], .013, m)
    group(new(f), p, (0, 0, .5), h)
