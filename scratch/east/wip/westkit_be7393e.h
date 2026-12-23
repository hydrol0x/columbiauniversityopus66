// Masonry for the buildings west of Broadway and north of 120th Street: walls with holes of any shape, true reveals, mouldings run round an opening,
// single blocks and bricks, sash and leaded windows. Everything is drawn in the frame of a wall: +x right along it seen from outside, +y into the building, +z up.
#pragma once
#include "campus.h"
#include <array>
#include <algorithm>
namespace wk {
enum { NOB = 8 };
struct Hole {                                // an opening: centre, half width, sill, springing, head
    float x, hw, z0, zs; int kind = 0; float k = 0;      // kind 0 flat, 1 round, 2 pointed (k = radius over width, 1 = equilateral), 3 segmental (k = rise), 4 four-centred (k = rise)
    float rise() const { return kind == 1 ? hw : kind == 2 ? std::sqrt(std::max(0.f, k * k * 4 - (2 * k - 1) * (2 * k - 1))) * hw : kind >= 3 ? k : 0; }
    float top() const { return zs + rise(); }
    std::vector<vec2> head(int S) const {    // from the left springing over the crown to the right one
        std::vector<vec2> p; if (kind == 0) return {{x - hw, zs}, {x + hw, zs}};
        if (kind == 1) { for (int s = 0; s <= S; s++) { float a = PI - PI * s / S; p.push_back({x + hw * std::cos(a), zs + hw * std::sin(a)}); } return p; }
        if (kind == 2) { float R = 2 * hw * k, c = R - hw, a1 = std::acos(c / R); int h = std::max(2, S / 2); for (int s = 0; s <= h; s++) { float a = a1 * s / h; p.push_back({x + c - R * std::cos(a), zs + R * std::sin(a)}); } for (int s = h - 1; s >= 0; s--) { float a = a1 * s / h; p.push_back({x - c + R * std::cos(a), zs + R * std::sin(a)}); } return p; }
        if (kind == 3) { float R = (hw * hw + k * k) / (2 * k), a1 = std::asin(hw / R); for (int s = 0; s <= S; s++) { float a = -a1 + 2 * a1 * s / S; p.push_back({x + R * std::sin(a), zs + k - R + R * std::cos(a)}); } return p; }
        for (int s = 0; s <= S; s++) { float u = -1 + 2.f * s / S, q = 1 - std::fabs(u), c = std::min(q / .3f, 1.f), r = .55f * std::sqrt(std::max(0.f, 1 - (1 - c) * (1 - c))); p.push_back({x + u * hw, zs + k * (r + (1 - .55f) * std::max(0.f, (q - .12f) / .88f))}); } return p;
    }
    std::vector<vec2> outline(int S, bool sill = false) const { std::vector<vec2> p{{x - hw, z0}}; for (vec2 q : head(S)) p.push_back(q); p.push_back({x + hw, z0}); if (sill) p.push_back({x - hw, z0}); return p; }
};
inline Hole hole(float x, float w, float z0, float z1, int kind = 0, float k = 0) { Hole h{x, w / 2, z0, z1, kind, k}; if (kind) h.zs = z1 - h.rise(); return h; }      // given its total height
inline float lerpAt(const std::vector<vec2>& p, float x) { for (size_t i = 0; i + 1 < p.size(); i++) if (x <= p[i + 1].x + 1e-5f) { float d = p[i + 1].x - p[i].x; return d < 1e-6f ? p[i + 1].y : mixf(p[i].y, p[i + 1].y, clampf((x - p[i].x) / d, 0, 1)); } return p.back().y; }
// A wall with holes under any outline (gables, stepped tops). Neighbouring strips share every point on their common edge, so no cracks open.
inline void wall(MeshBuilder& b, float x0, float x1, float z0, const std::vector<vec2>& top, const std::vector<Hole>& H, Mat m, float y = 0, int S = 14) {
    std::vector<float> X{x0, x1}; std::vector<std::vector<vec2>> hd; for (auto& h : H) { hd.push_back(h.head(S)); for (vec2 q : hd.back()) X.push_back(q.x); } for (vec2 q : top) if (q.x > x0 && q.x < x1) X.push_back(q.x);
    std::sort(X.begin(), X.end()); std::vector<float> xs; for (float x : X) if (x >= x0 - 1e-5f && x <= x1 + 1e-5f && (xs.empty() || x - xs.back() > 4e-4f)) xs.push_back(x);
    struct Iv { float a, b, c, d; }; size_t n = xs.size() - 1; std::vector<std::vector<Iv>> R(n); std::vector<std::vector<float>> E(n + 1);
    for (size_t k = 0; k < n; k++) {
        float l = xs[k], r = xs[k + 1], mid = (l + r) / 2; struct Ob { float a, b, c, d; }; std::vector<Ob> o; for (size_t i = 0; i < H.size(); i++) if (mid > H[i].x - H[i].hw && mid < H[i].x + H[i].hw) o.push_back({H[i].z0, H[i].z0, lerpAt(hd[i], l + 1e-4f), lerpAt(hd[i], r - 1e-4f)}); std::sort(o.begin(), o.end(), [](const Ob& p, const Ob& q) { return p.a < q.a; });
        float ca = z0, cb = z0; auto add = [&](float ta, float tb) { if (ta - ca > 1e-3f || tb - cb > 1e-3f) { R[k].push_back({ca, cb, std::max(ta, ca), std::max(tb, cb)}); E[k].push_back(ca); E[k].push_back(R[k].back().c); E[k + 1].push_back(cb); E[k + 1].push_back(R[k].back().d); } }; for (auto& q : o) { add(q.a, q.b); ca = q.c; cb = q.d; } add(lerpAt(top, l + 1e-4f), lerpAt(top, r - 1e-4f));
    }
    for (auto& e : E) std::sort(e.begin(), e.end());
    for (size_t k = 0; k < n; k++) for (auto& q : R[k]) {
        std::vector<vec3> L, Q; auto side = [&](size_t i, float lo, float hi, std::vector<vec3>& v) { v.push_back({xs[i], y, lo}); for (float z : E[i]) if (z > v.back().z + 1e-3f && z < hi - 1e-3f) v.push_back({xs[i], y, z}); if (hi > lo + 1e-3f) v.push_back({xs[i], y, hi}); }; side(k, q.a, q.c, L); side(k + 1, q.b, q.d, Q);
        size_t i = 0, j = 0; while (i + 1 < L.size() || j + 1 < Q.size()) { bool left = j + 1 >= Q.size() || (i + 1 < L.size() && L[i + 1].z <= Q[j + 1].z); if (left) { b.tri(L[i], Q[j], L[i + 1], m); i++; } else { b.tri(L[i], Q[j], Q[j + 1], m); j++; } }
    }
}
inline void wall(MeshBuilder& b, float x0, float x1, float z0, float z1, const std::vector<Hole>& H, Mat m, float y = 0, int S = 14) { wall(b, x0, x1, z0, std::vector<vec2>{{x0, z1}, {x1, z1}}, H, m, y, S); }
// A moulding run along a path in the plane of the wall. Path goes up the left jamb, over the head and down the right one (outside on its left); profile (o = away from the opening, y) from the outer edge inwards.
inline void run(MeshBuilder& b, const std::vector<vec2>& P, bool closed, const std::vector<vec2>& prof, Mat m) {
    int n = int(P.size()); if (n < 2) return; std::vector<vec2> mit(n), dir(n); std::vector<char> soft(n, 0); std::vector<float> al(n + 1, 0); auto nl = [&](int a, int c) { vec2 d = normalize(P[c] - P[a]); return vec2{-d.y, d.x}; }; int segs = closed ? n : n - 1;
    for (int k = 0; k < n; k++) { vec2 a = closed || k ? nl((k + n - 1) % n, k) : nl(k, k + 1), c = closed || k + 1 < n ? nl(k, (k + 1) % n) : a, h = normalize(a + c); float q = std::max(.35f, dot(h, a)); mit[k] = h * (1 / q); dir[k] = h; soft[k] = dot(a, c) > .86f; }
    for (int k = 0; k < segs; k++) al[k + 1] = al[k] + length(P[(k + 1) % n] - P[k]);
    for (int k = 0; k < segs; k++) { int k1 = (k + 1) % n; vec2 fn = nl(k, k1); float acc = 0;
        for (size_t q = 0; q + 1 < prof.size(); q++) { vec2 A = prof[q], C = prof[q + 1], d = C - A; float dl = length(d); if (dl < 1e-5f) continue; vec2 pn{-d.y / dl, d.x / dl};      // the face looks out of the wall when the profile runs inwards
            auto at = [&](int i, vec2 f) { return vec3{P[i].x + mit[i].x * f.x, f.y, P[i].y + mit[i].y * f.x}; }; auto nn = [&](int i) { vec2 o = soft[i] ? dir[i] : fn; return normalize(vec3{o.x * pn.x, pn.y, o.y * pn.x}); }; 
            uint32_t i0 = b.vert(at(k, A), nn(k), al[k], acc, m), i1 = b.vert(at(k1, A), nn(k1), al[k + 1], acc, m), i2 = b.vert(at(k1, C), nn(k1), al[k + 1], acc + dl, m), i3 = b.vert(at(k, C), nn(k), al[k], acc + dl, m); b.i.insert(b.i.end(), {i0, i3, i2, i0, i2, i1}); acc += dl; } }
    if (!closed) for (int e = 0; e < 2; e++) { int k = e ? n - 1 : 0; std::vector<vec3> c; for (vec2 f : prof) c.push_back({P[k].x + mit[k].x * f.x, f.y, P[k].y + mit[k].y * f.x}); if (c.size() < 3 && c.size()) { c.push_back({c.back().x, 0, c.back().z}); c.push_back({c.front().x, 0, c.front().z}); } if (c.size() >= 3) { if (e) std::reverse(c.begin(), c.end()); b.poly(c, m); } }
}
inline void reveal(MeshBuilder& b, const Hole& h, float depth, Mat m, float y = 0, int S = 14, bool sill = true) { run(b, h.outline(S), false, {{0, y}, {0, y + depth}}, m); if (sill) b.quad({h.x - h.hw, y, h.z0}, {h.x + h.hw, y, h.z0}, {h.x + h.hw, y + depth, h.z0}, {h.x - h.hw, y + depth, h.z0}, m); }
inline void face(MeshBuilder& b, const std::vector<vec2>& p, float y, Mat m) { std::vector<vec3> q; for (vec2 a : p) q.push_back({a.x, y, a.y}); b.poly(q, m); }       // (x, z) counter-clockwise from the front
inline std::vector<vec2> disc(float x, float z, float r, int S) { std::vector<vec2> p; for (int s = 0; s < S; s++) { float a = 2 * PI * s / S; p.push_back({x + r * std::cos(a), z + r * std::sin(a)}); } return p; }
inline std::vector<vec2> ring(float x, float z, float r, int S) { auto p = disc(x, z, r, S); std::reverse(p.begin(), p.end()); return p; }      // clockwise: outside on the left, for run()
inline void prism(MeshBuilder& b, const std::vector<vec2>& p, float y0, float y1, Mat m) { face(b, p, y0, m); for (size_t k = 0; k < p.size(); k++) { vec2 a = p[k], c = p[(k + 1) % p.size()]; b.quad({c.x, y0, c.y}, {a.x, y0, a.y}, {a.x, y1, a.y}, {c.x, y1, c.y}, m); } }
// a dressed block with chamfered or sunk edges: x0..x1, z0..z1, front at y0, back at y1
inline void block(MeshBuilder& b, float x0, float x1, float z0, float z1, float y0, float y1, float c, Mat m, int skip = 0) {
    if (c <= 0) { b.box({x0, y0, z0}, {x1, y1, z1}, m, NOB | skip); return; } float a = x0 + (skip & 1 ? 0 : c), d = x1 - (skip & 2 ? 0 : c), e = z0 + (skip & 16 ? 0 : c), f = z1 - (skip & 32 ? 0 : c), y = y0 + c;
    b.quad({a, y0, e}, {d, y0, e}, {d, y0, f}, {a, y0, f}, m); if (!(skip & 1)) { b.quad({x0, y, z0}, {a, y0, e}, {a, y0, f}, {x0, y, z1}, m); b.quad({x0, y1, z0}, {x0, y, z0}, {x0, y, z1}, {x0, y1, z1}, m); } if (!(skip & 2)) { b.quad({d, y0, e}, {x1, y, z0}, {x1, y, z1}, {d, y0, f}, m); b.quad({x1, y, z0}, {x1, y1, z0}, {x1, y1, z1}, {x1, y, z1}, m); }
    if (!(skip & 32)) { b.quad({a, y0, f}, {d, y0, f}, {x1, y, z1}, {x0, y, z1}, m); b.quad({x0, y, z1}, {x1, y, z1}, {x1, y1, z1}, {x0, y1, z1}, m); } if (!(skip & 16)) { b.quad({x0, y, z0}, {x1, y, z0}, {d, y0, e}, {a, y0, e}, m); b.quad({x0, y1, z0}, {x1, y1, z0}, {x1, y, z0}, {x0, y, z0}, m); }
}
inline Tint vary(Tint t, Rng& g, float a) { float k = 1 + (g.f() - .5f) * 2 * a, w = (g.f() - .5f) * a * .5f; auto c = [](float v) { return uint8_t(clampf(v, 0, 255)); }; return {c(t.r * (k + w)), c(t.g * k), c(t.b * (k - w))}; }
// Moulded brick, one by one: colours of the hard burnt red and the black headers
struct Bricks { Tint a{150, 92, 84}, dark{92, 74, 74}; float dk = .12f, var = .16f; Mat m = M_TERRACOTTA; Tint pick(Rng& g) const { return g.f() < dk ? vary(dark, g, var * .6f) : vary(a, g, var); } };
// flat arch: bricks standing on end, splayed to a point below; x0..x1 at the foot, leaning outwards by `lean` at the top
inline void jack(MeshBuilder& b, float x0, float x1, float z0, float z1, float lean, float y0, float y1, const Bricks& B, uint64_t seed, float gap0 = 0, float gap1 = 0, float bw = .068f) {
    Rng g(seed); float mid = (x0 + x1) / 2, W = x1 - x0; int n = std::max(3, int((W + lean) / bw + .5f)); const float j = .005f; b.tint = {150, 138, 124}; face(b, {{x0, z0}, {x1, z0}, {x1 + lean, z1}, {x0 - lean, z1}}, y0 + .008f, M_CONCRETE);
    for (int k = 0; k < n; k++) { float a = mixf(x0, x1, float(k) / n) + j, c = mixf(x0, x1, float(k + 1) / n) - j, A = mixf(x0 - lean, x1 + lean, float(k) / n) + j, C = mixf(x0 - lean, x1 + lean, float(k + 1) / n) - j; if (gap1 > gap0 && (a + c) / 2 > gap0 && (a + c) / 2 < gap1) continue; bool two = k & 1; float cut = two ? .36f : .64f; for (int e = 0; e < 2; e++) { float t0 = e ? cut : 0, t1 = e ? 1 : cut, zz0 = mixf(z0, z1, t0) + (e ? j : 0), zz1 = mixf(z0, z1, t1) - j * (e ? 0 : 1); b.tint = B.pick(g); float y = y0 + g.range(-.0015f, .0015f); std::vector<vec2> p{{mixf(a, A, t0), zz0}, {mixf(c, C, t0), zz0}, {mixf(c, C, t1), zz1}, {mixf(a, A, t1), zz1}}; prism(b, p, y, y1, B.m); } }
    b.tint = {}; (void)mid;
}
// ring of bricks or stones round an arch: centre, radii, from angle a0 to a1 (counter-clockwise)
inline void voussoirs(MeshBuilder& b, float cx, float cz, float r0, float r1, float a0, float a1, int n, float y0, float y1, float joint, Mat m, const std::function<Tint(int, float&)>& f) {
    for (int k = 0; k < n; k++) { float y = y0; b.tint = f(k, y); float p = mixf(a0, a1, float(k) / n), q = mixf(a0, a1, float(k + 1) / n), e0 = joint / 2 / r0, e1 = joint / 2 / r1; prism(b, {{cx + r0 * std::cos(p + e0), cz + r0 * std::sin(p + e0)}, {cx + r1 * std::cos(p + e1), cz + r1 * std::sin(p + e1)}, {cx + r1 * std::cos(q - e1), cz + r1 * std::sin(q - e1)}, {cx + r0 * std::cos(q - e0), cz + r0 * std::sin(q - e0)}}, y, y1, m); } b.tint = {};
}
// ---- windows; y = outer face of the frame; l = level of detail 0..2 --------------------------
inline void bars(MeshBuilder& b, float x0, float x1, float z0, float z1, float y, int nx, int nz, float w, float d, Mat m = M_SASH) { for (int k = 1; k < nx; k++) { float x = mixf(x0, x1, float(k) / nx); b.box({x - w / 2, y, z0}, {x + w / 2, y + d, z1}, m, NOB | 16 | 32); } for (int k = 1; k < nz; k++) { float z = mixf(z0, z1, float(k) / nz); b.box({x0, y, z - w / 2}, {x1, y + d, z + w / 2}, m, NOB | 1 | 2); } }
inline void flatBars(MeshBuilder& b, float x0, float x1, float z0, float z1, float y, int nx, int nz, float w, Mat m = M_SASH) { for (int k = 1; k < nx; k++) { float x = mixf(x0, x1, float(k) / nx); b.quad({x - w / 2, y, z0}, {x + w / 2, y, z0}, {x + w / 2, y, z1}, {x - w / 2, y, z1}, m); } for (int k = 1; k < nz; k++) { float z = mixf(z0, z1, float(k) / nz); b.quad({x0, y, z - w / 2}, {x1, y, z - w / 2}, {x1, y, z + w / 2}, {x0, y, z + w / 2}, m); } }
inline void border(MeshBuilder& b, float x0, float x1, float z0, float z1, float y, float f, float d, Mat m, bool flat = false) { if (flat) { auto q = [&](float a, float c, float e, float g) { b.quad({a, y, e}, {c, y, e}, {c, y, g}, {a, y, g}, m); }; q(x0, x0 + f, z0, z1); q(x1 - f, x1, z0, z1); q(x0 + f, x1 - f, z0, z0 + f); q(x0 + f, x1 - f, z1 - f, z1); return; } b.box({x0, y, z0}, {x0 + f, y + d, z1}, m, NOB | 1 | 16 | 32); b.box({x1 - f, y, z0}, {x1, y + d, z1}, m, NOB | 2 | 16 | 32); b.box({x0 + f, y, z0}, {x1 - f, y + d, z0 + f}, m, NOB | 1 | 2 | 16); b.box({x0 + f, y, z1 - f}, {x1 - f, y + d, z1}, m, NOB | 1 | 2 | 32); }
inline void pane(MeshBuilder& b, float x0, float x1, float z0, float z1, float y) { Tint t = b.tint; b.tint = {}; b.quad({x0, y, z0}, {x1, y, z0}, {x1, y, z1}, {x0, y, z1}, M_GLASS); b.tint = t; }
// double-hung sash: nx panes across, nt rows above, nb below; the meeting rail at `mr` of the height
inline void sash(MeshBuilder& b, float x0, float x1, float z0, float z1, float y, int l, Tint c, int nx = 1, int nt = 1, int nb = 1, float mr = .5f, float fr = .055f) {
    float zm = mixf(z0, z1, mr); b.tint = c; if (l == 2) { pane(b, x0, x1, z0, z1, y + .05f); border(b, x0, x1, z0, z1, y, fr, 0, M_SASH, true); b.quad({x0, y, zm - .04f}, {x1, y, zm - .04f}, {x1, y, zm + .04f}, {x0, y, zm + .04f}, M_SASH); flatBars(b, x0 + fr, x1 - fr, z0, zm, y + .02f, nx, nb, .03f); flatBars(b, x0 + fr, x1 - fr, zm, z1, y + .02f, nx, nt, .03f); b.tint = {}; return; }
    border(b, x0, x1, z0, z1, y, fr, .10f, M_SASH); float a = x0 + fr, d = x1 - fr, s = .042f; pane(b, a, d, zm, z1 - fr, y + .045f); pane(b, a, d, z0 + fr, zm, y + .09f); b.box({a, y + .02f, zm - .03f}, {d, y + .075f, zm + .03f}, M_SASH, NOB | 1 | 2);
    if (l == 0) { border(b, a, d, zm, z1 - fr, y + .02f, s, .03f, M_SASH); border(b, a, d, z0 + fr, zm, y + .065f, s, .03f, M_SASH); bars(b, a + s, d - s, z0 + fr + s, zm - .03f, y + .072f, nx, nb, .022f, .03f); bars(b, a + s, d - s, zm + .03f, z1 - fr - s, y + .027f, nx, nt, .022f, .03f); } else { flatBars(b, a, d, z0 + fr, zm, y + .08f, nx, nb, .028f); flatBars(b, a, d, zm, z1 - fr, y + .035f, nx, nt, .028f); } b.tint = {};
}
inline void casement(MeshBuilder& b, float x0, float x1, float z0, float z1, float y, int l, Tint c, int nx, int nz, float fr = .045f, float bw = .022f) { b.tint = c; pane(b, x0, x1, z0, z1, y + .035f); border(b, x0, x1, z0, z1, y, fr, .05f, M_SASH, l == 2); if (l < 2) bars(b, x0 + fr, x1 - fr, z0 + fr, z1 - fr, y + .012f, nx, nz, bw, .03f); else flatBars(b, x0 + fr, x1 - fr, z0 + fr, z1 - fr, y + .012f, nx, nz, bw * 1.2f); b.tint = {}; }
inline void glassHead(MeshBuilder& b, const Hole& h, float y, int S, bool full = true) { Tint t = b.tint; b.tint = {}; auto p = full ? h.outline(S) : h.head(S); std::reverse(p.begin(), p.end()); face(b, p, y, M_GLASS); b.tint = t; }
// ---- prototypes ------------------------------------------------------------------------------
inline void proto(World& w, const std::string& name, float d0, float d1, float rad, const std::function<void(MeshBuilder&, int)>& f, bool shadow = true, bool collide = false) {      // built at real size round its own origin, three levels
    if (w.proto(name) >= 0) return; Proto q; q.name = name; q.nlod = 3; q.dist[0] = d0; q.dist[1] = d1; q.dist[2] = 1e9f; q.radius = rad; q.shadow = shadow; q.collide = collide; for (int l = 0; l < 3; l++) { MeshBuilder b; f(b, l); for (auto& v : b.v) { v.u = v.v = 0; v.ex[0] = 128; v.ex[1] = 0; } q.lod[l].v = b.v; q.lod[l].i = b.i; } w.addProto(std::move(q));
}
inline void tag(MeshBuilder& b, size_t v0, float ch, float z0) { float ph = z0 / ch - std::floor(z0 / ch); for (size_t i = v0; i < b.v.size(); i++) { b.v[i].ex[3] = uint8_t(clampf(ch * 100, 3, 255)); b.v[i].ex[1] = uint8_t(ph * 255); } }     // ashlar courses for the wall shader
inline void rain(MeshBuilder& b, size_t v0, float zt) { for (size_t i = v0; i < b.v.size(); i++) b.v[i].ex[0] = uint8_t(clampf((zt - b.v[i].p.z) / 8 * 127, 0, 127)); }      // metres below the ledge that sheds the water
struct Wall {                                // one wall of a building
    World& w; Face f; MeshBuilder& b; Rng g; int seed0;
    Wall(World& W, vec3 o, float yaw, float len, int seed = 1) : w(W), f{o, yaw, len}, b(W.st), g(uint64_t(seed) * 977 + 5), seed0(seed) {}
    Wall(World& W, const Face& F, int seed = 1) : w(W), f(F), b(W.st), g(uint64_t(seed) * 977 + 5), seed0(seed) {}
    void in(Tint t = {}) { b.frame({f.o.x, f.o.y, 0}, f.yaw); b.tint = t; }
    void out() { b.frame({0, 0, 0}); b.tint = {}; }
    void put(const std::string& n, float x, float y, float z, float W = 0, float H = 0, Tint t = {}, float s = 1) { w.put(n, fp(f, x, y, z), f.yaw, W / 2, H / 2, t, s, g.f()); }
    void plane(float x0, float x1, float z0, float z1, const std::vector<Hole>& H, Mat m, Tint t, float y = 0, float ch = 0, float cz = 0, float zt = 0) { in(t); size_t v0 = b.v.size(); wall(b, x0, x1, z0, z1, H, m, y); if (ch > 0) tag(b, v0, ch, cz); if (zt > 0) rain(b, v0, zt); b.tint = {}; }
    void gable(float x0, float x1, float z0, const std::vector<vec2>& top, const std::vector<Hole>& H, Mat m, Tint t, float y = 0, float ch = 0, float cz = 0) { in(t); size_t v0 = b.v.size(); wall(b, x0, x1, z0, top, H, m, y); if (ch > 0) tag(b, v0, ch, cz); b.tint = {}; }
    void box(vec3 a, vec3 c, Mat m, Tint t, int skip = NOB, float ch = 0, float cz = 0) { in(t); size_t v0 = b.v.size(); b.box(a, c, m, skip); if (ch > 0) tag(b, v0, ch, cz); b.tint = {}; }
    void band(float x0, float x1, const std::vector<Prof>& p, float z, Mat m, Tint t) { b.frame({0, 0, 0}); b.tint = t; Path q = facePath(f, {{x0, 0}, {x1, 0}}); b.sweep(q.p, false, p, z, m); b.tint = {}; }
};
// rusticated corner: blocks lying alternately long along one wall and along the other; the corner is at the left end of `W` (convex)
inline void corner(Wall& W, float z0, float z1, float h, float lng, float shrt, float proud, float bevel, Mat m, Tint t, bool right = false, float var = .06f) {
    int n = std::max(1, int((z1 - z0) / h + .5f)); float q = (z1 - z0) / n; float L = W.f.len; for (int k = 0; k < n; k++) { bool a = k & 1; float x1 = a ? lng : shrt, y1 = a ? shrt : lng, z = z0 + q * k; W.in(vary(t, W.g, var)); float g = bevel > 0 ? .0f : .003f; float lo = right ? L - x1 : -proud, hi = right ? L + proud : x1;
        MeshBuilder& b = W.b; if (bevel <= 0) { b.box({lo, -proud, z + g}, {hi, y1, z + q - g}, m, 0); continue; } float c = bevel;      // chamfer round both faces
        float ya = -proud, zz0 = z, zz1 = z + q; float s = right ? -1 : 1, ex = right ? L + proud : -proud, fx = right ? L - x1 : x1; auto P = [&](float u, float v, float zz) { return vec3{ex + s * u, ya + v, zz}; }; float U = std::fabs(fx - ex), V = y1 + proud; auto Q = [&](vec3 p, vec3 r, vec3 u, vec3 v) { if (right) b.quad(r, p, v, u, m); else b.quad(p, r, u, v, m); };
        Q(P(c, 0, zz0 + c), P(U - c, 0, zz0 + c), P(U - c, 0, zz1 - c), P(c, 0, zz1 - c)); Q(P(0, V - c, zz0 + c), P(0, c, zz0 + c), P(0, c, zz1 - c), P(0, V - c, zz1 - c)); Q(P(0, c, zz0 + c), P(c, 0, zz0 + c), P(c, 0, zz1 - c), P(0, c, zz1 - c));      // faces and the arris between them
        Q(P(c, 0, zz1 - c), P(U - c, 0, zz1 - c), P(U - c, c, zz1), P(c, c, zz1)); Q(P(0, V - c, zz1 - c), P(0, c, zz1 - c), P(c, c, zz1), P(c, V - c, zz1)); Q(P(c, c, zz0), P(U - c, c, zz0), P(U - c, 0, zz0 + c), P(c, 0, zz0 + c)); Q(P(c, V - c, zz0), P(c, c, zz0), P(0, c, zz0 + c), P(0, V - c, zz0 + c));
        Q(P(U - c, 0, zz0 + c), P(U, c, zz0 + c), P(U, c, zz1 - c), P(U - c, 0, zz1 - c)); Q(P(U, c, zz0), P(U, V, zz0), P(U, V, zz1), P(U, c, zz1)); Q(P(c, V, zz0 + c), P(0, V - c, zz0 + c), P(0, V - c, zz1 - c), P(c, V, zz1 - c)); }
    W.b.tint = {};
}
}
