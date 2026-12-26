"""cakes.py <name> <out.webp> [preview]: the showpieces. Each is a World full of knife strokes."""
import sys, time
from sculpt import *

CHALK, CHALK2, BUTTER, BUTTER2, PERS, PERS2, CORN, CORN2, INDIGO, LEAF, LEAF2, PLUM = '#f7f2e6', '#e6e9f4', '#f6cc5e', '#f0a23e', '#ee5a2c', '#c4381a', '#5b7fe0', '#a4baf2', '#263a94', '#7d8f3c', '#4d6632', '#2b2140'
per = [(PERS, '#f7a23f'), ('#f1703f', PERS2), ('#f6946a', PERS), (PERS, PERS2)]
but = [(BUTTER, BUTTER2), ('#f9de8d', '#f3b945'), ('#fbe9b4', BUTTER)]
cha = [(CHALK, '#f3d98f'), ('#fbf6ec', '#cbd6f3'), (CHALK, '#f3c7b0'), (PLUM, '#f3b945')]
cor = [('#3f63d0', '#2b2f86'), (CORN, '#3a4cb0'), ('#7f9cec', CORN)]
blu = [('#f7c9b4', PERS), ('#fbe0d0', '#f08a62'), ('#f4a98a', '#e0552c')]
PAL = dict(per=per, but=but, cha=cha, cor=cor, blu=blu)

class Frame:
    def __init__(s, at=(0, 0, 0), M=np.eye(3)): s.at, s.M = np.asarray(at, float), np.asarray(M)
    def p(s, v): return np.asarray(v, float)@s.M.T+s.at
    def d(s, v): return np.asarray(v, float)@s.M.T
def polar(th, r, y): t = rad(th); return np.array([r*np.sin(t), y, r*np.cos(t)])

def body(w, f, r, h, cv_fn, b=16, **k):
    p = tier_profile(r, h, b); cv = Canvas(int(rad(230)*r), prof_len(p), k.get('base', CHALK)); cv_fn(cv, h)
    P, C = revolve(cv, p); w.add(f.p(P), C, k.get('mat', CREAM))

def scales(w, f, r, h, L, W, cols, seed, lift=.22, rows=None, a0=-105, a1=105, up=False, blend='tip', **k):
    """feathers of cream, each one press-and-pull; cols(q) gives (tip, root) at height share q"""
    q = np.random.default_rng(seed); rows = rows or int(np.ceil(h/(L*.5)))+1
    for j in range(rows):
        y = (j+.35)/rows*h if up else h-j/max(1, rows-1)*(h-L*.88)
        n = int(np.ceil(rad(a1-a0)*r/(W*.64)))
        for i in range(n+1):
            th = a0+(i+.5*(j % 2)+q.uniform(-.13, .13))/n*(a1-a0); er = polar(th, 1, 0)
            d = (np.array([0, 1., 0]) if up else np.array([0, -1., 0]))+er*(lift+q.uniform(-.05, .07))+np.cross([0, 1, 0], er)*q.uniform(-.14, .14)
            c = cols(np.clip(y/h+q.uniform(-.09, .09), 0, 1), q)
            P, C = petal(L*q.uniform(.9, 1.15), W*q.uniform(.92, 1.12), c[0], c[1], seed=int(q.integers(1e9)), blend=blend, **{**dict(cup=.1, curl=-.18, trough=-.1, thick=.1), **k})
            w.add(f.p(put(P, er*(r-2)+[0, y, 0], d, er)), C, PETAL)

def leaf(w, o, d, n, L, seed, cols=(LEAF, LEAF2)):
    P, C = petal(L, L*.36, cols[0], cols[1], seed=seed, cup=.25, curl=.35, trough=.5, point=1, thick=.06, blend='streak'); w.add(put(P, o, d, n), C, PETAL)

def bouquet(w, f, spots, seed, leaves=2.2):
    """spots: (theta, r, y, size, kind, palette, lean up)"""
    q = np.random.default_rng(seed)
    for th, r, y, R, kind, pal, lean in spots:
        er = polar(th, 1, 0); ax = unit(er+[0, lean, 0]); o = f.p(polar(th, r, y)); flower(w, o, f.d(ax), R, kind, int(q.integers(1e9)), PAL[pal])
        for i in range(int(leaves+q.random())):
            a = q.uniform(0, 6.28); e1 = np.cross([0, 1, 0], er); d = e1*np.cos(a)+np.array([0, 1, 0])*np.sin(a)+er*.35
            leaf(w, f.p(polar(th, r-R*.05, y)+d*R*.55), f.d(d), f.d(er), R*q.uniform(.75, 1.15), int(q.integers(1e9)))

