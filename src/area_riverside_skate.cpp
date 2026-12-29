// The skate park at 108th Street in Riverside Park: an oval bowl at the north end and a street plaza south of it. The outline of both is read off the city's aerial (riverside.json);
// depth, ledges, rail and bank are the usual ones of such parks, not measured.
#include "campus.h"
void riversideCut(World& w, const std::vector<vec2>& poly, bool sheets = false); void riversideAdd(World& w, const char* name, const std::vector<SurfTri>& t);      // area_riverside.cpp
namespace {
float ss(float a, float b, float x) { x = clampf((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); }
const vec2 C{-473.4f, -628.4f}; const float RX = 9.2f, RY = 11.6f, BX0 = -488, BX1 = -463, BY0 = -712, BY1 = -709.6f, BY2 = -705.9f, BH = 1.05f; const int NA = 56, NR = 12; float zf = 5;
float down(float a, float in, float r) {      // depth of the bowl at angle a, in metres inside its lip; r from the middle to the lip
    const float north = ss(.5f, 1.f, std::sin(a)), D = mixf(2.35f, 1.15f, ss(-.7f, .35f, std::sin(a) * (1 - in / r))), R = mixf(2.5f, 1.9f, north), t = std::min(1.f, .07f + in / R); float d = D * (std::sqrt(std::max(0.f, 1 - (1 - t) * (1 - t))) - .367f * std::max(0.f, 1 - in / (R * .4f)));
    const float roll = ss(.94f, .985f, std::sin(a)); return mixf(d, D * std::min(1.f, in / 4.6f), roll);      // the roll-in at the north end, by which one also walks out
}
vec2 dirAt(int k) { const float a = 2 * PI * k / NA; return {std::cos(a), std::sin(a)}; }
void slab(World& w, vec3 lo, vec3 hi, Tint t, bool edge) {      // a ledge of concrete with angle iron let into its arrises
    auto& m = w.st; m.frame({0, 0, 0}); m.tint = t; m.box(lo, hi, M_CONCRETE, 16); if (edge) { m.tint = {118, 116, 114}; for (float x : {lo.x, hi.x}) m.box({x - .045f, lo.y - .004f, hi.z - .045f}, {x + .045f, hi.y + .004f, hi.z + .004f}, M_IRON, 16); } m.tint = {};
    vec3 q[4] = {{lo.x, lo.y, lo.z}, {hi.x, lo.y, lo.z}, {hi.x, hi.y, lo.z}, {lo.x, hi.y, lo.z}}, u{0, 0, hi.z - lo.z}; for (int k = 0; k < 4; k++) { vec3 a = q[k], b = q[(k + 1) & 3]; for (vec3 p : {a, b, b + u, a, b + u, a + u}) w.colTri.push_back(p); } for (vec3 p : {q[0] + u, q[1] + u, q[2] + u, q[0] + u, q[2] + u, q[3] + u}) w.colTri.push_back(p);
}
}
void skateGround(World& w) {      // while the ground is loaded, before its index is made
    auto it = w.ground.find("rp_skate"); if (it == w.ground.end() || it->second.empty()) return; double s = 0, a = 0; for (auto& t : it->second) { const float A = length(cross(t.b - t.a, t.c - t.a)); s += A * (t.a.z + t.b.z + t.c.z) / 3; a += A; } const float zm = float(s / a);
    auto zAt = [&, T = it->second](float x, float y) { for (auto& t : T) { const vec2 A{t.a.x, t.a.y}, B{t.b.x, t.b.y}, D{t.c.x, t.c.y}, p{x, y}; const float d = cross(B - A, D - A); if (std::fabs(d) < 1e-6f) continue; const float u = cross(p - A, D - A) / d, v = cross(B - A, p - A) / d; if (u > -.001f && v > -.001f && u + v < 1.001f) return t.a.z + (t.b.z - t.a.z) * u + (t.c.z - t.a.z) * v; } return zm; };
    zf = zAt(-476, -700); std::vector<vec2> lip; std::vector<float> lz; for (int k = 0; k < NA; k++) { vec2 d = dirAt(k); lip.push_back({C.x + d.x * RX, C.y + d.y * RY}); lz.push_back(zAt(lip.back().x, lip.back().y)); }
    std::vector<SurfTri> o; auto P = [&](int i, int k) { k %= NA; const vec2 d = dirAt(k); const float r = length(vec2{d.x * RX, d.y * RY}), f = float(i) / NR, in = r * (i == NR ? 1 : f * f * .55f + f * .45f); vec3 p{lip[size_t(k)].x - d.x * RX * in / r, lip[size_t(k)].y - d.y * RY * in / r, lz[size_t(k)]}; p.z -= i ? down(2 * PI * k / NA, in, r) : 0; return p; };
    float zc = 0; for (int k = 0; k < NA; k++) zc += P(NR - 1, k).z / NA; for (int k = 0; k < NA; k++) for (int i = 0; i < NR; i++) { vec3 a0 = P(i, k), a1 = P(i, k + 1), b0 = P(i + 1, k), b1 = P(i + 1, k + 1); if (i == NR - 1) { o.push_back({a0, a1, {C.x, C.y, zc}}); continue; } o.push_back({a0, a1, b1}); o.push_back({a0, b1, b0}); }
    riversideCut(w, lip); riversideAdd(w, "rp_skate", o);
    // the bank along the south end with its deck
    o.clear(); const float z0 = zAt((BX0 + BX1) / 2, BY2), z1 = z0 + BH; riversideCut(w, {{BX0, BY0}, {BX1, BY0}, {BX1, BY2}, {BX0, BY2}}); auto quad = [&](vec3 a, vec3 b, vec3 c, vec3 d) { o.push_back({a, b, c}); o.push_back({a, c, d}); };
    quad({BX0, BY0, z1}, {BX1, BY0, z1}, {BX1, BY1, z1}, {BX0, BY1, z1}); quad({BX0, BY1, z1}, {BX1, BY1, z1}, {BX1, BY2, zAt(BX1, BY2)}, {BX0, BY2, zAt(BX0, BY2)}); riversideAdd(w, "rp_skate", o); zf = z0;
}
void skateThings(World& w) {
    if (!w.ground.count("rp_skate")) return; auto& m = w.st; m.frame({0, 0, 0}); const Tint T{150, 148, 143}, ST{150, 152, 152};
    m.tint = ST; for (int k = 0; k < NA; k++) { if (std::sin(2 * PI * (k + .5f) / NA) > .95f) continue; vec2 a = dirAt(k), b = dirAt(k + 1); auto P = [&](vec2 d) { const float x = C.x + d.x * RX, y = C.y + d.y * RY; return vec3{x, y, w.groundZ(x + d.x * .12f, y + d.y * .12f) + .012f}; }; m.cyl(P(a), P(b), .03f, .03f, 6, M_ALU, false); }      // steel coping round the lip
    const float z1 = zf + BH; m.cyl({BX0, BY1, z1}, {BX1, BY1, z1}, .03f, .03f, 6, M_ALU); m.tint = T; for (float x : {BX0, BX1}) { const vec3 a{x, BY0, zf - .2f}, b{x, BY2, zf - .2f}, c{x, BY2, zf}, d{x, BY1, z1}, e{x, BY0, z1}; if (x == BX0) { m.tri(a, e, d, M_CONCRETE); m.tri(a, d, c, M_CONCRETE); m.tri(a, c, b, M_CONCRETE); } else { m.tri(a, d, e, M_CONCRETE); m.tri(a, c, d, M_CONCRETE); m.tri(a, b, c, M_CONCRETE); } }
    m.quad({BX1, BY0, zf - .2f}, {BX0, BY0, zf - .2f}, {BX0, BY0, z1}, {BX1, BY0, z1}, M_CONCRETE); m.tint = {60, 62, 62}; for (float z : {.55f, 1.05f}) m.cyl({BX0, BY0 + .06f, z1 + z}, {BX1, BY0 + .06f, z1 + z}, .021f, .021f, 6, M_IRON, false); for (int k = 0; k <= 12; k++) { const float x = mixf(BX0 + .05f, BX1 - .05f, k / 12.f); m.cyl({x, BY0 + .06f, z1}, {x, BY0 + .06f, z1 + 1.05f}, .021f, .021f, 6, M_IRON); }
    { vec3 a{BX0, BY0 + .06f, z1}, b{BX1, BY0 + .06f, z1}, u{0, 0, 1.1f}; for (vec3 p : {a, b, b + u, a, b + u, a + u}) w.colTri.push_back(p); }
    auto g = [&](float x, float y) { return w.groundZ(x, y); }; slab(w, {-485.6f, -694, g(-485, -691) - .1f}, {-484.9f, -687.5f, g(-485, -691) + .42f}, T, true); slab(w, {-468.2f, -697, g(-468, -694) - .1f}, {-467.4f, -691, g(-468, -694) + .36f}, T, true); slab(w, {-478.4f, -679, g(-477, -677) - .1f}, {-475.6f, -674.2f, g(-477, -677) + .20f}, T, true); slab(w, {-486.2f, -668, g(-486, -664) - .1f}, {-485.5f, -660, g(-486, -664) + .48f}, T, true); slab(w, {-466.4f, -668.5f, g(-466, -665) - .1f}, {-465.7f, -662, g(-466, -665) + .42f}, T, true);
    m.tint = {92, 94, 96}; const float zr = g(-477, -693) + .42f; m.cyl({-477, -697, zr}, {-477, -690, zr}, .03f, .03f, 8, M_IRON); for (float y : {-696.4f, -693.5f, -690.6f}) m.cyl({-477, y, zr - .42f}, {-477, y, zr}, .024f, .024f, 6, M_IRON); { vec3 a{-477, -697, zr - .4f}, b{-477, -690, zr - .4f}, u{0, 0, .42f}; for (vec3 p : {a, b, b + u, a, b + u, a + u}) w.colTri.push_back(p); } m.tint = {};
}
