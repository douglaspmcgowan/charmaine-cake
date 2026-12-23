"""Interface parts: everything flat that the page is built from. usage: parts.py outdir [names]"""
import sys; from cakery import *; import objects as O, kit
OUTD = sys.argv[1]; WANT = sys.argv[2:]; kit.OUT = OUTD
C = lambda h: np.array(lin(h))
def nzf(h, w, k, s): z = ndi.gaussian_filter(np.random.default_rng(s).standard_normal((h, w)), k); return z/z.std()
def grain(h, w, seed, vertical=False, pal=("#1d0803", "#4b1a0b", "#7a2f13")):
    a, b = (w, h) if vertical else (h, w); n = [ndi.gaussian_filter(np.random.default_rng(seed + i).standard_normal((a, b)), k, mode="wrap") for i, k in enumerate(((3.2, 60), (.8, 26)))]; n = [q/q.std() for q in n]
    q = np.clip(.5 + .22*n[0] + .12*n[1], 0, 1); q, r = (q.T, n[1].T) if vertical else (q, n[1]); return np.stack([np.interp(q, [0, .5, 1], [C(p)[i] for p in pal]) for i in range(3)], -1), r
def slab(w, h, mask, H, R, col, bites=(), tex=None, relief=None, rough=.45, met=0, coat=.1, cell=.0085, sp=GOLDEN, pad=.15, band=.27):
    """flat thick piece with rounded edges; bites show sponge and cream"""
    W, Hh = int((w + 2*pad)/cell), int((h + 2*pad)/cell); X, Y = np.meshgrid((np.arange(W) + .5)*cell - w/2 - pad, h/2 + pad - (np.arange(Hh) + .5)*cell); z, k = puff(mask(X, Y).astype(float), cell, R, H, soft=1.2, power=2.2); sh = z.shape
    c = np.broadcast_to(C(col), sh + (3,)).copy() if tex is None else tex(sh)
    if relief is not None: z = z + relief(X, Y)*np.clip(z/H, 0, 1)
    z = z + .0035*nzf(*sh, 9, 1)*(z > 0); n1, n2, n3 = nzf(*sh, 7, 2), nzf(*sh, 1.3, 3), nzf(*sh, 2.6, 4); d = np.full(sh, 9.)
    for bx, by, br in bites: d = np.minimum(d, np.hypot(X - bx, Y - by) - br)
    d = d + .012*n1; ins = d < 0; dep = np.clip(-d/band, 0, 1); z = np.where(ins & k, np.minimum(z, H*(.93 - .95*dep**1.5) + .012*n2 - .02*np.clip(n3 - .6, 0, 2)), z)
    s_ = np.clip(.5 + .25*n2 + .2*n3, 0, 1)[..., None]; sc = C(sp["sponge"][1])*(1 - s_) + C(sp["sponge"][0])*s_; q = dep + .03*n1
    sc = np.where(((q < .13) | ((q > .46) & (q < .60)))[..., None], C(sp["cream"]), sc); sc = np.where(((q > .60) & (q < .67))[..., None], C(sp["jam"]), sc)
    c = np.where(ins[..., None], sc, c); k = k & ~(ins & (dep >= .97)); base = dict(cell=cell, colors=c)
    o = field(z, cell, mat("#ffffff", rough=rough, sss=0 if met else .25, scale=.05, attr="col", coat=coat, bump=.10, bscale=9), cut=k & ~(ins & (d < -.012)), colors=c); P(o.data.materials[0]).inputs["Metallic"].default_value = met
    if bites: field(z, cell, mat("#ffffff", rough=.8, sss=.4, scale=.05, attr="col"), cut=k & ins, colors=c)
    return o
rr = lambda w, h, r: (lambda X, Y: np.hypot(np.maximum(np.abs(X) - w/2 + r, 0), np.maximum(np.abs(Y) - h/2 + r, 0)) < r)
hole = lambda w, h, r, iw, ih: (lambda X, Y: rr(w, h, r)(X, Y) & ~((np.abs(X) < iw/2) & (np.abs(Y) < ih/2)))
clear = lambda p, bites: all(math.hypot(p[0] - b[0], p[1] - b[1]) > b[2] + .02 for b in bites)
def along(w, h, n, m):
    out = []
    for i in range(n): x = -w/2 + w*(i + .5)/n; out += [(x, -h/2, 0), (x, h/2, np.pi)]
    for i in range(m): y = -h/2 + h*(i + .5)/m; out += [(-w/2, y, -np.pi/2), (w/2, y, np.pi/2)]
    return out
