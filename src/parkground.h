// Ground of a park cooked into its own file: read it, cut its outline out of the streets, and hand its surfaces to the world.
// Format: tools/cook_morningside.py. (Riverside Park, the first of its kind, still has its own copy of this in area_riverside.cpp.)
#pragma once
#include "world.h"
#include <algorithm>
#include <map>
bool packRead(const std::string& path, std::vector<uint8_t>& raw);
namespace park {
struct Surf { std::vector<vec3> v; std::vector<uint32_t> i; };
using Tri2 = std::array<vec2, 3>;
inline bool inTri(const Tri2& t, vec2 p, float e = 0) { float a = cross(t[1] - t[0], p - t[0]), b = cross(t[2] - t[1], p - t[1]), c = cross(t[0] - t[2], p - t[2]); return a >= -e && b >= -e && c >= -e; }
inline float area2(const std::vector<vec3>& p) { float a = 0; for (size_t i = 1; i + 1 < p.size(); i++) a += std::fabs(cross(vec2{p[i].x - p[0].x, p[i].y - p[0].y}, vec2{p[i + 1].x - p[0].x, p[i + 1].y - p[0].y})); return a; }
// What is left of a polygon after a triangle has been taken out of it. On which side a corner lies is reckoned once for each edge and then kept: with -ffast-math the same sum came out above
// nought for one side of the polygon and below it for the next, and then whole pieces of pavement were lost or threads split off without end.
inline void subtract(const std::vector<vec3>& t, const Tri2& c, std::vector<std::vector<vec3>>& out) {
    auto side = [&](int e, vec3 p) { vec2 a = c[size_t(e)], d = c[size_t((e + 1) % 3)] - a; return cross(d, vec2{p.x, p.y} - a); };
    for (int e = 0; e < 3; e++) { bool all = true; for (auto& p : t) all = all && side(e, p) <= 1e-4f; if (all) { out.push_back(t); return; } }
    static thread_local std::vector<float> h; std::vector<vec3> r = t; const auto put = [](std::vector<vec3>& to, vec3 p) { if (to.empty() || to.back().x != p.x || to.back().y != p.y || to.back().z != p.z) to.push_back(p); };
    for (int e = 0; e < 3 && r.size() > 2; e++) {
        h.resize(r.size()); for (size_t i = 0; i < r.size(); i++) h[i] = side(e, r[i]); std::vector<vec3> in, ex;
        for (size_t i = 0; i < r.size(); i++) { const vec3 p = r[i], q = r[(i + 1) % r.size()]; const float s = h[i], u = h[(i + 1) % r.size()]; put(s >= 0 ? in : ex, p); if ((s >= 0) != (u >= 0)) { const vec3 m = p + (q - p) * (s / (s - u)); put(in, m); put(ex, m); } }
        if (ex.size() > 2) out.push_back(ex); r.swap(in);
    }
}
struct Ground {
    std::map<std::string, Surf> S; std::vector<Tri2> foot; std::vector<std::vector<int>> cell; float X = 0, Y = 0; int W = 0, H = 0; static constexpr float C = 10; float lo[2] = {1e9f, 1e9f}, hi[2] = {-1e9f, -1e9f};
    template <class F> void cells(float x0, float y0, float x1, float y1, F f) const { for (int j = std::max(0, int((y0 - Y) / C)); j <= std::min(H - 1, int((y1 - Y) / C)); j++) for (int i = std::max(0, int((x0 - X) / C)); i <= std::min(W - 1, int((x1 - X) / C)); i++) f(size_t(j) * W + i); }
    bool in(float x, float y) const { int i = int((x - X) / C), j = int((y - Y) / C); if (cell.empty() || x < X || y < Y || i >= W || j >= H) return false; for (int k : cell[size_t(j) * W + i]) if (inTri(foot[size_t(k)], {x, y}, 1e-4f)) return true; return false; }
    bool read(World& w, const char* stem) {      // leaves the reader's height grid in w.terrain.parkM
        Reader r; std::string p = assetPath(std::string("assets/world/") + stem); if (!readFile(p + ".bin", r.d) && !packRead(p + ".pak", r.d)) { fprintf(stderr, "missing assets/world/%s.bin\n", stem); return false; }
        S.clear(); foot.clear(); int n = r.get<int>();
        for (int k = 0; k < n; k++) { std::string nm = r.str(); Surf s; int nv = r.get<int>(); r.many(s.v, nv); int ni = r.get<int>(); r.many(s.i, ni); S[nm] = std::move(s); }
        std::vector<vec3> kerb; n = r.get<int>(); for (int k = 0; k < n; k++) { float q[8]; for (float& f : q) f = r.get<float>(); for (vec3 v : {vec3{q[0], q[1], q[2]}, vec3{q[4], q[5], q[6]}, vec3{q[4], q[5], q[7]}, vec3{q[0], q[1], q[3]}}) kerb.push_back(v); }
        n = r.get<int>(); foot.resize(size_t(n)); for (auto& t : foot) { for (auto& q : t) { q.x = r.get<float>(); q.y = r.get<float>(); lo[0] = std::min(lo[0], q.x); lo[1] = std::min(lo[1], q.y); hi[0] = std::max(hi[0], q.x); hi[1] = std::max(hi[1], q.y); } if (cross(t[1] - t[0], t[2] - t[0]) < 0) std::swap(t[1], t[2]); }
        X = lo[0] - 1; Y = lo[1] - 1; W = int((hi[0] - X) / C) + 2; H = int((hi[1] - Y) / C) + 2; cell.assign(size_t(W) * H, {});
        for (size_t k = 0; k < foot.size(); k++) { auto& t = foot[k]; cells(std::min({t[0].x, t[1].x, t[2].x}), std::min({t[0].y, t[1].y, t[2].y}), std::max({t[0].x, t[1].x, t[2].x}), std::max({t[0].y, t[1].y, t[2].y}), [&](size_t c) { cell[c].push_back(int(k)); }); }
        for (auto& kv : w.ground) {              // cut the outline out of everything that was there
            std::vector<SurfTri> o; o.reserve(kv.second.size());
            for (auto& t : kv.second) {
                float x0 = std::min({t.a.x, t.b.x, t.c.x}), x1 = std::max({t.a.x, t.b.x, t.c.x}), y0 = std::min({t.a.y, t.b.y, t.c.y}), y1 = std::max({t.a.y, t.b.y, t.c.y}); if (x1 < lo[0] || x0 > hi[0] || y1 < lo[1] || y0 > hi[1]) { o.push_back(t); continue; }
                std::vector<int> id; cells(x0, y0, x1, y1, [&](size_t c) { id.insert(id.end(), cell[c].begin(), cell[c].end()); }); std::sort(id.begin(), id.end()); id.erase(std::unique(id.begin(), id.end()), id.end());
                std::vector<std::vector<vec3>> cur{{t.a, t.b, t.c}}; bool cut = false;
                for (int k : id) { std::vector<std::vector<vec3>> nx; for (auto& q : cur) { size_t c0 = nx.size(); subtract(q, foot[size_t(k)], nx); if (nx.size() != c0 + 1 || nx.back().size() != q.size() || area2(nx.back()) < area2(q) - 1e-5f) cut = true; } cur.swap(nx); if (cut) cur.erase(std::remove_if(cur.begin(), cur.end(), [](const std::vector<vec3>& q) { return area2(q) <= 4e-3f; }), cur.end()); /* these are thrown away below in any case: gone at once, there can never be more pieces than the area holds */ if (cur.empty()) break; }
                if (!cut) { o.push_back(t); continue; }
                for (auto& q : cur) if (area2(q) > 4e-3f) for (size_t i = 1; i + 1 < q.size(); i++) { SurfTri s = t; s.a = q[0]; s.b = q[i]; s.c = q[i + 1]; if (length(cross(s.b - s.a, s.c - s.a)) > 1e-4f) o.push_back(s); }
            }
            kv.second.swap(o);
        }
        std::vector<vec3> ck; for (size_t k = 0; k + 3 < w.curbFaces.size(); k += 4) { vec3 m = (w.curbFaces[k] + w.curbFaces[k + 1]) * .5f; bool here = false; for (vec2 d : {vec2{.05f, 0}, vec2{-.05f, 0}, vec2{0, .05f}, vec2{0, -.05f}}) here = here || in(m.x + d.x, m.y + d.y); if (!here) for (size_t i = 0; i < 4; i++) ck.push_back(w.curbFaces[k + i]); }
        ck.insert(ck.end(), kerb.begin(), kerb.end()); w.curbFaces.swap(ck);
        for (auto& kv : S) { auto& s = kv.second; auto& o = w.ground[kv.first]; for (size_t k = 0; k + 2 < s.i.size(); k += 3) o.push_back({s.v[s.i[k]], s.v[s.i[k + 1]], s.v[s.i[k + 2]]}); }
        std::vector<Tree> tk; for (auto& t : w.trees) if (!in(t.p.x, t.p.y)) tk.push_back(t); n = r.get<int>(); std::vector<std::string> sp; for (int k = 0; k < n; k++) sp.push_back(r.str()); n = r.get<int>();
        for (int k = 0; k < n; k++) { float x = r.get<float>(), y = r.get<float>(), d = r.get<float>(); int c = int(r.get<float>()); r.get<float>(); tk.push_back({{x, y, 0}, std::max(d, .05f), sp[size_t(c)]}); } w.trees.swap(tk);
        Terrain::Grid g; g.x0 = r.get<float>(); g.y0 = r.get<float>(); g.st = r.get<float>(); g.w = r.get<int>(); g.h = r.get<int>(); g.z.resize(size_t(g.w) * g.h); for (auto& z : g.z) z = r.get<uint16_t>() * .01f;
        for (int j = 0; j < g.h; j++) for (int i = 0; i < g.w; i++) { float x = g.x0 + i * g.st, y = g.y0 + j * g.st; if (!in(x, y) && !in(x + .8f, y) && !in(x - .8f, y) && !in(x, y + .8f) && !in(x, y - .8f)) g.z[size_t(j) * g.w + i] = w.terrain.at(x, y); }
        w.terrain.parkM = std::move(g); return true;
    }
};
}
