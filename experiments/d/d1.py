"""d1-moulded: a lump of blue fondant is dropped on the icing and pressed into the pillow; then seams, rope, gold, the purple lump, pearls. python d1.py [frames to try, 1,5,9]"""
from stage import *
from mathutils import Matrix
NF, FPS = 46, 12; HIGH = 9.; q_ = np.random.default_rng(5)
come = lambda t, land, d=.34, h=HIGH: h * (1 - after(t, land - d, d)) ** 2                    # brought down quickly and set down gently
# ---------------------------------------------------------------- when things happen, in seconds
LAND = .42
PRESS = [(.68, .15, -.35, .62, .30), (.86, -.60, .30, .58, .24), (.99, .62, .05, .60, .26), (1.14, -.25, -.72, .55, .20), (1.25, .30, .62, .60, .16)]     # when, where on the pillow, how wide, how deep
PINCH = [(1.21, 1, -1), (1.30, -1, -1), (1.43, 1, 1), (1.50, -1, 1)]
SEAM = 1.50, .040; ROPE = 1.58, 1.24; GOLD = 2.06; PURPLE = 2.32; SQUEEZE = [(2.44, .2, .16), (2.54, 2.6, .15), (2.64, -1.7, .17), (2.73, .6, .14)]
FOLD = [(2.58, 0), (2.67, 2), (2.78, 1), (2.85, 3)]; PEARL = 2.94; CREST = 3.34; LOOSE = [2.20, 2.48, 2.98, 2.74]
order = [(w, i) for i in range(-4, 5) for w in (0, 1)]; seam_t = {}
for w, i in order: seam_t[w, i] = SEAM[0] + (i + 4 + 8.6 * w) * SEAM[1] * .92 + float(q_.uniform(-.012, .012))


def wide(t, x, y):
    """How far each spot has gone from lump to pillow. Every press takes its own neighbourhood along; the corners wait to be pinched out."""
    left = np.ones(x.shape)
    for (a, px, py, r, d) in PRESS: g = np.exp(-((x - px) ** 2 + (y - py) ** 2) / (2 * (r * 1.15) ** 2)); left = left * (1 - (.30 + .60 * g) * ease((t - a) / .15))
    body = 1 - left * (1 - ease((t - 1.15) / .28)); w = body; o = 0
    for a, sx, sy in PINCH:
        m = s01(x * sx) ** 1.7 * s01(y * sy) ** 1.7; p = ease((t - a) / .15); p = p + .16 * np.exp(-((t - a - .17) / .07) ** 2); w = w * (1 - m) + m * np.where(p > 0, body * .55 * (1 - p) + p, body * .55); o = o + m ** 2 * .16 * bump(t, a, .10, .20)
    return w, o
def dents(t, x, y):
    z = np.zeros(x.shape)
    for (a, px, py, r, d) in PRESS: e = np.hypot((x - px) * 1.25, y - py); z += .30 * bump(t, a - .02, .09, .42) * d * (.5 * np.exp(-((e - .46) / .17) ** 2) - .6 * np.exp(-(e / .34) ** 2)); n = r * 7; ux, uy = math.cos(n), math.sin(n); z -= sum(q * d * bump(t, a - .02 + o, .09, .42) * np.exp(-((((x - px) * 1.25 * ux + (y - py) * uy - k * .19) / .125) ** 2 + ((-(x - px) * 1.25 * uy + (y - py) * ux) / .20) ** 2)) for k, q, o in ((-1, .85, 0), (1, .66, .03)))   # two thumbs side by side, one a little later and lighter
    z -= (.085 * ring_down(t, GOLD - .02, 2.6, 7) + .10 * ring_down(t, PURPLE - .02, 2.6, 7)) * np.exp(-((x * 1.4) ** 2 + (y * 1.2) ** 2) / .5)
    return z * s01((1 - np.maximum(np.abs(x), np.abs(y))) / .10)
