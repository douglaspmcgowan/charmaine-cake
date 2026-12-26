"""Draws assets/tile-mousse.webp: combed mousse, lit from the upper left, repeating on both axes."""
import os
import numpy as np
from PIL import Image
N, T = 600, 2 * np.pi
y, x = np.mgrid[0:N, 0:N] / N
a = y * T * 3 + .7 * np.sin(x * T) + .35 * np.sin(x * 2 * T + 1)
h = 9 * np.abs(np.cos(a / 2)) ** .7
rng = np.random.default_rng(4)
f = np.hypot(np.fft.fftfreq(N)[:, None], np.fft.fftfreq(N)[None])
for size, amp in ((26, 1.6), (5, .42)):  # soft lumps, then fine air bubbles
    n = np.fft.ifft2(np.fft.fft2(rng.normal(size=(N, N))) * np.exp(-(f * size) ** 2 * 6)).real
    h += amp * n / n.std()
gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2
light = np.clip((gx * -.55 + gy * -.8) * -1, -1.2, 1.2)
base = np.array([240, 217, 189.])
shade = np.where(light[..., None] > 0, light[..., None] * [15, 22, 30], light[..., None] * [34, 44, 52])
Image.fromarray(np.clip(base + shade, 0, 255).astype('uint8')).save(
    os.path.join(os.path.dirname(__file__), '../assets/tile-mousse.webp'), quality=90, method=6)
