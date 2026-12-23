"""Web parts: seamless strips, 9-slice frames, sprites and the lettering atlas, all shot flat on.
python parts.py [name ...]     raw PNGs go to $KITCHEN_OUT/p_<name>.png; post.py turns them into assets"""
from pastry import *
import json


class Flat:
    """a straight wall that behaves like an Outline: d runs right, z runs up, w comes out of the page"""
    def __init__(s, L): s.L = L
    def wall(s, d, z, w): d = np.asarray(d, float); return np.c_[d, np.broadcast_to(z, d.shape), np.broadcast_to(w, d.shape)]
    def frame(s, d, z, w=0, on="wall", spin=0, scale=1, tilt=0):
        sc = Matrix.Diagonal((*scale, 1)) if isinstance(scale, tuple) else Matrix.Scale(scale, 4)
        return Matrix.Translation((d, z, w)) @ Matrix.Rotation(tilt, 4, "X") @ Matrix.Rotation(spin, 4, "Z") @ sc


def snap(name, w, h, ppu, cx=0, cy=0, samples=12):
    """w, h in units; exact pixels because strips must tile"""
    s = bpy.context.scene; s.view_settings.view_transform = "Khronos PBR Neutral"; s.cycles.max_bounces = 5; s.cycles.samples = samples
    c = bpy.data.cameras.new("cam"); c.type = "ORTHO"; c.ortho_scale = max(w, h); c.clip_end = 500; o = bpy.data.objects.new("cam", c); s.collection.objects.link(o)
    o.location = (cx, cy, 60); s.camera = o; s.render.resolution_x, s.render.resolution_y = round(w * ppu), round(h * ppu); s.render.resolution_percentage = 100
    s.render.filepath = f"{OUT}/p_{name}.png"
    locked()


def kit_(sun=2.9):
    """no wall: post.py paints the shadow, which keeps the edges clean and lets strips wrap"""
    reset(sun=(-.62, .72, .62), power=sun, world=.62); bpy.data.lights["sun"].angle = math.radians(18); materials()


LEAN = -1.12     # shells are tipped back, so you see them from the side the way you do on a cake


def row(m, n0, n1, st, L, R, y=0, z=0, flip=False, rot=0, scale=1):
    ms = [hide(shell(m, L=L, R=R, seed=k)) for k in range(3)]
    for i in range(n0, n1): place(ms[i % 3], Matrix.Rotation(rot, 4, "Z") @ at(i * st, y - R * .7, z) @ Matrix.Rotation(LEAN, 4, "X") @ Matrix.Rotation(math.pi if flip else 0, 4, "Z"))


# ---------- strips (tile left to right) ----------
def shells():      # 6 big shells over a counter row of small ones and a bead line
    row(M["cream"], -2, 9, .8, 1.0, .42, .10); row(M["cream"], -3, 15, .4, .5, .165, -.44, flip=True)
    b = hide(ball(M["cream"], .062))
    for i in range(-3, 27): place(b, at(i * .2 + .1, -.68, .03))
    snap("shells", 4.8, 1.8, 110, 2.4, -.07)


def side():        # the same border standing up, for the page edges
    row(M["cream"], -2, 9, .8, 1.0, .42, 0, rot=math.pi / 2)
    snap("side", 1.2, 4.8, 90, 0, 2.4)


def row_():        # one plain row, for progress and small borders
    row(M["cream"], -2, 9, .8, 1.0, .42); snap("row", 4.8, 1.0, 90, 2.4, .12)


def rope_():
    x = np.linspace(-1, 5.2, 1500)
    for ph in (0, np.pi): a = 2 * np.pi * x / .42 + ph; sweep(np.c_[x, .13 * np.cos(a), .16 + .13 * np.sin(a)], .135, 6, .42, m=M["cream"], name="rope")
    snap("rope", 4.2, .8, 100, 2.1, -.06)


