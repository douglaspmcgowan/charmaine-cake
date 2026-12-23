"""wipe masks for the site: smear.webp (12 frames of a knife covering a square) and wipe.webp (a streaked travelling edge)"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as ndi
out = sys.argv[1]; rng = np.random.default_rng(3)
def streak(h, w, sy, sx, seed): n = ndi.gaussian_filter(np.random.default_rng(seed).standard_normal((h, w)), (sy, sx), mode="wrap"); return n / n.std()
W, H, N = 260, 320, 12
y, x = np.mgrid[:H, :W].astype(float); sheet = np.zeros((H, W * N), np.uint8)
# three overlapping diagonal passes, alternating direction
passes = [(-.16, .20, 1), (-.10, .53, -1), (-.14, .86, 1)]; arr = np.full((H, W), 9.)
for k, (a, c, d) in enumerate(passes):
    u = x * np.cos(a) + y * np.sin(a); v = -x * np.sin(a) + (y - c * H) * np.cos(a); u = u if d > 0 else W * 1.02 - u
    tex = streak(H, W, 1.3, 40, k); tex2 = streak(H, W, 4, 60, 9 + k); half = H * .215 * (1 + .05 * tex2)
    t = (k + np.clip((u + 16 * tex + 10 * tex2 + 22 * (v / half) ** 2) / W, 0, 1.0) * 1.02) / 3
    arr = np.where(np.abs(v) < half + 3 * tex, np.minimum(arr, t), arr)
arr = np.where(arr > 2, .97, arr)
for f in range(N): p = (f + 1) / N * 1.06; sheet[:, f * W:(f + 1) * W] = np.clip((p - arr) / .025, 0, 1) * 255
def save(a, n): im = Image.new("RGBA", (a.shape[1], a.shape[0])); z = np.zeros((*a.shape, 4), np.uint8); z[..., 3] = a; Image.fromarray(z).save(f"{out}/{n}", "WEBP", quality=70, alpha_quality=70)
save(sheet, "smear.webp")
H, W = 240, 1200; x = np.mgrid[:H, :W][1].astype(float); e = W / 2 + 34 * streak(H, W, 1.2, 3000, 5) + 26 * streak(H, W, 6, 3000, 6)
save((np.clip((e - x) / 26 + .4 * streak(H, W, 1, 30, 7), 0, 1) * 255).astype(np.uint8), "wipe.webp")