def lump(x, y, sgn, t):
    """A ball rolled between the palms, not quite round. It keeps its bulk as it slumps."""
    a, r = disc(x, y); f = after(t, LAND - .03, .27); f = f * f * (3 - 2 * f) + .22 * ring_down(t, LAND + .20, 2.6, 7); al = r * PI / 2; lat = sgn * (PI / 2 - al); n = 1 + .035 * np.sin(2 * a + .7) * np.sin(al) + .022 * np.sin(3 * a + lat * 1.3) * np.sin(al) + .018 * np.sin(5 * a + 2 + lat * 3) * np.sin(al)
    b = 1.20 - .36 * f; flat = .10 + .34 * f; e = 1 - .22 * f; R_ = np.sin(al) ** e * n; Z = b * (1 - flat) + sgn * b * np.cos(al) ** (1 - .15 * f) * n; stretch = 1 + .07 * (t < LAND)
    crease = .030 * np.exp(-((R_ * np.sin(a - .8) - .16 - .12 * R_ * np.cos(a - .8)) / .035) ** 2) * s01(1.1 - r) * (sgn > 0); return R_ * np.cos(a), R_ * np.sin(a), np.maximum((Z - crease) * stretch, 0)
def blue(S, t):
    if t >= 3.15: S.top.verts(S.top.V); S.bot.verts(S.bot.V); return
    T, B = lump(*S.uv, 1, t), lump(*S.uvb, -1, t); s = math.sqrt(V0 / volume(T, B)); T, B = (T[0] * s, T[1] * s, T[2]), (B[0] * s, B[1] * s, B[2]); out = []
    for (x, y), L, sg in ((S.uv, T, 1), (S.uvb, B, -1)): w, o = wide(t, x, y); X, Y, Z, k = pillow(x, y, sg); q = np.where(w > 1, 1 + (w - 1) * .6, w); out.append([L[0] + (X - L[0]) * q, L[1] + (Y - L[1]) * q, L[2] + (Z - L[2]) * np.minimum(w, 1) + o, k, w])
    if t < 1.86:
        dome = s01(1 - np.abs(S.uv[0]) ** 3) * s01(1 - np.abs(S.uv[1]) ** 3) * (1 - np.minimum(out[0][4], 1) * .5); C = lambda c: volume((out[0][0], out[0][1], out[0][2] + c * dome), out[1][:3]); v0, v1 = C(0), C(.1); c = float(np.clip((V0 - v0) / (v1 - v0) * .1, -.30, .45)); out[0][2] += c * dome * (1 - ease((t - 1.45) / .4))
    x, y = S.uv; X, Y, Z, k, w = out[0]
    def press(d, i, v):
        a = np.vectorize(lambda j: seam_t.get((d, int(j)), SEAM[0] + .5))(i[0] if False else np.arange(-9, 10)); a = a[np.clip(i.astype(int) + 9, 0, 18)] + .10 * v; p = ease((t - a) / .07); return p * (1 + .75 * np.exp(-((t - a - .08) / .055) ** 2))
    Z = Z + dents(t, x, y) + seams(x, y, k, press); drop = HIGH * (1 - s01(t / LAND) ** 1.7) if t < LAND else 0
    S.top.verts(np.dstack([X, Y, np.maximum(Z, 0) + drop]).reshape(-1, 3)); X, Y, Z, k, w = out[1]; S.bot.verts(np.dstack([X, Y, Z + drop]).reshape(-1, 3))
def dots(S, t):
    for n, p in enumerate(sorted(S.dots, key=lambda p: p.at[0] * .8 + p.at[1] * .3)): a = 2.10 + n * .016; p.show(t > a - .1); u = after(t, a - .1, .1); p.move((0, 0, .30 * (1 - u) ** 2 + (float(dents(t, np.array(p.at[0] / 1.4), np.array(p.at[1] / 1.2))) if t > 1.9 else 0)))


PLACE = {0: 0, 2: 1, 3: 2, 1: 3}                                                      # which quarter of the rope each corner's ornament is threaded on
def thread(S, k, M, on):
    for p in S.corner[k]: p.show(on); p.o.matrix_basis = M @ p.m