def swag():        # triple ruffles, garland, drop strings; a bow and a cherry in turn
    f = Flat(2 * 2.0); n = 2
    for tile in (-1, 0, 1):
        for wd, col, dw, lm in ((.62, "cream", .03, .21), (.46, "blush", .09, .19), (.30, "cream", .15, .165)):
            for i in range(2):
                d, zz, t = swag_curve(f, i, 2, 0, .62, N=300); ruffle(f, M[col], d + tile * f.L, zz, wd * (.45 + .55 * np.sin(np.pi * t) ** .7), seed=int(wd * 100) + i, w=dw, lam=lm, thick=.024)
        for i in range(2):
            d, zz, t = swag_curve(f, i, 2, .06, .58, N=420); d = d + tile * f.L; a = 2 * np.pi * 13 * t; rr = .115 * (.45 + .55 * np.sin(np.pi * t) ** .8)
            sweep(f.wall(d + rr * .5 * np.cos(a), zz + rr * .55 * np.sin(a), .16 + rr * (.75 + .25 * np.cos(a))), rr * .72, 7, .42, m=M["pink"], name="g", wobble=.01, seed=i)
            for dr, c in ((1.26, "cream"), (1.42, "rose"), (1.56, "cream")):
                d, zz, t = swag_curve(f, i, 2, -.02, dr); sweep(f.wall(d + tile * f.L, zz, .05), .022, m=M[c], seg=12)
    r = hide(rosette(M["cream"], .30)); ch = cherry(M["cherry"], M["stem"], .20, seed=1); hide(ch); b = bow(M["ribbon"], .95)
    for i in range(-1, 6):
        if i % 2: place(r, f.frame(i * 2.0, .0, .08)); place(ch, Matrix.Translation((i * 2.0, -.16, .40)) @ Matrix.Rotation(-.9, 4, "X"))
        else: place(b, f.frame(i * 2.0, .02, .10))
    row(M["cream"], -3, 13, .4, .5, .18, .40)
    snap("swag", 4.0, 2.35, 150, 2.0, -.58)


def curtain_():    # string work with a pink scallop
    f = Flat(6 * .8)
    t = np.linspace(0, 1, 16); s = hide(sweep(np.c_[0 * t, -t, .16 * t ** 1.5 + .02], .016, m=M["cream"], seg=8))
    for i in range(-6, 102):
        d = i * .05 + .025; u = (d / .8) % 1; top = .50 - .22 * (1 - abs(2 * u - 1) ** 2.1); place(s, f.frame(d, top, 0, scale=(1, top + .55, 1)))
    for i in range(-1, 7):
        for dz, r, c in ((0, .036, "cream"), (.075, .026, "rose")):
            t2 = np.linspace(0, 1, 90); sweep(np.c_[(i + t2) * .8, .50 + dz - .22 * (1 - np.abs(2 * t2 - 1) ** 2.1), 0 * t2 + .05], r, m=M[c], seg=12)
        place(hide(rosette(M["cream"], .11)), f.frame(i * .8, .56, .03)); place(hide(ball(M["cherry"], .055)), f.frame(i * .8, .56, .14))
    row(M["cream"], -3, 14, .4, .5, .17, -.60)
    snap("curtain", 4.8, 1.6, 110, 2.4, -.10)


def drip():        # cherry glaze over the edge
    n = 1200; h = 420; rng = np.random.default_rng(5); X = np.arange(n) / n * 6; Y = np.linspace(1.05, -1.05, h)
    edge = np.full(n, .35); k = 11
    for i in range(k):
        c = (i + .5 + rng.uniform(-.18, .18)) * 6 / k; w = rng.uniform(.13, .19); L = rng.uniform(.35, 1.1)
        dx = np.abs((X - c + 3) % 6 - 3); edge = np.minimum(edge, np.where(dx < w, .22 - L + w - np.sqrt(np.clip(w * w - dx * dx, 0, None)) - .0, .35 - .16 * np.exp(-((dx - w) / .07) ** 1)))
    m = (Y[:, None] > edge[None]).astype(float); m = np.tile(m, (1, 3)); m = ndi.gaussian_filter(m, 5)
    hh, cut = puff(m, 6 / n, .17, .15, 2.0, 2.0); hh[:12] = hh[12]; g = mat("#b3061f", rough=.07, sss=.25, scale=.10, coat=1); g.node_tree.nodes["Principled BSDF"].inputs["Coat Roughness"].default_value = .03
    field(hh, 6 / n, g, x0=-6, y0=1.05, cut=ndi.binary_dilation(cut)); snap("drip", 6.0, 1.9, 110, 3, -.02)


