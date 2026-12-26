// Numbers, pictures and small sums for the maker of heads (docs/OWNHEADS.md). No library but the standard one: the same files are built for the browser (Emscripten) and for this machine (tests).
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <functional>
#include <string>
#include <vector>
typedef uint8_t u8; typedef uint16_t u16; typedef uint32_t u32;
template<class T> using Vec = std::vector<T>;
const double PI = 3.14159265358979323846; const float NaN = NAN;
inline double rad(double d) { return d * PI / 180; }
template<class T> inline T clamp(T x, T a, T b) { return x < a ? a : x > b ? b : x; }
inline double smooth(double a, double b, double x) { double t = clamp((x - a) / (b - a), 0., 1.); return t * t * (3 - 2 * t); }      // a may lie above b
inline double mix(double a, double b, double t) { return a + (b - a) * t; }

// ---- space
struct V3 {
    double x = 0, y = 0, z = 0; V3() {} V3(double a, double b, double c) : x(a), y(b), z(c) {}
    V3 operator+(V3 o) const { return {x + o.x, y + o.y, z + o.z}; } V3 operator-(V3 o) const { return {x - o.x, y - o.y, z - o.z}; } V3 operator*(double k) const { return {x * k, y * k, z * k}; } V3 operator*(V3 o) const { return {x * o.x, y * o.y, z * o.z}; } V3 operator-() const { return {-x, -y, -z}; }
    V3& operator+=(V3 o) { x += o.x; y += o.y; z += o.z; return *this; } V3& operator-=(V3 o) { x -= o.x; y -= o.y; z -= o.z; return *this; } V3& operator*=(double k) { x *= k; y *= k; z *= k; return *this; }
    double& operator[](int i) { return (&x)[i]; } double operator[](int i) const { return (&x)[i]; }
};
inline double dot(V3 a, V3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; } inline V3 cross(V3 a, V3 b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
inline double len(V3 a) { return std::sqrt(dot(a, a)); } inline V3 unit(V3 a) { double l = len(a); return l > 1e-15 ? a * (1 / l) : a; } inline V3 mix(V3 a, V3 b, double t) { return a + (b - a) * t; }
struct M3 { V3 r[3] = {{1, 0, 0}, {0, 1, 0}, {0, 0, 1}}; V3 operator*(V3 v) const { return {dot(r[0], v), dot(r[1], v), dot(r[2], v)}; } V3 back(V3 v) const { return r[0] * v.x + r[1] * v.y + r[2] * v.z; } /* turned the other way */ M3 operator*(const M3& o) const { M3 q; for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) q.r[i][j] = r[i].x * o.r[0][j] + r[i].y * o.r[1][j] + r[i].z * o.r[2][j]; return q; } };
typedef Vec<V3> Places;

// ---- pictures: rows of pixels, c numbers each
struct Img {
    int w = 0, h = 0, c = 1; Vec<float> a; Img() {} Img(int W, int H, int C = 1, float v = 0) : w(W), h(H), c(C), a((size_t)W * H * C, v) {}
    float* row(int y) { return a.data() + (size_t)y * w * c; } const float* row(int y) const { return a.data() + (size_t)y * w * c; } float& at(int x, int y, int k = 0) { return a[((size_t)y * w + x) * c + k]; } float at(int x, int y, int k = 0) const { return a[((size_t)y * w + x) * c + k]; }
    size_t n() const { return (size_t)w * h; } bool empty() const { return a.empty(); }
    Img part(int k) const { Img o(w, h); for (size_t i = 0; i < n(); i++) o.a[i] = a[i * c + k]; return o; }
    template<class F> Img& each(F f) { for (float& v : a) v = f(v); return *this; }
};
struct Bytes { int w = 0, h = 0, c = 0; Vec<u8> a; Bytes() {} Bytes(int W, int H, int C) : w(W), h(H), c(C), a((size_t)W * H * C) {} };
Img gauss(const Img& a, double sigma);                         // bell; edges mirrored; exact when small, four boxes when wide
Img gaussWrap(const Img& a, double sigma);                     // the same, but left and right of the picture meet
Img box(const Img& a, int size);                               // mean of size x size
Img erode(const Img& a, int w, int h), dilate(const Img& a, int w, int h);      // least and most in a rectangle
Img erodeRound(const Img& a, int r), dilateRound(const Img& a, int r);          // in a disc
Img distance(const Img& a, float thr = .5f);                   // how many pixels to the nearest place that is not above thr
Img resize(const Img& a, int w, int h);                        // smaller: mean of what a pixel covers; larger: between the pixels
Img polygon(int w, int h, const double* xy, int n, bool hull = false);          // how much of each pixel lies inside, 0..1 (even and odd)
Img push(const Img& x, const Img& w, int levels = 9);          // where w is 0 the surroundings run in, from the coarse to the fine
Img sobel(const Img& a, int dx, int dy);
int blobs(const Img& a, float thr, Vec<int>& label, Vec<int>& area);            // pieces that hang together (8 neighbours); label 0: none
Img guided(const Img& I, const Img& p, int size, float eps);
float sample(const Img& a, double u, double v, int k = 0);     // u, v in pixels, .5 the middle of the first; edges go on
void sample(const Img& a, double u, double v, float* out);     // all numbers of a place
void sampleCubic(const Img& a, double u, double v, float* out);
Img srgbToLinear(const u8* rgb, int w, int h, int step = 3);
inline float toLinear(float x) { return x <= .04045f ? x / 12.92f : std::pow((x + .055f) / 1.055f, 2.4f); } inline float toCode(float x) { x = clamp(x, 0.f, 1.f); return x <= .0031308f ? x * 12.92f : 1.055f * std::pow(x, 1 / 2.4f) - .055f; }
inline u8 toByte(float x) { return (u8)clamp(x * 255.f + .5f, 0.f, 255.f); }
template<class T> inline double middle(Vec<T> v, double q = 50) { if (v.empty()) return NAN; double p = q / 100 * (v.size() - 1); size_t i = (size_t)p; std::nth_element(v.begin(), v.begin() + i, v.end()); double a = v[i]; if (p > i && i + 1 < v.size()) a += (p - i) * (*std::min_element(v.begin() + i + 1, v.end()) - a); return a; }      // as numpy's percentile
// a triangle over a picture: put(x, y, a, b, c) for every pixel whose middle lies in it
template<class F> void fillTriangle(int w, int h, const double* p, const double* q, const double* r, F put) {
    double ax = p[0], ay = p[1], bx = q[0] - ax, by = q[1] - ay, cx = r[0] - ax, cy = r[1] - ay, det = bx * cy - cx * by; if (std::abs(det) < 1e-12) return; double k = 1 / det;
    int x0 = std::max(0., std::ceil(std::min({p[0], q[0], r[0]}) - .5)), x1 = std::min(w - 1., std::floor(std::max({p[0], q[0], r[0]}) - .5)), y0 = std::max(0., std::ceil(std::min({p[1], q[1], r[1]}) - .5)), y1 = std::min(h - 1., std::floor(std::max({p[1], q[1], r[1]}) - .5));
    for (int y = y0; y <= y1; y++) { double Y = y + .5 - ay; for (int x = x0; x <= x1; x++) { double X = x + .5 - ax, u = (X * cy - cx * Y) * k, v = (bx * Y - X * by) * k; if (u >= -1e-9 && v >= -1e-9 && u + v <= 1 + 1e-9) put(x, y, 1 - u - v, u, v); } }
}

