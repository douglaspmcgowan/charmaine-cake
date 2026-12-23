"""strips.py [names...]: the component parts. Tintable parts are lit in white and stored as a
hard-light map (0.5 = untouched) with the stroke's outline in alpha, so CSS can colour them."""
import sys, os
from cakes import *
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
R = dict(nkey=16, nsky=40)
def tintable(s, w, h, name, ref=None, k=1.0, q=88, crop=None):
    im = s.render(w, h, ss=2, expo=1., **R)
    if crop: x0, y0, x1, y1 = crop; im = im[y0:y1, x0:x1]
    a = im[..., 3]; L = im[..., :3]; ref = ref or np.median(L[a > .95], axis=0); d = L-ref           # soft S so ridges glow but never clip
    out = np.clip(.5+np.where(d > 0, d*1.7, d*1.15)*k, 0, 1); im2 = np.dstack([out, a]); save(im2, f'{OUT}/{name}.webp', q); return im2
def one(name, w, h, pts, width, seed, streak=.5, **k):
    cv = Canvas(w, h, CHALK, covered=False); kk = {**dict(load=17, stria=.95, rag=.24, chatter=.2, fade=.25, start=1), **k}
    cv.stroke(curve(*pts, n=60), width, '#f4f4f4', '#000000', seed=seed, streak=streak, **kk)
    S = cv.S.copy(); cv.C[:] = .55; s = Scene(); s.plane(cv, mask=(cv.A > .5)); im = tintable(s, w, h, name)
    st = np.zeros((h, w, 4), np.float32); st[..., :3] = 1; st[..., 3] = S*(cv.A > .5); Image.fromarray((st*255).astype(np.uint8)).resize((w//2, h//2), Image.LANCZOS).save(f'{OUT}/{name}-streak.webp', quality=70, method=6)
def strokes():
    one('stroke-a', 720, 190, ((12, 100), (300, 84), (712, 98)), 150, 5)
    one('stroke-b', 720, 190, ((12, 88), (380, 102), (712, 84)), 150, 23)
    one('stroke-c', 1200, 190, ((12, 96), (560, 82), (1190, 100)), 146, 41)
    one('dab-a', 200, 200, ((22, 112), (90, 96), (186, 92)), 150, 7, rag=.10, load=22, taper=.2)
    one('dab-b', 200, 200, ((30, 60), (100, 96), (172, 150)), 128, 15, rag=.08, load=24, taper=.25)
def score():
    one('score', 1200, 40, ((10, 21), (560, 17), (1190, 22)), 24, 77, load=9, rag=.3)
def tile_canvas(w, h, p, painter, color):
    cv = Canvas(w+2*p, h+2*p, color); base = cv.stroke
    def st(pts, *a, **k):
        for dy in (-h, 0, h):
            for dx in (-w, 0, w): base(np.asarray(pts)+[dx+p, dy+p], *a, **k)
    painter(st); return cv
def wall():
    """the sheet of buttercream behind every section: short overlapping passes, tileable both ways"""
    q = np.random.default_rng(12); W = 1200; ps = []; n = 9
    for j in q.permutation(n*n*2):
        x, y = ((j % n)+q.uniform(-.4, .4))*W/n, ((j//n) % n+q.uniform(-.4, .4))*W/n
        a = rad(-24+34*np.sin(x/W*2*np.pi)*np.cos(y/W*2*np.pi)+q.uniform(-16, 16)); l = q.uniform(260, 470); d = np.array([np.cos(a), np.sin(a)])*(1 if q.random() < .8 else -1); m = np.array([-d[1], d[0]])*q.uniform(-34, 34)
        ps.append((curve([x, y]-d*l/2, [x, y]+m, [x, y]+d*l/2, n=20), q.uniform(120, 210), int(q.integers(1e9))))
    cv = tile_canvas(W, W, 200, lambda st: [st(p, w, '#ffffff', load=9, seed=s, stria=1.5, rag=.2, chatter=.12, lip=.55, fade=.5) for p, w, s in ps], '#ffffff'); cv.C[:] = .55
    s = Scene(); s.plane(cv); tintable(s, W+400, W+400, 'wall', k=.8, q=80, crop=(200, 200, W+200, W+200))
def lip():
    """tintable lower edge of a section: a row of pulled petals, in the section's own colour"""
    W, P, H = 1200, 200, 130; w = World(0, 0, 0); q = np.random.default_rng(8)
    for r_, (y, L, wd) in enumerate([(-62, 146, 118)]):
        n = round(W/(wd*.6)); jit = q.random((n, 4)); sd = q.integers(1e9, size=n)
        for i in range(-5, n+5):
            j = i % n; x = P+(i+.5*r_+(jit[j, 0]-.5)*.25)*W/n
            Pp, C = petal(L*(.86+.28*jit[j, 2]), wd*1.06, '#c0c0c0', '#c0c0c0', seed=int(sd[j]), cup=.10, curl=.05, trough=-.10, thick=.10, blend='tip'); C = C*0+.55; w.add(put(Pp, (x, -y-14, r_*13), ((jit[j, 3]-.5)*.3-.12, -1, .16), (0, 0, 1)), C, PETAL)
    tintable(w.sc, W+2*P, H, 'lip', k=.75, q=84, crop=(P, 0, P+W, H))
def cut_crop(s, W, H, P, name, q=84, **k):
    im = s.render(W+2*P, H, ss=2, **{**R, **k}); save(im[:, P:P+W], f'{OUT}/{name}.webp', q)
def border():
    W, P, H = 1600, 260, 250; w = World(0, 0, 0); q = np.random.default_rng(3)
    rows = [(34, 150, 118, [('#a4baf2', CHALK), (CORN2, '#dfe8fc')]), (4, 128, 104, [(CORN, CORN2), ('#7f9cec', CORN)]), (-34, 118, 96, [('#3f63d0', CORN), ('#3150b2', CORN)])]
    for r_, (y, L, wd, cs) in enumerate(rows):
        n = round(W/(wd*.62)); jit = q.random((n, 4)); sd = q.integers(1e9, size=n)
        for i in range(-6, n+6):
            j = i % n; x = P+(i+.5*(r_ % 2)+(jit[j, 0]-.5)*.2)*W/n; c = cs[int(jit[j, 1]*len(cs))]
            Pp, C = petal(L*(.92+.16*jit[j, 2]), wd*1.04, c[0], c[1], seed=int(sd[j]), cup=.12, curl=.05, trough=-.12, thick=.11, blend='tip'); w.add(put(Pp, (x, -y-24, r_*16), ((jit[j, 3]-.5)*.22-.12, -1, .2), (0, 0, 1)), C, PETAL)
    cv = Canvas(W+2*P, 60, '#3150b2'); w.sc.plane(cv, z=46); cut_crop(w.sc, W, H, P, 'border')
def ridge():
    W, H = 1600, 90; cv = Canvas(W, H, CHALK, wrapx=True, covered=False); q = np.random.default_rng(9)
    for i in range(7):
        x = i*W/7+q.uniform(-20, 20); cv.stroke(curve((x-40, 52+q.uniform(-6, 6)), (x+150, 40), (x+330, 46+q.uniform(-6, 6)), n=30), 50, *[(PERS, '#f7a23f'), (BUTTER, CHALK), (CORN, CORN2), (CHALK, BUTTER), ('#f6946a', PERS), ('#3f63d0', CORN), (BUTTER, PERS)][i], load=15, seed=i+60, streak=.3, rag=.5, pickup=.7)
    c2 = Canvas(W*2, H); 
    for f in 'HACS': setattr(c2, f, np.concatenate([getattr(cv, f)]*2, 1))
    s = Scene(); s.plane(c2, mask=c2.A > .5); im = s.render(W*2, H, ss=2, **R); save(im[:, W//2:W//2+W], f'{OUT}/ridge.webp', 84)
def per1(W, f, seed):
    g = np.random.default_rng(seed).standard_normal(f).astype(np.float32); g = np.r_[g, g, g]; x = f+np.arange(W)/W*f; return nd.map_coordinates(g, [x], order=2, prefilter=False)
def torn():
    W, P, H = 1600, 200, 170; s = Scene(); xx = (np.arange(W+2*P)-P) % W; plum = Canvas(W+2*P, 60, PLUM); 
    for k, (y0, amp, c, c2, z) in enumerate([(118, 15, '#fbe0cf', '#f7b59a', 0), (92, 13, '#f3efe6', '#dfe6fa', 8), (62, 12, '#cfdafa', CORN, 15), (30, 8, PLUM, '#3a2d56', 23)]):
        e = y0+amp*(per1(W, 7, k)+.45*per1(W, 26, k+10)+.22*per1(W, 90, k+20)+.10*per1(W, 330, k+30)); e = e[xx]; n = 190; v = np.linspace(0, 1, n)[:, None]
        Y = -30+(e[None]+30)*v; wv = (per1(W, 16, k+40)[xx]*7+per1(W, 40, k+50)[xx]*3)[None]*v**2+noise2((n, W), 24, k+5, 3)[:, xx]*.8; fib = smooth(.93, 1, v+.02*noise2((n, W), 9, k+7, 2)[:, xx])
        C = lin(c)*np.ones((n, W+2*P, 1))*(1-fib[..., None]*.8)+lin('#fffdf6' if k < 3 else c2)*fib[..., None]*.8
        s.add(np.dstack([np.broadcast_to(np.arange(W+2*P)[None], Y.shape), Y, z+wv*.8+3*v**3]), C, WAFER if k < 3 else FONDANT)
    cut_crop(s, W, H, P, 'torn')
def crumb(shape, seed):
    a = noise2(shape, 7, seed, 2); b = noise2(shape, 17, seed+1, 3); c = noise2(shape, 40, seed+2, 3)
    pores = smooth(.55, 1.5, a)*.6+smooth(.7, 1.6, b)*1.1; return c*1.6+a*.8-pores*7, pores
def cut():
    W, P, H = 1600, 160, 300; w2 = W+2*P; xx = (np.arange(w2)-P) % W; HH = np.zeros((H, W), np.float32); C = np.zeros((H, W, 3), np.float32); y = np.arange(H)[:, None]*np.ones((1, W))
    def edge(y0, sd, a=3.): return y0+a*per1(W, 9, sd)+a*.6*per1(W, 40, sd+1)+.8*per1(W, 200, sd+2)
    hh, po = crumb((H, W), 5); tone_ = noise2((H, W), 70, 8, 3)*.07
    sp = lin('#eebb62')*(1+tone_[..., None])*(1-.32*np.clip(po, 0, 1)[..., None]); HH = hh.astype(np.float32); C[:] = sp
    def band(y0, y1, col, col2, sd, z, jam=False):
        a = smooth(-1.5, 1.5, y-edge(y0, sd))*smooth(-1.5, 1.5, edge(y1, sd+5)-y); t = (y-y0)/(y1-y0)
        h = z*np.sqrt(np.clip(1-(2*t-1)**2, 0, 1))+(noise2((H, W), 60, sd, 3)*1.4+nd.gaussian_filter1d(np.random.default_rng(sd).standard_normal((H, 1)), 1.2, axis=0)*.9+3.2*np.sin(y/9.+2.2*per1(W, 5, sd+60)[None])*.5) ; k = smooth(-.3, 1.2, noise2((H, W), 80, sd+3, 3))[..., None]*.5
        nonlocal HH, C; HH = HH*(1-a)+h*a; C = C*(1-a[..., None])+(lin(col)*(1-k)+lin(col2)*k)*a[..., None]
    def brown(y0): 
        nonlocal C; k = np.exp(-((y-y0)/5)**2)[..., None]*.65; C = C*(1-k)+lin('#b9772c')*k
    for yb in (44, 128, 156, 238, 262): brown(yb)
    band(-20, 40, CHALK, '#fbe9b4', 1, 13); band(124, 160, CHALK, '#fbf0d8', 21, 11); band(134, 144, '#c4311a', '#e2542c', 31, 9); band(234, 330, BUTTER, '#f9de8d', 41, 14)
    q = np.random.default_rng(2)
    s = Scene(); cv = Canvas(w2, H); cv.H = HH[:, xx]*1.; cv.C = C[:, xx].astype(np.float32); s.plane(cv, mat=(.45, 0, .5)); cut_crop(s, W, H, P, 'cut', 82, sss=2)
def drip():
    W, P, H = 1600, 200, 230; q = np.random.default_rng(12); y, x = np.mgrid[0:H, 0:W].astype(np.float32); d = 34-y+6*per1(W, 9, 3)[None]; k = 13.
    f = d; xs = 0; i = 0
    def smax(a, b, k): h = np.clip(.5+.5*(a-b)/k, 0, 1); return b*(1-h)+a*h+k*h*(1-h)
    while xs < W-40:
        r = q.uniform(15, 27); xs += r+q.uniform(20, 46); L = q.uniform(45, 185)*(.5+.5*q.random()); dx = np.abs((x-xs+W/2) % W-W/2); yc = np.minimum(y, L); rr = r*(.82+.22*smooth(L-60, L, y)); f = smax(f, rr-np.hypot(dx, y-yc), k); xs += r; i += 1
    h = np.where(f > 0, 25*np.sqrt(np.clip(1-(1-np.clip(f/25, 0, 1))**2, 0, 1)), 0)+np.clip(noise2((H, W), 70, 4, 2)*.8, -2, 2)*(f > 0); xx = (np.arange(W+2*P)-P) % W
    cv = Canvas(W+2*P, H, BUTTER); cv.H = h[:, xx].astype(np.float32); s = Scene(); s.plane(cv, mat=(2.6, 0, .24), mask=(f > .5)[:, xx]); cut_crop(s, W, H, P, 'drip', 86)
def slab():
    W, H = 900, 640; cv = Canvas(W, H, CHALK, covered=False)
    for i in range(6): y = 90+i*92; cv.stroke(curve((34+(i % 2)*14, y), (450, y-5), (872-(i*37 % 20), y+3), n=40), 128, CHALK, '#fdfaf2', load=12, seed=80+i, streak=.3, rag=.10, stria=.35, lip=.55 if 0 < i < 5 else 1., fade=.06, chatter=.05, taper=.02, pickup=.1, level=1, start=1.)
    m = smooth(28, 70, np.minimum(np.minimum(np.arange(W), W-1-np.arange(W))[None]-22, np.minimum(np.arange(H), H-1-np.arange(H))[:, None]-22)); f = nd.gaussian_filter(cv.H, 24); cv.H = cv.H*(1-m*.72)+f*m*.72
    s = Scene(); s.plane(cv, mask=cv.A > .5); save(s.render(W, H, ss=2, **R), f'{OUT}/slab.webp', 86)
def well():
    """a groove scraped with the blade: fields and tracks"""
    W, H = 720, 170; y, x = np.mgrid[0:H, 0:W].astype(np.float32); n1 = noise2((H, W), 60, 2, 3); rr = 44.; qx = np.abs(x-W/2)-(W/2-20-rr); qy = np.abs(y-H/2)-(H/2-20-rr); d = -(np.hypot(np.maximum(qx, 0), np.maximum(qy, 0))+np.minimum(np.maximum(qx, qy), 0)-rr)+n1*2.6
    lip = np.exp(-((d-2)/9)**2); h = 15*lip*(1+.45*n1)-7*smooth(3, 16, d)+nd.gaussian_filter1d(np.random.default_rng(1).standard_normal((H, 1)), 1.5, axis=0)*.8*smooth(5, 20, d)
    a = smooth(-16, -10, d); h = h*a; cv = Canvas(W, H, '#fdfaf2'); cv.H = h.astype(np.float32); s = Scene(); s.plane(cv, mask=d > -12); save(s.render(W, H, ss=2, **R), f'{OUT}/well.webp', 88)
def swatches():
    W, H = 640, 440
    def go(name, cv, mat, **k): s = Scene(); s.plane(cv, mat=mat); save(s.render(W, H, ss=2, **{**R, **k}), f'{OUT}/mat-{name}.webp', 82)
    cv = Canvas(W, H, BUTTER); hh, po = crumb((H, W), 3); cv.H = (hh*1.3).astype(np.float32); cv.C = (lin('#eebb62')*(1+noise2((H, W), 70, 8, 3)[..., None]*.08)*(1-.35*np.clip(po, 0, 1)[..., None])).astype(np.float32); go('sponge', cv, CRUMB)
    cv = Canvas(W, H, PLUM); cv.plaster('#3a2438', '#54304a', 9, 260, 15, 6, stria=.5, rag=.15); go('ganache', cv, GANACHE)
    q = np.random.default_rng(5); y, x = np.mgrid[0:H, 0:W]; h = np.zeros((H, W))
    for i in range(9): a = q.uniform(.9, 1.6); c = q.uniform(0, W*1.1); u = x*np.sin(a)+y*np.cos(a)-c; ww = q.uniform(12, 34); h += q.uniform(18, 46)*np.exp(-np.where(u > 0, u/ww, -u/(ww*2.6))**1.3 if False else -np.abs(np.where(u > 0, u/ww, u/(ww*2.6)))**1.5)
    cv = Canvas(W, H, '#f7c3a2'); cv.H = (h+noise2((H, W), 120, 2, 3)*3+noise2((H, W), 12, 4, 2)*.25).astype(np.float32); go('fondant', cv, FONDANT)
    s = Scene(); s.plane(Canvas(W, H, '#a4baf2'))
    for k in range(5):
        n = 260; v = np.linspace(0, 1, n)[:, None]; e = 90+k*84+16*per1(W, 6, k)+8*per1(W, 24, k+9)+4*per1(W, 90, k+19); Y = -20+(e[None]+20)*v; z = (5-k)*24+(per1(W, 9, k+3)*9)[None]*v**2+noise2((n, W), 20, k, 3)*1.6+9*v**4
        s.add(np.dstack([np.broadcast_to(np.arange(W)[None], Y.shape), Y, z]), lin(['#fcf8ee', '#fbe7d6', '#fcf8ee', '#e3eafc', '#fcf8ee'][k])*np.ones(Y.shape+(1,)), WAFER)
    save(s.render(W, H, ss=2, **R), f'{OUT}/mat-wafer.webp', 82)
    cv = Canvas(W, H, CORN); cv.plaster([PERS, BUTTER, CORN, CHALK, '#f6946a'], [BUTTER, CHALK, CORN2, PERS], 20, 170, 17, 21); go('impasto', cv, CREAM)
def frame():
    """four passes round a picture; the middle is open"""
    W, H = 760, 760; cv = Canvas(W, H, CHALK, covered=False); k = dict(load=27, stria=1.1, rag=.2, fade=.2, start=1.1, pickup=.25, level=.5)
    for x in ((744, 716), (640, 716)), ((16, 44), (120, 44)): cv.stroke(curve(x[0], ((x[0][0]+x[1][0])/2, x[0][1]), x[1]), 74, CHALK, CHALK, seed=9, **{**k, 'rag': .02, 'fade': 0.})
    cv.stroke(curve((20, 714), (380, 706), (744, 720)), 78, CHALK, BUTTER, seed=3, streak=.2, **k); cv.stroke(curve((716, 18), (722, 380), (714, 742)), 76, '#fbf7ee', '#dfe6f8', seed=4, streak=.3, **k)
    cv.stroke(curve((742, 46), (380, 54), (16, 44)), 78, CHALK, '#f3d98f', seed=5, streak=.2, **k); cv.stroke(curve((44, 744), (38, 380), (46, 16)), 76, '#fbf7ee', '#dfe6f8', seed=6, streak=.25, **k)
    s = Scene(); s.plane(cv, mask=cv.A > .5); save(s.render(W, H, ss=2, **R), f'{OUT}/frame.webp', 86)
def edge():
    for f, name in ((1, 'edge'), (-1, 'edge-r')): _edge(f, name)
def _edge(f, name):
    """the border down both sides of the page: overlapping knife petals, periodic in y"""
    W, H, P = 130, 1320, 260; w = World(0, 0, 0); q = np.random.default_rng(5); n = 24; cs = [(CHALK, '#f3d98f'), ('#fbf6ec', CORN2), (CHALK, '#dfe6f8'), ('#fbe3d6', '#f7b59a'), (CHALK, BUTTER)]; jit = q.random((n, 4)); sd = q.integers(1e9, size=n)
    w.sc.plane(Canvas(26, H+2*P, CHALK), z=8, x0=0 if f > 0 else W-26)
    for i in range(-5, n+5):
        j = i % n; y = P+i*H/n; c = cs[j % 5]; sg = 1 if j % 2 else -1
        Pp, C = petal(104+10*jit[j, 0], 92, c[0], c[1], seed=int(sd[j]), cup=.12, curl=.05, trough=-.14, thick=.12, blend='edge'); w.add(put(Pp, (W/2+f*(46+sg*7+6*(jit[j, 1]-.5)-W/2), -y, 6), (.34*sg*f, -1, .24), (0, 0, 1)), C, PETAL)
    im = w.sc.render(W, H+2*P, ss=2, **R); save(im[P:P+H], f'{OUT}/{name}.webp', 86)
ALL = [strokes, score, frame, edge, wall, lip, border, ridge, torn, cut, drip, slab, well, swatches]
if __name__ == '__main__':
    for f in ALL:
        if len(sys.argv) == 1 or f.__name__ in sys.argv[1:]: t = time.time(); f(); print(f.__name__, round(time.time()-t), flush=True)
