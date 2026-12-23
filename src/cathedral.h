// The Cathedral of St John the Divine is spread over several files: b_cathedral.cpp the west front, b_cathedral_nave.cpp the rest of the church, b_close.cpp the houses and grounds.
#pragma once
#include "gothic.h"
namespace cath {
void west(World& w);
float closeZ(float x, float y);      // bare ground of the close, b_close.cpp
// a part built at real size round its own origin, in three levels; unlike wk::proto it keeps what the stone's shader is told in uv and ex
inline void part(World& w, const std::string& name, float d0, float d1, float rad, const std::function<void(MeshBuilder&, int)>& f, bool shadow = true, bool collide = false) {
    if (w.proto(name) >= 0) return; Proto q; q.name = name; q.nlod = 3; q.dist[0] = d0; q.dist[1] = d1; q.dist[2] = 1e9f; q.radius = rad; q.shadow = shadow; q.collide = collide; size_t n[3]; for (int l = 0; l < 3; l++) { MeshBuilder b; f(b, l); n[l] = b.i.size() / 3; q.lod[l].v = std::move(b.v); q.lod[l].i = std::move(b.i); } { vec3 lo{1e9f,1e9f,1e9f}, hi{-1e9f,-1e9f,-1e9f}; for (auto& v : q.lod[0].v) { lo.x = std::min(lo.x, v.p.x); lo.y = std::min(lo.y, v.p.y); lo.z = std::min(lo.z, v.p.z); hi.x = std::max(hi.x, v.p.x); hi.y = std::max(hi.y, v.p.y); hi.z = std::max(hi.z, v.p.z); } fprintf(stderr, "cath_part %-16s %7zu %7zu %7zu  %.1f %.1f %.1f  %.1f %.1f %.1f\n", name.c_str(), n[0], n[1], n[2], lo.x, lo.y, lo.z, hi.x, hi.y, hi.z); } w.addProto(std::move(q));
}
using namespace gth;
struct Lev { float z, x0, x1, y; int cut; float soot; };      // a level of a pier: its two sides and its front, and the stone up to the next level
inline void stack(MeshBuilder& b, float yb, const std::vector<Lev>& R) {      // three sides of a buttress, from level to level; sloping where the next level is smaller
    for (size_t k = 0; k + 1 < R.size(); k++) { auto &p = R[k], &q = R[k + 1]; bool slope = q.z - p.z < .75f; S s(b, slope ? BLOCKS : p.cut, slope ? .45f : p.soot, slope ? 0 : q.z); b.quad({p.x0, yb, p.z}, {p.x0, p.y, p.z}, {q.x0, q.y, q.z}, {q.x0, yb, q.z}, CS); b.quad({p.x0, p.y, p.z}, {p.x1, p.y, p.z}, {q.x1, q.y, q.z}, {q.x0, q.y, q.z}, CS); b.quad({p.x1, p.y, p.z}, {p.x1, yb, p.z}, {q.x1, yb, q.z}, {q.x1, q.y, q.z}, CS); }
}
inline const std::vector<Prof> BAND{{0, -.10f}, {.06f, -.06f}, {.10f, 0}, {.10f, .05f}, {.05f, .08f}, {.05f, .30f}, {.10f, .36f}, {.17f, .40f}, {.17f, .48f}, {0, .66f}}, STRING{{0, 0}, {.06f, .03f}, {.12f, .12f}, {.20f, .16f}, {.20f, .24f}, {0, .42f}}, CAP{{0, -.06f}, {.08f, 0}, {.10f, .06f}, {.05f, .10f}, {.05f, .36f}, {.14f, .44f}, {.26f, .48f}, {.26f, .60f}, {.02f, .74f}};
// two lights under a many-lobed circle; opening hw wide, sill at z = 0, front of the tracery at y = 0
inline void twoLights(MeshBuilder& b, float hw, float zs, float top, int l, float w, int lobes, bool cusps, float round = .80f) {
    const int n = l == 0 ? 20 : l == 1 ? 12 : 8; Hole o = pointed(0, hw, 0, zs, top); const float r = hw * round, cz = top - r - w * .55f - hw * .12f, hs = hw / 2, sub = cz - r * .60f; b.tint = {58, 62, 74}; wk::face(b, rev(o.outline(n)), .30f, M_GLASS); b.tint = {};
    S s(b, CARVED, .16f); for (int e = -1; e <= 1; e += 2) { Hole q = pointed(e * hs, hs - w * .10f, 0, sub - hs * 1.55f, sub); bar(b, q.outline(n), false, w * .8f, 0, .32f, l); if (cusps && l == 0) for (int f = -1; f <= 1; f += 2) bar(b, arc({q.x + f * (q.hw - w * .4f), q.zs + .1f}, {q.x + f * q.hw * .30f, q.zs + q.rise() * .55f}, f * q.hw * .22f, 6), false, w * .4f, .08f, .18f, 1); }
    b.box({-w * .42f, .02f, 0}, {w * .42f, .32f, sub - hs * 1.4f}, CS, NOB | 16 | 32); bar(b, circle(0, cz, r, n * 2), true, w * .8f, .0f, .32f, l); if (l < 2) bar(b, rev(foil(0, cz, r - w * .28f, lobes, l ? 3 : 6, PI / 2, .70f)), true, w * .36f, .07f, .22f, 1); bar(b, o.outline(n), false, w, -.03f, .36f, l);
    if (l == 0) { b.tint = {52, 50, 48}; for (int e = -1; e <= 1; e += 2) for (int k = 1; k * .62f < sub - hs; k++) b.box({e * hs - hs + w * .4f, .24f, k * .62f - .012f}, {e * hs + hs - w * .4f, .27f, k * .62f + .012f}, M_IRON, NOB | 1 | 2); b.tint = {}; }
}
// one side of the church seen from outside: o = where the front plane is crossed by its middle line
struct Side { World& w; MeshBuilder& b; Carver C; vec2 o; float yaw; Side(World& W, vec2 O, float Y) : w(W), b(W.st), C{W}, o(O), yaw(Y) { in(); }
    void in() { b.frame({o.x, o.y, 0}, yaw); b.tint = {}; }
    void put(const char* n, float x, float y, float z, float s = 1, float turn = 0) { float c = std::cos(yaw), q = std::sin(yaw); w.put(n, {o.x + x * c - y * q, o.y + x * q + y * c, z}, yaw + turn, 0, 0, {}, s); }
    void Wl(float x0, float x1, float z0, float z1, float y, const std::vector<Pts>& H, float soot, int cut = ASHLAR, float zt = 0) { S s(b, cut, soot, zt ? zt : z1); face(b, rect(x0, x1, z0, z1), H, y, CS); }
    void band(const Pts& p, const std::vector<Prof>& pr, float z, float soot) { S s(b, CARVED, soot); mould(b, p, pr, z); }
    void leaves(float x0, float x1, float y, float z, float h, float soot) { C.along(b, "cath_foliage", 1, {{x0, z}, {x1, z}}, y, .42f, h, 1.f, soot); }
    void pier(float c, float oL, float oR, bool inner, bool saint, float dy = 0);
    void gallery(float x0, float x1, int n, float pitch, float GF, std::vector<Pts> below, float z0);
    void tower(int T, float x0, float x1); void cap(float x, float y, float z, float s, float h, float soot) { C.put(b, "cath_cap", 1, {{x, y, z}, {s, 0, 0}, {0, s, 0}, {0, 0, h}}, soot); }
};
}