def cord(S, t):
    """One long rope let down from above. What has been laid stays put; the rest bends up out of the way and is as long as what is still to lay."""
    c0 = (S.rope[0].P[:, :3] + S.rope[1].P[:, :3]) / 2; a, d = ROPE
    for r in S.rope: r.o.data.splines[0].use_cyclic_u = t > a + d
    if t > a + d: [r.points(r.P[:, :3]) for r in S.rope]; [r.show(True) for r in S.rope]; [thread(S, k, Matrix(), True) for k in range(4)]; return
    [r.show(t > a - .36) for r in S.rope]; [thread(S, k, Matrix(), t > a - .36) for k in range(4)]
    if t <= a - .36: return
    u = after(t, a, d); u = u + .035 * math.sin(u * 4 * PI) * (1 - u) ; n = len(c0); c = int(np.clip(u, 0, 1) * (n - 1)); P, T, A, B = kit.frames(c0, True); ds = np.linalg.norm(np.roll(c0, -1, 0) - c0, axis=1).mean(); new = c0.copy(); A2, B2 = A.copy(), B.copy()
    t0 = T[max(0, c - 6):c + 7].mean(0) if c < n - 7 else T[c]; t0 = t0 / np.linalg.norm(t0); out = c0[c] * (1, 1, 0); out = out / np.linalg.norm(out); m = n - 1 - c
    if m > 0:
        s = np.arange(1, m + 1) * ds; g = 1 - np.exp(-(s / .55) ** 1.3); up = np.array([0, 0, 1.]) + .20 * out + .10 * np.sin(7 * t) * t0; up /= np.linalg.norm(up); D_ = t0[None] * (1 - g)[:, None] + up[None] * g[:, None] + (.18 * np.sin(s * 1.6 - 9 * t) * g)[:, None] * t0[None]; D_ /= np.linalg.norm(D_, axis=1)[:, None]; new[c + 1:] = c0[c] + np.cumsum(D_, 0) * ds; a_, tt = A[c], T[c]
        for j in range(m): a_ = a_ - D_[j] * (a_ @ D_[j]); a_ /= np.linalg.norm(a_); A2[c + 1 + j] = a_; B2[c + 1 + j] = np.cross(a_, D_[j])
    fall = come(t, a, .36);
    for r in S.rope: o = r.P[:, :3] - c0; al, be = (o * A).sum(1), (o * B).sum(1); q = new + A2 * al[:, None] + B2 * be[:, None]; q[:c + 1] = r.P[:c + 1, :3]; q[:, 2] += fall; r.points(q)
    T2 = T.copy();
    if m > 0: T2[c + 1:] = D_
    for k, j in PLACE.items():
        j = int(j * n / 4); M = Matrix.Translation(new[j] + (0, 0, fall))
        if j > c: M = M @ Matrix((np.stack([T2[j], A2[j], np.cross(A2[j], T2[j])], 1) @ np.stack([T[j], A[j], B[j]], 1).T).tolist()).to_4x4()
        thread(S, k, M @ Matrix.Translation(-c0[j]), True)


ARM = np.array(kit.smoothpts([(.60, .10), (.76, .42), (.93, .74), (.86, 1.04), (.52, 1.20), (.0, 1.16)], 8, False)); SEG = np.diff(ARM, axis=0); LEN = np.hypot(*SEG.T); AT = np.cumsum(LEN) - LEN / 2; AT /= AT[-1]; PHI = np.unwrap(np.arctan2(SEG[:, 1], SEG[:, 0]))
def strap(p, flop=0.):
    """A gold strap from standing open like a tulip to bent over the top: it turns at every point along it and never changes length."""
    if p >= 1: return ARM
    lean = .92 - .62 * AT ** 1.4 + flop * AT; a = ease(p * 1.55 - .55 * AT); f = lean + (PHI - lean) * a - .22 * np.sin(PI * p) * AT * (1 - AT) * 4 * .5; return np.vstack([ARM[:1], ARM[0] + np.cumsum(np.c_[np.cos(f), np.sin(f)] * LEN[:, None], 0)])
