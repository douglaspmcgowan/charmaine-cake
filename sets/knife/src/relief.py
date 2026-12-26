"""relief.py: a small sculptor for palette-knife buttercream. No 3D package.

Canvas   paints knife strokes into a height map plus a colour map.
Scene    turns height maps, petals and sheets into displaced meshes, rasterises them
         orthographically, and lights them with ~80 shadow-mapped directions
         (an area key light and a sky dome), so soft shadows, occlusion and broad
         specular are all the same calculation. Irradiance is then diffused per
         channel, which is what makes it read as butterfat and not plaster.
Units are output pixels. x right, y down, z towards the viewer.
"""
import numpy as np
from numba import njit, prange, set_num_threads
from scipy import ndimage as nd
from PIL import Image
import os; set_num_threads(min(2, os.cpu_count() or 1))

# ---------------------------------------------------------------- colour
def lin(c):
    if isinstance(c, str):
        c = [int(c.lstrip('#')[i:i+2], 16)/255 for i in (0, 2, 4)]
    c = np.asarray(c, np.float32)
    return np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4).astype(np.float32)
def srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= .0031308, c*12.92, 1.055*c**(1/2.4)-.055)
def tone(c, k=.72):
    """straight line to k, then a soft shoulder: whites keep their modelling"""
    return np.where(c < k, c, k+(1-k)*(1-np.exp(-(c-k)/(1-k))))
def smooth(a, b, x):
    t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)

# ---------------------------------------------------------------- noise
def sample(g, a, b, mode='nearest'):
    """quadratic sample of grid g at rows a, cols b in 0..1"""
    return nd.map_coordinates(g, [a*(g.shape[0]-1), b*(g.shape[1]-1)], order=2, mode=mode, prefilter=False)
def noise2(shape, cell, seed, octaves=3):
    """value noise, periodic in x"""
    rng = np.random.default_rng(seed); out = np.zeros(shape, np.float32); amp = 1
    h, w = shape
    for o in range(octaves):
        c = cell/2**o; ny, nx = max(2, int(np.ceil(h/c))+1), max(2, int(round(w/c)))
        g = rng.standard_normal((ny, nx)).astype(np.float32)
        yy = (np.arange(h)/c)[:, None]*np.ones((1, w)); xx = np.arange(w)[None]*nx/w*np.ones((h, 1))
        g = np.pad(g, ((3, 3), (3, 3)), mode='wrap')
        out += amp*nd.map_coordinates(g, [yy+3, xx+3], order=2, mode='nearest', prefilter=False)
        amp *= .5
    return out

# ---------------------------------------------------------------- strokes
@njit(cache=True, fastmath=True, parallel=True)
def _uv(px, py, x0, y0, w, h):
    n = len(px); L = np.zeros(n)
    for i in range(1, n): L[i] = L[i-1]+np.hypot(px[i]-px[i-1], py[i]-py[i-1])
    U = np.full((h, w), -1e6, np.float32); V = np.full((h, w), 1e6, np.float32)
    for j in prange(h):
        for i in range(w):
            x = x0+i+.5; y = y0+j+.5; best = 1e18; bu = -1e6; bv = 1e6
            for s in range(n-1):
                dx = px[s+1]-px[s]; dy = py[s+1]-py[s]; l = np.hypot(dx, dy)+1e-9
                t = ((x-px[s])*dx+(y-py[s])*dy)/(l*l)
                tc = min(1., max(0., t)); ex = tc
                if s == 0 and t < 0: tc = t
                if s == n-2 and t > 1: tc = t
                qx = px[s]+tc*dx-x; qy = py[s]+tc*dy-y; d = qx*qx+qy*qy+(tc-ex)**2*l*l
                if d < best:
                    best = d; bu = L[s]+tc*l; bv = -(dx*qy-dy*qx)/l
            U[j, i] = bu; V[j, i] = bv
    return U, V, L[-1]

def curve(*p, n=36):
    """smooth path through control points (Catmull-Rom)"""
    p = np.array(p, float)
    if len(p) == 2: return p[0]+(p[1]-p[0])*np.linspace(0, 1, 8)[:, None]
    q = np.vstack([2*p[0]-p[1], p, 2*p[-1]-p[-2]]); out = []
    for i in range(len(p)-1):
        a, b, c, d = q[i:i+4]; t = np.linspace(0, 1, max(4, n//(len(p)-1)), endpoint=i == len(p)-2)[:, None]
        out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-3*c+d-a)*t**3))
    return np.vstack(out)