def hide(o): o.location.z = -9; return o
def go(name, w, h, ppu, build, samples=14, shadow=True):
    if WANT and name not in WANT: return
    O.Turn.give(); reset(power=2.3, world=.55); q = wall(); q.hide_render = not shadow; build(); O.Turn.take(); shoot(name, w, h, ppu, samples=samples); O.Turn.give(); print("PART", name, flush=True)
def f_gilt():
    b = [(1.50, -1.46, .60), (1.12, -1.62, .36)]; slab(3.0, 3.0, hole(3.0, 3.0, .16, 2.12, 2.12), .20, .13, "#c08a34", b, met=1, rough=.28); g = metal("#cf9940", .26, .3); r = [hide(rosette(g, .215, seed=i)) for i in range(3)]; be = ball(.045, (0, 0, -9), g)
    for i, (x, y, a) in enumerate(along(2.62, 2.62, 7, 7)):
        if clear((x, y), b): inst(r[i % 3], (x, y, .12), rng.random()*6)
    for x, y, a in along(2.17, 2.17, 26, 26):
        if clear((x, y), b): inst(be, (x, y, .15), 0, .036)
def f_cookie():
    def sc(X, Y):
        k = (np.abs(X) < 1.40) & (np.abs(Y) < 1.40)
        for a, b in ((X, Y), (Y, X)): k |= (np.hypot(a % .28 - .14, np.abs(b) - 1.40) < .14) & (np.abs(a) < 1.40)
        return k & ~((np.abs(X) < 1.06) & (np.abs(Y) < 1.06))
    b = [(-1.48, 1.50, .62), (-1.62, 1.06, .34)]
    def tex(s): q = np.clip(nzf(*s, 26, 5)*.10 + nzf(*s, 3, 6)*.05 + .5, 0, 1)[..., None]; return C("#c07a30")*(1 - q) + C("#e6b36a")*q
    pin = lambda X, Y: -.10*np.exp(-(np.hypot(X % .55 - .275, np.abs(Y) - 1.33)/.035)**2) - .10*np.exp(-(np.hypot(Y % .55 - .275, np.abs(X) - 1.33)/.035)**2) + .010*nzf(*X.shape, 2.2, 8)
    slab(3.10, 3.10, sc, .20, .12, "", b, tex=tex, relief=pin, rough=.72, coat=0, sp=dict(sponge=("#d79a4e", "#9c5f22", "#f0c98a"), cream="#e8b873", jam="#c98a44")); k = hide(shell(cream("#fff3e2"), .20, .062))
    for x, y, a in along(2.24, 2.24, 14, 14):
        if clear((x, y), b): inst(k, (x, y, .17), a)
def f_choc():
    b = [(1.48, 1.48, .62), (1.64, 1.02, .34)]
    def ridge(X, Y): q = np.maximum(np.abs(X), np.abs(Y)); return .05*np.cos((q - 1.28)*2*np.pi/.20)*(q < 1.42)
    slab(3.0, 3.0, hole(3.0, 3.0, .10, 2.12, 2.12), .24, .10, "", b, tex=lambda s: grain(*s, 4)[0]*.85, relief=ridge, rough=.24, coat=.6, sp=VELVET); g = ball(1, (0, 0, -9), mat("#5a2412", rough=.2, coat=.7, sss=.1))
    for x, y, a in along(2.18, 2.18, 20, 20):
        if clear((x, y), b): inst(g, (x, y, .17), 0, .05)
    flower(cream("#f3dfbd"), .19).location = (-1.27, -1.27, .22)
def f_icing():
    b = [(-1.46, -1.46, .60), (-1.04, -1.62, .34)]; slab(3.0, 3.0, hole(3.0, 3.0, .30, 2.12, 2.12), .20, .14, "#eedfc4", b, rough=.42, sp=CHOC); s_ = hide(shell(cream("#f7ead2"), .30, .105)); pb = ball(1, (0, 0, -9), metal("#cf9940", .26))
    for x, y, a in along(2.72, 2.72, 13, 13):
        if clear((x, y), b): inst(s_, (x, y, .14), a)
    for x, y, a in along(2.20, 2.20, 18, 18):
        if clear((x, y), b): inst(pb, (x, y, .14), 0, .046)
def plaque():
    slab(3.2, .72, rr(3.2, .72, .12), .13, .07, "#dcb26a", [(1.62, -.38, .36)], met=.5, rough=.42, coat=.2, relief=lambda X, Y: -.04*(np.abs(np.maximum(np.abs(X) - 1.24, np.abs(Y)) - .285) < .016)); ball(.055, (-1.44, 0, .12), metal("#b07a2c", .25), (1, 1, .7))
