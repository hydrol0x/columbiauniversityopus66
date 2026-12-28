#include "base.h"
#include <cstdarg>
std::function<void(const char*)> say = [](const char* s) { fprintf(stderr, "%s\n", s); };
void tell(const char* f, ...) { char b[600]; va_list l; va_start(l, f); vsnprintf(b, sizeof b, f, l); va_end(l); if (say) say(b); }
static inline int mirror(int i, int n) { if (n == 1) return 0; while (i < 0 || i >= n) i = i < 0 ? -i : 2 * n - 2 - i; return i; }
static inline int wrap(int i, int n) { i %= n; return i < 0 ? i + n : i; }

// ---- blur. Down first (whole rows at a time, which the compiler makes wide), then across on the picture turned over
// eight by eight: more rows at once would push each other out of the cache, as a picture 1024 wide has them exactly 4 KB apart
template<int c> static void turnIn(const float* a, int w, int h, float* o) { const int B = 8; for (int y = 0; y < h; y += B) for (int x = 0; x < w; x += B) { const int xe = std::min(w, x + B), ye = std::min(h, y + B); for (int j = y; j < ye; j++) { const float* p = a + ((size_t)j * w + x) * c; float* q = o + ((size_t)x * h + j) * c; for (int i = x; i < xe; i++, p += c, q += (size_t)h * c) for (int k = 0; k < c; k++) q[k] = p[k]; } } }
static Img turned(const Img& a) {
    Img o(a.h, a.w, a.c); const float* p = a.a.data(); float* q = o.a.data(); switch (a.c) { case 1: turnIn<1>(p, a.w, a.h, q); return o; case 2: turnIn<2>(p, a.w, a.h, q); return o; case 3: turnIn<3>(p, a.w, a.h, q); return o; case 4: turnIn<4>(p, a.w, a.h, q); return o; case 6: turnIn<6>(p, a.w, a.h, q); return o; }
    for (int y = 0; y < a.h; y++) for (int x = 0; x < a.w; x++) for (int k = 0; k < a.c; k++) o.a[((size_t)x * a.h + y) * a.c + k] = a.a[((size_t)y * a.w + x) * a.c + k]; return o;
}
static Img down(const Img& a, const Vec<float>& k, bool round) {
    int r = (int)k.size() / 2; Img o(a.w, a.h, a.c); size_t n = (size_t)a.w * a.c;
    for (int y = 0; y < a.h; y++) { float* q = o.row(y); for (int j = 0; j <= r; j++) { const float* p0 = a.row(round ? wrap(y - j, a.h) : mirror(y - j, a.h)), *p1 = a.row(round ? wrap(y + j, a.h) : mirror(y + j, a.h)); float w = k[r + j]; if (!j) for (size_t i = 0; i < n; i++) q[i] = w * p0[i]; else for (size_t i = 0; i < n; i++) q[i] += w * (p0[i] + p1[i]); } } return o;
}
static Img downBox(const Img& a, double width, bool round) {      // a box of any width: the two outer rows count in part
    int r = (int)((width - 1) / 2); float f = (float)((width - 1) / 2 - r), k = (float)(1 / width); Img o(a.w, a.h, a.c); size_t n = (size_t)a.w * a.c; Vec<double> s(n); auto R = [&](int y) { return a.row(round ? wrap(y, a.h) : mirror(y, a.h)); };
    for (int j = -r; j <= r; j++) { const float* p = R(j); for (size_t i = 0; i < n; i++) s[i] += p[i]; }
    for (int y = 0; y < a.h; y++) { float* q = o.row(y); const float *p0 = R(y - r - 1), *p1 = R(y + r + 1), *out = R(y - r); for (size_t i = 0; i < n; i++) q[i] = (float)((s[i] + f * (p0[i] + p1[i])) * k); for (size_t i = 0; i < n; i++) s[i] += (double)p1[i] - out[i]; } return o;
}
static Img bell(const Img& a, double s, bool round) {      // round: across only the picture goes on at its other side
    if (s <= 0) return a;
    if (s <= 3.2) { int r = std::max(1, (int)std::lround(s * 4)); Vec<float> k(2 * r + 1); double t = 0; for (int i = -r; i <= r; i++) t += k[i + r] = (float)std::exp(-.5 * i * i / (s * s)); for (float& v : k) v /= (float)t; return turned(down(turned(down(a, k, false)), k, round)); }
    double w = std::sqrt(12 * s * s / 4 + 1); Img o = a; for (int i = 0; i < 4; i++) o = downBox(o, w, false); o = turned(o); for (int i = 0; i < 4; i++) o = downBox(o, w, round); return turned(o);
}
Img gauss(const Img& a, double s) { return bell(a, s, false); }
Img gaussWrap(const Img& a, double s) { return bell(a, s, true); }
Img box(const Img& a, int n) { return turned(downBox(turned(downBox(a, n, false)), n, false)); }