class Canvas:
    def __init__(s, w, h, color='#f6f1e4', wrapx=False, covered=True):
        s.w, s.h, s.wrapx = w, h, wrapx
        s.H = np.zeros((h, w), np.float32); s.C = np.ones((h, w, 3), np.float32)*lin(color)
        s.A = np.ones((h, w), np.float32)*(1. if covered else 0.)
        s.S = np.zeros((h, w), np.float32)      # share of second colour (for live tinting)
    def stroke(s, pts, width, color, color2=None, load=9, seed=0, streak=.45, lip=1., rag=.35, pickup=.35,
               stria=1., taper=.12, tilt=.3, level=.85, chatter=.25, fade=.45, start=.8):
        """One pass of the knife. width: full width in px; load: cream thickness in px."""
        pts = np.asarray(pts, float); hw = width/2
        shifts = [0]
        if s.wrapx:
            lo, hi = pts[:, 0].min()-hw*1.4, pts[:, 0].max()+hw*1.4
            shifts = [k*s.w for k in range(-3, 4) if hi+k*s.w > 0 and lo+k*s.w < s.w]
        for dx in shifts: s._one(pts+[dx, 0], hw, color, color2, load, seed, streak, lip, rag, pickup, stria, taper, tilt, level, chatter, fade, start)
    def _one(s, pts, hw, color, color2, load, seed, streak, lip, rag, pickup, stria, taper, tilt, level, chatter, fade, start):
        r = np.random.default_rng(seed); m = hw*1.35+4
        x0, y0 = max(0, int(pts[:, 0].min()-m)), max(0, int(pts[:, 1].min()-m))
        x1, y1 = min(s.w, int(pts[:, 0].max()+m)), min(s.h, int(pts[:, 1].max()+m))
        if x1-x0 < 3 or y1-y0 < 3: return
        U, V, L = _uv(pts[:, 0].copy(), pts[:, 1].copy(), x0, y0, x1-x0, y1-y0)
        sel = np.nonzero((np.abs(V) < hw*1.2) & (U > -4) & (U < L+3)); shp = U.shape; U = U[sel]; V = V[sel]
        u = U/L; uc = np.clip(u, 0, 1)
        e = [r.standard_normal((1, max(4, int(L/hw*1.6)+3))).astype(np.float32) for _ in range(2)]
        wl = 1-taper*(uc**1.6)+.05*sample(e[0], uc*0, uc); wr = 1-taper*(uc**1.6)+.05*sample(e[1], uc*0, uc)
        v = np.where(V < 0, V/(hw*wl), V/(hw*wr)); av = np.abs(v); vv = np.clip(v*.5+.5, 0, 1)
        nu = max(4, int(L/hw*1.3)+3)
        def st(f, k=1): return sample(r.standard_normal((f, max(4, int(nu*k)))).astype(np.float32), vv, uc)
        s1, s2, s3 = st(9), st(26), st(70, 1.5)
        S = (.55*s1+.42*s2+.22*s3*np.minimum(1, hw/40))*stria*(.45+.9*uc)     # drag lines sharpen as the knife runs dry
        endn = st(14, .3)*.6+st(40, .3)*.4
        end = 1-rag*np.clip(.28+.3*endn, 0, 1)                                # where the cream gives out
        a = smooth(0, 3.6/L, end-u)*smooth(-1.5/L, 1.5/L, u-.012*(1+st(5, .3)))
        a *= 1-smooth(.35, .75, (uc-.62)/.38*rag*1.6+.33*s2-.25)              # tail breaks open
        a *= smooth(1., 1-1.6/hw, av)
        wd = .085
        t = (1-fade*uc)*(.52+tilt*v*.45)+.11*S
        t += lip*(.42*np.exp(-((v+.87)/wd)**2)*np.clip(1+.45*st(3, 2.2), .2, 2)+.5*np.exp(-((v-.86)/(wd*1.15))**2)*np.clip(1+.45*st(3, 2.6), .2, 2))*(1-.35*uc)
        t += start*.28*np.exp(-((U-hw*.10)/(hw*.09))**2)
        t += chatter*.09*np.sin(U/hw*9+2.5*s1)*np.clip(st(4), 0, 1.5)         # the blade skipping
        t += .45*np.exp(-((end-u)*L/(hw*.13)-1)**2)*np.clip(.6+.8*endn, 0, 1.6)*lip   # lift-off peak
        t = np.maximum(t, .05)*load
        ed = np.clip(np.minimum((1-av)*hw, np.minimum((end-u)*L, U+.5))/(load*.55+1), 0, 1)
        t *= np.sqrt(1-(1-ed)**2)                                             # steep rounded flanks
        gy, gx = sel[0]+y0, sel[1]+x0; Hb = s.H[y0:y1, x0:x1]; H = Hb[sel]
        flat = nd.gaussian_filter(Hb, max(1.5, hw*.22), truncate=2.5)[sel]
        base = H*(1-level)+np.maximum(flat, H-load*.3)*level
        new = np.maximum(base+t, H*.6+(base+t)*.4)
        s.H[gy, gx] = H*(1-a)+new*a
        c = np.ones(U.shape+(3,), np.float32)*lin(color); k = np.zeros(U.shape, np.float32)
        if color2 is not None:
            q = st(5, .45)*.8+st(17, .5)*.45+st(48, .7)*.25
            k = smooth(.1, .85, q*.8+streak*1.5-.45)*.92
            c = c*(1-k[..., None])+lin(color2)*k[..., None]
        if pickup:                                                            # colour dragged up from below
            lag = np.clip(uc-.18-.1*np.abs(s1), 0, 1); i = np.clip(lag*(len(pts)-1), 0, len(pts)-1.001)
            i0 = i.astype(int); f = i-i0; X = pts[i0, 0]*(1-f)+pts[i0+1, 0]*f; Y = pts[i0, 1]*(1-f)+pts[i0+1, 1]*f
            d = np.gradient(pts, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]+1e-9
            X = X-d[i0, 1]*v*hw; Y = Y+d[i0, 0]*v*hw
            if s.wrapx: X = np.mod(X, s.w)
            iy = np.clip(Y, 0, s.h-1).astype(int); ix = np.clip(X, 0, s.w-1).astype(int)
            pk = np.clip(smooth(-.2, 1.3, s2*.6+s1*.5+uc*.9-.3)*pickup*1.6, 0, .9)*s.A[iy, ix]
            c = c*(1-pk[..., None])+s.C[iy, ix]*pk[..., None]
        s.C[gy, gx] = s.C[gy, gx]*(1-a[..., None])+c*a[..., None]
        s.S[gy, gx] = s.S[gy, gx]*(1-a)+k*a
        s.A[gy, gx] = np.maximum(s.A[gy, gx], a)
    def plaster(s, color, color2, n, size, load, seed, angle=(-25, 25), box=None, **k):
        """cover an area with overlapping passes"""
        r = np.random.default_rng(seed); x0, y0, x1, y1 = box or (0, 0, s.w, s.h)
        g = max(1, int(np.sqrt(n*(x1-x0)/(y1-y0)))); rows = max(1, int(np.ceil(n/g)))
        cells = [(i, j) for i in range(g) for j in range(rows)]; r.shuffle(cells)
        for i, j in cells:
            cx = x0+(i+r.random())/g*(x1-x0); cy = y0+(j+r.random())/rows*(y1-y0)
            a = np.deg2rad(r.uniform(*angle))
            if r.random() < .5: a += np.pi
            l = size*r.uniform(1.2, 2.4); b = r.uniform(-.3, .3)*l
            d = np.array([np.cos(a), np.sin(a)]); p = np.array([-d[1], d[0]])
            c = np.array([cx, cy]); cc = color[r.integers(len(color))] if isinstance(color, list) else color
            c2 = color2[r.integers(len(color2))] if isinstance(color2, list) else color2
            s.stroke(curve(c-d*l/2, c+p*b*.6, c+d*l/2), size*r.uniform(.7, 1.15), cc, c2, load=load*r.uniform(.7, 1.3), seed=int(r.integers(1e9)), **k)

