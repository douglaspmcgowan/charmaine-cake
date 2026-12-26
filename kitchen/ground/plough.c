/* plough.c: a palette knife pushing icing about. Nothing is ever made here: every bit of icing is taken up by the blade at one spot and put down at another.
   h: height of the icing over the board, c: its colour, z: how high the blade should leave the icing at each spot.
   The blade is a straight line. What stands above it is scraped into the roll it pushes along (A: how much, B: its colour, for each bit of the blade).
   Where the icing is lower than the blade, the roll fills it, as long as there is any. What does not fit runs out at the two ends and stays as a ridge. */
#include <math.h>
#include <stdlib.h>
typedef float F;
int WRAP = 0;                                                                                     /* 1: the board joins itself on all four sides (the page tile) */
static F mn(F a, F b) { return a < b ? a : b; }
/* one little step of the blade, from (x0,y0) to (x1,y1). (ax,ay), (bx,by): along the blade before and after. w: half its length. M bits. lift: per bit, how much higher than z. */
double step_blade(F *h, F *c, const F *z, int nx, int ny, double X0, double Y0, double D, double x0, double y0, double x1, double y1, double ax, double ay, double bx, double by, double w, int M, F *A, F *B, const F *lift, double thick, double spill) {
  double dx = x1 - x0, dy = y1 - y0, ds = hypot(dx, dy); if (ds < 1e-9) return 0; double nxx = -by, nyy = bx; if (nxx * dx + nyy * dy < 0) { nxx = -nxx; nyy = -nyy; }
  double mxx = -ay, myy = ax; if (mxx * dx + myy * dy < 0) { mxx = -mxx; myy = -myy; }
  double adv = nxx * dx + nyy * dy, seg = 2 * w / M, cell = D * D, R = w + .16, moved = 0; if (adv < 1e-9) return 0;
  int i0 = (int)floor((mn(x0, x1) - fabs(bx) * R - .02 - X0) / D), i1 = (int)ceil((fmax(x0, x1) + fabs(bx) * R + .02 - X0) / D), j0 = (int)floor((mn(y0, y1) - fabs(by) * R - .02 - Y0) / D), j1 = (int)ceil((fmax(y0, y1) + fabs(by) * R + .02 - Y0) / D);
  if (!WRAP) { if (i0 < 0) i0 = 0; if (j0 < 0) j0 = 0; if (i1 > nx - 1) i1 = nx - 1; if (j1 > ny - 1) j1 = ny - 1; }
  /* what runs out at the ends in this step */
  F out[2] = {0, 0}, oc[2][3]; for (int e = 0; e < 2; e++) { int m = e ? M - 1 : 0, q = e ? -1 : 1; for (int k = 0; k < 3; k++) oc[e][k] = B[3 * m + k]; for (int n = 0; n < 5 && n < M; n++) { int g = m + q * n; F s = A[g] * (F)mn(.5, spill * ds) ; A[g] -= s; out[e] += s * seg; } }
  double lost = 0; double ridge = .055; double per = adv * ridge * 1.77 * .5;                           /* area the ridge covers in one step, for a half bell */
  for (int j = j0; j <= j1; j++) for (int i = i0; i <= i1; i++) {
    double px = X0 + i * D - x0, py = Y0 + j * D - y0, s = px * mxx + py * myy; if (s <= 0 || (px - dx) * nxx + (py - dy) * nyy > 0) continue;
    double u = (px - dx * s / adv) * bx + (py - dy * s / adv) * by; int q = WRAP ? ((j % ny + ny) % ny) * nx + (i % nx + nx) % nx : j * nx + i;
    if (fabs(u) > w) { int e = u > 0; double t = (fabs(u) - w) / ridge; if (t > 2.6 || out[e] <= 0) continue; double add = out[e] / per * exp(-t * t); F a = add / (h[q] + add + 1e-6); a = mn(1, a * 2.); for (int k = 0; k < 3; k++) c[3 * q + k] += (oc[e][k] - c[3 * q + k]) * a; h[q] += add; continue; }
    double f = (u + w) / seg - .5; int m = (int)floor(f); double t = f - m; int m1 = m + 1; if (m < 0) m = 0; if (m1 > M - 1) m1 = M - 1; if (m > M - 1) m = M - 1; if (m1 < 0) m1 = 0;
    double want = z[q] + lift[m] * (1 - t) + lift[m1] * t; F *a = A + (t < .5 ? m : m1), *b = B + 3 * (t < .5 ? m : m1);
    if (h[q] > want) { double take = (h[q] - want) * cell / seg; double k = take / (*a + take + 1e-9); for (int n = 0; n < 3; n++) b[n] += (c[3 * q + n] - b[n]) * k; *a += take; moved += take * seg; h[q] = want; for (int n = 0; n < 3; n++) c[3 * q + n] += (b[n] - c[3 * q + n]) * .55; }
    else { double r = sqrt(*a); double full = 1 - exp(-r / thick); double add = (want - h[q]) * full, most = *a * seg / cell * .6; if (add > most) add = most; double k = add / (h[q] + add + 1e-6); k = mn(1, k * 3); for (int n = 0; n < 3; n++) c[3 * q + n] += (b[n] - c[3 * q + n]) * k; h[q] += add; *a -= add * cell / seg; if (*a < 0) *a = 0; }
  }
  /* the roll evens out along the blade */
  static F *T = 0; static int cap = 0; if (cap < 4 * M) { T = realloc(T, sizeof(F) * 4 * M); cap = 4 * M; }
  double k = mn(.45, .10 * ds / (seg * seg) * .07); int times = 3;
  for (int r = 0; r < times; r++) { for (int m = 0; m < M; m++) { int a = m ? m - 1 : m, b = m < M - 1 ? m + 1 : m; double L = A[a], Q = A[b], S = A[m]; T[m] = S + k * (L + Q - 2 * S) * .5; double tot = S * (1 - k) + k * .5 * (L + Q) + 1e-9; for (int n = 0; n < 3; n++) T[M + 3 * m + n] = (S * (1 - k) * B[3 * m + n] + k * .5 * (L * B[3 * a + n] + Q * B[3 * b + n]) + 1e-9 * B[3 * m + n]) / tot; } for (int m = 0; m < M; m++) A[m] = T[m]; for (int m = 0; m < 3 * M; m++) B[m] = T[M + m]; }
  return moved;
}
