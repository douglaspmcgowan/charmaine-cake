"""roll.py: fondant worked by hand, from one kneaded lump. The palm heels it out, a rolling pin takes it to the edges, a second piece is pressed on for the cake to stand on, and the yellow is rolled and pressed. The film and the finished surface are the same piece of work.

Fondant is stiff. It moves only where a hand or the pin is on it, and what lies ahead is pushed along whole. So nothing here flows: each push squeezes the dough it has been over to the gap under it, and the dough ahead moves on by exactly what was squeezed out.

  python roll.py tall|wide plan OUT.png       quick shaded strips, no Blender
  python roll.py tall|wide film FRAMES FPS    the surface at every frame; then: knife.py NAME-fondant draw ..."""
import sys, os, math, numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates, zoom
import knife
from knife import Shape, WORK, BOARD, PINK, YELLOW, step, tone, shade
def plan(name):
    """palm: t0, t1, from, direction in degrees, how far, half as wide as the push, gap. pin: the same, and the pin is as wide as the board needs."""
    if name == 'tall':
        lump = (0, .05, 1.52, 1.72, 1.7); P = [('palm', (.1, .35), 52, 1.25, 1.0, .78), ('palm', (-.1, -.15), 232, 1.30, 1.0, .74), ('palm', (-.1, .35), 131, 1.25, 1.0, .70), ('palm', (.1, -.15), 308, 1.30, 1.0, .68)]
        R = [((0, 0), 2, 3.0, 3.2, .52), ((0, 0), 181, 3.0, 3.2, .50), ((0, 0), 92, 5.9, 3.9, .20), ((0, 0), 267, 5.9, 3.9, .185), ((0, -4.95), 88, 9.9, 3.9, .135)]
        yellow = (0, -3.15, 1.20)
    else:
        lump = (0, 0, 2.55, 1.80, 2.0); P = [('palm', (-.6, .25), 152, 1.5, 1.05, .82), ('palm', (.6, -.25), 332, 1.5, 1.05, .80), ('palm', (.6, .25), 30, 1.5, 1.05, .74), ('palm', (-.6, -.25), 209, 1.5, 1.05, .72)]
        R = [((0, 0), 91, 3.8, 6.0, .50), ((0, 0), 269, 3.8, 6.0, .48), ((0, 0), 181, 8.6, 4.6, .185), ((0, 0), 1, 8.6, 4.6, .175), ((-7.4, 0), 1, 14.8, 4.6, .135)]
        yellow = (-2, -1.55, 1.34)
    t = .12; out = []
    for i, p in enumerate(P): out.append((p[0], t, t + .27, *p[1:])); t += .31
    t += .06
    for i, (o, a, far, w, gap) in enumerate(R): d = (.32, .32, .44, .44, .56)[i]; out.append(('pin', t, t + d, o, a, far, w, gap)); t += d + .05
    return lump, out, (t + .05, t + .72), (t + .80, t + 1.22), yellow
def pace(v): return np.clip(v, 0, 1) ** 1.25 * (1 - .25 * np.clip(v, 0, 1)) / .75 if v < 1 else 1.                    # leans in slowly, then follows through
def push(s, h, job, v):
    """The dough when this push is v of the way (0 to 1)."""
    kind, _, _, at, deg, far, wide, gap = job; a = math.radians(deg); T, B = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]); pin = kind == 'pin'; D = s.D; back = .35 if pin else .1; R = .34 if pin else .26
    S = np.arange(-back - .3, far + 2.6, D); room = wide + .9; C = np.arange(-room, room, D); q = map_coordinates(h, [(at[1] + np.multiply.outer(S, [T[1]]) + C * B[1] - s.Y[0]) / D, (at[0] + np.multiply.outer(S, [T[0]]) + C * B[0] - s.X[0]) / D], order=1, mode='nearest')
    curve = 0 * C if pin else .60 * wide * (1 - np.sqrt(1 - .92 * np.minimum(np.abs(C) / wide, 1) ** 2)); side = step(1.0, .90 if pin else .10, np.abs(C) / wide); start = step(-back, -back + (.30 if pin else .75), np.add.outer(S, -.5 * curve)); n = int(deg * 7 + 11); wob = gaussian_filter(np.random.default_rng(n).standard_normal(len(S) + 400), .5 / D)[200:-200]; wob /= wob.std() + 1e-9
    g = gap * (1 + (.045 if pin else .06) * wob)[:, None] + (0 if pin else .22 * gap * (C / wide) ** 2); hold = side * start; over = np.maximum(q - g, 0) * hold; left = q - over; lam = np.where(left > .01, q / np.maximum(left, .01), 1.).clip(1, 9)
    grow = np.cumsum(lam - 1, 0) * D; there = gaussian_filter((q > .02).astype(float), (.1 / D, .02 / D)) + 1e-4; z = (0, (.55 if pin else .16) / D); grow = gaussian_filter(grow * there, z) / gaussian_filter(there, z); P = S[:, None] + np.maximum.accumulate(grow, 0); p = -back + (far + back) * pace(v); out = np.empty_like(q)
    for j in range(len(C)):
        p = -back + (far + back) * pace(v) - curve[j] * min(1, 3 * v)                       # the heel of a hand is round, a pin is straight
        k = np.interp(p, P[:, j], S); x = np.where(S < p, np.interp(S, P[:, j], S), k + S - p); thin = np.interp(x, S, left[:, j]); whole = np.interp(x, S, q[:, j]); f = (S - p) / R; up = np.where(f <= 0, 0, 1 - np.sqrt(np.clip(1 - np.minimum(f, 1) ** 2, 0, 1))); bulge = .10 * np.exp(-((f - 1.25) / .55) ** 2) * side[j] * step(0, .5, whole - thin) * (v < 1); out[:, j] = thin + (whole - thin) * up + bulge * np.minimum(whole, 1) * (f > 0)
    # back on the board; what the push never reached stays as it was
    x, y = s.GX - at[0], s.GY - at[1]; u, w = x * T[0] + y * T[1], x * B[0] + y * B[1]; new = map_coordinates(out, [(u - S[0]) / D, (w - C[0]) / D], order=1, mode='nearest'); k = step(-back - .28, -back - .02, u) * step(room, room - .25, np.abs(w)); done = h + (new - h) * k; return done if pin else gaussian_filter(done, .055 / D * min(1, 4 * v))      # soft dough closes over the edges of a push
