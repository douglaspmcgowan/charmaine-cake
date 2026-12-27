"""films.py STYLE [FRAME...]: the name on the home page being written, for web/assets/preview/letters-STYLE.mp4. Run it until it says DONE:   SCRIPT=films.py web/bake/words.sh chunky
Piped styles: the icing leaves the nozzle fat and high, then settles; a bead swells where she slows; as she stops, it is pulled off with a little tail that sinks back. Cutouts: lowered tilted, one edge touches, then patted flat. Ropes: laid from one end, the rest still in the air.
"""
import words; from words import *; import common, pickle
common.OUT = os.path.join(ROOT, 'web', 'assets', 'preview'); os.makedirs(common.OUT, exist_ok=True); FPS, N = 12, 36; GO, END = .12, 2.58      # seconds: first touch, last touch
def kept(name, make):
    f = f'{WORK}/{name}.pkl'
    if not os.path.exists(f): pickle.dump(make(), open(f + '.part', 'wb')); os.replace(f + '.part', f)
    return pickle.load(open(f, 'rb'))
def strokes(style):
    a, b = hands.name(style); L = [sum(np.hypot(*np.diff(s['xy'], axis=0).T).sum() + 2 * s['r'].mean() for s in w) for w in (a, b)]; T = sum(L) * 1.04; out = [dict(s, t=GO + (END - GO) * s['t'] * L[0] / T) for s in a] + [dict(s, t=GO + (END - GO) * (1 - L[1] / T + s['t'] * L[1] / T)) for s in b]; return out
def laid(style): h, _, _ = bare(KIND[style]); s = strokes(style); return s, lay(h, s, *((.24, .30, 1.1) if KIND[style] == 'frosting' else (.13, .22, 2.2)))[0]
def cover_top(h, P):
    top = np.full(h.shape, -9., np.float32)
    for p in P:
        for px, py, zz, rr in p[::2]:
            k = int(rr / D) + 1; cx, cy = (px - X[0]) / D, (py - Y[0]) / D; ix, iy = int(round(cx)), int(round(cy)); b = np.s_[iy - k:iy + k + 1, ix - k:ix + k + 1]; g = np.arange(-k, k + 1); d = 1 - (((g + ix - cx)[None] ** 2 + (g + iy - cy)[:, None] ** 2) * (D / rr) ** 2); top[b] = np.maximum(top[b], np.where(d > 0, zz + .85 * rr * np.sqrt(np.clip(d, 0, 1)), -9))
    return top
def spike(x, y, z, r, up, lean):
    """The tail left when the nozzle is pulled away: wide at its foot, thin and bent over at its tip."""
    u = np.linspace(0, 1, 9); a = np.linspace(0, 2 * np.pi, 14, endpoint=False); R = r * (.80 * (1 - u) ** 1.7 + .10 * (1 - u) + .015); cx, cy = x + lean[0] * up * .55 * u ** 2, y + lean[1] * up * .55 * u ** 2; cz = z + up * u
    V = np.stack([cx[:, None] + R[:, None] * np.cos(a), cy[:, None] + R[:, None] * np.sin(a), np.repeat(cz[:, None], 14, 1)], -1).reshape(-1, 3); i = np.arange(9 * 14).reshape(9, 14); j = np.roll(i, -1, 1); return V, [tuple(f) for f in np.stack([i[:-1], j[:-1], j[1:], i[1:]], -1).reshape(-1, 4)] + [tuple(i[-1]), tuple(i[0][::-1])]


def pipe_frame(style, s):
    h, col, _ = bare('frosting'); S, P = kept(f'laid-{style}', lambda: laid(style)); R = float(np.median(np.concatenate([q['r'] for q in S]))); live, sk = [], []
    for q, p in zip(S, P):
        t = q['t']; k = int(np.searchsorted(t, s))
        if s < t[0]: continue
        k = max(k, min(4, len(p))); p = p[:k].copy(); L = np.r_[0, np.cumsum(np.hypot(*np.diff(p[:, :2], axis=0).T))]; young = np.exp(-(s - t[:k]).clip(0) / .11); r0 = p[:, 3].copy(); p[:, 3] *= 1 + .13 * young; p[:, 2] += r0 * .30 * young; back = L[-1] - L; a = s - t[-1]
        if a < 0: m = max(k - 14, 0); v = (L[-1] - L[m]) / max(t[k - 1] - t[m], 1e-3); slow = np.clip(1.4 - v / 6, 0, 1); p[:, 3] *= 1 + (.14 + .22 * slow) * np.exp(-(back / (1.1 * R)) ** 2); p[:, 2] += R * .35 * np.exp(-(back / (1.0 * R)) ** 2)
        elif a < .42: g = np.exp(-a / .13); p[:, 3] *= 1 + .16 * g * np.exp(-(back / R) ** 2); m = max(k - 8, 0); w = p[-1, :2] - p[m, :2]; w = w / (np.hypot(*w) + 1e-9); sk.append(spike(*(p[-1, :2]), p[-1, 2] + .35 * r0[-1], r0[-1] * .8, r0[-1] * (.5 + 2.1 * g), w))
        live.append(p); sk += [skin(b) for b in bends(p)]
    kit.reset(37); g = h
    if live: g = foot(h, col, cover_top(h, live), R, .10 if style == 'chunky' else .15); solid(sk, icing2('piping', CREAM), melt=R * .12, soft=3)
    sheet(g, col, 'frosting', 2)
