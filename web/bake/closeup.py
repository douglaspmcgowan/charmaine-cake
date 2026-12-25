"""closeup.py [--least N] [ID...]: take the near-still pictures out of finished films, so the making never seems to stop while work goes on round the back.

Needs EXP_WORK (the drawn pictures). A picture goes when less than about one percent of the cake has changed since the last one kept. The first and the last three always stay. --least (95) is how much must change; a cake with few parts, such as 054, wants more (400)."""
import sys, glob, json
from make_film import *
def kept(d, least=95):
    F = sorted(glob.glob(d + '/???.png')); A = []
    for f in F: i = Image.open(f).convert('RGBA'); b = Image.new('RGBA', i.size, (238, 159, 174, 255)); b.alpha_composite(i); A.append(np.asarray(b.convert('RGB').resize((80, 80), Image.BOX)).astype(float))
    K = [0]
    for i in range(1, len(F)):
        if i >= len(F) - 3 or (abs(A[i] - A[K[-1]]).max(2) > 12).sum() >= least: K.append(i)
    return F, K
if __name__ == '__main__':
    least = int(sys.argv.pop(sys.argv.index('--least') + 1)) if '--least' in sys.argv else 95; sys.argv = [a for a in sys.argv if a != '--least']
    for d in sorted(glob.glob(WORK + '/???-*/')):
        name = os.path.basename(d[:-1]); f = f'{OUT}/{name}.mp4'
        if name[:3] == '036' or not os.path.exists(f) or (sys.argv[1:] and name[:3] not in sys.argv[1:]): continue
        F, K = kept(d[:-1], least)
        if len(F) - len(K) < 2: continue
        q = next(x for x in json.load(open(f'{OUT}/index.json')) if x['file'] == name + '.mp4'); print(name, len(F), '->', len(K)); pack(name, len(K), lambda i: F[K[i]], q['fps'], {k: q[k] for k in ('id', 'way', 'box')})
