# play.py OUT TIMES... : the reference player for knife-cut arrivals (what job D's code should do), on the baked "Cakes" heading. Times are seconds into the heading.
import sys, json, numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter, shift as sh
R = __import__('os').path.dirname(__import__('os').path.abspath(__file__)); R += '/../../assets/words/'
idx = json.load(open(R + 'index.json')); arr = json.load(open(R + 'arrivals.json')); e = idx['cutouts']['Cakes']['cream']; a = np.asarray(Image.open(R + e['file']).convert('RGB'), float) / 255; w, h = e['px']; col, cov = a[:h], a[h:2 * h, :, :1]
s = np.asarray(Image.fromarray((a[2 * h:, :w // 2, 1] * 255).astype(np.uint8)).resize((w, h), 2), float)[..., None] / 255 * 1.25; s = s ** np.array([e['tint'][0], 1, e['tint'][1]]); ground = np.array([240, 160, 176]) / 255; capx = e['cap'] * e['u']
V = arr['cutouts']['variants']; HZ = arr['hz']; starts = [.0, .25, .55, .8, 1.1, 1.3]  # when each hand-over starts: uneven
def at(c, t, hz=HZ): i = (t * hz); i0 = int(np.clip(np.floor(i), 0, len(c) - 1)); i1 = min(i0 + 1, len(c) - 1); return c[i0] + (c[i1] - c[i0]) * (i - i0) if 0 <= i <= len(c) - 1 else (c[0] if i < 0 else c[-1])
def frame(now):
    S1 = np.ones_like(s); out = np.broadcast_to(ground, (h, w, 3)).copy(); pieces = e['pieces']; order = sorted(range(len(pieces)), key=lambda i: starts[i % 6] + .04 * i)
    for k, i in enumerate(order):
        t = now - (starts[k % 6] + .06 * k); v = V[i % len(V)]
        if t < 0 or t > v['dur']: 
            if t < 0: continue
        t = min(t, v['dur'] - 1e-3); _, x0, y0, x1, y1 = pieces[i]; m = 12; X0, Y0, X1, Y1 = max(x0 - m, 0), max(y0 - m, 0), min(x1 + m, w), min(y1 + m, h)
        box = np.s_[Y0:Y1, X0:X1]; C, K, S = col[box], cov[box] * (np.arange(X0, X1)[None, :, None] >= x0 - 3) * (np.arange(X1 - X0)[None, :, None] * 0 + 1), s[box]
        d = at(v['dx'], t) * capx, at(v['dy'], t) * capx; L = at(v['lift'], t); sd = v['shadow']; ox, oy, bl, al = at(sd['dx'], t) * capx, at(sd['dy'], t) * capx, at(sd['blur'], t) * capx, at(sd['alpha'], t)
        mask = K[..., 0]; sha = gaussian_filter(sh(mask, (oy, ox), order=1), max(bl, .3)) * al
        Sx = np.broadcast_to(S, C.shape); base = out[box].copy(); base = base * (1 - sha[..., None] * .55)
        Ms0 = sh(mask, (0, 0), order=1)[..., None] * 0
        Cs = np.stack([sh(C[..., j], (d[1], d[0]), order=1, mode='nearest') for j in range(3)], -1); Ms = sh(mask, (d[1], d[0]), order=1)[..., None]
        landed = float(at(v['sink'], t)); base = base * (1 - landed * (1 - np.broadcast_to(S, base.shape)) * (1 - Ms0))
        out[box] = base * (1 - Ms) + Cs * Ms * (1 - .0)
    return np.clip(out * 1.0, 0, 1)
ims = [frame(float(t)) for t in sys.argv[2:]]; Image.fromarray((np.hstack(ims) * 255).astype(np.uint8)).resize((sum(i.shape[1] for i in ims) * 2, ims[0].shape[0] * 2), Image.LANCZOS).save(sys.argv[1])
