// Fine-grain sheets for surfaces seen from less than some 4 m (shaders/detail.glsl): what the scans, at half a millimetre to a millimetre for each texel, no longer hold.
// They are computed at the first start and kept in the texture cache, so they add nothing to the download. Each sheet repeats after TILE millimetres. Colour: what the scan
// is multiplied by, times .30, its mean exactly .30, so that no material changes its colour; alpha: height. Normal: slope as it is, roughness about a mean of .5.
#include "detail.h"
#include <algorithm>
#include <cmath>
namespace {
inline uint32_t mixu(uint32_t h) { h ^= h >> 16; h *= 0x7feb352dU; h ^= h >> 15; h *= 0x846ca68bU; return h ^ (h >> 16); }
inline uint32_t key(int x, int y, uint32_t s) { return mixu(uint32_t(x) * 0x9E3779B1U ^ mixu(uint32_t(y) * 0x85EBCA77U ^ s * 0xC2B2AE3DU)); }
inline float f01(uint32_t h) { return float(h >> 8) * (1.f / 16777216.f); }
inline float r1(uint32_t& h) { h = mixu(h + 0x6D2B79F5U); return f01(h); }
inline float smooth(float a, float b, float x) { x = std::clamp((x - a) / (b - a), 0.f, 1.f); return x * x * (3 - 2 * x); }
inline float lerp(float a, float b, float t) { return a + (b - a) * t; }
inline int wrap(int a, int n) { a %= n; return a < 0 ? a + n : a; }
// value noise, n x m cells over the sheet (u, v from 0 to 1)
float vn(float u, float v, int n, int m, uint32_t s) {
    u *= n; v *= m; int i = int(std::floor(u)), j = int(std::floor(v)); float a = u - i, b = v - j; a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b); const int i0 = wrap(i, n), i1 = wrap(i + 1, n), j0 = wrap(j, m), j1 = wrap(j + 1, m);
    return lerp(lerp(f01(key(i0, j0, s)), f01(key(i1, j0, s)), a), lerp(f01(key(i0, j1, s)), f01(key(i1, j1, s)), a), b);
}
float fbm(float u, float v, int n, int oct, uint32_t s) { float a = .5f, o = 0, w = 0; for (int k = 0; k < oct; k++) { o += a * vn(u, v, n, n, s + k * 17); w += a; a *= .5f; n *= 2; } return o / w; }
struct Cell { float f1, f2, dx, dy; uint32_t id; };      // distance to the nearest and second nearest seed in cells, offset from the nearest, its number
Cell cells(float u, float v, int n, uint32_t s, float jit = .9f) {
    u *= n; v *= n; const int i = int(std::floor(u)), j = int(std::floor(v)); Cell c{9, 9, 0, 0, 0};
    for (int b = -1; b <= 1; b++) for (int a = -1; a <= 1; a++) { uint32_t h = key(wrap(i + a, n), wrap(j + b, n), s), k = h; const float x = i + a + .5f + jit * (r1(k) - .5f) - u, y = j + b + .5f + jit * (r1(k) - .5f) - v, d = x * x + y * y; if (d < c.f1) { c.f2 = c.f1; c.f1 = d; c.dx = -x; c.dy = -y; c.id = h; } else if (d < c.f2) c.f2 = d; }
    c.f1 = std::sqrt(c.f1); c.f2 = std::sqrt(c.f2); return c;
}
// single marks strewn over the sheet: at most one in each of n x n cells, share: how many cells have one; returns the offset from its middle in cells
bool mark(float u, float v, int n, float share, uint32_t s, float& dx, float& dy, uint32_t& k) {
    u *= n; v *= n; const int i = int(std::floor(u)), j = int(std::floor(v)); k = key(wrap(i, n), wrap(j, n), s); if (r1(k) > share) return false; dx = u - i - (.3f + .4f * r1(k)); dy = v - j - (.3f + .4f * r1(k)); return true;
}
struct Px { float c[3], h, r; };      // colour factor, height in millimetres, roughness
// ragged outlines: the point is moved by noise of n cells, by up to a cells of a grid of m
void ragged(float& u, float& v, int n, float a, int m, uint32_t s) { const float k = a / m; const float du = k * ((vn(u, v, n, n, s) - .5f) + .5f * (vn(u, v, n * 2, n * 2, s + 1) - .5f)) * 2, dv = k * ((vn(u, v, n, n, s + 2) - .5f) + .5f * (vn(u, v, n * 2, n * 2, s + 3) - .5f)) * 2; u += du; v += dv; }
// grain of every size down to two texels, about 0
float grit(float u, float v, int n, uint32_t s) { return (vn(u, v, n, n, s) - .5f) * .9f + (vn(u, v, n * 2, n * 2, s + 5) - .5f) * .7f + (vn(u, v, n * 4, n * 4, s + 9) - .5f) * .5f; }
// a hole or a chip with a ragged rim, one in some of n x n cells: 0 outside, 1 at the bottom
float holes(float u, float v, int n, float share, float r0, float r1_, float pw, uint32_t s) { float dx, dy; uint32_t k; if (!mark(u, v, n, share, s, dx, dy, k)) return 0; const float R = r0 + (r1_ - r0) * std::pow(r1(k), pw), an = r1(k) * 6.283f, c = std::cos(an), q = std::sin(an), e = .55f + .45f * r1(k), x = dx * c + dy * q, y = (-dx * q + dy * c) / e, d = std::sqrt(x * x + y * y) * (1 + .9f * (vn(u, v, n * 9, n * 9, s + 3) - .5f) + .5f * (vn(u, v, n * 21, n * 21, s + 4) - .5f)); return 1 - smooth(R * .45f, R, d); }
// Indiana limestone: sand made of shells, grains of .4 to 1.2 mm cemented together, here and there the sliver of a shell or a small hole
Px stone(float u, float v) {
    float a = u, b = v; ragged(a, b, 420, .55f, 230, 101); const Cell c = cells(a, b, 230, 2); const float g = grit(u, v, 260, 1), w = fbm(u, v, 9, 4, 5), w2 = fbm(u, v, 40, 3, 6); uint32_t k = c.id; const float s = r1(k), tb = r1(k) - .5f, R = .16f + .42f * s, m = s > .35f ? 1 - smooth(R * .4f, R, c.f1) : 0;
    float h = .11f * g + .10f * m + .16f * w2, t = 1 + .19f * g + m * .30f * tb + .13f * (w - .5f) + .10f * (w2 - .5f), r = .5f; float dx, dy; if (mark(u, v, 30, .45f, 11, dx, dy, k)) { const float an = r1(k) * 6.283f, cs = std::cos(an), sn = std::sin(an), L = .10f + .18f * r1(k), W = .018f + .03f * r1(k), x = dx * cs + dy * sn, y = -dx * sn + dy * cs + 1.8f * x * x * (r1(k) > .5f ? 1 : -1), d = std::sqrt(x * x / (L * L) + y * y / (W * W)) + .7f * g * .5f, q = 1 - smooth(.6f, 1.1f, d); t += q * (r1(k) - .30f) * .30f; h = lerp(h, .10f + .12f * r1(k), q); r -= .08f * q; }      // slivers of shells
    const float p = holes(u, v, 23, .45f, .02f, .12f, 3, 21), p2 = holes(u, v, 64, .34f, .05f, .16f, 2, 23); h -= p * .8f + p2 * .25f; t *= (1 - .48f * p) * (1 - .26f * p2); const float y = .02f * (w - .5f) + .03f * m * tb; return {{t * (1 + y), t, t * (1 - 1.6f * y)}, h, r};
}
// granite: crystals of one to six millimetres grown into each other; quartz grey and glassy, feldspar paler with flat cleavage faces that catch the light, mica nearly black in flakes
Px granite(float u, float v) {
    float a = u, b = v; ragged(a, b, 110, .38f, 70, 111); const Cell B = cells(a, b, 70, 31, 1.f); float a2 = u, b2 = v; ragged(a2, b2, 260, .32f, 170, 131); const Cell S = cells(a2, b2, 170, 32, 1.f); uint32_t k = B.id; const bool small = r1(k) < .42f; if (small) k = S.id; const Cell& C = small ? S : B; const float kind = r1(k), t0 = r1(k) - .5f, gx = r1(k) - .5f, gy = r1(k) - .5f, h0 = r1(k), g = grit(u, v, 330, 33), z = small ? 1.f : 2.f;
    const float seam = 1 - smooth(.0f, .10f, C.f2 - C.f1); float t, r, h = .16f * h0 + z * .34f * (gx * C.dx + gy * C.dy), c0 = 1, c2 = 1;
    if (kind < .38f) { t = .90f + .16f * t0 + .10f * g; r = .38f; h += .05f * g; } else { t = 1.07f + .20f * t0 + .06f * g; r = .53f; h += .025f * g + .012f * std::sin((C.dx * std::cos(gx * 9) + C.dy * std::sin(gx * 9)) * 26); c0 = 1.012f; c2 = .985f; }
    t *= 1 - .09f * seam; h -= .035f * seam; float a3 = u, b3 = v; ragged(a3, b3, 400, .55f, 190, 141); const Cell M = cells(a3, b3, 190, 34, 1.f); k = M.id; const float mk = r1(k); if (mk < .02f + .26f * smooth(.52f, .70f, fbm(u, v, 34, 2, 36))) { const float m = 1 - smooth(.30f, .56f, M.f1); t = lerp(t, .34f, m); r = lerp(r, .25f, m); h = lerp(h, .08f + .25f * ((r1(k) - .5f) * M.dx + (r1(k) - .5f) * M.dy), m); }
    const float p = holes(u, v, 40, .40f, .04f, .16f, 2, 37); t *= 1 - .22f * p; h -= .30f * p; return {{t * c0, t, t * c2}, h, r + .08f * p};
}
// what cement binds: sand of all colours in grey paste, the skin rubbed off the higher grains, small holes left by air
Px sand(float u, float v) {
    float a = u, b = v; ragged(a, b, 520, .35f, 250, 151); const Cell A = cells(a, b, 250, 41, 1.f); float a2 = u, b2 = v; ragged(a2, b2, 240, .26f, 105, 161); const Cell B = cells(a2, b2, 105, 42, 1.f); const float g = grit(u, v, 300, 43), w = fbm(u, v, 11, 4, 45); uint32_t k = A.id, q = B.id; const float s1 = r1(k), c1 = r1(k), s2 = r1(q), c2 = r1(q), R1 = .16f + .40f * s1, m1 = s1 > .35f ? 1 - smooth(R1 * .55f, R1, A.f1) : 0, m2 = s2 > .70f ? 1 - smooth(.22f, .22f + .24f * r1(q), B.f1) : 0;
    auto tone = [](float x) { return x < .24f ? .58f + x : x > .84f ? 1.18f + 1.6f * (x - .84f) : .88f + .36f * (x - .24f); }; float t = 1 + .15f * g, h = .09f * g + .10f * w, r = .55f; t = lerp(t, tone(c1) * (1 + .06f * g), m1 * .75f); h += m1 * .07f; t = lerp(t, tone(c2) * (1 + .08f * g), m2 * .9f); h = lerp(h, .15f + .03f * g, m2); r = lerp(r, .47f, m2);
    const float p = holes(u, v, 27, .42f, .03f, .20f, 4, 47), p2 = holes(u, v, 70, .30f, .06f, .18f, 2, 48); h -= p * .8f + p2 * .22f; t *= (1 - .50f * p) * (1 - .28f * p2) * (1 + .20f * (w - .5f)); const float warm = (m1 * (c1 - .5f) + m2 * (c2 - .4f)) * .12f; return {{t * (1 + warm), t, t * (1 - warm)}, h, r};
}
// asphalt: broken stone of 2 to 11 mm, its tops worn flat and pale by tyres and feet, in black mastic full of grit
Px asphalt(float u, float v) {
    float a = u, b = v; ragged(a, b, 110, .13f, 50, 171); const Cell A = cells(a, b, 50, 53, 1.f); float a2 = u, b2 = v; ragged(a2, b2, 250, .20f, 118, 181); const Cell B = cells(a2, b2, 118, 54, 1.f); const float g = grit(u, v, 300, 55), w = fbm(u, v, 12, 3, 57); uint32_t k = A.id, q = B.id; const float s = r1(k), tn = r1(k), hu = r1(k), lo = r1(k), gx = r1(k) - .5f, gy = r1(k) - .5f, s2 = r1(q), t2 = r1(q);
    const float R = .16f + .46f * s, edge = std::min(R - A.f1, (A.f2 - A.f1) * .5f - .03f), top = smooth(-.01f, .06f, edge); float t = .66f + .34f * g, h = -.55f + .22f * g + .2f * w, r = .58f, wm = 0;
    if (s2 > .25f) { const float R2 = .22f + .30f * r1(q), m = 1 - smooth(R2 * .6f, R2, B.f1); t = lerp(t, (.68f + 1.0f * t2 * t2) * (1 + .12f * g), m); h = lerp(h, -.28f + .16f * t2 + .04f * g, m); r = lerp(r, .52f, m); wm = m * (r1(q) - .45f) * .12f; }
    if (s > .20f) { const float hi = -.30f * lo * lo + .22f * (gx * A.dx + gy * A.dy), p = tn < .60f ? .86f + .62f * tn : tn < .88f ? 1.22f + 1.1f * (tn - .60f) : .60f; t = lerp(t, p * (1 + .16f * g) * (lo > .70f ? .74f : 1.f), top); h = lerp(h, hi + .045f * g, top); r = lerp(r, .47f, top); wm = lerp(wm, (hu - .42f) * .14f, top); }
    t *= 1 + .16f * (w - .5f); return {{t * (1 + wm), t * (1 + .2f * wm), t * (1 - wm)}, h, r};
}
// the face of a brick: sandy clay, fine creases where it was dragged from the die or the mould, iron spots, pits, a hair crack
Px clay(float u, float v) {
    float a = u, b = v; ragged(a, b, 260, .35f, 130, 191); const Cell B = cells(a, b, 130, 62, 1.f); const float g = grit(u, v, 260, 61), w = fbm(u, v, 14, 4, 65), dr = vn(u, v, 11, 230, 66) * .55f + vn(u, v, 26, 560, 67) * .45f, dw = smooth(.38f, .62f, fbm(u, v, 6, 2, 68)), w2 = fbm(u, v, 60, 3, 69); uint32_t q = B.id; const float s2 = r1(q), t2 = r1(q), R = .16f + .32f * r1(q), m2 = s2 > .72f ? 1 - smooth(R * .4f, R, B.f1) : 0;
    float t = 1 + .15f * g + .22f * (w - .5f) + .13f * dw * (dr - .5f) + .18f * (w2 - .5f), h = .085f * g + .09f * dw * dr + .26f * w2, r = .52f + .08f * (w2 - .5f), ir = 0; if (m2 > 0) { t *= lerp(1, t2 < .45f ? .58f : t2 < .75f ? .84f : 1.38f, m2); h += m2 * (t2 < .6f ? -.06f : .07f); ir = m2 * (t2 < .75f ? 0.f : -.08f); }
    const float p = holes(u, v, 26, .40f, .03f, .17f, 3, 70), p2 = holes(u, v, 66, .34f, .05f, .16f, 2, 71); h -= p * .65f + p2 * .20f; t *= (1 - .42f * p) * (1 - .24f * p2);
    const float cr = std::fabs(vn(u, v, 7, 5, 72) - .5f + .12f * (vn(u, v, 60, 60, 73) - .5f)), m = (1 - smooth(.0f, .010f, cr)) * smooth(.56f, .68f, vn(u, v, 6, 6, 74)); h -= m * .2f; t *= 1 - .26f * m; return {{t * (1 + ir), t, t * (1 - ir)}, h, r};
}
// trodden earth: crumbs of every size pressed together, grit, a few pebbles, dead rootlets and flakes of bark and leaf
Px soil(float u, float v) {
    float h = 0, t = 1; const float g = grit(u, v, 260, 201), w = fbm(u, v, 5, 4, 202); const int n[4] = {24, 58, 130, 270}; const float amp[4] = {3.2f, 1.6f, .7f, .28f}; float hollow = 0;
    for (int k = 0; k < 4; k++) { float a = u, b = v; ragged(a, b, n[k] * 2, .30f, n[k], 210 + k * 7); const Cell c = cells(a, b, n[k], 240 + k, 1.f); uint32_t q = c.id; const float R = .30f + .40f * r1(q), on = r1(q) < (k == 0 ? .34f : .62f) ? 1.f : 0.f, d = std::min(1.f, c.f1 / R), m = on * std::sqrt(std::max(0.f, 1 - d * d)); h += amp[k] * m * (.6f + .8f * r1(q)); t += (k < 3 ? .11f : .16f) * m * (r1(q) - .30f) * 1.6f; hollow += (1 - m) * (k == 0 ? .05f : .10f); }
    h += .16f * g + 3.5f * w; t = t * (1 + .24f * g) * (1.10f - .75f * hollow) * (.78f + .45f * w); float r = .5f, warm = 0; float dx, dy; uint32_t k;
    { float a = u, b = v; ragged(a, b, 120, .16f, 46, 261); const Cell c = cells(a, b, 46, 262, .9f); uint32_t q = c.id; if (r1(q) < .055f) { const float R = .18f + .26f * r1(q), m = 1 - smooth(R * .86f, R, c.f1); t = lerp(t, (1.25f + 1.5f * r1(q)) * (1 + .2f * g), m); h = lerp(h, 6.f + 2.5f * std::sqrt(std::max(0.f, 1 - c.f1 * c.f1 / (R * R))), m); r = lerp(r, .42f, m); } }
    for (int z = 0; z < 2; z++) if (mark(u, v, z ? 21 : 13, z ? .55f : .45f, 271 + z, dx, dy, k)) { const float an = r1(k) * 6.283f, cs = std::cos(an), sn = std::sin(an), L = .14f + .16f * r1(k), W = z ? .010f + .012f * r1(k) : .030f + .06f * r1(k), x = dx * cs + dy * sn, y = -dx * sn + dy * cs + 1.4f * x * x * (r1(k) - .5f) + .03f * std::sin(x * 30 + an * 9) * r1(k); const float e = std::max(std::fabs(x) / L, std::fabs(y) / W), m = 1 - smooth(.80f, 1.f, e + .15f * g); t = lerp(t, (z ? 1.35f : .75f + 1.15f * r1(k)) * (1 + .15f * g) * (1 - .25f * std::fabs(y) / W), m); h = lerp(h, 6.5f + .5f * r1(k), m); warm = m * .13f; r = lerp(r, .47f, m); }      // rootlets and flakes
    return {{std::max(.12f, t) * (1 + warm), std::max(.12f, t), std::max(.12f, t) * (1 - 1.3f * warm)}, h * .45f, r};
}
// paint laid on by brush over iron or wood: ridges of the bristles along v, the slow dimples of a thick coat, grains of dust caught in it
Px paint(float u, float v) {
    const float wob = .010f * (vn(u, v, 5, 3, 81) - .5f), x = u + wob, st = vn(x, v, 340, 5, 82) * .55f + vn(x, v, 130, 4, 83) * .45f, pe = fbm(u, v, 90, 2, 84), sl = fbm(u, v, 16, 2, 85); float h = .055f * st + .050f * pe + .20f * sl, t = 1 + .05f * (st - .5f) + .07f * (sl - .5f), r = .5f + .10f * (sl - .5f) + .08f * (st - .5f);
    float dx, dy; uint32_t k; if (mark(u, v, 28, .30f, 86, dx, dy, k)) { const float R = .018f + .030f * r1(k), d = std::sqrt(dx * dx + dy * dy), m = 1 - smooth(R * .3f, R, d); h += m * .13f; t *= 1 + m * .05f; }
    const float p = holes(u, v, 13, .30f, .02f, .16f, 3, 87); h -= p * .07f; t *= 1 - .10f * p; r += .12f * p;
    return {{t, t, t}, h, r};
}
}      // namespace
const char* const kDetailName[N_DETAIL] = {"stone", "granite", "sand", "asphalt", "clay", "paint", "soil"}; const float kDetailTile[N_DETAIL] = {300, 340, 300, 400, 300, 300, 640};
void detailSheet(int which, int size, std::vector<uint8_t>& col, std::vector<uint8_t>& nrm) {
    Px (*const fn[N_DETAIL])(float, float) = {stone, granite, sand, asphalt, clay, paint, soil}; const int N = size; std::vector<Px> P(size_t(N) * N); parallelFor(N, [&](int j) { for (int i = 0; i < N; i++) P[size_t(j) * N + i] = fn[which]((i + .5f) / N, (j + .5f) / N); }, 16);
    double m[3] = {0, 0, 0}, mr = 0; float lo = 1e9f, hi = -1e9f; for (auto& p : P) { for (int k = 0; k < 3; k++) m[k] += p.c[k] = std::clamp(p.c[k], .05f, 3.1f); mr += p.r; lo = std::min(lo, p.h); hi = std::max(hi, p.h); } for (double& q : m) q /= double(P.size()); mr /= double(P.size());
    col.resize(P.size() * 4); nrm.resize(P.size() * 4); const float mm = kDetailTile[which] / N; auto enc = [](float x) { x = std::clamp(x, 0.f, 1.f); x = x <= .0031308f ? 12.92f * x : 1.055f * std::pow(x, 1 / 2.4f) - .055f; return uint8_t(x * 255 + .5f); };
    parallelFor(N, [&](int j) { for (int i = 0; i < N; i++) {
        const size_t q = size_t(j) * N + i; const Px& p = P[q]; auto H = [&](int a, int b) { return P[size_t(wrap(b, N)) * N + wrap(a, N)].h; }; float gx = -(H(i + 1, j) - H(i - 1, j)) / (2 * mm), gy = -(H(i, j + 1) - H(i, j - 1)) / (2 * mm); const float l = std::sqrt(gx * gx + gy * gy + 1); gx /= l; gy /= l;
        for (int k = 0; k < 3; k++) col[q * 4 + k] = enc(p.c[k] / float(m[k]) * .30f); col[q * 4 + 3] = uint8_t((p.h - lo) / (hi - lo) * 255 + .5f);
        nrm[q * 4] = uint8_t(std::clamp(gx * 127.5f + 127.5f, 0.f, 255.f) + .5f); nrm[q * 4 + 1] = uint8_t(std::clamp(gy * 127.5f + 127.5f, 0.f, 255.f) + .5f); nrm[q * 4 + 2] = uint8_t(std::clamp(p.r / float(mr) * .5f, 0.f, 1.f) * 255 + .5f); nrm[q * 4 + 3] = 255;
    } }, 16);
}
Detail detailOf(int m) {
    switch (m) {
    case M_LIMESTONE: case M_CATHSTONE: case M_JURA: case M_ASHLAR: return {DT_STONE, 1, .8f, 1.6f}; case M_PALESTONE: case M_MARBLE: return {DT_STONE, .7f, .4f, 1.2f}; case M_TERRACOTTA: return {DT_STONE, .6f, .3f, 1.2f}; case M_BLUESTONE: return {DT_STONE, .55f, .6f, .8f};
    case M_GRANITE: case M_PINKGRANITE: case M_GRANITE_PALE: case M_STEP: case M_STEPPINK: case M_SETT: return {DT_GRANITE, 1, .5f, .9f, .5f}; case M_KERB: return {DT_GRANITE, 1.25f, .8f, 1.4f}; case M_FOUNT: case M_ALMASTONE: case M_SUNDIAL: return {DT_GRANITE, 1, .15f, .4f}; case M_SCHIST: case M_STONEWALL: return {DT_GRANITE, .6f, .6f, .6f};
    case M_AGGREGATE: return {DT_ASPHALT, 1.45f, .8f, 1.5f}; case M_SIDEWALK: case M_CONCRETE: case M_CITYROOF: case M_ROOFPALE: return {DT_SAND, 1, .9f, .9f}; case M_SLAB: case M_PRECAST: return {DT_SAND, .8f, .6f, .6f}; case M_HEX: case M_HEXPALE: return {DT_ASPHALT, 1.2f, .8f, 1.7f}; case M_ASPHALT: case M_ROOFTAR: return {DT_ASPHALT, 1, .8f, .9f};
    case M_BRICK_HALL: case M_BRICK_RED: case M_BRICK_BUFF: case M_BRICK_MIXED: case M_BRICK_CHAPEL: case M_BRICK_WING: case M_BRICK_PALE: case M_CITYWALL: case M_HERRINGBONE: case M_PAVER: case M_DECKBRICK: case M_TANPAVER: case M_PLAZABRICK: return {DT_CLAY, 1, 1, 1}; case M_BRICK_PRESSED: case M_STACKBRICK: case M_QUARRY: case M_ECBRICK: return {DT_CLAY, .7f, .6f, .7f};
    case M_ROADPAINT: return {DT_PAINT, 1, 1, 1}; case M_IRON: case M_SASH: case M_PAINT: return {DT_PAINT, 1, .4f, 1}; case M_ALU: return {DT_PAINT, .7f, .25f, .5f}; case M_WOOD: return {DT_PAINT, .8f, .5f, 1.6f}; case M_ASPHBLOCK: return {DT_PAINT, .8f, 2, 4}; case M_BRONZE: return {DT_STONE, .7f, .25f, .5f}; case M_VERDIGRIS: case M_COPPER: case M_COPPERDARK: return {DT_STONE, .6f, .45f, .8f}; case M_SLATE: return {DT_STONE, .7f, .5f, .7f};
    case M_SOIL: return {DT_SOIL, 1, .8f, 1, .85f}; default: return {-1, 1, 0, 0}; }
}