def lump(s, L):
    """Kneaded, not a ball: a squat, uneven piece with the fold of the last turn still in it."""
    x0, y0, rx, ry, top = L; x, y = (s.GX - x0) / rx, (s.GY - y0) / ry; a = np.arctan2(y, x); r = (np.abs(x) ** 2.5 + np.abs(y) ** 2.5) ** .4 * (1 + .05 * np.cos(2 * a + .6) + .035 * np.cos(3 * a + 2) + .012 * np.cos(7 * a + 1) + .010 * s.soft(.12, 4)); body = top * np.clip(1 - np.clip(r, 0, 1) ** 3.2, 0, 1) ** .55 * (1 + .035 * s.soft(.5, 6))
    turn = r - (.30 + .115 * (a + np.pi) / 1.35 + .02 * np.sin(4 * a)); fold = np.exp(-(turn / .035) ** 2) * step(-2.6, -1.7, a) * step(2.4, 1.2, a); lap = step(-.02, .30, turn) * step(.62, .2, turn) * step(-2.6, -1.7, a) * step(2.4, 1.2, a); return np.where(r < 1, np.maximum(body * (1 - .10 * fold) + .07 * lap * step(1, .8, r), 0), 0)
def stand(s, v):
    """The second piece: a ball set down, pressed twice with the flat of the hand into the slope the cake stands on, its edges smoothed into the sheet."""
    if v <= 0: return 0 * s.GX
    k = .5 * step(.14, .46, v) + .5 * step(.56, .95, v); x, y = s.GX - s.cake[0], s.GY - s.cake[1] - .10 * (1 - k); q = math.sin(knife.TIP); grow = .74 + .26 * k; x, y = x / grow, y / (grow * (1.12 - .12 * k)); lean = s.soft(.8, 43); e = np.hypot(x / 1.36, y / (1.36 * q)) + 1e-6; d = (e - 1) * np.hypot(x, y) / e + .035 * s.soft(.6, 41)
    slope = .16 * np.logaddexp(0, (.30 - y / math.tan(knife.TIP)) / .16); rim = np.clip((.66 + .07 * lean - d) / (1.12 + .7 * step(-.3, .7, y) + .10 * lean), 0, 1); ball = 1.50 * np.clip(1 - np.minimum((d + .74) / 1.14, 1).clip(0) ** 2.3, 0, 1) ** .6; end = slope * (rim * rim * (3 - 2 * rim)); return (ball + (end - ball) * k) * step(0, .12, v) ** .5


def onto(h, up, v=1.):
    """Laid on the sheet: at first with a crease all round where it touches, and none once its edges have been smoothed in."""
    k = .05; loose = np.where(up > .004, h + k * np.logaddexp(0, (up - .03) / k) - k * math.log(2) * step(.12, .0, up), h) if up.max() > 0 else h; m = step(.50, .92, v); return loose * (1 - m) + (h + up) * m
