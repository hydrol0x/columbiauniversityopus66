// General Grant National Memorial, John H. Duncan 1891-97, granite of North Jay, Maine. BIN 1057391. Measured from HABS NY-5429 (photogrammetric sheets, floor of the portico 0.00) and
// set by the lidar of 2017: centre (-370.55, 459.1), turned 7.8 degrees, floor at 42.92, terrace at 39.95, top of the cone at 86.5.
// Everything is drawn in the memorial's own frame: x east along the front, y north, z above the floor of the portico; the front looks to -y. Carved parts: tools/blender/b_grant.py.
#include "campus.h"
#include "masonry.h"
#include "lettering.h"
#include "print.h"
#include <array>
#include <functional>
void riversideCut(World& w, const std::vector<vec2>& poly, bool sheets = false); void riversideAdd(World& w, const char* name, const std::vector<SurfTri>& t);      // area_riverside.cpp
namespace {
const float GX = -370.55f, GY = 459.1f, GZ = 42.92f, GA = .13614f, HU = 13.65f, HV = 13.75f;      // half the body: 90'-3" by 89'-7"
const float ZT = -2.97f;                                                                          // the terrace
const vec3 BODY{.620f, .597f, .557f}, CONE{.400f, .380f, .342f}, STEPA{.555f, .528f, .480f};
const Mat G = M_GRANITE_PALE;
vec3 at(float x, float y, float z) { const float c = std::cos(GA), s = std::sin(GA); return {GX + x * c - y * s, GY + x * s + y * c, GZ + z}; }
Tint tone(vec3 a, int id, float amt = .07f) { const float h = hashf(id * 7 + 3, 11) - .5f, g = hashf(id * 3 + 1, 29) - .5f; return stoneTint(a * (1 + 2 * amt * h) * vec3{1 + .02f * g, 1, 1 - .035f * g}); }
struct K {
    World& w; MeshBuilder& b; int s = 0;
    explicit K(World& ww) : w(ww), b(ww.st) { side(0); }
    K(World& ww, MeshBuilder& o) : w(ww), b(o) { side(0); }
    void side(int k) { s = k; b.frame({GX, GY, GZ}, GA + k * PI / 2); }      // 0 south, 1 east, 2 north, 3 west: x runs to the right along the wall seen from outside, y inwards
    float hw() const { return s % 2 ? HV : HU; }
    float d() const { return s % 2 ? HU : HV; }                              // the wall stands at y = -d
    void put(const char* n, float x, float y, float z, float yaw = 0, float sc = 1, Tint t = {}) const { const float a = b.yaw, c = std::cos(a), q = std::sin(a); if (w.proto(n) >= 0) w.put(n, {GX + x * c - y * q, GY + x * q + y * c, GZ + z}, a + yaw, 0, 0, t, sc, .5f); }
    void joints(size_t v0, float ch, float z) { mas::joints(b, v0, ch, GZ + z); }
    void rain(size_t v0, float z) { mas::rain(b, v0, GZ + z + .55f); }      // a little lighter than the house rule: the tomb was washed and stands free
    void q(float x0, float x1, float z0, float z1, float y) { if (x1 - x0 > 1e-3f && z1 - z0 > 1e-3f) b.quad({x0, y, z0}, {x1, y, z0}, {x1, y, z1}, {x0, y, z1}, G); }
    // plain wall of regular courses, drawn by the shader
    void wall(float x0, float x1, float z0, float z1, float y, float ch, float zj, float top) { const size_t v0 = b.v.size(); b.tint = stoneTint(BODY); q(x0, x1, z0, z1, y); joints(v0, ch, zj); rain(v0, top); }
    // one course of long stones: every stone its own tone, a cut joint between them. top(x): upper edge, for the gables
    void course(float x0, float x1, float z0, float z1, float y, int n, int seed, float topZ = 1e9f, const std::function<float(float)>& top = nullptr, vec3 alb = BODY) {
        const size_t v0 = b.v.size(); const float L = (x1 - x0) / n, g = .0045f, e = .007f;
        for (int k = 0; k < n; k++) { const float a = x0 + k * L + (k ? g : 0), c = x0 + (k + 1) * L - (k + 1 < n ? g : 0); auto T = [&](float x) { return top ? top(x) : z1; }; b.tint = tone(alb, seed * 131 + k, .055f); b.quad({a, y, z0}, {c, y, z0}, {c, y, T(c)}, {a, y, T(a)}, G);
            if (k) { const float m = a - g, z = T(m); b.tint = stoneTint(alb * .62f); b.quad({m - g, y, z0}, {m, y + e, z0}, {m, y + e, z}, {m - g, y, z}, G); b.quad({m, y + e, z0}, {m + g, y, z0}, {m + g, y, z}, {m, y + e, z}, G); } }
        if (topZ < 1e8f) rain(v0, topZ);
    }
    void box(vec3 lo, vec3 hi, int skip = 0, vec3 alb = BODY, Mat m = G) { b.tint = stoneTint(alb); b.box(lo, hi, m, skip); }
};
std::vector<vec2> round4(float o = 0) { return {{-HU - o, -HV - o}, {HU + o, -HV - o}, {HU + o, HV + o}, {-HU - o, HV + o}}; }
std::vector<vec2> notFront(float x) { return {{x, -HV}, {HU, -HV}, {HU, HV}, {-HU, HV}, {-HU, -HV}, {-x, -HV}}; }      // round the body, open where the portico stands
void sweepS(K& k, const std::vector<vec2>& p, bool closed, const std::vector<Prof>& pr, vec3 alb = BODY) { k.side(0); k.b.tint = stoneTint(alb); k.b.sweep(p, closed, pr, 0, G); }

void body(World& w) {
    K k(w); auto& b = w.st;
    // plinth: a broad footing, blocks 1.3 m long, cap moulding
    sweepS(k, notFront(9.9f), false, {{.72f, ZT - .4f}, {.72f, -2.50f}, {.66f, -2.45f}, {.21f, -2.44f}}, BODY * .93f);
    for (int s = 0; s < 4; s++) { k.side(s); const float d = k.d() + .21f, h = k.hw() + .21f; if (s) k.course(-h, h, -2.44f, -.62f, -d, 21, 40 + s, -.1f, nullptr, BODY * .96f); else for (int e = -1; e <= 1; e += 2) k.course(e < 0 ? -h : 9.94f, e < 0 ? -9.94f : h, -2.44f, -.62f, -d, 3, 50 + e, -.1f, nullptr, BODY * .96f); }
    sweepS(k, notFront(9.9f), false, {{.21f, -.62f}, {.25f, -.60f}, {.25f, -.55f}, {.29f, -.50f}, {.36f, -.45f}, {.385f, -.42f}, {.385f, -.09f}, {.35f, -.05f}, {.0f, .0f}});
    // walls up to the architrave
    const float ZA = 7.63f, R = 8.55f, DP = 1.06f;
    for (int s = 0; s < 4; s++) {
        k.side(s); const float d = k.d(), h = k.hw();
        if (s) {
            for (int e = -1; e <= 1; e += 2) {
                const float a = e < 0 ? -h : R, c = e < 0 ? -R : h; k.wall(a, c, 0, 1.24f, -d, 1.24f, 0, 7.6f); k.wall(a, c, 1.24f, ZA, -d, .913f, 1.24f, 7.6f);
                const float p0 = e < 0 ? -R - .64f : R, p1 = e < 0 ? -R : R + .64f; { const size_t v0 = b.v.size(); k.box({p0, -d - .10f, 0}, {p1, -d + .01f, 7.12f}, 8 | 16 | 32); k.joints(v0, 1.24f, 0); k.rain(v0, 7.1f); }      // antae with small capitals
                for (int q = 0; q < 4; q++) { const float o = .10f + (const float[4]){.025f, .06f, .10f, .15f}[q], z0 = (const float[5]){7.12f, 7.20f, 7.28f, 7.37f, 7.63f}[q], z1 = (const float[5]){7.12f, 7.20f, 7.28f, 7.37f, 7.63f}[q + 1]; k.box({p0 - o + .10f, -d - o, z0}, {p1 + o - .10f, -d + .01f, z1}, 8); }
                { const size_t v0 = b.v.size(); b.tint = stoneTint(BODY * .97f); const float x = e * R; if (e < 0) b.quad({x, -d, 0}, {x, -d + DP, 0}, {x, -d + DP, ZA}, {x, -d, ZA}, G); else b.quad({x, -d + DP, 0}, {x, -d, 0}, {x, -d, ZA}, {x, -d + DP, ZA}, G); k.joints(v0, .913f, 1.24f); }
            }
            // the back of the recess: five square windows under the architrave
            { const size_t v0 = b.v.size(); b.tint = stoneTint(BODY * .97f); std::vector<Opening> op; for (int q = -2; q <= 2; q++) op.push_back({q * 3.68f, 5.72f, 7.36f, .75f}); b.wall(-R, R, 0, ZA, op, .30f, G, -d + DP); k.joints(v0, .913f, 1.24f); k.rain(v0, 7.6f); }
            k.box({-R, -d + DP - .05f, 5.32f}, {R, -d + DP + .01f, 5.47f}, 1 | 2 | 8);
            for (int q = -2; q <= 2; q++) { const float x = q * 3.68f, y = -d + DP; for (int e = -1; e <= 1; e += 2) k.box({x + (e < 0 ? -.93f : .75f), y - .035f, 5.54f}, {x + (e < 0 ? -.75f : .93f), y + .01f, 7.54f}, 8 | 16); k.box({x - .75f, y - .035f, 7.36f}, {x + .75f, y + .01f, 7.54f}, 1 | 2 | 8 | 32); k.box({x - .75f, y - .035f, 5.54f}, {x + .75f, y + .01f, 5.72f}, 1 | 2 | 8);
                b.tint = {52, 54, 52}; b.quad({x - .75f, y + .24f, 5.72f}, {x + .75f, y + .24f, 5.72f}, {x + .75f, y + .24f, 7.36f}, {x - .75f, y + .24f, 7.36f}, M_GLASS); b.tint = {120, 112, 96}; for (float a : {-.75f, -.03f, .69f}) b.box({x + a, y + .18f, 5.72f}, {x + a + .06f, y + .25f, 7.36f}, M_IRON, 8 | 16 | 32); for (float a : {5.72f, 7.30f}) b.box({x - .75f, y + .185f, a}, {x + .75f, y + .25f, a + .06f}, M_IRON, 1 | 2 | 8); }
            b.tint = stoneTint(BODY * .85f); b.quad({-R, -d + DP, ZA}, {R, -d + DP, ZA}, {R, -d, ZA}, {-R, -d, ZA}, G);      // under the architrave
            b.tint = stoneTint(BODY * .88f); b.quad({-R, -d, .004f}, {R, -d, .004f}, {R, -d + DP, .004f}, {-R, -d + DP, .004f}, G);
            for (float x : {-5.59f, -1.865f, 1.865f, 5.59f}) k.put("grant_doric", x, -d + .80f, 0);
        } else for (int e = -1; e <= 1; e += 2) { const float a = e < 0 ? -h : 8.23f, c = e < 0 ? -8.23f : h; k.wall(a, c, 0, 1.24f, -d, 1.24f, 0, 7.6f); k.wall(a, c, 1.24f, ZA, -d, .913f, 1.24f, 7.6f); }
    }
    // architrave, frieze with fifteen triglyphs, small cornice
    for (int s = 0; s < 4; s++) { k.side(s); const float d = k.d(), h = k.hw(); if (s) k.course(-h, h, ZA, 8.44f, -d, 9, 60 + s, 10.f); else for (int e = -1; e <= 1; e += 2) k.course(e < 0 ? -h : 9.8f, e < 0 ? -9.8f : h, ZA, 8.44f, -d, 2, 70 + e, 10.f); }
    sweepS(k, notFront(9.8f), false, {{0, 8.44f}, {.075f, 8.44f}, {.075f, 8.55f}, {0, 8.55f}});
    for (int s = 0; s < 4; s++) { k.side(s); const float d = k.d(), h = k.hw(), st = (2 * h - .70f) / 14; for (int q = 0; q < 15; q++) { const float x = -h + .35f + q * st; if (!s && std::fabs(x) < 9.9f) continue; k.put("grant_triglyph", x, -d, 8.55f); } if (s) k.course(-h, h, 8.55f, 9.66f, -d, 14, 80 + s, 10.f); else for (int e = -1; e <= 1; e += 2) k.course(e < 0 ? -h : 9.8f, e < 0 ? -9.8f : h, 8.55f, 9.66f, -d, 2, 90 + e, 10.f); }
    sweepS(k, notFront(9.8f), false, {{0, 9.66f}, {.08f, 9.66f}, {.08f, 9.74f}, {.13f, 9.80f}, {.32f, 9.80f}, {.32f, 9.90f}, {.36f, 9.93f}, {.385f, 10.0f}, {.385f, 10.04f}, {0, 10.09f}});
    // attic: four courses, blind panels on three sides, an architrave of three fasciae, a plain band, brackets and the great cornice
    for (int s = 0; s < 4; s++) {
        k.side(s); const float d = k.d(), h = k.hw(); if (!s) { k.wall(-h, h, 10.05f, 13.34f, -d, .823f, 10.05f, 13.3f); continue; }
        k.wall(-h, -2.23f, 10.05f, 13.34f, -d, .823f, 10.05f, 13.3f); k.wall(2.23f, h, 10.05f, 13.34f, -d, .823f, 10.05f, 13.3f); k.wall(-2.23f, 2.23f, 10.05f, 10.90f, -d, .823f, 10.05f, 13.3f); k.wall(-2.23f, 2.23f, 12.72f, 13.34f, -d, .823f, 10.05f, 13.3f); k.wall(-2.23f, 2.23f, 10.90f, 12.72f, -d + .09f, .91f, 10.90f, 13.3f);
        const float X[2] = {2.23f, 2.38f}, Z0[2] = {10.90f, 10.75f}, Z1[2] = {12.72f, 12.87f}; auto P = [&](int o, int c) { return vec3{(c == 0 || c == 3 ? -1.f : 1.f) * X[o], 0, c < 2 ? Z0[o] : Z1[o]}; }; b.tint = stoneTint(BODY);
        for (int c = 0; c < 4; c++) { const int e = (c + 1) % 4; auto V = [&](int o, int i, float y) { vec3 p = P(o, i); p.y = -d + y; return p; }; b.quad(V(1, c, 0), V(1, e, 0), V(1, e, -.05f), V(1, c, -.05f), G); b.quad(V(1, c, -.05f), V(1, e, -.05f), V(0, e, -.05f), V(0, c, -.05f), G); b.quad(V(0, c, -.05f), V(0, e, -.05f), V(0, e, .09f), V(0, c, .09f), G); }
    }
    sweepS(k, round4(), true, {{.0f, 13.34f}, {.035f, 13.35f}, {.035f, 13.53f}, {.07f, 13.54f}, {.07f, 13.76f}, {.105f, 13.77f}, {.105f, 13.86f}, {.14f, 13.90f}, {.215f, 13.98f}, {.235f, 14.0f}, {.235f, 14.05f}, {.02f, 14.08f}});
    for (int s = 0; s < 4; s++) { k.side(s); k.course(-k.hw(), k.hw(), 14.07f, 14.74f, -k.d(), 11, 110 + s, 14.7f, nullptr, BODY * .84f); for (int q = 0; q < 55; q++) { const float x = -k.hw() + 2 * k.hw() * q / 54; k.put("grant_bracket", x, -k.d(), 14.74f); } for (int q = 0; q < 19; q++) k.put("grant_lion", -k.hw() + 2 * k.hw() * q / 18, -k.d() - .945f, 15.60f); }
    sweepS(k, round4(), true, {{0, 14.72f}, {.045f, 14.74f}, {.045f, 14.82f}, {.02f, 14.84f}, {.02f, 15.12f}, {.10f, 15.16f}, {.66f, 15.16f}, {.66f, 15.19f}, {.80f, 15.20f}, {.80f, 15.42f}, {.83f, 15.45f}, {.86f, 15.50f}, {.91f, 15.60f}, {.965f, 15.68f}, {.98f, 15.72f}, {.98f, 15.78f}, {.10f, 15.82f}}, BODY * .92f);
}
float gableS(float x) { const float t = clampf(std::fabs(x) / 10.85f, 0, 1); return 17.93f + .78f * (.55f * (.5f + .5f * std::cos(PI * t)) + .45f * (1 - t * t)); }
float gableN(float x) { return 17.93f + .95f * (1 - clampf(std::fabs(x) / 10.85f, 0, 1)); }
void attic(World& w) {      // parapet, corner blocks, the tablet, roof
    K k(w); auto& b = w.st; const float Z0 = 15.79f, C = 10.9f, D = 2.0f; const Mat ROOF = M_GRAVEL;
    b.tint = {196, 190, 178}; k.side(0); for (int q = 0; q < 32; q++) { auto at = [&](int i, bool rim) { const float a = 2 * PI * i / 32, c = std::cos(a), n = std::sin(a), t = rim ? std::min((HU - .4f) / std::max(std::fabs(c), 1e-4f), (HV - .4f) / std::max(std::fabs(n), 1e-4f)) : 8.6f; return vec3{c * t, n * t, 17.58f}; }; b.quad(at(q, false), at(q, true), at(q + 1, true), at(q + 1, false), ROOF); }      /* open inside the drum: there is the hall of b_grant_hall.cpp */
    for (int s = 0; s < 4; s += 2) {
        k.side(s); auto top = [&](float x) { return s ? gableN(x) : gableS(x); }; k.course(-C, C, Z0, 0, -HV, 16, 130 + s, 17.9f, top); const int N = s ? 2 : 20;
        for (int q = 0; q < N; q++) { const float a = -C + 2 * C * q / N, c = -C + 2 * C * (q + 1) / N, za = top(a), zc = top(c); b.tint = tone(BODY * .88f, 700 + q / 2); const float o = -HV - .07f, h = .13f, i = -HV + D; b.quad({a, -HV, za}, {a, o, za}, {c, o, zc}, {c, -HV, zc}, G); b.quad({a, o, za}, {c, o, zc}, {c, o, zc + h}, {a, o, za + h}, G); b.quad({a, o, za + h}, {c, o, zc + h}, {c, i, zc + h}, {a, i, za + h}, G); b.quad({c, i, 17.5f}, {a, i, 17.5f}, {a, i, za + h}, {c, i, zc + h}, G); }
        for (int e = -1; e <= 1; e += 2) {      // corner blocks
            const float a = e < 0 ? -HU : C, c = e < 0 ? -C : HU; k.box({a, -HV - .05f, Z0}, {c, -HV + D, 18.25f}, 16); k.box({(a + c) / 2 - .68f, -HV - .05f, 18.25f}, {(a + c) / 2 + .68f, -HV + D, 18.40f}, 16); if (!s) k.put("grant_trophy", (a + c) / 2, -HV - .05f, 16.38f);
        }
        if (!s) { k.box({-1.68f, -HV - .02f, 18.55f}, {1.68f, -HV + 1.1f, 19.02f}, 16); k.box({-1.76f, -HV - .10f, 18.88f}, {1.76f, -HV + 1.18f, 19.02f}); }
    }
    for (int s = 1; s < 4; s += 2) { k.side(s); const float h = HV - D; k.course(-h, h, Z0, 17.85f, -HU, 18, 140 + s, 17.8f); const size_t v0 = b.v.size(); k.box({-h, -HU - .06f, 17.85f}, {h, -HU + .52f, 17.98f}, 1 | 2, BODY * .88f); (void)v0; b.tint = stoneTint(BODY * .9f); b.quad({h, -HU + .45f, 17.5f}, {-h, -HU + .45f, 17.5f}, {-h, -HU + .45f, 17.85f}, {h, -HU + .45f, 17.85f}, G); }
    // LET US HAVE PEACE
    k.side(0); k.box({-4.0f, -HV - .62f, 15.72f}, {4.0f, -HV, 16.16f}, 8 | 16); const float y = -HV;
    k.box({-1.40f, y - .20f, 16.16f}, {1.40f, y, 18.02f}, 8 | 16); for (int e = -1; e <= 1; e += 2) k.box({e < 0 ? -1.42f : 1.18f, y - .30f, 16.16f}, {e < 0 ? -1.18f : 1.42f, y - .19f, 18.06f}, 8 | 16); k.box({-1.18f, y - .30f, 17.82f}, {1.18f, y - .19f, 18.06f}, 1 | 2 | 8); k.box({-1.18f, y - .30f, 16.16f}, {1.18f, y - .19f, 16.34f}, 1 | 2 | 8 | 16);
    k.put("grant_peace", 0, y - .20f, 16.34f); k.put("grant_figure_w", -1.42f, y, 16.16f); k.put("grant_figure_e", 1.42f, y, 16.16f);
}
// ---- the round parts -----------------------------------------------------------------------------------------------------------------------------------------------
const int BAYS = 28; const float DA = 2 * PI / BAYS;
struct Drum { K& k; MeshBuilder& b;
    vec3 P(float r, float a, float z) const { return {r * std::cos(a), r * std::sin(a), z}; }
    void strip(float r0, float z0, float r1, float z1, float a0, float a1, vec3 n0, vec3 n1) { const float L = std::fabs(z1 - z0) + std::fabs(r1 - r0); (void)L; uint32_t i[4]; const float u0 = a0 * 10, u1 = a1 * 10; i[0] = b.vert(P(r0, a0, z0), n0, u0, GZ + z0, G); i[1] = b.vert(P(r0, a1, z0), n1, u1, GZ + z0, G); i[2] = b.vert(P(r1, a1, z1), n1, u1, GZ + z1, G); i[3] = b.vert(P(r1, a0, z1), n0, u0, GZ + z1, G); b.i.insert(b.i.end(), {i[0], i[1], i[2], i[0], i[2], i[3]}); }
    void wall(float r, float z0, float z1, float a0, float a1, float r1 = -1) { if (r1 < 0) r1 = r; const float dz = z1 - z0, dr = r1 - r, l = std::sqrt(dz * dz + dr * dr), nr = dz / l, nz = -dr / l; strip(r, z0, r1, z1, a0, a1, {nr * std::cos(a0), nr * std::sin(a0), nz}, {nr * std::cos(a1), nr * std::sin(a1), nz}); }
    // a course of n stones round the drum; gaps: angles (centre, half) left open
    void course(float r, float z0, float z1, int n, float ph, int seed, vec3 alb, float top, const std::vector<vec2>& gaps = {}, float step = .0755f) {
        const size_t v0 = b.v.size(); const float g = .0045f / r, e = .007f; auto open = [&](float a) { for (auto& q : gaps) if (std::fabs(std::remainder(a - q.x, 2 * PI)) < q.y) return true; return false; };
        for (int j = 0; j < n; j++) { const float A = ph + 2 * PI * j / n, B = ph + 2 * PI * (j + 1) / n; std::vector<float> c{A + g}; const int m = std::max(1, int(std::ceil((B - A) / step - .01f))); for (int q = 1; q < m; q++) c.push_back(A + (B - A) * q / m); for (auto& q : gaps) for (float t : {q.x - q.y, q.x + q.y}) { const float a = A + std::remainder(t - A - PI, 2 * PI) + PI; if (a > A + g + .002f && a < B - g - .002f) c.push_back(a); } c.push_back(B - g); std::sort(c.begin(), c.end());
            b.tint = tone(alb, seed * 97 + j, .06f); for (size_t q = 0; q + 1 < c.size(); q++) if (c[q + 1] - c[q] > 1e-4f && !open((c[q] + c[q + 1]) / 2)) wall(r, z0 + .0045f, z1 - .0045f, c[q], c[q + 1]);
            if (!open(B)) { b.tint = stoneTint(alb * .62f); const vec3 na{std::cos(B - g), std::sin(B - g), 0}, nb{std::cos(B + g), std::sin(B + g), 0}; const vec3 m0 = P(r - e, B, z0), m1 = P(r - e, B, z1); (void)na; (void)nb; b.quad(P(r, B - g, z0), m0, m1, P(r, B - g, z1), G); b.quad(m0, P(r, B + g, z0), P(r, B + g, z1), m1, G); } }
        b.tint = stoneTint(alb * .62f); for (int q = 0; q < 84; q++) { const float a = 2 * PI * q / 84, c = 2 * PI * (q + 1) / 84; if (!open((a + c) / 2)) { wall(r - e, z1, z1 + .005f, a, c, r); wall(r, z1 - .005f, z1, a, c, r - e); } }
        k.rain(v0, top);
    }
    void ring(const std::vector<vec2>& p, vec3 alb, int seg = 84) { b.tint = stoneTint(alb); b.lathe(p, seg, {0, 0, 0}, G); }
};
void rotunda(World& w) {
    K k(w); auto& b = w.st; Drum D{k, b}; k.side(0);
    // lower drum: five courses of long stones and twelve windows
    std::vector<vec2> win; for (int q = 0; q < 4; q++) for (float o : {-.4385f, 0.f, .4385f}) win.push_back({q * PI / 2 + o, .0655f}); const float R = 10.3f, z[6] = {17.58f, 18.72f, 19.61f, 20.52f, 21.41f, 22.31f};
    for (int r = 0; r < 5; r++) D.course(R, z[r], z[r + 1], 26, .06f + (r % 2) * .1208f, 200 + r, BODY, 22.2f, r < 3 ? win : std::vector<vec2>{});
    for (auto& q : win) {      // the course beside a window head is made up by its lintel, two metres long
        const float a = q.x, h = q.y; b.tint = stoneTint(BODY * .97f); for (int e = 0; e < 2; e++) { const float a0 = a + (e ? 0 : -h), a1 = a + (e ? h : 0); D.wall(R, 20.0f, 20.525f, a0, a1); }
        const vec3 A0 = D.P(R, a - h, 0), A1 = D.P(R, a + h, 0), I0 = D.P(R - .42f, a - h, 0), I1 = D.P(R - .42f, a + h, 0); auto U = [](vec3 p, float zz) { p.z = zz; return p; }; const float z0 = 17.95f, z1 = 20.0f;
        b.quad(U(A0, z0), U(I0, z0), U(I0, z1), U(A0, z1), G); b.quad(U(I1, z0), U(A1, z0), U(A1, z1), U(I1, z1), G); b.quad(U(I0, z1), U(I1, z1), U(A1, z1), U(A0, z1), G); b.quad(U(A0, z0), U(A1, z0), U(I1, z0), U(I0, z0), G); b.quad(U(A0, 17.55f), U(A1, 17.55f), U(A1, z0), U(A0, z0), G);
        const float yaw = a + PI / 2; const vec3 c = D.P(R - .30f, a, z0); k.put("grant_window", c.x, c.y, c.z, yaw);
    }
    D.ring({{R, 22.31f}, {R + .05f, 22.33f}, {R + .06f, 22.40f}, {R + .14f, 22.47f}, {R + .20f, 22.52f}, {R + .20f, 22.79f}, {R + .17f, 22.82f}, {8.0f, 22.84f}}, BODY * .80f);
    // half cones of sheet metal over the heads of the two stairs, on the south side
    for (int e = -1; e <= 1; e += 2) { const vec3 c{e * 7.35f, -7.35f, 17.58f}; b.tint = {214, 216, 212}; const int N = 14; for (int q = 0; q < N; q++) { const float a0 = 2 * PI * q / N, a1 = 2 * PI * (q + 1) / N; const vec3 p{c.x + 1.42f * std::cos(a0), c.y + 1.42f * std::sin(a0), c.z}, r{c.x + 1.42f * std::cos(a1), c.y + 1.42f * std::sin(a1), c.z}; if (std::hypot(p.x, p.y) < R - .8f && std::hypot(r.x, r.y) < R - .8f) continue; b.tri(p, r, {c.x, c.y, 19.55f}, M_PAINT); } }
    // the wall behind the colonnade: piers behind the columns, between them panels with a pierced slab at the top
    const float RP = 8.22f, RW = 8.13f, ZF = 22.84f, ZG = 27.46f, ZC = 29.6f, hp = .038f;
    for (int q = 0; q < BAYS; q++) {
        const float a = q * DA, c = a + DA / 2; { const size_t v0 = b.v.size(); b.tint = tone(BODY, 900 + q, .04f); D.wall(RP, ZF, ZC + .4f, c - hp, c); D.wall(RP, ZF, ZC + .4f, c, c + hp); b.tint = stoneTint(BODY * .95f); const float x0 = c - DA + hp, x1 = c - hp; D.wall(RW, ZF, ZG, x0, a); D.wall(RW, ZF, ZG, a, x1); D.wall(RW, 29.05f, ZC + .4f, x0, a); D.wall(RW, 29.05f, ZC + .4f, a, x1); for (int e = 0; e < 2; e++) { const float t = e ? x1 : x0; const vec3 o0 = D.P(RP, t, ZF), o1 = D.P(RP, t, ZC + .4f), i0 = D.P(RW - .12f, t, ZF), i1 = D.P(RW - .12f, t, ZC + .4f); if (e) b.quad(i0, o0, o1, i1, G); else b.quad(o0, i0, i1, o1, G); } for (size_t v = v0; v < b.v.size(); v++) b.v[v].ex[2] = uint8_t(230); k.rain(v0, 29.4f); }
        const vec3 g = D.P(RW - .02f, a, ZG); k.put("grant_grille", g.x, g.y, g.z, a + PI / 2); const vec3 m = D.P(9.78f, c, ZF); k.put("grant_ionic", m.x, m.y, m.z, c + PI / 2);
        { const float t = c; const vec3 u{std::cos(t), std::sin(t), 0}, n{-u.y, u.x, 0}; const float hb = .26f; auto V = [&](float r, float s, float zz) { return vec3{u.x * r + n.x * s, u.y * r + n.y * s, zz}; }; b.tint = stoneTint(BODY * .9f); b.quad(V(8.2f, -hb, 29.62f), V(9.4f, -hb, 29.62f), V(9.4f, -hb, 30.0f), V(8.2f, -hb, 30.0f), G); b.quad(V(9.4f, hb, 29.62f), V(8.2f, hb, 29.62f), V(8.2f, hb, 30.0f), V(9.4f, hb, 30.0f), G); b.quad(V(8.2f, hb, 29.62f), V(9.4f, hb, 29.62f), V(9.4f, -hb, 29.62f), V(8.2f, -hb, 29.62f), G); }
        for (int e = 0; e < 3; e++) { const float t = a + (e - 1) * DA / 3; const vec3 l = D.P(10.80f, t, 31.0f), p = D.P(10.92f, t, 31.25f); k.put("grant_lion", l.x, l.y, l.z, t + PI / 2, .86f); k.put("grant_palmette", p.x, p.y, p.z, t + PI / 2); }
    }
    const int BH = 84; D.ring({{9.36f, 30.0f}, {9.36f, 29.6f}, {10.18f, 29.6f}, {10.18f, 29.70f}, {10.215f, 29.71f}, {10.215f, 29.85f}, {10.25f, 29.86f}, {10.25f, 30.01f}, {10.29f, 30.04f}, {10.37f, 30.10f}, {10.39f, 30.14f}, {10.24f, 30.16f}}, BODY * .93f, BH); D.ring({{8.0f, 30.0f}, {9.40f, 30.0f}}, BODY * .55f, 56);
    D.course(10.24f, 30.15f, 30.76f, 28, .02f, 220, BODY * .88f, 30.7f); D.ring({{10.24f, 30.75f}, {10.30f, 30.76f}, {10.30f, 30.80f}, {10.66f, 30.84f}, {10.66f, 30.90f}, {10.69f, 30.93f}, {10.72f, 31.00f}, {10.80f, 31.10f}, {10.92f, 31.18f}, {10.96f, 31.20f}, {10.96f, 31.26f}, {8.2f, 31.42f}}, BODY * .82f, BH);
    // upper drum with twenty-eight fasces
    const float RU = 8.22f; D.course(RU, 31.40f, 32.42f, 28, 0, 230, BODY * .95f, 34.6f); D.ring({{RU, 32.42f}, {RU + .25f, 32.42f}, {RU + .25f, 32.62f}, {RU + .20f, 32.66f}, {RU, 32.66f}}, BODY * .9f);
    for (int q = 0; q < BAYS; q++) { const float a = q * DA, c = a + DA / 2; const vec3 f = D.P(RU + .02f, c, 32.40f); k.put("grant_fasces", f.x, f.y, f.z, c + PI / 2); b.tint = tone(BODY, 960 + q, .05f); const size_t v0 = b.v.size(); const float o = .052f, z0 = 32.86f, z1 = 34.36f, x0 = c - DA, x1 = c;
        for (int e = 0; e < 2; e++) { const float p = e ? a : x0, r = e ? x1 : a; D.wall(RU, 32.66f, 34.72f, p, r); } D.wall(RU + .07f, z0, z1, a - o, a); D.wall(RU + .07f, z0, z1, a, a + o); for (int e = 0; e < 2; e++) { const float t = e ? a + o : a - o; const vec3 p0 = D.P(RU, t, z0), p1 = D.P(RU, t, z1), r0 = D.P(RU + .07f, t, z0), r1 = D.P(RU + .07f, t, z1); if (e) b.quad(r0, p0, p1, r1, G); else b.quad(p0, r0, r1, p1, G); }
        b.quad(D.P(RU, a - o, z1), D.P(RU + .07f, a - o, z1), D.P(RU + .07f, a + o, z1), D.P(RU, a + o, z1), G); b.quad(D.P(RU + .07f, a - o, z0), D.P(RU, a - o, z0), D.P(RU, a + o, z0), D.P(RU + .07f, a + o, z0), G); k.rain(v0, 34.7f); }
    D.ring({{RU, 34.70f}, {RU + .26f, 34.72f}, {RU + .26f, 34.92f}, {RU + .30f, 34.94f}, {RU + .36f, 35.0f}, {RU + .45f, 35.08f}, {RU + .47f, 35.11f}, {RU + .47f, 35.22f}, {RU - .24f, 35.27f}}, BODY * .84f, BH);
    // the cone: sixteen steps, each with a small lip; a ridge of lappets on the four axes
    const float R0 = 7.98f, DR = .4485f, ZS = 35.25f, DZ = .4630f; for (int q = 0; q < 16; q++) {
        const float r = R0 - DR * q, z0 = ZS + DZ * q, z1 = z0 + DZ; const int seg = q < 6 ? 84 : q < 12 ? 56 : 28, n = std::max(6, int(2 * PI * r / 1.45f)); const vec3 al = CONE * (1.f + .12f * (hashf(q, 5) - .5f));
        for (int s = 0; s < seg; s++) { const float a0 = 2 * PI * s / seg, a1 = 2 * PI * (s + 1) / seg; b.tint = tone(al, q * 131 + int((s + .5f) / seg * n + (q % 2) * .5f), .13f); D.wall(r, z0, z1 - .10f, a0, a1); D.wall(r + .035f, z1 - .10f, z1, a0, a1); b.tint = stoneTint(al * .82f); D.wall(r + .035f, z1, z1 + .012f, a0, a1, r - DR); }
        for (int e = 0; e < 4 && q < 16; e++) { const float a = e * PI / 2; const vec3 u{std::cos(a), std::sin(a), 0}, n2{-u.y, u.x, 0}; auto V = [&](float rr, float s, float zz) { return vec3{u.x * rr + n2.x * s, u.y * rr + n2.y * s, zz}; }; const float h = .155f, r1 = r + .06f, r2 = r - DR + .03f, za = z1 - .02f, zb = z1 + .13f, zc = z1 + .20f; b.tint = tone(CONE * 1.2f, q * 5 + e); b.quad(V(r1, -h, za - .10f), V(r1, h, za - .10f), V(r1, h, za + .08f), V(r1, -h, za + .08f), G); b.tri(V(r1, -h, za + .08f), V(r1, h, za + .08f), V(r1, 0, za + .19f), G); b.quad(V(r1, h, za - .10f), V(r2, h, z1), V(r2, h, zb), V(r1, h, za + .08f), G); b.quad(V(r2, -h, z1), V(r1, -h, za - .10f), V(r1, -h, za + .08f), V(r2, -h, zb), G); b.quad(V(r1, 0, za + .19f), V(r1, h, za + .08f), V(r2, h, zb), V(r2, 0, zc + .02f), G); b.quad(V(r1, -h, za + .08f), V(r1, 0, za + .19f), V(r2, 0, zc + .02f), V(r2, -h, zb), G); }
    }
    D.ring({{.92f, 42.62f}, {.86f, 42.70f}, {.86f, 43.12f}, {.94f, 43.18f}, {.99f, 43.24f}, {.99f, 43.36f}, {.90f, 43.40f}, {.90f, 43.55f}, {.80f, 43.62f}, {0, 43.66f}}, CONE * 1.35f, 28);
}
void portico(World& w) {
    K k(w); auto& b = w.st; k.side(0); const float YF = -17.55f, X = 9.90f, ZA = 7.63f, YB = -9.85f, XI = 8.23f, F2 = .16f;
    const float cx[6] = {-9.10f, -5.78f, -1.93f, 1.93f, 5.78f, 9.10f}; for (float x : cx) k.put("grant_doric", x, -16.96f, 0); for (int q = 1; q < 5; q++) k.put("grant_doric", cx[q], -12.96f, 0);
    // antae that answer the end columns
    for (int e = -1; e <= 1; e += 2) { const float a = e < 0 ? -9.85f : 8.35f; const size_t v0 = b.v.size(); k.box({a, -HV - .34f, 0}, {a + 1.5f, -HV + .01f, 7.12f}, 8 | 16 | 32); k.joints(v0, .913f, 1.24f); for (int q = 0; q < 4; q++) { const float o = (const float[4]){.03f, .07f, .11f, .15f}[q], z0 = (const float[5]){7.12f, 7.20f, 7.28f, 7.37f, 7.63f}[q], z1 = (const float[5]){7.12f, 7.20f, 7.28f, 7.37f, 7.63f}[q + 1]; k.box({a - o, -HV - .34f - o, z0}, {a + 1.5f + o, -HV + .01f, z1}, 8); } }
    // the porch: side walls, back wall with the door, steps up to its floor
    for (int e = -1; e <= 1; e += 2) { const size_t v0 = b.v.size(); b.tint = stoneTint(BODY * .97f); const float x = e * XI; if (e < 0) b.quad({x, -HV, 0}, {x, YB, 0}, {x, YB, 9.0f}, {x, -HV, 9.0f}, G); else b.quad({x, YB, 0}, {x, -HV, 0}, {x, -HV, 9.0f}, {x, YB, 9.0f}, G); k.joints(v0, .913f, 1.24f); }
    { const size_t v0 = b.v.size(); b.tint = stoneTint(BODY * .97f); b.wall(-XI, XI, F2, 9.0f, {{0, F2, 5.42f, 1.20f}}, .42f, G, YB); k.joints(v0, .913f, 1.24f); }
    k.box({-1.21f, YB + .02f, F2 - .02f}, {1.21f, YB + .45f, .30f}, 8 | 16); /* the leaves stand open: b_grant_hall.cpp */
    for (int e = -1; e <= 1; e += 2) { const float a = e < 0 ? -1.62f : 1.20f; k.box({a, YB - .07f, F2}, {a + .42f, YB + .01f, 5.84f}, 8 | 16); k.box({e < 0 ? -1.70f : 1.62f, YB - .12f, F2}, {e < 0 ? -1.62f : 1.70f, YB + .01f, 5.92f}, 8 | 16); } k.box({-1.20f, YB - .07f, 5.42f}, {1.20f, YB + .01f, 5.84f}, 1 | 2 | 8 | 32); k.box({-1.62f, YB - .12f, 5.84f}, {1.62f, YB + .01f, 5.92f}, 1 | 2 | 8);
    { const float zq[6] = {6.40f, 6.66f, 6.72f, 6.79f, 6.92f, 6.98f}, oq[5] = {.05f, .12f, .20f, .30f, .34f}; for (int q = 0; q < 5; q++) k.box({-1.70f - oq[q] * .6f, YB - oq[q], zq[q]}, {1.70f + oq[q] * .6f, YB + .01f, zq[q + 1]}, 8); }
    // three lines over the door, cut shallow into the granite; a glazed screen in stepped frames of brown metal in the opening, two leaves under a heavy bar, notices on them, a mat before it (photographs of March 2026; the mat: 2011)
    { b.tint = {}; Type t; t.face = T_ROMAN; t.cut = INCISED; t.depth = .004f; t.m = G; t.ink = {150, 143, 130}; t.track = .10f; t.cap = .082f; const char* L[3] = {"VLYSSES S GRANT", "BORN APRIL XXVII MDCCCXXII", "DIED JVLY XXIII MDCCCLXXXV"}; const float fit[3] = {1.55f, 2.50f, 2.60f}; k.box({-1.42f, YB - .012f, 5.93f}, {1.42f, YB + .01f, 6.385f}, 8); /* one long stone, no joint through the letters */ for (int q = 0; q < 3; q++) { t.fit = fit[q]; type(b, ahead(0, YB - .015f, 6.26f - .125f * q), L[q], t); }
      const size_t v0 = b.v.size(); const Tint MET{92, 80, 74}; const float y0 = YB + .05f, z0 = .30f, z1 = 5.42f, zt = 2.52f, X0 = 1.20f; auto fr = [&](float w0, float w1, float y, float d) { b.tint = MET; b.box({-X0 + w0, y, z0}, {-X0 + w1, y + d, z1 - w0}, M_SASH, 48); b.box({X0 - w1, y, z0}, {X0 - w0, y + d, z1 - w0}, M_SASH, 48); b.box({-X0 + w0, y, z1 - w1}, {X0 - w0, y + d, z1 - w0}, M_SASH); }; fr(0, .055f, y0, .16f); fr(.055f, .10f, y0 + .03f, .13f); fr(.10f, .145f, y0 + .06f, .10f); const float I = X0 - .145f; b.tint = MET; b.box({-I, y0 + .05f, zt - .07f}, {I, y0 + .15f, zt + .07f}, M_SASH, 3); b.box({-I, y0 + .035f, zt - .03f}, {I, y0 + .05f, zt + .03f}, M_SASH, 3 | 8); b.tint = {40, 42, 44}; b.box({-.004f, y0 + .09f, zt + .07f}, {.004f, y0 + .11f, z1 - .145f}, M_SASH, 48);
      for (int e = -1; e <= 1; e += 2) { const float a = e < 0 ? -I : .004f, c = e < 0 ? -.004f : I; b.tint = {54, 50, 48}; b.box({a, y0 + .075f, z0 + .01f}, {a + .045f, y0 + .115f, zt - .07f}, M_SASH, 48); b.box({c - .045f, y0 + .075f, z0 + .01f}, {c, y0 + .115f, zt - .07f}, M_SASH, 48); b.box({a + .045f, y0 + .075f, z0 + .01f}, {c - .045f, y0 + .115f, z0 + .11f}, M_SASH, 3); b.box({a + .045f, y0 + .075f, zt - .13f}, {c - .045f, y0 + .115f, zt - .07f}, M_SASH, 3); b.tint = {150, 140, 126}; b.cyl({e * .075f, y0 + .03f, 1.12f}, {e * .075f, y0 + .03f, 1.52f}, .012f, .012f, 10, M_BRONZE); for (float z : {1.14f, 1.50f}) b.cyl({e * .075f, y0 + .03f, z}, {e * .075f, y0 + .08f, z}, .008f, .008f, 8, M_BRONZE, false); }
      for (size_t q = v0; q < b.v.size(); q++) b.v[q].ex[1] = 77;      // the hall behind can still be walked into
      auto& g = w.gl; const float yaw = b.yaw; g.frame({GX, GY, GZ}, yaw); g.tint = {116, 126, 122}; const float yg = y0 + .10f; g.quad({-I, yg, zt + .07f}, {I, yg, zt + .07f}, {I, yg, z1 - .145f}, {-I, yg, z1 - .145f}, M_GLASS); g.quad({-I + .045f, yg, z0 + .11f}, {I - .045f, yg, z0 + .11f}, {I - .045f, yg, zt - .13f}, {-I + .045f, yg, zt - .13f}, M_GLASS); g.tint = {}; g.frame({0, 0, 0});
      if (w.proto("notice_paper") >= 0) for (vec2 q : {vec2{-.42f, 1.75f}, {.52f, 1.86f}, {.52f, 1.54f}}) w.put("notice_paper", at(q.x, y0 + .096f, q.y), GA, 0, 0, {}, 1, -1, 0, 77);
      b.tint = {112, 30, 34}; b.box({-.90f, YB - 1.30f, F2 + .001f}, {.90f, YB - .20f, F2 + .013f}, M_FABRIC, 16); b.tint = {30, 28, 28}; b.box({-.93f, YB - 1.33f, F2 + .001f}, {.93f, YB - .17f, F2 + .010f}, M_RUBBER, 16); b.tint = {}; }
    // floors of long slabs
    auto slabs = [&](float x0, float x1, float y0, float y1, float z, int nx, int ny, int seed) { for (int j = 0; j < ny; j++) for (int i = 0; i <= nx; i++) { const float o = (j % 2) * .5f; const float a = clampf((i + o - .5f * (ny > 1)) / nx, 0, 1), c = clampf((i + 1 + o - .5f * (ny > 1)) / nx, 0, 1); (void)o; const float xa = mixf(x0, x1, a), xc = mixf(x0, x1, c), ya = mixf(y0, y1, float(j) / ny), yc = mixf(y0, y1, float(j + 1) / ny); if (xc - xa < .01f) continue; b.tint = tone(STEPA * .97f, seed + j * 17 + i, .09f); const float d = .0045f; b.quad({xa + d, ya + d, z}, {xc - d, ya + d, z}, {xc - d, yc - d, z}, {xa + d, yc - d, z}, M_STEP); } b.tint = {84, 80, 73}; b.quad({x0, y0, z - .007f}, {x1, y0, z - .007f}, {x1, y1, z - .007f}, {x0, y1, z - .007f}, M_STEP); };      // open joints between the slabs
    slabs(-X - .05f, X + .05f, -17.70f, -14.05f, 0, 9, 3, 300); slabs(-XI, XI, -14.05f, YB, F2, 7, 3, 340); b.tint = stoneTint(STEPA); b.quad({-XI, -14.05f, 0}, {XI, -14.05f, 0}, {XI, -14.05f, F2}, {-XI, -14.05f, F2}, M_STEP);
    // entablature: beams over both rows, a coffered ceiling, ten wreaths between eleven triglyphs
    const std::vector<vec2> U{{-X, -HV + .02f}, {-X, YF}, {X, YF}, {X, -HV + .02f}}; k.side(0);
    k.course(-X, X, ZA, 8.44f, YF, 5, 400, 10.2f); for (int e = 0; e < 2; e++) { k.b.frame(at(0, 0, 0), GA + (e ? PI / 2 : -PI / 2)); /* the flanks */ const float y0 = e ? YF : HV, y1 = e ? -HV : -YF; k.course(y0, y1, ZA, 8.44f, -X, 1, 410 + e, 10.2f); k.course(y0, y1, 8.55f, 9.66f, -X, 2, 414 + e, 10.2f); for (float t : {17.20f, 15.30f}) k.put("grant_triglyph", e ? -t : t, -X, 8.55f); k.put("grant_wreath", e ? -16.25f : 16.25f, -X, 9.11f); } k.side(0);
    k.course(-X, X, 8.55f, 9.66f, YF, 10, 420, 10.2f); for (int q = 0; q < 11; q++) k.put("grant_triglyph", -X + .35f + q * (2 * X - .70f) / 10, YF, 8.55f); for (int q = 0; q < 10; q++) k.put("grant_wreath", -X + .35f + (q + .5f) * (2 * X - .70f) / 10, YF, 9.11f);
    sweepS(k, U, false, {{0, 8.44f}, {.075f, 8.44f}, {.075f, 8.55f}, {0, 8.55f}}); sweepS(k, U, false, {{0, 9.66f}, {.10f, 9.66f}, {.10f, 9.74f}, {.15f, 9.80f}, {.44f, 9.84f}, {.44f, 9.98f}, {.47f, 10.01f}, {.50f, 10.08f}, {.57f, 10.18f}, {.60f, 10.20f}, {.60f, 10.27f}, {-.5f, 10.31f}}, BODY * .92f);
    auto beam = [&](float x0, float x1, float y0, float y1) { k.box({x0, y0, ZA}, {x1, y1, 8.90f}, 32, BODY * .9f); }; { b.tint = stoneTint(BODY * .85f); b.quad({-X, YF + 1.18f, ZA}, {X, YF + 1.18f, ZA}, {X, YF, ZA}, {-X, YF, ZA}, G); b.quad({X, YF + 1.18f, ZA}, {-X, YF + 1.18f, ZA}, {-X, YF + 1.18f, 8.9f}, {X, YF + 1.18f, 8.9f}, G); for (int e = -1; e <= 1; e += 2) { const float a = e < 0 ? -X : 8.72f; b.quad({a, -HV, ZA}, {a + 1.18f, -HV, ZA}, {a + 1.18f, YF + 1.18f, ZA}, {a, YF + 1.18f, ZA}, G); const float x = e * 8.72f; if (e < 0) b.quad({x, YF + 1.18f, ZA}, {x, -HV, ZA}, {x, -HV, 8.9f}, {x, YF + 1.18f, 8.9f}, G); else b.quad({x, -HV, ZA}, {x, YF + 1.18f, ZA}, {x, YF + 1.18f, 8.9f}, {x, -HV, 8.9f}, G); } }
    beam(-XI, XI, -13.55f, -12.37f); for (int q = 1; q < 5; q++) { beam(cx[q] - .55f, cx[q] + .55f, YF + 1.18f, -13.55f); beam(cx[q] - .55f, cx[q] + .55f, -12.37f, YB); }
    b.tint = stoneTint(BODY * .8f); b.quad({-X, YB, 8.88f}, {X, YB, 8.88f}, {X, YF, 8.88f}, {-X, YF, 8.88f}, G);
    // roof, a low wall and blocks over the columns
    b.tint = {188, 182, 170}; b.quad({-X + .3f, YF + .5f, 10.70f}, {X - .3f, YF + .5f, 10.70f}, {X - .3f, -HV + .02f, 10.70f}, {-X + .3f, -HV + .02f, 10.70f}, M_GRAVEL); for (float x : cx) k.box({x - .62f, YF + .02f, 10.28f}, {x + .62f, YF + 1.20f, 10.96f}, 16, BODY * .96f);
    for (int q = 0; q < 5; q++) k.box({cx[q] + .62f, YF + .42f, 10.28f}, {cx[q + 1] - .62f, YF + .80f, 10.74f}, 1 | 2 | 16, BODY * .6f); for (int e = -1; e <= 1; e += 2) k.box({e < 0 ? -9.72f : 9.36f, YF + 1.20f, 10.28f}, {e < 0 ? -9.36f : 9.72f, -HV + .01f, 10.76f}, 4 | 8 | 16, BODY * .9f);
}
// ---- steps and cheeks ----------------------------------------------------------------------------------------------------------------------------------------------
void stairs(World& w, bool draw) {      // draw false: only the floors to walk on, while the ground is loaded
    MeshBuilder none; K k(w, draw ? w.st : none); auto& b = k.b; k.side(0); std::vector<SurfTri> spare; auto& W = draw ? spare : w.ground["rp_grantwalk"];
    auto walk = [&](float x0, float x1, float y0, float y1, float z0, float z1) { const vec3 a = at(x0, y0, z0), c = at(x1, y0, z0), d = at(x1, y1, z1), e = at(x0, y1, z1); W.push_back({a, c, d}); W.push_back({a, d, e}); };
    auto row = [&](float hx, float y0, float y1, float zb, float zt, int seed, float len = 2.6f) {      // one step cut from long stones
        const int n = std::max(3, int(2 * hx / len + .5f)); auto cut = [&](int q) { return q <= 0 ? -hx : q >= n ? hx : -hx + 2 * hx * q / n + len * .25f * (hashf(seed, q) - .5f); };
        for (int q = 0; q < n; q++) { const float a = cut(q) + (q ? .003f : 0), c = cut(q + 1) - (q + 1 < n ? .003f : 0); b.tint = tone(STEPA, seed * 37 + q, .10f); const float zs = zt - .004f * hashf(seed, q + 40); b.quad({a, y0, zb}, {c, y0, zb}, {c, y0, zs - .012f}, {a, y0, zs - .012f}, M_STEP); b.quad({a, y0, zs - .012f}, {c, y0, zs - .012f}, {c, y0 + .012f, zs}, {a, y0 + .012f, zs}, M_STEP); b.quad({a, y0 + .012f, zs}, {c, y0 + .012f, zs}, {c, y1, zs}, {a, y1, zs}, M_STEP); }
        walk(-hx, hx, y0, y1, zt, zt);
    };
    const float R = .155f, Y3[3] = {-32.52f, -32.08f, -31.62f}, H3[3] = {9.78f, 9.33f, 8.88f};
    for (int q = 0; q < 3; q++) { const float zt = ZT + R * (q + 1), y1 = q < 2 ? Y3[q + 1] : -31.18f; row(H3[q], Y3[q], y1, zt - R - .05f, zt, 500 + q); for (int e = -1; e <= 1; e += 2) { const float x0 = e < 0 ? -H3[q] : (q < 2 ? H3[q + 1] : 8.2f), x1 = e < 0 ? (q < 2 ? -H3[q + 1] : -8.2f) : H3[q]; b.tint = tone(STEPA, 520 + q * 2 + e, .08f); const float xo = e * H3[q]; if (e < 0) b.quad({xo, -31.1f, zt - R - .05f}, {xo, Y3[q], zt - R - .05f}, {xo, Y3[q], zt}, {xo, -31.1f, zt}, M_STEP); else b.quad({xo, Y3[q], zt - R - .05f}, {xo, -31.1f, zt - R - .05f}, {xo, -31.1f, zt}, {xo, Y3[q], zt}, M_STEP); if (y1 < -31.1f) { b.quad({x0, y1, zt}, {x1, y1, zt}, {x1, -31.1f, zt}, {x0, -31.1f, zt}, M_STEP); walk(x0, x1, y1, -31.1f, zt, zt); } } }
    float z = ZT + 3 * R; const float HX = 8.2f; for (int q = 0; q < 7; q++) { const float y0 = -31.18f + .447f * q, y1 = q < 6 ? y0 + .447f : -27.9f; row(HX, y0, y1, z - .01f, z + R, 530 + q); z += R; }
    const float ZL = z; const float ZU = -1.28f; const int N = 5; for (int r = 0; r < 4; r++) for (int q = 0; q < N; q++) { const float o = (r % 2) * .5f, a = clampf((q + o - .25f) / N, 0, 1), c = clampf((q + 1 + o - .25f) / N, 0, 1); if (q == 0 && a > 0) {} const float xa = mixf(-HX, HX, q ? a : 0), xc = mixf(-HX, HX, q + 1 < N ? c : 1), ya = mixf(-27.9f, -21.02f, r / 4.f), yc = mixf(-27.9f, -21.02f, (r + 1) / 4.f), za = mixf(ZL, ZU, r / 4.f), zc = mixf(ZL, ZU, (r + 1) / 4.f); b.tint = tone(STEPA * 1.02f, 560 + r * 11 + q, .10f); b.quad({xa + .003f, ya + .003f, za}, {xc - .003f, ya + .003f, za}, {xc - .003f, yc, zc}, {xa + .003f, yc, zc}, M_STEP); }
    walk(-HX, HX, -27.9f, -21.02f, ZL, ZU); z = ZU; for (int q = 0; q < 8; q++) { const float y0 = -21.02f + .474f * q, r = -ZU / 8; row(HX, y0, q < 7 ? y0 + .474f : y0 + .40f, z - .01f, z + r, 580 + q); z += r; }
    walk(-9.95f, 9.95f, -17.72f, -14.05f, 0, 0); walk(-8.23f, 8.23f, -14.05f, -9.6f, .16f, .16f);
    for (int e = -1; e <= 1; e += 2) {      // cheeks: low in front with a block for the eagle, level with the floor behind
        const float a = e < 0 ? -9.95f : 8.2f, c = e < 0 ? -8.2f : 9.95f, m = (a + c) / 2; const vec3 A = BODY * .95f; { const size_t v0 = b.v.size(); k.box({a, -31.1f, ZT - .3f}, {c, -20.9f, -1.06f}, 8 | 16 | 32, A); mas::joints(b, v0, .95f, GZ - 1.06f); k.rain(v0, -1.f); }
        k.box({a - .06f, -31.16f, -1.06f}, {c + .06f, -20.9f, -.905f}, 8, A * .9f); { const size_t v0 = b.v.size(); k.box({a, -20.9f, ZT - .3f}, {c, -17.0f, 0}, 8 | 16, A); if (e) k.box({a, -17.0f, ZT - .3f}, {c, -HV, 0}, 4 | 8 | 16 | 32, A); k.rain(v0, 0); }
        k.box({m - .68f, -30.80f, -.905f}, {m + .68f, -29.44f, -.80f}, 16, A); k.box({m - .60f, -30.72f, -.80f}, {m + .60f, -29.52f, .06f}, 16, A); k.box({m - .66f, -30.78f, .06f}, {m + .66f, -29.46f, .16f}, 0, A); if (draw) k.put(e < 0 ? "grant_eagle_w" : "grant_eagle_w", m, -30.12f, .16f);
        walk(a, c, -31.1f, -20.9f, -.905f, -.905f); walk(a, c, -20.9f, -17.7f, 0, 0);
    }
    b.tint = {};
}
// ---- the ground: terrace, plaza, avenue --------------------------------------------------------------------------------------------------------------------------------
const float TX = 25.6f, TN = 25.8f, TS = -31.0f, PX = 20.0f, AX = 8.0f, YW = -42.7f, YS = -59.4f, YA = -71.0f;      // terrace half width, its north and south ends; half widths of the plaza and of the avenue south of it
float plazaZ(float y) { static const float Y[9] = {-33.f, -36.f, -42.f, -48.f, -54.f, -60.f, -66.f, -72.f, -84.f}, Z[9] = {ZT, -2.99f, -3.06f, -3.145f, -3.195f, -3.25f, -3.41f, -3.50f, -3.71f}; if (y >= Y[0]) return ZT; for (int k = 0; k < 8; k++) if (y > Y[k + 1]) return mixf(Z[k + 1], Z[k], (y - Y[k + 1]) / (Y[k] - Y[k + 1])); return Z[8]; }
struct Pave { float x0, x1, y0, y1; };
const Pave SLABS[4] = {{-14.9f, 14.9f, -36.0f, -32.45f}, {-14.9f, 14.9f, YW, -36.0f}, {-PX, PX, YS, YW}, {-AX, AX, YA, YS}};
// The round bed with the ginkgo north of the tomb and the walk about it, and the way from the north stairs to it.
inline float ss(float a, float b, float x) { x = clampf((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); }
const vec2 BED{-378.5f, 505.5f}; const float BR = 5.5f, WR = 11.6f; float bedZ[33];
void roundel(World& w) {
    std::vector<SurfTri> near; for (auto& kv : w.ground) if (kv.first.compare(0, 3, "rp_") == 0) for (auto& t : kv.second) if (std::max({t.a.x, t.b.x, t.c.x}) > -394 && std::min({t.a.x, t.b.x, t.c.x}) < -362 && std::max({t.a.y, t.b.y, t.c.y}) > 484 && std::min({t.a.y, t.b.y, t.c.y}) < 520) near.push_back(t);
    auto zAt = [&](vec2 p) { float best = -1e9f; for (auto& t : near) { const vec2 a{t.a.x, t.a.y}, b{t.b.x, t.b.y}, c{t.c.x, t.c.y}; const float A = cross(b - a, c - a); if (std::fabs(A) < 1e-9f) continue; const float u = cross(b - p, c - p) / A, v = cross(c - p, a - p) / A, q = 1 - u - v; if (u < -1e-3f || v < -1e-3f || q < -1e-3f) continue; best = std::max(best, u * t.a.z + v * t.b.z + q * t.c.z); } return best > 0 ? best : GZ + ZT - 2.2f; };
    auto cutPoly = [&](const std::vector<vec2>& p) { riversideCut(w, p); }; std::vector<SurfTri> hex, soil; const float U = 5.55f, V0 = 30.28f, V1 = 37.2f; const int nu = 6, nv = 5; vec3 G2[7][6];
    for (int i = 0; i <= nu; i++) for (int j = 0; j <= nv; j++) { vec3 q = at(mixf(-U, U, float(i) / nu), mixf(V0, V1, float(j) / nv), 0); const float z = zAt({q.x, q.y}); q.z = mixf(GZ + ZT - 2.035f, z, ss(0, .55f, float(j) / nv)); G2[i][j] = q; }
    vec3 R[4][33]; const float rr[4] = {BR, 7.5f, 9.6f, WR}; for (int r = 0; r < 4; r++) for (int k = 0; k <= 32; k++) { const float a = 2 * PI * (k % 32) / 32; const vec2 q = BED + vec2{std::cos(a), std::sin(a)} * rr[r]; R[r][k] = {q.x, q.y, zAt(q)}; if (!r) bedZ[k] = R[0][k].z; }
    { std::vector<vec2> p; for (vec3 q : {at(-U, V0, 0), at(U, V0, 0), at(U, V1, 0), at(-U, V1, 0)}) p.push_back({q.x, q.y}); cutPoly(p); } for (int i = 0; i < nu; i++) for (int j = 0; j < nv; j++) { hex.push_back({G2[i][j], G2[i + 1][j], G2[i + 1][j + 1]}); hex.push_back({G2[i][j], G2[i + 1][j + 1], G2[i][j + 1]}); } riversideAdd(w, "rp_hex", hex); hex.clear();
    { std::vector<vec2> p; for (int k = 0; k < 32; k++) p.push_back({R[3][k].x, R[3][k].y}); for (int q = 0; q < 4; q++) { std::vector<vec2> s{BED}; for (int k = q * 8; k <= q * 8 + 8; k++) s.push_back(p[k % 32]); cutPoly(s); } }
    for (int r = 0; r < 3; r++) for (int k = 0; k < 32; k++) { hex.push_back({R[r][k], R[r + 1][k], R[r + 1][k + 1]}); hex.push_back({R[r][k], R[r + 1][k + 1], R[r][k + 1]}); } float zc = 0; for (int k = 0; k < 32; k++) zc += bedZ[k] / 32; for (int k = 0; k < 32; k++) { vec3 a = R[0][k], c = R[0][k + 1]; a.z += .10f; c.z += .10f; soil.push_back({{BED.x, BED.y, zc + .22f}, a, c}); } riversideAdd(w, "rp_hex", hex); riversideAdd(w, "rp_wood", soil);
}
void bed(World& w) {
    auto& b = w.st; b.frame({0, 0, 0}); auto P = [&](float r, int k) { const float a = 2 * PI * (k % 32) / 32; return vec3{BED.x + r * std::cos(a), BED.y + r * std::sin(a), bedZ[k % 32]}; }; const vec3 H{0, 0, .15f};
    for (int k = 0; k < 32; k++) { b.tint = tone({.33f, .325f, .31f}, 7000 + k / 2, .08f); const vec3 o0 = P(5.82f, k), o1 = P(5.82f, k + 1), i0 = P(5.48f, k), i1 = P(5.48f, k + 1), D{0, 0, -.1f}; b.quad(o0 + D, o1 + D, o1 + H, o0 + H, M_KERB); b.quad(o0 + H, o1 + H, i1 + H, i0 + H, M_KERB); b.quad(i1 + D, i0 + D, i0 + H, i1 + H, M_KERB); }
    if (w.proto("rp_iron") >= 0) for (int k = 0; k < 14; k++) { const float a = 2 * PI * (k + .5f) / 14, r = 5.40f; const int z = int((k + .5f) / 14 * 32); const vec3 q{BED.x + r * std::cos(a), BED.y + r * std::sin(a), bedZ[z % 32] + .08f}; w.put("rp_iron", q, a + PI / 2, 0, 0, {}, 1, .5f); const vec3 d{-std::sin(a) * 1.22f, std::cos(a) * 1.22f, 0}, U{0, 0, 1.3f}; for (vec3 v : {q - d, q + d, q + d + U, q - d, q + d + U, q - d + U}) w.colTri.push_back(v); }
    Rng g(1897); for (int k = 0; k < 15; k++) { const float a = 2 * PI * (k + g.f() * .5f) / 15, r = g.range(2.9f, 4.4f); if (k % 5 == 4) continue; plant(w, k % 3 == 1 ? "yewloose" : "hollymound", BED.x + r * std::cos(a), BED.y + r * std::sin(a), g.range(.75f, 1.05f), g.range(.9f, 1.35f), {205, 215, 205}); }
    b.tint = {};
}
// The broad flight from the Drive up to the plaza on its west side: eighteen steps (OpenStreetMap) in three flights, as wide as the plaza; the survey of 2017 falls evenly there from edge to edge, 2.7 m within eleven metres.
// That they run the whole width and stand in three flights is read off the survey: no photograph at hand shows them.
const float WX0 = -37.3f, WX1 = -31.6f, WT = .36f, WL = 2.8f; const int WN = 17; float westB[WN + 1];
float westFoot(float y) { const float t = clampf((y - YS) / (YW - YS), 0, 1) * WN; const int k = std::min(int(t), WN - 1); return mixf(westB[k], westB[k + 1], t - float(k)); }
float westZ(float y, int n) { return mixf(westFoot(y), plazaZ(y), float(n) / 18); }      // after n steps
float westX(int n) { return WX1 + float(n / 6) * (5 * WT + WL) + float(n % 6) * WT; }      // where step n stands (0 to 17)
void westGround(World& w) {
    std::vector<SurfTri> near; const vec3 M = at(-29, -51, 0); for (auto& kv : w.ground) if (kv.first.compare(0, 3, "rp_") == 0) for (auto& t : kv.second) if (std::max({t.a.x, t.b.x, t.c.x}) > M.x - 16 && std::min({t.a.x, t.b.x, t.c.x}) < M.x + 16 && std::max({t.a.y, t.b.y, t.c.y}) > M.y - 16 && std::min({t.a.y, t.b.y, t.c.y}) < M.y + 16) near.push_back(t);
    auto zAt = [&](vec2 p) { for (auto& t : near) { const vec2 a{t.a.x, t.a.y}, b{t.b.x, t.b.y}, c{t.c.x, t.c.y}; const float A = cross(b - a, c - a); if (std::fabs(A) < 1e-9f) continue; const float u = cross(b - p, c - p) / A, v = cross(c - p, a - p) / A, q = 1 - u - v; if (u > -1e-3f && v > -1e-3f && q > -1e-3f) return u * t.a.z + v * t.b.z + q * t.c.z; } return -1e9f; };
    const int nx = 6; vec3 G2[nx + 1][WN + 1]; for (int i = 0; i <= nx; i++) { for (int j = 0; j <= WN; j++) { vec3 q = at(mixf(WX0, WX1, float(i) / nx), mixf(YS, YW, float(j) / WN), 0); q.z = zAt({q.x, q.y}); G2[i][j] = q; }
        for (int j = 0; j <= WN; j++) if (G2[i][j].z < -1e8f) { int a = j, c = j; while (a > 0 && G2[i][a].z < -1e8f) a--; while (c < WN && G2[i][c].z < -1e8f) c++; const float za = G2[i][a].z, zc = G2[i][c].z; G2[i][j].z = za < -1e8f ? zc : zc < -1e8f ? za : mixf(za, zc, float(j - a) / float(c - a)); } }      // over the hole of the narrow stair that lay here
    { float P[3][4] = {}; for (int j = 0; j <= WN; j++) { const float t = 2.f * j / WN - 1, q[3] = {1, t, t * t}; for (int a = 0; a < 3; a++) { for (int c = 0; c < 3; c++) P[a][c] += q[a] * q[c]; P[a][3] += q[a] * (G2[nx][j].z - GZ); } }      // the foot runs in one easy line: the survey's small bumps are not the mason's
      for (int a = 0; a < 3; a++) for (int c = 0; c < 3; c++) if (c != a) { const float m = P[c][a] / P[a][a]; for (int e = a; e < 4; e++) P[c][e] -= m * P[a][e]; } for (int j = 0; j <= WN; j++) { const float t = 2.f * j / WN - 1; westB[j] = P[0][3] / P[0][0] + t * (P[1][3] / P[1][1] + t * P[2][3] / P[2][2]); G2[nx][j].z = westB[j] + GZ; } }
    { std::vector<vec2> p; for (vec2 q : {vec2{WX0, YS}, vec2{-PX, YS}, vec2{-PX, YW}, vec2{WX0, YW}}) { const vec3 v = at(q.x, q.y, 0); p.push_back({v.x, v.y}); } riversideCut(w, p); }
    std::vector<SurfTri> hex; for (int i = 0; i < nx; i++) for (int j = 0; j < WN; j++) { hex.push_back({G2[i][j], G2[i + 1][j], G2[i + 1][j + 1]}); hex.push_back({G2[i][j], G2[i + 1][j + 1], G2[i][j + 1]}); } riversideAdd(w, "rp_hex", hex);
    auto& W = w.ground["rp_grantwalk"]; for (int n = 0; n < 18; n++) { const float a = westX(n), c = n < 17 ? westX(n + 1) : -PX; for (int j = 0; j < 9; j++) { const float e = mixf(YS, YW, j / 9.f), f = mixf(YS, YW, (j + 1) / 9.f), ze = westZ(e, n + 1), zf = westZ(f, n + 1); W.push_back({at(a, e, ze), at(c, e, ze), at(c, f, zf)}); W.push_back({at(a, e, ze), at(c, f, zf), at(a, f, zf)}); } }
}
void westSteps(World& w) {
    K k(w); auto& b = w.st; k.side(0); const vec3 A = STEPA * .88f;
    for (int n = 0; n < 18; n++) { const float a = westX(n), c = n < 17 ? westX(n + 1) : -PX; const bool land = c - a > 1; if (land) { b.tint = {96, 92, 80}; for (int j = 0; j < 6; j++) { const float e = mixf(YS, YW, j / 6.f), f = mixf(YS, YW, (j + 1) / 6.f); b.quad({a, e, westZ(e, n + 1) - .05f}, {c, e, westZ(e, n + 1) - .05f}, {c, f, westZ(f, n + 1) - .05f}, {a, f, westZ(f, n + 1) - .05f}, M_SOIL); } }
        const int row = land ? 2 : 1; for (int r = 0; r < row; r++) { const float X0 = r ? mixf(a + .42f, c, float(r) / row) : a, X1 = r + 1 < row ? mixf(a + .42f, c, float(r + 1) / row) - .006f : c; float y = YS; for (int j = 0; y < YW - .01f; j++) { const float L = 1.55f + .75f * hashf(n * 31 + r * 7 + j, 5), e = y; float f = e + L; if (YW - f < .9f) f = YW; y = f; const float g = f < YW ? .004f : 0, ze = westZ(e, n + 1), zf = westZ(f - g, n + 1), le = westZ(e, n), lf = westZ(f - g, n);
                b.tint = tone(A, 5200 + n * 41 + r * 17 + j, .09f); b.quad({X0, e, ze}, {X1, e, ze}, {X1, f - g, zf}, {X0, f - g, zf}, M_STEP); if (!r) { b.tint = tone(A * .90f, 5200 + n * 41 + j, .09f); b.quad({X0, f - g, lf - .05f}, {X0, e, le - .05f}, {X0, e, ze}, {X0, f - g, zf}, M_STEP); } } } }
    // low granite cheeks that follow the flights
    for (int e = 0; e < 2; e++) { const float y0 = e ? YW : YS - .50f, y1 = e ? YW + .50f : YS, ym = e ? YW : YS; std::vector<vec2> P{{WX1 - .45f, westZ(ym, 0) + .30f}}; for (int f = 0; f < 3; f++) { P.push_back({westX(f * 6) - .05f, westZ(ym, f * 6) + .30f}); P.push_back({westX(f * 6 + 5), westZ(ym, f * 6 + 6) + .24f}); } P.push_back({-PX, westZ(ym, 18) + .24f});
        for (size_t q = 0; q + 1 < P.size(); q++) { const float L = P[q + 1].x - P[q].x; const int m = std::max(1, int(L / 1.9f + .5f)); for (int u = 0; u < m; u++) { const float a = P[q].x + L * u / m + .002f, c = P[q].x + L * (u + 1) / m - .002f, za = mixf(P[q].y, P[q + 1].y, float(u) / m), zc = mixf(P[q].y, P[q + 1].y, float(u + 1) / m), lo = std::min(za, zc) - 1.5f; b.tint = tone(BODY * .84f, 5900 + e * 97 + int(q) * 13 + u, .08f);
            b.quad({a, y0, lo}, {c, y0, lo}, {c, y0, zc}, {a, y0, za}, G); b.quad({c, y1, lo}, {a, y1, lo}, {a, y1, za}, {c, y1, zc}, G); b.quad({a, y0, za}, {c, y0, zc}, {c, y1, zc}, {a, y1, za}, G); if (!q && !u) b.quad({a, y1, lo}, {a, y0, lo}, {a, y0, za}, {a, y1, za}, G); } } }
    b.tint = {};
}
void ground(World& w) {
    auto cut = [&](float x0, float x1, float y0, float y1) { std::vector<vec2> p; for (vec2 q : {vec2{x0, y0}, vec2{x1, y0}, vec2{x1, y1}, vec2{x0, y1}}) { const vec3 v = at(q.x, q.y, 0); p.push_back({v.x, v.y}); } riversideCut(w, p); };
    westGround(w); cut(-TX, TX, TS, TN); cut(-PX, PX, YS, TS); cut(-AX, AX, YA, YS); cut(-5.05f, 5.05f, TN, 30.75f);
    std::vector<SurfTri> hex, walk; auto rect = [&](std::vector<SurfTri>& o, float x0, float x1, float y0, float y1, float dz = 0) { const int n = std::max(1, int(std::ceil((y1 - y0) / 6 - .01f))), m = std::max(1, int(std::ceil((x1 - x0) / 6 - .01f))); for (int j = 0; j < n; j++) for (int i = 0; i < m; i++) { const float a = mixf(x0, x1, float(i) / m), c = mixf(x0, x1, float(i + 1) / m), e = mixf(y0, y1, float(j) / n), f = mixf(y0, y1, float(j + 1) / n); const vec3 A = at(a, e, plazaZ(e) + dz), B = at(c, e, plazaZ(e) + dz), C = at(c, f, plazaZ(f) + dz), D = at(a, f, plazaZ(f) + dz); o.push_back({A, B, C}); o.push_back({A, C, D}); } };
    rect(hex, -TX, -HU, -HV, HV); rect(hex, HU, TX, -HV, HV); rect(hex, -TX, TX, HV, TN); rect(hex, -TX, -9.5f, TS, -HV); rect(hex, 9.5f, TX, TS, -HV); for (int e = 0; e < 2; e++) { rect(hex, e ? 9.5f : -PX, e ? PX : -9.5f, -32.45f, TS); rect(hex, e ? 14.9f : -PX, e ? PX : -14.9f, YW, -32.45f); }
    rect(hex, -9.6f, 9.6f, -32.5f, -31.0f, -.02f);
    riversideAdd(w, "rp_hex", hex); roundel(w); for (auto& p : SLABS) rect(walk, p.x0, p.x1, p.y0, p.y1);
    for (int k = 0; k < 13; k++) { const float z = ZT - .02f - .155f * (k + 1), y0 = 25.85f + .37f * k; walk.push_back({at(-4.75f, y0, z), at(4.75f, y0, z), at(4.75f, y0 + .37f, z)}); walk.push_back({at(-4.75f, y0, z), at(4.75f, y0 + .37f, z), at(-4.75f, y0 + .37f, z)}); }
    auto& W = w.ground["rp_grantwalk"]; W.insert(W.end(), walk.begin(), walk.end());
}
void paving(World& w) {      // long pale slabs, 1.53 by .61 m, joints open along the axis and grown with moss
    K k(w); auto& b = w.st; k.side(0); const float LX = 1.53f, LY = .61f; const vec3 A{.405f, .400f, .385f}; int id = 0;
    for (auto& p : SLABS) {
        const int i0 = int(std::floor(p.x0 / LX)), i1 = int(std::ceil(p.x1 / LX)); const int j0 = int(std::floor(p.y0 / LY)), j1 = int(std::ceil(p.y1 / LY));
        { const int n = std::max(1, int((p.y1 - p.y0) / 3)); b.tint = {118, 116, 84}; for (int q = 0; q < n; q++) { const float a = mixf(p.y0, p.y1, float(q) / n), c = mixf(p.y0, p.y1, float(q + 1) / n); b.quad({p.x0, a, plazaZ(a) - .012f}, {p.x1, a, plazaZ(a) - .012f}, {p.x1, c, plazaZ(c) - .012f}, {p.x0, c, plazaZ(c) - .012f}, M_SOIL); } }
        for (int j = j0; j < j1; j++) for (int i = i0; i < i1; i++) { const float x0 = std::max(p.x0, i * LX) + .006f, x1 = std::min(p.x1, (i + 1) * LX) - .006f, y0 = std::max(p.y0, j * LY) + .0015f, y1 = std::min(p.y1, (j + 1) * LY) - .0015f; if (x1 - x0 < .02f || y1 - y0 < .02f) continue; const int h = i * 101 + j * 7 + 5000; const float big = fbm2(x0 * .13f + 3, y0 * .13f, 2); (void)id;
            b.tint = tone(A * (.93f + .14f * big), h, .055f); const float t = .004f * (hashf(h, 7) - .5f); b.quad({x0, y0, plazaZ(y0) + t}, {x1, y0, plazaZ(y0) + t}, {x1, y1, plazaZ(y1) + t}, {x0, y1, plazaZ(y1) + t}, M_STEP); }
    }
    b.tint = {};
}
// ---- what stands round it: parapets, the north stairs, flagpoles, lamps, bollards ----------------------------------------------------------------------------------------
void terrace(World& w) {
    K k(w); auto& b = w.st; k.side(0); const vec3 A = BODY * .86f; auto put = [&](const char* n, float x, float y, float z, float yaw = 0) { k.put(n, x, y, z, yaw); };
    auto stop = [&](float x0, float y0, float x1, float y1) { const vec3 p = at(x0, y0, ZT - .2f), q = at(x1, y1, ZT - .2f), U{0, 0, 2.2f}; for (vec3 v : {p, q, q + U, p, q + U, p + U}) w.colTri.push_back(v); };      // nobody walks over the back of the bench
    // low wall of granite blocks with a weathered coping: from a to c along x or y, bottom z0 outside, top z1
    auto wall = [&](float x0, float x1, float y0, float y1, float z0, float z1, int seed) {
        const bool ax = x1 - x0 > y1 - y0; const float L = ax ? x1 - x0 : y1 - y0; const int n = std::max(1, int(L / 1.75f + .5f)); const size_t v0 = b.v.size();
        for (int q = 0; q < n; q++) { const float a = L * q / n + (q ? .003f : 0), c = L * (q + 1) / n - (q + 1 < n ? .003f : 0); vec3 lo{ax ? x0 + a : x0, ax ? y0 : y0 + a, z0}, hi{ax ? x0 + c : x1, ax ? y1 : y0 + c, z1 - .13f}; b.tint = tone(A, seed * 53 + q, .07f); b.box(lo, hi, G, 16 | 32 | (ax ? (q ? 1 : 0) | (q + 1 < n ? 2 : 0) : (q ? 4 : 0) | (q + 1 < n ? 8 : 0)));
            const float o = .045f, m = .05f; const float X0 = lo.x - (ax ? 0 : o), X1 = hi.x + (ax ? 0 : o), Y0 = lo.y - (ax ? o : 0), Y1 = hi.y + (ax ? o : 0), zc = z1 - .13f, ze = z1 - .05f; b.tint = tone(A * .93f, seed * 59 + q, .08f); b.box({X0, Y0, zc}, {X1, Y1, ze}, G, 32 | (ax ? 3 : 12));
            if (ax) { const float ym = (Y0 + Y1) / 2; b.quad({X0, Y0, ze}, {X1, Y0, ze}, {X1, ym - m, z1}, {X0, ym - m, z1}, G); b.quad({X0, ym - m, z1}, {X1, ym - m, z1}, {X1, ym + m, z1}, {X0, ym + m, z1}, G); b.quad({X0, ym + m, z1}, {X1, ym + m, z1}, {X1, Y1, ze}, {X0, Y1, ze}, G); }
            else { const float xm = (X0 + X1) / 2; b.quad({X1, Y0, ze}, {X1, Y1, ze}, {xm + m, Y1, z1}, {xm + m, Y0, z1}, G); b.quad({xm + m, Y0, z1}, {xm + m, Y1, z1}, {xm - m, Y1, z1}, {xm - m, Y0, z1}, G); b.quad({xm - m, Y0, z1}, {xm - m, Y1, z1}, {X0, Y1, ze}, {X0, Y0, ze}, G); } }
        k.rain(v0, z1 - .12f);
    };
    // pier with a hipped cap
    auto pier = [&](float x0, float x1, float y0, float y1, float z0, float z1) { const size_t v0 = b.v.size(); k.box({x0, y0, z0}, {x1, y1, z1 - .30f}, 16 | 32, A); k.rain(v0, z1 - .3f); const float o = .06f; k.box({x0 - o, y0 - o, z1 - .30f}, {x1 + o, y1 + o, z1 - .16f}, 32, A * .95f); const float h = std::min(x1 - x0, y1 - y0) / 2 + o - .02f; const vec3 P[4] = {{x0 - o, y0 - o, z1 - .16f}, {x1 + o, y0 - o, z1 - .16f}, {x1 + o, y1 + o, z1 - .16f}, {x0 - o, y1 + o, z1 - .16f}}, T[4] = {{x0 - o + h, y0 - o + h, z1}, {x1 + o - h, y0 - o + h, z1}, {x1 + o - h, y1 + o - h, z1}, {x0 - o + h, y1 + o - h, z1}}; b.tint = stoneTint(A * .9f); for (int q = 0; q < 4; q++) b.quad(P[q], P[(q + 1) % 4], T[(q + 1) % 4], T[q], G); b.quad(T[0], T[1], T[2], T[3], G); };
    const float ZW = ZT + .56f, ZP = ZT + .82f, LO = ZT - 2.2f;
    wall(24.95f, 25.55f, -29.2f, 25.8f, LO, ZW, 1); wall(-25.55f, -24.95f, -29.2f, 25.8f, LO - .6f, ZW, 2); wall(6.3f, 24.95f, 25.2f, 25.8f, LO, ZW, 3); wall(-24.95f, -6.3f, 25.2f, 25.8f, LO, ZW, 4);
    for (float e : {-1.f, 1.f}) { const float a = e < 0 ? -6.3f : 5.0f; pier(a, a + 1.3f, 25.0f, 26.85f, LO, ZP); pier(e < 0 ? -25.65f : 19.4f, e < 0 ? -19.4f : 25.65f, -31.0f, -29.2f, LO - (e < 0 ? .6f : 0.f), ZP); wall(e < 0 ? -20.2f : 19.6f, e < 0 ? -19.6f : 20.2f, -42.7f, -31.0f, LO - (e < 0 ? .6f : 0.f), ZW - .06f, 5 + int(e)); }
    // thirteen steps down to the walk on the north side, between sloping cheeks
    for (int q = 0; q < 13; q++) { const float zt = ZT - .02f - .155f * q, y0 = 25.85f + .37f * q; for (int j = 0; j < 4; j++) { const float a = -5.0f + 2.5f * j + (j ? .003f : 0) + (j && j < 4 ? .5f * (hashf(q, j) - .5f) : 0), c = -5.0f + 2.5f * (j + 1) - .003f + (j < 3 ? .5f * (hashf(q, j + 1) - .5f) : 0); b.tint = tone(STEPA * .86f, 3000 + q * 5 + j, .12f); b.quad({c, y0, zt - .16f}, {a, y0, zt - .16f}, {a, y0, zt}, {c, y0, zt}, M_STEP); if (q) b.quad({a, y0 - .37f, zt}, {c, y0 - .37f, zt}, {c, y0, zt}, {a, y0, zt}, M_STEP); } }
    b.tint = tone(STEPA * .86f, 3100); b.quad({-5.0f, 25.2f, ZT - .018f}, {5.0f, 25.2f, ZT - .018f}, {5.0f, 25.85f, ZT - .018f}, {-5.0f, 25.85f, ZT - .018f}, M_STEP);
    for (float e : {-1.f, 1.f}) { const float x0 = e < 0 ? -5.55f : 5.0f, x1 = x0 + .55f, ya = 26.85f, yb = 31.0f; auto zt = [&](float y) { return ZT + .22f - (y - 25.85f) * .155f / .37f; }; b.tint = stoneTint(A); const float za = zt(ya), zb = zt(yb), lo = ZT - 2.8f; b.quad({x1, ya, lo}, {x1, yb, lo}, {x1, yb, zb}, {x1, ya, za}, G); b.quad({x0, yb, lo}, {x0, ya, lo}, {x0, ya, za}, {x0, yb, zb}, G); b.quad({x1, yb, lo}, {x0, yb, lo}, {x0, yb, zb}, {x1, yb, zb}, G); b.tint = stoneTint(A * .9f); b.quad({x0, ya, za}, {x1, ya, za}, {x1, yb, zb}, {x0, yb, zb}, G); }
    // kerbs where the slabs of the plaza meet the asphalt blocks, and along the avenue
    auto kerb = [&](float x0, float x1, float y0, float y1, float h, int seed) { const bool ax = x1 - x0 > y1 - y0; const float L = ax ? x1 - x0 : y1 - y0; const int n = std::max(1, int(L / 2.f + .5f)); for (int q = 0; q < n; q++) { const float a = L * q / n + .003f, c = L * (q + 1) / n - .003f; const float X0 = ax ? x0 + a : x0, X1 = ax ? x0 + c : x1, Y0 = ax ? y0 : y0 + a, Y1 = ax ? y1 : y0 + c; const float z = std::max(plazaZ(Y0), plazaZ(Y1)) + h; b.tint = tone(STEPA * .9f, seed * 71 + q, .09f); b.box({X0, Y0, z - h - .25f}, {X1, Y1, z}, M_KERB, 16); } };
    for (float e : {-1.f, 1.f}) { const float a = e * 14.98f; kerb(a - .08f, a + .08f, YW, -32.45f, .008f, 11); kerb(std::min(e * 14.98f, e * PX), std::max(e * 14.98f, e * PX), YW - .08f, YW + .08f, .008f, 13); kerb(e * AX - .08f + e * .08f, e * AX + .08f + e * .08f, YA, YS, .14f, 15); kerb(std::min(e * (AX + .16f), e * PX), std::max(e * (AX + .16f), e * PX), YS - .16f, YS, .13f, 17); }
    { b.tint = stoneTint(A * .9f); auto skirt = [&](float x0, float y0, float x1, float y1) { const float a = plazaZ(y0) + .01f, c = plazaZ(y1) + .01f; b.quad({x0, y0, a - 1.6f}, {x1, y1, c - 1.6f}, {x1, y1, c}, {x0, y0, a}, G); };      // the plaza's edge above the falling lawns
      skirt(PX, YS, PX, YW); skirt(PX, YW, PX, -31.f); skirt(-PX, YW, -PX, YS); skirt(-PX, -31.f, -PX, YW); skirt(AX, YS, PX, YS); skirt(-PX, YS, -AX, YS); skirt(AX, YA, AX, YS); skirt(-AX, YS, -AX, YA); skirt(-AX, YA, AX, YA);
      b.box({-5.05f, 30.50f, ZT - 2.6f}, {5.05f, 30.86f, ZT - 2.045f}, G, 16); b.tint = {120, 110, 96}; b.box({-5.75f, TN - .1f, ZT - 2.6f}, {5.75f, 30.95f, ZT - 2.28f}, M_LITTER, 16); b.box({-10.5f, TN - .6f, ZT - 2.7f}, {10.5f, 35.5f, ZT - 2.40f}, M_LITTER, 16); }      // foot of the north steps: nothing open between step, walk and lawn
    put("grant_flagbase", 14.25f, -35.3f, ZT - .0f); put("grant_flagbase", -14.25f, -35.3f, ZT - .0f);
    for (float y : {-22.f, -2.f, 18.5f}) for (float e : {-1.f, 1.f}) put("rp_lamp", e * 22.9f /* before the bench: at 23.6 they stood in its seat */, y, ZT); for (float e : {-1.f, 1.f}) for (float y : {-63.5f, -69.5f}) put("rp_lamp", e * 8.9f, y, plazaZ(y));
    // the Rolling Bench: seventeen lengths of 7.3 m inside the parapets, back to the wall (places and heights after the lidar)
    { const int E[6] = {0, 4, 2, 7, 1, 5}, W[7] = {3, 8, 6, 0, 2, 4, 1}, N[4] = {7, 3, 5, 8}; char n[24]; auto bench = [&](int m, float x, float y, float yaw) { snprintf(n, 24, "grant_bench%d", m); put(n, x, y, ZT, yaw); };
      for (int q = 0; q < 6; q++) bench(E[q], 23.95f, 22.0f - 7.3f * q, -1.5708f); for (int q = 0; q < 7; q++) bench(W[q], -23.95f, -29.1f + 7.3f * q, 1.5708f); for (int q = 0; q < 2; q++) { bench(N[q], -21.6f + 7.3f * q, 24.2f, 0); bench(N[2 + q], 7.0f + 7.3f * q, 24.2f, 0); } stop(24.3f, -29.f, 24.3f, 25.f); stop(-24.3f, -29.f, -24.3f, 25.f); stop(-24.3f, 24.5f, -6.3f, 24.5f); stop(6.3f, 24.5f, 24.3f, 24.5f); }
    b.tint = {34, 36, 36}; for (float e : {-1.f, 1.f}) for (int q = 0; q < 4; q++) { const float x = e * (10.9f + q * 1.55f) + (q > 1 ? e * .9f : 0), y = -33.2f; if (std::fabs(std::fabs(x) - 14.25f) < 1.4f) continue; b.lathe({{.135f, -.1f}, {.135f, .035f}, {.125f, .05f}, {.105f, .06f}, {.098f, .10f}, {.085f, .13f}, {.083f, .70f}, {.096f, .715f}, {.096f, .745f}, {.083f, .76f}, {.083f, .80f}, {.100f, .82f}, {.100f, .85f}, {.085f, .89f}, {.045f, .925f}, {0, .935f}}, 20, {x, y, ZT}, M_IRON); }
    b.tint = {};
}
void build(World& w) { hero(w, 1057391)->hero = true; const size_t v0 = w.st.v.size(); size_t n0 = w.st.i.size(); body(w); attic(w); rotunda(w); portico(w); stairs(w, true); size_t n1 = w.st.i.size(); paving(w); westSteps(w); terrace(w); bed(w); for (size_t v = v0; v < w.st.v.size(); v++) if (w.st.v[v].mat == M_GRANITE_PALE && unpackN(w.st.v[v].n).z < -.3f) w.st.v[v].ex[1] = 0; w.st.tint = {}; w.st.frame({0, 0, 0}); fprintf(stderr, "Grant's Tomb: %zuk static triangles, plaza %zuk\n", (n1 - n0) / 3000, (w.st.i.size() - n1) / 3000); }
Own reg({1057391}, build);
}
void grantGround(World& w) { if (!owned(1057391)) return; ground(w); stairs(w, false); void grantHallFloor(World&); grantHallFloor(w); }
