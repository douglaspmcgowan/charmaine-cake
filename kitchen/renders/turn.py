"""turn.py: one cake from every side, for the front page. python turn.py [--id 025] [--n 60] [--size 640] [--samples 8] [--out folder] [--from 0] [--step 1]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit, render
a = sys.argv[1:]; o = {'id': '025', 'n': 60, 'size': 640, 'samples': 8, 'out': '.', 'from': 0, 'step': 1}
while a: k = a.pop(0)[2:]; o[k] = type(o[k])(a.pop(0))
f, v = render.ALL[o['id']]; v = {**v, 'pad': 1.2}; kit.reset(int(o['id']) + 1); f(); kit.studio(size=64, samples=1, **v); (x, y, z), d = kit.studio.fit
for i in range(o['from'], o['n'], o['step']):
    p = f"{o['out']}/{i:02d}"
    if os.path.exists(p + '.webp'): continue
    kit.reset(int(o['id']) + 1); f(); kit.studio(**{**v, 'az': v.get('az', 0) + 360 * i / o['n']}, size=o['size'], samples=o['samples'], fit=((0, 0, z), d * 1.03))(p); print('OK', i, flush=True)
