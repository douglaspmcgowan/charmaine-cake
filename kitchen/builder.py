"""parts for the live cake and the live slice: neutral maps (grey 128 = the tint untouched, for CSS hard-light).
usage: builder.py outdir name [name...]    names: strokes-1..4 smooth-1..4 petals-1..4 stand flowers-{persimmon,butter,cornflower} slice"""
import sys, os, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'sets', 'knife', 'src'))
from cakes import *
OUT = sys.argv[1]; ELEV = 15; SIZES = [(330, 236), (254, 220), (184, 204), (122, 180)]; NEUTRAL = '#f1efea'
def grey(im, ref):                                                         # luminance against the lit neutral, as a hard-light map
    l = im[..., :3]@np.array([.3, .59, .11]); return np.clip(np.where(l < ref, l/ref*.5, .5+(l-ref)/(1-ref)*.5), 0, 1)
def write(rgb, a, name, q=82):
    im = np.dstack([rgb if rgb.ndim == 3 else np.repeat(rgb[..., None], 3, 2), a]); Image.fromarray(np.clip(im*255+.5, 0, 255).astype(np.uint8), 'RGBA').save(f'{OUT}/{name}.webp', quality=q, alpha_quality=86, method=6)
def tier(kind, n):
    r, h = SIZES[n-1]; W, H = 2*r+72, int(h+2*r*np.sin(rad(ELEV)))+66; w = World(ELEV, W/2, H-30-r*np.sin(rad(ELEV))); f = Frame(); s = n*17; r0 = r; r -= 24*(kind == 'petals')
    c2 = '#e4e2dd'
    def strokes(cv, h):
        q = np.random.default_rng(s); cv.plaster(NEUTRAL, c2, int(cv.w*cv.h/9000), 104, 6, s, angle=(-14, 14))
        for i in range(int(cv.w/170)): x = q.uniform(0, cv.w); y = cv.h-h*q.uniform(.12, .9); l = q.uniform(200, 380); cv.stroke(curve((x-l/2, y+q.uniform(-14, 14)), (x, y-9), (x+l/2, y+q.uniform(-14, 14))), q.uniform(80, 120), NEUTRAL, c2, load=9, seed=int(q.integers(1e9)), streak=.3)
        q0 = np.linspace(0, cv.w, 60); cv.stroke(np.stack([q0, cv.h-h+6+5*np.sin(q0*.03)], -1), 42, NEUTRAL, c2, load=9, seed=s+3, rag=0, fade=0)
    def smoothc(cv, h): cv.H = noise2(cv.H.shape, 90, s, 3)*1.1; cv.stroke(np.array([[0., cv.h-10], [cv.w*.5, cv.h-10], [cv.w, cv.h-10]]), 34, NEUTRAL, None, load=18, seed=s, stria=.12, rag=0, fade=0, chatter=0, taper=0)
    pr = tier_profile(r, h, 16 if kind == 'strokes' else 11); cv = Canvas(int(2*np.pi*r), prof_len(pr), NEUTRAL); (strokes if kind == 'strokes' else smoothc)(cv, h)
    p3, c3 = revolve(cv, pr, -181, 181, step=1 if r < 260 else 2); w.add(p3, c3, CREAM if kind == 'strokes' else FONDANT)
    if kind == 'smooth':                                                   # a string of pearls round the foot
        k = int(np.pi*r/18)
        for i in range(k+1): th = -92+184*i/k; blob(w, polar(th, r+4, 8), polar(th, 1, .3), 9.2, NEUTRAL, seed=i, nseg=10)
    if kind == 'petals': scales(w, f, r, h-4, 88, 76, lambda q_, g: (NEUTRAL, c2), s, lift=.24)
    im = w.sc.render(W, H, ss=2); write(grey(im, .80), im[..., 3], f'{kind}-{n}'); return dict(w=W, h=H, r=r0, tall=h, foot=30+r0*np.sin(rad(ELEV)))
