#include "kit_p3_far.h"
#include <algorithm>
#include <array>
#include <map>
namespace p3 {
namespace {
struct Q { float u, v, dx, dz, y; int cy = 0; };      // a corner: so many half widths and half heights from the middle, then metres; cy: 127ths of the half width upwards
void face(Mesh& m, std::vector<Q> p, Mat mat, Tint t, vec3 n = {0, -1, 0}) {
    const uint32_t k = uint32_t(m.v.size()); for (auto& q : p) { Vtx v{}; v.p = {q.dx, q.y, q.dz}; v.u = q.u; v.v = q.v; v.n = packN(n); v.c[0] = t.r; v.c[1] = t.g; v.c[2] = t.b; v.mat = uint8_t(mat); v.ex[0] = uint8_t(128 + q.cy); v.ex[1] = mat == M_SASH || mat == M_PAINT ? 255 : 0; v.ex[2] = 255; m.v.push_back(v); }
    for (uint32_t i = 2; i < p.size(); i++) for (uint32_t c : {0u, i - 1, i}) m.i.push_back(k + c);
}
}
void farWin(World& w, const FarWin& f, const std::vector<std::string>& of) {
    const int first = w.proto(of[0]); if (first < 0) return; {
        Mesh m; const Mat SM = M_LIMESTONE;
        // the opening from its lower left corner round, counter-clockwise as seen from the front
        std::vector<Q> o{{-1, -1, 0, 0, 0}, {1, -1, 0, 0, 0}}; if (f.pointed) for (Q q : {Q{1, 1, 0, -.04f, 0, -127}, Q{.78f, 1, 0, -.02f, 0, -72}, Q{.42f, 1, 0, 0, 0, -27}, Q{0, 1, 0, 0, 0}, Q{-.42f, 1, 0, 0, 0, -27}, Q{-.78f, 1, 0, -.02f, 0, -72}, Q{-1, 1, 0, -.04f, 0, -127}}) o.push_back(q); else { o.push_back({1, 1, 0, 0, 0}); o.push_back({-1, 1, 0, 0, 0}); }
        auto at = [&](float y) { auto r = o; for (auto& q : r) q.y = y; return r; }; face(m, at(f.d), M_GLASS, {});
        if (f.jamb > 0) {      // stone round it, up to a straight outline
            const float j = f.jamb, t = f.top, b = f.bottom, y = f.y; auto O = [&](float u, float v) { return Q{u, v, u * j, v > 0 ? t : -b, y}; }; auto I = [&](const Q& q) { Q r = q; r.y = y; return r; };
            face(m, {O(-1, -1), O(1, -1), I(o[1]), I(o[0])}, SM, f.stone);
            if (!f.pointed) { face(m, {I(o[1]), O(1, -1), O(1, 1), I(o[2])}, SM, f.stone); face(m, {O(-1, -1), I(o[0]), I(o[3]), O(-1, 1)}, SM, f.stone); face(m, {I(o[3]), I(o[2]), O(1, 1), O(-1, 1)}, SM, f.stone); }
            else { face(m, {O(1, -1), O(1, 1), I(o[2]), I(o[1])}, SM, f.stone); face(m, {O(1, 1), I(o[3]), I(o[2])}, SM, f.stone); face(m, {O(1, 1), I(o[4]), I(o[3])}, SM, f.stone); face(m, {O(1, 1), I(o[5]), I(o[4])}, SM, f.stone); face(m, {O(1, 1), O(-1, 1), I(o[5])}, SM, f.stone); face(m, {O(-1, 1), I(o[6]), I(o[5])}, SM, f.stone); face(m, {O(-1, 1), I(o[7]), I(o[6])}, SM, f.stone); face(m, {O(-1, 1), I(o[8]), I(o[7])}, SM, f.stone); face(m, {O(-1, 1), O(-1, -1), I(o[0]), I(o[8])}, SM, f.stone); }
        }
        // the frame and its cross bar
        const float w1 = f.fw, y = f.d - .04f; const float top = f.pointed ? -.04f : 0; const int cy = f.pointed ? -127 : 0; for (float s : {-1.f, 1.f}) { std::vector<Q> q{{s, -1, 0, 0, y}, {s, 1, 0, top, y, cy}, {s, 1, -s * w1, top, y, cy}, {s, -1, -s * w1, 0, y}}; if (s < 0) std::reverse(q.begin(), q.end()); face(m, q, M_SASH, f.frame); }
        face(m, {{-1, -1, 0, 0, y}, {1, -1, 0, 0, y}, {1, -1, 0, w1, y}, {-1, -1, 0, w1, y}}, M_SASH, f.frame); if (!f.pointed) face(m, {{-1, 1, 0, -w1, y}, {1, 1, 0, -w1, y}, {1, 1, 0, 0, y}, {-1, 1, 0, 0, y}}, M_SASH, f.frame);
        if (f.rail) face(m, {{-1, 0, 0, -.03f, y}, {1, 0, 0, -.03f, y}, {1, 0, 0, .03f, y}, {-1, 0, 0, .03f, y}}, M_SASH, f.frame);
        if (f.board.r && !f.pointed) face(m, {{-1, 1, 0, -f.boardH, f.d - .03f}, {1, 1, 0, -f.boardH, f.d - .03f}, {1, 1, 0, 0, f.d - .03f}, {-1, 1, 0, 0, f.d - .03f}}, M_PAINT, f.board);
        if (f.board.r && f.pointed) { auto h = std::vector<Q>(o.begin() + 2, o.end()); h.front().dz -= .16f; h.back().dz -= .16f; for (auto& q : h) q.y = f.d - .03f; face(m, h, M_PAINT, f.board); }
        auto block = [&](float v, float z0, float z1, float side, float y0, Tint t) { face(m, {{-1, v, -side, z0, y0}, {1, v, side, z0, y0}, {1, v, side, z1, y0}, {-1, v, -side, z1, y0}}, SM, t); face(m, v > 0 ? std::vector<Q>{{-1, v, -side, z0, .02f}, {1, v, side, z0, .02f}, {1, v, side, z0, y0}, {-1, v, -side, z0, y0}} : std::vector<Q>{{-1, v, -side, z1, y0}, {1, v, side, z1, y0}, {1, v, side, z1, .02f}, {-1, v, -side, z1, .02f}}, SM, t, {0, 0, v > 0 ? -1.f : 1.f}); };
        if (f.lintel) block(1, .01f, .36f, .13f, -.15f, f.stone); if (f.sill.r) block(-1, -.13f, -.015f, .06f, -.185f, f.sill);
        auto& P = w.protos[size_t(first)]; P.lod[P.nlod - 1] = std::move(m);
    }
    for (size_t k = 1; k < of.size(); k++) { const int id = w.proto(of[k]); if (id < 0) { fprintf(stderr, "farWin: no %s\n", of[k].c_str()); continue; } auto& P = w.protos[size_t(id)]; P.farAs = P.shadeAs = first; Mesh& m = P.lod[P.nlod - 1]; if (m.i.size() > 3) { m.v = {m.v[m.i[0]], m.v[m.i[1]], m.v[m.i[2]]}; m.i = {0, 1, 2}; } }      // its own last version is never drawn
}
void last(World& w, const char* name, float d) { const int k = w.proto(name); if (k < 0) return; auto& P = w.protos[size_t(k)]; while (P.nlod > 1 && P.dist[P.nlod - 2] >= d) P.nlod--; P.dist[P.nlod - 1] = d; }
void together(World& w, const std::string& name, const std::vector<std::string>& of, float cell) {
    std::map<std::array<int, 2>, std::vector<std::pair<int, Inst>>> sq; for (auto& n : of) { const int k = w.proto(n); if (k < 0) continue; for (auto& i : w.inst[size_t(k)]) sq[{int(std::floor(i.p.x / cell)), int(std::floor(i.p.y / cell))}].push_back({k, i}); w.inst[size_t(k)].clear(); }
    int made = 0; for (auto& [key, L] : sq) {
        vec3 lo{1e9f, 1e9f, 1e9f}, hi = lo * -1.f; for (auto& q : L) { lo = vmin(lo, q.second.p); hi = vmax(hi, q.second.p); } const vec3 o = (lo + hi) * .5f; Proto P; P.name = name + std::to_string(made++); P.nlod = 1; P.dist[0] = 0; float mid = 1e9f, end = 0; P.shadow = false; P.radius = 0;
        for (auto& [k, i] : L) { auto& A = w.protos[size_t(k)]; P.nlod = std::max(P.nlod, A.nlod); P.shadow |= A.shadow; P.collide |= A.collide; P.radius = std::max(P.radius, length(i.p - o) + A.radius * i.scale); if (A.nlod > 1) P.dist[0] = std::max(P.dist[0], std::min(A.dist[0], 22.f)); if (A.nlod > 2) mid = std::min(mid, A.dist[1]); end = std::max(end, A.dist[A.nlod - 1]); }
        P.dist[1] = P.nlod > 2 ? std::max(mid, P.dist[0]) : end; P.dist[2] = end; if (P.nlod == 1) P.dist[0] = end;
        for (int l = 0; l < P.nlod; l++) for (auto& [k, i] : L) { auto& A = w.protos[size_t(k)]; const Mesh& M = A.lod[std::min(l, A.nlod - 1)]; const uint32_t at = uint32_t(P.lod[l].v.size()); const float c = std::cos(i.yaw), s = std::sin(i.yaw);
            for (Vtx v : M.v) { const vec3 p = v.p * i.scale, n = unpackN(v.n); v.p = vec3{p.x * c - p.y * s, p.x * s + p.y * c, p.z} + i.p - o; v.n = packN({n.x * c - n.y * s, n.x * s + n.y * c, n.z}); if (v.ex[1] > 25) for (int e = 0; e < 3; e++) v.c[e] = uint8_t(v.c[e] * i.c[e] / 255); P.lod[l].v.push_back(v); } for (uint32_t q : M.i) P.lod[l].i.push_back(at + q); }
        if (P.shadowLod >= P.nlod) P.shadowLod = P.nlod - 1; const float seed = L[0].second.seed; w.put(w.addProto(std::move(P)), o, 0, 0, 0, {}, 1, seed); }
}
void core(World& w, const std::vector<vec4>& parts) {
    auto& b = w.st; b.frame({0, 0, 0}); b.tint = {30, 30, 30}; for (vec4 r : parts) { const vec2 c[4] = {{r.x, r.y}, {r.z, r.y}, {r.z, r.w}, {r.x, r.w}}; for (int s = 0; s < 4; s++) { const vec2 a = c[s], e = c[(s + 1) % 4]; const int n = std::max(1, int(length(e - a) / 3.f)); for (int k = 0; k < n; k++) { const vec2 p = a + (e - a) * (float(k) / n), q = a + (e - a) * (float(k + 1) / n), m = (p + q) * .5f; const float z = w.groundZ(m.x, m.y) + 1.15f; b.quad({p.x, p.y, z}, {q.x, q.y, z}, {q.x, q.y, z + .4f}, {p.x, p.y, z + .4f}, M_DARK); } } } b.tint = {};
}
void carving(World& w, size_t i0, size_t v0, const std::string& name, float cell) {
    auto& M = w.st; const size_t nt = (M.i.size() - i0) / 3; if (!nt) return; std::map<std::array<long, 3>, uint32_t> at; std::vector<uint32_t> up, id(nt * 3); auto find = [&](uint32_t a) { while (up[a] != a) a = up[a] = up[up[a]]; return a; };
    for (size_t k = 0; k < nt * 3; k++) { const vec3 q = M.v[M.i[i0 + k]].p; auto r = at.insert({{lround(q.x * 2000), lround(q.y * 2000), lround(q.z * 2000)}, uint32_t(up.size())}); if (r.second) up.push_back(uint32_t(up.size())); id[k] = r.first->second; }
    for (size_t t = 0; t < nt; t++) { up[find(id[t * 3])] = find(id[t * 3 + 1]); up[find(id[t * 3 + 1])] = find(id[t * 3 + 2]); }
    struct Piece { vec3 lo{1e9f, 1e9f, 1e9f}, hi{-1e9f, -1e9f, -1e9f}; int n = 0; bool ok = true; float size() const { return std::max({hi.x - lo.x, hi.y - lo.y, hi.z - lo.z}); } }; std::map<uint32_t, Piece> C;
    for (size_t k = 0; k < nt * 3; k++) { Piece& c = C[find(id[k])]; const Vtx& v = M.v[M.i[i0 + k]]; c.lo = vmin(c.lo, v.p); c.hi = vmax(c.hi, v.p); c.n++; c.ok &= v.mat == M_LIMESTONE || v.mat == M_PAINT || v.mat == M_TERRACOTTA || v.mat == M_BRONZE || v.mat == M_COPPERDARK; }
    std::map<std::array<int, 3>, std::vector<size_t>> cells; std::vector<char> gone(nt); for (size_t t = 0; t < nt; t++) { const Piece& c = C[find(id[t * 3])]; if (!c.ok || c.n < 72 || c.size() > .56f) continue; gone[t] = 1; const vec3 m = (c.lo + c.hi) * .5f; cells[{int(std::floor(m.x / cell)), int(std::floor(m.y / cell)), 0}].push_back(t); }
    int made = 0; for (auto& [key, T] : cells) {
        vec3 lo{1e9f, 1e9f, 1e9f}, hi = lo * -1.f; for (size_t t : T) { lo = vmin(lo, C[find(id[t * 3])].lo); hi = vmax(hi, C[find(id[t * 3])].hi); } const vec3 o = (lo + hi) * .5f; Proto P; P.name = name + std::to_string(made++); P.nlod = 3; P.dist[0] = 45; P.dist[1] = 120; P.dist[2] = 420; P.radius = length(hi - lo) / 2 + .1f; P.shadow = true; P.shadowLod = 1; P.collide = false;
        for (int l = 0; l < 3; l++) { std::map<uint32_t, uint32_t> to; Mesh& m = P.lod[l]; for (size_t t : T) { if (C[find(id[t * 3])].size() < (l == 0 ? 0 : l == 1 ? .13f : .32f)) continue; for (int c = 0; c < 3; c++) { const uint32_t q = M.i[i0 + t * 3 + size_t(c)]; auto r = to.insert({q, uint32_t(m.v.size())}); if (r.second) { Vtx v = M.v[q]; v.p = v.p - o; v.u = v.v = 0; v.ex[0] = 128; v.ex[1] = 0; m.v.push_back(v); } m.i.push_back(r.first->second); } } }
        while (P.nlod > 1 && P.lod[P.nlod - 1].i.empty()) P.nlod--; if (P.shadowLod >= P.nlod) P.shadowLod = P.nlod - 1; const int k = w.addProto(std::move(P)); w.put(k, o); }
    // what is left, without the corners nobody uses any more
    std::vector<uint32_t> to(M.v.size() - v0, ~0u), ix; std::vector<Vtx> v; for (size_t t = 0; t < nt; t++) if (!gone[t]) for (int c = 0; c < 3; c++) { const uint32_t q = M.i[i0 + t * 3 + size_t(c)]; if (q < v0) { ix.push_back(q); continue; } uint32_t& r = to[q - v0]; if (r == ~0u) { r = uint32_t(v0 + v.size()); v.push_back(M.v[q]); } ix.push_back(r); }
    M.v.resize(v0); M.v.insert(M.v.end(), v.begin(), v.end()); M.i.resize(i0); M.i.insert(M.i.end(), ix.begin(), ix.end());
}
}  // namespace p3
