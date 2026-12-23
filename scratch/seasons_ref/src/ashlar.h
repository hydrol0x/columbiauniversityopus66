// Walls laid stone by stone: every block has its own arrises, tone and place in the texture sheet.
// Used where the camera comes close (Pulitzer and Furnald); elsewhere joints() draws ashlar in the shader for nothing.
#pragma once
#include "campus.h"
#include "masonry.h"
namespace ashlar {
struct Hole { float x, hw, z0, z1; };                                     // opening: centre along the wall, half width, sill, head
struct Cut { float cz, cx, dep, stop; const mas::Dressed* round = nullptr; };                                  // bevel along the beds, bevel at the ends, depth of the joint, smooth margin left where a bed joint stops short of a corner; round: the lower edges are cut back in a rounded slope instead (masonry.h)
enum End { CORNER, RUN };                                                 // CORNER: bed joints stop short of the arris; RUN: they go on to the end
struct Course { float z0, z1; std::vector<float> x; bool lo = true, hi = true; float y = 0; };     // x: upright joints; lo, hi: is there a bevel along the lower and the upper bed
struct Skin { Tint t{247, 234, 222}; Mat m = M_LIMESTONE; float vary = .08f, warm = .02f, top = 1e9f; int seed = 0; float jy = 0, slide = 1; };       // vary: spread of tone between blocks; top: height rain runs down from; jy: how far a block may stand in or out; slide: how far apart neighbours lie in the texture sheet
inline Tint mul(Tint t, float r, float g, float b) { return {uint8_t(clampf(t.r * r, 0, 255)), uint8_t(clampf(t.g * g, 0, 255)), uint8_t(clampf(t.b * b, 0, 255))}; }
// one block with its front at y; ends: 0 joint, 1 stops short of an arris, 2 runs out. gap: part of the upper (lower) bed that carries no bevel, over (under) an opening
inline void stone(MeshBuilder& b, float x0, float x1, float z0, float z1, float y, const Cut& c, int e0, int e1, bool lo, bool hi, vec2 gapLo, vec2 gapHi, Mat m) {
    const float t = c.cz, xl = x0 + (e0 ? 0 : c.cx), xr = x1 - (e1 ? 0 : c.cx); struct G { float a, b; bool sa, sb; };
    auto runs = [&](bool on, vec2 gap) { std::vector<G> g; if (!on) return g; float a = x0, d = x1; bool sa = e0 == 1 && c.stop > 0, sd = e1 == 1 && c.stop > 0; if (gap.y > gap.x) { if (gap.x > a + 2 * t + c.stop) g.push_back({a, gap.x - c.stop, sa, true}); if (gap.y < d - 2 * t - c.stop) g.push_back({gap.y + c.stop, d, true, sd}); } else g.push_back({a, d, sa, sd}); for (auto& q : g) { if (q.sa && q.a == x0) q.a += c.stop; if (q.sb && q.b == x1) q.b -= c.stop; } return g; };
    std::vector<G> L = runs(lo, gapLo), H = runs(hi, gapHi); std::vector<float> xs{xl, xr}; for (auto* v : {&L, &H}) for (auto& g : *v) { if (g.sa) { xs.push_back(g.a); xs.push_back(g.a + t); } if (g.sb) { xs.push_back(g.b - t); xs.push_back(g.b); } } std::sort(xs.begin(), xs.end());
    auto cut = [&](const std::vector<G>& v, float x) { float k = 0; for (auto& g : v) { if (x < g.a - 1e-5f || x > g.b + 1e-5f) continue; float q = 1; if (g.sa) q = std::min(q, (x - g.a) / t); if (g.sb) q = std::min(q, (g.b - x) / t); k = std::max(k, q); } return k * t; };
    auto deep = [&](int n0, int n1, float f = .72f, int ao = 135) { for (int k : {n0, n1}) if (k) { Vtx& v = b.v[b.v.size() - k]; v.ex[2] = uint8_t(ao); for (int q = 0; q < 3; q++) v.c[q] = uint8_t(v.c[q] * f); } };      // the bottom of a joint sees no sky and holds the soot
    for (size_t k = 0; k + 1 < xs.size(); k++) { float a = xs[k], d = xs[k + 1]; if (d - a < 1e-4f) continue; b.quad({a, y, z0 + cut(L, a)}, {d, y, z0 + cut(L, d)}, {d, y, z1 - cut(H, d)}, {a, y, z1 - cut(H, a)}, m); }
    const float yb = y + c.dep;
    for (auto& g : H) { float a = g.sa ? g.a + t : g.a, d = g.sb ? g.b - t : g.b, fa = g.sa ? a : xl, fd = g.sb ? d : xr; b.quad({fa, y, z1 - t}, {fd, y, z1 - t}, {d, yb, z1}, {a, yb, z1}, m); deep(2, 1, .90f, 235); if (g.sa) { b.tri({g.a, y, z1}, {a, y, z1 - t}, {a, yb, z1}, m); deep(1, 0, .90f, 235); } if (g.sb) { b.tri({d, yb, z1}, {d, y, z1 - t}, {g.b, y, z1}, m); deep(3, 0, .90f, 235); } }
    for (auto& g : L) { float a = g.sa ? g.a + t : g.a, d = g.sb ? g.b - t : g.b, fa = g.sa ? a : xl, fd = g.sb ? d : xr; b.quad({a, yb, z0}, {d, yb, z0}, {fd, y, z0 + t}, {fa, y, z0 + t}, m); deep(4, 3); if (g.sa) { b.tri({g.a, y, z0}, {a, yb, z0}, {a, y, z0 + t}, m); deep(2, 0); } if (g.sb) { b.tri({d, yb, z0}, {g.b, y, z0}, {d, y, z0 + t}, m); deep(3, 0); } }
    if (!e0) { b.quad({x0, yb, z0}, {xl, y, z0 + cut(L, xl)}, {xl, y, z1 - cut(H, xl)}, {x0, yb, z1}, m); deep(4, 1); } if (!e1) { b.quad({xr, y, z0 + cut(L, xr)}, {x1, yb, z0}, {x1, yb, z1}, {xr, y, z1 - cut(H, xr)}, m); deep(3, 2); }
}
// a face of courses with its openings and their reveals. The beds of a course that meet a sill or a lintel carry no bevel along the opening.
inline void wall(World& w, const Face& f, const std::vector<Course>& cs, const std::vector<Hole>& op, float rev, const Cut& c, const Skin& s, End e0 = CORNER, End e1 = CORNER) {
    MeshBuilder& b = w.st; b.frame({f.o.x, f.o.y, 0}, f.yaw); size_t v0 = b.v.size(); int n = 0;
    for (const Course& q : cs) {
        float m = (q.z0 + q.z1) / 2, x = 0; struct I { float a, b; int e0, e1; }; std::vector<I> iv; std::vector<Hole> act; for (auto& o : op) if (o.z0 < m && o.z1 > m) act.push_back(o); std::sort(act.begin(), act.end(), [](const Hole& p, const Hole& r) { return p.x < r.x; }); int l = e0 == RUN ? 2 : 1; for (auto& o : act) { iv.push_back({x, o.x - o.hw, l, 1}); x = o.x + o.hw; l = 1; } iv.push_back({x, f.len, l, e1 == RUN ? 2 : 1});
        for (const I& i : iv) { if (i.b - i.a < .02f) continue; std::vector<float> j{i.a}; for (float x : q.x) if (x > j.back() + .10f && x < i.b - .10f) j.push_back(x); j.push_back(i.b);
            for (size_t k = 0; k + 1 < j.size(); k++) {
                float xa = j[k], xb = j[k + 1]; vec2 gl{0, 0}, gh{0, 0}; for (auto& o : op) { if (std::fabs(o.z1 - q.z0) < .03f && o.x + o.hw > xa && o.x - o.hw < xb) gl = {o.x - o.hw, o.x + o.hw}; if (std::fabs(o.z0 - q.z1) < .03f && o.x + o.hw > xa && o.x - o.hw < xb) gh = {o.x - o.hw, o.x + o.hw}; }
                uint32_t h = hash2(s.seed * 977 + int(q.z0 * 50), int(xa * 40) + n++); float t = 1 - s.vary * (h % 1000) / 1000.f, u = s.warm * ((h / 1000 % 100) / 50.f - 1); b.tint = mul(s.t, t * (1 + u * .5f), t, t * (1 - u)); size_t v = b.v.size(); if (c.round) mas::dressed(b, {xa, xa}, {xb, xb}, q.z0, q.z1, q.y, *c.round, k ? 0 : i.e0, k + 2 < j.size() ? 0 : i.e1, s.m, c.stop, q.lo, q.hi, gl, gh); else stone(b, xa, xb, q.z0, q.z1, q.y + s.jy * ((h / 7 % 100) / 50.f - 1), c, k ? 0 : i.e0, k + 2 < j.size() ? 0 : i.e1, q.lo, q.hi, gl, gh, s.m);
                float du = (h % 613) * .137f * s.slide, dv = (h % 419) * .211f * s.slide; for (; v < b.v.size(); v++) { b.v[v].u += du; b.v[v].v += dv; } } }
    }
    b.tint = s.t; if (rev > 0) for (auto& o : op) { float a = o.x - o.hw, d = o.x + o.hw; b.quad({a, 0, o.z0}, {a, rev, o.z0}, {a, rev, o.z1}, {a, 0, o.z1}, s.m); b.quad({d, rev, o.z0}, {d, 0, o.z0}, {d, 0, o.z1}, {d, rev, o.z1}, s.m); b.quad({a, 0, o.z0}, {d, 0, o.z0}, {d, rev, o.z0}, {a, rev, o.z0}, s.m); b.quad({a, rev, o.z1}, {d, rev, o.z1}, {d, 0, o.z1}, {a, 0, o.z1}, s.m); }
    if (s.top < 1e8f) for (size_t v = v0; v < b.v.size(); v++) b.v[v].ex[0] = uint8_t(clampf((s.top - b.v[v].p.z) * (127 / 8.f), 0, 128)); b.tint = {}; b.frame({0, 0, 0});
}
inline std::vector<float> every(float a, float c, float step, float phase) { std::vector<float> v; for (float x = a + step * phase; x < c; x += step) v.push_back(x); return v; }
}  // namespace ashlar
