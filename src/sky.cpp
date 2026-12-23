// The sky, computed offline for each preset by our own method: clear air with a multiple-scattering table (after Hillaire 2020), up to three
// cloud layers marched through procedural density (stratocumulus with gaps, fair-weather cumulus, thin veils), and the compact file it is kept in.
#include "render.h"
#include "stb_image.h"
#include "stb_image_write.h"
extern "C" unsigned char* stbi_zlib_compress(unsigned char* data, int data_len, int* out_len, int quality);
static vec3 exp3(vec3 a) { return {std::exp(a.x), std::exp(a.y), std::exp(a.z)}; }
static float lum(vec3 c) { return c.x * .2126f + c.y * .7152f + c.z * .0722f; }
static float hg(float mu, float g) { float d = 1 + g * g - 2 * g * mu; return (1 - g * g) / (4 * PI * d * std::sqrt(d)); }
static float sat(float x) { return x < 0 ? 0 : x > 1 ? 1 : x; }
// ---- atmosphere (kilometres) ---------------------------------------------------------
struct Atmo {
    static constexpr float R0 = 6360, R1 = 6460; float haze = .3f; vec3 E0{134, 127, 121}; vec3 sun; std::vector<vec3> tr, ms;
    vec3 ext(float h, vec3& sr, float& sm) const { float r = std::exp(-h / 8), m = std::exp(-h / 1.2f) * (.4f + 3.2f * haze), o = std::max(0.f, 1 - std::fabs(h - 25) / 15); sr = vec3{5.802e-3f, 13.558e-3f, 33.1e-3f} * r; sm = 3.996e-3f * m; float am = 4.4e-4f * m; return sr + vec3{sm + am, sm + am, sm + am} + vec3{1.15e-3f, 1.38e-3f, .085e-3f} * o; }
    static float exitD(float r, float mu, bool& ground) { float b = r * mu, dg = b * b - r * r + R0 * R0; ground = dg >= 0 && mu < 0; if (ground) return -b - std::sqrt(dg); return -b + std::sqrt(std::max(0.f, b * b - r * r + R1 * R1)); }
    vec3 trans(float r, float mu) const { bool g; exitD(r, mu, g); if (g) return {0, 0, 0}; float h = clampf((r - R0) / (R1 - R0), 0, 1), u = clampf((mu + .3f) / 1.3f, 0, 1); float x = std::sqrt(h) * 63, y = u * 255; int i = std::min(62, int(x)), j = std::min(254, int(y)); float a = x - i, b = y - j; auto T = [&](int p, int q) { return tr[q * 64 + p]; }; return mix(mix(T(i, j), T(i + 1, j), a), mix(T(i, j + 1), T(i + 1, j + 1), a), b); }
    vec3 multi(float r, float mus) const { float x = clampf((r - R0) / (R1 - R0), 0, 1) * 31, y = clampf(mus * .5f + .5f, 0, 1) * 31; int i = std::min(30, int(x)), j = std::min(30, int(y)); float a = x - i, b = y - j; auto T = [&](int p, int q) { return ms[q * 32 + p]; }; return mix(mix(T(i, j), T(i + 1, j), a), mix(T(i, j + 1), T(i + 1, j + 1), a), b); }
    void init() {
        tr.assign(64 * 256, {}); for (int j = 0; j < 256; j++) for (int i = 0; i < 64; i++) { float h = float(i) / 63; h = h * h * (R1 - R0); float r = R0 + std::max(h, .001f), mu = j / 255.f * 1.3f - .3f; float b = r * mu, d = -b + std::sqrt(std::max(0.f, b * b - r * r + R1 * R1)); vec3 od; const int N = 64; for (int k = 0; k < N; k++) { float t0 = float(k) / N, t = (k + .5f) / N; (void)t0; float s = t * t * d, ds = d * 2 * t / N; float rr = std::sqrt(r * r + s * s + 2 * r * s * mu); vec3 sr; float sm; od += ext(std::max(0.f, rr - R0), sr, sm) * ds; } tr[j * 64 + i] = exp3(-od); }
        ms.assign(32 * 32, {}); for (int j = 0; j < 32; j++) for (int i = 0; i < 32; i++) { float r = R0 + .01f + (R1 - R0 - .02f) * i / 31, mus = j / 31.f * 2 - 1; vec3 L2, f; vec3 s{std::sqrt(std::max(0.f, 1 - mus * mus)), 0, mus}; const int N = 64; for (int k = 0; k < N; k++) { float z = 1 - 2 * (k + .5f) / N, ph = k * 2.39996f, q = std::sqrt(1 - z * z); vec3 d{q * std::cos(ph), q * std::sin(ph), z}; vec3 L, F; march(r, d, s, 20, L, F, true); L2 += L * (1.f / N); f += F * (1.f / N); } ms[j * 32 + i] = {L2.x / (1 - f.x), L2.y / (1 - f.y), L2.z / (1 - f.z)}; }
    }
    void march(float r, vec3 d, vec3 s, int N, vec3& L, vec3& F, bool iso) const {   // radiance per unit solar illuminance
        bool g; float D = exitD(r, d.z, g); vec3 T{1, 1, 1}; L = F = {}; float mu = dot(d, s); float pr = 3 / (16 * PI) * (1 + mu * mu), pm = hg(mu, .8f) * .92f + hg(mu, -.3f) * .08f; if (iso) pr = pm = 1 / (4 * PI);
        for (int k = 0; k < N; k++) { float t = (k + .5f) / N, x = t * t * D, dx = 2 * t * D / N; vec3 p = vec3{0, 0, r} + d * x; float rr = length(p); vec3 up = p * (1 / rr); vec3 sr; float sm; vec3 e = ext(std::max(0.f, rr - R0), sr, sm); vec3 st = exp3(-e * dx); float mus = dot(up, s); vec3 ts = trans(rr, mus); vec3 S = ts * (sr * pr + vec3{sm, sm, sm} * pm); vec3 sc = sr + vec3{sm, sm, sm}; if (!iso) S += multi(rr, mus) * sc; auto I = [&](vec3 q) { return vec3{q.x * (1 - st.x) / e.x, q.y * (1 - st.y) / e.y, q.z * (1 - st.z) / e.z}; }; L += T * I(S); F += T * I(sc); T = T * st; }
        if (g) { vec3 p = vec3{0, 0, r} + d * D; vec3 up = normalize(p); float m = std::max(0.f, dot(up, s)); L += T * trans(R0 + .001f, dot(up, s)) * (m * .22f / PI); }
    }
};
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
// Fair-weather cumulus: every cloud is a cell with its own size, flat below at the condensation level, domed and lobed above.
struct Heap {
    float base = 1400, thick = 900, sig = .045f, cell = 1900, cover = .4f, shear = 0; int seed = 0; vec3 sun, sunE, sky, ground;
    float cells(float x, float y, float c, int s, float keep) const { x /= c; y /= c; int i = fl(x), j = fl(y); float m = 0; for (int b = -1; b <= 1; b++) for (int a = -1; a <= 1; a++) { uint32_t h = h3(i + a, j + b, s), g = h3(i + a, j + b, s + 77); float r = (g & 1023) / 1023.f; if ((g >> 10 & 1023) / 1023.f > keep) continue; r = .22f + .52f * r * r; float X = i + a + .2f + .6f * (h & 1023) / 1023.f - x, Y = j + b + .2f + .6f * (h >> 10 & 1023) / 1023.f - y; float an = (h >> 20) * .0015f, ca = std::cos(an), sa = std::sin(an), U = X * ca + Y * sa, V = (Y * ca - X * sa) * 1.45f; m = std::max(m, r * (1 - std::sqrt(U * U + V * V) / r)); } return m; }
    // the plan of the whole field is drawn once, 46 km each way, with a coarse map of where there is nothing at all
    static constexpr int NP = 2048, NC = 256; static constexpr float CP = 45; std::vector<float> map; std::vector<uint8_t> some;
    void draw() { map.assign(size_t(NP) * NP, 0); some.assign(NC * NC, 0); parallelFor(NP, [&](int j) { for (int i = 0; i < NP; i++) map[size_t(j) * NP + i] = planAt((i - NP / 2) * CP, (j - NP / 2) * CP); }); std::vector<uint8_t> s0(NC * NC, 0); const int q = NP / NC; for (int j = 0; j < NP; j++) for (int i = 0; i < NP; i++) if (map[size_t(j) * NP + i] > 0) s0[j / q * NC + i / q] = 1; for (int j = 1; j < NC - 1; j++) for (int i = 1; i < NC - 1; i++) for (int b = -1; b <= 1; b++) for (int a = -1; a <= 1; a++) some[j * NC + i] |= s0[(j + b) * NC + i + a]; }
    bool empty(vec3 p) const { int i = int(p.x / (CP * NP / NC) + NC / 2), j = int(p.y / (CP * NP / NC) + NC / 2); return i < 1 || j < 1 || i >= NC - 1 || j >= NC - 1 || !some[j * NC + i]; }
    float plan(float x, float y) const { x = x / CP + NP / 2; y = y / CP + NP / 2; if (x < 0 || y < 0 || x >= NP - 1 || y >= NP - 1) return 0; int i = int(x), j = int(y); float a = x - i, b = y - j; const float* q = &map[size_t(j) * NP + i]; return mixf(mixf(q[0], q[1], a), mixf(q[NP], q[NP + 1], a), b); }
    float planAt(float x, float y) const { float open = 1; if (sun.z > .1f) { vec2 e{sun.x / sun.z, sun.y / sun.z}; float L = length(e), t = clampf((x * e.x + y * e.y) / (L * L), base, base + thick); open = smoothstep(.10f, .26f, length(vec2{x - e.x * t, y - e.y * t}) / (t * std::sqrt(1 + L * L))); if (open <= 0) return 0; }      // no cloud before the sun: its disc and shadows are drawn by the engine
        float g = sat(.5f + .75f * gn2(x / 9000, y / 9000, seed + 5)); x += 260 * gn2(x / 900, y / 900, seed + 6); y += 260 * gn2(x / 860, y / 940, seed + 7); float k = cover * (.35f + 1.3f * g); float a = cells(x, y, cell, seed + 8, k), b = cells(x + 300, y, cell * .47f, seed + 9, k * .8f) * .47f; return open * (std::max(a, b) + .35f * std::min(a, b)); }
    float dens(vec3 p, bool fine) const {
        float h = (altOf(p) - base) / thick; if (h < -.10f || h > 1) return 0; float c = plan(p.x - shear * h * thick, p.y); if (c <= 0) return 0; h += .055f * gn2(p.x / 330, p.y / 310, seed + 12) + .03f * gn2(p.x / 120, p.y / 120, seed + 13); if (h < -.02f) return 0; float top = std::min(1.f, 1.42f * std::sqrt(c)); float e = (1 - h / top) * std::min(1.f, c * 3.6f); if (e < -.20f) return 0; if (e < 0) e *= 3.5f;
        float n = puff(p.x / 520, p.y / 520, p.z / 470) - .52f; const float k = std::min(1.f, .2f + c * 8); e += k * (.78f * n * smoothstep(-.02f, .10f, h) + .14f * n) - .135f; if (fine) { float n2 = puff(p.x / 190 + 5, p.y / 190, p.z / 180) - .52f, n3 = puff(p.x / 74, p.y / 74 + 5, p.z / 74) - .52f; e += k * (.46f * n2 + .24f * n3 + .09f * gn(p.x / 28, p.y / 28, p.z / 28)); }
        return sat(e * 3.4f - .06f) * smoothstep(-.02f, .035f + .03f * n, h);
    }
    Out march(vec3 d, float jit) const {
        Out o; float s0 = shell(d.z, base - .1f * thick), s1 = shell(d.z, base + thick); if (s0 > 60000) return o; s1 = std::min(s1, s0 + 9000); float mu = dot(d, sun), w = 0; o.L = {}; float step = std::max(24.f, std::min(110.f, s0 * .006f)), t = s0 + jit * step; bool in = false;
        while (t < s1 && o.T > .012f) {
            vec3 p = d * t; if (empty(p)) { t += 300; continue; } float dn = dens(p, true); if (dn <= 0) { t += step; in = false; continue; }
            if (!in) { in = true; float a = t - step, b = t; for (int m = 0; m < 5; m++) { float c = .5f * (a + b); (dens(d * c, true) > 0 ? b : a) = c; } t = b; continue; }
            float ds = std::min(step, std::max(9.f, s0 * .0018f)), od = 0, sl = 26; vec3 q = p; for (int m = 0; m < 6; m++) { q += sun * sl; od += dens(q, m < 2) * sl * sig; sl *= 1.75f; }
            float S = 0, aa = 1, bb = 1, cc = 1; for (int k = 0; k < 5; k++) { S += bb * std::exp(-od * aa) * (hg(mu, .80f * cc) * .6f + hg(mu, -.3f * cc) * .4f); aa *= .28f; bb *= .52f; cc *= .5f; } float h = sat((altOf(p) - base) / thick); float up = std::exp(-1.6f * std::max(0.f, 1.42f * std::sqrt(std::max(0.f, plan(p.x, p.y))) - h)), dnw = std::exp(-3.f * h);
            vec3 Ls = sunE * (S * 2.1f) + sky * (.12f + .38f * up) + ground * (.45f * dnw); float st = std::exp(-dn * sig * ds), a = o.T * (1 - st); o.L += Ls * a; o.dist += t * a; w += a; o.T *= st; t += ds; }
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
    {"golden", {{2.479f, 2.558f, 2.671f}, {-0.9226f, -0.7673f, -0.5894f}, {2.024f, 2.066f, 2.284f}, {-0.3772f, -0.3009f, -0.2048f}, {0.5417f, 0.4682f, 0.3532f}, {-0.5163f, -0.4548f, -0.3919f}, {-0.2092f, -0.2222f, -0.1838f}, {-0.2416f, -0.198f, -0.1419f}, {-0.3233f, -0.2829f, -0.2188f}}},
    {"clear", {{3.079f, 3.354f, 3.933f}, {-1.002f, -0.9266f, -0.8279f}, {3.02f, 3.171f, 3.695f}, {-0.06801f, -0.01361f, 0.08938f}, {-0.02107f, -0.04127f, -0.07268f}, {-1.073f, -0.9773f, -0.8518f}, {0.01118f, -0.04686f, -0.08988f}, {-0.134f, -0.07117f, 0.0513f}, {-0.2187f, -0.1942f, -0.1503f}}},
    {"dusk", {{2.143f, 2.54f, 2.908f}, {-1.423f, -1.269f, -0.8259f}, {1.197f, 1.724f, 2.501f}, {-0.9072f, -0.7697f, -0.4143f}, {0.6275f, 0.501f, 0.2132f}, {-0.3041f, -0.4f, -0.4471f}, {-0.3528f, -0.3199f, -0.1777f}, {-0.1546f, -0.1829f, -0.148f}, {-0.1306f, -0.1085f, -0.05456f}}},
    {"summer", {{2.808f, 3.096f, 3.612f}, {-0.7676f, -0.7086f, -0.644f}, {2.408f, 2.596f, 3.127f}, {-0.8795f, -0.8278f, -0.7888f}, {0.804f, 0.7786f, 0.7346f}, {-0.6041f, -0.5619f, -0.5193f}, {-0.1945f, -0.2349f, -0.2386f}, {-0.697f, -0.6703f, -0.6718f}, {-5.553e-05f, 0.01122f, 0.02911f}}},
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
    } else {
        Atmo A; A.haze = P.haze; A.sun = sun; A.init(); const float gain = P.disc > 0 ? 1.f : 120.f; const int w = 384, h = 192; (void)gain;
        std::vector<vec3> clr(size_t(w) * h); parallelFor(h, [&](int y) { for (int x = 0; x < w; x++) { vec3 L, F; A.march(A.R0 + .06f, dirAt((x + .5f) / w, (y + .5f) / h), A.sun, 48, L, F, false); float e = (y + .5f) / h; e = std::sin(e * e * PI / 2); clr[size_t(y) * w + x] = L * A.E0 * gain * (P.disc <= 0 ? vec3{1, 1, 1} : mix(vec3{1.14f, 1.05f, 1.27f}, vec3{1.05f, 1.05f, 1.0f}, smoothstep(.0f, .30f, e))); } });
        auto sky = [&](float u, float v) { float x = u * w - .5f, y = clampf(v * h - .5f, 0, h - 1.001f); int i = fl(x), j = int(y); float a = x - i, b = y - j; auto C = [&](int p, int q) { return clr[size_t(q) * w + (p % w + w) % w]; }; return mix(mix(C(i, j), C(i + 1, j), a), mix(C(i, std::min(h - 1, j + 1)), C(i + 1, std::min(h - 1, j + 1)), a), b); };
        vec3 avg; float ws = 0; for (int y = 0; y < h; y++) { float v = (y + .5f) / h, el = v * v * PI / 2, q = std::cos(el) * v; for (int x = 0; x < w; x += 4) { avg += clr[size_t(y) * w + x] * q; ws += q; } } avg = avg * (1 / ws); const vec3 zen = clr[size_t(h - 1) * w]; const float az = P.az * PI / 180; const bool night = P.disc <= 0;
        // cameras and memory draw a clean sky deeper than the sum of its scattered light: measured in the walk filmed on a cloudless summer day
        const vec2 viv = id == "clear" ? vec2{1.60f, 1.45f} : id == "summer" ? vec2{1.38f, 1.22f} : id == "golden" ? vec2{1.15f, 1.06f} : vec2{1, 1}; for (vec3& c : clr) { float l = lum(c); vec3 q = vec3{l, l, l} + (c - vec3{l, l, l}) * viv.x; c = vmax(q, c * .30f) * viv.y; }
        // after sunset the clouds are lit by the bright band that is left over the western horizon
        vec3 band; for (int j = 0; j < 12; j++) for (int i = 0; i < 9; i++) band += sky((az + (i - 4) * .16f) / (2 * PI) + .5f, .06f + j * .028f) * (1 / 108.f); const vec3 key = night ? normalize(vec3{sun.x, sun.y, .06f}) : sun;
        Heap C; C.sun = key; Veil V, V2; float ci = 1, hazeK = .010f + .055f * P.haze; bool two = false, heap = true;
        if (id == "golden") { C.base = 1900; C.thick = 560; C.cell = 2300; C.cover = .24f; C.shear = .5f; C.seed = 11; C.sig = .035f; V.alt = 8800; V.amount = .62f; V.dir = .55f; V.sx = 15000; V.sy = 3300; V.cut = .22f; V.fib = .62f; V.gam = 1.5f; V.seed = 21; V2 = V; V2.alt = 6200; V2.dir = 1.0f; V2.sx = 5200; V2.sy = 3400; V2.amount = .55f; V2.cut = .52f; V2.fib = .75f; V2.gam = 1.2f; V2.seed = 33; two = true; }
        if (id == "clear") { C.base = 1450; C.thick = 1050; C.cell = 2300; C.cover = .13f; C.seed = 5; V.alt = 9500; V.amount = .10f; V.dir = 2.6f; V.sx = 17000; V.sy = 3600; V.cut = .40f; V.fib = .60f; V.seed = 43; }
        if (id == "summer") { C.base = 1100; C.thick = 460; C.cell = 1500; C.cover = .17f; C.seed = 27; V.alt = 9800; V.amount = .44f; V.dir = 2.2f; V.sx = 14000; V.sy = 2700; V.cut = .30f; V.fib = .70f; V.gam = 1.6f; V.seed = 53; V2 = V; V2.alt = 7200; V2.dir = 2.35f; V2.sx = 4200; V2.sy = 2600; V2.amount = .26f; V2.cut = .60f; V2.fib = .9f; V2.gam = 1.1f; V2.seed = 65; two = true; }
        if (id == "dusk") { C.base = 2100; C.thick = 520; C.cell = 3600; C.cover = .34f; C.seed = 71; C.sig = .03f; C.shear = .8f; V.alt = 9000; V.amount = .55f; V.dir = 2.9f; V.sx = 17000; V.sy = 3000; V.cut = .24f; V.fib = .6f; V.gam = 1.4f; V.seed = 75; V2 = V; V2.alt = 5200; V2.dir = 2.6f; V2.sx = 7000; V2.sy = 2600; V2.amount = .9f; V2.cut = .50f; V2.fib = .7f; V2.seed = 87; two = true; }
        const float rc = A.R0 + (C.base + C.thick * .5f) / 1000; C.sunE = night ? band * 1.6f : A.trans(rc, sun.z) * A.E0; C.sky = night ? avg * .75f + zen * .25f : zen * 1.4f + vec3{1, 1, 1} * (lum(avg) * .40f); C.draw(); C.ground = night ? avg * .10f : (A.trans(A.R0 + .1f, sun.z) * A.E0 * (std::max(0.f, sun.z) / PI) + avg) * .19f;
        parallelFor(H, [&](int y) { for (int x = 0; x < W; x++) {
            float u = (x + .5f) / W, v = (y + .5f) / H; if (skip(u, v)) { out[size_t(y) * W + x] = avg; continue; } vec3 d = dirAt(u, v), air = sky(u, v), bg = air; float mu = dot(d, key); auto fade = [&](float m) { return std::exp(-m * .001f * hazeK); };
            auto veil = [&](const Veil& q, float alt) { float m, t = q.tau(d, m) * ci / std::max(.30f, std::sqrt(d.z)) * smoothstep(.0f, .10f, d.z); if (t <= .002f) return; vec3 E = night ? band * (1.15f * (.16f + .84f * smoothstep(-.3f, .95f, mu))) : A.trans(A.R0 + alt / 1000, sun.z) * A.E0; vec3 L = E * (.075f + .16f * hg(mu, .75f) * 4) + (night ? zen * .75f : avg * .55f); bg = mix(bg, mix(bg, L, std::exp(-m * .001f * hazeK * .35f)), 1 - std::exp(-t)); };
            veil(V, V.alt); if (two) veil(V2, V2.alt);
            const vec3 shade = night ? mix(vec3{.55f, .98f, 1.06f}, vec3{1.05f, 1, .95f}, smoothstep(-.1f, 1.f, mu) * (1 - .55f * smoothstep(.15f, .75f, d.z))) : vec3{1, 1, 1}; bg = bg * shade; air = air * shade;      // after sunset the glow stays in the west, the rest is blue
            if (heap && d.z > .010f) { Out o = C.march(d, .35f + .3f * bayer(x, y)); if (o.T < 1) { vec3 c = o.L * (1 / std::max(1e-4f, 1 - o.T)) * mix(vec3{1, 1, 1}, shade, .45f); bg = mix(mix(air, c, fade(o.dist) * smoothstep(.010f, .045f, d.z)), bg, o.T); } }
            out[size_t(y) * W + x] = bg; } });
    }
    std::string path = to ? std::string(to) : assetPath("assets/light/sky_" + id + ".pak"); vec3 E; double ws = 0; for (int y = 0; y < H; y++) { float v = (y + .5f) / H, el = v * v * PI / 2, q = std::cos(el) * std::sin(el) * v; vec3 r; for (int x = 0; x < W; x++) r += vmin(out[size_t(y) * W + x], {400, 400, 400}); E += r * (q / W); ws += q; } E = E * float(1 / ws);
    if (want.x <= 0) { G.w = W; G.h = H; for (vec3 c : out) G.px.push_back(pack9(c, .5f)); finishSky(G); }      // a preset without tuned light takes that of its own sky
    vec3 light = want.x > 0 ? vec3{want.x / E.x, want.y / E.y, want.z / E.z} : vec3{1, 1, 1}; if (!saveSky(path, W, H, out, light, G.sh, 92)) { fprintf(stderr, "cannot write %s\n", path.c_str()); return; }
    fprintf(stderr, "sky %-9s %.1fs  E/pi %.2f %.2f %.2f  light x %.2f %.2f %.2f\n", P.id, nowSeconds() - t0, E.x, E.y, E.z, light.x, light.y, light.z);
}
// The same clouds an hour later, for presets that share a sky: red goes out of the light first, the gaps and thin parts turn cyan, the deck gains contrast. t: 0 afternoon, 1 blue hour; tint: what is left of the light on the ground.
void lateSky(SkyMap& s, float t, vec3 tint) {
    static const float T[4] = {0, .3f, .55f, .9f}; static const vec3 K[4] = {{1, 1, 1}, {.37f, .55f, .86f}, {.053f, .76f, 1.62f}, {.036f, .59f, .94f}};      // colour of the deck against the afternoon, fitted to 13 frames between seconds 1060 and 2264
    int i = t < T[1] ? 0 : t < T[2] ? 1 : 2; float f = clampf((t - T[i]) / (T[i + 1] - T[i]), 0, 1), a = std::min(1.f, t / .35f); auto lerp = [&](float p, float q) { return std::exp(mixf(std::log(p), std::log(q), f)); };
    const vec3 k{lerp(K[i].x, K[i + 1].x), lerp(K[i].y, K[i + 1].y), lerp(K[i].z, K[i + 1].z)}, gap{1.6f, 1.9f, 1.22f}; const vec3 e = s.avgE;
    parallelFor(s.h, [&](int y) { for (int x = 0; x < s.w; x++) { uint32_t& q = s.px[size_t(y) * s.w + x]; vec3 c = unrgb9e5(q); float w = a * (1 - smoothstep(.15f, .85f, c.x / std::max(c.z, 1e-3f))); vec3 g = c * k * (vec3{1, 1, 1} + (gap - vec3{1, 1, 1}) * w) * std::pow(clampf(lum(c) / 2.5f, 1e-3f, 1), .5f * a); float l = lum(g); q = pack9(vec3{l, l, l} + (g - vec3{l, l, l}) * (1 - .1f * a), bayer(x, y)); } });
    vec3 keep[9]; for (int i = 0; i < 9; i++) keep[i] = s.sh[i] * tint; s.light = {1, 1, 1}; finishSky(s); vec3 n = s.avgE; s.light = {e.x * tint.x / n.x, e.y * tint.y / n.y, e.z * tint.z / n.z}; for (int i = 0; i < 9; i++) s.sh[i] = keep[i]; s.avgE = e * tint;
}