def yellow(s, Y, v):
    """A bit of yellow rolled longer under the fingers, then pressed on and patted square: its corners stay soft."""
    x0, y0, half = Y; r1 = .345; vol = half * 2 * r1 * .13; k = step(0, .55, v); L = .16 + (half - r1 - .16 - .05) * k; r = math.sqrt(vol / (2 * (L + .12)) / 1.5) ; r = max(r, .11); flat = step(.60, .97, v); L += .05 * flat; wide = r + (r1 - r) * flat; top = 1.5 * r + (.13 - 1.55 * r) * flat; x, y = s.GX - x0, s.GY - y0 - .025 * np.sin((s.GX - x0) * 1.9 + .8)
    wide = wide * (1 + .05 * np.sin(x * 4.1 + 1) + .03 * np.sin(x * 9 + 2)); rc = wide * (1 - .62 * flat); e = 1 + (np.hypot(np.maximum(np.abs(x) - L - wide + rc, 0), np.maximum(np.abs(y) - wide + rc, 0)) + np.minimum(np.maximum(np.abs(x) - L, np.abs(y)) - wide + rc, 0) - rc) / wide; dents = 1 - .13 * flat * sum(np.exp(-((x - c) / .15) ** 2 - ((y - o) / .14) ** 2) for c, o in [(-.68 * half, .02), (-.36 * half, -.03), (-.02, .02), (.33 * half, -.02), (.66 * half, .03)]); return top * np.clip(1 - np.clip(e, 0, 1) ** 3.2, 0, 1) ** .55 * dents
def work(name, D, times, keep):
    s = Shape(name, D); L, jobs, ts, ty, Y = plan(name); T = .13; h = lump(s, L); skin = .0035 * s.soft(.5, 71) + .0014 * s.soft(.11, 72) + .0007 * s.soft(.03, 73); c = tone(.018 * s.soft(.9, 74)); todo = list(enumerate(times)); vol = lambda a: round(float(a.sum() * D * D), 2); print('lump', vol(h))
    def look(t, show):
        while todo and todo[0][1] <= t + 1e-9: i, tt = todo.pop(0); a, col = show(tt); keep(i, s, a + skin * step(.02, .10, a) - T, col, a > .004)
    for j in jobs: look(j[1], lambda t: (h, c)); look(j[2] - 1e-6, lambda t: (push(s, h, j, (t - j[1]) / (j[2] - j[1])), c)); h = gaussian_filter(push(s, h, j, 1.), .010 / D); print(j[0], j[4], vol(h), 'thinnest seen', round(float(h[(abs(s.GX) < s.W / 2) & (abs(s.GY) < s.H / 2)].min()), 3), flush=True)
    look(ts[0], lambda t: (h, c)); look(ts[1], lambda t: (onto(h, stand(s, (t - ts[0]) / (ts[1] - ts[0])), (t - ts[0]) / (ts[1] - ts[0])), c)); h = onto(h, stand(s, 1.)); base = h.copy(); look(ty[0], lambda t: (h, c))
    def gold(v): u = yellow(s, Y, v); k = step(.004, .03, u)[..., None]; dip = .03 * step(.6, 1, v) * step(.35, .0, np.hypot(np.maximum(np.abs(s.GX - Y[0]) - Y[2] + .2, 0), s.GY - Y[1]) - .2) * 1; return h - dip * (u < .004) * 0 + u, c * (1 - k) + YELLOW * k
    look(ty[1], lambda t: gold((t - ty[0]) / (ty[1] - ty[0]))); h, c = gold(1.); look(1e9, lambda t: (h, c)); s.end = ty[1]; return s, h + skin * step(.02, .1, h) - T, c, base + skin * step(.02, .1, base) - T
def film(name, n, fps, D=.013):
    d = f'{WORK}/knife-{name}-fondant'; os.makedirs(d, exist_ok=True)
    def keep(i, s, h, c, on): b = gaussian_filter((~on).astype(np.float32), .8)[..., None]; np.savez(f'{d}/{i:03d}.npz', h=h.astype(np.float32), c=(np.clip(c * (1 - b) + BOARD * b, 0, 1) ** .5 * 255).astype(np.uint8))
    return work(name, D, [i / fps for i in range(n)], keep)[0]
def finished(name, D=.0065):
    f = f'{WORK}/knife-{name}-fondant-end.npz'
    if not os.path.exists(f): s, h, c, bh = work(name, D, [], None); np.savez(f, bh=bh.astype(np.float32), bc=tone(.018 * s.soft(.9, 74)).astype(np.float32), h=h.astype(np.float32), c=c.astype(np.float32))
    z = np.load(f); return Shape(name, D), z['bh'], z['bc'], z['h'], z['c']
if __name__ == '__main__' and sys.argv[2] == 'film': film(sys.argv[1], int(sys.argv[3]), int(sys.argv[4]))
elif __name__ == '__main__':
    from PIL import Image; name, what, out = sys.argv[1:4]; end = plan(name)[3][1]; n = 24; pics = {}
    def keep(i, s, h, c, on): pics[i] = shade(s, h + .13, c, 230 if name == 'tall' else 520)
    s, h, c, b = work(name, float(os.environ.get('GRID', .026)), list(np.linspace(0, end + .01, n)), keep); print('ends', end); a = [Image.fromarray(pics[i]) for i in range(n)]; across = 8 if name == 'tall' else 4; W, H = a[0].size; o = Image.new('RGB', ((W + 6) * across, (H + 6) * -(-n // across)), 'white'); [o.paste(p, ((W + 6) * (i % across), (H + 6) * (i // across))) for i, p in enumerate(a)]; o.save(out)
