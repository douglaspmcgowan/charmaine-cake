"""cakes_d.py: the rest."""
from kit import *
from cakes_a import cake, WHITE, BLACK, monogram, pillow, eyes, leaf, butterfly
from cakes_b import eye5, crown, bootie, dots
from cakes_c import star6, dome
CAKES = __import__('cakes_a').CAKES
def shaped(P, h, m, bev=.1, z=0): return put(cutout([P], h, m, bev), (0, 0, z + h / 2))   # a flat cake cut to an outline
def top_text(s, size, m, x, y, z, a=0, f='hand'): return lay(text(s, size, m, f, .035), (x, y, z), a)

@cake('019', el=42, az=-16)
def controller():
    b, k = mat('gloss', '#1c35c4'), mat('gloss', '#141218'); board_sq(3.9, 3.0); R1 = [(0, .62), (.5, .66), (.62, .78), (1.08, .8), (1.28, .62), (1.5, .1), (1.66, -.55), (1.56, -1.0), (1.22, -1.02), (.92, -.6), (.68, -.38), (.36, -.44), (0, -.36)]; P = R1 + [(-x, y) for x, y in R1[1:-1]][::-1]; O = smoothpts(P, 7); shaped(O, .62, b, .24); T = .62
    for sx in (-1, 1): tier(.25, .06, T - .01, b, .03).location = (sx * .42, -.12, 0); tier(.2, .10, T + .04, k, .05).location = (sx * .42, -.12, 0); lay(cutout([circle(.16, 32)], .03, k), (sx * .42, -.12, T + .14)); shaped([(sx * x, y) for x, y in rrect(.42, .2, .08, .86, .84)][::sx], .34, k, .06, .1)
    c = .055; X = [(-c, -.2), (c, -.2), (c, -c), (.2, -c), (.2, c), (c, c), (c, .2), (-c, .2), (-c, c), (-.2, c), (-.2, -c), (-c, -c)]; lay(cutout([X], .08, k, .02), (-.95, .3, T + .02))
    for (dx, dy), col, sh in (((0, .19), '#36b37e', [(0, .055), (-.05, -.035), (.05, -.035)]), ((.19, 0), '#ef5350', circle(.045, 20)), ((0, -.19), '#7aa7f0', star(.055, .4, 4)), ((-.19, 0), '#f08ac0', rect(.075, .075))): lay(cutout([circle(.085, 28)], .07, k, .02), (.95 + dx, .3 + dy, T + .02)); lay(cutout([sh], .015, fon(col), .003), (.95 + dx, .3 + dy, T + .095))
    for x in (-.16, .16): lay(cutout([rrect(.16, .07, .02)], .04, k), (x, .22, T));
    lay(cutout([circle(.07, 28)], .04, k), (0, .02, T)); [ball(.03, (sx * .95 + (0 if q else 0), .5, T + .0), b) for sx in () for q in ()]; g = [fon(c) for c in ('#f2b21c', '#7b3fa8', '#3a9a4a', '#e8437f')]
    for i, (w, x) in enumerate((('Happy', -.62), ('Birthday', .48))): write(w, .36, g[i * 2], (x, -1.27, .03))

@cake('020', el=18)
def frozen():
    def fade(d, i): a = np.linspace(0, 1, 256)[:, None, None]; i.paste(Image.fromarray(np.broadcast_to((np.array([206, 238, 246]) * (1 - a) + np.array([112, 190, 216]) * a), (256, 8, 3)).astype(np.uint8)))
    w, pu, gn, g = fon('#fcfaf5'), fon('#5b2f9a'), fon('#2d7a45'), fon('#f2b92c'); board(1.75, '#eef4f6'); tier(1.35, 1.1, 0, mat('fondant', img=paint(8, 256, '#fff', fade)), .14); r = random.Random(3)
    for i in range(30): wrap(cutout([star6(.13 + .05 * (i % 2))], .025, w, .008), 1.355, i / 30 * TAU, .14 + .05 * (i % 2), rot=i)
    for i in range(16): wrap(cutout([star6(.24 + .08 * r.random())], .03, w, .009), 1.355, i / 16 * TAU + .1, .5 + .2 * (i % 2), rot=i * .7)
    for i in range(46): a = i / 46 * TAU; lay(cutout([petals5(.09, 6)], .03, w), (.72 * math.cos(a), .72 * math.sin(a), 1.1 + .02 * (i % 2)), i)
    lay(cutout([smoothpts([(.58 * math.cos(a) * (1 + .1 * math.sin(3 * a)), .58 * math.sin(a)) for a in np.linspace(0, TAU, 14, endpoint=False)], 5)], .03, mat('gloss', '#2f7fd0')), (0, 0, 1.1))
    for i, x in enumerate((-.62, -.34, 0, .34, .62)):
        h = 1.0 if i == 2 else .72; z = 1.1 + (.55 if i == 2 else .5); tube([(x, .2, 1.05), (x, .2, z + h * .6)], .02, w); stand(cutout([[(-.15, h), (.15, h), (0, 0)] if i != 2 else [(-.19, h), (.19, h), (.19, .15), (0, 0), (-.19, .15)]], .035, pu if i % 2 == 0 else gn), (x, .18, z)); stand(cutout(fleur(.12), .03, g, .007), (x, .15, z + h * .62)) if i != 2 else stand(text('4', .42, g, 'hand', .03), (0, .15, z + h * .6))
    sn = (-.36, -.32, 1.12); [ball(q, (sn[0], sn[1], sn[2] + z), w) for q, z in ((.14, .1), (.11, .28), (.10, .44))]; tube([(sn[0], sn[1] - .09, sn[2] + .44), (sn[0] - .02, sn[1] - .24, sn[2] + .43)], .025, fon('#ee7a2a'), radii=[1, .2]); [ball(.013, (sn[0] + x, sn[1] - .10, sn[2] + z), fon(BLACK)) for x, z in ((-.035, .48), (.035, .48), (0, .3), (0, .22))]; [tube([(sn[0] + s * .1, sn[1], sn[2] + .3), (sn[0] + s * .25, sn[1] - .03, sn[2] + .4)], .012, fon('#6b4426')) for s in (-1, 1)]
    for i in range(9): h = r.uniform(.25, .55); c = tube([(.22 + .3 * r.random(), -.3 + .4 * r.random(), 1.08), (.24 + .34 * r.random(), -.28 + .4 * r.random(), 1.1 + h)], .055, mat('china', '#bfe6f4'), radii=[1, .1], res=1)

