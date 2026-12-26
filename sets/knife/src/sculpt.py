"""sculpt.py: things made with a palette knife in three dimensions.
World: X right, Y up, Z towards the viewer. View() tips the camera down and flips to pixels."""
from relief import *
rad = np.deg2rad

def unit(v): v = np.asarray(v, float); return v/(np.linalg.norm(v)+1e-9)
def rot(axis, a):
    x, y, z = unit(axis); c, s = np.cos(a), np.sin(a); C = 1-c
    return np.array([[c+x*x*C, x*y*C-z*s, x*z*C+y*s], [y*x*C+z*s, c+y*y*C, y*z*C-x*s], [z*x*C-y*s, z*y*C+x*s, c+z*z*C]])

class World:
    """collects patches in world space, hands them to a Scene through a tilted orthographic camera"""
    def __init__(s, elev=14, cx=0, cy=0): s.sc = Scene(); s.e = rad(elev); s.cx, s.cy = cx, cy
    def view(s, P):
        P = np.asarray(P, float); c, q = np.cos(s.e), np.sin(s.e)
        return np.stack([P[..., 0]+s.cx, s.cy-(P[..., 1]*c-P[..., 2]*q), P[..., 2]*c+P[..., 1]*q], -1)
    def add(s, P, C, mat=CREAM, mask=None): s.sc.add(s.view(P), C, mat, mask)

def revolve(cv, prof, th0=-115, th1=115, step=1, M=None, at=(0, 0, 0), squash=None, twist=0.):
    """wrap a painted canvas round a profile [(radius, height)...]; canvas bottom = profile start"""
    prof = np.array(prof, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(prof, axis=0).T))]
    n = cv.h//step; q = np.linspace(0, d[-1], n); r = np.interp(q, d, prof[:, 0]); y = np.interp(q, d, prof[:, 1])
    r = nd.gaussian_filter1d(r, 3/step, mode='nearest'); y = nd.gaussian_filter1d(y, 3/step, mode='nearest')
    tr, ty = np.gradient(r), np.gradient(y); l = np.hypot(tr, ty)+1e-9; nr, ny = ty/l, -tr/l
    H = cv.H[::-1][::step, ::step][:n]; C = cv.C[::-1][::step, ::step][:n]
    th = rad(np.linspace(th0, th1, H.shape[1]))[None]+rad(twist)*np.linspace(0, 1, n)[:, None]
    k = 1. if squash is None else squash(th)
    R = (r[:, None]+nr[:, None]*H)*k; Y = y[:, None]+ny[:, None]*H
    P = np.stack([R*np.sin(th), Y, R*np.cos(th)], -1)
    if M is not None: P = P@np.asarray(M).T
    return P+np.asarray(at), C

def tier_profile(r, h, b=16, under=0):
    a = np.linspace(0, np.pi/2, 9); p = [(r-under, 0)]
    p += [(r-b+b*np.cos(t), h-b+b*np.sin(t)) for t in a]; p += [(0.5, h)]
    return p
def prof_len(p): p = np.array(p); return int(np.hypot(*np.diff(p, axis=0).T).sum())

def petal(L, W, c1, c2=None, seed=0, cup=.35, curl=.3, trough=.25, thick=.075, blend='base', stria=1., notch=.0, point=0., ruffle=.0, nu=None, nv=None, streak=.5):
    """One dab: pressed thin at the base, a fat rolled lip where the blade lifts. Returns local (len, side, up)."""
    r = np.random.default_rng(seed); nu = nu or int(np.clip(L*.62, 14, 150)); nv = nv or int(np.clip(W*.7, 14, 150))
    s, t = np.meshgrid(np.linspace(0, 1, nu), np.linspace(-1, 1, nv), indexing='ij')
    T = t*.5+.5
    def st(f, k=3): return sample(r.standard_normal((k, f)).astype(np.float32), s, T)
    e = sample(r.standard_normal((1, 7)).astype(np.float32), s*0, T)*.035+sample(r.standard_normal((1, 19)).astype(np.float32), s*0, T)*.02
    # rounded outline: outer rows bow back at the sides
    f = (.2+.8*smooth(0, .55, s))*(1-.06*smooth(.7, 1, s)*(1-point)-.9*point*smooth(.45, 1, s))
    bow = (1-np.sqrt(np.clip(1-np.abs(t)**2.6*.93, 0, 1)))*(.52-.35*point)*s**1.4; nt = notch*np.exp(-(t/.16)**2)*s**3
    x = L*(s*(1+e)-bow-nt); y = W/2*t*f*(1+.03*st(3, 5))
    sg = L*.5
    up = L*(cup*s**1.7-curl*smooth(.55, 1.15, s)**1.4*.8)+trough*W*.5*(t**2)*(.3+.7*s)
    if ruffle: up = up+ruffle*L*s**2*sample(r.standard_normal((1, 8)).astype(np.float32), s*0, T)
    ln = .55*st(8)+.4*st(20)+.18*st(44)
    th = L*thick
    body = th*(.45+.16*ln*stria*(.5+.7*s)+.9*np.exp(-((s-.90)/.055)**2)*(1+.3*st(5, 2))+.45*np.exp(-((np.abs(t)-.88)/.09)**2)*s)
    edge = np.minimum((1-np.abs(t))*W*.5*np.maximum(f, .1), (1-s)*L)/(th*.9)
    body = body*np.sqrt(np.clip(1-(1-np.clip(edge, 0, 1))**2, 0, 1))-th*.45*(edge < .02)
    c = np.ones(s.shape+(3,))*lin(c1)
    if c2 is not None:
        q = .55*st(6)+.35*st(16)+.2*st(40)
        k = {'base': smooth(.75, .05, s+q*.24), 'tip': smooth(.45, 1.02, s+q*.22), 'streak': smooth(.0, .9, q+streak-.1), 'edge': smooth(.6, 1., np.maximum(s, np.abs(t))+q*.12)}[blend]
        c = c*(1-k[..., None])+lin(c2)*k[..., None]
    return np.stack([x, y, up+body], -1), c

