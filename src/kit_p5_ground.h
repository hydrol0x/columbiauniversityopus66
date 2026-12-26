// Ground of one kind that becomes another inside a rectangle: the strips between pavement and house wall are "yard" in the survey and get a grid of joints of their own, which never meets that of the pavement.
#pragma once
#include "campus.h"
namespace p5 {
// the part of t inside the rectangle r (x0, y0, x1, y1) goes to `in`, the rest to `out`
inline void clipTri(const SurfTri& t, const vec4& r, std::vector<SurfTri>& in, std::vector<SurfTri>& out) {
    std::vector<vec3> rem{t.a, t.b, t.c}; auto fan = [&](const std::vector<vec3>& p, std::vector<SurfTri>& o) { for (size_t k = 1; k + 1 < p.size(); k++) { SurfTri s = t; s.a = p[0]; s.b = p[k]; s.c = p[k + 1]; if (length(cross(s.b - s.a, s.c - s.a)) > 1e-4f) o.push_back(s); } };
    for (int e = 0; e < 4 && rem.size() > 2; e++) { const int ax = e & 1; const float v = e == 0 ? r.x : e == 1 ? r.y : e == 2 ? r.z : r.w, sg = e < 2 ? 1.f : -1.f; std::vector<vec3> a, b; const size_t n = rem.size(); for (size_t k = 0; k < n; k++) { const vec3 p = rem[k], q = rem[(k + 1) % n]; const float dp = ((ax ? p.y : p.x) - v) * sg, dq = ((ax ? q.y : q.x) - v) * sg; (dp >= 0 ? a : b).push_back(p); if ((dp >= 0) != (dq >= 0)) { const vec3 m = p + (q - p) * (dp / (dp - dq)); a.push_back(m); b.push_back(m); } } if (b.size() > 2) fan(b, out); rem = a; }
    if (rem.size() > 2) fan(rem, in);
}
inline void turn(World& w, const std::vector<std::string>& from, const std::string& to, const vec4& r) {
    std::vector<SurfTri> got; for (auto& s : from) { auto it = w.ground.find(s); if (it == w.ground.end()) continue; std::vector<SurfTri> keep; for (auto& t : it->second) { if (std::max({t.a.x, t.b.x, t.c.x}) <= r.x || std::min({t.a.x, t.b.x, t.c.x}) >= r.z || std::max({t.a.y, t.b.y, t.c.y}) <= r.y || std::min({t.a.y, t.b.y, t.c.y}) >= r.w) keep.push_back(t); else clipTri(t, r, got, keep); } it->second.swap(keep); }
    auto& g = w.ground[to]; g.insert(g.end(), got.begin(), got.end());
}
}  // namespace p5