def cut(nm="cut", c1="#ef9fae", c2="#f8dc9f", fc="#fff1dc", jc="#b8142f"):         # the cut edge: two sponges, cream, jam
    L, H, c = 6.0, 2.0, .0075; nx, nz = int(L / c), int(H / c); y = (np.arange(nz) + .5) * c; n = max(nx, nz)
    nz1 = np.interp(np.arange(nx), np.linspace(0, nx, 25), np.r_[(r := np.random.default_rng(3).standard_normal(24)), r[0]]) * .016
    f = y[:, None] + nz1[None]; band = lambda a, b: (f > a) & (f < b)
    cream_ = band(.0, .16) | band(.86, 1.06) | band(1.76, 2.2); jam = band(.93, .99); pink = band(.16, .86)
    d1 = worley(n, 9000, 3)[0][:nz]; d2 = worley(n, 42000, 4)[0][:nz]; pit = np.clip(1 - d1 / 5.5, 0, 1) ** 1.2 * .040 * (noise(n, 24, 2)[:nz] > -.1) + np.clip(1 - d2 / 2.6, 0, 1) * .012
    sf = ndi.gaussian_filter(cream_.astype(float), 2, mode=("nearest", "wrap")); h = .1 - pit * (1 - sf) + .03 * sf + .004 * noise(n, 60, 9)[:nz] * (1 - sf) + .008 * noise(n, 9, 4)[:nz] * sf
    C = np.where(pink[..., None], np.array(lin(c1)), np.array(lin(c2))) * (1 - .35 * np.clip(pit / .04, 0, 1))[..., None]
    crust = (band(.16, .185) | band(1.06, 1.085)); C = np.where(crust[..., None], C * np.array([.80, .62, .45]), C); C = np.where(cream_[..., None], np.array(lin(fc)), C); C = np.where(jam[..., None], np.array(lin(jc)), C)
    m = mat("#ffffff", rough=.6, sss=.35, scale=.06, attr="col", spec=.3)
    for t in (-1, 0, 1): field(h[::-1], c, m, x0=t * L, y0=H, colors=C[::-1])
    snap(nm, 6.0, 2.0, 110, 3, 1.0)


def board():       # beaded rim of a milk glass stand
    n = 24; st = .25; x = np.linspace(-2, 8, 40); p = [(-.62, 0), (-.60, .10), (-.45, .20), (.05, .22), (.20, .30), (.30, .30), (.38, .18), (.40, 0)]
    q = spline(p, 60); V = np.stack([np.broadcast_to(x[:, None], (40, 60)), np.broadcast_to(q[None, :, 0], (40, 60)), np.broadcast_to(q[None, :, 1], (40, 60))], -1); sheet(V, M["milk"], .01)
    b = hide(ball(M["milk"], .12)); [place(b, at(i * st + .125, .30, .26)) for i in range(-3, n + 4)]
    snap("board", 6.0, 1.3, 90, 3, -.05)


# ---------- 9-slice frames ----------
def loop_shells(m, a, b, n, k, L, R, r=.0):
    """shells marching clockwise round a rectangle of half size a x b with n and k per side"""
    ms = [hide(shell(m, L=L, R=R, seed=i)) for i in range(3)]
    for s in range(4):
        half, cnt, off = (a, n, b) if s % 2 == 0 else (b, k, a); st = 2 * half / cnt
        for i in range(cnt): place(ms[i % 3], Matrix.Rotation(-s * math.pi / 2, 4, "Z") @ at(-half + (i + .5) * st, off - R * .7, 0) @ Matrix.Rotation(LEAN, 4, "X"))


def frame():       # card: shells, rope inside, rose corners. corner = 3 periods
    a = 1.6; st = .4; n = 8; loop_shells(M["cream"], a, a, n, n, .5, .215)
    ro = [hide(rosette(M["cream"], .50, seed=i)) for i in range(2)]; ch = [hide(cherry(M["cherry"], M["stem"], .20, seed=i)) for i in range(2)]; lv = leaf(M["leaf"], .52)
    for i, (x, y) in enumerate(((-1, 1), (1, 1), (1, -1), (-1, -1))):
        out = math.atan2(-y, -x); c = (x * (a - .04), y * (a - .04))
        for da in (-1.0, 1.0): place(lv, at(c[0] + .30 * math.cos(out + da), c[1] + .30 * math.sin(out + da), .35, out + da))
        place(ro[i % 2], at(*c, .42, i)); place(ch[i % 2], Matrix.Translation((c[0], c[1] - .14, .84)) @ Matrix.Rotation(-1.0, 4, "X"))
    snap("frame", 4.0, 4.0, 120)


def slab(w, h, r, m, H=.16, R=.16, z=0, n=700):
    """rounded, pillowy tablet with a dead flat middle"""
    c = (w + .3) / n; ny = int((h + .3) / c); X, Y = np.meshgrid((np.arange(n) + .5) * c - (w + .3) / 2, (np.arange(ny) + .5) * c - (h + .3) / 2)
    qx, qy = np.abs(X) - w / 2 + r, np.abs(Y) - h / 2 + r; sd = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
    t = np.clip(-sd / R, 0, 1); hh = H * np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1)); o = field(hh, c, m, cut=sd < c); o.location.z = z; return o


