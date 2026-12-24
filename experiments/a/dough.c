/* dough.c: a heavy soft sheet as a grid of points (small-step position-based dynamics). Built and driven by dough.py. */
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef float f;
/* n constraints families: step (di,dj), rest length array L[k] (one value per point that owns the pair), stiffness ks (0..1), and ks when shorter than rest */
typedef struct { int ny, nx, nf; const int *di, *dj; const f *L; const f *ks, *kc;   /* distance pairs */
  int nb; const int *bs; const f *kb;                                               /* straightness of triples at spacing bs */
  int fy, fx; f x0, y0, fd; const f *floor; f half, mu, stick;                       /* what it lies on */
  int cyl; f cy, cz, cr, cvy, cw, skew;                                                    /* pin along x: centre, radius, speed, spin */
  f g, dt, drag, visc, self; int collide; } P;
static inline f flo(const P *p, f x, f y, f *gx, f *gy) {
  f u = (x - p->x0) / p->fd, v = (y - p->y0) / p->fd; if (!(u >= 0)) u = 0; if (!(v >= 0)) v = 0; if (u > p->fx - 1.001f) u = p->fx - 1.001f; if (v > p->fy - 1.001f) v = p->fy - 1.001f;
  int i = (int)u, j = (int)v; u -= i; v -= j; const f *q = p->floor + j * p->fx + i; f a = q[0], b = q[1], c = q[p->fx], d = q[p->fx + 1];
  *gx = ((b - a) * (1 - v) + (d - c) * v) / p->fd; *gy = ((c - a) * (1 - u) + (d - b) * u) / p->fd; return (a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v; }
/* x, v: ny*nx*3.  goal: ny*nx*3, pull: ny*nx per-second rate for being led to goal. hold: 1 where the point is exactly at goal */
void run(const P *p, f *x, f *v, const f *goal, const f *pull, const unsigned char *hold, int steps) {
  int n = p->ny * p->nx, nx = p->nx, ny = p->ny; f *o = malloc(n * 12), *t = malloc(n * 12); f dt = p->dt; int *head = 0, *next = malloc(n * 4); int HN = 1 << 16; head = malloc(HN * 4);
  for (int s = 0; s < steps; s++) {
    if (p->visc > 0) { memcpy(t, v, n * 12);
      for (int i = 1; i < ny - 1; i++) for (int j = 1; j < nx - 1; j++) for (int c = 0; c < 3; c++) { int k = (i * nx + j) * 3 + c; v[k] += p->visc * ((t[k - 3] + t[k + 3] + t[k - 3 * nx] + t[k + 3 * nx]) * .25f - t[k]); } }
    f dk = expf(-p->drag * dt);
    for (int k = 0; k < n; k++) { f *a = x + 3 * k, *b = v + 3 * k, *q = o + 3 * k; memcpy(q, a, 12); b[2] -= p->g * dt; for (int c = 0; c < 3; c++) { b[c] *= dk; a[c] += b[c] * dt; }
      if (hold && hold[k]) memcpy(a, goal + 3 * k, 12); else if (pull && pull[k] > 0) { f w = 1 - expf(-pull[k] * dt); for (int c = 0; c < 3; c++) a[c] += w * (goal[3 * k + c] - a[c]); } }
#define W(k) ((hold && hold[k]) ? 0.f : 1.f)
    for (int b = 0; b < p->nb; b++) for (int dir = 0; dir < 2; dir++) { int st = p->bs[b], off = dir ? st * nx : st; f kb = p->kb[b] * .25f;
      for (int i = dir ? st : 0; i < (dir ? ny - st : ny); i++) for (int j = dir ? 0 : st; j < (dir ? nx : nx - st); j++) { int m = i * nx + j; f wm = W(m), wa = W(m - off), wb = W(m + off);
        for (int c = 0; c < 3; c++) { f d = x[3 * m + c] - .5f * (x[3 * (m - off) + c] + x[3 * (m + off) + c]); x[3 * m + c] -= 2 * kb * d * wm; x[3 * (m - off) + c] += kb * d * wa; x[3 * (m + off) + c] += kb * d * wb; } } }
    for (int q = 0; q < p->nf; q++) { int di = p->di[q], dj = p->dj[q]; const f *L = p->L + (size_t)q * n; int rev = s & 1;
      int j0 = dj < 0 ? -dj : 0, j1 = dj > 0 ? nx - dj : nx;
      for (int ii = 0; ii < ny - di; ii++) { int i = rev ? ny - di - 1 - ii : ii; for (int jj = j0; jj < j1; jj++) { int j = rev ? j0 + j1 - 1 - jj : jj; int a = i * nx + j, b = a + di * nx + dj; f dx = x[3 * b] - x[3 * a], dy = x[3 * b + 1] - x[3 * a + 1], dz = x[3 * b + 2] - x[3 * a + 2], l = sqrtf(dx * dx + dy * dy + dz * dz) + 1e-9f, r = L[a];
          f wa = W(a), wb = W(b), ws = wa + wb; if (ws == 0) continue; f e = (l - r) / l * (l > r ? p->ks[q] : p->kc[q]) / ws; dx *= e; dy *= e; dz *= e; wa *= 1; x[3 * a] += dx * wa; x[3 * a + 1] += dy * wa; x[3 * a + 2] += dz * wa; x[3 * b] -= dx * wb; x[3 * b + 1] -= dy * wb; x[3 * b + 2] -= dz * wb; } } }
    for (int k = 0; k < 3 * n; k++) { f d = x[k] - o[k]; if (!(d < .05f)) d = d >= .05f ? .05f : 0; if (!(d > -.05f)) d = -.05f; x[k] = (hold && hold[k / 3]) ? goal[k] : o[k] + d; }   /* nothing moves faster than a hand could throw it */
    if (p->collide && s % 2 == 0) { f m = p->self, im = 1 / m; memset(head, -1, HN * 4);                      /* keeps folds from passing through each other */
      #define HS(a, b, c) (((unsigned)((a) * 73856093) ^ (unsigned)((b) * 19349663) ^ (unsigned)((c) * 83492791)) & (HN - 1))
      for (int k = 0; k < n; k++) { int a = floorf(x[3 * k] * im), b = floorf(x[3 * k + 1] * im), c = floorf(x[3 * k + 2] * im); f *xk = x + 3 * k; int ki = k / nx, kj = k % nx;
        for (int da = -1; da < 2; da++) for (int db = -1; db < 2; db++) for (int dc = -1; dc < 2; dc++) for (int u = head[HS(a + da, b + db, c + dc)]; u >= 0; u = next[u]) {
          f *xu = x + 3 * u; f dx = xk[0] - xu[0], dy = xk[1] - xu[1], dz = xk[2] - xu[2], l2 = dx * dx + dy * dy + dz * dz; if (l2 >= m * m || l2 < 1e-12f) continue; int ei = abs(ki - u / nx), ej = abs(kj - u % nx); if (ei * ei + ej * ej < 30) continue;
          f l = sqrtf(l2), e = .5f * (m - l) / l * .5f; if (!(hold && hold[k])) { xk[0] += dx * e; xk[1] += dy * e; xk[2] += dz * e; } if (!(hold && hold[u])) { xu[0] -= dx * e; xu[1] -= dy * e; xu[2] -= dz * e; } }
        int h = HS(a, b, c); next[k] = head[h]; head[h] = k; } }
    for (int k = 0; k < n; k++) { if (hold && hold[k]) continue; f *a = x + 3 * k, *q = o + 3 * k, gx, gy;
      if (p->cyl) { f dy = a[1] - p->cy - p->skew * a[0], dz = a[2] - p->cz, l = sqrtf(dy * dy + dz * dz), R = p->cr + p->half; if (l < R && l > 1e-6f) { a[1] += dy / l * (R - l); a[2] += dz / l * (R - l); f vy = (p->cvy - p->cw * dz) * dt, vz = p->cw * dy * dt; q[1] += .5f * ((a[1] - vy) - q[1]); q[2] += .5f * ((a[2] - vz) - q[2]); } }
      f z = flo(p, a[0], a[1], &gx, &gy) + p->half, d = z - a[2];
      if (d > 0) { f l2 = 1 + gx * gx + gy * gy, e = d / l2, il = 1 / sqrtf(l2); a[0] -= gx * e; a[1] -= gy * e; a[2] += e; f N = d * il; f nx_ = -gx * il, ny_ = -gy * il, nz_ = il;
        f mx = a[0] - q[0], my = a[1] - q[1], mz = a[2] - q[2], dn = mx * nx_ + my * ny_ + mz * nz_; mx -= dn * nx_; my -= dn * ny_; mz -= dn * nz_; f mm = sqrtf(mx * mx + my * my + mz * mz) + 1e-12f, fr = (p->mu * N + p->stick * dt) / mm; if (fr > 1) fr = 1; a[0] -= mx * fr; a[1] -= my * fr; a[2] -= mz * fr; if (dn < 0) for (int c = 0; c < 3; c++) q[c] += dn * (c == 0 ? nx_ : c == 1 ? ny_ : nz_); } }
    for (int k = 0; k < 3 * n; k++) { f d = x[k] - o[k]; if (!(d < .05f)) d = d >= .05f ? .05f : 0; if (!(d > -.05f)) d = -.05f; x[k] = (hold && hold[k / 3]) ? goal[k] : o[k] + d; }   
    f idt = 1 / dt; for (int k = 0; k < 3 * n; k++) v[k] = (x[k] - o[k]) * idt; }
  free(o); free(t); free(next); free(head); }
/* A lump that is pressed: height H on a grid, closed at the sides, so no dough is lost. ceil: how low the palm holds it (big where there is no palm). G: how much the dough round the hands gives, which moves it from where there is too much (over T) to where there is too little. vx, vy: how fast the palm drags what it touches. */
void flow(int ny, int nx, f dx, f *H, const f *ceil, const f *vx, const f *vy, const f *G, const f *T, f K, f tau, f cap, f seconds, f dt) {
  int n = ny * nx, steps = (int)(seconds / dt + .5f); f *p = malloc(n * 4), *fx = calloc(n, 4), *fy = calloc(n, 4); f c = dt / dx;
  for (int s = 0; s < steps; s++) {
    for (int k = 0; k < n; k++) { f o = H[k] - ceil[k]; p[k] = o > 0 ? K * o : 0; }
    for (int i = 0; i < ny; i++) for (int j = 0; j < nx - 1; j++) { int a = i * nx + j, b = a + 1; f d = (p[a] - p[b] + .5f * (G[a] + G[b]) * (H[a] - T[a] - H[b] + T[b])) / dx, up = d > 0 ? H[a] : H[b], m = up < cap ? up : cap, y = tau / (m + .02f); d = d > y ? d - y : d < -y ? d + y : 0; f v = .5f * (vx[a] + vx[b]); fx[a] = m * d + v * (v > 0 ? H[a] : H[b]); }
    for (int i = 0; i < ny - 1; i++) for (int j = 0; j < nx; j++) { int a = i * nx + j, b = a + nx; f d = (p[a] - p[b] + .5f * (G[a] + G[b]) * (H[a] - T[a] - H[b] + T[b])) / dx, up = d > 0 ? H[a] : H[b], m = up < cap ? up : cap, y = tau / (m + .02f); d = d > y ? d - y : d < -y ? d + y : 0; f v = .5f * (vy[a] + vy[b]); fy[a] = m * d + v * (v > 0 ? H[a] : H[b]); }
    for (int i = 0; i < ny; i++) for (int j = 0; j < nx; j++) { int a = i * nx + j; f q = 0; if (j < nx - 1) q -= fx[a]; if (j) q += fx[a - 1]; if (i < ny - 1) q -= fy[a]; if (i) q += fy[a - nx]; H[a] += q * c; } }
  free(p); free(fx); free(fy); }
