// The Cathedral of St John the Divine is spread over several files: b_cathedral.cpp the west front, b_cathedral_nave.cpp the rest of the church, b_close.cpp the houses and grounds.
#pragma once
#include "gothic.h"
namespace cath {
void west(World& w); void dress(World& w) /* flags and banners, area_cathfront.cpp */; void east(World& w);
void transeptFront(World& w, const gth::Pts& barrel); gth::Pts roundOff(const gth::Pts& p); float transeptFloor(World& w);      // b_cathedral_transept.cpp
float closeZ(float x, float y);      // bare ground of the close, b_close.cpp
std::vector<SurfTri>& rimWalls();    // low walls round the close, from tools/cook_close.py
// a part built at real size round its own origin, in three levels; unlike wk::proto it keeps what the stone's shader is told in uv and ex
inline void part(World& w, const std::string& name, float d0, float d1, float rad, const std::function<void(MeshBuilder&, int)>& f, bool shadow = true, bool collide = false) {
    if (w.proto(name) >= 0) return; Proto q; q.name = name; q.nlod = 3; q.dist[0] = d0; q.dist[1] = d1; q.dist[2] = 1e9f; q.radius = rad; q.shadow = shadow; q.collide = collide; size_t n[3]; for (int l = 0; l < 3; l++) { MeshBuilder b; f(b, l); n[l] = b.i.size() / 3; q.lod[l].v = std::move(b.v); q.lod[l].i = std::move(b.i); } if (getenv("CATHTRIS")) fprintf(stderr, "%-16s %7zu %7zu %7zu triangles\n", name.c_str(), n[0], n[1], n[2]); w.addProto(std::move(q));
}
using namespace gth;
struct Lev { float z, x0, x1, y; int cut; float soot; };      // a level of a pier: its two sides and its front, and the stone up to the next level
inline void stack(MeshBuilder& b, float yb, const std::vector<Lev>& R) {      // three sides of a buttress, from level to level; sloping where the next level is smaller
    for (size_t k = 0; k + 1 < R.size(); k++) { auto &p = R[k], &q = R[k + 1]; bool slope = q.z - p.z < .75f; S s(b, slope ? BLOCKS : p.cut, slope ? .45f : p.soot, slope ? 0 : q.z); b.quad({p.x0, yb, p.z}, {p.x0, p.y, p.z}, {q.x0, q.y, q.z}, {q.x0, yb, q.z}, CS); b.quad({p.x0, p.y, p.z}, {p.x1, p.y, p.z}, {q.x1, q.y, q.z}, {q.x0, q.y, q.z}, CS); b.quad({p.x1, p.y, p.z}, {p.x1, yb, p.z}, {q.x1, yb, q.z}, {q.x1, q.y, q.z}, CS); }
}
inline const std::vector<Prof> BAND{{0, -.10f}, {.06f, -.06f}, {.10f, 0}, {.10f, .05f}, {.05f, .08f}, {.05f, .30f}, {.10f, .36f}, {.17f, .40f}, {.17f, .48f}, {0, .66f}}, STRING{{0, 0}, {.06f, .03f}, {.12f, .12f}, {.20f, .16f}, {.20f, .24f}, {0, .42f}}, CAP{{0, -.06f}, {.08f, 0}, {.10f, .06f}, {.05f, .10f}, {.05f, .36f}, {.14f, .44f}, {.26f, .48f}, {.26f, .60f}, {.02f, .74f}};
// tracery of two pointed lights under a many-lobed circle; opening hw wide, sill at z = 0, front of the tracery at y = 0. Circle: middle cz, radius r; the lights end in a point at sub, their arches start rise below it
struct Lights { float hw, zs, top, w; int lobes; float cz, r, sub, rise; int glass; bool cusps; };
inline void twoLights(MeshBuilder& b, const Lights& t, int l) {
    const int n = l == 0 ? 20 : l == 1 ? 12 : 8; const float w = t.w, hs = t.hw / 2, u = PI / 2; Hole o = pointed(0, t.hw, 0, t.zs, t.top); leaded(b, o.outline(n), .31f, 0, 0, t.hw, 3); if (l < 2) leaded(b, circle(0, t.cz, t.r - w * .5f, n), .295f, 0, t.cz, t.r, 4);
    S s(b, CARVED, .26f); for (int e = -1; e <= 1; e += 2) { Hole q = pointed(e * hs, hs - w * .10f, 0, t.sub - t.rise, t.sub); leaded(b, q.outline(n), .30f, e * hs, 0, hs - w * .5f, t.glass); bar(b, q.outline(n), false, w * .8f, 0, .32f, l); if (t.cusps && l == 0) for (int f = -1; f <= 1; f += 2) bar(b, arc({q.x + f * (q.hw - w * .4f), q.zs + .1f}, {q.x + f * q.hw * .30f, q.zs + q.rise() * .55f}, f * q.hw * .22f, 6), false, w * .4f, .08f, .18f, 1); }
    b.box({-w * .42f, .02f, 0}, {w * .42f, .32f, t.sub - t.rise * .9f}, CS, NOB | 16 | 32); bar(b, circle(0, t.cz, t.r - w * .4f, n * 2), true, w * .8f, .0f, .32f, l); if (l < 2) slab(b, circle(0, t.cz, t.r - w * .5f, n * 2), {foil(0, t.cz, t.r - w * .85f, t.lobes, l ? 3 : 7, u, t.lobes > 9 ? .78f : .73f)}, .09f, .17f); bar(b, o.outline(n), false, w, -.03f, .36f, l);
    if (l == 0) for (float x : {-t.hw + w * .4f, 0.f, t.hw - w * .4f}) { knob(b, {x, .02f, t.sub - t.rise}, w * .62f, 0); knob(b, {x, .02f, .16f}, w * .60f, 0); }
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
