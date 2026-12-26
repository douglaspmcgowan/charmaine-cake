// relief.js: turns any flat shape into a lump of icing under the lamp. It makes the letters nobody baked (accents, odd signs) and anything that has not been baked yet.
const lampA = [-6, -8, 6.6], unit = v => { const l = Math.hypot(...v); return v.map(x => x / l) }, A = unit(lampA), B = unit([7, 3, 8]), C = unit([0, -9, 9]), HA = unit([A[0], A[1], A[2] + 1])
// how far each covered pixel is from the edge (Felzenszwalb and Huttenlocher)
function inside(m, w, h) {
  const INF = 1e9, f = new Float32Array(w * h), n = Math.max(w, h), d = new Float32Array(n), v = new Int32Array(n), z = new Float32Array(n + 1), g = new Float32Array(n)
  for (let i = 0; i < f.length; i++) f[i] = m[i] > .5 ? INF : 0
  const line = (at, step, len) => { let k = 0; v[0] = 0; z[0] = -INF; z[1] = INF; for (let q = 0; q < len; q++) g[q] = f[at + q * step]; for (let q = 1; q < len; q++) { let s; do { const r = v[k]; s = (g[q] + q * q - g[r] - r * r) / (2 * q - 2 * r) } while (s <= z[k] && --k > -1); k++; v[k] = q; z[k] = s; z[k + 1] = INF } k = 0; for (let q = 0; q < len; q++) { while (z[k + 1] < q) k++; d[q] = (q - v[k]) ** 2 + g[v[k]] } for (let q = 0; q < len; q++) f[at + q * step] = d[q] }
  for (let x = 0; x < w; x++) line(x, w, h); for (let y = 0; y < h; y++) line(y * w, 1, w); for (let i = 0; i < f.length; i++) f[i] = Math.sqrt(Math.min(f[i], INF)); return f
}
function blur(a, w, h, r) { const t = new Float32Array(a.length), k = 1 / (2 * r + 1); for (let y = 0; y < h; y++) { let s = 0; for (let x = -r; x < w; x++) { s += (x + r < w ? a[y * w + x + r] : 0) - (x - r - 1 >= 0 ? a[y * w + x - r - 1] : 0); if (x >= 0) t[y * w + x] = s * k } } for (let x = 0; x < w; x++) { let s = 0; for (let y = -r; y < h; y++) { s += (y + r < h ? t[(y + r) * w + x] : 0) - (y - r - 1 >= 0 ? t[(y - r - 1) * w + x] : 0); if (y >= 0) a[y * w + x] = s * k } } return a }
// round: how far in the surface keeps rising (px). Returns ink (colour and cover) and cast (shade, order of laying) as ImageData-like byte arrays
export function relief(mask, w, h, { round, flat = 0, colour, drop = round * .7, ripple = null }) {
  const e = inside(mask, w, h), z = new Float32Array(w * h), ink = new Uint8ClampedArray(w * h * 4), cast = new Uint8ClampedArray(w * h * 4)
  for (let i = 0; i < z.length; i++) { const t = Math.min(1, e[i] / round); z[i] = round * (1 - flat) * Math.sqrt(1 - (1 - t) ** 2) + (ripple ? ripple(i % w, i / w | 0) * t : 0) }
  blur(blur(z, w, h, 1), w, h, 1); const sh = Float32Array.from(mask); blur(blur(sh, w, h, Math.max(1, drop * .4 | 0)), w, h, Math.max(1, drop * .5 | 0)); const ox = Math.round(drop * .55), oy = Math.round(drop * .75)
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = y * w + x, gx = (z[Math.min(i + 1, z.length - 1)] - z[Math.max(0, i - 1)]) / 2, gy = (z[Math.min(i + w, z.length - 1)] - z[Math.max(0, i - w)]) / 2, l = 1 / Math.hypot(gx, gy, 1), n = [-gx * l, -gy * l, l], dot = v => Math.max(0, n[0] * v[0] + n[1] * v[1] + n[2] * v[2]), a = dot(A), light = .42 + .62 * a + .14 * dot(B) + .10 * dot(C), sp = dot(HA) ** 40 * .10
    for (let c = 0; c < 3; c++) ink[i * 4 + c] = 255 * (colour[c] * Math.min(light, 1.06) + sp); ink[i * 4 + 3] = 255 * mask[i]
    const X = x - ox, Y = y - oy, s = X >= 0 && Y >= 0 ? sh[Y * w + X] : 0; cast[i * 4] = 204 * (1 - Math.min(1, s * .75) * .5); cast[i * 4 + 1] = 0; cast[i * 4 + 3] = 255 }
  return { ink, cast }
}