// ---- least and most: van Herk, two rows of running values
template<bool MOST> static Img rowsOf(const Img& a, int k) {      // down, k rows; the middle one is row k / 2
    if (k <= 1) return a; int r0 = k / 2, h = a.h; size_t n = (size_t)a.w * a.c; const float E = MOST ? -1e30f : 1e30f; auto f = [](float x, float y) { return MOST ? (x > y ? x : y) : (x < y ? x : y); }; int H = h + k + k; Vec<float> none(n, E), F(n * H), B(n * H); auto src = [&](int i) { i -= r0; return i >= 0 && i < h ? a.row(i) : none.data(); };
    for (int i = 0; i < H; i++) { const float* p = src(i); float* q = &F[n * i]; if (i % k == 0) memcpy(q, p, n * 4); else { const float* l = q - n; for (size_t j = 0; j < n; j++) q[j] = f(l[j], p[j]); } }
    for (int i = H - 1; i >= 0; i--) { const float* p = src(i); float* q = &B[n * i]; if (i % k == k - 1 || i == H - 1) memcpy(q, p, n * 4); else { const float* l = q + n; for (size_t j = 0; j < n; j++) q[j] = f(l[j], p[j]); } }
    Img o(a.w, a.h, a.c); for (int y = 0; y < h; y++) { const float *p = &B[n * y], *q = &F[n * (y + k - 1)]; float* t = o.row(y); for (size_t j = 0; j < n; j++) t[j] = f(p[j], q[j]); } return o;
}
Img erode(const Img& a, int w, int h) { return turned(rowsOf<false>(turned(rowsOf<false>(a, h)), w)); }
Img dilate(const Img& a, int w, int h) { return turned(rowsOf<true>(turned(rowsOf<true>(a, h)), w)); }
template<bool MOST> static Img disc(const Img& a, int r) {      // a disc out of three rectangles and a square on its point would be rough: rows of it, each width once
    if (r < 1) return a; Img t = turned(a), o = a; Vec<int> half(r + 1); for (int d = 0; d <= r; d++) half[d] = (int)std::lround(std::sqrt((double)r * r - d * d)); int last = -1; Img w; size_t n = (size_t)a.w * a.c;
    for (int d = r; d >= 0; d--) { if (half[d] != last) { w = turned(rowsOf<MOST>(t, 2 * half[d] + 1)); last = half[d]; } for (int s = -1; s <= 1; s += 2) { if (!d && s > 0) break; for (int y = 0; y < a.h; y++) { int j = y + s * d; if (j < 0 || j >= a.h) continue; const float* p = w.row(j); float* q = o.row(y); for (size_t i = 0; i < n; i++) q[i] = MOST ? std::max(q[i], p[i]) : std::min(q[i], p[i]); } } } return o;
}
Img erodeRound(const Img& a, int r) { return disc<false>(a, r); }
Img dilateRound(const Img& a, int r) { return disc<true>(a, r); }