def card():
    b = [(3.02, -2.05, .74), (2.40, -2.20, .42)]; slab(6.0, 4.0, rr(6.0, 4.0, .22), .26, .20, "#f3e6cd", b, rough=.5, band=.28); s_ = hide(shell(cream("#fff3dd"), .27, .092))
    for x, y, a in along(5.70, 3.70, 26, 17):
        if clear((x, y), b): inst(s_, (x, y, .22), a)
def btn(col, pip):
    def f():
        slab(3.0, .80, rr(3.0, .80, .38), .26, .22, col, rough=.30, coat=.5); g = ball(1, (0, 0, -9), cream(pip), seg=16)
        for p in [(x, s*.355) for x in np.linspace(-1.08, 1.08, 23) for s in (-1, 1)] + [(s*(1.09 + .355*math.cos(a)), .355*math.sin(a)) for a in np.linspace(-1.31, 1.31, 9) for s in (-1, 1)]: inst(g, (*p, .15), 0, .05)
    return f
def shelf():
    slab(12.0, .66, rr(12.0, .66, .07), .30, .10, "", [(6.02, .26, .44), (5.52, .40, .27)], tex=lambda s: grain(*s, 9)[0], relief=lambda X, Y: .007*grain(*X.shape, 9)[1] - .06*(np.abs(Y + .10) < .02), rough=.28, coat=.5, band=.30); s_ = hide(shell(cream("#ead8b6"), .235, .080))
    [inst(s_, (x, -.245, .27), 0) for x in np.arange(-5.88, 5.9, .20)]
def post(): slab(.86, 6.0, rr(.86, 6.0, .04), .30, .12, "", tex=lambda s: grain(*s, 21, True)[0], relief=lambda X, Y: .05*np.cos(np.clip(X/.30, -1, 1)*np.pi*3)*(np.abs(X) < .30), rough=.28, coat=.5)
def strip(sp, skin):
    def f():
        W, H = 128, 1500; z = .004*nzf(H, W, 8, 1); n2, n3 = nzf(H, W, 1.4, 3), nzf(H, W, 3.0, 4); por = np.clip(n3 - .55, 0, 2.2); x = np.arange(W)/W + .012*nzf(H, W, 16, 6); z = z + .010*n2 - .055*por
        s_ = np.clip(.62 + .16*n2 - .30*por, 0, 1)[..., None]; c = C(sp["sponge"][1])*(1 - s_) + C(sp["sponge"][0])*s_
        for a, b, k in ((-1, .075, skin), (.075, .15, sp["cream"]), (.45, .54, sp["cream"]), (.54, .575, sp["jam"]), (.86, .95, sp["cream"])): q = (x >= a) & (x < b); c = np.where(q[..., None], C(k), c); z = np.where(q, .03 + .006*nzf(H, W, 5, 9), z)
        field(ndi.gaussian_filter(z, .6), .0085, mat("#ffffff", rough=.7, sss=.3, scale=.05, attr="col"), colors=c)
    return f
def icons():
    ic = cream("#fff6e6")
    for i in range(6):
        x = (i - 2.5)*1.0; t = lambda s, i=i: (lambda q: C("#b8752f")*(1 - q) + C("#e3ae64")*q)(np.clip(.5 + .1*nzf(*s, 20, 5 + i) + .06*nzf(*s, 3, 6), 0, 1)[..., None])
        o = slab(.86, .86, lambda X, Y: np.hypot(X, Y) < .40 + .022*np.cos(np.arctan2(Y, X)*16), .17, .12, "", tex=t, rough=.7, coat=0, pad=.05, relief=lambda X, Y: .010*nzf(*X.shape, 2.4, 3)); o.location.x = x; A = lambda *p: sweep(spline(np.array([(x + a, b, .185) for a, b in p], float), 50), .045, m=ic)
        if i == 0: A((.09, .17), (-.10, 0), (.09, -.17))
        if i == 1: A((-.09, .17), (.10, 0), (-.09, -.17))
        if i == 2: A((-.15, .15), (0, 0), (.15, -.15)); A((-.15, -.15), (0, 0), (.15, .15))
        if i in (3, 4): A((-.18, 0), (0, 0), (.18, 0))
        if i == 3: A((0, -.18), (0, 0), (0, .18))
        if i == 5: [A((-.18, b), (0, b), (.18, b)) for b in (-.13, 0, .13)]