def swirl_wall(W, H, c, cols, seed, size=150, load=11, n=230, calm=None, squash=1.15):
    """a wall of cream laid in rings round a centre, like weather"""
    cv = Canvas(W, H, cols[0][0]); q = np.random.default_rng(seed); P = []
    b = size*1.6; cv.plaster([k[0] for k in cols[:2]], [k[1] for k in cols[:2]], 16, size, load*.8, seed+1, angle=(-60, 60), box=(int(max(0, c[0]-b)), int(max(0, c[1]-b)), int(min(W, c[0]+b)), int(min(H, c[1]+b))))
    for i in range(n):
        x, y = q.uniform(-.05, 1.05)*W, q.uniform(-.05, 1.05)*H; P.append((x, y))
    for x, y in P:
        dx, dy = x-c[0], (y-c[1])/squash; rr = np.hypot(dx, dy); a = np.arctan2(dy, dx); cal = 0 if calm is None else calm(x, y)
        s = size*q.uniform(.6, 1.15)*(1+.7*cal); l = s*q.uniform(1.5, 3.2); da = min(1.1, l/max(rr, 60))*(1 if q.random() < .7 else -1)
        t = np.linspace(-.5, .5, 5)*da+a; wob = q.uniform(-.10, .10)
        pts = np.stack([c[0]+rr*(1+wob*(t-a))*np.cos(t), c[1]+rr*(1+wob*(t-a))*np.sin(t)*squash], -1)
        k = np.clip(rr/(.62*W)+q.normal(0, .13), 0, .999); i = int(k*len(cols)); cc = cols[i]
        cv.stroke(curve(*pts, n=48), s, cc[0], cc[1], load=load*q.uniform(.7, 1.35)*(1-.55*cal), seed=int(q.integers(1e9)), streak=.32*(1-.6*cal), stria=1-.5*cal, rag=.2)
    return cv

def back(w, W, H, c, cols, seed, z, **k):
    cv = swirl_wall(W, H, c, cols, seed, **k); s = w.sc; s.plane(cv, z=z); return cv