Img distance(const Img& a, float thr) {      // Felzenszwalb and Huttenlocher 2012
    const double F = 1e12; int w = a.w, h = a.h, m = std::max(w, h); Vec<double> g((size_t)w * h), f(m), d(m), z(m + 1); Vec<int> v(m);
    auto one = [&](int n) { int k = 0; v[0] = 0; z[0] = -F; z[1] = F; for (int q = 1; q < n; q++) { double s; while ((s = ((f[q] + (double)q * q) - (f[v[k]] + (double)v[k] * v[k])) / (2. * q - 2 * v[k])) <= z[k]) k--; k++; v[k] = q; z[k] = s; z[k + 1] = F; } k = 0; for (int q = 0; q < n; q++) { while (z[k + 1] < q) k++; d[q] = (double)(q - v[k]) * (q - v[k]) + f[v[k]]; } };
    for (int x = 0; x < w; x++) { for (int y = 0; y < h; y++) f[y] = a.at(x, y) > thr ? 1e9 : 0; one(h); for (int y = 0; y < h; y++) g[(size_t)y * w + x] = d[y]; }
    Img o(w, h); for (int y = 0; y < h; y++) { for (int x = 0; x < w; x++) f[x] = g[(size_t)y * w + x]; one(w); for (int x = 0; x < w; x++) o.at(x, y) = (float)std::sqrt(d[x]); } return o;
}
static Img resizeDown(const Img& a, int h) {      // rows
    Img o(a.w, h, a.c); size_t n = (size_t)a.w * a.c; double k = (double)a.h / h;
    for (int y = 0; y < h; y++) { float* q = o.row(y); if (k > 1) { double y0 = y * k, y1 = (y + 1) * k; for (int j = (int)y0; j < std::min<double>(a.h, std::ceil(y1 - 1e-9)); j++) { float w = (float)((std::min<double>(j + 1, y1) - std::max<double>(j, y0)) / k); const float* p = a.row(j); for (size_t i = 0; i < n; i++) q[i] += w * p[i]; } }
        else { double v = clamp((y + .5) * k - .5, 0., a.h - 1.); int j = (int)v; float f = (float)(v - j); const float *p = a.row(j), *r = a.row(std::min(a.h - 1, j + 1)); for (size_t i = 0; i < n; i++) q[i] = p[i] * (1 - f) + r[i] * f; } } return o;
}
Img resize(const Img& a, int w, int h) { return turned(resizeDown(turned(resizeDown(a, h)), w)); }

