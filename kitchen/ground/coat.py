"""coat.py: the frosting of the home page, stroke by stroke in the order scene.frosting lays it, so a film can end on exactly that icing.

strokes() -> list of dicts: S (window), a (how much this stroke covers), v (0..1 along it), path, w, tone, h and col as they are in the window once it is laid.
finish(n) keeps the n that show most in the end. The rest are given to the one kept nearest to them, so that nothing is left over."""
import sys, os; sys.path[:0] = [os.environ["CAKE_ROOT"] + "/kitchen/scene"]
import inspect, os, pickle, numpy as np, scene
from scipy.ndimage import distance_transform_edt as edt
WORK = os.environ['EXP_WORK']
def strokes():
    f = f'{WORK}/coat.pkl'
    if os.path.exists(f): return pickle.load(open(f, 'rb'))
    src = inspect.getsource(scene.frosting); old = '(a * k)[..., None]\n'; assert src.count(old) == 1
    src = src.replace(old, '(a * k)[..., None]; REC.append(dict(S=S, a=a.astype("f4"), v=v.astype("f4"), path=C[::26].copy(), w=w, tone=c, h=h[S].astype("f4"), col=col[S].astype("f4")))\n'); REC = []; g = dict(vars(scene), REC=REC); exec(src, g); h, col, _ = g['frosting'](); want = scene.frosting(); assert np.abs(h - want[0]).max() < 1e-6 and np.abs(col - want[1]).max() < 1e-6
    out = (REC, h.astype('f4'), col.astype('f4')); pickle.dump(out, open(f + '.part', 'wb')); os.replace(f + '.part', f); return out
def finish(n):
    rec, h, col = strokes(); own = np.full(h.shape, -1); inside = (np.abs(scene.GX) < 1.95) & (np.abs(scene.GY) < 4.22)
    for i, r in enumerate(rec): q = own[r['S']]; q[r['a'] > .5] = i
    see = np.bincount((own[inside] + 1), minlength=len(rec) + 1)[1:] / inside.sum(); last = len(rec) - 1; keep = sorted(np.argsort(-see)[:n]); keep = keep if last in keep else keep + [last]
    lone = ~np.isin(own, keep); v = np.zeros(h.shape, 'f4')
    for i, r in enumerate(rec): q = v[r['S']]; m = r['a'] > .5; q[m] = r['v'][m]
    own_ = np.where(np.isin(own, keep[:-1]), own, -1); near = edt(own_ < 0, return_indices=True)[1]; to, tv = own_[tuple(near)], v[tuple(near)]; return [(i, rec[i]) for i in keep], np.where(lone, to, -1), tv, h, col, see
if __name__ == '__main__': k, lone, _, _, _, see = finish(16); print([(i, round(float(see[i]), 3)) for i, _ in k], 'left over', float((lone >= 0).mean()), sorted(np.round(see, 3))[::-1])