# ------------------------------------------------------------------ hero
def hero(W=2400, H=1500, cx=1560, base=1330, wallseed=11, wide=True):
    w = World(12, cx, base)
    cols = [('#4a6bd0', '#8ea8ee'), ('#3a58bd', '#5f7fdc'), ('#3150b2', '#4a69cc'), ('#2a45a0', '#3a58b8'), ('#263f96', '#31509f')]
    calm = (lambda x, y: float(smooth(980, 720, x))) if wide else (lambda x, y: float(smooth(560, 400, y)))
    back(w, W, H, (cx, base-640), cols, wallseed, -430, size=190 if wide else 160, load=15, n=230 if wide else 150, calm=calm)
    w.cy = base
    pedestal(w, 330, 0, '#e9e4da', drop=300)
    f1 = Frame()
    def plain(c1, c2):
        return lambda cv, h: cv.plaster(c1, c2, 26, 100, 7, 5, angle=(-8, 8))
    # tier 1: feathers, chalk at the shoulder running to persimmon at the foot
    ramp = ['#d8421c', PERS, '#f17a3e', '#f6a95c', '#f8cf86', '#f9e6bd', CHALK, CHALK]
    def c1(q, r): i = min(7, int(q*8)); return ramp[i], ramp[min(7, i+1+int(r.integers(2)))]
    body(w, f1, 262, 250, plain([CHALK], [BUTTER])); scales(w, f1, 262, 246, 92, 84, c1, 3, blend='base')
    # tier 2: floats, tilted; long helical sweeps
    f2 = Frame((12, 345, 0), rot([0, 0, 1], rad(6))@rot([1, 0, 0], rad(4)))
    def t2(cv, h):
        cv.plaster([CHALK, '#fbf7ee'], '#dfe6f8', 16, 90, 7, 8, angle=(-20, -6)); q = np.random.default_rng(4)
        for i in range(17):
            x = q.uniform(-.05, .95)*cv.w; y = cv.h-(i+.5)/17*h*1.02; l = q.uniform(240, 420)
            cc = [(CHALK, BUTTER), (CHALK, CORN2), ('#fbf7ee', '#f6b48f'), (CORN2, CORN), (CHALK, '#dfe6f8')][q.integers(5)]
            cv.stroke(curve((x, y+20), (x+l*.5, y-22), (x+l, y-70)), q.uniform(48, 78), *cc, load=q.uniform(15, 23), seed=int(q.integers(1e9)), streak=.24, rag=.45)
    body(w, f2, 186, 232, t2, b=20)
    # tier 3: a crown of tall pulled strokes
    f3 = Frame((-12, 660, 0), rot([0, 0, 1], rad(-9))@rot([1, 0, 0], rad(5)))
    def c3(q, r): return [(CORN, CHALK), ('#8aa4f0', CHALK), ('#3f63d0', CORN2), (CHALK, CORN2)][r.integers(4)]
    body(w, f3, 116, 150, plain([CHALK], [CORN2]))
    scales(w, f3, 116, 150, 150, 58, c3, 9, rows=2, up=True, lift=.2, blend='base', cup=.16, curl=.05, point=.35)
    # sails
    def arcsp(p0, p1, bulge, n=30):
        t = np.linspace(0, 1, n)[:, None]; return np.array(p0)*(1-t)+np.array(p1)*t+np.array(bulge)*(4*t*(1-t))
    def fansd(a0, a1, z0=0, z1=0, n=30):
        a = rad(np.linspace(a0, a1, n)); return np.stack([np.sin(a), np.cos(a), np.linspace(z0, z1, n)], -1)
    A, B = '#fcf8ee', '#dfe6fa'
    sheet(w, arcsp((-60, 790, -90), (110, 820, -80), (0, 20, -40)), fansd(-48, 58, -.1, -.15), 370, A, '#f7c3a2', seed=4, ruf=26, waves=7, edge=.7)
    sheet(w, arcsp((-90, 790, -40), (70, 800, -10), (0, 0, 30)), fansd(-80, 28, .1, .05), 300, A, B, seed=12, ruf=26, waves=6, edge=.6)
    sheet(w, arcsp((-90, 780, 30), (10, 790, 70), (0, 0, 20)), fansd(-104, -20, .45, .3), 190, A, '#fbd98f', seed=15, ruf=20, waves=4, edge=.6)
    sheet(w, arcsp((-120, 640, -80), (-215, 380, -10), (-30, 0, 0)), fansd(-38, -112, .0, .15), 330, A, B, seed=21, ruf=30, waves=7, edge=.6)
    sheet(w, arcsp((-140, 560, -10), (-200, 330, 80), (-20, 0, 10)), fansd(-64, -128, .25, .45), 220, A, '#f7c3a2', seed=22, ruf=24, waves=5, edge=.6)
    sheet(w, arcsp((140, 680, -80), (225, 430, 0), (30, 0, 0)), fansd(24, 104, .0, .15), 280, A, '#fbd98f', seed=33, ruf=26, waves=6, edge=.65)
    sheet(w, arcsp((180, 540, -20), (215, 380, 40), (20, 0, 0)), fansd(58, 118, .2, .4), 170, A, B, seed=34, ruf=20, waves=4, edge=.6)
    # everything loose is caught in the same wind
    q = np.random.default_rng(8)
    if wide: streams = [(curve((-560, 520), (-690, 300), (-930, 60), (-1290, -30), (-1640, 20), n=90), 54, 60), (curve((330, 1130), (560, 960), (700, 660), (690, 300), (610, 40), n=60), 30, 44)]
    else: streams = [(curve((-390, 1060), (-440, 800), (-430, 420), (-400, 120), n=60), 26, 36), (curve((250, 1190), (410, 960), (440, 640), (410, 300), n=60), 20, 34)]
    for path, n, spread in streams:
        for i in range(n):
            k = (i+q.random())/n; c0 = path[int(k*(len(path)-1))]
            p = np.array([c0[0]+q.normal(0, spread*(.5+.6*k)), c0[1]+q.normal(0, spread*(.5+.6*k)), q.uniform(-300, -150)]); ax = unit([q.uniform(-.7, .7), q.uniform(-.4, .8), 1])
            if i % 4 == 0: flower(w, p, ax, (50-26*k)*q.uniform(.8, 1.2), ['cornflower', 'peony', 'ranunculus'][q.integers(3)], int(q.integers(1e9)), PAL[['cor', 'per', 'but', 'blu'][q.integers(4)]])
            else:
                pal = PAL[['per', 'but', 'blu', 'cor', 'cha'][q.integers(5)]][0]; l = (46-20*k)*q.uniform(.7, 1.3)
                P, C = petal(l, l*.8, pal[0], pal[1], seed=int(q.integers(1e9)), cup=.5, curl=.2, trough=.5); w.add(put(P, p, unit(q.normal(size=3)*[1, 1, .4]), ax), C, PETAL)
    # the flowers that hold it up
    bouquet(w, f1, [(-88, 190, 292, 62, 'peony', 'blu', .1), (-60, 212, 300, 78, 'ranunculus', 'but', .15), (-28, 222, 286, 96, 'peony', 'per', .15), (8, 214, 306, 66, 'anemone', 'cha', .2), (33, 226, 282, 100, 'peony', 'blu', .1),
        (66, 214, 296, 74, 'cornflower', 'cor', .1), (92, 200, 288, 60, 'ranunculus', 'but', .1),
        (52, 262, 196, 74, 'ranunculus', 'but', .0), (24, 268, 178, 58, 'cornflower', 'cor', .05), (40, 280, 108, 88, 'peony', 'per', -.05), (68, 280, 118, 54, 'bud', 'blu', .0), (16, 282, 62, 60, 'anemone', 'cha', .0), (62, 290, 34, 78, 'ranunculus', 'blu', .1), (34, 306, 8, 62, 'cornflower', 'cor', .3), (6, 318, 2, 46, 'bud', 'per', .4), (84, 300, 10, 58, 'peony', 'per', .3), (-12, 326, 0, 34, 'cornflower', 'cor', .5)], 5)
    bouquet(w, f2, [(-80, 130, 272, 50, 'cornflower', 'cor', .1), (-48, 146, 268, 66, 'peony', 'blu', .15), (-14, 152, 280, 54, 'ranunculus', 'but', .2), (16, 154, 262, 72, 'peony', 'per', .15), (50, 146, 274, 56, 'anemone', 'cha', .1), (82, 130, 266, 50, 'ranunculus', 'per', .1),
        (-34, 180, 208, 52, 'cornflower', 'cor', .0), (-56, 186, 168, 58, 'ranunculus', 'but', .0), (-38, 192, 128, 44, 'bud', 'per', .0), (-66, 192, 100, 40, 'cornflower', 'cor', .0)], 6)
    bouquet(w, f3, [(-40, 60, 168, 56, 'ranunculus', 'but', .8), (20, 74, 166, 70, 'peony', 'per', .8), (75, 70, 160, 48, 'cornflower', 'cor', .6), (-95, 70, 160, 50, 'peony', 'blu', .7)], 7)
    return w, W, H