static Vec<double> hullOf(const double* xy, int n) { Vec<std::pair<double, double>> p; for (int i = 0; i < n; i++) p.push_back({xy[2 * i], xy[2 * i + 1]}); std::sort(p.begin(), p.end()); Vec<std::pair<double, double>> h(2 * n + 1); int k = 0; auto cr = [](auto& o, auto& a, auto& b) { return (a.first - o.first) * (b.second - o.second) - (a.second - o.second) * (b.first - o.first); }; for (int i = 0; i < n; i++) { while (k >= 2 && cr(h[k - 2], h[k - 1], p[i]) <= 0) k--; h[k++] = p[i]; } for (int i = n - 2, t = k + 1; i >= 0; i--) { while (k >= t && cr(h[k - 2], h[k - 1], p[i]) <= 0) k--; h[k++] = p[i]; } Vec<double> o; for (int i = 0; i < k - 1; i++) { o.push_back(h[i].first); o.push_back(h[i].second); } return o; }
Img polygon(int w, int h, const double* xy, int n, bool hull) {
    Img o(w, h); Vec<double> q; if (hull) { q = hullOf(xy, n); xy = q.data(); n = (int)q.size() / 2; } if (n < 3) return o; double lo = 1e9, hi = -1e9; for (int i = 0; i < n; i++) lo = std::min(lo, xy[2 * i + 1]), hi = std::max(hi, xy[2 * i + 1]); const int S = 5; Vec<double> x;
    for (int y = std::max(0, (int)std::floor(lo)); y <= std::min(h - 1, (int)std::floor(hi)); y++) for (int s = 0; s < S; s++) { double Y = y + (s + .5) / S; x.clear(); for (int i = 0, j = n - 1; i < n; j = i++) { double a = xy[2 * i + 1], b = xy[2 * j + 1]; if ((a > Y) != (b > Y)) x.push_back(xy[2 * i] + (Y - a) / (b - a) * (xy[2 * j] - xy[2 * i])); } std::sort(x.begin(), x.end()); float* r = o.row(y);
        for (size_t k = 0; k + 1 < x.size(); k += 2) { double a = clamp(x[k], 0., (double)w), b = clamp(x[k + 1], 0., (double)w); if (b <= a) continue; int i0 = (int)a, i1 = std::min(w - 1, (int)b); for (int i = i0; i <= i1; i++) r[i] += (float)((std::min(b, i + 1.) - std::max<double>(a, i)) / S); } }
    for (float& v : o.a) v = std::min(v, 1.f); return o;
}
Img push(const Img& x, const Img& w, int levels) {
    Vec<Img> X, W; { Img a = x; for (size_t i = 0; i < a.n(); i++) for (int k = 0; k < a.c; k++) a.a[i * a.c + k] *= w.a[i]; X.push_back(a); W.push_back(w); } auto half = [](const Img& a) { static const Vec<float> k = {1 / 16.f, 4 / 16.f, 6 / 16.f, 4 / 16.f, 1 / 16.f}; Img b = turned(down(turned(down(a, k, false)), k, false)); Img o((a.w + 1) / 2, (a.h + 1) / 2, a.c); for (int y = 0; y < o.h; y++) for (int i = 0; i < o.w; i++) for (int c = 0; c < a.c; c++) o.at(i, y, c) = b.at(i * 2, y * 2, c); return o; };
    for (int l = 0; l < levels && std::min(W.back().w, W.back().h) >= 4; l++) { X.push_back(half(X.back())); W.push_back(half(W.back())); }
    Img o = X.back(); for (size_t i = 0; i < o.n(); i++) for (int k = 0; k < o.c; k++) o.a[i * o.c + k] /= std::max(W.back().a[i], 1e-6f);
    for (int l = (int)X.size() - 2; l >= 0; l--) { const Img &a = X[l], &b = W[l]; Img u = gauss(resize(o, a.w, a.h), 1.); for (size_t i = 0; i < a.n(); i++) { float q = clamp(b.a[i], 0.f, 1.f), d = 1 / std::max(b.a[i], 1e-6f); for (int k = 0; k < a.c; k++) u.a[i * a.c + k] = a.a[i * a.c + k] * d * q + u.a[i * a.c + k] * (1 - q); } o = std::move(u); } return o;
}
Img sobel(const Img& a, int dx, int dy) { Img o(a.w, a.h, a.c); for (int y = 0; y < a.h; y++) { const float *p = a.row(mirror(y - 1, a.h)), *q = a.row(y), *r = a.row(mirror(y + 1, a.h)); for (int x = 0; x < a.w; x++) { int l = mirror(x - 1, a.w) * a.c, m = x * a.c, n = mirror(x + 1, a.w) * a.c; for (int k = 0; k < a.c; k++) o.at(x, y, k) = dx ? p[n + k] - p[l + k] + 2 * (q[n + k] - q[l + k]) + r[n + k] - r[l + k] : r[l + k] - p[l + k] + 2 * (r[m + k] - p[m + k]) + r[n + k] - p[n + k]; } } return o; }
int blobs(const Img& a, float thr, Vec<int>& L, Vec<int>& area) { int w = a.w, h = a.h, n = 0; L.assign(a.n(), 0); area.assign(1, 0); Vec<int> st; for (int i = 0; i < w * h; i++) { if (L[i] || !(a.a[i] > thr)) continue; L[i] = ++n; area.push_back(0); st.push_back(i); while (!st.empty()) { int k = st.back(); st.pop_back(); area[n]++; int x = k % w, y = k / w; for (int v = -1; v <= 1; v++) for (int u = -1; u <= 1; u++) { int X = x + u, Y = y + v; if (X < 0 || Y < 0 || X >= w || Y >= h) continue; int q = Y * w + X; if (!L[q] && a.a[q] > thr) { L[q] = n; st.push_back(q); } } } } return n; }
Img guided(const Img& I, const Img& p, int r, float eps) { Img Ip = I, II = I; for (size_t i = 0; i < I.n(); i++) { Ip.a[i] *= p.a[i]; II.a[i] *= I.a[i]; } Img mI = box(I, r), mp = box(p, r), mIp = box(Ip, r), mII = box(II, r); for (size_t i = 0; i < I.n(); i++) { float k = (mIp.a[i] - mI.a[i] * mp.a[i]) / (mII.a[i] - mI.a[i] * mI.a[i] + eps); mII.a[i] = k; mIp.a[i] = mp.a[i] - k * mI.a[i]; } Img A = box(mII, r), B = box(mIp, r); for (size_t i = 0; i < I.n(); i++) A.a[i] = A.a[i] * I.a[i] + B.a[i]; return A; }

