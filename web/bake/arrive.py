"""arrive.py STYLE [FRAME...]: one letter being put on, as a close film, to judge the touch, the press and the shadow before anything is baked.
STYLE is cutouts (a knife-cut capital laid and pressed with a fingertip) or chunky (one piped capital, stroke after stroke).
Run it until it says DONE:   SCRIPT=arrive.py web/bake/words.sh cutouts        Pictures end up in $EXP_WORK/arrive-STYLE/NNN.png; strips with check/strip.py.
The numbers that drive the movement are in ARR below: web/bake/arrivals.py turns the very same numbers into the small file the site plays.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import words; from words import *; import common, pickle
FPS = int(os.environ.get('FPS', 20)); ZOOM = 3.0; BOX = (.50, .56)                  # the picture is a close crop: half-widths in units
CX, CY = 0.0, 2.65
ss = lambda a, b, x: step(a, b, x)
def window(h, col, cx, cy, m=.5):
    ix = np.where((X > cx - m) & (X < cx + m))[0]; iy = np.where((Y > cy - m - .1) & (Y < cy + m + .1))[0]; return np.s_[iy[0]:iy[-1] + 1, ix[0]:ix[-1] + 1]
def ground_mesh(h, col, S):
    return mesh(np.dstack([GX[S], GY[S], h[S]]), col[S], scene.icing('fondant'))
def view(path, cx, cy, samples):
    x0, x1 = cx - BOX[0], cx + BOX[0]; y0, y1 = cy - BOX[1], cy + BOX[1]; shoot(path, round(W * 100 * ZOOM), samples, ((x0 + W / 2) / W, (H / 2 - y1) / H, (x1 + W / 2) / W, (H / 2 - y0) / H))

# ------------------------------------------------------------ the numbers (units, seconds). One entry per way of doing it; the site picks one for each letter.
from arrivals import CUT, PIPE
def ease(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def pulse(a, t0, t1, t2, keep=.0):
    """0 before t0, up to 1 by t1, then back down to `keep` by t2 and staying there."""
    up = ease((a - t0) / (t1 - t0)); down = ease((a - t1 - .02) / (t2 - t1 - .02)); return up * (1 - (1 - keep) * down)

def cut_pose(v, a):
    """Where each part of the piece is at time a (a = 0 when the first edge touches). Returns shift (x, y), lift of the hinge, tilt (rise per unit), twist."""
    s = np.clip(-a / .42, 0, 1); fall = s ** 1.7                                    # quick coming in, slow at the touch
    hold = ease((a + .02) / v['lay'])                                                # after the touch the rest of the piece is let down
    tilt = np.tan(np.radians(v['tilt'])) * (1 - hold) * (1 + .06 * np.sin(a * 23))   # her hand is not quite still
    lift = v['rise'] * fall; shift = np.array(v['start']) * s ** 1.4; return shift, lift, tilt, v['twist'] * tilt * (1 - hold)

def cut_frame(v, a, samples):
    h, col, _ = bare('fondant'); S = window(h, col, CX, CY); kit.reset(37); q = np.random.default_rng(v['seed'])
    pieces = hands.cut('R', CX, CY, None, v['seed'], .47); cap = .47; phi = np.radians(v['phi']); d = np.array([np.cos(phi), np.sin(phi)])
    # fingertip places: on the thickest bits of the letter
    A = np.vstack([o for p in pieces for o in p]); lo, hi = A.min(0), A.max(0); m0, d0 = hands.cut_mask(pieces, lo[0] - .05, hi[0] + .05, lo[1] - .05, hi[1] + .05, .01); thick = np.argwhere(m0 > .6 * m0.max()); P = []
    for (t0, fx, fy, rad, dep, keep) in v['presses']:
        k = thick[np.argmin(np.hypot((thick[:, 1] - fx * m0.shape[1]), (thick[:, 0] - (1 - fy) * m0.shape[0])))]; P.append((t0, lo[0] - .05 + (k[1] + .5) * .01, lo[1] - .05 + (k[0] + .5) * .01, rad, dep, keep))
    shift, lift, tilt, twist = cut_pose(v, a); t_land = .0
    def one(i, gx, gy, z0, body):
        mx, my = gx.mean(), gy.mean(); u = (gx - mx) * d[0] + (gy - my) * d[1]; w = -(gx - mx) * d[1] + (gy - my) * d[0]; u = u - np.percentile(u, 4)
        z = lift + tilt * u + twist * w                                            # the piece is a plane, held at one edge
        c = 1 / np.sqrt(1 + tilt ** 2); sx = u * (c - 1); x = gx + shift[0] - d[0] * sx; y = gy + shift[1] - d[1] * sx
        k = .010; zz = z0 + k * np.logaddexp(0, (z - 0) / k) - k * np.log(2)       # rests on the page, never goes through it
        press = np.zeros_like(gx); spread = np.zeros_like(gx); sx_ = np.zeros_like(gx); sy_ = np.zeros_like(gx)
        for (t0, px, py, rad, dep, keep) in P:
            p = pulse(a, t0, t0 + .09, t0 + .24, keep); r = np.hypot(gx - px, gy - py) / rad; press += dep * p * (np.exp(-r ** 2.6) - .13 * np.exp(-((r - 1.45) / .45) ** 2)); e = p * dep * np.exp(-(r / 1.7) ** 2) * .07 * rad; sx_ += e * (gx - px) / (r * rad + 1e-6); sy_ += e * (gy - py) / (r * rad + 1e-6)   # a fingertip also pushes the soft piece outwards
        return np.dstack([x + sx_, y + sy_, zz + body * (1 - .40 * np.clip(press, -.2, .8)) - press * .062 * .50])
    far, who, SS, (x0, y0, dd) = sheets(pieces, h, CREAM, cap, one)
    g = h.copy(); on = ease((a - .0) / .22); g = dent(g, far, 1) * on + g * (1 - on)
    gx_, gy_ = GX, GY
    for (t0, px, py, rad, dep, keep) in P: p = pulse(a, t0, t0 + .09, t0 + .24, keep); r = np.hypot(gx_ - px, gy_ - py) / rad; g = g - .062 * .50 * dep * p * np.exp(-(r / 1.2) ** 2) + .062 * .26 * dep * p * np.exp(-((r - 1.9) / .8) ** 2) * (far < 0)
    ground_mesh(g, col, S); view(f'{WORK}/arrive-cutouts/{FRAMENO:03d}.png', CX, CY, samples)

# ------------------------------------------------------------ piping
def timed(strokes, v):
    """When the nozzle is where. Hand speed: slower in the curves and as it starts and stops, with a lift and a move between strokes."""
    out, clock = [], .0
    for s in strokes:
        xy = s['xy']; ds = np.hypot(*np.diff(xy, axis=0).T); L = np.r_[0, np.cumsum(ds)]; T = np.gradient(blur(xy, 2, axis=0, mode='nearest'), axis=0); ang = np.unwrap(np.arctan2(T[:, 1], T[:, 0])); turn = np.abs(np.gradient(blur(ang, 3, mode='nearest'))) / (np.r_[ds[0], ds] + 1e-9)
        slow = 1 / (1 + v['curve'] * np.clip(turn, 0, 14) / 5); ends = np.clip(np.minimum(L, L[-1] - L) / .09, 0, 1); sp = v['speed'] * slow * (.35 + .65 * ends) * np.random.default_rng(v['seed'] + len(out)).uniform(.9, 1.1)
        dt = np.r_[0, ds / (.5 * (sp[1:] + sp[:-1]))]; t = clock + np.cumsum(dt); out.append(dict(s, t=t)); clock = t[-1] + v['lift'] + .06 * np.random.default_rng(len(out)).random()
    return out
def blobs(h, S, P, s, R, hold):
    """The icing laid down by time s: blob at the start, bead that swells where the nozzle is slow, tail pulled off at the end."""
    live, sk = [], []
    for q, p in zip(S, P):
        t = q['t']; k = int(np.searchsorted(t, s))
        if s < t[0]: continue
        k = max(k, min(4, len(p))); p = p[:k].copy(); L = np.r_[0, np.cumsum(np.hypot(*np.diff(p[:, :2], axis=0).T))]; young = np.exp(-(s - t[:k]).clip(0) / .11); r0 = p[:, 3].copy(); p[:, 3] *= 1 + .13 * young; p[:, 2] += r0 * .30 * young; back = L[-1] - L; a = s - t[-1]
        first = np.exp(-(L / (.9 * R)) ** 2) * (L[-1] > 0); p[:, 3] *= 1 + .10 * first * (1 - np.exp(-(s - t[0]) / .12))     # she starts with a small press, a blob
        if a < 0: m = max(k - 14, 0); vv = (L[-1] - L[m]) / max(t[k - 1] - t[m], 1e-3); slow = np.clip(1.4 - vv / 4.5, 0, 1); p[:, 3] *= 1 + (.14 + .22 * slow) * np.exp(-(back / (1.1 * R)) ** 2); p[:, 2] += R * .35 * np.exp(-(back / (1.0 * R)) ** 2)
        elif a < .50:
            g = np.exp(-a / .15); p[:, 3] *= 1 + .16 * g * np.exp(-(back / R) ** 2); m = max(k - 8, 0); w = p[-1, :2] - p[m, :2]; w = w / (np.hypot(*w) + 1e-9); sk.append(films_spike(*(p[-1, :2]), p[-1, 2] + .35 * r0[-1], r0[-1] * .8, r0[-1] * (.45 + 2.3 * g * hold), w))
        live.append(p); sk += [skin(b) for b in bends(p)]
    return live, sk
def films_spike(x, y, z, r, up, lean):
    u = np.linspace(0, 1, 9); a = np.linspace(0, 2 * np.pi, 14, endpoint=False); R = r * (.80 * (1 - u) ** 1.7 + .10 * (1 - u) + .015); cx, cy = x + lean[0] * up * .55 * u ** 2, y + lean[1] * up * .55 * u ** 2; cz = z + up * u
    V = np.stack([cx[:, None] + R[:, None] * np.cos(a), cy[:, None] + R[:, None] * np.sin(a), np.repeat(cz[:, None], 14, 1)], -1).reshape(-1, 3); i = np.arange(9 * 14).reshape(9, 14); j = np.roll(i, -1, 1); return V, [tuple(f) for f in np.stack([i[:-1], j[:-1], j[1:], i[1:]], -1).reshape(-1, 4)] + [tuple(i[-1]), tuple(i[0][::-1])]
def chunky_laid(v, text='R'):
    f = f'{WORK}/arr-laid-chunky-{text}.pkl'
    if not os.path.exists(f):
        h, col, _ = bare('frosting'); cap = .47; S = timed(hands.write('chunky', text, CX, CY - cap / 12, size=cap / 1.2, seed=v['seed']), v); _, P = None, None; P, top = lay(h, S, .24, .30, 1.1); pickle.dump((S, P), open(f + '.part', 'wb')); os.replace(f + '.part', f)
    return pickle.load(open(f, 'rb'))
def chunky_frame(v, a, samples):
    h, col, _ = bare('frosting'); S_, P = chunky_laid(v); S = window(h, col, CX, CY); R = float(np.median(np.concatenate([q['r'] for q in S_]))); kit.reset(37)
    live, sk = blobs(h, S_, P, a, R, v['tail']); g = h
    if live: g = foot(h, col, films_cover(h, live), R, .10); solid(sk, icing2('piping', CREAM), melt=R * .12, soft=3)
    mesh(np.dstack([GX[S], GY[S], g[S]]), col[S], scene.icing('frosting')); view(f'{WORK}/arrive-chunky/{FRAMENO:03d}.png', CX, CY, samples)
def films_cover(h, P):
    top = np.full(h.shape, -9., np.float32)
    for p in P:
        for px, py, zz, rr in p[::2]:
            k = int(rr / D) + 1; cx, cy = (px - X[0]) / D, (py - Y[0]) / D; ix, iy = int(round(cx)), int(round(cy)); b = np.s_[iy - k:iy + k + 1, ix - k:ix + k + 1]; gg = np.arange(-k, k + 1); d = 1 - (((gg + ix - cx)[None] ** 2 + (gg + iy - cy)[:, None] ** 2) * (D / rr) ** 2); top[b] = np.maximum(top[b], np.where(d > 0, zz + .85 * rr * np.sqrt(np.clip(d, 0, 1)), -9))
    return top

if __name__ == '__main__':
    style, *only = sys.argv[1:]; os.makedirs(f'{WORK}/arrive-{style}', exist_ok=True); import time; t0 = time.time(); T = np.arange(-.40, 1.10001, 1 / FPS) if style == 'cutouts' else (lambda e: np.arange(-.05, e + .62, 1 / FPS))(chunky_laid(PIPE[0])[0][-1]['t'][-1]); budget = float(os.environ.get('BUDGET', 80)); fr = [int(i) for i in only] or sorted(range(len(T)), key=lambda i: (i % 3 != 0, i)); n = 0
    for i in fr:
        f = f'{WORK}/arrive-{style}/{i:03d}.png'
        if os.path.exists(f): continue
        if time.time() - t0 > budget: break
        FRAMENO = i; globals()['FRAMENO'] = i; (cut_frame(CUT[0], T[i], int(os.environ.get('SPP', 12))) if style == 'cutouts' else chunky_frame(PIPE[0], T[i], int(os.environ.get('SPP', 12)))); n += 1
    left = [i for i in range(len(T)) if not os.path.exists(f'{WORK}/arrive-{style}/{i:03d}.png')]; print('DONE' if not left else f'{len(left)} left, run again', flush=True)