# ------------------------------------------------------------------ catalog
W5, H5 = 1080, 1350
def room(cols, seed, elev=12, base=1120, cy=560, **k):
    w = World(elev, W5/2, base); back(w, W5, H5, (W5/2, cy), cols, seed, -380, **{**dict(size=190, n=95, load=14), **k}); return w

def sail():
    """a staircase of torn wafer paper climbing a column"""
    w = room([('#f4825a', '#f9b08a'), (PERS, '#f58f5e'), ('#e04e22', PERS), ('#c8401a', '#e04e22')], 21, base=1180)
    pedestal(w, 250, 0, drop=240); f = Frame()
    def c(cv, h):
        q = np.random.default_rng(2)
        for i in range(60):
            x, y = q.uniform(0, 1)*cv.w, q.uniform(0, 1)*cv.h; cv.stroke(curve((x, y+110), (x+14, y), (x-6, y-120)), 62, *[('#2f4cb4', CORN), (INDIGO, '#3f63d0'), ('#3f63d0', CORN2)][q.integers(3)], load=12, seed=i, streak=.3)
    body(w, f, 104, 800, c, base='#2f4cb4')
    for j, (r0, s0, hg, tint) in enumerate([(100, 0, 205, '#f7c3a2'), (98, 180, 105, '#fbd98f')]):
        n = 400; t = np.linspace(0, 1, n); th = s0-60+t*360*2.1; y = 30+t*760
        er = np.stack([np.sin(rad(th)), 0*t, np.cos(rad(th))], -1); sp = er*r0+np.stack([0*t, y, 0*t], -1)
        side = er+np.array([0, 1, 0])*(.30+.35*t)[:, None]
        for q in range(5):
            i0, i1 = int(q/5*n*.96), min(n, int((q+1.22)/5*n)); sheet(w, sp[i0:i1], side[i0:i1], hg*(1.2-.13*q), '#fcf8ee', tint, seed=40+j*9+q, ruf=22, waves=11, edge=.62, nu=1000, nv=130, taper=(.12, .16), torn=.10)
    sheet(w, np.array([[-60, 800, 10], [0, 806, 50], [70, 800, 0]]), np.array([[-.5, .8, .3], [0, 1, .2], [.6, .8, 0]]), 150, '#fcf8ee', '#f7c3a2', seed=71, ruf=20, waves=5, edge=.6)
    bouquet(w, f, [(-20, 60, 806, 50, 'ranunculus', 'per', .5), (40, 66, 800, 38, 'cornflower', 'cor', .5), (-30, 190, 14, 56, 'peony', 'per', .5), (6, 204, 8, 38, 'cornflower', 'cor', .4), (28, 206, 10, 42, 'ranunculus', 'but', .4)], 3)
    return w