void sample(const Img& a, double u, double v, float* out) {
    u = u == u ? clamp(u - .5, 0., a.w - 1.) : 0; v = v == v ? clamp(v - .5, 0., a.h - 1.) : 0; int x = (int)u, y = (int)v, x1 = std::min(a.w - 1, x + 1), y1 = std::min(a.h - 1, y + 1); float f = (float)(u - x), g = (float)(v - y); const float *p = a.row(y), *q = a.row(y1); for (int k = 0; k < a.c; k++) out[k] = (p[x * a.c + k] * (1 - f) + p[x1 * a.c + k] * f) * (1 - g) + (q[x * a.c + k] * (1 - f) + q[x1 * a.c + k] * f) * g;
}
float sample(const Img& a, double u, double v, int k) { u = u == u ? clamp(u - .5, 0., a.w - 1.) : 0; v = v == v ? clamp(v - .5, 0., a.h - 1.) : 0; int x = (int)u, y = (int)v, x1 = std::min(a.w - 1, x + 1), y1 = std::min(a.h - 1, y + 1); float f = (float)(u - x), g = (float)(v - y); return (a.at(x, y, k) * (1 - f) + a.at(x1, y, k) * f) * (1 - g) + (a.at(x, y1, k) * (1 - f) + a.at(x1, y1, k) * f) * g; }
void sampleCubic(const Img& a, double u, double v, float* out) {      // a = -.75, as OpenCV has it
    u = clamp(u - .5, -1., (double)a.w); v = clamp(v - .5, -1., (double)a.h); int x = (int)std::floor(u), y = (int)std::floor(v); auto w = [](double t, float* k) { const double A = -.75; k[0] = (float)(((A * (t + 1) - 5 * A) * (t + 1) + 8 * A) * (t + 1) - 4 * A); k[1] = (float)(((A + 2) * t - (A + 3)) * t * t + 1); k[2] = (float)(((A + 2) * (1 - t) - (A + 3)) * (1 - t) * (1 - t) + 1); k[3] = 1 - k[0] - k[1] - k[2]; }; float kx[4], ky[4]; w(u - x, kx); w(v - y, ky); for (int k = 0; k < a.c; k++) out[k] = 0;
    for (int j = 0; j < 4; j++) { const float* p = a.row(clamp(y + j - 1, 0, a.h - 1)); for (int i = 0; i < 4; i++) { const float* q = p + clamp(x + i - 1, 0, a.w - 1) * a.c; float t = kx[i] * ky[j]; for (int k = 0; k < a.c; k++) out[k] += t * q[k]; } }
}
Img srgbToLinear(const u8* s, int w, int h, int step) { static float L[256]; static bool made = false; if (!made) { for (int i = 0; i < 256; i++) L[i] = toLinear(i / 255.f); made = true; } Img o(w, h, 3); for (size_t i = 0; i < o.n(); i++) for (int k = 0; k < 3; k++) o.a[i * 3 + k] = L[s[i * step + k]]; return o; }

