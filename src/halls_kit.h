// Shared parts of the halls round the south campus (Hamilton, Hartley, Wallach, John Jay): ashlar laid stone by stone,
// the wrought-iron wall lanterns all four carry, and a way to choose what hangs behind the sashes. Sizes from the 4K film of the walking tour.
#pragma once
#include "campus.h"
namespace halls {
inline float h1(float a) { float s = std::sin(a * 127.1f) * 43758.5f; return s - std::floor(s); }
struct Gap { float x, hw, z0, z1; bool arch = false; };      // opening in the wall; arch: half round, its crown at z1
struct Ashlar { float proud = .006f, joint = .005f, len = 1.25f, spread = .30f, cell = .34f, uneven = .0014f, seed = 1, top = 0; Mat m = M_LIMESTONE; float y = 0; };
// Stones on the face of a wall that already stands (it shows only in the joints, tint it dark and take its drawn joints off). zs: bed joints from the
// bottom up; tint(x, z, h): colour at a point of a stone whose own random number is h (0..1). Works in the builder's frame: x along, y into the wall.
inline void ashlar(MeshBuilder& b, float x0, float x1, const std::vector<float>& zs, const std::vector<Gap>& H, const Ashlar& a, const std::function<Tint(float, float, float)>& tint) {
    const float j = a.joint / 2; const vec3 t0 = b.xf({0, 0, 0}), t1 = b.xf({1, 0, 0}); const vec2 T{t1.x - t0.x, t1.y - t0.y};
    auto V = [&](float x, float y, float z, vec3 n, float h) { b.tint = tint(x, z, h); vec3 P = b.xf({x, y, z}); uint32_t k = b.vert({x, y, z}, n, P.x * T.x + P.y * T.y, z, a.m); b.v[k].ex[0] = uint8_t(clampf((a.top - z) * (127 / 8.f), 0, 127)); b.v[k].ex[1] = b.v[k].ex[3] = 0; return k; };
    auto side = [&](vec3 p, vec3 q, vec3 n, float h) { uint32_t A = V(p.x, p.y, p.z, n, h), B = V(q.x, q.y, q.z, n, h), C = V(q.x, a.y, q.z, n, h), D = V(p.x, a.y, p.z, n, h); vec3 g = cross(q - p, vec3{0, a.y - p.y, 0}); if (dot(g, n) > 0) b.i.insert(b.i.end(), {A, B, C, A, C, D}); else b.i.insert(b.i.end(), {A, C, B, A, D, C}); };
    for (size_t r = 0; r + 1 < zs.size(); r++) {
        const float za = zs[r] + j, zb = zs[r + 1] - j; if (zb - za < .02f) continue; std::vector<float> X{x0}; float x = x0 + a.len * (.35f + .65f * h1(r * 7.13f + a.seed));
        for (int n = 0; x < x1 - .30f && n < 400; n++) { for (auto& q : H) if (!q.arch && zb > q.z0 + .01f && za < q.z1 - .01f) for (float e : {q.x - q.hw, q.x + q.hw}) if (std::fabs(x - e) < .30f) x = e; if (x > X.back() + .28f && x < x1 - .25f) X.push_back(x); x = std::max(x, X.back()) + a.len * (1 + a.spread * (2 * h1(n * 3.7f + r * 11.3f + a.seed) - 1)); } X.push_back(x1);
        for (size_t k = 0; k + 1 < X.size(); k++) {
            const float h = h1(k * 5.31f + r * 17.7f + a.seed * 3.1f), yf = a.y - a.proud - a.uneven * (h1(h * 91.f) * 2 - 1); struct Q { float x0, x1, z0, z1; const Gap* c; }; std::vector<Q> P{{X[k] + (k ? j : 0), X[k + 1] - (k + 2 < X.size() ? j : 0), za, zb, nullptr}};
            for (auto& g : H) { std::vector<Q> N; const float zt = g.arch ? g.z1 - g.hw : g.z1; for (auto q : P) { const float l = g.x - g.hw, u = g.x + g.hw; if (q.x1 <= l + .001f || q.x0 >= u - .001f || q.z1 <= g.z0 + .001f || q.z0 >= g.z1 - .001f) { N.push_back(q); continue; }
                    if (q.x0 < l - .001f) N.push_back({q.x0, l, q.z0, q.z1, q.c}); if (q.x1 > u + .001f) N.push_back({u, q.x1, q.z0, q.z1, q.c}); const float A = std::max(q.x0, l), B = std::min(q.x1, u); if (q.z0 < g.z0 - .001f) N.push_back({A, B, q.z0, g.z0, q.c}); if (q.z1 > zt + .001f) N.push_back({A, B, std::max(q.z0, zt), q.z1, g.arch ? &g : q.c}); } P = N; }
            for (auto& q : P) { if (q.x1 - q.x0 < .004f || q.z1 - q.z0 < .004f) continue; const vec3 F{0, -1, 0};
                int nx = std::max(1, int(std::ceil((q.x1 - q.x0) / (q.c ? .06f : a.cell)))), nz = q.c ? 1 : std::max(1, int(std::ceil((q.z1 - q.z0) / a.cell))); std::vector<uint32_t> I; std::vector<float> lo;
                for (int m = 0; m <= nx; m++) { float px = mixf(q.x0, q.x1, float(m) / nx), zl = q.z0; if (q.c) { float d = px - q.c->x, R = q.c->hw; zl = clampf(q.c->z1 - R + std::sqrt(std::max(0.f, R * R - d * d)), q.z0, q.z1); } lo.push_back(zl); for (int n = 0; n <= nz; n++) I.push_back(V(px, yf, mixf(zl, q.z1, float(n) / nz), F, h)); }
                for (int m = 0; m < nx; m++) for (int n = 0; n < nz; n++) { if (lo[m] > q.z1 - .001f && lo[m + 1] > q.z1 - .001f) continue; uint32_t A = I[m * (nz + 1) + n], B = I[(m + 1) * (nz + 1) + n]; b.i.insert(b.i.end(), {A, B, B + 1, A, B + 1, A + 1}); }
                side({q.x0, yf, q.z1}, {q.x1, yf, q.z1}, {0, 0, 1}, h); if (!q.c) { side({q.x0, yf, q.z0}, {q.x1, yf, q.z0}, {0, 0, -1}, h); side({q.x0, yf, q.z0}, {q.x0, yf, q.z1}, {-1, 0, 0}, h); side({q.x1, yf, q.z0}, {q.x1, yf, q.z1}, {1, 0, 0}, h); } }
        }
    }
    b.tint = {};
}
// The plain wall behind such stones: dark mortar, no drawn joints. v0: first vertex of the wall
inline void mortar(MeshBuilder& b, size_t v0, Mat m = M_LIMESTONE, float k = .62f) { for (size_t i = v0; i < b.v.size(); i++) { auto& v = b.v[i]; if (v.mat != m) continue; v.ex[1] = v.ex[3] = 0; } (void)k; }
inline std::vector<float> beds(float z0, std::initializer_list<std::pair<float, int>> runs) { std::vector<float> z{z0}; for (auto& r : runs) { float a = z.back(); for (int k = 1; k <= r.second; k++) z.push_back(a + (r.first - a) * k / r.second); } return z; }

// ---- what hangs behind a sash: the glass shader draws it from the window's seed (shadeGlass() in facade.glsl), so a seed is looked for that gives it
inline float hg(float p) { auto fr = [](float x) { return x - std::floor(x); }; p = fr(p * .1031f); p *= p + 33.33f; p *= p + p; return fr(p); }
enum { SHUT, PART, OPEN, LIT };      // shade right down, partly down, no shade; all with the light out. LIT: a light on
enum { ANY, GREEN, TEAL };      // cloth of the shade: whatever comes, old dark green rollers, blue-green rollers
inline float pane(int kind, float r, int cloth = ANY) { for (int k = 0; k < 4000; k++) { float s = h1(r * 31.7f + k * .37f), q = s * 911.f + 1, b = hg(q * 2.17f), l = hg(q * 1.93f); bool on = l > .86f, shut = b < .55f * .25f - .005f, part = b > .55f * .25f + .005f && b < .54f && hg(q * 6.31f) > .35f, open = b > .56f && b < .89f; if (cloth && kind < OPEN) { const float c = hg(q * 8.3f); if (hg(q * 3.3f) < .5f || (cloth == GREEN ? c > .155f : c < .925f)) continue; } if (kind == LIT ? on : !on && l < .55f && (kind == SHUT ? shut : kind == PART ? part : open)) return s; } return r; }
struct Panes { World& w; int id; size_t n0; Panes(World& w, const char* p) : w(w), id(w.proto(p)), n0(id < 0 ? 0 : w.inst[size_t(id)].size()) {} void set(float shut, float part, float lit, float seed = 0, int cloth = ANY) { if (id < 0) return; auto& v = w.inst[size_t(id)]; for (size_t k = n0; k < v.size(); k++) { float r = h1(k * 1.7f + seed + v[k].p.z * .31f + v[k].p.x * .17f), q = h1(r * 57.f + v[k].p.y * .23f); v[k].seed = pane(q < lit ? LIT : q < lit + shut ? SHUT : q < lit + shut + part ? PART : OPEN, r, cloth); } n0 = v.size(); } };

// ---- Roman capitals cut into stone: thin dark strokes with serifs. P(x, z) places a point of the line (x from its middle, z from the middle of the letters) ----------
struct Stroke { float w; bool serif; std::vector<vec2> p; };
inline float glyph(char c, std::vector<Stroke>& s) {
    const float K = .115f, H = .052f, M = .085f; const std::vector<vec2> bowl{{.12f, 1}, {.34f, 1}, {.48f, .93f}, {.53f, .77f}, {.48f, .60f}, {.34f, .52f}, {.12f, .52f}}; switch (c) {
    case 'A': s = {{H, true, {{.07f, 0}, {.40f, 1}}}, {K, true, {{.40f, 1}, {.77f, 0}}}, {H, false, {{.19f, .36f}, {.62f, .36f}}}}; return .84f;
    case 'B': s = {{K, true, {{.12f, 0}, {.12f, 1}}}, {M, false, bowl}, {M, false, {{.34f, .52f}, {.52f, .45f}, {.58f, .27f}, {.52f, .08f}, {.36f, 0}, {.12f, 0}}}}; return .66f;
    case 'C': s = {{M, false, {{.76f, .82f}, {.62f, .95f}, {.44f, 1}, {.24f, .93f}, {.10f, .73f}, {.06f, .5f}, {.10f, .27f}, {.24f, .07f}, {.44f, 0}, {.62f, .05f}, {.77f, .19f}}}}; return .84f;
    case 'D': s = {{K, true, {{.12f, 0}, {.12f, 1}}}, {M, false, {{.12f, 1}, {.40f, 1}, {.60f, .91f}, {.72f, .72f}, {.75f, .5f}, {.72f, .28f}, {.60f, .09f}, {.40f, 0}, {.12f, 0}}}}; return .84f;
    case 'E': s = {{K, true, {{.12f, 0}, {.12f, 1}}}, {H, false, {{.12f, .97f}, {.52f, .97f}, {.52f, .87f}}}, {H, false, {{.12f, .52f}, {.44f, .52f}}}, {H, false, {{.12f, .03f}, {.54f, .03f}, {.56f, .14f}}}}; return .62f;
    case 'G': s = {{M, false, {{.76f, .82f}, {.62f, .95f}, {.44f, 1}, {.24f, .93f}, {.10f, .73f}, {.06f, .5f}, {.10f, .27f}, {.24f, .07f}, {.44f, 0}, {.62f, .04f}, {.76f, .14f}}}, {K, false, {{.74f, .0f}, {.74f, .44f}}}, {H, false, {{.60f, .45f}, {.86f, .45f}}}}; return .92f;
    case 'H': s = {{K, true, {{.13f, 0}, {.13f, 1}}}, {K, true, {{.71f, 0}, {.71f, 1}}}, {H, false, {{.13f, .52f}, {.71f, .52f}}}}; return .86f;
    case 'I': s = {{K, true, {{.15f, 0}, {.15f, 1}}}}; return .32f;
    case 'J': s = {{K, true, {{.20f, 1}, {.20f, .10f}, {.13f, -.12f}, {.0f, -.20f}}}}; return .36f;
    case 'L': s = {{K, true, {{.12f, 0}, {.12f, 1}}}, {H, false, {{.12f, .03f}, {.53f, .03f}, {.56f, .15f}}}}; return .60f;
    case 'M': s = {{H, true, {{.09f, 0}, {.16f, 1}}}, {K, false, {{.16f, 1}, {.49f, .06f}}}, {H, false, {{.49f, .06f}, {.82f, 1}}}, {K, true, {{.82f, 1}, {.90f, 0}}}}; return 1.f;
    case 'N': s = {{H, true, {{.12f, 0}, {.12f, 1}}}, {K, false, {{.12f, 1}, {.74f, 0}}}, {H, true, {{.74f, 0}, {.74f, 1}}}}; return .88f;
    case 'O': s = {{M, false, {{.46f, 1}, {.26f, .94f}, {.11f, .75f}, {.06f, .5f}, {.11f, .25f}, {.26f, .06f}, {.46f, 0}, {.66f, .06f}, {.81f, .25f}, {.86f, .5f}, {.81f, .75f}, {.66f, .94f}, {.46f, 1}}}}; return .92f;
    case 'R': s = {{K, true, {{.12f, 0}, {.12f, 1}}}, {M, false, bowl}, {K, true, {{.34f, .52f}, {.68f, 0}}}}; return .72f;
    case 'S': s = {{M, false, {{.47f, .85f}, {.36f, .97f}, {.22f, .98f}, {.11f, .87f}, {.12f, .69f}, {.27f, .56f}, {.42f, .43f}, {.48f, .27f}, {.43f, .09f}, {.29f, .0f}, {.15f, .03f}, {.06f, .16f}}}}; return .56f;
    case 'T': s = {{K, true, {{.35f, 0}, {.35f, 1}}}, {H, false, {{.04f, .86f}, {.05f, .97f}, {.65f, .97f}, {.66f, .86f}}}}; return .70f;
    case 'U': s = {{K, false, {{.13f, 1}, {.13f, .30f}, {.20f, .09f}, {.40f, .0f}, {.58f, .08f}, {.67f, .30f}}}, {H, true, {{.67f, .28f}, {.67f, 1}}}, {H, false, {{.02f, .982f}, {.24f, .982f}}}}; return .80f;
    case 'V': s = {{K, true, {{.07f, 1}, {.42f, 0}}}, {H, true, {{.42f, 0}, {.75f, 1}}}}; return .82f;
    case 'W': s = {{K, true, {{.07f, 1}, {.36f, 0}}}, {H, false, {{.36f, 0}, {.60f, .96f}}}, {K, false, {{.60f, .96f}, {.86f, 0}}}, {H, true, {{.86f, 0}, {1.12f, 1}}}}; return 1.18f;
    case 'F': s = {{K, true, {{.12f, 0}, {.12f, 1}}}, {H, false, {{.12f, .97f}, {.52f, .97f}, {.52f, .87f}}}, {H, false, {{.12f, .52f}, {.44f, .52f}}}}; return .56f;
    case 'X': s = {{K, true, {{.08f, 1}, {.66f, 0}}}, {H, true, {{.64f, 1}, {.08f, 0}}}}; return .74f;
    case '1': s = {{K, true, {{.22f, 0}, {.22f, 1}}}}; return .44f;
    case '9': s = {{M, false, {{.50f, .62f}, {.40f, .44f}, {.24f, .42f}, {.10f, .54f}, {.07f, .72f}, {.14f, .92f}, {.28f, 1}, {.43f, .93f}, {.50f, .76f}, {.50f, .50f}, {.42f, .20f}, {.20f, 0}}}}; return .60f;
    case '0': s = {{M, false, {{.30f, 1}, {.14f, .90f}, {.06f, .5f}, {.14f, .10f}, {.30f, 0}, {.46f, .10f}, {.54f, .5f}, {.46f, .90f}, {.30f, 1}}}}; return .62f;
    case 'Y': s = {{K, true, {{.07f, 1}, {.38f, .46f}}}, {H, true, {{.70f, 1}, {.38f, .46f}}}, {K, true, {{.38f, .47f}, {.38f, 0}}}}; return .76f; default: s.clear(); return .38f; }
}
inline void carve(MeshBuilder& b, const char* t, float cap, float gap, Tint c, const std::function<vec3(float, float)>& P, Mat m = M_LIMESTONE) {
    std::vector<Stroke> s; float W = 0; for (const char* q = t; *q; q++) W += (glyph(*q, s) + gap) * cap; W -= gap * cap; float x = -W / 2; const Tint t0 = b.tint; b.tint = c; auto strip = [&](vec2 a, vec2 e, float w) { vec2 d = e - a; float L = length(d); if (L < 1e-5f) return; vec2 n{-d.y / L * w / 2, d.x / L * w / 2}; auto Q = [&](vec2 v) { return P(x + v.x * cap, (v.y - .5f) * cap); }; vec3 A = Q(a - n), B = Q(e - n), C = Q(e + n), D = Q(a + n); b.quad(A, B, C, D, m); };
    for (const char* q = t; *q; q++) { float adv = glyph(*q, s); for (auto& k : s) { for (size_t i = 0; i + 1 < k.p.size(); i++) { vec2 d = k.p[i + 1] - k.p[i]; float L = length(d), e = k.p.size() > 2 ? k.w * .22f : 0; strip(k.p[i] - d * (e / L), k.p[i + 1] + d * (e / L), k.w); } if (k.serif) for (vec2 v : {k.p.front(), k.p.back()}) if (v.y < .01f || v.y > .99f) { float z = v.y < .5f ? .018f : .982f, hw = k.w * .5f + .085f; strip({v.x - hw, z}, {v.x + hw, z}, .036f); } } x += (adv + gap) * cap; } b.tint = t0;
}

// ---- wrought-iron bracket lantern: wedge bracket, open cage, eight-sided dish with leaves, eight tall panes, cap with a gothic cresting, spikes --------------
// Origin on the wall at the top of the bracket, light .72 above it and .50 in front. kind 0 frosted glass, 1 clear glass with two bulbs (Hamilton), 2 frosted, not burning
inline Mesh lanternMesh(int l) {
    MeshBuilder b; const float AY = -.50f; const Tint IR{54, 52, 54}, BL{70, 76, 86}; const Mat I = M_IRON; b.tint = IR; auto at = [&](float r, float a, float z) { return vec3{r * std::cos(a), AY + r * std::sin(a), z}; }; const float O = PI / 8;
    { const std::vector<vec2> o = l == 2 ? std::vector<vec2>{{0, -.02f}, {0, -.30f}, {-.13f, -.30f}, {-.40f, -.14f}, {-.60f, -.14f}, {-.62f, -.02f}} : std::vector<vec2>{{0, -.02f}, {0, -.30f}, {-.125f, -.30f}, {-.135f, -.27f}, {-.17f, -.262f}, {-.24f, -.235f}, {-.32f, -.185f}, {-.39f, -.14f}, {-.445f, -.118f}, {-.485f, -.128f}, {-.515f, -.155f}, {-.555f, -.160f}, {-.59f, -.135f}, {-.595f, -.095f}, {-.57f, -.07f}, {-.585f, -.05f}, {-.62f, -.045f}, {-.62f, -.02f}};
      for (int e = -1; e <= 1; e += 2) { std::vector<vec3> P; for (auto& q : o) P.push_back({e * .115f, q.x, q.y}); if (e > 0) std::reverse(P.begin(), P.end()); std::reverse(P.begin(), P.end()); b.poly(P, I); } for (size_t k = 0; k < o.size(); k++) { vec2 p = o[k], q = o[(k + 1) % o.size()]; b.quad({-.115f, p.x, p.y}, {-.115f, q.x, q.y}, {.115f, q.x, q.y}, {.115f, p.x, p.y}, I); }
      b.box({-.145f, -.65f, -.022f}, {.145f, 0, .004f}, I); b.box({-.15f, -.03f, -.315f}, {.15f, .0f, .012f}, I, 8); if (l < 2) for (int e = -1; e <= 1; e += 2) b.cyl({e * .117f, -.553f, -.112f}, {e * .134f, -.553f, -.112f}, .042f, .036f, 10, I); }
    b.lathe({{.076f, 0}, {.084f, .02f}, {.060f, .045f}, {.046f, .075f}, {.048f, .10f}, {.074f, .115f}, {.098f, .13f}, {.103f, .15f}, {.096f, .166f}, {.0f, .17f}}, l ? 8 : 14, {0, AY, 0}, I);
    if (l < 2) { b.cyl({0, AY, .165f}, {0, AY, .36f}, .030f, .030f, 7, I, false); for (int k = 0; k < 8; k++) { float a = O + k * PI / 4; b.tube({at(.088f, a, .16f), at(.112f, a, .20f), at(.116f, a, .28f), at(.128f, a, .33f), at(.155f, a, .37f)}, .0085f, l ? 3 : 5, I); } } else b.lathe({{.09f, .165f}, {.115f, .25f}, {.15f, .36f}}, 8, {0, AY, 0}, I);
    b.lathe({{0, .335f}, {.115f, .342f}, {.150f, .362f}, {.185f, .398f}, {.212f, .415f}, {.226f, .422f}, {.226f, .446f}, {.196f, .462f}, {.0f, .462f}}, 8, {0, AY, 0}, I, O, O + 2 * PI, false);
    if (l < 2) for (int k = 0; k < 16; k++) {                   // leaves under the lip: a curl at every corner, a drop between
        float a = k * PI / 8, r = k % 2 ? .200f : .182f, z = .405f; if (k % 2) { std::vector<vec3> P; int n = l ? 5 : 8; for (int q = 0; q < n; q++) { float t = float(q) / (n - 1), g = -.6f + t * 4.6f, R = .024f * (1 - .45f * t); P.push_back(at(r + .012f + R * std::cos(g), a, z - .042f - R * std::sin(g))); } P.insert(P.begin(), at(r, a, z + .005f)); b.tube(P, .0062f, l ? 3 : 4, I); }
        else if (!l) { vec3 c = at(r, a, z - .012f); b.lathe({{0, -.042f}, {.010f, -.030f}, {.014f, -.012f}, {.006f, .004f}, {.010f, .012f}}, 5, c, I); } }
    const float g0 = .462f, g1 = .975f, r0 = .172f, r1 = .222f;             // panes: corner radius below and above
    b.tint = IR; for (int k = 0; k < 8; k++) { float a = O + k * PI / 4, wd = .0145f; vec3 p = at(r0 + .010f, a, g0 - .01f), q = at(r1 + .012f, a, g1 + .01f), t{-std::sin(a), std::cos(a), 0}, o{std::cos(a), std::sin(a), 0}; b.quad(p - t * wd, p + t * wd, q + t * wd, q - t * wd, I); if (l < 2) { b.quad(p - t * wd - o * .02f, p - t * wd, q - t * wd, q - t * wd - o * .02f, I); b.quad(p + t * wd, p + t * wd - o * .02f, q + t * wd - o * .02f, q + t * wd, I); } }
    b.lathe({{.0f, .958f}, {.230f, .960f}, {.240f, .985f}, {.250f, 1.0f}, {.276f, 1.022f}, {.298f, 1.043f}, {.302f, 1.050f}, {.302f, 1.072f}, {.282f, 1.086f}, {.262f, 1.096f}, {.262f, 1.125f}, {.200f, 1.155f}, {.070f, 1.195f}, {.0f, 1.20f}}, 8, {0, AY, 0}, I, O, O + 2 * PI, false);
    b.tint = BL; if (l == 0) for (int k = 0; k < 8; k++) {     // cresting: on every side two curls that meet under a small leaf
        float a = O + k * PI / 4; vec3 p = at(.272f, a, 1.085f), q = at(.272f, a + PI / 4, 1.085f), m = mix(p, q, .5f), t = normalize(q - p); for (int e = -1; e <= 1; e += 2) { std::vector<vec3> P; for (int s = 0; s <= 8; s++) { float u = s / 8.f, g = -PI / 2 + u * 5.2f, R = .030f * (1 - .5f * u); P.push_back(m + t * (e * (.050f + R * std::cos(g))) + vec3{0, 0, .040f + R * std::sin(g)}); } b.tube(P, .0075f, 4, I); b.tube({m + t * (e * .088f), m + t * (e * .078f) + vec3{0, 0, .045f}, m + t * (e * .060f) + vec3{0, 0, .085f}}, .006f, 4, I); }
        b.lathe({{.013f, 0}, {.010f, .04f}, {.022f, .065f}, {.012f, .085f}, {.016f, .10f}, {0, .135f}}, 5, m, I); }
    else if (l == 1) b.lathe({{.272f, 1.085f}, {.272f, 1.16f}, {.262f, 1.16f}, {.262f, 1.085f}}, 8, {0, AY, 0}, I, O, O + 2 * PI, false);
    b.tint = {60, 62, 68}; const int sg = l == 0 ? 9 : l == 1 ? 5 : 3; for (int k = 0; k < 8; k++) { float a = O + k * PI / 4, H = k % 2 ? .46f : .37f; vec3 o{std::cos(a), std::sin(a), 0}; auto pt = [&](float t) { return at(.276f, a, 1.08f) + o * (.010f * std::sin(PI * t) + (k % 2 ? .085f : .105f) * std::pow(t, 3.2f)) + vec3{0, 0, H * (t - .05f * std::pow(t, 5.f))}; }; for (int s = 0; s < sg; s++) { float t = float(s) / sg, u = float(s + 1) / sg; b.cyl(pt(t), pt(u), .0145f * std::pow(std::max(0.f, 1 - t), .7f) + .002f, .0145f * std::pow(std::max(0.f, 1 - u), .7f) + .002f, l == 0 ? 6 : l == 1 ? 4 : 3, I, false); } if (l < 2) b.lathe({{.0f, -.012f}, {.022f, .0f}, {.024f, .02f}, {.014f, .04f}}, l ? 5 : 7, at(.276f, a, 1.085f), I); }
    { std::vector<vec2> p{{.075f, 1.19f}, {.050f, 1.22f}, {.060f, 1.25f}, {.034f, 1.28f}, {.026f, 1.33f}, {.022f, 1.45f}, {.015f, 1.62f}, {.007f, 1.78f}, {0, 1.86f}}; if (l == 2) p = {{.06f, 1.19f}, {.025f, 1.33f}, {0, 1.86f}}; b.lathe(p, l ? 4 : 8, {0, AY, 0}, I); }
    Mesh m; m.v = std::move(b.v); m.i = std::move(b.i); return m;
}
inline Mesh lanternPanes() {
    MeshBuilder b; const float AY = -.50f, O = PI / 8, g0 = .462f, g1 = .975f, r0 = .170f, r1 = .220f; b.tint = {255, 255, 195}; auto at = [&](float r, float a, float z) { return vec3{r * std::cos(a), AY + r * std::sin(a), z}; };
    for (int q = 0; q < 8; q++) { const float a = O + q * PI / 4, c = a + PI / 4; const vec3 n = normalize(vec3{std::cos(a + PI / 8), std::sin(a + PI / 8), -.11f}); const uint32_t i = b.vert(at(r0, a, g0), n, 0, 0, M_GLOBE); b.vert(at(r0, c, g0), n, 1, 0, M_GLOBE); b.vert(at(r1, c, g1), n, 1, 1, M_GLOBE); b.vert(at(r1, a, g1), n, 0, 1, M_GLOBE); b.i.insert(b.i.end(), {i, i + 1, i + 2, i, i + 2, i + 3}); }
    for (auto& v : b.v) { v.ex[0] = 128; v.ex[1] = 0; v.ex[2] = 255; v.ex[3] = 0; } Mesh m; m.v = std::move(b.v); m.i = std::move(b.i); return m;
}
inline void lanternProtos(World& w) { if (w.proto("hl_lantern") >= 0) return; { Proto p; p.name = "hl_lantern"; p.nlod = 3; for (int l = 0; l < 3; l++) p.lod[l] = lanternMesh(l); p.dist[0] = 13; p.dist[1] = 40; p.dist[2] = 700; p.radius = 2; p.shadow = true; w.addProto(p); } { Proto p; p.name = "hl_lantern_glass"; p.nlod = 1; static_cast<Mesh&>(p.lod[0]) = lanternPanes(); p.dist[0] = 700; p.radius = 2; p.shadow = false; w.addProto(p); } }
// the frosted panes, lit from the bulb behind them by paneGlass() in shaders/lampglass.glsl: 195 in blue
// Hamilton's clear panes and two bulbs carry their own light: brightest a third of the way up, dull at the edges. kind as above
inline void lanternGlass(World& w, const Face& f, float x, float y, float z, int kind, float k) {
    MeshBuilder& b = w.st; b.frame(fp(f, x, y, z), f.yaw, k); const float AY = -.50f, O = PI / 8, g0 = .462f, g1 = .975f, r0 = .170f, r1 = .220f; auto at = [&](float r, float a, float zz) { return vec3{r * std::cos(a), AY + r * std::sin(a), zz}; };
    if (kind != 1) { w.put("hl_lantern_glass", fp(f, x, y, z), f.yaw, 0, 0, {}, k, -1, kind == 2 ? 10.f : kind == 3 ? 9.f : 0.f); b.tint = {}; b.frame({0, 0, 0}); return; }
    b.tint = {255, 238, 206}; const int nu = 3, nv = 8; for (int q = 0; q < 8; q++) { float a = O + q * PI / 4, c = a + PI / 4; vec3 n = normalize(vec3{std::cos(a + PI / 8), std::sin(a + PI / 8), -.11f}); std::vector<uint32_t> Q;
        for (int v = 0; v <= nv; v++) for (int u = 0; u <= nu; u++) { float t = float(v) / nv, s = float(u) / nu, R = mixf(r0, r1, t), zz = mixf(g0, g1, t); uint32_t i = b.vert(mix(at(R, a, zz), at(R, c, zz), s), n, 0, 0, M_SASH); float d = (t - .37f) / (t < .37f ? .36f : .32f), m = 2 * s - 1, core = std::exp(-d * d) * (1 - .5f * m * m), e = .15f + .25f * core; b.v[i].ex[0] = uint8_t(255 * e); b.v[i].ex[1] = 96; b.v[i].ex[2] = b.v[i].ex[3] = 0; Q.push_back(i); }
        for (int v = 0; v < nv; v++) for (int u = 0; u < nu; u++) { uint32_t A = Q[v * (nu + 1) + u], B = A + 1, D = A + nu + 1, C = D + 1; b.i.insert(b.i.end(), {A, B, C, A, C, D}); } }
    if (kind == 1) { b.tint = {255, 236, 196}; for (int e = -1; e <= 1; e += 2) { size_t v0 = b.v.size(); vec3 c{e * .172f * .28f, AY - .235f + e * .02f, .66f + e * .04f}; c = at(.196f, -PI / 2 + e * .22f, .67f + e * .05f); b.lathe({{0, -.040f}, {.026f, -.026f}, {.034f, 0}, {.026f, .026f}, {0, .040f}}, 8, c, M_SASH); for (size_t i = v0; i < b.v.size(); i++) { b.v[i].ex[0] = 255; b.v[i].ex[1] = b.v[i].ex[2] = 0; b.v[i].ex[3] = 128; } } }
    b.tint = {}; b.frame({0, 0, 0});
}
// f: the wall; x, z: where the top of the bracket meets it; y: the wall's own plane in the face's frame
inline void lantern(World& w, const Face& f, float x, float z, int kind = 0, float lm = 230, float y = 0, float r = 3.6f, float k = 1) { lanternProtos(w); w.put("hl_lantern", fp(f, x, y, z), f.yaw, 0, 0, {}, k); lanternGlass(w, f, x, y, z, kind, k); if (kind != 2) light(w, fp(f, x, y - .50f * k, z + .66f * k), {1.f, .56f, .28f}, lm, r); if (kind == 3) w.lights.back().from = .0135f; }      // kind 3: off by day (John Jay, sept 336)
}