def bloom():
    """the whole cake is one flower"""
    w = room([('#4a6bd0', '#8ea8ee'), ('#3a58bd', '#5f7fdc'), ('#2f4cab', '#4a69cc'), ('#263f96', '#3a58b8')], 33, elev=26, base=1010, cy=620)
    pedestal(w, 215, 0, drop=360, h=30); q = np.random.default_rng(5); up = np.array([0, 1., .0]); o = np.array([0, 10, 0])
    ramp = [('#f9c9a8', '#f7dcb0'), ('#f7b089', '#f9d58a'), ('#f58f60', '#f8c25e'), ('#f1703f', '#f7a23f'), (PERS, '#f7a23f'), ('#dd4a20', PERS), ('#c93a1c', '#f1703f')]
    for j, (n, L, W, op, h) in enumerate([(9, 440, 330, -4, 0), (9, 425, 330, 13, 20), (8, 400, 320, 28, 36), (8, 360, 300, 42, 52), (7, 310, 270, 55, 66), (7, 260, 230, 66, 76), (6, 205, 190, 75, 84), (5, 150, 150, 82, 90), (4, 100, 110, 86, 92)]):
        for i in range(n):
            a = 2*np.pi*(i+q.uniform(-.14, .14))/n+j*.77; ra = np.array([np.sin(a), 0, np.cos(a)]); t = rad(op+q.uniform(-5, 5)); d = ra*np.cos(t)+up*np.sin(t); nn = up*np.cos(t)-ra*np.sin(t)
            c1, c2 = ramp[min(6, max(0, 6-j+int(q.integers(-1, 2))))]
            P, C = petal(L*q.uniform(.93, 1.07), W, c1, c2, seed=int(q.integers(1e9)), cup=.30 if j < 4 else .42, curl=.36-.05*j, trough=.42, thick=.055, blend='tip', ruffle=.05, nu=230, nv=200)
            w.add(put(P, o+up*h+ra*10, d, nn), C, PETAL)
    return w