# ---------------------------------------------------------------- raster
@njit(cache=True, fastmath=True)
def _raster(P, N, C, M, Z, GN, GC, GM, ox, oy, sc, mask):
    ni, nj = P.shape[0], P.shape[1]; h, w = Z.shape
    for i in range(0, ni-1):
        for j in range(0, nj-1):
            if mask[i, j] < .5: continue
            for t in range(2):
                if t == 0: a = (i, j); b = (i+1, j); c = (i, j+1)
                else: a = (i+1, j); b = (i+1, j+1); c = (i, j+1)
                ax = (P[a][0]-ox)*sc; ay = (P[a][1]-oy)*sc; bx = (P[b][0]-ox)*sc; by = (P[b][1]-oy)*sc; cx = (P[c][0]-ox)*sc; cy = (P[c][1]-oy)*sc
                D = (bx-ax)*(cy-ay)-(by-ay)*(cx-ax)
                if abs(D) < 1e-9: continue
                x0 = max(0, int(np.ceil(min(ax, bx, cx)-.5))); x1 = min(w-1, int(np.floor(max(ax, bx, cx)-.5)))
                y0 = max(0, int(np.ceil(min(ay, by, cy)-.5))); y1 = min(h-1, int(np.floor(max(ay, by, cy)-.5)))
                for y in range(y0, y1+1):
                    for x in range(x0, x1+1):
                        X = x+.5; Y = y+.5
                        wb = ((X-ax)*(cy-ay)-(Y-ay)*(cx-ax))/D; wc = ((bx-ax)*(Y-ay)-(by-ay)*(X-ax))/D; wa = 1-wb-wc
                        if wa < -1e-4 or wb < -1e-4 or wc < -1e-4: continue
                        z = wa*P[a][2]+wb*P[b][2]+wc*P[c][2]
                        if z > Z[y, x]:
                            Z[y, x] = z
                            for k in range(3):
                                GN[y, x, k] = wa*N[a][k]+wb*N[b][k]+wc*N[c][k]; GC[y, x, k] = wa*C[a][k]+wb*C[b][k]+wc*C[c][k]
                                GM[y, x, k] = M[k]