def put(P, o, d, n):
    """local (len, side, up) into the frame at o: d = way the petal grows, n = the side it shows"""
    d = unit(d); n = unit(np.asarray(n)-d*np.dot(n, d)); b = np.cross(n, d)
    return np.asarray(o)+P[..., 0:1]*d+P[..., 1:2]*b+P[..., 2:3]*n

def flower(w, o, axis, R, kind, seed, pal):
    """flowers built one stroke per petal, outside in"""
    r = np.random.default_rng(seed); ax = unit(axis); a0 = unit(np.cross(ax, [.3, 1, .2])); b0 = np.cross(ax, a0)
    def ring(n, L, W, open_, h, ph, cols, **k):
        """open_: degrees above flat"""
        for i in range(n):
            a = ph+2*np.pi*(i+r.uniform(-.16, .16))/n; ra = a0*np.cos(a)+b0*np.sin(a); t = rad(open_+r.uniform(-6, 6))
            d = ra*np.cos(t)+ax*np.sin(t); nn = ax*np.cos(t)-ra*np.sin(t); q = r.uniform(.9, 1.1); c = cols[r.integers(len(cols))]
            kk = {**dict(thick=.08), **k}
            P, C = petal(L*q, W*r.uniform(.92, 1.08), c[0], c[1], seed=int(r.integers(1e9)), **kk)
            w.add(put(P, np.asarray(o)+ax*h+ra*R*.03, d, nn), C, PETAL)
    def dots(n, rr, sz, h, col):
        for i in range(n):
            q = rr*np.sqrt((i+.5)/n); a = i*2.4; p = np.asarray(o)+ax*(h+r.uniform(0, sz*.6))+(a0*np.cos(a)+b0*np.sin(a))*q
            blob(w, p, ax, sz*r.uniform(.8, 1.25), col[i % len(col)], seed=int(r.integers(1e9)))
    if kind == 'peony':
        ring(7, R, R*1.25, 6, 0, r.random()*6, pal, cup=.18, curl=.28); ring(6, R*.86, R*1.12, 24, R*.05, r.random()*6, pal, cup=.25, curl=.16)
        ring(6, R*.7, R*.92, 42, R*.09, r.random()*6, pal, cup=.35, curl=.05); ring(5, R*.54, R*.74, 58, R*.12, r.random()*6, pal, cup=.45, curl=-.05); ring(4, R*.38, R*.56, 72, R*.14, r.random()*6, pal, cup=.6, curl=-.1)
    elif kind == 'ranunculus':
        for i, (n, q, op) in enumerate([(7, 1, 12), (7, .9, 30), (7, .78, 44), (6, .66, 56), (6, .54, 66), (5, .42, 74), (4, .3, 80)]):
            ring(n, R*q, R*q*1.12, op, R*.03*i, r.random()*6, pal, cup=.5, curl=-.12, trough=.5, thick=.07)
    elif kind == 'anemone':
        ring(6, R, R*1.2, 8, 0, r.random()*6, pal[:-1], cup=.22, curl=.2); ring(6, R*.86, R*1.05, 20, R*.05, r.random()*6, pal[:-1], cup=.25, curl=.12)
        dk = pal[-1]; dots(34, R*.3, R*.045, R*.15, [dk[1]]); dots(14, R*.13, R*.075, R*.18, [dk[0]])
    elif kind == 'cornflower':
        ring(11, R, R*.42, 14, 0, r.random()*6, pal, cup=.2, curl=.12, notch=.16); ring(9, R*.74, R*.34, 38, R*.04, r.random()*6, pal, cup=.2, curl=.1, notch=.16)
        ring(8, R*.45, R*.2, 62, R*.06, r.random()*6, pal, cup=.1, curl=.1)
    elif kind == 'bud':
        ring(5, R*.8, R*.95, 62, 0, r.random()*6, pal, cup=.5, curl=-.2); ring(4, R*.7, R*.8, 76, R*.05, r.random()*6, pal, cup=.6, curl=-.25)