def round_path(w, h, r, n):
    a = np.linspace(0, np.pi / 2, 40); q = [np.c_[sx * (w / 2 - r) + r * np.cos(a + k * np.pi / 2), sy * (h / 2 - r) + r * np.sin(a + k * np.pi / 2)] for k, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1)))]
    return Outline(np.vstack(q))


def pads():
    """field, buttons, chips, track. Every straight run holds a whole number of beads."""
    glaze_ = lambda: mat("#a90a20", rough=.10, sss=.2, scale=.08, coat=1); I = lambda k: glaze_() if k == "glaze" else M[k]
    def beads(w, h, r, k, m, br, per=.2, z=.05):
        # straight runs at exact period; corners get whatever fits
        b = hide(ball(m, br)); nx = round((w - 2 * r) / per); ny = round((h - 2 * r) / per)
        for s in (1, -1):
            for i in range(nx): place(b, at(-(w / 2 - r) + (i + .5) * per, s * h / 2, z))
            for i in range(ny): place(b, at(s * w / 2, -(h / 2 - r) + (i + .5) * per, z))
        q = max(2, round(np.pi / 2 * r / per))
        for sx, sy, a0 in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)):
            for i in range(q): a = (a0 + (i + .5) / q) * np.pi / 2; place(b, at(sx * (w / 2 - r) + r * math.cos(a), sy * (h / 2 - r) + r * math.sin(a), z))
    # field: white tablet, beaded edge; focus version in cherry
    for nm, bm in (("field", "cream"), ("field-on", "cherry")):
        kit_(); slab(1.0, 1.0, .30, M["cream"], .10, .12); beads(1.0, 1.0, .30, 0, M[bm], .088); snap(nm, 1.4, 1.4, 120)
    # buttons: glossy cherry inside shells; pink icing inside beads
    for nm, m in (("btn", "glaze"), ("btn2", "blush")):
        kit_(); slab(1.6, 1.2, .6, I(m), .20, .26)
        ms = [hide(shell(M["cream"], .25, .10, seed=i)) for i in range(3)]; k = 2
        for s in (1, -1):
            for i in range(k): place(ms[i % 3], at(-.2 + (i + .5) * .2, s * .6, .02, 0 if s > 0 else math.pi) @ Matrix.Rotation(-.7, 4, "X"))
        q = 9
        for s in (1, -1):
            for i in range(q): a = ((i + .5) / q - .5) * np.pi + (0 if s > 0 else np.pi); place(ms[i % 3], at(s * .2 + .6 * math.cos(a), .6 * math.sin(a), .02, a - math.pi / 2) @ Matrix.Rotation(-.7, 4, "X"))
        snap(nm, 2.0, 1.6, 120)
    for nm, m in (("chip", "cream"), ("chip-on", "glaze"), ("chip-pink", "blush")):
        kit_(); slab(2.4, .9, .45, I(m), .19, .24); snap(nm, 2.8, 1.3, 120)
    kit_(); slab(1.3, .9, .45, M["blush"], .05, .06); beads(1.3, .9, .45, 0, M["cream"], .085); snap("track", 1.7, 1.3, 120)