@cake('027', el=18)
def film():
    w, k, s = fon('#f7f1e6'), fon(BLACK), fon('#b9bcc2'); board(1.8, m=mat('silver', '#c9ccd2')); tier(1.3, 1.1, 0, w, .15); band(1.3, .0, .32, k, .025); [wrap(cutout([rrect(.24, .19, .02)], .02, w), 1.325, (i + .5) / 24 * TAU, .16) for i in range(24)]
    def reel(r, m, t=.12): o = [cutout([circle(r, 60), circle(r * .13, 20)] + [circle(r * .21, 24, r * .56 * math.cos(a), r * .56 * math.sin(a)) for a in np.linspace(0, TAU, 5, endpoint=False)], t * .3, m, .01).__class__ and cutout([circle(r, 60), circle(r * .13, 20)] + [circle(r * .21, 24, r * .56 * math.cos(a), r * .56 * math.sin(a)) for a in np.linspace(0, TAU, 5, endpoint=False)], t * .3, m, .01)]; o2 = put(cutout([circle(r * .9, 60)], t * .5, k if m is not k else fon('#2b2930')), (0, 0, -t * .35)); return group(o + [o2])
    for q in [reel]: a = q(.42, k); a.location = (-.95, -.28, 1.46); a.rotation_euler = (1.25, 0, -.25)
    a = reel(.36, w); place(a, 1.4, .1, .36, 1.35, 0, .05); a = reel(.27, k); place(a, 1.55, -1.0, .24, 1.2, .4, .05)
    P = [(-.62 + 1.75 * t, -.60 + .10 * math.sin(t * 5), 1.17 + .07 * math.sin(t * 7 + 1)) for t in np.linspace(0, 1, 40)]; f = ribbon(P, .26, k, .02, (0, .55, .8)); [ball(1, (P[i][0], P[i][1] + d * .058 - .014, P[i][2] + d * .085 + .012), w, (.02, .013, .012)) for i in range(1, 39, 2) for d in (-1, 1)]
    for i, th in enumerate(np.linspace(-1, 1, 7)): x = th * .75; y = .25 + .25 * math.cos(th * 1.5); z = 1.95 + .22 * math.cos(th * 1.4) + (.06 if i % 2 else 0); tube([(x, y, 1.05), (x, y, z)], .018, w); stand(cutout([star(.2)], .05, k), (x, y - .03, z)); stand(cutout([star(.10)], .02, w), (x, y - .06, z))
    c = [slab(.5, .05, .34, 0, k, .012, n=6), put(slab(.5, .05, .09, 0, k, .01, n=6), (.0, 0, .36), (0, -.2, 0))] + [stand(cutout([[(-.04, -.035), (.02, -.035), (.06, .035), (0, .035)]], .012, w, .003), (-.18 + i * .12, -.03, .425 + (-.18 + i * .12) * .2), 0) for i in range(4)] + [stand(cutout([rect(.42, .012)], .01, w, .002), (0, -.03, z)) for z in (.1, .19, .27)]; group(c, on(1.52, .95, 0), (.0, 0, .75), 1.15)

@cake('028', el=44, az=16)
def crayons():
    y, g, dg, r, w = fon('#f8b51a'), fon('#1f8a3a'), fon('#12602a'), fon('#d32a2c'), fon('#fcf7ec'); board_sq(3.0, 4.1); W, L, H = 2.1, 3.1, .72
    def art(d, i):
        s = 300; f = lambda P: [((x / W + .5) * W * s, (.5 - y / L) * L * s) for x, y in P]
        for dy, c in ((0, '#1f8a3a'), (-.085, '#f8b51a'), (-.13, '#1f8a3a'), (-.215, '#f8b51a'), (-.26, '#1f8a3a')): d.polygon(f([(-W / 2, .02 + dy), (0, -1.12 + dy), (W / 2, .02 + dy), (W / 2, -9), (-W / 2, -9)]), fill=c)
    slab(W, L, H, 0, mat('fondant', img=paint(int(W * 300), int(L * 300), '#f8b51a', art)), .1); T = H + .0
    cs = ('#23389a', '#c8202a', '#ee6a24', '#6b3fa0', '#1f8a3a'); ov = smoothpts([(-.78, 1.5), (-.72, 1.05), (0, .82), (.72, 1.05), (.78, 1.5)], 8, False); lay(cutout([ov + [(.78, 1.56), (-.78, 1.56)]], .03, dg), (0, 0, T))
    for i, c in enumerate(cs): x = (i - 2) * .29; crayon((x, 1.02, T + .1), .95, fon(c), 0)
    lay(cutout([[(-.72, .1), (.72, .1), (.64, 0), (.72, -.1), (-.72, -.1), (-.64, 0)]], .035, r), (0, .48, T)); write('Happy Birthday', .19, w, (0, .48, T + .045)); lay(cutout([circle(.29)], .04, r), (0, -.36, T)); top_text('1', .42, w, 0, -.36, T + .04, 0, 'bold')
    for i, c in enumerate(('#ee6a24', '#1f8a3a', '#2aa6a0')): crayon((-.85 + i * .75, -1.84, .06), .5, fon(c), PI * 1.3)
def crayon(p, L, m, a):
    k = fon(BLACK); q = [tube([(0, 0, 0), (0, L * .72, 0)], L * .125, m), tube([(0, L * .72, 0), (0, L, 0)], L * .1, m, radii=[1, .28]), tube([(0, L * .1, 0), (0, L * .14, 0)], L * .13, k), tube([(0, L * .56, 0), (0, L * .60, 0)], L * .13, k)]; return group(q, p, (0, 0, a))

@cake('029', el=32, az=8)
def train():
    m, g, b, w = fon('#c3ead9'), fon('#a6d65c'), fon('#2f6fb8'), fon(WHITE); board_sq(3.6, 2.9, '#f3e3de'); slab(3.0, 2.1, .85, 0, m, .14); T = .85
    for i, s in enumerate(('On your', 'Christening day')): write(s, .42, b, (-.15, .2 - i * .46, T + .015))
    def car(a, eng=False):
        x, y, r = a; o = [slab(.36, .24, .2, .08, g, .03, n=5)] + [stand(cutout([circle(.065, 24)], .04, w), (sx * .11, -.13, .07)) for sx in (-1, 1)] + [stand(cutout([circle(.03, 16)], .02, b), (sx * .11, -.155, .07)) for sx in (-1, 1)]
        if eng: o += [slab(.17, .22, .22, .26, g, .03, n=4), tube([(-.1, 0, .25), (-.1, 0, .43)], .04, b), ball(.09, (.0, -.0, .55), fon('#7aa7e0'))]
        else: o += [ball(.075, (0, 0, .33), fon('#7aa7e0')), ball(.055, (0, 0, .43), fon('#7aa7e0'))] + [ball(.02, (s * .045, 0, .475), fon('#7aa7e0')) for s in (-1, 1)]
        group(o, (x, y, T), (0, 0, r))
    P = [(-1.2 + i * .4, .8, 0) for i in range(6)] + [(1.17, .6, -.9), (1.3, .22, -1.5)]; [car(p, i == 7) for i, p in enumerate(P)]
    for x in (-1.15, -.85, .85, 1.15):
        for q, z, dx in ((.10, .14, 0), (.07, .27, 0), (.04, .33, -.05), (.04, .33, .05), (.045, .1, -.1), (.045, .1, .1)): ball(q, (x + dx, -1.06, z), b, (1, .5, 1))