def knife():
    t = np.linspace(0, 1, 200); top = np.interp(t, [0, .05, .8, 1], [-.02, .05, .22, .22]); bot = -np.interp(t, [0, .06, .25, 1], [.03, .11, .20, .22]); V = []
    for q in np.linspace(0, 1, 14): V.append(np.stack([t*3.6 - 2.9, bot + (top - bot)*q, .32 + .05*np.minimum(q*1.6, 1)*np.minimum(t*6, 1)], -1))
    grid(np.array(V), metal("#dfe2e4", .13, 0)); box(1.75, .34, .20, (1.62, .02, .36), wood(s=1.4), .09); br = metal("#c98f35", .22); box(.14, .40, .24, (.76, .02, .36), br, .05)
    for x in (1.15, 1.62, 2.10): ball(.055, (x, .02, .455), br, (1, 1, .5))
def title():
    o = text("Crafty Cakes", 1.55, metal("#d3a04a", .25, .15), .07, .045); o.location.z = .12; u = spline(np.array([(-3.9, -.92), (-2.2, -.78), (0, -.98), (2.2, -.78), (3.9, -.92)]), 260)
    sweep(np.c_[u, np.full(260, .06)], .055*np.sin(np.linspace(.06, 1, 260)*np.pi*.97)**.3, 5, .4, twist=60, m=cream("#fff0d8"))
def tile():
    box(20, 20, .1, (0, 0, -.05), fond("#2f5145", rough=.5, bump=.25, bscale=2.5), 0); import room as RM; before = set(bpy.data.objects); RM.damask(fond("#4d7564", rough=.42), 0, -3.1, 3.2, -3.2, 3.3, jit=0); e = link(bpy.data.objects.new("turn", None)); e.rotation_euler = (-np.pi/2, 0, 0)
    for o in bpy.data.objects:
        if o not in before and o is not e: o.parent = e; o.hide_render = o.location.z < -40
def candy():
    for i, c in enumerate(("#b3202c", "#fbf0e0")): a = np.linspace(0, 22, 500) + i*np.pi; sweep(np.c_[.075*np.cos(a), np.linspace(-1.9, 1.9, 500), .16 + .075*np.sin(a)], .092, m=mat(c, rough=.15, sss=.3, coat=1))
def pipe_():
    s_ = shell(cream('#fff3dd'), .30, .10)
    for i in range(-6, 7): inst(s_, (i*.25, 0, 0))
def crumbs():
    for i in range(6):
        u, v = np.meshgrid(np.linspace(0, 2*np.pi, 60, endpoint=False), np.linspace(.01, np.pi - .01, 40)); g = np.random.default_rng(i); nz = lambda s: (lambda a: a/a.std())(ndi.gaussian_filter(g.standard_normal(u.shape), s, mode=("nearest", "wrap"))); R = .30*(1 + .14*nz(4) + .06*nz(1.2))
        grid(np.stack([R*np.sin(v)*np.cos(u), R*np.sin(v)*np.sin(u)*.8, .7*R*np.cos(v)], -1), mat(("#dfa24a", "#f3e3c2", "#c98436", "#8e1a22", "#e8b765", "#5a2a14")[i], rough=.9, sss=.2), wrap=True, flip=True).location = ((i - 2.5)*.9, 0, .2)
if __name__ == "__main__":
    go("f-gilt", 3.4, 3.4, 130, f_gilt); go("f-cookie", 3.4, 3.4, 130, f_cookie); go("f-choc", 3.4, 3.4, 130, f_choc); go("f-icing", 3.4, 3.4, 130, f_icing)
    go("plaque", 3.5, 1.0, 130, plaque); go("card", 6.4, 4.4, 120, card); go("btn", 3.3, 1.1, 110, btn("#efdfc0", "#fff6e6")); go("btn-on", 3.3, 1.1, 110, btn("#8f1220", "#f6dfc0"))
    go("shelf", 12.0, 1.0, 100, shelf); go("post", 1.0, 6.0, 90, post); go("strip-wall", 1.08, 12.6, 80, strip(GOLDEN, "#3d6656"), shadow=False); go("strip-photo", 1.08, 12.6, 80, strip(VELVET, "#efe2ca"), shadow=False)
    go("icons", 6.0, 1.0, 120, icons); go("knife", 6.0, 1.0, 110, knife, shadow=False); go("title", 9.0, 2.6, 110, title); go("tile", 2.48, 2.40, 150, tile, shadow=False); go("candy", .5, 4.2, 60, candy, shadow=False); go("pipe", 2.0, .3, 120, pipe_, shadow=False); go("crumbs", 5.6, .9, 60, crumbs, shadow=False)
    O.Turn.give(True)