def rope_frame(style, s):
    h, col, _ = bare('fondant'); S, P = kept(f'laid-{style}', lambda: laid(style)); q = np.random.default_rng(8); down, sk = [], []; R = float(np.median(np.concatenate([a['r'] for a in S])))
    for a, p in zip(S, P):
        n = len(p); w = blur(q.standard_normal(n + 40), 26)[20:-20]; w = w / (w.std() + 1e-9); press = np.clip(.13 + .13 * w, 0, .42) if n > 30 else np.full(n, .15); t0, t1 = a['t'][0], max(a['t'][-1], a['t'][0] + .16)
        if s < t0 - .17: continue
        p = p.copy(); L = np.r_[0, np.cumsum(np.hypot(*np.diff(p[:, :2], axis=0).T))]; at_ = L[-1] * np.clip((s - t0) / (t1 - t0), 0, 1) ** .9; high = .42 * np.clip((t0 - s) / .17, 0, 1) ** 1.3; bend = 9 * R; ahead = (L - at_).clip(0); up = np.where(ahead < .62 * bend, ahead ** 2 / (2 * bend), .62 * ahead - .62 ** 2 * bend / 2)
        flat = np.clip(1 - up / (.6 * R), 0, 1) * (high == 0); p[:, 2] += up + high + R * .10 * (1 - flat); down.append(p[flat > .5]) if (flat > .5).sum() > 3 else None; sk.append(skin(p, .92, 26, press * flat))
    kit.reset(37); g = h
    if sk: g = foot(h, col, cover_top(h, down), R, .06) if down else h; solid(sk, icing2('fondant', CREAM))
    sheet(g, col, 'fondant', 2)
def cut_frame(style, s):
    h, col, _ = bare('fondant'); kit.reset(37); q = np.random.default_rng(41); g = h; A = [hands.cut("Charmaine's", 0, 3.02, 3.52), hands.cut('Cakes', 0, 2.33, 1.95, 1)]; n = sum(map(len, A)); gap = q.uniform(.45, 1.55, n); gap[len(A[0])] += .5; land = np.cumsum(gap) - gap[0]; land = .42 + (END - .42) * land / land[-1]; turn = q.uniform(-2.4, -.7, n) + np.pi * (q.random(n) < .25); lean = q.uniform(.34, .55, n); k0 = 0
    for pieces, cap in zip(A, (.47, .53)):
        T = land[k0:k0 + len(pieces)]; W_, V_ = turn[k0:], lean[k0:]; k0 += len(pieces)
        def one(i, gx, gy, z0, body):
            a = s - T[i]
            if a < -.34: return None
            high = .50 * np.clip(-a / .34, 0, 1) ** 1.25; tip = V_[i] * (1 - step(-.02, .23, a)); d = np.array([np.cos(W_[i]), np.sin(W_[i])]); mx, my = gx.mean(), gy.mean(); u = -(gx - mx) * d[0] - (gy - my) * d[1]; u = u - np.percentile(u, 6); fall = z0.mean() + high + tip * u; k = .012; rest = z0 + k * np.logaddexp(0, (fall - z0) / k) - k * np.log(2) * (np.abs(fall - z0) < 9) * np.exp(-np.abs(fall - z0) / k); give = np.exp(-((a - .24) / .075) ** 2) if a > 0 else 0
            c = np.cos(tip); wide = 1 + .022 * give; sx = u * (c - 1); return np.dstack([mx + (gx - mx) * wide - d[0] * sx, my + (gy - my) * wide - d[1] * sx, rest + np.where(body > 0, body * (1 - .24 * give), body)])
        far, who, SS, (x0, y0, d) = sheets(pieces, h, CREAM, cap, one); on = (s - T) > .15
        if on.any(): M = np.where(on[who], SS, -9.); far = map_coordinates(M, [(GY - y0) / d - .5, (GX - x0) / d - .5], order=1, cval=-9.); g = dent(g, far)
    sheet(g, col, 'fondant', 2)
FRAME = dict(chunky=pipe_frame, loose=pipe_frame, ropes=rope_frame, cutouts=cut_frame)
if __name__ == '__main__':
    style, *only = sys.argv[1:]; common.clip(f'letters-{style}', N, lambda i, u: FRAME[style](style, i / FPS), FPS, 390, 10, (0, 0, 1, .5), 75, [int(i) for i in only] or None)