// ---- sums
struct Mat { int r = 0, c = 0; Vec<double> a; Mat() {} Mat(int R, int C) : r(R), c(C), a((size_t)R * C) {} double* operator[](int i) { return a.data() + (size_t)i * c; } const double* operator[](int i) const { return a.data() + (size_t)i * c; } };
bool solveSym(Mat& A, Mat& b);                                 // A x = b for a symmetric positive A (destroyed), several columns; the answer comes in b
void svd3(const double A[3][3], M3& U, V3& s, M3& V);          // A = U diag(s) V^T, largest first; U and V: columns are the directions, r[i][k]
inline Vec<double> gauss1(Vec<double> x, double s) { int n = x.size(), r = (int)(4 * s + .5); Vec<double> k(2 * r + 1), o(n); double t = 0; for (int i = -r; i <= r; i++) t += k[i + r] = std::exp(-.5 * i * i / (s * s)); for (int i = 0; i < n; i++) { double v = 0; for (int j = -r; j <= r; j++) v += k[j + r] * x[clamp(i + j, 0, n - 1)]; o[i] = v / t; } return o; }
inline double interp(double x, const double* X, const double* Y, int n) { if (x <= X[0]) return Y[0]; for (int i = 1; i < n; i++) if (x <= X[i]) return Y[i - 1] + (Y[i] - Y[i - 1]) * (x - X[i - 1]) / (X[i] - X[i - 1]); return Y[n - 1]; }      // X rising

// ---- chance that is the same everywhere
struct Rng { uint64_t s; explicit Rng(uint64_t seed) : s(seed * 0x9E3779B97F4A7C15ull + 0x1234567) {} u32 next() { uint64_t z = (s += 0x9E3779B97F4A7C15ull); z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ull; z = (z ^ (z >> 27)) * 0x94D049BB133111EBull; return (u32)((z ^ (z >> 31)) >> 16); } double u() { return next() / 4294967296.; } double in(double a, double b) { return a + (b - a) * u(); } int below(int n) { return (int)(u() * n); } double normal() { double a = std::sqrt(-2 * std::log(1 - u())); return a * std::cos(2 * PI * u()); } };

// ---- a grid that finds the nearest places quickly
struct Near {
    const Places* p = nullptr; double cell = .01; V3 lo; int nx = 0, ny = 0, nz = 0; Vec<int> start, item; Near() {} Near(const Places& P, double c = .01) { make(P, c); }
    void make(const Places& P, double c); int find(V3 q, int k, int* idx, double* dist, double most = 1e9) const;      // -> how many, nearest first
    double dist(V3 q, double most = 1e9) const { int i; double d; return find(q, 1, &i, &d, most) ? d : most; }
};
extern std::function<void(const char*)> say;                   // where a line for the person who works on it goes
void tell(const char* f, ...);