// ---- sums
bool solveSym(Mat& A, Mat& b) {      // Cholesky, rows at a time
    int n = A.r, m = b.c; for (int j = 0; j < n; j++) { double* J = A[j]; double d = J[j]; for (int k = 0; k < j; k++) d -= J[k] * J[k]; if (!(d > 0)) return false; d = J[j] = std::sqrt(d); double e = 1 / d; for (int i = j + 1; i < n; i++) { double* I = A[i]; double s = I[j]; int k = 0; double s0 = 0, s1 = 0, s2 = 0, s3 = 0; for (; k + 3 < j; k += 4) { s0 += I[k] * J[k]; s1 += I[k + 1] * J[k + 1]; s2 += I[k + 2] * J[k + 2]; s3 += I[k + 3] * J[k + 3]; } for (; k < j; k++) s0 += I[k] * J[k]; I[j] = (s - (s0 + s1 + s2 + s3)) * e; } }
    for (int i = 0; i < n; i++) { double* B = b[i]; const double* I = A[i]; for (int k = 0; k < i; k++) { const double* K = b[k]; double f = I[k]; for (int c = 0; c < m; c++) B[c] -= f * K[c]; } double e = 1 / I[i]; for (int c = 0; c < m; c++) B[c] *= e; }
    for (int i = n - 1; i >= 0; i--) { double* B = b[i]; double e = 1 / A[i][i]; for (int c = 0; c < m; c++) B[c] *= e; for (int k = 0; k < i; k++) { double f = A[i][k]; double* K = b[k]; for (int c = 0; c < m; c++) K[c] -= f * B[c]; } } return true;
}
void svd3(const double A[3][3], M3& U, V3& s, M3& V) {      // Jacobi on A^T A
    double B[3][3]; for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) { B[i][j] = 0; for (int k = 0; k < 3; k++) B[i][j] += A[k][i] * A[k][j]; } double W[3][3] = {{1, 0, 0}, {0, 1, 0}, {0, 0, 1}};
    for (int t = 0; t < 60; t++) for (int p = 0; p < 2; p++) for (int q = p + 1; q < 3; q++) { if (std::abs(B[p][q]) < 1e-300) continue; double th = (B[q][q] - B[p][p]) / (2 * B[p][q]), tt = (th >= 0 ? 1 : -1) / (std::abs(th) + std::sqrt(th * th + 1)), c = 1 / std::sqrt(tt * tt + 1), n = tt * c; for (int k = 0; k < 3; k++) { double x = B[k][p], y = B[k][q]; B[k][p] = c * x - n * y; B[k][q] = n * x + c * y; } for (int k = 0; k < 3; k++) { double x = B[p][k], y = B[q][k]; B[p][k] = c * x - n * y; B[q][k] = n * x + c * y; } for (int k = 0; k < 3; k++) { double x = W[k][p], y = W[k][q]; W[k][p] = c * x - n * y; W[k][q] = n * x + c * y; } }
    int o[3] = {0, 1, 2}; std::sort(o, o + 3, [&](int a, int b) { return B[a][a] > B[b][b]; }); V3 u[3]; for (int k = 0; k < 3; k++) { s[k] = std::sqrt(std::max(0., B[o[k]][o[k]])); for (int i = 0; i < 3; i++) { V.r[i][k] = W[i][o[k]]; } for (int i = 0; i < 3; i++) { double v = 0; for (int j = 0; j < 3; j++) v += A[i][j] * W[j][o[k]]; u[k][i] = s[k] > 1e-300 ? v / s[k] : 0; } } if (s[2] < 1e-12 * s[0]) u[2] = cross(u[0], u[1]); for (int k = 0; k < 3; k++) for (int i = 0; i < 3; i++) U.r[i][k] = u[k][i];
}
void Near::make(const Places& P, double c) {
    p = &P; cell = c; if (P.empty()) return; V3 hi = lo = P[0]; for (V3 q : P) for (int k = 0; k < 3; k++) lo[k] = std::min(lo[k], q[k]), hi[k] = std::max(hi[k], q[k]); while (((hi.x - lo.x) / cell + 1) * ((hi.y - lo.y) / cell + 1) * ((hi.z - lo.z) / cell + 1) > 4e6) cell *= 1.3; nx = (int)((hi.x - lo.x) / cell) + 1; ny = (int)((hi.y - lo.y) / cell) + 1; nz = (int)((hi.z - lo.z) / cell) + 1; start.assign((size_t)nx * ny * nz + 1, 0); item.resize(P.size()); auto at = [&](V3 q) { return ((int)((q.z - lo.z) / cell) * ny + (int)((q.y - lo.y) / cell)) * nx + (int)((q.x - lo.x) / cell); };
    for (V3 q : P) start[at(q) + 1]++; for (size_t i = 1; i < start.size(); i++) start[i] += start[i - 1]; Vec<int> f(start.begin(), start.end() - 1); for (size_t i = 0; i < P.size(); i++) item[f[at(P[i])]++] = (int)i;
}
int Near::find(V3 q, int k, int* idx, double* dist, double most) const {
    if (!p || p->empty()) return 0; int n = 0; int c[3] = {(int)std::floor((q.x - lo.x) / cell), (int)std::floor((q.y - lo.y) / cell), (int)std::floor((q.z - lo.z) / cell)}, N[3] = {nx, ny, nz}; int far = 0, r0 = 0; for (int a = 0; a < 3; a++) { far = std::max({far, std::abs(c[a]), std::abs(N[a] - 1 - c[a])}); r0 = std::max({r0, -c[a], c[a] - N[a] + 1}); }
    for (int r = r0; r <= far; r++) { double least = (r - 1) * cell; if (least > most || n == k && least > dist[n - 1]) break;
        for (int z = std::max(0, c[2] - r); z <= std::min(nz - 1, c[2] + r); z++) for (int y = std::max(0, c[1] - r); y <= std::min(ny - 1, c[1] + r); y++) { bool edge = std::abs(z - c[2]) == r || std::abs(y - c[1]) == r; for (int x = edge ? std::max(0, c[0] - r) : c[0] - r; x <= std::min(nx - 1, c[0] + r); x += edge ? 1 : 2 * r) { if (x < 0) { if (!r) break; continue; } int g = (z * ny + y) * nx + x; for (int i = start[g]; i < start[g + 1]; i++) { double d = len((*p)[item[i]] - q); if (d > most || n == k && d >= dist[n - 1]) continue; int j = n < k ? n++ : k - 1; while (j > 0 && dist[j - 1] > d) { dist[j] = dist[j - 1]; idx[j] = idx[j - 1]; j--; } dist[j] = d; idx[j] = item[i]; } if (!edge && !r) break; } } }
    return n;
}