def drape():
    """cloth of fondant with nothing under it"""
    w = room([('#f7cbb4', '#fbe3d4'), ('#f4b498', '#f9d2bd'), ('#ee9d7c', '#f6bda2'), ('#e38a68', '#f0a688')], 41, elev=14, base=1190, cy=560)
    pedestal(w, 270, 0, drop=240); f = Frame()
    body(w, f, 205, 120, lambda cv, h: cv.plaster([CORN, '#4a6cd2'], CORN2, 22, 90, 9, 5, angle=(-10, 10)), base=CORN)
    def cloth(R, top, drop, hue, seed, amp, npl, hemv, tilt=0, flare=.35):
        q = np.random.default_rng(seed); nt, ns = 1500, 620; th = np.linspace(-np.pi, np.pi, nt); s = np.linspace(0, 1, ns)
        ctr = np.sort(q.uniform(-np.pi, np.pi, npl)); fold = np.zeros(nt); w2 = q.uniform(.07, .17, npl); am = q.uniform(.4, 1, npl)
        for c, ww, aa in zip(ctr, w2, am):
            dth = (th-c+np.pi)%(2*np.pi)-np.pi; fold += aa*np.exp(-(dth/ww)**2)-.35*aa*np.exp(-((dth-ww*1.7)/ww)**2)
        hem = drop*(1+hemv*nd.gaussian_filter1d(q.standard_normal(nt), 90, mode='wrap')*12+.025*nd.gaussian_filter1d(q.standard_normal(nt), 5, mode='wrap')*2+.012*q.standard_normal(nt)*.6)
        hem = hem*(1-.62*smooth(1.35, 1.95, np.abs(th)))
        hem0 = nd.gaussian_filter1d(hem, 45, mode='wrap'); b = 26; La = R-b; Lb = b*np.pi/2; S = s[:, None]*(La+Lb+hem0[None]+(hem-hem0)[None]*smooth(.93, 1, s)[:, None]); T = np.broadcast_to(th, S.shape)
        rr = np.where(S < La, S, np.where(S < La+Lb, La+b*np.sin(np.clip((S-La)/b, 0, np.pi/2)), R)); y = np.where(S < La, 0, np.where(S < La+Lb, -b*(1-np.cos(np.clip((S-La)/b, 0, np.pi/2))), -b-(S-La-Lb)))
        g = np.clip((S-La*.9)/(hem0[None]+Lb+La*.1), 0, 1.05); gg = g**.75
        slip = .10*np.sin(T*3+seed)*g                                            # folds swing as they fall
        F = np.stack([np.interp((T[i]+slip[i]+np.pi)%(2*np.pi)-np.pi, th, fold) for i in range(ns)])
        rr = rr+amp*F*gg+flare*R*g**2.2+2.2*noise2(S.shape, 120, seed, 3)*g
        cr = .35*noise2(S.shape, 14, seed+1, 2)
        P = np.stack([(rr+cr)*np.sin(T), top+y+cr+amp*.10*F*(1-gg)*np.clip(S/La, 0, 1)**2, (rr+cr)*np.cos(T)], -1)@rot([0, 0, 1], rad(tilt)).T
        k = np.clip(g*1.1+.12*noise2(S.shape, 160, seed+2, 3), 0, 1)[..., None]; k2 = smooth(.988, 1, s)[:, None, None]
        w.add(P, (lin(hue[0])*(1-k)+lin(hue[1])*k)*(1-k2)+lin(hue[2])*k2, FONDANT)
    cloth(250, 545, 270, ('#f9dc86', '#f0a93a', '#fff3cf'), 3, 46, 19, .35, tilt=3)
    cloth(176, 715, 250, ('#fbf6ea', '#f3ead6', '#ffffff'), 8, 38, 16, .4, tilt=-4, flare=.42)
    cloth(108, 880, 235, ('#f9dc86', '#f3b945', '#fff3cf'), 14, 26, 12, .45, tilt=6, flare=.5)
    bouquet(w, f, [(-72, 150, 160, 52, 'peony', 'per', .2), (-44, 172, 150, 60, 'ranunculus', 'blu', .1), (-14, 184, 158, 66, 'peony', 'per', .1), (17, 186, 150, 56, 'anemone', 'cha', .1), (45, 172, 160, 62, 'peony', 'blu', .1), (74, 150, 152, 50, 'cornflower', 'cor', .1), (30, 224, 84, 44, 'cornflower', 'cor', .1), (46, 232, 40, 54, 'ranunculus', 'per', .1), (60, 236, 8, 40, 'bud', 'blu', .4), (24, 240, 8, 36, 'cornflower', 'cor', .4)], 8)
    bouquet(w, Frame((0, 0, 0), rot([0, 0, 1], rad(6))), [(-30, 30, 890, 44, 'peony', 'per', 1.2), (60, 40, 886, 34, 'cornflower', 'cor', 1.1), (190, 30, 890, 34, 'ranunculus', 'but', 1.2)], 9)
    return w

