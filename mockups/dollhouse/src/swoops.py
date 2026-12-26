"""Buttercream spread with a palette knife, shaded in numpy (no renderer). swoops(h, w) -> height; shade(height, colour) -> rgb. Tiles both ways."""
import numpy as np
from numpy.fft import fft2, ifft2, fftfreq
def blur(a, s): fy, fx = fftfreq(a.shape[0])[:, None], fftfreq(a.shape[1])[None]; return ifft2(fft2(a) * np.exp(-2*(np.pi*s)**2*(fy**2+fx**2))).real
def swoops(h, w, size=150, n=None, seed=3, flow=-.35):
    g = np.random.default_rng(seed); H = np.zeros((h, w)); n = n or int(7 * h * w / size**2)
    for q in range(n):
        L, W = size * g.uniform(.8, 1.7), size * g.uniform(.24, .42); a = flow + g.normal(0, .55); cv = g.normal(0, .5) / size; cy, cx = g.random() * h, g.random() * w; R = int(L + W) + 2
        Y, X = np.mgrid[-R:R, -R:R]; u, v = X*np.cos(a)+Y*np.sin(a), -X*np.sin(a)+Y*np.cos(a); v = v + cv*u*u
        k = np.interp(v + 400, np.arange(800), np.convolve(g.standard_normal(800+12), np.hanning(13)/6.5, "valid")); e = np.abs(v)/W; m = np.clip((1-e)*7, 0, 1)*np.clip((L-np.abs(u))/(L*.16), 0, 1); t = u/L
        z = 5*np.clip(t, -1, 1)*g.uniform(.4, 1) + 5.5*np.exp(-((e-.93)/.10)**2) + .8*k + 7*np.exp(-((t-.93)/.06)**2)*(1-e**2).clip(0)       # flat sweep, ridge of cream pushed to the sides and left at the end
        iy, ix = (np.arange(-R, R)+int(cy)) % h, (np.arange(-R, R)+int(cx)) % w
        if 2*R > min(h, w): iy, ix = iy[:h], ix[:w]; m, z = m[:h, :w], z[:h, :w]
        J = np.ix_(iy, ix); H[J] = H[J]*(1-m) + (H[J]*.35+z)*m
    return blur(H, 1.3)
def shade(H, col, k=.20, spec=.22):
    gy, gx = (np.roll(H, -1, 0)-np.roll(H, 1, 0))/2*k, (np.roll(H, -1, 1)-np.roll(H, 1, 1))/2*k; n = 1/np.sqrt(gx*gx+gy*gy+1); L = np.array([-.5, -.58, .64]); d = np.clip((-gx*L[0]-gy*L[1]+L[2])*n, 0, 1)/L[2]; d = .72*d+.28*blur(d, 5)          # light bleeds through cream
    hv = L+[0, 0, 1]; hv = hv/np.linalg.norm(hv); s = np.clip((-gx*hv[0]-gy*hv[1]+hv[2])*n, 0, 1)**60; occ = np.clip((blur(H, 14)-H)/14, 0, .5); c = np.array(col, float)/255
    rgb = c**(1+.55*(1-np.clip(d, 0, 1.3))[..., None])*(.36+.64*d*(1-occ))[..., None]+spec*s[..., None]*.45; return np.clip(rgb, 0, 1)*255