def back_plug(w):                                                          # the turned stand has a seam at the back: lay a disc under its top
    r_, t_ = np.meshgrid(np.linspace(1, 398, 60), np.linspace(-np.pi, np.pi, 240), indexing='ij'); w.add(np.stack([r_*np.sin(t_), 0*r_-1.5, r_*np.cos(t_)], -1), lin(NEUTRAL), FONDANT)
def stand():
    W, H = 900, 440; w = World(ELEV, W/2, 125); pedestal(w, 405, 0, col=NEUTRAL, col2=NEUTRAL, h=34, drop=230); back_plug(w); im = w.sc.render(W, H, ss=2); write(np.clip(grey(im, .80), 0, 1)**.55*.5**.45, im[..., 3], 'stand')
def flowers(pal):
    W, H = 420, 330; w = World(ELEV, W/2, 180); f = Frame(); a, b = dict(persimmon=('per', 'but'), butter=('but', 'cha'), cornflower=('cor', 'cha'))[pal]
    q = np.random.default_rng(4)
    for x, y, z, R, kind, p in [(-8, 4, 40, 88, 'peony', a), (-104, -20, 16, 60, 'ranunculus', b), (92, -26, 20, 62, 'ranunculus', a), (62, 58, -6, 46, 'anemone', 'cha'), (-66, 62, -8, 48, 'cornflower' if pal != 'cornflower' else 'peony', b if pal == 'cornflower' else 'cor'), (156, -58, 0, 32, 'bud', b), (-160, -52, 0, 30, 'bud', a), (10, -84, 14, 40, 'cornflower', 'cor' if pal != 'butter' else 'but')]:
        o = np.array([x, y, z], float); ax = unit([x*.004, y*.005+.12, 1]); flower(w, o, ax, R, kind, int(q.integers(1e9)), PAL[p])
        for i in range(2): t = q.uniform(0, 6.28); d = np.array([np.cos(t), np.sin(t), -.1]); leaf(w, o+d*R*.5-[0, 0, 16], d, ax, R*q.uniform(.9, 1.25), int(q.integers(1e9)))
    im = w.sc.render(W, H, ss=2); write(im[..., :3], im[..., 3], f'flowers-{pal}', 86)