def swell():
    """a breaking wave that never lands"""
    w = room([('#fbe3a0', '#fdf0cc'), ('#f8d46e', '#fbe6ac'), ('#f3c04c', '#f8d67c'), ('#ebae38', '#f3c45c')], 52, elev=9, base=1190, cy=600)
    pedestal(w, 285, 0, drop=240); q = np.random.default_rng(6); f = Frame()
    pth = curve((0, 20, 0), (-96, 190, 0), (-190, 440, 10), (-120, 720, 20), (90, 830, 30), (275, 735, 40), (310, 545, 50), (205, 425, 60), (80, 455, 60), (62, 560, 60), n=1700)
    pth = np.stack([np.interp(np.linspace(0, 1, 1700), np.linspace(0, 1, len(pth)), nd.gaussian_filter1d(pth[:, i], 25, mode='nearest')) for i in range(3)], -1); t = np.linspace(0, 1, 1700); ct = [60, 560]
    T = np.gradient(pth, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; O = np.cross(T, [0, 0, 1.]); O = -O if (O[600]@(pth[600]-[ct[0], ct[1], 0])) < 0 else O; O /= np.linalg.norm(O, axis=1)[:, None]; B = np.cross(T, O); B = B*np.sign(B[600, 2])
    rt = 176*(1-t)**.75+13; W, Hc = 1700, 900; cv = Canvas(W, Hc, INDIGO)
    # canvas rows run round the wave: 0 = the outside edge, half way = the hollow
    for i in range(210):
        x = q.uniform(-.08, 1)*W; y = q.random()*Hc; l = q.uniform(230, 480); d = min(y, Hc-y)/(Hc/2); k = 1-d+.25*x/W+q.normal(0, .12)
        c = [(INDIGO, '#2f4cb4'), ('#2f4cb4', CORN), ('#3f63d0', CORN2), (CORN, CHALK), (CORN2, CHALK), (CHALK, CORN2)][int(np.clip(k*5.2, 0, 5))]
        sg = 1 if y > Hc/2 else -1; cv.stroke(curve((x, y), (x+l/2, y+sg*16), (x+l, y+sg*46)), q.uniform(44, 88), *c, load=q.uniform(10, 18), seed=i, streak=.32, rag=.4)
    ps = np.linspace(0, 2*np.pi, Hc)[:, None]; ov = 1.18+.0*ps; rr = rt[None]+cv.H*np.clip(rt/90, .25, 1)[None]
    P = pth[None]+O[None]*(rr*np.cos(ps))[..., None]+B[None]*(rr*np.sin(ps)*.92)[..., None]; w.add(P, cv.C, CREAM)
    foam = [(CHALK, CORN2), ('#fffaf0', '#dfe6f8'), ('#dfe8fc', CORN), (CHALK, '#f3d98f')]
    for i in range(470):                                                          # foam thrown off the crest
        k = q.uniform(.20, 1)**.9; j = int(k*1699); u = q.normal(.34, .34); ax = O[j]*np.cos(u)+B[j]*np.sin(u); o = pth[j]+ax*(rt[j]-3); L = (64-32*k)*q.uniform(.5, 1.4)
        d = T[j]*.75+ax*q.uniform(.3, .95)+q.normal(size=3)*.22; c = foam[q.integers(4)]
        P, C = petal(L, L*.62, c[0], c[1], seed=int(q.integers(1e9)), cup=.2, curl=.75, trough=.3, thick=.1, blend='base'); w.add(put(P, o, d, ax), C, PETAL)
    for i in range(80):
        j = int(q.uniform(.55, 1)*1699); p = pth[j]+O[j]*(rt[j]+q.exponential(46))+q.normal(size=3)*22+[0, -20*q.random(), 0]; blob(w, p, unit(q.normal(size=3)+[0, 0, 1]), 2.5+9*q.random()**2.4, ['#fffaf0', CORN2, CHALK, CORN][q.integers(4)], seed=i)
    def c1(k, r): return [('#3f63d0', INDIGO), (CORN, '#2f4cb4'), (CORN2, CORN), (CHALK, CORN2)][int(np.clip(k*3+r.uniform(0, 1), 0, 3))]
    body(w, f, 218, 96, lambda cv, h: cv.plaster([CORN], CORN2, 16, 90, 9, 5), base=CORN); scales(w, f, 218, 96, 92, 88, c1, 3, up=True, rows=3, blend='base', lift=.34, curl=.5)
    bouquet(w, f, [(-34, 246, 10, 50, 'peony', 'per', .5), (-12, 258, 8, 38, 'ranunculus', 'but', .5), (-54, 250, 8, 34, 'bud', 'per', .5)], 4, leaves=1)
    return w

def moon():
    """an upright ring, balanced on its edge"""
    w = room([('#c3d2f8', '#e6edfd'), ('#a4baf2', '#cbd8fa'), ('#86a2ec', '#b0c4f6'), ('#7090e4', '#93adf0')], 63, elev=8, base=1190, cy=590)
    pedestal(w, 280, 0, drop=240); f = Frame()
    body(w, f, 215, 96, lambda cv, h: cv.plaster([CHALK, '#fbf7ee'], BUTTER, 20, 90, 11, 5, angle=(-8, 8)))
    R, r = 262, 92; cy = 86+R+r-22; cv = Canvas(int(2*np.pi*(R+r*.5)), int(2*np.pi*r), CHALK, wrapx=True); q = np.random.default_rng(3)
    for i in range(120):
        x, y = q.random()*cv.w, q.random()*cv.h; l = q.uniform(170, 330); a = x/cv.w
        c = [(CHALK, BUTTER), (CHALK, '#f7c3a2'), ('#fbf7ee', '#dfe6f8'), ('#fbe9b4', BUTTER), ('#f7c9b4', PERS), (BUTTER, BUTTER2)][int(np.clip(q.normal(1.6+2.6*np.sin(a*6.28+1.), .9), 0, 5))]
        cv.stroke(curve((x, y+34), (x+l/2, y-10), (x+l, y-54)), q.uniform(56, 96), *c, load=q.uniform(11, 19), seed=i, streak=.25)
    H = np.vstack([cv.H, cv.H[:1]]); C = np.vstack([cv.C, cv.C[:1]]); H = np.hstack([H, H[:, :1]]); C = np.hstack([C, C[:, :1]])
    ps, ph = np.meshgrid(np.linspace(0, 2*np.pi, H.shape[0]), np.linspace(0, 2*np.pi, H.shape[1]), indexing='ij'); rr = r+H
    def tor(ph, ps, rr): D = R+rr*np.cos(ps); return np.stack([D*np.sin(ph), cy+D*np.cos(ph), rr*np.sin(ps)], -1)
    w.add(tor(ph, ps, rr), C, CREAM)
    kinds = [('peony', 'per'), ('ranunculus', 'but'), ('cornflower', 'cor'), ('peony', 'blu'), ('anemone', 'cha'), ('ranunculus', 'per'), ('bud', 'blu'), ('cornflower', 'cor')]
    for i in range(46):                                                            # a garden climbing the left arm
        t = q.random(); a = rad(-172+t*205); ps_ = q.uniform(.12, 2.5); k = kinds[i % 8]; o = tor(np.array(a), np.array(ps_), r-4.); ax = unit(o-np.array([R*np.sin(a), cy+R*np.cos(a), 0])); sz = q.uniform(28, 64)*(1-.35*abs(t-.4)*1.6)
        flower(w, o, unit(ax+[0, .1, .2]), sz, k[0], int(q.integers(1e9)), PAL[k[1]])
        for _ in range(2): d = unit(np.cross(ax, q.normal(size=3)))+ax*.4; leaf(w, o+d*sz*.5, d, ax, sz*q.uniform(.8, 1.3), int(q.integers(1e9)))
    bouquet(w, f, [(-56, 206, 100, 46, 'ranunculus', 'blu', .3), (-30, 222, 60, 50, 'peony', 'per', .1), (-8, 226, 30, 34, 'cornflower', 'cor', .1), (-46, 226, 24, 40, 'anemone', 'cha', .1)], 9)
    return w

CAKES = dict(hero=hero, hero_tall=lambda: hero(1000, 1900, 500, 1690, 12, False), **{k: (lambda f=f: (f(), W5, H5)) for k, f in dict(sail=sail, bloom=bloom, drape=drape, swell=swell, moon=moon).items()})
def encode(d, H, stem):
    """G-buffer for the browser: albedo, normal, ambient (webp) and 16-bit height split over two channels"""
    im = lambda a, p, **k: Image.fromarray(np.clip(a*255+.5, 0, 255).astype(np.uint8)).save(p, method=6, **k)
    im(srgb(d['C']), stem+'-albedo.webp', quality=86); im(d['N']*.5+.5, stem+'-normal.webp', quality=90); im(srgb(d['amb']/1.4), stem+'-ambient.webp', quality=84)
    z = d['Z']; z0, z1 = float(z.min()), float(z.max()); q = Image.fromarray(z.astype(np.float32)); q = np.asarray(q.resize((z.shape[1]//2, z.shape[0]//2), Image.BOX)); n = np.round((q-z0)/(z1-z0)*4095).astype(int)
    m = np.asarray(Image.fromarray(d['M'][..., 1].astype(np.float32)).resize(q.shape[::-1], Image.BOX))
    Image.fromarray(np.dstack([n//16, (n % 16)*16+8, np.clip(m*255, 0, 255)]).astype(np.uint8)).save(stem+'-height.webp', lossless=True, quality=100, method=6)
    print('range', stem, z0, z1, z.shape)
if __name__ == '__main__':
    n, out = sys.argv[1:3]; pv = len(sys.argv) > 3; t = time.time(); w, W, H = CAKES[n](); print(n, 'built', round(time.time()-t), len(w.sc.m), flush=True)
    if pv: im = w.sc.render(W, H, ss=float(sys.argv[3]), nkey=8, nsky=20)
    elif n.startswith('hero'): im, d = w.sc.render(W, H, ss=2, raw=True); np.savez(out+'.npz', **d); encode(d, H, out.rsplit('.', 1)[0])
    else: im = w.sc.render(W, H, ss=2)
    print(round(time.time()-t), flush=True); save(im, out, 86)