def blob(w, p, n, r, col, seed=0, col2=None, nseg=14):
    a, b = np.meshgrid(np.linspace(0, np.pi*.62, nseg), np.linspace(0, 2*np.pi, nseg*2), indexing='ij')
    q = np.random.default_rng(seed); wob = 1+.10*np.sin(b*2+q.random()*6)*np.sin(a)+.06*np.sin(b*3+q.random()*6)*np.sin(a)
    n = unit(n); u = unit(np.cross(n, [.2, .9, .3])); v = np.cross(n, u)
    P = np.asarray(p)+(np.sin(a)*np.cos(b)*wob*r)[..., None]*u+(np.sin(a)*np.sin(b)*wob*r)[..., None]*v+(np.cos(a)*r*.8)[..., None]*n
    w.add(P, lin(col), CREAM)

def sheet(w, spine, side, hgt, c1, c2=None, seed=0, ruf=18, waves=5, torn=.12, lean=.0, mat=WAFER, nu=420, nv=150, wr=1., edge=None, taper=(.2, .25), fan=0.):
    """torn wafer paper: a ribbon along a spine (n,3), growing along side (n,3) by hgt, ruffled more towards the free edge"""
    r = np.random.default_rng(seed); spine = np.asarray(spine, float); side = np.asarray(side, float)
    k = np.linspace(0, 1, nu); kk = np.linspace(0, 1, len(spine))
    S = np.stack([np.interp(k, kk, spine[:, i]) for i in range(3)], -1); D = np.stack([np.interp(k, kk, side[:, i]) for i in range(3)], -1)
    S = nd.gaussian_filter1d(S, nu/40, axis=0, mode='nearest'); D = nd.gaussian_filter1d(D, nu/40, axis=0, mode='nearest'); D /= np.linalg.norm(D, axis=1)[:, None]
    T = np.gradient(S, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]+1e-9; N = np.cross(T, D); N /= np.linalg.norm(N, axis=1)[:, None]+1e-9
    v = np.linspace(0, 1, nv)[None]; K = np.broadcast_to(k[:, None], (nu, nv)); V = np.broadcast_to(v, (nu, nv))
    def n1(f): return sample(r.standard_normal((1, f)).astype(np.float32), K*0, K)[:, :1]
    hh = hgt*np.minimum(smooth(-.01, taper[0], k), smooth(1.01, 1-taper[1], k))[:, None]
    tear = 1+torn*(n1(7)*.8+n1(24)*.35+n1(90)*.16+n1(260)*.07)
    for i in range(int(3+waves*.6)):                                     # places where it was ripped down
        c, d, wd = r.uniform(.08, .92), r.uniform(.08, .38), r.uniform(.006, .022); q = (k-c)/wd
        tear = tear*(1-d*np.where(q > 0, np.exp(-q*.55), np.exp(q*2.6)))[:, None]
    ph = np.cumsum(np.clip(1+.6*n1(13)[:, 0], .25, 3)); ph = ph/ph[-1]*waves*2*np.pi
    am = np.clip(.75+.55*n1(9), .15, 2); sn = np.sin(ph)[:, None]
    wv = (np.sign(sn)*np.abs(sn)**.75*am+.35*np.sin(ph*2.3+1.7+1.2*V[0:1].T[0]*0)[:, None])*ruf*(V**1.2)+ruf*.9*np.sin(V*5+n1(6)*1.6)*V*n1(5)
    crk = noise2((nv, nu), 22, seed+5, 3).T*wr*1.5+noise2((nv, nu), 90, seed+6, 2).T*wr*5
    y = hh*tear*V
    flop = lean+.35*n1(5)
    P = S[:, None]+D[:, None]*(y*(1-.25*np.abs(flop)*V))[..., None]+N[:, None]*(wv+crk*np.minimum(1, V*4)+flop*hgt*V**2.4)[..., None]+T[:, None]*(np.cos(ph)[:, None]*ruf*.5*V**1.5+fan*hgt*V*(K-.5)*2)[..., None]
    C = np.ones((nu, nv, 3))*lin(c1)*(1+.05*noise2((nv, nu), 40, seed+8, 3).T[..., None])
    if c2 is not None:
        q = noise2((nv, nu), 34, seed+9, 4).T*.09; g = smooth(.62 if edge is None else edge, 1.04, V+q)[..., None]
        C = C*(1-g)+lin(c2)*g
    w.add(P, C, mat)

def pedestal(w, r, top, col='#efe9dc', col2='#cfd6ea', h=26, foot=.38, drop=130, seed=3, mat=FONDANT):
    """a turned stand: plate, stem, foot"""
    p = [(r*foot*1.05, -drop), (r*foot*1.0, -drop+14), (r*.17, -drop+34), (r*.12, -drop*.55), (r*.2, -h-16), (r*.93, -h), (r, -h+6), (r, -5), (r-6, 0), (1, 0)]
    cv = Canvas(int(r*2.6), prof_len(p), col); cv.H = noise2(cv.H.shape, 60, seed, 4)*.5
    P, C = revolve(cv, p, -178, 178, at=(0, top, 0)); w.add(P, C, mat)