# ---------- sprites ----------
def sprites():
    def one(nm, f, s=1.6, px=160, cy=0, cx=0):
        kit_(); f(); snap(nm, s, s, px, cx, cy, 14)
    tip = lambda x, y, z, a=0, t=-1.0: Matrix.Translation((x, y, z)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(t, 4, "X")
    ch = lambda r, x=0, y=0, z=0: place(hide(cherry(M["cherry"], M["stem"], r, seed=1)), tip(x, y - r * .8, z + r * .55))
    def nest(full):
        a = np.linspace(0, 2 * np.pi, 700); k = 16; q = k * a
        P = np.c_[(.50 + .06 * np.cos(q)) * np.cos(a), (.50 + .06 * np.cos(q)) * np.sin(a), .15 + .05 * np.sin(q)]; sweep(P, .125, 7, .42, m=M["cream"], name="nest"); slab(.95, .95, .47, M["blush"], .05, .06, n=300)
        if full: ch(.33, 0, 0, .12)
    one("nest", lambda: nest(0)); one("nest-on", lambda: nest(1), 1.6)
    def well(full):
        b = hide(ball(M["cream"], .095)); [place(b, at(.52 * math.cos(i * math.tau / 16), .52 * math.sin(i * math.tau / 16), .08)) for i in range(16)]; slab(.98, .98, .49, M["blush"], .05, .06, n=300)
        if full: place(hide(kiss(M["rose"], .33, .42)), at(0, 0, .03)); place(hide(ball(M["pearl"], .10)), at(0, 0, .50))
    one("well", lambda: well(0)); one("well-on", lambda: well(1))
    one("cherry", lambda: ch(.45, -.06, -.22), 1.6, 180, 0); one("kiss", lambda: place(hide(kiss(M["cream"], .58, .8)), at(0, 0, 0)), 1.6, 130)
    one("shell", lambda: place(hide(shell(M["rose"], 1.05, .42)), at(-.05, 0, 0, math.pi)), 1.8, 90)
    one("bow", lambda: place(bow(M["ribbon"], 1.6), at(0, 0, 0)), 3.0, 150, -.45); one("heart", lambda: place(heart_plaque(M["cherry"], M["pearl"], .60), at(0, 0, 0)), 1.7, 160)
    def posy():
        r = [rose([M["rose"], M["rose"], M["pink"], M["blush"]], .62, 1), rose([M["butter"], M["butter"], M["cream"], M["cream"]], .5, 2), rose([M["pink"], M["blush"], M["blush"], M["cream"]], .5, 3)]; l = leaf(M["leaf"], .8); fl = flower(M["cream"], M["pearl"], .18)
        for a, x, y in ((.4, .5, .2), (-.5, .6, -.25), (2.7, -.5, .2), (3.6, -.6, -.2), (1.4, .1, .4), (-1.7, -.1, -.35), (-1.1, .3, -.3)): place(l, at(x, y, .02, a))
        place(r[0], at(0, .05, .1)); place(r[1], at(.66, -.16, .06, 1)); place(r[2], at(-.66, -.12, .06, 2)); place(fl, at(.36, .44, .1)); place(fl, at(-.38, .42, .1)); place(fl, at(1.12, -.3, .05)); place(fl, at(-1.12, -.26, .05))
        ch(.2, .30, -.42, .1)
    one("posy", posy, 3.2, 150)


# ---------- lettering ----------
CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789&.,'!-"


def letters():
    """round-tip piping of every glyph on one sheet, with metrics in em"""
    from PIL import Image, ImageDraw, ImageFont
    em = 200; f = ImageFont.truetype(FONT, em); asc, desc = f.getmetrics(); pad = 26; W = 2048; row_h = asc + desc + 2 * pad - 60; x = y = 0; g = {}
    for c in CHARS:
        b = f.getbbox(c); w = b[2] - b[0] + 2 * pad
        if x + w > W: x, y = 0, y + row_h
        g[c] = dict(x=x, y=y, w=w, l=b[0] - pad, a=f.getlength(c)); x += w
    Hh = y + row_h; im = Image.new("L", (W, Hh)); d = ImageDraw.Draw(im)
    for c, q in g.items(): d.text((q["x"] - q["l"], q["y"] + pad - 40), c, 255, f)
    a = np.asarray(im) / 255.; cell = 1 / 100; dd = ndi.distance_transform_edt(a > .5) * cell
    h, k = puff(a, cell, .135, .135, 1.6, 2.0); h = h * 1.05 + ndi.gaussian_filter(np.random.default_rng(1).standard_normal(h.shape), 9) * .06 * (h > .05)
    kit_(); m = mat("#a5061d", rough=.16, sss=.3, scale=.08, coat=.8); field(h, cell, m, cut=ndi.binary_dilation(k)); snap("letters", W / 100, Hh / 100, 100, samples=10)
    json.dump(dict(em=em, w=W, h=Hh, row=row_h, base=asc + pad - 40, g=g), open(f"{OUT}/letters.json", "w"))


def flavours():
    for k, a in dict(lemon=("#f8dd86", "#f8dd86", "#fffaf0", "#f0c02a"), velvet=("#9c1526", "#9c1526", "#fff6ea", "#fff6ea"), carrot=("#c9803e", "#c9803e", "#fff1dc", "#fff1dc"), pound=("#f3cf8a", "#f3cf8a", "#fff1dc", "#fff1dc")).items(): kit_(); cut("cut-" + k, *a)


ALL = dict(frame=frame, pads=pads, shells=shells, letters=letters, side=side, swag=swag, sprites=sprites, row=row_, rope=rope_, curtain=curtain_, drip=drip, cut=cut, board=board, flavours=flavours)
LAST = dict(pads="track", sprites="posy", flavours="cut-pound")      # groups count as done when their last picture exists
if __name__ == "__main__":
    for n in sys.argv[1:] or ALL:
        if not sys.argv[1:] and os.path.exists(f"{OUT}/p_{LAST.get(n, n)}.png"): continue
        try: kit_(); ALL[n](); print("done", n, flush=True)
        except Exception: import traceback; traceback.print_exc()
