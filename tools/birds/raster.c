// Which triangle is seen in each pixel, for the pictures shape.py and paint.py bake and for quick looks (look.py). cc -O3 -shared -fPIC -fopenmp raster.c -o raster.so
#include <math.h>
#include <stdlib.h>
// xyz: pixels and depth (small is near) with 1/w; uv; f: corners; mask: picture of ms by ms, tested where cut[face] is set
void raster(int nf, const int* f, const float* p, const float* uv, const unsigned char* cut, int ms, const unsigned char* mask, int W, int H, int* id, float* bary, float* z) {
    for (int i = 0; i < W * H; i++) id[i] = -1, z[i] = 1e30f;
    for (int t = 0; t < nf; t++) {
        const float *a = p + 4 * f[3 * t], *b = p + 4 * f[3 * t + 1], *c = p + 4 * f[3 * t + 2]; float A = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]); if (fabsf(A) < 1e-9f || a[3] <= 0 || b[3] <= 0 || c[3] <= 0) continue;
        int x0 = (int)fmaxf(0, floorf(fminf(a[0], fminf(b[0], c[0])))), x1 = (int)fminf(W - 1, ceilf(fmaxf(a[0], fmaxf(b[0], c[0])))), y0 = (int)fmaxf(0, floorf(fminf(a[1], fminf(b[1], c[1])))), y1 = (int)fminf(H - 1, ceilf(fmaxf(a[1], fmaxf(b[1], c[1]))));
        for (int y = y0; y <= y1; y++) for (int x = x0; x <= x1; x++) {
            float X = x + .5f, Y = y + .5f, v = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / A, w = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / A, u = 1 - v - w; if (u < 0 || v < 0 || w < 0) continue;
            float d = u * a[2] + v * b[2] + w * c[2]; int k = y * W + x; if (d >= z[k]) continue; float q = u * a[3] + v * b[3] + w * c[3], U = u * a[3] / q, V = v * b[3] / q, Q = 1 - U - V;      // true to perspective
            if (cut && cut[t]) { const float *i = uv + 2 * f[3 * t], *j = uv + 2 * f[3 * t + 1], *l = uv + 2 * f[3 * t + 2]; int s = (int)((U * i[0] + V * j[0] + Q * l[0]) * ms), r = (int)((U * i[1] + V * j[1] + Q * l[1]) * ms); if (s < 0 || r < 0 || s >= ms || r >= ms || mask[r * ms + s] < 128) continue; }
            z[k] = d; id[k] = t; bary[3 * k] = U; bary[3 * k + 1] = V; bary[3 * k + 2] = Q;
        }
    }
}
// Hairs, one after the other: s holds for each x, y, the way to its tip, how far it bends aside, its half width (all in pixels), its height at root and tip, and four colours from root to tip. col 3 a pixel, hgt and cov 1.
void hairs(int n, const float* s, int W, int H, float* col, float* hgt, float* cov) {
    for (int i = 0; i < n; i++, s += 20) {
        float L = sqrtf(s[2] * s[2] + s[3] * s[3]); if (L < .5f) continue; float nx = -s[3] / L, ny = s[2] / L; int m = (int)(L * 1.6f) + 2;
        for (int k = 0; k <= m; k++) {
            float t = (float)k / m, b = s[4] * 4 * t * (1 - t) * .5f + s[4] * t * t, x = s[0] + s[2] * t + nx * b, y = s[1] + s[3] * t + ny * b, r = s[5] * (1 - t * t * t * .85f) * (t < .12f ? .5f + t * 4 : 1), q = t * 3; int c = q >= 3 ? 2 : (int)q; q -= c; const float *A = s + 8 + 3 * c, *B = A + 3; float h = s[6] + (s[7] - s[6]) * t;
            for (int Y = (int)floorf(y - r - 1); Y <= (int)ceilf(y + r + 1); Y++) for (int X = (int)floorf(x - r - 1); X <= (int)ceilf(x + r + 1); X++) {
                if (X < 0 || Y < 0 || X >= W || Y >= H) continue; float d = fabsf((X - x) * nx + (Y - y) * ny), u = fabsf((X - x) * ny - (Y - y) * nx); if (u > .8f) continue; float a = r + .5f - d; if (a <= 0) continue; if (a > 1) a = 1; a *= r < .5f ? 2 * r : 1; int o = Y * W + X; a *= .8f;
                for (int e = 0; e < 3; e++) col[3 * o + e] += ((A[e] + (B[e] - A[e]) * q) * (.72f + .28f * (1 - d * d / ((r + .5f) * (r + .5f)))) - col[3 * o + e]) * a; hgt[o] += (h - d * .25f - hgt[o]) * a; cov[o] += (1 - cov[o]) * a;
            }
        }
    }
}