def gold(S, t):
    on = t > GOLD - .34; z = come(t, GOLD); S.ring.show(on); S.ring.move((0, 0, z)); when_ = {q: a for a, q in FOLD}
    for q, a in enumerate(S.arms):
        p = after(t, when_[q], .30); flop = -.16 * ring_down(t, GOLD + .01 * q, 2.6, 5) + .10 * z / HIGH + (.05 * ring_down(t, PURPLE, 3, 6)); L = strap(p, flop); th = .55 + q * PI / 2; c, n = math.cos(th), math.sin(th)
        for x, w in zip(a['tubes'], (-.055, 0, .055)): x.show(on); x.points(x.P[:, :3] if p >= 1 and not z else np.c_[L[:, 0] * c - w * n, L[:, 0] * n + w * c, L[:, 1] + z])
def purple(S, t):
    p = S.navy; on = t > PURPLE - .34; p.show(on)
    if not on or t > 3.15: p.verts(p.V); return
    V = p.V.reshape(-1, 193, 3); z1 = V[..., 2]; r1 = np.hypot(V[..., 0], V[..., 1]); th = np.arctan2(V[..., 0], -V[..., 1]); s = np.r_[0, np.cumsum(np.hypot(np.diff(r1[:, 90]), np.diff(z1[:, 90])))]; s /= s[-1]; f = after(t, PURPLE, .18); f = ease(f) + .2 * ring_down(t, PURPLE + .1, 3, 7); al = -1.32 + (PI / 2 + 1.32) * s; R_ = .665 * (.90 + .10 * f); line_ = -1.05 + .55 * np.sin(2.6 * s[:, None]); crease = np.exp(-((th - line_) / .075) ** 2) * ease((s[:, None] - .25) / .15) * (1 - ease((s[:, None] - .80) / .12)); r0 = (R_ * np.cos(al) ** (1 - .12 * f))[:, None] * (1 + (.055 * np.sin(2 * th + 1) + .04 * np.sin(3 * th + 4 * s[:, None]) + .015 * np.sin(5 * th - 7 * s[:, None])) * np.sin(PI * s01(s[:, None])) - .055 * crease); z0 = .05 + (.665 * (1.22 - .34 * f) * (np.sin(al) + .97))[:, None] * np.ones_like(th); left = np.ones_like(th); dz = np.zeros_like(th)
    for a, h, d in SQUEEZE: e = np.exp(-((np.sin((th - h) / 2)) / .55) ** 2) + np.exp(-((np.cos((th - h) / 2)) / .55) ** 2); left *= 1 - (.25 + .6 * s01(e)) * ease((t - a) / .13); dz += -d * bump(t, a - .02, .08, .25) * np.exp(-((np.sin((th - h) / 2)) / .20) ** 2 - ((s[:, None] - .30) / .16) ** 2)
    w = 1 - left * (1 - ease((t - 2.68) / .25)); top = ease((s[:, None] - .62) / .25); w = w * (1 - top) + w[:, :-1].mean(1, keepdims=True) * top; r = r0 + (r1 - r0) * w + dz * (r1 > .02); z = z0 + (z1 - z0) * w; r = np.where(f > 0, np.minimum(r, .60 + .25 * np.maximum(z - .25, 0) * (w + .0) + 1.3 * np.maximum(z - .62, 0) + (1 - s01(f)) * .1), r) if t < 3 else r; r[-1] = .004; p.verts(np.stack([r * np.sin(th), -r * np.cos(th), z + come(t, PURPLE)], -1).reshape(-1, 3))


