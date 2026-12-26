// Gothic brick-and-brownstone kit for the Teachers College block (b_teachers.cpp, b_teachers_west.cpp, b_teachers_north.cpp).
// A wall is drawn in a Fr: `a` is the world coordinate along the wall (x for walls facing south or north, y for east and west),
// `y` runs into the building from the wall plane, z is true height. Openings are Op; every window is a stone plate with
// chamfered lights, mullions, transoms and frames, built once per type as an instanced prototype with three levels of detail.
#pragma once
#include "campus.h"
#include <map>
namespace tc {
const Mat SM = M_LIMESTONE;
enum { NB = 8 };
struct Op { float a, z0, zs, hw; int k = 0; float r = 0; std::vector<vec2> pts; };      // k: 0 flat head at zs, 1 round, 2 four-centred, 3 pointed, 4 segmental; r rise; pts: own head line (offset from a, height)
inline std::vector<vec2> headPts(const Op& o, int S) {                    // left springing to right springing, relative to o.a
    if (!o.pts.empty()) return o.pts; float h = o.hw, z = o.zs, r = o.r; std::vector<vec2> p; if (!o.k) return {{-h, z}, {h, z}};
    if (o.k == 1 || o.k == 4) { float R = o.k == 1 ? h : (h * h + r * r) / (2 * r), c = o.k == 1 ? z : z + r - R, a0 = o.k == 1 ? PI / 2 : std::asin(h / R); for (int s = 0; s <= S; s++) { float a = -a0 + 2 * a0 * s / S; p.push_back({R * std::sin(a), c + R * std::cos(a)}); } return p; }
    S = std::max(2, S / 2); std::vector<vec2> q;                           // right half from the springing up to the point
    if (o.k == 3) { float R = (h * h + r * r) / (2 * h), c = h - R, a1 = std::atan2(r, -c); for (int s = 0; s <= S; s++) { float a = a1 * s / S; q.push_back({c + R * std::cos(a), z + R * std::sin(a)}); } }
    else { float rr = std::min(.86f * r, .92f * h), cx = h - rr, D = std::sqrt(cx * cx + r * r), al = std::atan2(r, -cx), ph = al - std::acos(clampf(rr / D, -1, 1)); int n = std::max(2, S * 2 / 3); for (int s = 0; s <= n; s++) { float a = ph * s / n; q.push_back({cx + rr * std::cos(a), z + rr * std::sin(a)}); } vec2 e = q.back(), t{0, z + r}; for (int s = 1; s <= S - n + 1; s++) { float u = float(s) / (S - n + 1); vec2 m = e + (t - e) * u; m.y += .035f * r * 4 * u * (1 - u); q.push_back(m); } }
    for (auto& v : q) p.push_back({-v.x, v.y}); for (size_t s = q.size() - 1; s-- > 0;) p.push_back(q[s]); return p;
}
inline std::vector<vec2> outline(const Op& o, int S) { auto h = headPts(o, S); std::vector<vec2> p{{o.a - o.hw, o.z0}, {o.a + o.hw, o.z0}}; for (size_t s = h.size(); s-- > 0;) p.push_back({o.a + h[s].x, h[s].y}); return p; }      // counter-clockwise from the front
// surface swept along a line on the wall (x, z); prof: (distance to the left of the line, depth). Along an outline the left is the inside of the opening.
inline std::vector<vec2> offs(const std::vector<vec2>& p, bool closed, float d) {
    size_t n = p.size(); std::vector<vec2> r(n); auto nm = [&](size_t a, size_t b) { vec2 e = normalize(p[b] - p[a]); return vec2{-e.y, e.x}; };
    for (size_t i = 0; i < n; i++) { bool f = !closed && i == 0, l = !closed && i == n - 1; vec2 a = f ? nm(0, 1) : nm((i + n - 1) % n, i), b = l ? a : nm(i, (i + 1) % n); if (f) a = b; float c = 1 + dot(a, b); vec2 m = (a + b) * (1 / std::max(.35f, c)); r[i] = p[i] + m * d; } return r;
}
inline void loft(MeshBuilder& b, const std::vector<vec2>& p, bool closed, const std::vector<vec2>& prof, Mat m) {
    size_t n = p.size(); std::vector<vec2> A = offs(p, closed, prof[0].x); for (size_t q = 1; q < prof.size(); q++) { auto B = offs(p, closed, prof[q].x); float y0 = prof[q - 1].y, y1 = prof[q].y; for (size_t i = 0; i + (closed ? 0 : 1) < n; i++) { size_t j = (i + 1) % n; b.quad({A[i].x, y0, A[i].y}, {A[j].x, y0, A[j].y}, {B[j].x, y1, B[j].y}, {B[i].x, y1, B[i].y}, m); } A = B; }
}
inline void loft2(MeshBuilder& b, const std::vector<vec2>& A, float ya, const std::vector<vec2>& B, float yb, Mat m) { for (size_t i = 0; i + 1 < A.size(); i++) b.quad({A[i].x, ya, A[i].y}, {A[i + 1].x, ya, A[i + 1].y}, {B[i + 1].x, yb, B[i + 1].y}, {B[i].x, yb, B[i].y}, m); }
inline void fill(MeshBuilder& b, const std::vector<vec2>& p, float y, Mat m) { std::vector<vec3> q; for (vec2 v : p) q.push_back({v.x, y, v.y}); b.poly(q, m); }
inline void prism(MeshBuilder& b, const std::vector<vec2>& p, float y0, float y1, Mat m) { fill(b, p, y0, m); for (size_t k = 0; k < p.size(); k++) { vec2 a = p[k], c = p[(k + 1) % p.size()]; b.quad({c.x, y0, c.y}, {a.x, y0, a.y}, {a.x, y1, a.y}, {c.x, y1, c.y}, m); } }
inline void rib(MeshBuilder& b, const std::vector<vec2>& p, float hw, float y0, float y1, Mat m, bool sides = true) {      // flat bar of tracery following a line
    auto L = offs(p, false, hw), R = offs(p, false, -hw); for (size_t i = 0; i + 1 < p.size(); i++) { b.quad({R[i].x, y0, R[i].y}, {R[i + 1].x, y0, R[i + 1].y}, {L[i + 1].x, y0, L[i + 1].y}, {L[i].x, y0, L[i].y}, m); if (!sides) continue; b.quad({L[i].x, y0, L[i].y}, {L[i + 1].x, y0, L[i + 1].y}, {L[i + 1].x, y1, L[i + 1].y}, {L[i].x, y1, L[i].y}, m); b.quad({R[i + 1].x, y0, R[i + 1].y}, {R[i].x, y0, R[i].y}, {R[i].x, y1, R[i].y}, {R[i + 1].x, y1, R[i + 1].y}, m); }
}
// wall between x0 and x1 from z0 to a top line, which may slope: brk are the places where it bends
template <class T> void wallTo(MeshBuilder& b, float x0, float x1, float z0, T top, const std::vector<float>& brk, std::vector<Op> op, Mat m, float y, int S) {
    std::sort(op.begin(), op.end(), [](const Op& a, const Op& c) { return a.a < c.a; }); float cx = x0;
    auto strip = [&](float a, float c, float za, float zc) { std::vector<float> xs{a}; for (float q : brk) if (q > a + 1e-3f && q < c - 1e-3f) xs.push_back(q); xs.push_back(c); for (size_t i = 0; i + 1 < xs.size(); i++) { float u0 = (xs[i] - a) / (c - a), u1 = (xs[i + 1] - a) / (c - a), t0 = top(xs[i]), t1 = top(xs[i + 1]), b0 = mixf(za, zc, u0), b1 = mixf(za, zc, u1); if (t0 - b0 < 1e-3f && t1 - b1 < 1e-3f) continue; if (t0 - b0 < 1e-3f) b.tri({xs[i], y, b0}, {xs[i + 1], y, b1}, {xs[i + 1], y, t1}, m); else if (t1 - b1 < 1e-3f) b.tri({xs[i], y, b0}, {xs[i + 1], y, b1}, {xs[i], y, t0}, m); else b.quad({xs[i], y, b0}, {xs[i + 1], y, b1}, {xs[i + 1], y, t1}, {xs[i], y, t0}, m); } };
    for (auto& o : op) { float l = o.a - o.hw, r = o.a + o.hw; if (l > cx + 1e-3f) strip(cx, l, z0, z0); if (o.z0 > z0 + 1e-3f) b.quad({l, y, z0}, {r, y, z0}, {r, y, o.z0}, {l, y, o.z0}, m); auto h = headPts(o, S); for (size_t s = 0; s + 1 < h.size(); s++) if (h[s + 1].x - h[s].x > 1e-4f) strip(o.a + h[s].x, o.a + h[s + 1].x, h[s].y, h[s + 1].y); cx = r; }
    if (x1 > cx + 1e-3f) strip(cx, x1, z0, z0);
}
inline void wallS(MeshBuilder& b, float x0, float x1, float z0, float z1, const std::vector<Op>& op, Mat m, float y, int S) { wallTo(b, x0, x1, z0, [&](float) { return z1; }, {}, op, m, y, S); }

// ---- prototypes ------------------------------------------------------------------------------------------------------------
struct Part { MeshBuilder k[3]; int n = 3; };
inline void reg3(World& w, const std::string& name, Part& p, float d0, float d1, float d2, float rad, bool shadow = true, bool collide = false) {
    Proto q; q.name = name; q.nlod = p.n; q.dist[0] = d0; q.dist[1] = d1; q.dist[2] = d2; q.radius = rad; q.shadow = shadow; q.collide = collide;
    for (int l = 0; l < p.n; l++) { for (auto& v : p.k[l].v) { v.u = v.v = 0; v.ex[0] = 128; v.ex[1] = v.mat == M_SASH || v.mat == M_PAINT ? 255 : 0; } q.lod[l].v = p.k[l].v; q.lod[l].i = p.k[l].i; } w.addProto(std::move(q));      // frames take the colour of the instance
}
enum { SQ = 0, PANEL = 10, LOUVRE = 11, BLIND = 12 };
struct Rw { float z0, z1; int k = 0; float r = 0; };                       // one row of lights; k as in Op, or PANEL (sunk stone), LOUVRE, BLIND (painted wood)
struct GW {
    std::vector<float> L, M; std::vector<Rw> R; float jamb = .16f, top = .28f, bot = .12f, tooth = .17f, th = .34f, yf = -.02f, ch = .045f, cd = .10f, rev = .24f, sillOut = .09f; int hood = 0;
    int sash = 1; Tint st{255, 255, 255}, fr{255, 255, 255}, bl{255, 255, 255}; float fw = .045f; std::function<void(std::vector<Op>&, int)> edit; std::function<void(MeshBuilder&, int)> more; float d0 = 34, d1 = 105;
};
struct GI { float zc, hw, hh; };
inline std::map<std::string, GI>& info() { static std::map<std::string, GI> m; return m; }
inline void bars(MeshBuilder& b, float x0, float x1, float z0, float z1, float y, int style, int l, float fw) {      // 1 double-hung, 2 leaded casement, 3 one cross bar
    if (style == 1) { float zm = (z0 + z1) / 2; b.box({x0, y - .055f, zm - .028f}, {x1, y - .005f, zm + .028f}, M_SASH, NB | 1 | 2); if (l == 0) { b.box({x0, y - .03f, z0}, {x1, y - .003f, z0 + .075f}, M_SASH, NB | 1 | 2 | 16); for (float x : {x0, x1 - .035f}) b.box({x, y - .05f, zm}, {x + .035f, y - .003f, z1}, M_SASH, NB | 16 | 32); } }
    if (style == 2) { b.box({x0, y - .04f, (z0 + z1) / 2 - .02f}, {x1, y - .004f, (z0 + z1) / 2 + .02f}, M_SASH, NB | 1 | 2); if (l == 0) for (int s = 1; s < 4; s++) { float x = mixf(x0, x1, s / 4.f); b.quad({x - .007f, y - .008f, z0}, {x + .007f, y - .008f, z0}, {x + .007f, y - .008f, z1}, {x - .007f, y - .008f, z1}, M_SASH); } }
    if (style == 3) b.box({x0, y - .04f, (z0 + z1) / 2 - .02f}, {x1, y - .004f, (z0 + z1) / 2 + .02f}, M_SASH, NB | 1 | 2);
}
inline void gwin(World& w, const std::string& name, GW g) {
    if (g.M.empty()) g.M.push_back(.16f); while (g.M.size() + 1 < g.L.size()) g.M.push_back(g.M.back()); float W = 0; for (size_t i = 0; i < g.L.size(); i++) W += g.L[i] + (i ? g.M[i - 1] : 0); auto topOf = [&](const Rw& r) { return r.z1 + (r.k == 1 ? .5f * g.L[0] : r.r); };
    float zt = topOf(g.R.back()), zb = g.R[0].z0, zc = (zb + zt) / 2, X = W / 2 + g.jamb, Z0 = zb - g.bot, Z1 = zt + g.top; Part P;
    for (int l = 0; l < 3; l++) {
        MeshBuilder& b = P.k[l]; b.frame({0, 0, -zc}); const bool great = g.L.size() == 1 && g.R[0].k > 1 && g.L[0] > 2.f /* one broad arch: seen from the pavement its corners showed */; int S = l == 0 ? great ? 26 : 10 : l == 1 ? great ? 14 : 8 : 4; float ch = l < 2 ? g.ch : 0; b.tint = g.st;
        for (size_t q = 0; q < g.R.size(); q++) {
            const Rw& r = g.R[q]; float z0 = q ? (topOf(g.R[q - 1]) + r.z0) / 2 : Z0, z1 = q + 1 < g.R.size() ? (topOf(r) + g.R[q + 1].z0) / 2 : Z1; std::vector<Op> op; float x = -W / 2; for (size_t i = 0; i < g.L.size(); i++) { Op o{x + g.L[i] / 2, r.z0 - ch, r.z1 + (r.k % 10 ? 0 : ch), g.L[i] / 2 + ch, r.k < 10 ? r.k : 0, r.k == 1 ? 0 : r.k < 10 && r.k ? r.r + ch : 0}; op.push_back(o); x += g.L[i] + (i < g.M.size() ? g.M[i] : 0); } if (g.edit && l < 3) g.edit(op, int(q));
            b.tint = g.st; wallS(b, -X, X, z0, z1, op, SM, g.yf, S); float rev = r.k == PANEL ? g.yf + .07f : g.rev;
            for (auto& o : op) { auto p = outline(o, S); b.tint = g.st; loft(b, p, true, l < 2 && r.k != PANEL ? std::vector<vec2>{{0, g.yf}, {ch, g.yf + g.cd}, {ch, rev}} : std::vector<vec2>{{0, g.yf}, {ch, rev}}, SM); auto in = offs(p, true, ch);
                if (r.k == PANEL) { fill(b, in, rev, SM); continue; } if (r.k == BLIND) { b.tint = g.bl; fill(b, in, rev - .03f, M_SASH); b.tint = g.fr; loft(b, in, true, {{0, rev - .06f}, {g.fw, rev - .06f}, {g.fw, rev - .03f}}, M_SASH); continue; }
                float x0 = o.a - o.hw + ch, x1 = o.a + o.hw - ch, zz0 = o.z0 + ch, zz1 = o.zs - (r.k % 10 ? 0 : ch);
                if (r.k == LOUVRE) { b.tint = {60, 54, 50}; fill(b, in, rev, M_DARK); if (l < 2) { int n = int((zz1 - zz0) / .11f); for (int s = 0; s < n; s++) { float z = zz0 + (zz1 - zz0) * s / n; b.quad({x0, rev - .09f, z}, {x1, rev - .09f, z}, {x1, rev - .02f, z + .085f}, {x0, rev - .02f, z + .085f}, M_PAINT); } } else { b.quad({x0, rev - .01f, zz0}, {x1, rev - .01f, zz0}, {x1, rev - .01f, zz1}, {x0, rev - .01f, zz1}, M_PAINT); } continue; }
                b.tint = {}; fill(b, in, rev, M_GLASS); b.tint = g.fr; float fw = g.fw; loft(b, in, true, l < 2 ? std::vector<vec2>{{0, rev - .06f}, {fw, rev - .06f}, {fw, rev}} : std::vector<vec2>{{0, rev - .04f}, {fw, rev - .04f}}, M_SASH); if (r.z1 - r.z0 > 1.0f || g.sash == 2) bars(b, x0 + fw, x1 - fw, zz0 + fw, zz1 - fw, rev, g.sash, l, fw); }
        }
        b.tint = g.st; float yb = .01f; if (l < 2 && g.yf < 0) { b.quad({-X, yb, Z0}, {-X, g.yf, Z0}, {-X, g.yf, Z1}, {-X, yb, Z1}, SM); b.quad({X, g.yf, Z0}, {X, yb, Z0}, {X, yb, Z1}, {X, g.yf, Z1}, SM); b.quad({-X, g.yf, Z1}, {X, g.yf, Z1}, {X, yb, Z1}, {-X, yb, Z1}, SM); }
        if (g.tooth > 0) { int n = std::max(2, int((Z1 - Z0) / g.th + .5f)); if (n % 2 == 0) n++; float h = (Z1 - Z0) / n; for (int s = 0; s < n; s += 2) for (int e = -1; e <= 1; e += 2) { float a = e < 0 ? -X - g.tooth : X, c = a + g.tooth; b.tint = {uint8_t(g.st.r * (s % 4 ? .95f : 1.f)), uint8_t(g.st.g * (s % 4 ? .95f : 1.f)), uint8_t(g.st.b * (s % 4 ? .94f : 1.f))}; b.box({a, g.yf, Z0 + h * s}, {c, yb, Z0 + h * (s + 1)}, SM, NB | (e < 0 ? 2 : 1) | (l == 2 ? 1 | 2 | 16 | 32 : 0)); } b.tint = g.st; }
        if (g.sillOut > 0) { float s = g.sillOut, e = X + .03f; b.sweep({{-e, .01f}, {-e, g.yf}, {e, g.yf}, {e, .01f}}, false, l < 2 ? std::vector<Prof>{{0, zb - g.bot - .03f}, {s * .7f, zb - g.bot}, {s, zb - g.bot + .02f}, {s, zb - .055f}, {0, zb - .005f}} : std::vector<Prof>{{0, zb - g.bot - .02f}, {s, zb - g.bot}, {s, zb - .055f}, {0, zb - .005f}}, 0, SM); }
        if (g.hood) { float e = X + .08f, z = Z1 - .08f, d = g.hood > 1 ? std::min(.45f, (zt - zb) * .3f) : .22f; auto pr = [&](float x0, float x1, float z0, float z1) { b.box({x0, g.yf - .10f, z0}, {x1, .01f, z1}, SM, NB); }; pr(-e, e, z, z + .11f); if (l < 2) { b.quad({-e, g.yf - .10f, z + .11f}, {e, g.yf - .10f, z + .11f}, {e, 0, z + .16f}, {-e, 0, z + .16f}, SM); pr(-e, -e + .09f, z - d, z); pr(e - .09f, e, z - d, z); } }
        if (g.more) g.more(b, l); b.tint = {}; b.frame({0, 0, 0});
    }
    info()[name] = {zc, W / 2, (zt - zb) / 2}; reg3(w, name, P, g.d0, g.d1, 1e9f, std::max(X + g.tooth, (Z1 - Z0) / 2) + .4f);
}
// ---- walls ------------------------------------------------------------------------------------------------------------------
// seeds of the rooms behind the glass: lit -1 never lit and no blind, 1 always lit, 0 as it comes
inline float room(int k, int lit = 0) { auto h11 = [](float p) { p = p * .1031f - std::floor(p * .1031f); p *= p + 33.33f; p *= p + p; return p - std::floor(p); }; float s = .11f + .0137f * k; for (int i = 0; i < 60000; i++, s += .01713f) { s -= std::floor(s); float e = s * 911 + 1, b = h11(e * 2.17f), r = h11(e * 1.93f); if (lit < 0 ? b > .57f && b < .88f && r < .5f : lit == 2 ? b < .5f && r < .5f : lit > 0 ? b > .57f && b < .88f && r > .955f : true) break; } return s; }
struct Fr {
    World& w; MeshBuilder& b; vec2 o; float yaw, cs, sn, sg = 1; float eave = 0;
    Fr(World& w_, int side, float pl) : w(w_), b(w_.st), o(side & 1 ? vec2{pl, 0} : vec2{0, pl}), yaw(side == 0 ? 0 : side == 1 ? PI / 2 : side == 2 ? PI : -PI / 2), cs(side == 0 ? 1.f : side == 2 ? -1.f : 0.f), sn(side == 1 ? 1.f : side == 3 ? -1.f : 0.f), sg(side < 2 ? 1.f : -1.f) {}
    Fr(World& w_, vec2 at, float yw) : w(w_), b(w_.st), o(at), yaw(yw), cs(std::cos(yw)), sn(std::sin(yw)) {}
    vec3 at(float a, float y, float z) const { float x = sg * a; return {o.x + x * cs - y * sn, o.y + x * sn + y * cs, z}; }
    void in(Tint t = {}) { b.frame({o.x, o.y, 0}, yaw); b.tint = t; }
    void out() { b.tint = {}; b.frame({0, 0, 0}); }
    void rain(size_t v0) { if (eave > 0) for (size_t i = v0; i < b.v.size(); i++) b.v[i].ex[0] = uint8_t(clampf((eave - b.v[i].p.z) * 127 / 8, 0, 127)); }
    std::vector<Op> loc(std::vector<Op> q) const { if (sg < 0) for (auto& p : q) { p.a = -p.a; std::reverse(p.pts.begin(), p.pts.end()); for (auto& v : p.pts) v.x = -v.x; } return q; }
    void wall(float a0, float a1, float z0, float z1, const std::vector<Op>& op, float rev, Mat m, Tint t, float y = 0, int S = 12) { in(t); size_t v0 = b.v.size(); auto q = loc(op); wallS(b, std::min(sg * a0, sg * a1), std::max(sg * a0, sg * a1), z0 - .002f, z1, q, m, y, S); if (rev > 0) for (auto& p : q) loft(b, outline(p, S), true, {{0, y}, {0, y + rev}}, m); rain(v0); out(); }
    template <class T> void wallUp(float a0, float a1, float z0, T top, std::vector<float> brk, const std::vector<Op>& op, float rev, Mat m, Tint t, float y = 0, int S = 12) { in(t); auto q = loc(op); for (float& v : brk) v *= sg; std::sort(brk.begin(), brk.end()); wallTo(b, std::min(sg * a0, sg * a1), std::max(sg * a0, sg * a1), z0 - .002f, [&](float x) { return top(sg * x); }, brk, q, m, y, S); if (rev > 0) for (auto& p : q) loft(b, outline(p, S), true, {{0, y}, {0, y + rev}}, m); out(); }
    void course(float a0, float a1, float z0, float z1, const std::vector<Op>& op, float rev, Tint t, float y, float ch, Mat m = SM) { size_t v0 = b.v.size(); wall(a0, a1, z0, z1, op, rev, m, t, y); float ph = z0 / ch - std::floor(z0 / ch); for (size_t i = v0; i < b.v.size(); i++) { b.v[i].ex[3] = uint8_t(clampf(ch * 100, 1, 255)); b.v[i].ex[1] = uint8_t(ph * 255); } }
    void box(float a0, float a1, float y0, float y1, float z0, float z1, Mat m, Tint t, int skip = NB) { in(t); b.box({std::min(sg * a0, sg * a1), y0, z0}, {std::max(sg * a0, sg * a1), y1, z1}, m, skip); out(); }
    void mould(float a0, float a1, const std::vector<Prof>& pr, float z, Mat m, Tint t, float y = 0, float ret = .25f) { in(t); float l = std::min(sg * a0, sg * a1), r = std::max(sg * a0, sg * a1); b.sweep(ret > 0 ? std::vector<vec2>{{l, y + ret}, {l, y}, {r, y}, {r, y + ret}} : std::vector<vec2>{{l, y}, {r, y}}, false, pr, z, m); out(); }
    void pr(std::vector<vec2> p, float y0, float y1, Mat m, Tint t) { in(t); if (sg < 0) { std::reverse(p.begin(), p.end()); for (auto& v : p) v.x = -v.x; } prism(b, p, y0, y1, m); out(); }
    void slab(vec3 p, vec3 q, vec3 r, vec3 s, Mat m, Tint t) { in(t); for (vec3* v : {&p, &q, &r, &s}) v->x *= sg; if (sg > 0) b.quad(p, q, r, s, m); else b.quad(q, p, s, r, m); out(); }      // counter-clockwise from the front, x = a
    void slope(float a0, float a1, float y0, float z0, float y1, float z1, Mat m, Tint t) { slab({a0, y0, z0}, {a1, y0, z0}, {a1, y1, z1}, {a0, y1, z1}, m, t); }
    void win(const std::string& n, float a, float y, float z, float seed, Tint t = {}) { auto it = info().find(n); if (it == info().end()) { fprintf(stderr, "teachers: no window %s\n", n.c_str()); return; } w.put(n, at(a, y, z + it->second.zc), yaw, it->second.hw, it->second.hh, t, 1, seed); }
    void put(const char* n, float a, float y, float z, Tint t = {}, float s = 1, float turn = 0) { w.put(n, at(a, y, z), yaw + turn, 0, 0, t, s); }
};
// gable: wall with a pointed top, stone coping on kneelers, roof running back to `deep`
struct Gb { float a, h, zb, zk, za; float y = 0, cope = .17f, out = .05f, wide = .34f, deep = 4; Mat m = M_BRICK_RED; Tint t, st, roof{255, 255, 255}; std::vector<Op> op; bool kneel = true; float rw = 0; float side = -1; };      // side: depth of the cheek walls
inline void gable(Fr& F, const Gb& g) {
    float s = (g.za - g.zk) / g.h; F.wallUp(g.a - g.h, g.a + g.h, g.zb, [&](float a) { return g.zk + (g.h - std::fabs(a - g.a)) * s; }, {g.a}, g.op, .24f, g.m, g.t, g.y);
    float L = std::sqrt(1 + s * s), i = .10f * L, o = g.cope * L, e = .10f; F.pr({{g.a + g.h + e, g.zk - e * s + o}, {g.a, g.za + o}, {g.a - g.h - e, g.zk - e * s + o}, {g.a - g.h - e, g.zk - e * s - i}, {g.a, g.za - i}, {g.a + g.h + e, g.zk - e * s - i}}, g.y - g.out, g.y + g.wide, SM, g.st);
    if (g.kneel) for (int q = -1; q <= 1; q += 2) { float c = g.a + q * (g.h - .05f); F.box(c - .24f, c + .24f, g.y - g.out - .03f, g.y + g.wide + .02f, g.zk - .55f, g.zk + .16f, SM, g.st, 0); }
    if (g.deep > 0) for (int q = -1; q <= 1; q += 2) { vec3 A{g.a + q * (g.h + .02f), g.y + g.wide - .05f, g.zk - .02f}, B{g.a, g.y + g.wide - .05f, g.za}; vec3 A1 = A, B1 = B; A1.y = B1.y = g.y + g.deep; if (q > 0) F.slab(A, A1, B1, B, M_SLATE, g.roof); else F.slab(A1, A, B, B1, M_SLATE, g.roof); }
    if (g.side > 0) for (int q = -1; q <= 1; q += 2) { float x = g.a + q * g.h; vec3 p0{x, g.y, g.zb}, p1{x, g.y + g.side, g.zb}, p2{x, g.y + g.side, g.zk}, p3{x, g.y, g.zk}; if (q > 0) F.slab(p0, p1, p2, p3, g.m, g.t); else F.slab(p1, p0, p3, p2, g.m, g.t); }
}
// ---- things with many sides, in world coordinates -------------------------------------------------------------------------
inline std::vector<vec2> ring(vec2 c, float r, int n = 8, float turn = -1) { std::vector<vec2> p; float R = r / std::cos(PI / n), t = turn < -.5f ? -PI / 2 - PI / n : turn; for (int k = 0; k < n; k++) p.push_back({c.x + R * std::cos(t + 2 * PI * k / n), c.y + R * std::sin(t + 2 * PI * k / n)}); return p; }      // side 0 faces south, then east about
inline void shaft(World& w, const std::vector<vec2>& p, float z0, float z1, Mat m, Tint t, const std::vector<vec2>* q = nullptr, float eave = 0) { auto& b = w.st; b.frame({0, 0, 0}); b.tint = t; size_t v0 = b.v.size(); const auto& u = q ? *q : p; for (size_t k = 0; k < p.size(); k++) { size_t j = (k + 1) % p.size(); b.quad({p[k].x, p[k].y, z0}, {p[j].x, p[j].y, z0}, {u[j].x, u[j].y, z1}, {u[k].x, u[k].y, z1}, m); } if (eave > 0) for (size_t i = v0; i < b.v.size(); i++) b.v[i].ex[0] = uint8_t(clampf((eave - b.v[i].p.z) * 127 / 8, 0, 127)); b.tint = {}; }
inline void lid(World& w, const std::vector<vec2>& p, float z, Mat m, Tint t) { auto& b = w.st; b.frame({0, 0, 0}); b.tint = t; std::vector<vec3> v; for (vec2 q : p) v.push_back({q.x, q.y, z}); b.poly(v, m); b.tint = {}; }
inline void hoop(World& w, const std::vector<vec2>& p, const std::vector<Prof>& pr, float z, Mat m, Tint t) { auto& b = w.st; b.frame({0, 0, 0}); b.tint = t; b.sweep(p, true, pr, z, m); b.tint = {}; }
inline void spire(World& w, const std::vector<vec2>& p, vec2 c, float z0, float z1, Mat m, Tint t) { auto& b = w.st; b.frame({0, 0, 0}); b.tint = t; for (size_t k = 0; k < p.size(); k++) { size_t j = (k + 1) % p.size(); b.tri({p[k].x, p[k].y, z0}, {p[j].x, p[j].y, z0}, {c.x, c.y, z1}, m); } b.tint = {}; }
inline Fr facet(World& w, vec2 c, float r, int k, int n = 8) { float a = -PI / 2 + 2 * PI * k / n; return Fr(w, {c.x + r * std::cos(a), c.y + r * std::sin(a)}, a + PI / 2); }
// wall between a0 and a1 with windows of one type standing over each other at the given sills
inline void stack(Fr& F, float a0, float a1, float z0, float z1, const std::string& n, float a, const std::vector<std::pair<float, float>>& at, Mat m, Tint t, float y = 0, float eave = 0) {
    GI g = info()[n]; float zb = z0; F.eave = eave; for (size_t i = 0; i <= at.size(); i++) { bool last = i == at.size(); float ze = last ? z1 : i + 1 < at.size() ? (at[i].first + 2 * g.hh + at[i + 1].first) / 2 : z1; if (last && !at.empty()) break; std::vector<Op> o; if (!last) o.push_back({a, at[i].first - .06f, at[i].first + 2 * g.hh + .06f, g.hw + .06f}); F.wall(a0, a1, zb, ze, o, 0, m, t, y); if (!last) F.win(n, a, y, at[i].first, at[i].second); zb = ze; } F.eave = 0;
}
inline float faceW(float r, int n = 8) { return 2 * r * std::tan(PI / n); }
inline Tint mul(Tint t, float k) { return {uint8_t(clampf(t.r * k, 0, 255)), uint8_t(clampf(t.g * k, 0, 255)), uint8_t(clampf(t.b * k, 0, 255))}; }
}