@cake('030', el=48, az=-30)
def lipstick():
    k, s, y = fon('#1a1819'), mat('lustre', '#c9ccd2', rough=.3), fon('#f7c21c'); b_ = board_sq(2.9, 3.3, '#1a1819', m=fon('#201e1f')); b_.location.x += .42; r = .62
    P = lambda a, b, n=14: [(0, a + (b - a) * t, r + .0) for t in np.linspace(0, 1, n)]
    tube(P(-1.25, .12, 20), r, k, radii=[.86, .97] + [1] * 17 + [.98], res=14); tube(P(.10, .78), r * .97, s, res=14); tube(P(.2, .26, 3), r * .985, s, res=14); tube(P(.77, 1.72, 30), r * .80, y, radii=[1] * 21 + list(np.linspace(1, .50, 9) ** .6), res=14); o = group(apply_all([]), (0, 0, 0)); [group(wire(s_, .40, .015, gold(), 0)[0], (1.24, .95 - .42 * i_, .02)) for i_, s_ in enumerate(('This', 'is', '30'))]
    t = apply(text('LIPSTICK', .17, k, 'bold', .02)); V = verts(t); a = V[:, 0] / r; set_verts(t, np.stack([(r + V[:, 2]) * np.sin(a) * .985, .47 + V[:, 1], r + (r + V[:, 2]) * np.cos(a) * .985], -1))
def apply_all(o): return o

@cake('032', el=12)
def pearlsdrape():
    w, p = fon('#f7f0e0'), fon('#fdf8ec', rough=.18); s = silver(); ring(1.3, [(-1.3, 0), (-.1, 0), (.03, -.03), (.06, -.08), (0, -.14), (0, -.5), (.05, -.56), (.03, -.62), (-1.3, -.62)], mat('silver', '#cfd2d6', bump=6)); z = 0
    for r, h, n in ((1.05, .82, 7), (.8, .82, 6), (.55, .8, 5)):
        tier(r, h, z, w, .09); pearls(r + .02, z + .04, p, .038)
        for i in range(n): a0, a1 = i / n * TAU, (i + 1) / n * TAU; drape(r, z + h * .93, w, a0, a1, .2, 3, .17); [ball(.022, on(r + .06, a0 + (a1 - a0) * t, z + h * .9 - .30 * math.sin(t * PI) - .19), p) for t in np.linspace(0, 1, 18)]; put(rose(.085, w), on(r + .05, a0, z + h * .93), (1.1, 0, a0))
        z += h
    for x, a, q in ((-.12, .35, .2), (.13, -.4, .2)): o = tube([(q * math.cos(t), 0, q * math.sin(t)) for t in np.linspace(0, TAU, 60, endpoint=False)], .026, s, True); put(o, (x, 0, z + .2), (0, 0, a))
    o = ball(1, (.13, 0, z + .46), mat('china', '#e6f0f6'), (.065, .065, .06), 8); [ball(.018, (.13 + .05 * math.cos(a), .05 * math.sin(a), z + .43), s) for a in np.linspace(0, TAU, 6, endpoint=False)]

