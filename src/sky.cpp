// The overcast sky of the walk, computed offline by our own method: a broken deck and a thin veil marched through procedural density,
// and the compact file it is kept in. Every other sky is drawn while the program runs (daylight.cpp).
#include "render.h"
#include "stb_image.h"
#include "stb_image_write.h"
extern "C" unsigned char* stbi_zlib_compress(unsigned char* data, int data_len, int* out_len, int quality);
static vec3 exp3(vec3 a) { return {std::exp(a.x), std::exp(a.y), std::exp(a.z)}; }
static float lum(vec3 c) { return c.x * .2126f + c.y * .7152f + c.z * .0722f; }
static float hg(float mu, float g) { float d = 1 + g * g - 2 * g * mu; return (1 - g * g) / (4 * PI * d * std::sqrt(d)); }
static float sat(float x) { return x < 0 ? 0 : x > 1 ? 1 : x; }
// ---- noise ---------------------------------------------------------------------------
static inline uint32_t h3(int x, int y, int z) { uint32_t h = uint32_t(x) * 374761393u ^ uint32_t(y) * 668265263u ^ uint32_t(z) * 2147483647u; h = (h ^ (h >> 13)) * 1274126177u; h ^= h >> 16; h *= 2246822519u; return h ^ (h >> 13); }
static inline int fl(float x) { int i = int(x); return i - (x < i); }
static inline float quint(float t) { return t * t * t * (t * (t * 6 - 15) + 10); }
static float gn(float x, float y, float z) {           // gradient noise, about -1..1
    int i = fl(x), j = fl(y), k = fl(z); float a = x - i, b = y - j, c = z - k; auto G = [&](int u, int v, int w) { uint32_t h = h3(i + u, j + v, k + w) & 15; float X = a - u, Y = b - v, Z = c - w, U = h < 8 ? X : Y, V = h < 4 ? Y : h == 12 || h == 14 ? X : Z; return ((h & 1) ? -U : U) + ((h & 2) ? -V : V); };
    float A = quint(a), B = quint(b), C = quint(c); return mixf(mixf(mixf(G(0, 0, 0), G(1, 0, 0), A), mixf(G(0, 1, 0), G(1, 1, 0), A), B), mixf(mixf(G(0, 0, 1), G(1, 0, 1), A), mixf(G(0, 1, 1), G(1, 1, 1), A), B), C);
}
static float gn2(float x, float y, int s = 0) { int i = fl(x), j = fl(y); float a = x - i, b = y - j; auto G = [&](int u, int v) { uint32_t h = h3(i + u, j + v, s); float an = (h & 1023) * (2 * PI / 1024); return (a - u) * std::cos(an) + (b - v) * std::sin(an); }; float A = quint(a), B = quint(b); return 1.45f * mixf(mixf(G(0, 0), G(1, 0), A), mixf(G(0, 1), G(1, 1), A), B); }
static float fb2(float x, float y, int oct, int s = 0, float gain = .5f) { float r = 0, a = 1; for (int k = 0; k < oct; k++) { r += a * gn2(x, y, s + k); float X = 1.62f * x - 1.21f * y + 3.7f; y = 1.21f * x + 1.62f * y + 9.1f; x = X; a *= gain; } return r; }
static float puff(float x, float y, float z) {         // rounded lobes with creases between them, 0..1
    int i = fl(x), j = fl(y), k = fl(z); float d = 9; for (int c = -1; c <= 1; c++) for (int b = -1; b <= 1; b++) for (int a = -1; a <= 1; a++) { uint32_t h = h3(i + a, j + b, k + c); float X = i + a + (h & 1023) * (1 / 1023.f) - x, Y = j + b + (h >> 10 & 1023) * (1 / 1023.f) - y, Z = k + c + (h >> 20 & 1023) * (1 / 1023.f) - z; d = std::min(d, X * X + Y * Y + Z * Z); } return 1 - std::min(1.f, std::sqrt(d));
}
// ---- layers --------------------------------------------------------------------------
static const float RE = 6.36e6f;
struct Out { vec3 L; float T = 1, dist = 0; };         // light added by a layer, what passes through it, and its mean distance in metres
static float shell(float dz, float h) { float b = RE * dz; return -b + std::sqrt(b * b + 2 * RE * h + h * h); }
static float altOf(vec3 p) { return p.z + (p.x * p.x + p.y * p.y) / (2 * RE); }
// Broken stratiform deck: rolls and cells whose thickness follows a plan of cover, thin at the edges of the gaps, seen from below in light that comes through from above.
struct Deck {
    float base = 1500, thick = 480, sig = .019f, dir = .5f; std::function<float(float, float)> bias; vec3 lit{1, 1, 1}, dark{.3f, .35f, .45f}; int seed = 0; float scale = 1, rough = 1, soft = 1.6f, mott = 0;
    float plan(float X, float Y) const {
        float c = std::cos(dir), s = std::sin(dir), x = (X * c + Y * s) / scale, y = (Y * c - X * s) / scale; float wx = gn2(x / 5200, y / 4300, seed + 40), wy = gn2(x / 4700, y / 3900, seed + 41); x += 900 * wx; y += 700 * wy;
        const float b = bias(X, Y); return b + (.16f + .84f * smoothstep(-.15f, .90f, b)) * (.50f * gn2(x / 11500, y / 6800, seed + 1) + .36f * gn2(x / 4900, y / 2300, seed + 2) + .24f * fb2(x / 2050, y / 930, 3, seed + 3, .52f) + mott * fb2(x / 860, y / 610, 2, seed + 9, .5f));      // the wide gap is entered through ever thinner cloud, not over a broken edge
    }
    float dens(float C, float h, vec3 p) const {
        float e = C - 1.15f * std::fabs(h - .30f) * (h < .3f ? 1.7f : 1.f); if (e < -.22f) return 0; float t = altOf(p); e += rough * (.17f * gn(p.x / 430, p.y / 390, t / 300) + .085f * gn(p.x / 175 + 7, p.y / 165, t / 130) + .04f * gn(p.x / 72, p.y / 70 + 3, t / 60)); return sat(e * soft);
    }
    float above(float C, float h) const { float hi = .30f + std::max(0.f, C) / 1.15f, w = std::max(0.f, std::min(hi, 1.f) - h); return sig * thick * w * sat(C * 1.1f + .12f); }
    Out march(vec3 d) const {
        Out o; float s0 = shell(d.z, base), s1 = shell(d.z, base + thick); if (s0 > 90000) return o; s1 = std::min(s1, s0 + 14000); int N = std::min(90, std::max(26, int((s1 - s0) / 28))); float ds = (s1 - s0) / N, w = 0; o.L = {};
        for (int k = 0; k < N && o.T > .012f; k++) { float t = s0 + (k + .5f) * ds; vec3 p = d * t; float h = (altOf(p) - base) / thick; float C = plan(p.x, p.y), dn = dens(C, h, p); if (dn <= 0) continue; float ta = above(C, h), st = std::exp(-dn * sig * ds), tr = 1 / (1 + .27f * ta), a = o.T * (1 - st); o.L += mix(dark, lit, tr) * a; o.dist += t * a; w += a; o.T *= st; }
        if (w > 0) o.dist /= w; return o;
    }
};
// Thin veil, a sheet without thickness: long fibres combed by the wind (cirrus) or a soft uneven film (altostratus).
struct Veil {
    float alt = 8000, amount = .5f, dir = .7f, sx = 9000, sy = 2100, fib = .5f, cut = .1f, gam = 1.4f; float gain = .6f; int seed = 0;
    float tau(vec3 d, float& dist) const {
        float t = shell(d.z, alt); dist = t; float X = d.x * t, Y = d.y * t, c = std::cos(dir), s = std::sin(dir), x = X * c + Y * s, y = Y * c - X * s; float w1 = gn2(x / (sx * 1.9f), y / (sx * 1.7f), seed + 1), w2 = gn2(x / (sx * .7f), y / (sx * .6f), seed + 2); y += sy * (.85f * w1 + .20f * w2); x += sx * .3f * w2;
        float a = .5f + .55f * gn2(x / (sx * 2.1f), y / (sy * 2.6f), seed + 3) + .30f * gn2(x / sx, y / sy, seed + 4), f = 0, am = .5f, fx = sx * .55f, fy = sy * .34f; const float foot = t * .0021f / std::max(d.z, .04f); for (int k = 0; k < 6; k++) { const float keep = smoothstep(1.2f, 3.f, fy / foot); if (keep <= 0) break; f += keep * am * gn2(x / fx, y / fy, seed + 5 + k); fx *= .56f; fy *= .47f; am *= gain; } return amount * std::pow(std::max(0.f, (a + fib * f - cut)), gam);
    }
};
// ---- the file: a small smooth base in 16-bit logarithms, and the detail over it as a JPEG of ratios -------------------
static float bayer(int x, int y) { float f = .06711056f * x + .00583715f * y; f = 52.9829189f * (f - std::floor(f)); return f - std::floor(f); }
static uint32_t pack9(vec3 c, float dz) { float m = std::max(c.x, std::max(c.y, c.z)); if (m < 1e-6f) return 0; int e; std::frexp(m, &e); e = std::max(e, -15); float s = std::ldexp(1.f, 9 - e); if (m * s + 1 > 511) { e++; s *= .5f; } auto q = [&](float f) { return uint32_t(clampf(f * s + dz, 0, 511)); }; return q(c.x) | q(c.y) << 9 | q(c.z) << 18 | uint32_t(e + 15) << 27; }      // dithered, so that nine bits show no steps in a smooth sky
struct Base { int w, h; const uint16_t* p; float lo, hi; void row(int y, int W, int H, std::vector<vec3>& o) const { o.resize(W); float v = clampf((y + .5f) * h / H - .5f, 0, h - 1.001f); int j = int(v); float b = v - j; for (int x = 0; x < W; x++) { float u = (x + .5f) * w / W - .5f; int i = fl(u); float a = u - i; auto P = [&](int c, int q, int r) { return float(p[(size_t(q) * w + (r + w) % w) * 3 + c]); }; auto C = [&](int c) { float t = mixf(mixf(P(c, j, i), P(c, j, i + 1), a), mixf(P(c, std::min(h - 1, j + 1), i), P(c, std::min(h - 1, j + 1), i + 1), a), b); return lo + (hi - lo) * t / 65535.f; }; o[x] = {C(0), C(1), C(2)}; } } };
const int HEAD = 152;      // sizes, light, ranges, then the nine coefficients of the light on the ground
static bool saveSky(const std::string& path, int W, int H, const std::vector<vec3>& px, vec3 light, const vec3* sh, int quality) {
    const int bw = 256, bh = 64; auto L2 = [](vec3 c) { return vec3{std::log2(std::max(c.x, 1e-4f)), std::log2(std::max(c.y, 1e-4f)), std::log2(std::max(c.z, 1e-4f))}; }; std::vector<vec3> b(bw * bh), lg(px.size()); parallelFor(H, [&](int y) { for (int x = 0; x < W; x++) lg[size_t(y) * W + x] = L2(px[size_t(y) * W + x]); });
    const int fx = W / bw, fy = H / bh; for (int y = 0; y < bh; y++) for (int x = 0; x < bw; x++) { vec3 s; float n = 0; for (int j = -fy / 2; j < fy + fy / 2; j++) for (int i = -fx / 2; i < fx + fx / 2; i++) { int Y = y * fy + j; if (Y < 0 || Y >= H) continue; s += lg[size_t(Y) * W + (x * fx + i + W) % W]; n += 1; } b[y * bw + x] = s * (1 / n); }
    float lo = 1e9f, hi = -1e9f; for (auto& c : b) { lo = std::min(lo, std::min(c.x, std::min(c.y, c.z))); hi = std::max(hi, std::max(c.x, std::max(c.y, c.z))); } hi = std::max(hi, lo + .01f); std::vector<uint16_t> q(bw * bh * 3); for (size_t i = 0; i < b.size(); i++) { float v[3] = {b[i].x, b[i].y, b[i].z}; for (int c = 0; c < 3; c++) q[i * 3 + c] = uint16_t((v[c] - lo) / (hi - lo) * 65535 + .5f); }
    Base B{bw, bh, q.data(), lo, hi}; std::vector<std::vector<vec3>> rows(H); std::vector<float> all; parallelFor(H, [&](int y) { B.row(y, W, H, rows[y]); for (int x = 0; x < W; x++) rows[y][x] = lg[size_t(y) * W + x] - rows[y][x]; }); for (int y = 0; y < H; y += 3) for (int x = 0; x < W; x += 5) { all.push_back(rows[y][x].x); all.push_back(rows[y][x].z); } std::sort(all.begin(), all.end());
    float r0 = all[size_t(all.size() * .00002)], r1 = all[size_t(all.size() * .99998)]; r1 = std::max(r1, r0 + .1f); std::vector<uint8_t> im(size_t(W) * H * 3); for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) { vec3 r = rows[y][x]; float v[3] = {r.x, r.y, r.z}; float dz = bayer(x, y); for (int c = 0; c < 3; c++) im[(size_t(y) * W + x) * 3 + c] = uint8_t(clampf((v[c] - r0) / (r1 - r0) * 255 + dz * 0 + .5f, 0, 255)); }
    std::vector<uint8_t> raw(HEAD); int hd[4] = {W, H, bw, bh}; float ft[7] = {light.x, light.y, light.z, lo, hi, r0, r1}; memcpy(&raw[0], hd, 16); memcpy(&raw[16], ft, 28); memcpy(&raw[44], sh, 108); size_t n = q.size(); raw.resize(HEAD + n * 2); for (int c = 0; c < 3; c++) for (size_t i = 0; i < n / 3; i++) { uint16_t v = uint16_t(q[i * 3 + c] - (i ? q[i * 3 - 3 + c] : 0)); raw[HEAD + c * n / 3 + i] = uint8_t(v >> 8); raw[HEAD + n + c * n / 3 + i] = uint8_t(v); }
    int zl = 0; uint8_t* z = stbi_zlib_compress(raw.data(), int(raw.size()), &zl, 9); FILE* f = fopen(path.c_str(), "wb"); if (!f || !z) return false; uint32_t h[3] = {0x32594B53u, uint32_t(raw.size()), uint32_t(zl)}; fwrite(h, 4, 3, f); fwrite(z, 1, zl, f); free(z); stbi_write_jpg_to_func([](void* c, void* d, int s) { fwrite(d, 1, s, (FILE*)c); }, f, W, H, 3, im.data(), quality); fclose(f); return true;
}
bool loadSky(const char* id, SkyMap& s) {
    std::vector<uint8_t> d; std::string path = assetPath(std::string("assets/light/sky_") + id + ".pak"); if (!readFile(path, d) || d.size() < 16) return false; uint32_t h[3]; memcpy(h, d.data(), 12); s.light = {1, 1, 1};
    if (h[0] != 0x32594B53u) { std::vector<uint8_t> r; if (!packRead(path, r)) return false; int q[2]; memcpy(q, &r[0], 8); s.w = q[0]; s.h = q[1]; size_t n = size_t(s.w) * s.h; if (r.size() != 8 + n * 4) return false; s.px.resize(n); memcpy(s.px.data(), &r[8], n * 4); finishSky(s); return true; }      // files of the first kind
    int len = 0; char* t = stbi_zlib_decode_malloc((char*)d.data() + 12, int(h[2]), &len); if (!t || len != int(h[1])) return false; int hd[4]; float ft[7]; memcpy(hd, t, 16); memcpy(ft, t + 16, 28); memcpy(s.sh, t + 44, 108); s.avgE = s.sh[0] + s.sh[2] + s.sh[6] * 2; s.w = hd[0]; s.h = hd[1]; s.light = {ft[0], ft[1], ft[2]}; size_t n = size_t(hd[2]) * hd[3] * 3; std::vector<uint16_t> q(n); const uint8_t* u = (const uint8_t*)t + HEAD; for (int c = 0; c < 3; c++) { uint16_t a = 0; for (size_t i = 0; i < n / 3; i++) { a = uint16_t(a + (u[c * n / 3 + i] << 8 | u[n + c * n / 3 + i])); q[i * 3 + c] = a; } } free(t);
    int w, H, k; uint8_t* im = stbi_load_from_memory(d.data() + 12 + h[2], int(d.size() - 12 - h[2]), &w, &H, &k, 3); if (!im || w != s.w || H != s.h) return false; float ex[256]; for (int i = 0; i < 256; i++) ex[i] = ft[5] + (ft[6] - ft[5]) * i / 255.f; s.px.resize(size_t(w) * H); Base B{hd[2], hd[3], q.data(), ft[3], ft[4]};
    parallelFor(H, [&](int y) { std::vector<vec3> o; B.row(y, w, H, o); const uint8_t* p = im + size_t(y) * w * 3; for (int x = 0; x < w; x++) s.px[size_t(y) * w + x] = pack9({std::exp2(o[x].x + ex[p[x * 3]]), std::exp2(o[x].y + ex[p[x * 3 + 1]]), std::exp2(o[x].z + ex[p[x * 3 + 2]])}, bayer(x, y)); }); stbi_image_free(im); return true;
}
void finishSky(SkyMap& s) {       // project the upper hemisphere onto SH and convolve with the cosine lobe (result = irradiance / pi)
    for (auto& c : s.sh) c = {}; double c0[9][3] = {}; const int q = std::max(1, s.w / 2048);
    for (int y = 0; y < s.h; y++) { float v = (y + .5f) / s.h, el = v * v * PI / 2, dv = 2 * v / s.h * PI / 2; float ce = std::cos(el), se = std::sin(el); float w = ce * dv * 2 * PI * q / s.w; double r[9][3] = {}; for (int x = (y * 7) % q; x < s.w; x += q) { float a = ((x + .5f) / s.w - .5f) * 2 * PI; vec3 d{ce * std::cos(a), ce * std::sin(a), se}, L = vmin(unrgb9e5(s.px[size_t(y) * s.w + x]), {400, 400, 400});
        float Y[9] = {.282095f, .488603f * d.y, .488603f * d.z, .488603f * d.x, 1.092548f * d.x * d.y, 1.092548f * d.y * d.z, .315392f * (3 * d.z * d.z - 1), 1.092548f * d.x * d.z, .546274f * (d.x * d.x - d.y * d.y)}; for (int k = 0; k < 9; k++) { r[k][0] += L.x * Y[k]; r[k][1] += L.y * Y[k]; r[k][2] += L.z * Y[k]; } } for (int k = 0; k < 9; k++) for (int c = 0; c < 3; c++) c0[k][c] += r[k][c] * w; }
    const float A[9] = {1, 2.f / 3, 2.f / 3, 2.f / 3, .25f, .25f, .25f, .25f, .25f}, K[9] = {.282095f, .488603f, .488603f, .488603f, 1.092548f, 1.092548f, .315392f, 1.092548f, .546274f}; for (int k = 0; k < 9; k++) s.sh[k] = vec3{float(c0[k][0]), float(c0[k][1]), float(c0[k][2])} * s.light * (A[k] * K[k]);
    s.avgE = s.sh[0] + s.sh[2] + s.sh[6] * 2;
}
// Light that each sky sends down (nine coefficients, irradiance / pi). It was tuned with the walls and pavements against the film, so it stays as it is when the clouds are drawn anew.
static const struct { const char* id; vec3 sh[9]; } kGround[] = {
    {"overcast", {{1.651f, 1.729f, 1.841f}, {-0.1048f, -0.1097f, -0.1167f}, {1.845f, 1.932f, 2.058f}, {-0.01791f, -0.01878f, -0.02002f}, {0.04832f, 0.05054f, 0.05377f}, {-0.09679f, -0.1013f, -0.1079f}, {0.09884f, 0.1035f, 0.1103f}, {-0.009902f, -0.01038f, -0.01107f}, {-0.0307f, -0.03211f, -0.03414f}}},
};
// ---- one sky -------------------------------------------------------------------------
void bakeSky(int k, int W, int H, const char* to) {
    const Preset& P = kPresets[k]; const std::string id = P.id; double t0 = nowSeconds(); std::vector<vec3> out(size_t(W) * H); const vec3 sun = sunDirOf(P); auto dirAt = [](float u, float v) { float el = v * v * PI / 2, a = (u - .5f) * 2 * PI; return vec3{std::cos(el) * std::cos(a), std::cos(el) * std::sin(a), std::sin(el)}; };
    float crop[4] = {0, 0, 0, 0}; if (const char* e = getenv("SKYCROP")) if (sscanf(e, "%f %f %f %f", crop, crop + 1, crop + 2, crop + 3) != 4) crop[1] = 0;      // for looking at a part (u0 u1 v0 v1) quickly
    auto skip = [&](float u, float v) { return crop[1] > 0 && (u < crop[0] || u > crop[1] || v < crop[2] || v > crop[3]); };
    SkyMap G; for (auto& g : kGround) if (id == g.id) for (int i = 0; i < 9; i++) G.sh[i] = g.sh[i]; const vec3 want = G.sh[0] + G.sh[2] + G.sh[6] * 2;      // light on level ground
    if (id == "overcast") {
       
        // the afternoon light of 27 December 2021 as filmed: a broken deck with a wide gap to the south, a thin veil above it
        Deck D; D.lit = {4.6f, 4.8f, 4.85f}; D.dark = {.95f, 1.21f, 1.92f}; D.rough = .55f; D.soft = .62f; D.mott = .24f; D.bias = [](float x, float y) { auto G = [&](float cx, float cy, float rx, float ry) { x -= cx; y -= cy; float r = std::exp(-(x * x / (rx * rx) + y * y / (ry * ry))); x += cx; y += cy; return r; }; return .55f - 1.15f * G(-1500, -6300, 7600, 4200) + .42f * G(7000, -600, 6500, 4600) - .28f * G(-5200, 3800, 3200, 1500); };
        Veil A; A.alt = 4600; A.sx = 11000; A.sy = 5200; A.dir = .75f; A.amount = .70f; A.cut = .16f; A.fib = .30f; A.gam = 1.3f; A.gain = .46f; A.seed = 60;
        parallelFor(H, [&](int y) { for (int x = 0; x < W; x++) {
            if (skip((x + .5f) / W, (y + .5f) / H)) { out[size_t(y) * W + x] = {2.5f, 2.9f, 3.6f}; continue; } vec3 d = dirAt((x + .5f) / W, (y + .5f) / H); float el = d.z, fs = std::pow(std::max(0.f, dot(d, normalize(vec3{sun.x, sun.y, .25f}))), 3.f);
            vec3 c = mix(vec3{.31f, .99f, 2.5f}, vec3{.26f, 1.16f, 3.6f}, smoothstep(.12f, .50f, el)); c = c * (1 + .25f * fs); vec3 hz = mix(vec3{1.28f, 1.55f, 2.02f}, vec3{.95f, 1.42f, 2.2f}, fs); c = mix(hz, c, smoothstep(.0f, .26f, el));
            float dist, tv = A.tau(d, dist) / std::max(.35f, std::sqrt(d.z)), a = 1 - std::exp(-tv); vec3 vl = vec3{3.5f, 3.95f, 4.35f} * ((1 + .30f * fs) / (1 + .16f * tv)); c = mix(c, mix(hz, vl, std::exp(-dist / 30000)), a);
            Out o = D.march(d); if (o.T < 1) { float f = std::exp(-o.dist / 15000); vec3 l = o.L * ((1 + .22f * fs) / std::max(1e-4f, 1 - o.T)); c = mix(mix(hz, l * mixf(.80f, 1.12f, smoothstep(.15f, .75f, el)), f), c, o.T); }
            c = mix(hz, c, smoothstep(-.02f, .13f, el)); float gap = 1 - smoothstep(.15f, .85f, c.x / c.z), k = std::pow(lum(c) / 2.5f, .62f);      // contrast between deck and gaps as measured in eleven frames of the film
            out[size_t(y) * W + x] = c * vec3{.92f * (1 + .06f * gap), .95f * (1 + .17f * gap), .97f * (1 - .06f * gap)} * k; } });
    }
    std::string path = to ? std::string(to) : assetPath("assets/light/sky_" + id + ".pak"); vec3 E; double ws = 0; for (int y = 0; y < H; y++) { float v = (y + .5f) / H, el = v * v * PI / 2, q = std::cos(el) * std::sin(el) * v; vec3 r; for (int x = 0; x < W; x++) r += vmin(out[size_t(y) * W + x], {400, 400, 400}); E += r * (q / W); ws += q; } E = E * float(1 / ws);
    if (want.x <= 0) { G.w = W; G.h = H; for (vec3 c : out) G.px.push_back(pack9(c, .5f)); finishSky(G); }      // a preset without tuned light takes that of its own sky
    // The deck away from the sun a little greyer than it was built: half of the way from ours to the films (blue over red there 1.05 to 1.11 from the air, 1.1 to 1.3 from the ground; ours 1.23 to 1.32). Done after the light has been summed up, so walls, ground and the side of the sun stay as they are.
    if (id == "overcast") { const vec3 h = normalize(vec3{sun.x, sun.y, 0}); parallelFor(H, [&](int y) { for (int x = 0; x < W; x++) { vec3& c = out[size_t(y) * W + x]; const float w = (1 - smoothstep(-.25f, .35f, dot(dirAt((x + .5f) / W, (y + .5f) / H), h))) * smoothstep(.45f, .65f, c.x / std::max(c.z, 1e-3f)); c = c * mix(vec3{1, 1, 1}, vec3{1.025f, 1, .933f}, w); } }); }
    vec3 light = want.x > 0 ? vec3{want.x / E.x, want.y / E.y, want.z / E.z} : vec3{1, 1, 1}; if (!saveSky(path, W, H, out, light, G.sh, 92)) { fprintf(stderr, "cannot write %s\n", path.c_str()); return; }
    fprintf(stderr, "sky %-9s %.1fs  E/pi %.2f %.2f %.2f  light x %.2f %.2f %.2f\n", P.id, nowSeconds() - t0, E.x, E.y, E.z, light.x, light.y, light.z);
}
// The same clouds an hour later, for presets that share a sky: red goes out of the light first, the gaps and thin parts turn cyan, the deck gains contrast. t: 0 afternoon, 1 blue hour; tint: what is left of the light on the ground.
void lateSky(SkyMap& s, float t, vec3 tint) {
    static const float T[4] = {0, .3f, .55f, .9f}; static const vec3 K[4] = {{1, 1, 1}, {.28f, .41f, .53f}, {.135f, .40f, .60f}, {.095f, .225f, .335f}};      // colour of the deck against the afternoon, fitted to seven frames between seconds 1260 and 2340 in which the film's sky is not blown out: a dull blue (L 80 to 86, a* -4 to -8)
    int i = t < T[1] ? 0 : t < T[2] ? 1 : 2; float f = clampf((t - T[i]) / (T[i + 1] - T[i]), 0, 1), a = std::min(1.f, t / .35f); auto lerp = [&](float p, float q) { return std::exp(mixf(std::log(p), std::log(q), f)); };
    const vec3 k{lerp(K[i].x, K[i + 1].x), lerp(K[i].y, K[i + 1].y), lerp(K[i].z, K[i + 1].z)}, gap{1.35f, 1.3f, 1.15f}; const vec3 e = s.avgE;
    parallelFor(s.h, [&](int y) { for (int x = 0; x < s.w; x++) { uint32_t& q = s.px[size_t(y) * s.w + x]; vec3 c = unrgb9e5(q); float w = a * (1 - smoothstep(.15f, .85f, c.x / std::max(c.z, 1e-3f))); vec3 g = c * k * (vec3{1, 1, 1} + (gap - vec3{1, 1, 1}) * w) * std::pow(clampf(lum(c) / 2.5f, 1e-3f, 1), .15f * a); float l = lum(g); q = pack9(vec3{l, l, l} + (g - vec3{l, l, l}) * (1 - .1f * a), bayer(x, y)); } });
    vec3 keep[9]; for (int i = 0; i < 9; i++) keep[i] = s.sh[i] * tint; s.light = {1, 1, 1}; finishSky(s); vec3 n = s.avgE; s.light = {e.x * tint.x / n.x, e.y * tint.y / n.y, e.z * tint.z / n.z}; for (int i = 0; i < 9; i++) s.sh[i] = keep[i]; s.avgE = e * tint;
}
