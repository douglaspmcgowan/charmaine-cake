"""cuts.py: where one letter of a rolled word ends and the next begins, so each can be picked up and laid by itself. No rendering: it only follows the strokes the words were made from.
  web/bake/words.sh runs it after every change; it writes "cuts" into web/assets/words/index.json. Alone: SCRIPT=cuts.py web/bake/words.sh
Each cut runs from the top edge of the picture to the bottom, bent where it has to go round a letter: eight places down it, evenly spaced, as shares of the width."""
import hashlib, json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.argv = sys.argv[:1]
import words
N = 8
AT = os.path.join(HERE, '..', 'assets', 'words', 'index.json')
def cut(style, text, key, e):
    kind = 'word' if e.get('word') else 'home'; seed = int(hashlib.md5(text.encode()).hexdigest()[:4], 16); parts, _ = words.lines(style, text, kind, e['cap'] if kind == 'word' else None, seed); n = max(p['letter'] for p in parts) + 1
    left = min((p['xy'][:, 0] - p['r']).min() for p in parts) - e['ink'][0]; top = max(p['xy'][:, 1].max() for p in parts); W, H = e['size']
    base = words.base_of(parts, False, text) if kind == 'home' else words.BENCH - e['cap'] / 2; high = base + e['baseline'][0]                                        # the top edge of the picture, on the page
    k = 100; y, x = (np.mgrid[0:int(H * k), 0:int(W * k)] + .5) / k; who, near = np.zeros(x.shape, int), np.full(x.shape, 9.)
    for p in parts:
        for (a, b), r in zip(p['xy'][::2], p['r'][::2]): d = np.hypot(x - (a - left), y - (high - b)) - r; m = d < near; near[m] = d[m]; who[m] = p['letter']
    near += 0; ink = np.where(near < 0, 1., np.where(near < .014, .25, 0)); h, w = who.shape; out, lost = [], 0; ys = np.linspace(0, h - 1, N); grid = np.arange(0, w, 1.)      # a cut keeps a little away from the icing where it can
    for j in range(n - 1):
        A, B = ink * (who <= j), ink * (who > j); C = np.cumsum(B, 1) - B / 2 + A.sum(1, keepdims=True) - np.cumsum(A, 1) + A / 2; flat = C.sum(0); c0 = int(np.argmin(flat)); R = int(.45 * e['cap'] * k); xs = np.arange(max(0, c0 - R), min(w, c0 + R)); m = len(xs)      # C: what is on the wrong side, for a cut at each place of each row
        go = (xs[:, None] - xs[None]) ** 2 * .018; best = np.zeros(m); back = []
        for i in range(N - 1):
            r = np.arange(int(np.ceil(ys[i])), int(np.floor(ys[i + 1])) + (i == N - 2)); f = (r - ys[i]) / (ys[i + 1] - ys[i]); step = go.copy()
            for q, g in zip(r, f): step += C[q][np.rint(xs[:, None] * (1 - g) + xs[None] * g).astype(int)]
            tot = best[:, None] + step; back.append(tot.argmin(0)); best = tot.min(0)
        p = [int(best.argmin())]
        for bk in back[::-1]: p.append(int(bk[p[-1]]))
        at = xs[p[::-1]] + .5; out.append([round(float(v) / w, 3) for v in at]); full = near < 0; edge = np.interp(np.arange(h), ys, at)[:, None]; X = np.arange(w)[None] + .5; wrong = (full & (who <= j) & (X > edge)).sum() + (full & (who > j) & (X < edge)).sum(); lost = max(lost, wrong / min((full & (who == j)).sum(), (full & (who == j + 1)).sum()))
    return out, float(lost)
if __name__ == '__main__':
    d = json.load(open(AT)); bad = []
    for text, all_ in d['ropes'].items():
        for key, e in all_.items():
            if 'word' not in e and 'path' not in e: continue
            e['cuts'], lost = cut('ropes', text, key, e); bad.append((round(lost, 3), text, key))
    open(AT, 'w').write(json.dumps(d, separators=(',', ':'), ensure_ascii=False)); print(len(bad), 'words; the most taken from a letter by its cut:', sorted(bad)[-14:])
