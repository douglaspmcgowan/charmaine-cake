"""make.py: draw a film of a cake being made. One command per cake.

  python make.py 025 timelapse                 -> web/assets/make/025-timelapse.mp4
  python make.py 036 timelapse|covered|moulded [--home]
  python make.py 003 auto                      -> the way web/makes.js chooses (covered, moulded, piped, timelapse or pieces)
  python make.py 003 covered|moulded|piped|timelapse
Options: --only 0,4,8 (just those pictures, to look at)  --budget SECONDS (stop and exit 3 when it runs out; the same command carries on)  --samples 8  --size 480  --plan (print what kind each thing is)
make.sh does the repeating.
"""
import sys, argparse
from make_film import *
def chosen(id):
    """The way web/makes.js gives this cake (that file is the one list; this only reads it)."""
    import re; m = re.search(r"'%s': \{ way: '(\w+)'" % id, open(os.path.join(ROOT, 'web', 'makes.js')).read()); assert m, f'{id} has no way in web/makes.js (043 and 050 are left out on purpose)'; return m.group(1)
if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('id'); p.add_argument('way'); p.add_argument('--home', action='store_true'); p.add_argument('--only'); p.add_argument('--budget', type=float, default=95); p.add_argument('--samples', type=int, default=8); p.add_argument('--size', type=int, default=480); p.add_argument('--plan', action='store_true'); a = p.parse_args(); only = [int(q) for q in a.only.split(',')] if a.only else None
    if a.way == 'auto': a.way = chosen(a.id)
    if a.id == '036': import make_crown; make_crown.film(a.way, a.home, a.budget, only, a.samples, a.size); sys.exit()
    import make_recipe; kit.reset(int(a.id) + 1); render.ALL[a.id][0](); f = Site(a.id, a.size); c = make_recipe.Cake(a.id, f, way=a.way)
    if a.plan:
        import collections; print(collections.Counter(x.kind for x in c.A)); print('main', [(x.name, x.kind, round(x.size, 2), x.t, x.each, bool(x.pattern)) for x in c.main]); print('start', round(c.start, 1))
        for k, q in c.runs: print(k[1:] if len(k) > 1 else ('unit', q[0][0].kind), 'x', len(q), 'at', min(x.t for u in q for x in u), 'to', max(x.t for u in q for x in u), 'each', q[0][0].each)
        sys.exit()
    make(f'{a.id}-{a.way}', c.N, f, c.pose, 8, a.budget, only, a.samples, last=f'{ROOT}/site/assets/cakes/{a.id}.webp', meta=dict(id=a.id, way=a.way, box=f'the box of site/assets/cakes/{a.id}.webp'))
