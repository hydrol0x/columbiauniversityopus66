// Shared by the newer buildings of Barnard College (b_diana.cpp, b_milstein.cpp, b_milbank.cpp, b_southquad.cpp): panes, walls between two points, a few repeated parts.
#pragma once
#include "campus.h"
#include "uris.h"
namespace bc {
using uris::Wall; using uris::mul; using uris::roomSeed; using uris::h01;
inline Wall between(World& w, vec2 a, vec2 b, float* L = nullptr) { const vec2 d = b - a; if (L) *L = length(d); return Wall(w, a.x, a.y, std::atan2(d.y, d.x)); }      // outside on the right of a -> b
// flat panes of two triangles; what stands behind them follows from the code for shaders/facade.glsl
inline void glass(World& w) {
    if (w.proto("bc_room") >= 0) return; auto add = [&](const char* n, int code) { Proto q; q.name = n; q.dist[0] = 1e9f; q.radius = 3; q.shadow = false; MeshBuilder b; b.quad({-1, 0, -1}, {1, 0, -1}, {1, 0, 1}, {-1, 0, 1}, M_GLASS); for (auto& v : b.v) { v.u = v.p.x; v.v = v.p.z; v.p = {}; v.ex[0] = 128; v.ex[1] = 0; v.ex[3] = uint8_t(code); } q.lod[0].v = b.v; q.lod[0].i = b.i; w.addProto(std::move(q)); };
    add("bc_shade", 22); add("bc_dim", 16); add("bc_room", 19); add("bc_clear", 0);      // a colour (drawn shade), an unlit room, a room chosen by the seed; the last in clear glass
}
const Tint SHADE{104, 122, 112}, DKFRAME{40, 38, 38};
inline void put(Wall& f, const char* n, float x0, float x1, float z0, float z1, float y, Tint t = {}, float seed = -1) { if (x1 - x0 > .02f && z1 - z0 > .02f) f.win(n, (x0 + x1) / 2, y, z0, z1, x1 - x0, t, seed); }
// a light with its roller shade drawn down by `cover`; below it the room, lit with the chance `lit`
inline void light(Wall& f, float x0, float x1, float z0, float z1, float y, float cover, float lit, Rng& g, Tint shade = SHADE) { const float zs = z1 - cover * (z1 - z0); if (cover > .02f) put(f, "bc_shade", x0, x1, zs, z1, y, mul(shade, g.range(.95f, 1.05f))); if (cover < .97f) { const bool on = g.f() < lit; put(f, on ? "bc_room" : "bc_dim", x0, x1, z0, zs, y, {}, on ? roomSeed(g, 2) : g.f()); } }
inline float cover(Rng& g, float drawn, float part) { const float r = g.f(); return r < drawn ? 1.f : r < drawn + part ? g.range(.12f, .75f) : 0.f; }
inline void roof(World& w, const std::vector<vec2>& p, float z, Mat m, Tint t = {}) { std::vector<vec3> q; for (auto& a : p) q.push_back({a.x, a.y, z}); w.st.frame({0, 0, 0}); w.st.tint = t; w.st.poly(q, m); w.st.tint = {}; }
inline void soffit(World& w, const std::vector<vec2>& p, float z, Mat m, Tint t = {}) { std::vector<vec3> q; for (size_t k = p.size(); k--;) q.push_back({p[k].x, p[k].y, z}); w.st.frame({0, 0, 0}); w.st.tint = t; w.st.poly(q, m); w.st.tint = {}; }
// a closed ring of low quads inside the walls, never in view: it tells the occluder (occlude.cpp) that the building is solid although its fronts are instanced panes; it has to lie within the outline of the survey
inline void core(World& w, const std::vector<vec2>& p) {
    auto& m = w.st; m.frame({0, 0, 0}); m.tint = {60, 58, 56}; for (size_t k = 0; k < p.size(); k++) { const vec2 a = p[k], b = p[(k + 1) % p.size()], d = b - a, o = normalize(vec2{d.y, -d.x}); const int n = std::max(1, int(length(d) / 9)); for (int i = 0; i < n; i++) { const vec2 s = a + d * (float(i) / n), e = a + d * (float(i + 1) / n), c = (s + e) * .5f; const float g = std::max(w.groundZ(c.x + o.x * 1.6f, c.y + o.y * 1.6f), w.groundZ(c.x - o.x * 1.6f, c.y - o.y * 1.6f)) + 1.5f; m.quad({s.x, s.y, g}, {e.x, e.y, g}, {e.x, e.y, g + 1}, {s.x, s.y, g + 1}, M_SASH); } } m.tint = {};
}
inline void core(World& w, float x0, float y0, float x1, float y1) { core(w, {{x0, y0}, {x1, y0}, {x1, y1}, {x0, y1}}); }
void cafeTable(World& w, float x, float y, float z, float yaw);      // round metal table and four chairs (b_diana.cpp)
}