@cake('033', el=52, az=-30)
def book():
    p, g, w = fon('#3a1f52'), gold(), fon('#f3ead6'); board_sq(3.9, 3.7, m=mat('lustre', '#c9a23a', bump=5)); W, L, H = 2.0, 2.7, .5
    def pg(d, i):
        for y in range(128): c = R.randint(-20, 10); d.line([0, y, 8, y], fill=(238 + c // 2, 228 + c, 205 + c))
    q = [slab(W - .12, L - .14, H, .05, w, .05), slab(W, L, .07, 0, p, .025), slab(W, L, .08, H + .02, p, .03)]; ribbon([(-W / 2 - .02 - .06 * math.sin(t * PI), 0, .03 + (H + .03) * t) for t in np.linspace(0, 1, 16)], L, p, .06, (0, 1, 0)); T = H + .1
    for z in np.linspace(.1, H, 9): [tube([(-W / 2 + .1, s * (L / 2 - .066), z), (W / 2 - .07, s * (L / 2 - .066), z)], .006, fon('#cfc0a2'), res=1) for s in (-1,)]; tube([(W / 2 - .058, -L / 2 + .1, z), (W / 2 - .058, L / 2 - .1, z)], .006, fon('#cfc0a2'), res=1)
    for i, s in enumerate(('Fifty', 'Shades')): o, _ = wire(s, .42, .016, g, 0); group(o, (0, .95 - i * .42, T + .01))
    sh = smoothpts([(1.14 * x, 1.14 * y) for x, y in [(-.80, .62), (-.58, .70), (-.40, .42), (-.12, .20), (.22, .26), (.52, .14), (.80, -.10), (.84, -.30), (.66, -.38), (.28, -.34), (-.02, -.18), (-.30, .0), (-.42, -.12), (-.48, -.76), (-.62, -.76), (-.64, -.2), (-.76, .2)]], 6); lay(cutout([sh], .06, fon('#22a04a'), .02), (.0, -.45, T), -.1)
    k = mat('gloss', '#241019'); b = [tube([(0, 0, z) for z in np.linspace(0, 1.95, 40)], .34, k, radii=[1 if t < .55 else max(.36, 1 - .64 * min(1, (t - .55) / .17) ** 1.4) for t in np.linspace(0, 1, 40)], res=12), tube([(0, 0, 1.6), (0, 0, 1.98)], .135, g, res=8), ring(.345, [(0, .3), (.004, .31), (.004, .92), (0, .93)], fon('#eef1f4'), a0=-1.2, a1=1.2), ring(.35, [(0, .8), (.004, .81), (.004, .9), (0, .91)], fon('#2b62b0'), a0=-1.2, a1=1.2)]; group(b, (-1.55, -.55, 0), (0, 0, -.5))

@cake('035', el=20)
def communion():
    w, p, l = fon(WHITE), fon('#ec7fa8'), fon('#a78bd0'); lay(cutout([circle(1.75)], .16, p), (0, 0, -.08), 0, 0); tier(1.3, 1.0, 0, w, .13, disp=quilt(16, 2.6, .022));
    for i in range(16): wrap(cutout([petals5(.075)], .025, p), 1.3, (i + .5) / 16 * TAU, .39); ball(.018, on(1.335, (i + .5) / 16 * TAU, .39), w)
    pearls(1.33, .03, w, .035); [lay(cutout([petals5(.07)], .025, p if i % 2 else w), on(1.52, i / 34 * TAU, 0), i) for i in range(34)]
    for i in range(26): q = .45 * math.sqrt(i / 26); a = i * 2.4; put(eye5(.1, (p, l, w)[i % 3], fon('#f7d25a')), (q * 1.4 * math.cos(a), q * math.sin(a), 1.02), (R.uniform(-.3, .3), R.uniform(-.3, .3), a))
    [butterfly(.09, l, (x, -.3, 1.13)) for x in (-.6, .62)]; arm = lambda a: [(x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)) for x, y in ((-.055, .1), (-.06, .24), (-.17, .30), (-.13, .42), (-.05, .40), (0, .5), (.05, .40), (.13, .42), (.17, .30), (.06, .24), (.055, .1))]; s = mat('silver', '#c9ccd2'); stand(cutout([arm(0) + arm(-PI / 2) + arm(PI)[:0] + [(.055, -.1), (.07, -.62), (-.07, -.62), (-.055, -.1)] + arm(PI / 2)], .07, s, .018), (0, 0, 1.6)); [ball(.035, (x, -.05, 1.6 + z), s) for x, z in ((0, 0), (0, .33), (.33, 0), (-.33, 0))]

@cake('038', el=15)
def pram():
    w, b, sh = fon('#f5f6f6'), fon('#7fbfe0'), mat('fondant', '#f2f6f8', bump=2.5); lay(cutout([circle(1.7)], .1, fon('#dfe9f2')), (0, 0, -.05), 0, 0)
    for r, h, z in ((1.12, 1.05, 0), (.84, .95, 1.05)): tier(r, h, z, sh, .12); band(r, z + .06, z + .25, b, .02); pearls(r + .03, z + .04, w, .035); pearls(r + .02, z + .28, w, .022)
    def flake(s): return group([o for a in range(6) for o in [put(piped([(0, 0, 0), (0, s, 0)], .035, w, 5, 9, [1, .9, .5]), (0, 0, 0), (0, 0, a / 6 * TAU))] + [put(piped([(0, s * q, 0), (k * s * .26, s * (q + .2), 0)], .025, w, 5, 9, [1, .5]), (0, 0, 0), (0, 0, a / 6 * TAU)) for q in (.36, .6) for k in (-1, 1)]] + [ball(.06, (0, 0, .02), w)])
    place(flake(.4), 1.14, .72, .62, 1.4, .2, .05); place(flake(.34), .86, .85, 1.62, 1.4, .1, .05); place(flake(.2), 1.14, -.7, .7, 1.45, 0, .04); place(flake(.17), .86, -.5, 1.6, 1.45, 0, .04); place(flake(.15), 1.14, -.05, .5, 1.5, 0, .03)
    z = 2.2; body = smoothpts([(-.62, .55), (.55, .55), (.5, .2), (.2, .0), (-.25, .0), (-.55, .2)], 6); hood = [(-.62, .55), (0, .55)] + [(-.0 + .62 * math.cos(a), .55 + .62 * math.sin(a)) for a in np.linspace(PI / 2, PI, 16)]
    s = silver(); stand(cutout([body], .5, w, .08), (0, 0, z + .08)); stand(cutout([hood], .52, w, .08), (0, 0, z + .08)); [tube([(-.0 + .63 * math.cos(a) * q, -.27, z + .63 + .63 * math.sin(a) * q) for q in np.linspace(.1, 1, 6)], .014, b) for a in np.linspace(PI / 2, PI, 5)]; stand(cutout([petals5(.2, 8, .8)], .03, b), (-.02, -.26, z + .34)); stand(cutout([heart(.12)], .02, w), (-.02, -.285, z + .34))
    [ball(.03, (x, -.27, z + .63), w) for x in np.linspace(-.6, .55, 18)]; piped([(.55, -.0, z + .6), (.72, 0, z + .85), (.82, 0, z + 1.1), (.98, 0, z + 1.12), (1.0, 0, z + .98), (.9, 0, z + .95)], .05, w, 6, 6)
    for x in (-.32, .32):
        for y in (-.27, .27): tube([(x + .17 * math.cos(a), y, z + .1 + .17 * math.sin(a)) for a in np.linspace(0, TAU, 30, endpoint=False)], .03, s, True); [tube([(x, y, z + .1), (x + .16 * math.cos(a), y, z + .1 + .16 * math.sin(a))], .01, s, res=1) for a in np.linspace(0, TAU, 8, endpoint=False)]; ball(.04, (x, y - .02, z + .1), s)

@cake('039', el=18)
def dress():
    w, rd, k = fon('#f1f3e6'), fon('#c8242c'), gold(); board(2.35, '#f5f3ee', True)
    def pat(d, i):
        for _ in range(420):
            x, y = R.random() * 1400, R.random() * 700; c = R.choice(['#d9483b', '#2f86b5', '#3f9a5a', '#e8a53a', '#7d5a9a', '#38424f']); s = R.uniform(7, 15); t = R.randint(0, 4); a = R.random() * PI
            if t == 0: d.ellipse([x - s, y - s, x + s, y + s], outline=c, width=5)
            elif t == 1: d.line([x - s * math.cos(a), y - s * math.sin(a), x + s * math.cos(a), y + s * math.sin(a)], fill=c, width=6)
            elif t == 2: d.rectangle([x - s, y - s * .6, x + s, y + s * .6], fill=c)
            elif t == 3: d.polygon([(x, y - s), (x + s, y + s), (x - s, y + s)], fill=c)
            else: d.ellipse([x - s * .5, y - s * .5, x + s * .5, y + s * .5], fill=c)
    m = mat('fondant', img=paint(1400, 700, '#f1f3e6', pat)); Pz = smoothpts([(1.02, 0), (1.04, .3), (.93, .75), (.68, 1.18), (.40, 1.45), (.31, 1.58), (.36, 1.85), (.42, 2.1), (.36, 2.32), (.20, 2.42), (.13, 2.55), (.0, 2.58)], 6, False); Z = np.array(Pz)
    def f(U, W): i = np.rint(W * (len(Z) - 1)).astype(int); th = (U - .5) * TAU; q = Z[i, 0] * (1 + .045 * np.sin(th * 9) * np.clip(1 - Z[i, 1] / 1.4, 0, 1)); return q * np.sin(th), -q * np.cos(th) * .92, Z[i, 1]
    grid(f, 180, len(Z) - 1, m); band(.315, 1.50, 1.62, rd, .03); [ribbon([(x0 * (1 + t * .8), -.34 - .55 * t ** .75 - .03, 1.52 - .85 * t) for t in np.linspace(0, 1, 16)], .10, rd, .02, (1, 0, 0), [.7, 1, 1]) for x0 in (.12, .22)]; put(bow(.17, rd, False), (.15, -.36, 1.56)); [tube([(s * .17, -.05, 2.42), (s * .34, 0, 2.52), (s * .42, 0, 2.47)], .04, m, kind='NURBS') for s in (-1, 1)]; tube([(0, 0, 2.55), (0, 0, 2.72), (.08, 0, 2.8), (.0, 0, 2.88), (-.06, 0, 2.82)], .022, k, kind='NURBS')
    cr = mat('cream', '#fbf3e4'); [cupcake(on(1.72, i / 11 * TAU + .28, 0), .42, rd, cr, lambda p: ball(.10, (0, 0, 1.28), gold(), (1, 1, .6))) for i in range(11)]

@cake('040', el=24, az=-24)
def beltbox():
    r, k, s = fon('#c4161f'), mat('leather', '#17151a'), mat('silver', '#c4c7cd'); board_sq(3.1, 2.7, edge=True); slab(1.98, 1.5, .55, 0, r, .06); slab(2.06, 1.58, .50, .50, r, .13); T = 1.0
    P = [((.34 + .03 * a) * math.cos(a), (.34 + .03 * a) * math.sin(a), 0) for a in np.linspace(0, TAU * 2.6, 170)]; o = [ribbon(P, .34, k, .035, (0, 0, 1))]; group(o, (-.12, .12, T + .19)); x = -.12
    for sx in (-1, 1): stand(cutout([circle(.22, 50), circle(.14, 40)], .08, s, .025), (x + sx * .15, -.60 - .03 * sx, T + .23))
    ribbon([(x + .1, -.52, T + .19), (x + .5, -.42, T + .19), (x + .62, -.1, T + .19)], .32, k, .035)

@cake('041', el=18)
def storybook():
    w, bl, sk, ye, rd, gn = fon('#faf5ea'), fon('#2a66b8'), fon('#7fb6dc'), fon('#f3c22f'), fon('#cc2430'), fon('#3a8f5a'); lay(cutout([circle(1.8)], .07, w), (0, 0, -.035), 0, 0)
    for i, c in enumerate((ye, fon('#ee8a2c'), sk, bl)): lay(cutout([ways(arc(1.42 + i * .085, -2.5, -1.75), .075)], .02, c), (0, 0, 0)); lay(cutout([ways(arc(1.42 + i * .085, -.75, .1), .075)], .02, c), (0, 0, 0))
    def wv(d, i): i.paste(Image.fromarray((np.array([36, 92, 178]) + np.array([90, 90, 60]) * np.clip(noise(np.mgrid[0:256, 0:1024][1] / 26, np.mgrid[0:256, 0:1024][0] / 9), 0, 1)[..., None]).clip(0, 255).astype(np.uint8)))
    tier(1.22, 1.0, 0, w, .1); lay(cutout([circle(1.1)], .02, mat('fondant', '#2f6fc0', bump=5)), (0, 0, 1.0)); band(1.225, .0, .14, ye, .02); band(1.225, .14, .24, fon('#ee8a2c'), .02); band(1.225, .24, .44, sk, .02); band(1.225, .44, .5, fon(BLACK), .02)
    g, _ = wire('Oh, the places', .33, .02, bl, 1); [wrap(q, 1.23, 0, .73) for q in g]
    tier(.86, 1.52, 1.0, w, .10, .98); br = fon('#6b4230')
    ripples = lambda th, W: .03 * np.sin(th * 7) * (1 - W)
    ring(.86, [(0, 0), (.10, .015), (.16, .05), (.08, .07), (0, .10)], mat('fondant', '#2f6fc0', bump=5)).location.z = 1.0
    fish = lambda s: smoothpts([(-.34 * s, 0), (-.2 * s, .12 * s), (.05 * s, .15 * s), (.24 * s, .04 * s), (.4 * s, .16 * s), (.36 * s, 0), (.4 * s, -.16 * s), (.24 * s, -.04 * s), (.05 * s, -.14 * s), (-.2 * s, -.12 * s)], 5)
    at = lambda z: .86 + .12 * (z - 1) / 1.52
    for a, z, s, c in ((-.92, 2.22, .5, ye), (-.24, 1.96, .55, gn), (-.02, 1.80, .55, gn), (-.72, 1.62, .5, rd), (.86, 1.62, .5, ye)): wrap(cutout([[(-x * k, y) for x, y in fish(s)][::k]], .025, c) if (k := -1 if a > -.5 else 1) else None, at(z) + .005, a, z); ball(.016, on(at(z) + .035, a - .2 * s * (1 if a > -.5 else 1), z + .03), fon(BLACK))
    for t, a, z in (('One fish', -.36, 2.22), ('two fish', .42, 1.94)): wrap(text(t, .21, fon('#2a2422'), t=.012, bev=.003), at(z) + .004, a, z)
    P = [(-.34, .02), (-.36, .24), (-.30, .28), (.26, .28), (.34, .36), (.40, .34), (.36, .02)]; wrap(cutout([P], .04, rd), at(1.3), .30, 1.22); [wrap(cutout([circle(.085), circle(.035)], .035, fon('#f4ede0')), at(1.2) + .03, .30 + d / .86, 1.22) for d in (-.22, .22)]
    tier(.92, .42, 2.36, br, .2)                                                  # somebody asleep, tucked under a red blanket with ermine edges
    lift = lambda th: .30 * np.exp(-(th / .75) ** 2) - .06 * np.exp(-((np.abs(th) - 1.35) / .4) ** 2)
    def blanket(a, b, off):
        def f(U, W): th = (U - .5) * TAU; W = a + (b - a) * W; t = W * PI / 2; q = (1.03 + off) * np.cos(t) ** .75 + .018 * np.sin(th * 6 + 1) * np.cos(t); return q * np.sin(th), -q * np.cos(th), 2.44 + off + lift(th) * (1 - W) ** 1.5 + .58 * np.sin(t) ** .85 + .012 * np.sin(th * 9 + W * 14)
        return f
    er, red = fon('#fbf7ee'), mat('fondant', '#c01c2a', bump=1.5); sh = blanket(0, 1, 0); grid(sh, 200, 80, red)
    for a, b in ((0, .30), (.56, 1)):
        f = blanket(a, b, .035); o = grid(f, 200, 40, er); solid(o, .045, -1)
        for k in range(46 if a == 0 else 26): u, v = (k * .618) % 1, R.uniform(.15, .8 if a == 0 else .55); X, Y, Z = f(np.array(u), np.array(v)); ball(.03, (float(X), float(Y), float(Z)), fon(BLACK), (1, 1, .55))

@cake('042', el=34, az=-14)
def football():
    rd, bl, w, ye, k = mat('cream', '#c0202c'), mat('cream', '#1d4a94'), fon('#fbf6ea'), fon('#f4c12a'), fon(BLACK); board_sq(3.0, 3.6, m=mat('silver', '#c4c7cd')); W, D, H = 2.5, 3.0, .85; slab(W, D, H, 0, rd, .16)
    key = piped([(0, 0, 0), (0, 0, .06), (0, 0, .13)], .050, rd, 6, 0, [1, .85, .08]); d = key.data; bpy.data.objects.remove(key); s = .080
    def st(p, rot): m = rd if p[0] < 0 else bl; o = link(bpy.data.objects.new('st', d), m); put(o, p, rot, R.uniform(.9, 1.12))
    for i in range(int(W / s) + 1):
        x = -W / 2 + i * s
        for j in range(int(D / s) + 1): y = -D / 2 + j * s; st((x + R.uniform(-.012, .012), y + R.uniform(-.012, .012), H - .02 - .1 * max(0, abs(x) - W / 2 + .1) - .3 * max(0, abs(y) - D / 2 + .08)), (R.uniform(-.15, .15), R.uniform(-.15, .15), 0))
        for j in range(10): st((x, -D / 2, .03 + j * s), (PI / 2, 0, 0)); st((x, D / 2, .03 + j * s), (-PI / 2, 0, 0))
    for i in range(int(D / s) + 1):
        for j in range(10): [st((sx * W / 2, -D / 2 + i * s, .03 + j * s), (0, sx * PI / 2, 0)) for sx in (-1, 1)]
    sh = lambda q: [(x * q, y * q) for x, y in smoothpts([(-.55, .62), (0, .56), (.55, .62), (.66, .38), (.52, .1), (.5, -.3), (.24, -.58), (0, -.72), (-.24, -.58), (-.5, -.3), (-.52, .1), (-.66, .38)], 5)]; T = H + .1; at = lambda o, dz: setattr(lay(o, (0, .30, T + dz)), 'scale', (1.36, 1.36, 1)); at(cutout([sh(1.06)], .05, k), 0); at(cutout([sh(.98)], .05, ye), .02); at(cutout([rrect(.92, .17, .02, 0, .13)], .03, k), .055); at(cutout([rrect(.44, .34, .03, -.25, .41)], .02, w), .06); at(cutout([rect(.07, .34, -.25, .41)], .02, fon('#c0202c')), .075); at(cutout([rect(.44, .07, -.25, .41)], .02, fon('#c0202c')), .075); [at(cutout([rect(.05, .34, .08 + i * .1, .41)], .02, fon('#c0202c')), .06) for i in range(5)]; [at(cutout([rect(.13, .42 if abs(i) < 3 else .3, i * .13, -.17 if abs(i) < 3 else -.12)], .02, fon('#1d4a94' if i % 2 else '#c0202c')), .06) for i in range(-3, 4)]; ball(.17, (0, .0, T + .09), ye, (1, 1, .45))
    g, _ = wire('Happy Birthday', .34, .024, w, 1); group(g, (0, -D / 2 - .13, .45), (PI / 2, 0, 0))

@cake('044', el=19)
def tuxedo():
    k, w, gk = fon('#19171b'), fon('#fbf8f1'), mat('gloss', '#141217'); board(1.75, m=mat('glitter', '#b9bcc2'), edge=True); r = 1.25; tier(r, 1.3, 0, k, .11); wrap(cutout([[(-.62, 1.14), (.62, 1.14), (.17, .02), (-.17, .02)]], .025, w), r, 0, 0); [wrap(cutout([[(s * .62, 1.15), (s * .86, 1.15), (s * .92, .78), (s * .68, .72), (s * .2, .02), (s * .13, .02)][::s]], .035, k), r + .015, 0, 0) for s in (-1, 1)]; [tube([on(r + .055, s * x / r, z) for x, z in ((.64, 1.13), (.42, .6), (.16, .03))], .008, w) for s in (-1, 1)]; [ball(.045, on(r + .04, 0, z), gk, (1, 1, 1)) for z in (.16, .36, .56)]
    put(bow(.34, gk, False, fat=.85), on(r + .07, 0, .92)); wrap(cutout([[(-.13, 0), (.13, 0), (.15, .1), (.05, .03), (0, .13), (-.05, .03), (-.12, .12)]], .02, w), r + .01, .72, .78); put(bow(.24, gk, True), (.0, -.35, 1.36), (-.6, 0, 0))
    for x, s, a in ((-.44, '3', .24), (.42, '0', -.30)): o = [text(s, 1.5, k, 'bold', .11, .02, .05), put(text(s, 1.5, w, 'bold', .05, .012, -.004), (0, 0, .065))]; group(o, (x, 0, 1.3 + .62), (PI / 2, 0, 0)).rotation_euler = (PI / 2, a * -1, 0)
    group([tier(.2, .26, 0, k, .03, .21), lay(cutout([circle(.31)], .04, k), (0, 0, 0)), band(.2, .03, .09, gk, .015)], (-.70, 0, 2.37), (0, -.26, 0))

@cake('045', el=16)
def twins():
    rd, bl, w, k = mat('cream', '#d02028'), mat('cream', '#3b9ad6'), fon('#fbf7ec'), fon(BLACK)
    a = piped([(0, 0, 0), (0, 0, .06), (0, 0, .13)], .062, rd, 6, 0, [1, .85, .08]); d = a.data; bpy.data.objects.remove(a)
    for sx, n in ((-1, '1'), (1, '2')):
        cx = sx * 1.25; board_ = lay(cutout([circle(1.12)], .06, w), (cx, 0, -.03), 0, 0); r = .86; o = tier(r, 1.2, 0, rd, .1); o.location.x = cx; s = .1; nn = int(TAU * r / s)
        for j in range(12):
            for i in range(nn): t = (i + (j % 2) * .5) / nn * TAU; q = link(bpy.data.objects.new('s', d), bl if j > 9 or (j == 9 and i % 2) else rd); put(q, (cx + r * math.sin(t), -r * math.cos(t), .05 + j * s), (PI / 2 + R.uniform(-.15, .15), 0, t), R.uniform(.9, 1.1))
        for ring_ in range(1, 10):
            for i in range(ring_ * 6): t = i / (ring_ * 6) * TAU + ring_; q = link(bpy.data.objects.new('s', d), bl); put(q, (cx + ring_ * .094 * math.sin(t), -ring_ * .094 * math.cos(t), 1.19), (R.uniform(-.3, .3), R.uniform(-.3, .3), 0), R.uniform(1, 1.3))
        for o in (cutout([circle(.36)], .04, w), cutout([circle(.36), circle(.335)], .055, k), text(n, .5, k, 'hand', .05, fat=.012)): o = wrap(o, r + .12, 0, .6, .012 if o.type != 'FONT' else .03); o.location.x = cx

@cake('046', el=18)
def splatter():
    w = fon(WHITE); stand_china(1.75, .85, ribbonc='#2f9a9a'); tier(1.15, 1.4, 0, w, .14); cs = [mat('gloss', c) for c in ('#1f9a3c', '#ee7a24', '#3b2f8f', '#f4c92a', '#5bc0e0', '#e8437f')]
    for i in range(150):
        m = cs[i % len(cs)] if i % 7 else cs[0]; th, z = R.random() * TAU, R.uniform(.05, 1.35); a = R.random() * TAU; P = []; n = R.randint(18, 42)
        for k in range(n): a += R.uniform(-.45, .45); th += .05 * math.cos(a); z = min(1.38, max(.03, z + .05 * math.sin(a))); P.append(on(1.163 - max(0, z - 1.28) ** 1.4 * 1.6, th, z))
        tube(P, .022, m, radii=[R.uniform(.5, 1.3) for _ in P], kind='NURBS')
        for _ in range(2): ball(R.uniform(.02, .05), on(1.155, R.random() * TAU, R.uniform(.05, 1.25)), m, (1, 1, 1))
    for i in range(74):
        m = cs[i % len(cs)]; x, y = R.uniform(-.9, .9), R.uniform(-.9, .9); a = R.random() * TAU; P = []
        for k in range(20): a += R.uniform(-.5, .5); x += .06 * math.cos(a); y += .06 * math.sin(a); q = math.hypot(x, y); P.append((x, y, 1.41) if q < 1.0 else (x / q * 1.0, y / q * 1.0, 1.41))
        tube(P, .022, m, radii=[R.uniform(.5, 1.3) for _ in P], kind='NURBS')
    bl = fon('#22359a'); group([tube([(0, 0, 0), (.4, 0, 0), (.75, 0, 0)], .07, bl, radii=[.45, 1.1, .85]), tube([(.75, 0, 0), (.95, 0, 0)], .075, silver()), ] + [tube([(.94, y * .5, 0), (1.12, y, .0), (1.24, y * .4, -.02)], .018, fon('#e8862a'), kind='NURBS') for y in np.linspace(-.06, .06, 12)], (-1.52, -.42, .11), (0, 0, -.72)); [ball(1, on(q, a, .02), cs[i], (s, s, .02)) for i, (q, a, s) in enumerate(((1.45, .3, .09), (1.4, .7, .12), (1.5, -.1, .06), (1.35, 1.1, .08)))]

@cake('049', el=17)
def clubhouse():
    rd, bl, ye, k, w, gn = fon('#c8202a'), fon('#4fb0dc'), fon('#f5cc2f'), fon(BLACK), fon(WHITE), mat('cream', '#3da03a'); board(1.75, '#2f6fc0', True); [tube([on(q, a, .0), on(q + R.uniform(-.05, .05), a + R.uniform(-.05, .05), R.uniform(.1, .2))], .024, gn, radii=[1, .3], res=2) for a, q in ((R.random() * TAU, R.uniform(1.2, 1.62)) for _ in range(900))]
    tier(1.2, 1.05, 0, rd, .1); n = 9
    def cl(U, W): th = U * TAU; lo = .56 + .10 * np.abs(np.sin(th * n / 2)) ** .7 * -1 + .1; q = 1.225 + .02 * np.sin(W * PI); return q * np.sin(th), -q * np.cos(th), lo + (.97 - lo) * W
    grid(cl, 260, 14, bl, wrapu=True, thick=.03, uv=False); [wrap(cutout([smoothpts([(-.2, -.05), (-.24, .03), (-.14, .09), (0, .14), (.13, .09), (.22, .02), (.16, -.06), (0, -.07)], 5)], .05, w, .02), 1.23, a, .8) for a in (-1.2, .95, 2, 3.2)]
    arch = lambda W, H: [(-W, 0), (-W * 1.08, H * .6)] + [(W * 1.1 * math.cos(a), H * .62 + H * .38 * math.sin(a)) for a in np.linspace(PI, 0, 14)] + [(W * 1.08, H * .6), (W, 0)]; wrap(cutout([arch(.44, .92)], .05, ye), 1.23, 0, .03); wrap(cutout([arch(.28, .66)], .03, bl), 1.28, 0, .03); [ball(.045, on(1.31, x / 1.25, z), c) for x, z, c in ((-.36, .35, rd), (.36, .35, rd), (-.3, .68, bl), (.3, .68, bl), (0, .83, rd))]
    tier(.85, .8, 1.05, rd, .09); m = [circle(.3)]; wrap(cutout(m, .04, k), .855, 0, 1.38); [wrap(cutout([circle(.185)], .04, k), .853, s * .37, 1.66) for s in (-1, 1)]; wrap(text('1', .42, ye, 'bold', .05), .89, 0, 1.38); [ball(.07, on(.92, i / 26 * TAU, 1.1), (ye, bl, w)[i % 3]) for i in range(26)]; [wrap(cutout([star(.13)], .03, ye), .853, a, 1.5) for a in (-1.15, 1.15, 2.2, -2.2)]
    for i in range(6): x = (i - 2.5) * .27; z = 2.42 + .08 * math.cos(x * 2); tube([(x, .1, 1.8), (x, .1, z)], .016, w); stand(cutout([star(.15)], .045, ye), (x, .07, z)); ball(.03, (x, .03, z), rd)
    lay(cutout([star(.4)], .05, ye), (0, 0, 1.85)); ball(.06, (0, 0, 1.92), rd)

@cake('051', el=26, az=-34)
def crib():
    wd = mat('wood', img=woodgrain('#4a2318', '#220d08')); w, l, c, g = fon(WHITE), fon('#b7a6e0'), fon('#f4ecc8'), gold('#c9a24a'); board_sq(3.6, 2.4, m=mat('cake', '#d8b27a'), h=.16); W, D = 2.6, 1.25
    end = smoothpts([(-.7, 0), (-.7, .9), (-.62, 1.2), (-.35, 1.28), (0, 1.5), (.35, 1.28), (.62, 1.2), (.7, .9), (.7, 0), (0, 0)], 1); E_ = [(-.7, 0), (-.7, .95)] + smoothpts([(-.7, .95), (-.6, 1.18), (-.35, 1.22), (0, 1.48), (.35, 1.22), (.6, 1.18), (.7, .95)], 7, False)[1:] + [(.7, 0)]
    for s in (-1, 1): put(cutout([E_], .13, wd, .02), (s * W / 2, 0, 0), (PI / 2, 0, PI / 2)); [ball(.018, (s * (W / 2 + .075), y, z), w) for y, z in [(-.55 + i * .061, .12) for i in range(19)] + [(-.55, .12 + i * .06) for i in range(14)] + [(.55, .12 + i * .06) for i in range(14)]]; group(wire('S', .5, .012, w)[0], (s * (W / 2 + .07), 0, 1.05), (PI / 2, 0, s * PI / 2))
    for y in (-D / 2, D / 2): o = slab(W, .08, .56, .16, wd, .02); o.location.y = y; o = slab(W + .02, .12, .08, .70, wd, .02); o.location.y = y
    slab(W - .1, D - .1, .3, .3, w, .06); o = slab(W - .6, D - .06, .12, .58, l, .05); o.location.x = .2
    def pad(U, W_): x = -W / 2 + .1 + .9 * W_ ** 1.6; return x, (U - .5) * (D - .1), .66 + .62 * (1 - W_) ** 2.4
    grid(pad, 20, 24, c, thick=.06, uv=False); [ruffle(1, 0, w) for _ in ()]; ribbon([(-.12 + .03 * math.sin(t * 40), -D / 2 + .08 + (D - .16) * t, .715 + .012 * math.sin(t * 60)) for t in np.linspace(0, 1, 60)], .12, w, .015, (1, 0, 0))
    for i in range(4):
        x = -.93 + i * .62; f = [cutout([rrect(.36, .36, .03)], .04, w), put(cutout([petals5(.12, 6, .8)], .03, g), (0, -.10, .03)), ball(.085, (0, .04, .05), l, (1, 1, .7)), ball(.03, (-.06, .11, .05), l), ball(.03, (.06, .11, .05), l), ball(.03, (0, .03, .12), w)]; group(f, (x, -D / 2 - .075, .45), (PI / 2, 0, 0))

@cake('052', el=15)
def shoes():
    p, d, g = fon('#f4b3c6'), fon('#ec93b0'), fon('#7ac74a'); stand_china(1.62, .75); ruffle(1.12, .0, d, .06, .26, 14, .05); tier(1.15, 1.05, 0, p, .11); tier(.85, .95, 1.05, p, .1); band(.85, 1.07, 1.2, g, .025)
    for r, z0, n, hs in ((1.15, 0, 11, (.32, .74)), (.85, 1.05, 9, (.38, .72))):
        for j, h in enumerate(hs):
            for i in range(n): a = (i + j * .5) / n * TAU; q = .13 + .03 * ((i + j) % 2); wrap(cutout([circle(q)], .03, d if (i + j) % 3 == 0 else p), r, a, z0 + h); [ball(.013, on(r + .012, a + (q + .05) * math.cos(t) / r, z0 + h + (q + .05) * math.sin(t)), p) for t in np.linspace(0, TAU, 16, endpoint=False)]
    for sx in (-1, 1):
        def shoe():
            def f(U, W): th = U * TAU; x, y = np.sin(th), -np.cos(th); k = .30 * (1 + .10 * np.sin(W * PI)); L = np.where(y < 0, .62, .40); o = np.where(y < 0, 1 - .42 * W ** 3, 1); return k * x, y * L * o, W * np.where(y < 0, .30 - .04 * y, .36)
            grid(f, 60, 16, g, wrapu=True, thick=.05, uv=False); shaped(smoothpts([(0, -.64), (.27, -.44), (.31, 0), (.24, .34), (0, .42), (-.24, .34), (-.31, 0), (-.27, -.44)], 6), .06, g, .02); ball(1, (0, -.36, .17), g, (.29, .27, .19)); tube([(-.3, -.02, .32), (-.15, -.06, .46), (.15, -.06, .46), (.3, -.02, .32)], .04, g, kind='NURBS'); ball(.05, (.27, -.05, .37), fon(WHITE)); [ball(.016, (.27 * math.sin(a) * .8, -.36 - .24 * math.cos(a) * .8, .30), g) for a in np.linspace(-1.4, 1.4, 9)]
        group(new(shoe), (sx * .3, -.02, 2.0), (0, 0, sx * .12), .85)

@cake('053', el=25, az=-10)
def tiara():
    p, g = fon('#4b2a9c'), gold(); board_sq(3.7, 3.0, edge=True); pillow(2.7, 2.1, 1.2, p, g, mid=.32, p=4.2, e=.42, q=.045); crown((0, .05, 1.09), .62, g, .62, 7); [lay(text(s, .6, fon(c), 'bold', .09), (x * 1.3, -1.32, .03)) for s, c, x in (('2', '#2f9a4a', -.17), ('0', '#8a3fb0', .19))]

@cake('054', el=48, az=16)
def polo():
    o, n, w = fon('#f5a066'), fon('#1c2a63'), fon(WHITE); board_sq(2.7, 3.6, '#f3efe6'); shaped(rrect(2.0, 2.9, .16, n=8), .48, o, .12); T = .48
    lay(cutout([[(-.17, .1), (.17, .1), (.17, -.62), (-.17, -.62)]], .03, o), (0, 1.02, T)); lay(cutout([[(-.13, .4), (.13, .4), (0, -.2)]], .03, w), (0, 1.05, T + .01)); [ball(.045, (0, y, T + .04), w, (1, 1, .5)) for y in (.72, .5)]
    for s in (-1, 1): q = [(s * .0, .52), (s * .50, .50), (s * .62, .22), (s * .40, -.27), (s * .05, .02), (s * .20, .37), (s * .0, .39)]; lay(cutout([q[::s]], .09, n, .03), (0, 1.03, T + .0))
    lay(cutout([smoothpts([(-.1, -.12), (-.07, 0), (-.12, .06), (-.04, .07), (0, .16), (.04, .08), (.12, .1), (.1, 0), (.12, -.12), (.06, -.05), (-.05, -.05)], 4)], .025, n), (.55, .62, T)); [tube([(x, -1.36, T - .02 + .0), (x + .03, -1.36, T - .02)], .008, w) for x in np.linspace(-.85, .85, 30)]
    for y in (-1.3,): [tube([(x, y, T + .012), (x + .035, y, T + .012)], .009, fon('#e08a50')) for x in np.linspace(-.9, .86, 34)]

@cake('055', el=36)
def basketweave():
    p, ye, gn, or_ = mat('cream', '#f3a679'), mat('cream', '#f7c723'), mat('cream', '#3f9a4a'), mat('cream', '#ee7a2a'); board(1.72, m=mat('silver', '#d5d7da'), edge=True); lay(cutout([circle(1.95)], .1, mat('china', '#f3f3f1')), (0, 0, -.13), 0, 0); r = 1.22; tier(r, 1.0, 0, p, .06); n = 30; rows = 8
    for i in range(n):
        a = i / n * TAU; piped([on(r + .035, a, z) for z in np.linspace(.02, .96, 14)], .05, p, 6, 4)
        for j in range(rows):
            if (i + j) % 2: continue
            z = .08 + j * .118; piped([on(r + .03 + .055 * math.sin(t * PI) , a + (t - .5) * TAU / n * 1.75, z) for t in np.linspace(0, 1, 10)], .055, p, 6, 5, [.6, 1, 1, .9, .5])
    shells(1.17, 1.04, p, .135); shells(r + .06, .05, p, .1)
    def fl(x, y, s): o = [put(piped([(0, .05, 0), (0, .16, .05), (0, .24, .01)], .055, ye, 6, 3, [.7, 1, .5]), (0, 0, 0), (0, 0, i / 8 * TAU)) for i in range(8)] + [ball(.07, (0, 0, .05), or_)] + [ball(.02, (.05 * math.cos(a), .05 * math.sin(a), .1), or_) for a in np.linspace(0, TAU, 6, endpoint=False)]; group(o, (x, y, 1.0), (0, 0, x), s)
    for x, y, s in ((-.48, -.18, 1), (0, -.42, 1.05), (.5, -.2, 1)): fl(x, y, s); tube([(.02, .42, 1.02), (x * .4, .15, 1.03), (x, y + .1, 1.03)], .02, gn, kind='NURBS'); [put(petal(.16, .07, gn, .2, .1, .05, 1), (x * .5, .1, 1.02), (.25, 0, s_ * 1.1 + x)) for s_ in (-1, 1)]
    put(bow(.28, ye, True), (.02, .48, 1.05), (-1.25, 0, PI)).location.y = .5; ball(.06, (.02, .48, 1.12), fon('#6a4aa8'))

@cake('056', el=20)
def first():
    w, ye = fon(WHITE), fon('#f6d23c'); cs = [fon(c) for c in ('#a6d8ea', '#f7b7a3', '#c9b8e6', '#b9e0b4', '#f5a9c0')]; board(1.72, m=mat('board', '#eef0f4'), edge=True); lay(cutout([circle(1.95)], .1, mat('china', '#e9edf5')), (0, 0, -.13), 0, 0); tier(1.22, 1.05, 0, w, .13); shells(1.27, .06, mat('cream', '#f6d23c'), .1)
    for i in range(13): a = i / 13 * TAU; c = cs[i % 5]; q = .10 + .035 * (i % 3); z = .4 + .3 * ((i * .618) % 1); wrap(cutout([circle(q), circle(q * .55)] if i % 2 else [circle(q * .8)], .025, c), 1.22, a, z); flourish([(x + .22, y + z - .05) for x, y in scroll(.11, 1.3)], 1.22, a, 0, .018, cs[(i + 2) % 5])
    for i in range(9): a = i / 9 * TAU + .2; q = .85; lay(cutout([circle(.10), circle(.05)], .02, cs[i % 5]), (q * math.cos(a), q * math.sin(a), 1.05))
    for a in np.linspace(0, TAU, 5)[:-1]: ribbon([on(1.235, a, z) for z in np.linspace(.1, .92, 10)] + [on(1.225, a, .96), on(1.17, a, 1.03)] + [on(q, a, 1.065) for q in np.linspace(1.1, .1, 12)], .16, cs[0], .015, (math.cos(a), math.sin(a), 0))
    put(loops(.72, ye, 20, .22), (0, 0, 1.08)); [tube([(.12 * math.cos(a), .12 * math.sin(a), 1.4), (.2 * math.cos(a), .2 * math.sin(a), 1.95)], .02, c) for a, c in ((0, cs[0]), (2.1, cs[1]), (4.2, cs[3]))]