@njit(cache=True, fastmath=True)
def _depth(P, R, Z, ox, oy, sc, mask, st):
    ni, nj = P.shape[0], P.shape[1]; h, w = Z.shape
    ri = (ni-2)//st+2; rj = (nj-2)//st+2
    Q = np.empty((ri, rj, 3), np.float32)
    for i in range(ri):
        for j in range(rj):
            p = P[min(i*st, ni-1), min(j*st, nj-1)]
            for k in range(3): Q[i, j, k] = R[k, 0]*p[0]+R[k, 1]*p[1]+R[k, 2]*p[2]
            Q[i, j, 0] = (Q[i, j, 0]-ox)*sc; Q[i, j, 1] = (Q[i, j, 1]-oy)*sc
    for i in range(ri-1):
        for j in range(rj-1):
            if mask[min(i*st, ni-1), min(j*st, nj-1)] < .5: continue
            for t in range(2):
                if t == 0: a = Q[i, j]; b = Q[i+1, j]; c = Q[i, j+1]
                else: a = Q[i+1, j]; b = Q[i+1, j+1]; c = Q[i, j+1]
                D = (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
                if abs(D) < 1e-9: continue
                x0 = max(0, int(np.ceil(min(a[0], b[0], c[0])-.5))); x1 = min(w-1, int(np.floor(max(a[0], b[0], c[0])-.5)))
                y0 = max(0, int(np.ceil(min(a[1], b[1], c[1])-.5))); y1 = min(h-1, int(np.floor(max(a[1], b[1], c[1])-.5)))
                for y in range(y0, y1+1):
                    for x in range(x0, x1+1):
                        X = x+.5; Y = y+.5
                        wb = ((X-a[0])*(c[1]-a[1])-(Y-a[1])*(c[0]-a[0]))/D; wc = ((b[0]-a[0])*(Y-a[1])-(b[1]-a[1])*(X-a[0]))/D
                        if wb < 0 or wc < 0 or wb+wc > 1: continue
                        z = a[2]+wb*(b[2]-a[2])+wc*(c[2]-a[2])
                        if z > Z[y, x]: Z[y, x] = z

@njit(cache=True, fastmath=True, parallel=True)
def _light(Z, GN, GC, GM, SM, R, L, rgb, ox, oy, sc, sox, soy, ssc, E, Sp, vis, bias, key):
    h, w = Z.shape; sh, sw = SM.shape
    hx, hy, hz = L[0], L[1], L[2]+1; hl = np.sqrt(hx*hx+hy*hy+hz*hz); hx /= hl; hy /= hl; hz /= hl
    vh = hz
    for y in prange(h):
        for x in range(w):
            z = Z[y, x]
            if z < -1e8: continue
            nx, ny, nz = GN[y, x, 0], GN[y, x, 1], GN[y, x, 2]
            nl = nx*L[0]+ny*L[1]+nz*L[2]; tr = GM[y, x, 1]
            if nl <= 0 and tr <= 0: continue
            sg = 1. if nl > 0 else -1.
            X = ox+(x+.5)/sc+nx*bias*sg; Y = oy+(y+.5)/sc+ny*bias*sg; q = z+nz*bias*sg
            a = (R[0, 0]*X+R[0, 1]*Y+R[0, 2]*q-sox)*ssc-.5; b = (R[1, 0]*X+R[1, 1]*Y+R[1, 2]*q-soy)*ssc-.5
            d = R[2, 0]*X+R[2, 1]*Y+R[2, 2]*q+bias*.6
            i = int(np.floor(a)); j = int(np.floor(b)); fa = a-i; fb = b-j; v = 0.
            for jj in range(2):
                for ii in range(2):
                    wt = (fa if ii else 1-fa)*(fb if jj else 1-fb); I = i+ii; J = j+jj
                    if I < 0 or J < 0 or I >= sw or J >= sh or SM[J, I] <= d: v += wt
            if v == 0: continue
            if nl > 0:
                g = GM[y, x, 0]
                for k in range(3): E[y, x, k] += v*nl*rgb[k]*(1-tr*.35)
                if not key: vis[y, x] += v*nl*rgb[1]
                if g > 0:
                    al = GM[y, x, 2]; al2 = al*al; nh = max(0., nx*hx+ny*hy+nz*hz); nv = max(.05, nz)   # GGX
                    den = nh*nh*(al2-1)+1; D = al2/(3.14159*den*den); kk = (al+1)**2/8*.9
                    G = nl/(nl*(1-kk)+kk)/(nv*(1-kk)+kk)*.25
                    F = .04+.96*(1-vh)**5
                    for k in range(3): Sp[y, x, k] += v*D*G*F*rgb[k]*g*3.14159
            else:
                for k in range(3): E[y, x, k] += v*(-nl)*rgb[k]*tr*.8*(GC[y, x, k]**.5)

def basis(L):
    L = np.asarray(L, float); L = L/np.linalg.norm(L); a = np.array([0, 1, 0]) if abs(L[1]) < .9 else np.array([1, 0, 0])
    x = np.cross(a, L); x /= np.linalg.norm(x); y = np.cross(L, x); return np.stack([x, y, L]).astype(np.float32)

CREAM = (1., 0., .42)      # gloss, translucency, roughness
FONDANT = (.7, 0., .55)
WAFER = (.35, .75, .6)
PETAL = (.8, .25, .45)
GANACHE = (1.6, 0., .22)
CRUMB = (.1, 0., .8)

class Scene:
    def __init__(s): s.m = []
    def add(s, P, C, mat=CREAM, mask=None, shadow=True):
        P = np.ascontiguousarray(P, np.float32)
        N = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)); N /= np.linalg.norm(N, axis=2, keepdims=True)+1e-9
        N = np.where(N[..., 2:3] < 0, -N, N)
        C = np.broadcast_to(np.asarray(C, np.float32), P.shape); mask = np.ones(P.shape[:2]) if mask is None else mask
        s.m.append((P, np.ascontiguousarray(N, np.float32), np.ascontiguousarray(C, np.float32), np.array(mat, np.float32), np.ascontiguousarray(mask, np.float32), shadow))
    def plane(s, cv, z=0, y0=0, x0=0, mat=CREAM, mask=None, scale=1.):
        yy, xx = np.mgrid[0:cv.h, 0:cv.w].astype(np.float32)
        s.add(np.dstack([xx*scale+x0, yy*scale+y0, cv.H*scale+z]), cv.C, mat, mask)
    def render(s, w, h, ss=2, key=(-.62, -.62, .62), keyc=(2.75, 2.55, 2.25), skyc=(.93, .93, 1.0), groundc=(.78, .62, .50),
               nkey=20, nsky=56, soft=.10, sss=3., ox=0, oy=0, bounce=.9, expo=1., sky=1.0, raw=False):
        W, HH = int(w*ss), int(h*ss)
        Z = np.full((HH, W), -1e9, np.float32); GN = np.zeros((HH, W, 3), np.float32); GC = np.zeros_like(GN); GM = np.zeros_like(GN)
        for P, N, C, M, mk, _ in s.m: _raster(P, N, C, M, Z, GN, GC, GM, float(ox), float(oy), float(ss), mk)
        GN /= np.linalg.norm(GN, axis=2, keepdims=True)+1e-9; hit = Z > -1e8
        E = np.zeros_like(GN); Ek = np.zeros_like(GN); Sp = np.zeros_like(GN); vis = np.zeros_like(Z)
        k0 = basis(key); dirs = []
        for i in range(nkey):
            rr = soft*np.sqrt((i+.5)/nkey); a = i*2.39996; d = k0[2]+k0[0]*rr*np.cos(a)+k0[1]*rr*np.sin(a)
            dirs.append((d/np.linalg.norm(d), np.array(keyc)/nkey, True))
        for i in range(nsky):
            z = 1-(i+.5)/nsky*.97; a = i*2.39996+.4; q = np.sqrt(1-z*z); d = np.array([q*np.cos(a), q*np.sin(a), z])
            t = np.clip(.5-d[1]*.5-d[0]*.18, 0, 1)
            col = np.array(groundc)*(1-t)*.75+np.array(skyc)*t*1.25
            dirs.append((d, col*sky*2/nsky, False))
        pts = np.vstack([m[0][::max(1, m[0].shape[0]//24), ::max(1, m[0].shape[1]//24)].reshape(-1, 3) for m in s.m if m[5]])
        sm_sc = min(1.5, ss)
        for d, col, iskey in dirs:
            R = basis(d); q = pts@R.T; lo = q.min(0)-12; hi = q.max(0)+12
            sc = sm_sc if iskey else sm_sc*.7
            SM = np.full((int((hi[1]-lo[1])*sc)+1, int((hi[0]-lo[0])*sc)+1), -1e9, np.float32)
            for P, _, _, _, mk, shd in s.m:
                if shd: _depth(P, R, SM, float(lo[0]), float(lo[1]), float(sc), mk, 2 if (not iskey and min(P.shape[:2]) > 300) else 1)
            _light(Z, GN, GC, GM, SM, R, d.astype(np.float32), col.astype(np.float32), float(ox), float(oy), float(ss), float(lo[0]), float(lo[1]), float(sc), Ek if iskey else E, Sp, vis, 1.1/sc, iskey)
        Esky = E; E = E+Ek
        # butterfat: light travels under the surface, red furthest
        H1 = hit.astype(np.float32); E2 = E.copy(); soft_m = H1*np.clip(GM[..., 0]*2, 0, 1)
        for k, m in enumerate((1.5, 1.0, .75)):
            sg = sss*ss*m*.55; g1 = nd.gaussian_filter(E[..., k]*H1, sg)/np.maximum(nd.gaussian_filter(H1, sg), 1e-3)
            g2 = nd.gaussian_filter(E[..., k]*H1, sg*3)/np.maximum(nd.gaussian_filter(H1, sg*3), 1e-3)
            E2[..., k] = E[..., k]*(1-.62*soft_m)+soft_m*(.40*g1+.22*g2)
        rad = GC*E2; occ = 1-np.clip(vis/max(1e-6, np.percentile(vis[hit], 97)), 0, 1)
        den = np.maximum(nd.gaussian_filter(H1, 14*ss, truncate=2.5), 1e-3); fill = np.zeros_like(rad)
        for k in range(3):
            b = nd.gaussian_filter(rad[..., k]*H1, 14*ss, truncate=2.5)/den; fill[..., k] = b*occ*bounce*(1.12, 1., .88)[k]
        out = ((rad+GC*fill)/2.6+Sp*.32)*expo
        img = srgb(tone(out)); a = hit.astype(np.float32)
        if ss < 1: return np.dstack([img*a[..., None], a])
        def dn(x): return np.asarray(Image.fromarray(x.astype(np.float32)).resize((w, h), Image.BOX))
        def dn3(x, al): return np.dstack([dn(x[..., k]*a)/np.maximum(al, 1e-3) for k in range(3)])
        al = dn(a); im = np.dstack([dn3(img, al), al])
        if raw: return im, dict(amb=dn3((Esky+fill)/2.6, al), N=dn3(GN, al), C=dn3(GC, al), M=dn3(GM, al), Z=dn(np.where(hit, Z, 0))/np.maximum(al, 1e-3))
        return im

def save(img, path, q=84, alpha=None):
    a = np.clip(img*255+.5, 0, 255).astype(np.uint8)
    if a.shape[2] == 4 and (alpha is False or a[..., 3].min() == 255): a = a[..., :3]
    Image.fromarray(a).save(path, quality=q, method=6)
