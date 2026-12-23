"""tools.py: the rolling pin that lays out a page of fondant, seen from above. python tools.py [--samples 24] [--out folder]   writes pin.webp, six views of a quarter turn, one under another"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from kit import studio
a = sys.argv[1:]; n = int(a[a.index('--samples') + 1]) if '--samples' in a else 24; out = a[a.index('--out') + 1] if '--out' in a else '.'; N = 6; shots = []
for k in range(N):
    reset(5); t = k / N * PI / 2; g = np.asarray(woodgrain('#d9a566', '#a86a33').convert('RGB'))[::4, ::4]; q = np.vstack([g, g[::-1]])      # the grain repeats every quarter turn, so six views are enough
    w = mat('wood', img=Image.fromarray(np.vstack([q] * 4)))
    def barrel(U, W): r = .8 * (1 - .10 * np.clip(np.abs(U - .5) * 2 - .985, 0, 1) / .015 * .5); th = W * TAU; return (U - .5) * 10, r * np.sin(th + t), .8 + r * np.cos(th + t)
    grid(lambda U, W: barrel(U, W), 200, 96, w)
    for s in (-1, 1):
        d = mat('wood', '#c98f52'); e = cutout([circle(.775, 60)], .03, mat('wood', '#c08a4e'), .01); put(e, (s * 5.0, 0, .8), (0, PI / 2, 0)); tube([(s * 5, 0, .8), (s * 5.25, 0, .8)], .16, d, res=10); tube([(s * (5.2 + 1.3 * q_), 0, .8) for q_ in np.linspace(0, 1, 20)], .33, d, radii=[.55 + .45 * math.sin(min(1, q_ * 1.25 + .12) * PI * .62) if q_ < .93 else .8 * (1 - (q_ - .93) / .07) ** .5 + .02 for q_ in np.linspace(0, 1, 20)], res=10)
    shoot = studio(el=89, az=0, size=1500, samples=n, fit=((0, 0, .8), 26.0)); shoot(f'{out}/pin{k}'); shots.append(Image.open(f'{out}/pin{k}.webp'))
A = np.asarray(shots[0])[..., 3]; ys, xs = np.where(A > 235); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); print('box', x0, x1, y0, y1)
W = x1 - x0 + 1; H = round(W * .2); cy = (y0 + y1) // 2; sheet = Image.new('RGBA', (W, H * N))
for k, s in enumerate(shots): p = np.asarray(s.crop((x0, cy - H // 2, x1 + 1, cy - H // 2 + H))).copy(); p[..., 3] = np.where(p[..., 3] > 170, p[..., 3], 0); sheet.paste(Image.fromarray(p), (0, k * H))
sheet.save(f'{out}/pin.webp', quality=82); print('radius over width', (y1 - y0) / 2 / W, sheet.size)
