// The revolving doors of the Northwest Corner Building (feb21 578 to 586, kid 936 to 940, drone2 330): slim dark metal, tall clear glass, a low flat top at the height of the transom, a dark half ring let into the pale floor.
// Not to be read from the films and built as such doors commonly are: brushes, push bars, the ceiling with its lamps, the mat well, the notices.
#include "revolver.h"
#include <cmath>
namespace {
const Tint DK{50, 52, 54}, SAT{150, 153, 155}, BRUSH{16, 16, 17};
Tint mul_(Tint t, float k) { return {uint8_t(t.r * k), uint8_t(t.g * k), uint8_t(t.b * k)}; }
struct Drum {
    World& w; MeshBuilder& m; MeshBuilder& g; vec2 c; float yaw;
    Drum(World& W, vec2 C, float y) : w(W), m(W.st), g(W.gl), c(C), yaw(y) {}
    vec3 at(float a, float r, float z) const { return {r * std::sin(a), -r * std::cos(a), z}; }      // a = 0 faces outwards
    // ring segment between two radii, round on both sides; faces: 1 outer 2 inner 4 top 8 bottom
    void arc(float r0, float r1, float z0, float z1, float a0, float a1, int n, Mat k, int faces = 15) {
        for (int i = 0; i < n; i++) { const float a = a0 + (a1 - a0) * i / n, b = a0 + (a1 - a0) * (i + 1) / n; const vec3 na = at(a, 1, 0), nb = at(b, 1, 0); auto q = [&](vec3 A, vec3 nA, vec3 B, vec3 nB, vec3 C, vec3 nC, vec3 D, vec3 nD) { const uint32_t e = m.vert(A, nA, A.x + A.y, A.z, k); m.vert(B, nB, B.x + B.y, B.z, k); m.vert(C, nC, C.x + C.y, C.z, k); m.vert(D, nD, D.x + D.y, D.z, k); for (uint32_t t : {e, e + 1, e + 2, e, e + 2, e + 3}) m.i.push_back(t); }; const vec3 U{0, 0, 1}, W{0, 0, -1};
            if (faces & 1) q(at(a, r1, z0), na, at(b, r1, z0), nb, at(b, r1, z1), nb, at(a, r1, z1), na); if (faces & 2) q(at(b, r0, z0), nb * -1.f, at(a, r0, z0), na * -1.f, at(a, r0, z1), na * -1.f, at(b, r0, z1), nb * -1.f);
            if (faces & 4) q(at(a, r1, z1), U, at(b, r1, z1), U, at(b, r0, z1), U, at(a, r0, z1), U); if (faces & 8) q(at(b, r1, z0), W, at(a, r1, z0), W, at(a, r0, z0), W, at(b, r0, z0), W); }
    }
    void mark(size_t v0, float wd, float ht, int id) { for (size_t k = v0; k < g.v.size(); k++) { auto& v = g.v[k]; v.ex[0] = uint8_t(clampf(wd * 25 + .5f, 1, 255)); v.ex[1] = uint8_t(clampf(ht * 25 + .5f, 1, 255)); v.ex[2] = uint8_t(id); v.ex[3] = 6; } }
};
void glow(MeshBuilder& m, size_t v0, int e) { for (size_t k = v0; k < m.v.size(); k++) { auto& v = m.v[k]; v.ex[0] = uint8_t(e); v.ex[1] = v.ex[2] = v.ex[3] = 0; } }
}  // namespace
void doorNotice(World& w, vec3 p, float yaw, float wd, float ht, uint32_t) {      // hangPapers() (flyers.cpp) puts a printed sheet in its place; 77: on glass, one sees its back from within
    (void)ht; w.put("notice_paper", p, yaw, 0, 0, {}, wd / .216f, -1, 0, 77);
}
void revolvingDoor(World& w, vec2 c, float yaw, float z0, float z1, float turn, uint32_t seed) {
    Drum d(w, c, yaw); auto &m = w.st, &g = w.gl; const float R = 1.045f, OP = .80f, zc = z1 - .105f; m.frame({c.x, c.y, 0}, yaw);      // R: the glass; OP: half the opening; zc: ceiling
    // enclosure: two curved sheets a side with a butt joint, a channel below and above, a slim post at each end with a brush in it
    for (float s : {-1.f, 1.f}) { const float a0 = s > 0 ? OP : -PI + OP, a1 = s > 0 ? PI - OP : -OP, mid = (a0 + a1) / 2;
        for (int h = 0; h < 2; h++) { const float b0 = h ? mid + .003f : a0, b1 = h ? a1 : mid - .003f; const int n = 9; const size_t v0 = g.v.size(); g.frame({c.x, c.y, 0}, yaw); g.tint = {238, 243, 241}; for (int i = 0; i <= n; i++) { const float a = b0 + (b1 - b0) * i / n, u = (a - b0) * R; g.vert(d.at(a, R, z0 + .07f), d.at(a, 1, 0), u, 0, M_GLASS); g.vert(d.at(a, R, zc), d.at(a, 1, 0), u, zc - z0 - .07f, M_GLASS); }
            for (int i = 0; i < n; i++) { const uint32_t e = uint32_t(v0) + uint32_t(i) * 2; for (uint32_t t : {e, e + 2, e + 3, e, e + 3, e + 1}) g.i.push_back(t); } g.tint = {}; g.frame({0, 0, 0}); d.mark(v0, (b1 - b0) * R, zc - z0 - .07f, int(seed * 41 + h * 17 + (s > 0 ? 90 : 7)) & 255); }
        m.tint = {60, 62, 62}; d.arc(R - .004f, R + .004f, z0 + .07f, zc, mid - .003f, mid + .003f, 1, M_SASH, 3); m.tint = DK; d.arc(R - .020f, R + .020f, z0, z0 + .075f, a0, a1, 18, M_SASH, 7); d.arc(R - .016f, R + .016f, zc - .03f, zc, a0, a1, 18, M_SASH, 11);
        for (float a : {a0, a1}) { const float t = .021f; m.tint = DK; d.arc(R - .030f, R + .030f, z0, zc, a - t, a + t, 2, M_SASH, 3); for (float q : {-1.f, 1.f}) { vec3 A = d.at(a + q * t, R - .030f, z0), B = d.at(a + q * t, R + .030f, z0), U{0, 0, zc - z0}; if (q > 0) m.quad(B, A, A + U, B + U, M_SASH); else m.quad(A, B, B + U, A + U, M_SASH); } }
        const int n = 6; vec3 o; const float cs = std::cos(yaw), sn = std::sin(yaw); auto W = [&](float a) { const vec3 p = d.at(a, R, z0); return vec3{c.x + p.x * cs - p.y * sn, c.y + p.x * sn + p.y * cs, z0}; }; for (int i = 0; i < n; i++) { const vec3 A = W(a0 + (a1 - a0) * i / n), B = W(a0 + (a1 - a0) * (i + 1) / n), U{0, 0, 2.6f}; for (vec3 v : {A, B, B + U, A, B + U, A + U}) w.colTri.push_back(v); } }
    // canopy: a plain fascia with a shadow gap under its upper edge, sheet cover, pale ceiling with a seam and three small lamps set back in it
    m.tint = DK; d.arc(R - .03f, R + .045f, zc, z1 - .022f, 0, 2 * PI, 56, M_SASH, 1 | 4 | 8); m.tint = {22, 23, 24}; d.arc(R, R + .030f, z1 - .022f, z1 - .012f, 0, 2 * PI, 56, M_SASH, 1); m.tint = mul_(DK, 1.1f); d.arc(R - .03f, R + .045f, z1 - .012f, z1, 0, 2 * PI, 56, M_SASH, 1 | 4 | 8); m.lathe({{R - .02f, 0}, {.3f, .012f}, {0, .014f}}, 32, {0, 0, z1 - .002f}, M_SASH, 0, 2 * PI, false);
    m.tint = {172, 174, 174}; m.lathe({{0, 0}, {.52f, 0}}, 32, {0, 0, zc + .012f}, M_SASH, 0, 2 * PI, false); m.lathe({{.525f, 0}, {R - .02f, 0}}, 40, {0, 0, zc + .012f}, M_SASH, 0, 2 * PI, false); m.tint = {60, 61, 62}; m.lathe({{.515f, 0}, {.53f, 0}}, 32, {0, 0, zc + .014f}, M_SASH, 0, 2 * PI, false); m.tint = {92, 94, 96}; m.lathe({{0, 0}, {.095f, 0}, {.095f, .02f}}, 16, {0, 0, zc - .008f}, M_SASH, 0, 2 * PI, false);
    for (int k = 0; k < 3; k++) { const float a = .5f + k * 2 * PI / 3; const vec3 p = d.at(a, .74f, zc + .006f); m.tint = {206, 206, 202}; m.lathe({{.040f, 0}, {.056f, 0}, {.058f, .006f}}, 14, p, M_CHROME, 0, 2 * PI, false); m.tint = {255, 236, 204}; const size_t v0 = m.v.size(); m.lathe({{0, 0}, {.041f, 0}}, 12, p + vec3{0, 0, .002f}, M_SASH, 0, 2 * PI, false); glow(m, v0, 236); }
    // floor: a dark ring flush with the stone, a well with a grating of slats in it
    m.tint = {58, 58, 58}; d.arc(R - .085f, R + .060f, z0 - .02f, z0 + .011f, 0, 2 * PI, 56, M_BRONZE, 1 | 4); m.tint = {118, 120, 122}; d.arc(R - .092f, R - .084f, z0 - .02f, z0 + .012f, 0, 2 * PI, 40, M_SASH, 4); m.tint = {20, 20, 20}; m.lathe({{R - .08f, 0}, {0, 0}}, 32, {0, 0, z0 + .0055f}, M_DARK, 0, 2 * PI, false);
    { const float r = R - .092f, P = .020f; const int n = int(2 * r / (P * 5)); const float x0 = -P * 5 * n / 2; m.tint = {104, 104, 104}; for (int k = 0; k < n; k++) { const float a = x0 + P * 5 * k, b = a + P * 5, e = a * b < 0 ? 0 : std::min(std::fabs(a), std::fabs(b)), l = std::sqrt(std::max(.001f, r * r - e * e)); m.bars({-l, a, z0 + .008f}, {l, a, z0 + .008f}, {l, b, z0 + .008f}, {-l, b, z0 + .008f}, P, .62f, false); } }
    // the shaft, four wings: stiles and rails of satin metal round clear glass, black brushes on three sides, a push bar on the side one comes from
    m.tint = SAT; m.cyl({0, 0, z0 + .004f}, {0, 0, zc}, .034f, .034f, 14, M_SASH, false); m.tint = DK; m.cyl({0, 0, z0 + .002f}, {0, 0, z0 + .05f}, .052f, .052f, 14, M_SASH);
    for (int k = 0; k < 4; k++) { const float e = R - .035f, zb = z0 + .022f, zt = zc - .016f, y = .017f; m.frame({c.x, c.y, 0}, yaw + turn + k * PI / 2); m.tint = SAT; m.box({e - .045f, -y, zb}, {e, y, zt}, M_SASH, 16 | 32); m.box({.034f, -y, zb}, {.074f, y, zt}, M_SASH, 1 | 16 | 32); m.box({.074f, -y, zb}, {e - .045f, y, zb + .115f}, M_SASH, 3 | 16); m.box({.074f, -y, zt - .055f}, {e - .045f, y, zt}, M_SASH, 3 | 32);
        for (float q : {-1.f, 1.f}) { m.tint = {30, 31, 32}; const float yy = q * .0085f; for (vec2 h : {vec2{zb + .115f, zb + .121f}, vec2{zt - .061f, zt - .055f}}) { if (q < 0) m.quad({.074f, yy, h.x}, {e - .045f, yy, h.x}, {e - .045f, yy, h.y}, {.074f, yy, h.y}, M_RUBBER); else m.quad({e - .045f, yy, h.x}, {.074f, yy, h.x}, {.074f, yy, h.y}, {e - .045f, yy, h.y}, M_RUBBER); } }
        m.tint = BRUSH; m.box({e, -.005f, zb}, {R - .006f, .005f, zt}, M_FABRIC, 1 | 16 | 32); m.box({.05f, -.005f, z0 + .003f}, {e, .005f, zb}, M_FABRIC, 1 | 2 | 16 | 32); m.box({.05f, -.005f, zt}, {e, .005f, zc + .01f}, M_FABRIC, 1 | 2 | 16 | 32);
        m.tint = {}; const float yp = -.072f, zp = z0 + 1.04f; m.tube({{.054f, -y, zp}, {.054f, yp + .02f, zp}, {.074f, yp, zp}, {e - .042f, yp, zp}, {e - .022f, yp + .02f, zp}, {e - .022f, -y, zp}}, .0125f, 9, M_CHROME); for (float x : {.054f, e - .022f}) m.cyl({x, -y - .005f, zp}, {x, -y, zp}, .021f, .021f, 10, M_CHROME);
        { const size_t v0 = g.v.size(); const float x0 = .074f, x1 = e - .045f, za = zb + .115f, zz = zt - .055f; g.frame({c.x, c.y, 0}, yaw + turn + k * PI / 2); g.tint = {238, 243, 241}; g.quad({x0, 0, za}, {x1, 0, za}, {x1, 0, zz}, {x0, 0, zz}, M_GLASS); const float u[4] = {0, x1 - x0, x1 - x0, 0}, v[4] = {0, 0, zz - za, zz - za}; for (size_t j = 0; j < 4; j++) { g.v[v0 + j].u = u[j]; g.v[v0 + j].v = v[j]; } g.tint = {}; g.frame({0, 0, 0}); d.mark(v0, x1 - x0, zz - za, int(seed * 29 + k * 53 + 3) & 255); }
        // two warning discs without words on each wing, at the height of the eyes
        for (float q : {-1.f, 1.f}) { m.tint = {206, 208, 204}; const float x = .74f, z = z0 + 1.50f, r = .045f, yy = q * .003f; const vec3 o{x, yy, z}; auto disc = [&](float rr, float o1) { for (int i = 0; i < 14; i++) { const float a = 2 * PI * i / 14, b = 2 * PI * (i + 1) / 14; const vec3 A{x + rr * std::cos(a), yy + q * o1, z + rr * std::sin(a)}, B{x + rr * std::cos(b), yy + q * o1, z + rr * std::sin(b)}, O = o + vec3{0, q * o1, 0}; if (q < 0) m.tri(O, A, B, M_SASH); else m.tri(O, B, A, M_SASH); } }; disc(r, 0); m.tint = {150, 52, 44}; disc(r * .82f, .0006f); m.tint = {206, 208, 204}; disc(r * .60f, .0012f); }
    }
    m.tint = {}; m.frame({0, 0, 0}); w.lights.push_back({{c.x, c.y, zc - .06f}, 3.2f, {1.f, .84f, .62f}, 210}); w.lights.back().kind = 2;
}
