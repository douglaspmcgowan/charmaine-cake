"""arrivals.py: the small file web/assets/words/arrivals.json, how one letter is put on. Plain python (no Blender): python3 web/bake/arrivals.py
The same numbers (CUT, PIPE) draw the close films in arrive.py, so the file and the film agree. Format: web/assets/words/README.md, "Arrivals".
Lengths are in cap heights (a capital's height), so any size of letter can use them. y is down the screen. Curves are sampled every 1/30 s from the hand's first appearance.
"""
import json, os, numpy as np
HZ = 30; CAP = .47                                                     # the film's capital is .47 units high
# knife-cut. phi: where the held edge lies as seen from the edge that touches (degrees, page y up); tilt: held angle; start: where the hand brought it from (units); rise: height at the start
CUT = [
    dict(phi=100, tilt=17, start=(.07, -.34), rise=.30, lay=.26, presses=[(.30, .5, .30, .075, 1.0, .36), (.62, .55, .80, .068, .9, .30)], twist=.25, seed=1),
    dict(phi=35, tilt=13, start=(-.10, -.30), rise=.26, lay=.22, presses=[(.27, .45, .55, .072, 1.0, .34)], twist=-.20, seed=2),
    dict(phi=160, tilt=20, start=(.12, -.38), rise=.34, lay=.30, presses=[(.32, .6, .25, .070, .9, .30), (.58, .4, .70, .070, .9, .34), ], twist=.30, seed=3),
    dict(phi=70, tilt=15, start=(0.0, -.28), rise=.24, lay=.24, presses=[(.29, .5, .6, .08, 1.0, .38), (.55, .6, .2, .065, .8, .28)], twist=.15, seed=4),
    dict(phi=125, tilt=11, start=(-.06, -.32), rise=.28, lay=.20, presses=[(.26, .5, .4, .075, 1.0, .32)], twist=-.28, seed=5),
]
# piping. speed: how fast the nozzle goes (cap heights per second); curve: how much it slows in curves; lift: pause between strokes (s); swell: bead gain; tail: length of the pulled-off tail
PIPE = [dict(speed=1.15, curve=.55, lift=.16, swell=.16, tail=1.0, seed=1), dict(speed=1.35, curve=.7, lift=.12, swell=.20, tail=.8, seed=2), dict(speed=.95, curve=.45, lift=.20, swell=.14, tail=1.2, seed=3),
        dict(speed=1.25, curve=.6, lift=.14, swell=.18, tail=.9, seed=4), dict(speed=1.05, curve=.5, lift=.18, swell=.15, tail=1.1, seed=5)]
ease = lambda x: (lambda t: t * t * (3 - 2 * t))(np.clip(x, 0, 1))
def pulse(a, t0, t1, t2, keep=0.): return ease((a - t0) / (t1 - t0)) * (1 - (1 - keep) * ease((a - t1 - .02) / (t2 - t1 - .02)))
r3 = lambda a: [round(float(x), 3) for x in a]
def cut(v):
    lead = .42; T = np.arange(-lead, 1.0 + 1e-9, 1 / HZ); s = np.clip(-T / lead, 0, 1); hold = ease((T + .02) / v['lay']); tilt = np.tan(np.radians(v['tilt'])) * (1 - hold) * (1 + .06 * np.sin(T * 23)); lift = v['rise'] * s ** 1.7; sh = np.array(v['start'])[:, None] * s ** 1.4
    c = 1 / np.sqrt(1 + tilt ** 2); ox, oy = .91 * lift, 1.21 * lift; blur = .02 + .27 * lift + .03 * (lift > 0); alpha = np.where(lift > .0005, .55 - .25 * np.clip(lift / .5, 0, 1), .35) * (.7 + .3 * np.clip(lift / .03, 0, 1))
    return dict(dur=round(float(1.0 + lead), 3), touch=round(float(lead), 3), edge=v['phi'], twist=v['twist'],
        dx=r3(sh[0] / CAP), dy=r3(-sh[1] / CAP), lift=r3(lift / CAP), tilt=r3(tilt), squeeze=r3(c),
        shadow=dict(dx=r3(ox / CAP), dy=r3(oy / CAP), blur=r3(blur / CAP), alpha=r3(alpha)), sink=r3(ease((T - 0) / .22)),
        presses=[dict(at=[fx, fy], r=round(rad / CAP, 3), k=r3(dep * pulse(T + lead - lead, t0, t0 + .09, t0 + .24, keep))) for (t0, fx, fy, rad, dep, keep) in v['presses']])
def pipe(v):
    q = np.random.default_rng(v['seed']); u = np.linspace(0, 1, 25); slow = np.clip(q.standard_normal(25), -1, 1) * .35 + 1; slow = np.convolve(np.pad(slow, 2, mode='edge'), np.ones(5) / 5, 'valid'); sp = slow * (.35 + .65 * np.clip(np.minimum(u, 1 - u) / .12, 0, 1)); w = np.r_[0, np.cumsum(1 / np.maximum(sp[1:], .2))]; w = w / w[-1]
    d = np.linspace(0, 3, 13); a = np.arange(0, .5001, 1 / HZ)
    return dict(speed=v['speed'], lift=v['lift'], warp=r3(w), first=dict(r=1.10, len=.9, over=.12), head=dict(d=r3(d), r=r3(1 + (v['swell'] + .22 * .5) * np.exp(-(d / 1.1) ** 2)), z=r3(.35 * np.exp(-d ** 2))),
        tail=dict(t=r3(a), len=r3((.45 + 2.3 * v['tail'] * np.exp(-a / .15)) * .8), lean=r3(.55 * (1 + 1.4 * (1 - np.exp(-a / .15))))))
out = dict(version=1, hz=HZ, cutouts=dict(variants=[cut(v) for v in CUT]), chunky=dict(variants=[pipe(v) for v in PIPE]))
if __name__ == '__main__':
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'words', 'arrivals.json'); json.dump(out, open(f, 'w'), separators=(',', ':')); print(f, os.path.getsize(f), 'bytes')