def slice_():
    """a wedge seen from the cut side. three tint maps: sponge, filling, icing"""
    W, H = 860, 620; L, T = 560, 330; a = rad(20); d1 = np.array([np.cos(a*.6), 0, np.sin(-a*.6)]); tip = np.array([-285., 0, 60]); half = rad(30)
    d2 = np.array([np.cos(a*.6-half), 0, -np.sin(a*.6)-np.sin(half)]); d2 = np.array([np.cos(a*.6+half), 0, -np.sin(a*.6+half)]); nn = np.array([np.sin(a*.6), 0, np.cos(a*.6)])
    bands = [(0, 78, 's'), (78, 26, 'f'), (104, 76, 's'), (180, 26, 'f'), (206, 76, 's'), (282, 48, 'i')]; ids = dict(s=(1, 0, 0), f=(0, 1, 0), i=(0, 0, 1)); res = []
    for idp in (False, True):
        w = World(20, W/2, H-118); col = lambda k: np.array(ids[k], np.float32) if idp else lin(dict(s='#ecebe6', f='#e9e8e4', i=NEUTRAL)[k])
        cv = Canvas(L+22, T, NEUTRAL); q = np.random.default_rng(7); yy = np.arange(T)[::-1][:, None]*np.ones((1, L+22)); xx = np.arange(L+22)[None]*np.ones((T, 1))
        wob = noise2((T, L+22), 120, 3, 3)*3.2; kind = np.zeros((T, L+22), int); pores = np.zeros((T, L+22), np.float32)
        for c, seed, amp in ((7, 11, 2.6), (13, 12, 3.6), (26, 13, 4.2), (4, 14, 1.4)): n = noise2((T, L+22), c, seed, 1); pores -= amp*np.clip(n-.55, 0, 2)
        crumb = pores+1.3*noise2((T, L+22), 5, 15, 2)+2.2*noise2((T, L+22), 48, 16, 2); cream = noise2((T, L+22), 90, 17, 2)*1.4+nd.gaussian_filter(np.random.default_rng(3).standard_normal((T, L+22)), (4, 60))*14
        for y0, hh, k in bands:
            m = (yy+wob >= y0) & (yy+wob < y0+hh+(9 if k == 'i' else 0)); t = np.clip((yy+wob-y0)/hh, 0, 1)
            cv.H[m] = (crumb if k == 's' else cream+(9 if k == 'f' else 6)*np.sqrt(np.clip(1-(2*t-1)**2, 0, 1)))[m]; cv.C[m] = col(k)
        back_ = xx > L-10+wob; cv.H[back_] = (noise2((T, L+22), 60, 21, 3)*1.6+7)[back_]; cv.C[back_] = col('i'); cv.H = nd.gaussian_filter(cv.H, .5)
        X = xx[..., None]*d1; P = tip+X+np.array([0, 1, 0])*yy[..., None]+nn*cv.H[..., None]; w.add(P, cv.C, CRUMB if not idp else CRUMB)
        # icing on top: strokes laid from the tip to the back, inside the wedge
        M = 420; tc = Canvas(L+22, M, NEUTRAL); 
        for i in range(30): y = q.uniform(-.05, 1.05)*M; x = q.uniform(-.1, .75)*L; tc.stroke(curve((x, y), (x+110, y+q.uniform(-34, 34)), (x+q.uniform(190, 330), y+q.uniform(-20, 20))), q.uniform(70, 120), NEUTRAL, '#e2e0db', load=12, seed=int(q.integers(1e9)), streak=.3, rag=.1)
        ty, tx = np.mgrid[:M, :L+22]/np.array([M-1, 1.]).reshape(2, 1, 1); D = d1*(1-ty[..., None])+d2*ty[..., None]; D /= np.linalg.norm(D, axis=-1, keepdims=True)
        rim = np.minimum(1, np.minimum((L+22-tx)/16, np.minimum(ty*tx*.52, (1-ty)*tx*.52)/9)); P = tip+D*tx[..., None]+np.array([0, 1, 0])*(T-7+(tc.H+6)*np.sqrt(np.clip(1-(1-rim)**2, 0, 1)))[..., None]; w.add(P, tc.C if not idp else np.broadcast_to(col('i'), tc.C.shape))
        # the iced back
        bw = 330; bc = Canvas(bw, T, NEUTRAL); bc.plaster(NEUTRAL, '#e2e0db', 26, 90, 7, 5, angle=(-12, 12)); by, bx = np.mgrid[:T, :bw].astype(float); u = (bx/(bw-1))[..., None]; D = d1*(1-u)+d2*u; D /= np.linalg.norm(D, axis=-1, keepdims=True)
        P = tip+D*(L+12+bc.H[..., None])+np.array([0, 1, 0])*((T-1-by))[..., None]; w.add(P, bc.C if not idp else np.broadcast_to(col('i'), bc.C.shape))
        if not idp: im = w.sc.render(W, H, ss=2)
        else: _, g = w.sc.render(W, H, ss=2, nkey=1, nsky=1, raw=True); idm = g['C']
    for i, n in enumerate(['sponge', 'filling', 'icing']): write(grey(im, .78), im[..., 3]*np.clip(idm[..., i]/np.maximum(idm.sum(-1), 1e-3), 0, 1), 'slice-'+n)
if __name__ == '__main__':
    for n in sys.argv[2:]:
        t = time.time(); k = n.split('-'); g = {'strokes': tier, 'smooth': tier, 'petals': tier}.get(k[0])
        if g: r = g(k[0], int(k[1])); print(json.dumps(r))
        else: dict(stand=stand, slice=slice_, flowers=lambda: flowers(k[1]))[k[0]]()
        print(n, round(time.time()-t), flush=True)
