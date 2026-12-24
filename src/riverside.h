// Riverside Church and what belongs to it: b_riverside.cpp the tower and the nave, b_riverside_low.cpp chancel, chapel, cloister, the wing of 1959 and the grounds.
// Heights come from the city's lidar; the west side was read off a photograph in the designation report (LP-2037) and the east side off a frame of a drone film, both with solved cameras.
#pragma once
#include "cathedral.h"
namespace rs {
using namespace gth; using cath::Lev; using cath::stack;
const float AX = -293.7f, TY = 304.85f;      // axis of the nave and the tower; middle of the tower
const Tint STONE{238, 240, 240};             // Indiana limestone, greyer and cleaner than the cathedral's
void low(World& w);
inline int seg(int l, int a, int b, int c) { return l == 0 ? a : l == 1 ? b : c; }
// a part of the church at its true height, stored round the height z0
inline void tall(World& w, const std::string& n, float z0, float d0, float d1, float rad, const std::function<void(MeshBuilder&, int)>& f, bool collide = false) {
    cath::part(w, n, d0, d1, rad, [&](MeshBuilder& b, int l) { f(b, l); const float dim = l == 0 ? 1.f : l == 1 ? .90f : .74f;      // from afar the shade of the recesses that the simple versions lack
        for (auto& v : b.v) { v.p.z -= z0; if (v.mat == CS) { if (l) for (int q = 0; q < 3; q++) v.c[q] = uint8_t(v.c[q] * dim); v.c[0] = uint8_t(v.c[0] * STONE.r / 255); v.c[1] = uint8_t(v.c[1] * STONE.g / 255); v.c[2] = uint8_t(v.c[2] * STONE.b / 255); } } }, true, collide);
}
inline void turned(MeshBuilder& b, const MeshBuilder& g, vec3 o, float yaw) { float c = std::cos(yaw), s = std::sin(yaw); uint32_t v0 = uint32_t(b.v.size()); for (auto v : g.v) { vec3 n = unpackN(v.n); v.n = packN({n.x * c - n.y * s, n.x * s + n.y * c, n.z}); v.p = {o.x + v.p.x * c - v.p.y * s, o.y + v.p.x * s + v.p.y * c, o.z + v.p.z}; b.v.push_back(v); } for (uint32_t i : g.i) b.i.push_back(i + v0); }
inline void W(MeshBuilder& b, float x0, float x1, float z0, float z1, float y, const std::vector<Pts>& H = {}, float soot = .12f, int cut = ASHLAR, float zt = 0) { S s(b, cut, soot, zt ? zt : z1); face(b, rect(x0, x1, z0, z1), H, y, CS); }
inline void band(MeshBuilder& b, const Pts& p, const std::vector<Prof>& pr, float z, float soot = .3f, bool closed = false) { S s(b, CARVED, soot); mould(b, p, pr, z, closed); }
inline void Wh(MeshBuilder& b, int l, float x0, float x1, float z0, float z1, float y, const std::vector<Hole>& H, float soot = .13f) { S s(b, ASHLAR, soot, z1); wk::wall(b, x0, x1, z0, z1, H, CS, y, seg(l, 14, 8, 4)); }      // a wall with many windows
inline Hole rh(float x, float w, float z0, float z1) { return Hole{x, w / 2, z0, z1, 0, 0}; }
const std::vector<Prof> DRIP{{0, -.06f}, {.10f, .04f}, {.16f, .06f}, {.16f, .16f}, {0, .40f}}, LEDGE{{0, -.10f}, {.08f, -.04f}, {.12f, .08f}, {.28f, .18f}, {.30f, .30f}, {.02f, .52f}}, THIN{{0, 0}, {.10f, .05f}, {.10f, .14f}, {0, .28f}};
// walls between two plans with as many corners, from z0 to z1; outside on the right of the travel
inline void tube(MeshBuilder& b, const Pts& P, float z0, const Pts& Q, float z1, float soot = .12f, float zt = 0, bool closed = false, int cut = -1) { bool slope = false; for (size_t k = 0; k < P.size(); k++) slope |= length(P[k] - Q[k]) > .06f; S s(b, cut >= 0 ? cut : slope ? BLOCKS : ASHLAR, slope ? soot + .18f : soot, slope ? 0 : zt ? zt : z1); size_t n = P.size(); for (size_t k = 0; k + 1 < n + (closed ? 1 : 0); k++) { size_t j = (k + 1) % n; if (length(P[k] - P[j]) < 1e-3f) continue; b.quad({P[k].x, P[k].y, z0}, {P[j].x, P[j].y, z0}, {Q[j].x, Q[j].y, z1}, {Q[k].x, Q[k].y, z1}, CS); } }
inline Pts sq(float x, float y, float h) { return {{x - h, y - h}, {x + h, y - h}, {x + h, y + h}, {x - h, y + h}}; }
inline Pts octo(float x, float y, float r, int n = 8) { Pts p; for (int k = 0; k < n; k++) { float a = 2 * PI * (k + .5f) / n; p.push_back({x + r / std::cos(PI / n) * std::cos(a), y + r / std::cos(PI / n) * std::sin(a)}); } return p; }      // r: to the middle of a side
inline void cap(const Carver& C, MeshBuilder& b, int l, float x, float y, float z, float s, float h) { C.put(b, "cath_cap", l + 1, {{x, y, z}, {s, 0, 0}, {0, s, 0}, {0, 0, h}}, .2f); }
inline void shaft(const Carver& C, MeshBuilder& b, int l, float x, float y, float z0, float z1, float r) { if (l == 2) return; S s(b, CARVED, .14f); b.cyl({x, y, z0 + .16f}, {x, y, z1 - r * 2.2f}, r, r, seg(l, 8, 5, 4), CS, false); b.box({x - r * 1.5f, y - r * 1.5f, z0}, {x + r * 1.5f, y + r * 1.5f, z0 + .16f}, CS, 16); if (l == 0) cap(C, b, 0, x, y, z1 - r * 3.2f, r * 3.6f, r * 3.2f); else b.box({x - r * 1.6f, y - r * 1.6f, z1 - r * 2.4f}, {x + r * 1.6f, y + r * 1.6f, z1}, CS, 32); }
// a window: hw, top at the face of the wall, hi at the glass, set back by deep; the wall must have the hole `ring()`
struct Win { float x, hw, z0, zs, top, hi, deep; int style = 1; bool hood = true, shafts = true; int orders = 2; bool dark = false; float sill = .5f;
    Pts ring(int l) const { return pointed(x, hw, z0, zs, top).outline(seg(l, 18, 10, 6)); }
    float itop() const { return top - (hw - hi) * 1.02f; } };
inline void window(const Carver& C, MeshBuilder& b, int l, const Win& q, float y, float soot = .12f) {
    const int n = seg(l, 18, 10, 6); const float d = q.hw - q.hi; { S s(b, CARVED, soot); std::vector<Row3> R; auto row = [&](float h, float yy) { Row3 r; for (vec2 p : pointed(q.x, q.hw - d * h, q.z0, q.zs, q.top - d * 1.02f * h).outline(n)) r.push_back({p.x, y + q.deep * yy, p.y}); R.push_back(r); };
        if (l == 2 || q.orders == 0) { row(0, 0); row(1, .75f); row(1, 1); } else { row(0, 0); for (int k = 0; k < q.orders; k++) { float a = float(k) / q.orders, w = 1.f / q.orders; row(a, a + w * .55f); if (l == 0) { row(a + w * .25f, a + w * .42f); row(a + w * .45f, a + w * .60f); } row(a + w, a + w * .62f); } row(1, 1); } loft(b, R); }
    { S s(b, BLOCKS, soot + .25f); b.quad({q.x - q.hw, y - .02f, q.z0}, {q.x + q.hw, y - .02f, q.z0}, {q.x + q.hi, y + q.deep, q.z0 + q.sill}, {q.x - q.hi, y + q.deep, q.z0 + q.sill}, CS); }
    Pts g = pointed(q.x, q.hi, q.z0 + q.sill * .5f, q.zs, q.itop()).outline(n); if (q.dark) face(b, g, {}, y + q.deep, M_DARK); else leaded(b, g, y + q.deep, q.x, q.z0, q.hi, q.style);
    if (q.hood && l < 2) { S s(b, CARVED, soot + .2f); Hole o = pointed(q.x, q.hw, 0, q.zs, q.top); wk::run(b, o.head(n), false, l ? std::vector<vec2>{{.24f, y}, {.16f, y - .13f}, {0, y}} : std::vector<vec2>{{.24f, y}, {.22f, y - .09f}, {.14f, y - .14f}, {.05f, y - .05f}, {0, y}}, CS); }
    if (q.shafts && l < 2) for (int k = 0; k < std::max(1, q.orders); k++) { float a = (k + .5f) / std::max(1, q.orders), r = clampf(d / std::max(1, q.orders) * .26f, .05f, .13f); for (int e = -1; e <= 1; e += 2) shaft(C, b, l, q.x + e * (q.hw - d * (k + .55f) / std::max(1, q.orders)), y + q.deep * (float(k) + .33f) / std::max(1, q.orders), q.z0 + q.sill * a, q.zs, r); }
}
// a row of openings standing on a rail: balustrades and little arcades. y: outer face, d: thickness
inline void balus(MeshBuilder& b, int l, float x0, float x1, float z, float h, float y, int n, float d = .22f, bool open = true) {
    S s(b, CARVED, .28f); b.box({x0, y - .06f, z + h - .18f}, {x1, y + d + .06f, z + h}, CS, 1 | 2); if (l == 2) { b.box({x0, y, z}, {x1, y + d, z + h - .18f}, CS, 1 | 2 | 16 | 32); return; } std::vector<Pts> H; float p = (x1 - x0) / n, w = p * .33f; for (int k = 0; k < n; k++) H.push_back(pointed(x0 + p * (k + .5f), w, z + .16f, z + h - .22f - w * 1.5f, z + h - .24f).outline(l ? 2 : 6)); slab(b, rect(x0, x1, z, z + h - .18f), H, y, d, false, open);
}
inline void corbels(MeshBuilder& b, int l, float x0, float x1, float z, float y, float p, float out, float h) { if (l == 2) return; S s(b, CARVED, .35f); int n = std::max(1, int((x1 - x0) / p + .5f)); p = (x1 - x0) / n; for (int k = 0; k < n; k++) { float x = x0 + p * (k + .5f), w = p * .22f; b.quad({x - w, y, z}, {x + w, y, z}, {x + w, y - out, z + h}, {x - w, y - out, z + h}, CS); b.tri({x - w, y, z}, {x - w, y - out, z + h}, {x - w, y, z + h}, CS); b.tri({x + w, y, z}, {x + w, y, z + h}, {x + w, y - out, z + h}, CS); } }
// the head of a buttress like a little house, ridge running back; a niche in it if wished
inline void gab(const Carver& C, MeshBuilder& b, int l, float x, float h, float y0, float y1, float ze, float zt, float soot = .2f, float fin = 0, float niche = 0) {
    const float o = h + .10f, dz = (zt - ze) / h * .10f; { S s(b, SMOOTH, soot * .7f); Pts t{{x - h, ze}, {x + h, ze}, {x, zt - .1f}}; std::vector<Pts> H; Pts a = pointed(x, h * .34f, ze + (zt - ze) * .08f, ze + (zt - ze) * .28f, ze + (zt - ze) * .50f).outline(l ? 6 : 10); if (niche > 0 && l < 2) H.push_back(a); face(b, t, H, y0, CS); if (H.size()) { S c(b, CARVED, soot); reveal(b, a, y0, y0 + niche); face(b, a, {}, y0 + niche, CS); if (l == 0) wk::run(b, pointed(x, h * .34f, 0, ze + (zt - ze) * .28f, ze + (zt - ze) * .50f).head(10), false, {{.10f, y0}, {.06f, y0 - .07f}, {0, y0}}, CS); } }
    { S s(b, BLOCKS, soot + .15f); b.quad({x - o, y1, ze - dz}, {x - o, y0 - .09f, ze - dz}, {x, y0 - .09f, zt}, {x, y1, zt}, CS); b.quad({x + o, y0 - .09f, ze - dz}, {x + o, y1, ze - dz}, {x, y1, zt}, {x, y0 - .09f, zt}, CS); } if (l < 2) { S s(b, CARVED, soot + .1f); bar(b, {{x - o + .03f, ze - dz}, {x, zt - .07f}}, false, .14f, y0 - .11f, .12f, 1); bar(b, {{x, zt - .07f}, {x + o - .03f, ze - dz}}, false, .14f, y0 - .11f, .12f, 1); } if (fin > 0) { S s(b, CARVED, soot + .2f); finial(C, b, {x, y0 + .1f, zt - .08f}, fin, std::min(2, l + 1), soot + .2f); }
}
// figures climbing up both sides of a pointed arch, one over the other, each under its little canopy; n to a side, wide: width of the hollow they sit in, y: its back
inline void climb(const Carver& C, MeshBuilder& b, int l, const Hole& h, int n, float wide, float y, int seed, float soot = .2f) {
    if (l == 2) return; Pts P = h.outline(48); P.resize(P.size() / 2 + 1); float L = 0; for (size_t k = 0; k + 1 < P.size(); k++) L += length(P[k + 1] - P[k]); const float s = L / n; auto at = [&](float t) { for (size_t k = 0; k + 1 < P.size(); k++) { float d = length(P[k + 1] - P[k]); if (t <= d || k + 2 == P.size()) return P[k] + (P[k + 1] - P[k]) * (t / std::max(d, 1e-5f)); t -= d; } return P.back(); };
    for (int i = 0; i < n; i++) { vec2 a = at(i * s + .01f), c = at((i + 1) * s - .01f), u = normalize(c - a), v{u.y, -u.x}; const std::string m = "rs_seat" + std::to_string(i == 0 ? seed % 3 : (seed + i * 2) % 5); const float hi = s / 1.10f, w = std::min(hi, wide / .45f); for (int e = -1; e <= 1; e += 2) { const float f = -float(e); C.put(b, m, l == 0 && i == 0 ? 0 : l + 1, {{f * a.x, y, a.y}, {f * v.x * w, 0, v.y * w}, {0, w, 0}, {f * u.x * hi, 0, u.y * hi}}, soot); } }
}
// a vine winding in relief along a line in the plane y, a leaf in every bend
inline void vine(MeshBuilder& b, const Pts& P, float y, float wave, float amp, float r, int l) {
    if (l == 2) return; std::vector<vec3> V; float T = 0; const float st = wave / (l ? 4 : 8); int c = 0; for (size_t k = 0; k + 1 < P.size(); k++) { vec2 d = P[k + 1] - P[k]; const float L = length(d); if (L < 1e-5f) continue; d = d * (1 / L); const vec2 u{-d.y, d.x}; for (; c * st < T + L; c++) { const float s = c * st, w = std::sin(2 * PI * s / wave); const vec2 q = P[k] + d * (s - T); V.push_back({q.x + u.x * amp * w, y, q.y + u.y * amp * w}); if (c % (l ? 2 : 4) == (l ? 1 : 2)) { const vec2 f = q - u * (amp * .45f * w); const float R = r * 2.6f; if (!l) knob(b, {f.x, y, f.y}, r * 2.3f, 1); else for (int j = 0; j < 4; j++) { const float t = PI / 2 * j, o = t + PI / 2; b.tri({f.x + R * std::cos(t), y, f.y + R * std::sin(t)}, {f.x + R * std::cos(o), y, f.y + R * std::sin(o)}, {f.x, y - R, f.y}, CS); } } } T += L; } b.tube(V, r, l ? 3 : 4, CS);
}
inline float yawOf(int s) { return s == 0 ? 0 : s == 1 ? PI / 2 : s == 2 ? PI : -PI / 2; }      // 0 S, 1 E, 2 N, 3 W
// a frame of a wall in the static mesh and for things set along it
struct At { World& w; MeshBuilder& b; Carver C; vec2 o; float yaw; At(World& W_, vec2 O, float Y) : w(W_), b(W_.st), C{W_}, o(O), yaw(Y) { in(); } void in() { b.frame({o.x, o.y, 0}, yaw); b.tint = STONE; } ~At() { b.frame({0, 0, 0}); b.tint = {}; }
    vec3 p(float x, float y, float z) const { float c = std::cos(yaw), s = std::sin(yaw); return {o.x + x * c - y * s, o.y + x * s + y * c, z}; } void put(const std::string& n, float x, float y, float z, float s = 1, float turn = 0) { w.put(n, p(x, y, z), yaw + turn, 0, 0, n.rfind("cath", 0) == 0 || n.rfind("rs_", 0) == 0 ? STONE : Tint{}, s); } };
}
