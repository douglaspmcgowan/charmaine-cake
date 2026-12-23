"""Four cakes, six frames each. usage: catalog.py NAME SIZE SAMPLES frames(comma) [cell]"""
import sys
from designs import *
name, S_, N, fr = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), [int(x) for x in sys.argv[4].split(",")]
cell = float(sys.argv[5]) if len(sys.argv) > 5 else .0026
a0, a1 = rad(-102), rad(-42)
reset(); T, deco, bg = cat(name, a0, a1)
room(bg="#8a7a74", floor=None, key=.95); T, deco, bg = cat(name, a0, a1); T.setdefault("z", 0)
# a seamless paper sweep in the cake's own colour
s = np.linspace(.5, 1, 60); arc = np.clip((s - .5) / .25, 0, 1) * np.pi / 2
r = np.where(s < .5, s * 2 * 5.5, 5.5 + 2 * np.sin(arc)); z = np.where(s < .75, 2 - 2 * np.cos(arc), 2 + (s - .75) * 4 * 7)
az = np.linspace(rad(-60), rad(240), 90); R, A = np.meshgrid(r, az, indexing="ij"); Zc = np.broadcast_to(z[:, None], R.shape)
i = np.arange(R.size).reshape(R.shape); f = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
pm = mat(bg, rough=.30, sss=0)
mesh("sweep", np.stack([R * np.cos(A), R * np.sin(A), Zc], -1).reshape(-1, 3), f, pm)
az = np.linspace(0, TAU, 90); rr = np.linspace(0, 14, 40); R, A = np.meshgrid(rr, az, indexing="ij")
i = np.arange(R.size).reshape(R.shape); f = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
mesh("front", np.stack([R * np.cos(A), R * np.sin(A), 0 * R], -1).reshape(-1, 3), f, pm)
ro = build([T], a0, a1, cell=cell, seed=sum(map(ord, name))); deco(ro)
ease = lambda t: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, t)))
for i in fr:
    if os.path.exists(f"{OUT}/{name}_{i}.png"): continue
    show(ro["whole"], i == 0); show(ro["rest"], i > 0); show(ro["slice"], i > 0)
    t = i / 5; e = ease(t / .7); q = ease((t - .22) / .78); d = rad(-72)
    x, y = 1.45 * e * math.cos(d), 1.45 * e * math.sin(d)
    ro["slice"].location = (x + (.98 - x) * q, y + (-1.40 - y) * q, 0); ro["slice"].rotation_euler = (0, 0, rad(88) * q)
    camera(-78, 21, 7.3, (.30 + .16 * ease(t), -.2 - .2 * ease(t), .80 ), 70)
    snap(f"{name}_{i}", S_, S_, N)
release()