def trims(S, t):
    for p, a in zip(S.loose, LOOSE): p.show(t > a); p.move((0, 0, -.20 * (1 - ease((t - a) / .34))))      # pressed up through the icing, which swells first
    for q, a in enumerate(S.arms):
        st = PEARL + .05 * [0, 2, 1, 3][q]; n = len(a['pearls'])
        for i, p in enumerate(a['pearls']): j = i % (n // 2); b = st + (j / (n // 2)) * .30 + (.03 if i >= n // 2 else 0); p.show(t > b - .07); u = after(t, b - .07, .09); o = p.at - (0, 0, .6); o = o / np.linalg.norm(o); p.move(o * .08 * (1 - u) ** 2 - o * .012 * bump(t, b, .02, .08))
        b = 2.90 + .055 * [0, 3, 2, 1][q]; th = .55 + q * PI / 2 + PI / 4; on = t > GOLD - .34; z = come(t, GOLD); a['ruby'].show(on); a['ruby'].move((0, 0, z)); f = a['fleur']; f.show(on); V = f.V.copy()   # the lilies are already on the ring
        lean = -.05 * ring_down(t, GOLD, 3, 6); V[:, :2] += np.outer(np.maximum(V[:, 2] - .28, 0) * lean + .06 * lean, (math.sin(th), -math.cos(th))); V[:, 2] += z - .095 * (1 - ease((t - b + .25) / .22)); f.verts(V)      # standing on the rim until they are slid up against the purple
        for j, (tb, bs) in enumerate(a['side']):
            u = after(t, b + .12 + .06 * j, .16); tb.show(u > 0); P = tb.P[:, :3]; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; e = np.minimum(d, max(u, .05) * d[-1]); tb.points(np.stack([np.interp(e, d, P[:, i]) for i in range(3)], -1) if u < 1 else P)
            for i, p in enumerate(bs): c = b + .30 + .06 * j + .02 * i; p.show(t > c)
    z = come(t, CREST, .30, 8.) - .03 * ring_down(t, CREST, 3, 8); T_ = Matrix.Translation((0, 0, z)) @ Matrix.Translation((0, 0, 1.2)) @ Matrix.Rotation(.20 * s01(z / 1.2) + .08 * float(ring_down(t, CREST, 2.6, 7)), 4, 'Y') @ Matrix.Translation((0, 0, -1.2))     # ball and lily are one piece, set on the top
    for p in (S.cap, S.crest): p.show(t > CREST - .30); p.o.matrix_basis = T_ @ p.m
    m = S.gm.copy(); m.translation.z -= .085 * ring_down(t, GOLD - .02, 2.6, 7) + .10 * ring_down(t, PURPLE - .02, 2.6, 7); S.g.matrix_basis = m


def nestling(S, t):
    """Icing is pushed out from under the lump: it swells up in front, runs a little too far, and settles."""
    t_ = math.radians(scene.TIP); x, y = S.gx, S.gy - scene.BASE[1]; r = np.hypot(x / 1.36, y / (1.36 * math.sin(t_))); u = t - LAND + .05 - .055 * r; a = 1 - np.exp(-np.maximum(u, 0) / .10) * np.cos(np.maximum(u, 0) * 7); a = np.where(u > 0, a, 0)
    for (b, *_, d) in PRESS: a = a + .10 * ring_down(t, b + .05 * r, 2.4, 7) * d / .3
    a = a + (1 - a) * ease((t - 1.6) / .4); h = S.h0 + (S.h1 - S.h0) * a
    for p, b in zip(S.loose, LOOSE):
        k = float(bump(t, b - .16, .22, .26))
        if k > 0: c = S.hang.matrix_world @ p.m.translation; h = h + .055 * k * np.exp(-((x - c.x) ** 2 + (S.gy - c.y) ** 2) / .012)
    S.icing(h)


STATE = {}
def draw(i, _=0):
    global V0
    if not STATE: S = STATE['S'] = Stage(); T, B = pillow(*S.uv, 1), pillow(*S.uvb, -1); V0 = volume(T[:3], B[:3]); STATE['V'] = V0
    S = STATE['S']; t = i / FPS; V0 = STATE['V']; nestling(S, t); S.hang.location.z = scene.BASE[2] - .42 * (1 - ease((t - LAND) / .42)); on = t > .02; S.top.show(on); S.bot.show(on); blue(S, t); dots(S, t); cord(S, t); gold(S, t); purple(S, t); trims(S, t); bpy.context.view_layer.update()
if __name__ == '__main__':
    a = sys.argv[1:]; name = 'd1-moulded'
    clip(name, NF, draw, FPS, only=[int(q) for q in a[0].split(',')] if a else None)
