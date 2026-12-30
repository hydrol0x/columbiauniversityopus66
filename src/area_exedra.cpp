// The long stone seat that holds up the beds before John Jay: a leaning back of long granite slabs under a square coping, a seat that hangs on scrolled
// brackets, a panelled pier at either end. Forms, joints and the spacing of the brackets read off a photograph of 3 November 2026; heights from the lidar.
#include "campus.h"
#include "masonry.h"
Tint stoneTint(vec3 albedo); void paleStone(MeshBuilder& b, size_t v0, float top);      // stonework.cpp
namespace {
const Mat G = M_GRANITE_PALE; const vec3 STONE{.45f, .395f, .34f};
Tint tone(float k) { return stoneTint(STONE * k); }
// a block with its edges rounded off, r wide
void block(MeshBuilder& m, vec3 a, vec3 c, float r, Tint t) {
    m.tint = t; std::vector<vec2> P{{a.x, a.y}, {c.x, a.y}, {c.x, c.y}, {a.x, c.y}}; m.sweep(P, true, {{0, a.z}, {0, c.z - r}, {-r * .3f, c.z - r * .3f}, {-r, c.z}}, 0, G); m.quad({a.x + r, a.y + r, c.z}, {c.x - r, a.y + r, c.z}, {c.x - r, c.y - r, c.z}, {a.x + r, c.y - r, c.z}, G); }
// one side of the pier's shaft: a frame, a sloped lip, a sunk field. o: lower left corner seen from outside, u: to the right
void panel(MeshBuilder& m, vec3 o, vec3 u, float W, float H, Tint t) {
    const vec3 n{u.y, -u.x, 0}; auto P = [&](float a, float z, float in) { return o + u * a + vec3{0, 0, z} - n * in; }; const float b = .092f, l = .022f, d = .024f; m.tint = t;
    auto ring = [&](float i0, float d0, float i1, float d1) { const vec3 A[4] = {P(i0, i0, d0), P(W - i0, i0, d0), P(W - i0, H - i0, d0), P(i0, H - i0, d0)}, B[4] = {P(i1, i1, d1), P(W - i1, i1, d1), P(W - i1, H - i1, d1), P(i1, H - i1, d1)}; for (int k = 0; k < 4; k++) { const int j = (k + 1) % 4; m.quad(A[k], A[j], B[j], B[k], G); } };
    ring(0, 0, b, 0); ring(b, 0, b + l * .4f, d * .8f); ring(b + l * .4f, d * .8f, b + l, d); m.quad(P(b + l, b + l, d), P(W - b - l, b + l, d), P(W - b - l, H - b - l, d), P(b + l, H - b - l, d), G); }
void pier(MeshBuilder& m, vec2 c, float zg, int seed) {
    auto sq = [&](float r) { return std::vector<vec2>{{c.x - r, c.y - r}, {c.x + r, c.y - r}, {c.x + r, c.y + r}, {c.x - r, c.y + r}}; }; const float D = .372f, z1 = zg + .262f, z2 = zg + .845f, z3 = zg + .985f, z4 = zg + 1.165f;
    block(m, {c.x - .432f, c.y - .432f, zg - .4f}, {c.x + .432f, c.y + .432f, z1}, .012f, tone(.93f));
    for (int k = 0; k < 4; k++) { const auto P = sq(D); const vec2 a = P[size_t(k)], b = P[size_t((k + 1) % 4)], u = normalize(b - a); panel(m, {a.x, a.y, z1}, {u.x, u.y, 0}, 2 * D, z2 - z1, tone(1.f + .03f * float(k % 2))); }
    mas::Mould M; M.out(.010f).up(.016f).cavetto(.030f, .040f, 5).out(.008f).up(.010f).ovolo(.022f, .030f, 5).up(.030f).slope(-.112f, .016f); auto R = mas::profOf(M); for (auto& q : R) q.z += z2; m.tint = tone(1.02f); mas::stones(m, sq(D), true, R, G, 9, .18f, seed);
    block(m, {c.x - .330f, c.y - .330f, R.back().z - .01f}, {c.x + .330f, c.y + .330f, z4}, .014f, tone(1.05f)); (void)z3; }
// a bracket under the seat: S from the wall up to a scroll at its front, 15 cm wide. o: where it meets wall and seat, out: away from the wall
void bracket(MeshBuilder& m, vec3 o, vec2 out, Tint t) {
    const vec2 s{-out.y, out.x}; const float W = .068f; static const vec2 S[] = {{0, -.34f}, {.07f, -.325f}, {.16f, -.27f}, {.25f, -.20f}, {.34f, -.155f}, {.42f, -.140f}, {.47f, -.145f}}; auto P = [&](vec2 q, float w) { return vec3{o.x + out.x * q.x + s.x * w, o.y + out.y * q.x + s.y * w, o.z + q.y}; }; m.tint = t; const int n = 7;
    for (int k = 0; k + 1 < n; k++) { m.quad(P(S[k], W), P(S[k], -W), P(S[k + 1], -W), P(S[k + 1], W), G); for (int e = -1; e <= 1; e += 2) { const vec3 a = P(S[k], W * e), b = P(S[k + 1], W * e), c = P({S[k + 1].x, 0}, W * e), d = P({S[k].x, 0}, W * e); if (e > 0) m.quad(d, c, b, a, G); else m.quad(a, b, c, d, G); } }
    const vec2 C{.520f, -.082f}; const float r = .070f; const int N = 16; for (int e = -1; e <= 1; e += 2) { std::vector<vec3> cap; for (int k = 0; k < N; k++) { const float a = 2 * PI * float(k) / N * e; cap.push_back(P({C.x + r * std::cos(a), C.y + r * std::sin(a)}, (W + .006f) * e)); } if (dot(cross(cap[1] - cap[0], cap[2] - cap[1]), vec3{s.x * e, s.y * e, 0}) < 0) std::reverse(cap.begin(), cap.end()); m.poly(cap, G);
        std::vector<vec3> eye; for (int k = 0; k < 8; k++) { const float a = 2 * PI * float(k) / 8 * e; eye.push_back(P({C.x + .022f * std::cos(a), C.y + .022f * std::sin(a)}, (W + .014f) * e)); } if (dot(cross(eye[1] - eye[0], eye[2] - eye[1]), vec3{s.x * e, s.y * e, 0}) < 0) std::reverse(eye.begin(), eye.end()); m.poly(eye, G); }
    for (int k = 0; k < N; k++) { auto at = [&](int j) { const float a = 2 * PI * float(j) / N; return vec2{C.x + r * std::cos(a), C.y + r * std::sin(a)}; }; auto q = [&](float w0, float d0, float w1, float d1) { auto dp = [&](int j, float d) { const vec2 v = at(j), g = normalize(v - C); return vec2{v.x - g.x * d, v.y - g.y * d}; }; m.quad(P(dp(k, d0), w0), P(dp(k + 1, d0), w0), P(dp(k + 1, d1), w1), P(dp(k, d1), w1), G); };
        const float w = W + .006f; q(-w, 0, -.030f, 0); q(-.030f, 0, -.018f, .010f); q(-.018f, .010f, .018f, .010f); q(.018f, .010f, .030f, 0); q(.030f, 0, w, 0); }      // two rolls with a hollow between them
    const vec3 a = P({.44f, -.014f}, W + .010f), b = P({.605f, 0}, -W - .010f); block(m, {std::min(a.x, b.x), std::min(a.y, b.y), a.z}, {std::max(a.x, b.x), std::max(a.y, b.y), b.z}, .002f, t); }
}
void exedra(World& w, float zg) {
    MeshBuilder& m = w.st; const size_t v0 = m.v.size(); const float zt = 40.57f, zs = 39.86f; const std::vector<vec2> L{{54.72f, -220.12f}, {54.72f, -211.82f}, {70.10f, -211.82f}};      // the foot of the back, outside on the right
    auto lay = [&](std::initializer_list<Prof> P, float len, float k, float soot, int seed) { const std::vector<Prof> R(P); m.tint = tone(k); for (size_t e = 0; e < 2; e++) { const vec2 a = L[e], b = L[e + 1]; (void)a; (void)b; } mas::stones(m, L, false, R, G, len, soot, seed);
        for (size_t e = 0; e < 2; e++) { const vec2 a = L[e], b = L[e + 1], d = normalize(b - a); const float F = length(b - a); const int n = std::max(1, int(std::round(F / len))); m.tint = {74, 66, 58}; for (int j = 1; j < n; j++) { const float s = F * (float(j) + .30f * (hashf(seed * 31 + j, int(e)) - .5f)) / float(n); if (e == 0 && F - s < .9f) continue; mas::seam(m, a + d * s, d, R, 0, .003f, M_CONCRETE); } } m.tint = {}; };
    lay({{0, zg - .4f}, {0, zs - .09f}}, 2.4f, .86f, .3f, 3);      // the wall below the seat, always in the dark
    lay({{.02f, zs - .100f}, {.690f, zs - .100f}, {.700f, zs - .096f}, {.700f, zs - .072f}, {.716f, zs - .070f}, {.742f, zs - .060f}, {.758f, zs - .044f}, {.764f, zs - .024f}, {.760f, zs - .008f}, {.748f, zs}, {.10f, zs - .006f}}, 3.4f, 1.f, .12f, 5);      // the seat
    lay({{.165f, zs - .01f}, {.030f, zt - .186f}, {.022f, zt - .178f}, {-.01f, zt - .177f}}, 2.6f, 1.02f, .22f, 7);      // the back leans; its upper edge stands a hand's width of light before the coping
    lay({{.004f, zt - .20f}, {.004f, zt - .012f}, {-.008f, zt}, {-.41f, zt - .006f}, {-.42f, zt - .02f}, {-.42f, zg - .3f}}, 2.2f, 1.04f, .20f, 11);
    // the ends of wall and seat stand in the piers
    pier(m, {70.46f, -212.25f}, zg, 21); pier(m, {55.35f, -220.53f}, zg, 23); block(m, {70.05f, -211.90f, zg - .4f}, {70.84f, -211.40f, zt}, .01f, tone(1.f)); block(m, {54.30f, -220.99f, zg - .4f}, {54.80f, -220.05f, zt}, .01f, tone(1.f));
    const float P = 1.2545f; for (int k = 0; k < 12; k++) bracket(m, {55.90f + P * float(k), -211.82f, zs - .10f}, {0, -1}, tone(1.10f)); for (int k = 0; k < 6; k++) bracket(m, {54.72f, -219.75f + P * float(k), zs - .10f}, {1, 0}, tone(1.10f));
    m.tint = {}; paleStone(m, v0, zt + .03f);
    // the bed east of the pier lies a hand higher than the stone strip along it: its earth goes down behind the strip, else one looks under it
    m.tint = {150, 134, 118}; for (int k = 0; k < 9; k++) { const float x0 = 70.1f + .592f * float(k), x1 = x0 + .592f; m.quad({x0, -212.305f, zg - .15f}, {x1, -212.305f, zg - .15f}, {x1, -212.30f, w.groundZ(x1, -212.2f) + .004f}, {x0, -212.30f, w.groundZ(x0, -212.2f) + .004f}, M_MULCH); }
    m.quad({75.425f, -212.305f, zg - .15f}, {75.425f, -211.35f, zg - .15f}, {75.42f, -211.35f, w.groundZ(75.3f, -211.5f) + .004f}, {75.42f, -212.30f, w.groundZ(75.3f, -212.2f) + .004f}, M_MULCH); m.tint = {};
    // behind the wall, as on 3 November 2026: dark rhododendrons a man high, paler leaves between them, low ones towards the wall
    struct Q { const char* n; float x, y, r, h; Tint t; }; const Tint DK{236, 246, 230}, HY{255, 255, 214};
    for (Q q : {Q{"rhodo", 56.6f, -209.7f, 1.00f, 1.55f, DK}, Q{"laurel", 55.6f, -210.7f, .62f, 1.05f, HY}, Q{"laurel", 58.0f, -210.4f, .70f, 1.05f, HY}, Q{"laurel", 59.0f, -209.6f, .85f, 1.25f, DK}, Q{"laurel", 59.8f, -210.6f, .55f, .80f, HY}, Q{"rhodo", 61.5f, -209.8f, 1.15f, 1.90f, DK}, Q{"laurel", 63.1f, -210.5f, .72f, 1.25f, HY},
        Q{"rhodo", 64.5f, -209.7f, 1.10f, 1.80f, DK}, Q{"laurel", 65.9f, -210.4f, .70f, 1.00f, DK}, Q{"rhodo", 66.8f, -209.5f, .95f, 1.40f, DK}, Q{"laurel", 67.4f, -210.75f, .45f, .65f, HY}, Q{"laurel", 69.4f, -210.0f, .90f, 1.20f, DK}, Q{"rhodo", 70.7f, -209.8f, .85f, 1.15f, DK}}) plant(w, q.n, q.x, q.y, q.r, q.h, q.t);
}
