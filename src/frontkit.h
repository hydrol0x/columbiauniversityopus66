// A front as a sheet with holes: walls with any set of openings, windows, mouldings and small parts of one wall, given in metres along it (from its left end, seen from outside)
// and in heights above the sea. Used by the buildings east of Amsterdam Avenue (b_stlukes.cpp, b_notredame.cpp, area_amsterdam.cpp, area_morningside.cpp).
#pragma once
#include "weather.h"
#include "campus.h"
#include "ninekit.h"
#include "masonry.h"
#include <algorithm>
namespace fk {
struct Count { World& w; const char* n; size_t t, i; Count(World& W, const char* N) : w(W), n(N), t(W.st.i.size()), i(all(W)) {} static size_t all(World& w) { size_t s = 0; for (auto& q : w.inst) s += q.size(); return s; } ~Count() { if (getenv("MASONRY_STATS")) fprintf(stderr, "%s: %zu triangles, %zu parts\n", n, (w.st.i.size() - t) / 3, all(w) - i); } };      // what a building costs
struct Op { float x, hw, z0, z1; bool arch = false; };      // centre, half width, sill, top (of the arch if it has one)
inline float span(const std::vector<float>& v, float x) { for (float q : v) if (std::fabs(q - x) < .01f) return q; return x; }
struct Front {
    World& w; MeshBuilder& b; Face f; float top; Rng g; std::vector<Op> holes /* every opening cut so far: mouldings stop at them */;      // top: height of the cornice, below which the wall is streaked by rain
    Front(World& W, vec2 a, vec2 c, float zTop) : w(W), b(W.st), f{{a.x, a.y, 0}, std::atan2(c.y - a.y, c.x - a.x), length(c - a)}, top(zTop), g(hash2(int(a.x * 13), int(a.y * 17 + zTop))) {}
    Front(World& W, const WallFace& q) : w(W), b(W.st), f(q.f), top(q.z1), g(hash2(int(q.f.o.x * 13), int(q.f.o.y * 17 + q.z1))) { f.o.z = 0; }
    float len() const { return f.len; }
    void in() { b.frame({f.o.x, f.o.y, 0}, f.yaw); } void out() { b.frame({0, 0, 0}); b.tint = {}; }
    vec3 at(float x, float y, float z) const { return fp(f, x, y, z); }
    float ground(float x, float y = -.9f) const { vec3 p = fp(f, x, y, 0); return w.groundZ(p.x, p.y); }
    void rain(size_t v0) { for (; v0 < b.v.size(); v0++) b.v[v0].ex[0] = uint8_t(clampf((top - b.v[v0].p.z) * (127 / 8.f), 0, 127)); }
    // wall from x0 to x1 and z0 to z1 with holes, rev: depth of their reveals; joints: height of the courses of ashlar the shader draws (0: none)
    void wall(float x0, float x1, float z0, float z1, const std::vector<Op>& ops, Mat m, Tint t, float rev = .22f, float y = 0, float joint = 0) {
        if (rev > 0) holes.insert(holes.end(), ops.begin(), ops.end()); in(); b.tint = t; size_t v0 = b.v.size(); std::vector<float> Z{z0, z1}; std::vector<Op> o; for (auto& q : ops) if (q.x + q.hw > x0 && q.x - q.hw < x1 && q.z1 > z0 && q.z0 < z1) { o.push_back(q); Z.push_back(clampf(q.z0, z0, z1)); Z.push_back(clampf(q.z1, z0, z1)); }
        std::sort(Z.begin(), Z.end()); std::sort(o.begin(), o.end(), [](const Op& a, const Op& c) { return a.x < c.x; });
        struct Q { float a, c, z0, z1; }; std::vector<Q> open; auto emit = [&](const Q& q) { b.quad({q.a, y, q.z0}, {q.c, y, q.z0}, {q.c, y, q.z1}, {q.a, y, q.z1}, m); };
        for (size_t k = 0; k + 1 < Z.size(); k++) { float a = Z[k], c = Z[k + 1]; if (c - a < .004f) continue; float mid = (a + c) / 2, x = x0; std::vector<Q> now; for (auto& q : o) if (q.z0 < mid && q.z1 > mid) { if (q.x - q.hw > x + .002f) now.push_back({x, q.x - q.hw, a, c}); x = std::max(x, q.x + q.hw); } if (x < x1 - .002f) now.push_back({x, x1, a, c});
            for (auto& n : now) for (auto it = open.begin(); it != open.end(); ++it) if (std::fabs(it->a - n.a) < .003f && std::fabs(it->c - n.c) < .003f) { n.z0 = it->z0; open.erase(it); break; }      // a pier goes on past the window beside it
            for (auto& q : open) emit(q); open = now; }
        for (auto& q : open) emit(q);
        for (auto& q : o) { float l = std::max(x0, q.x - q.hw), r = std::min(x1, q.x + q.hw), a = std::max(z0, q.z0), sp = q.arch ? q.z1 - q.hw : std::min(z1, q.z1); if (rev > 0) { if (q.x - q.hw >= x0) b.quad({l, y, a}, {l, y + rev, a}, {l, y + rev, sp}, {l, y, sp}, m); if (q.x + q.hw <= x1) b.quad({r, y + rev, a}, {r, y, a}, {r, y, sp}, {r, y + rev, sp}, m); if (q.z0 >= z0) b.quad({l, y, a}, {r, y, a}, {r, y + rev, a}, {l, y + rev, a}, m); if (!q.arch && q.z1 <= z1) b.quad({l, y + rev, sp}, {r, y + rev, sp}, {r, y, sp}, {l, y, sp}, m); }
            if (q.arch) { const int S = 12; vec3 p{l, y, sp}; for (int s = 1; s <= S; s++) { float an = PI - PI * s / S; vec3 c{q.x + q.hw * std::cos(an), y, sp + q.hw * std::sin(an)}; b.quad(p, c, {c.x, y, q.z1}, {p.x, y, q.z1}, m); if (rev > 0) b.quad({p.x, y + rev, p.z}, {c.x, y + rev, c.z}, c, p, m); p = c; } } }
        rain(v0); if (joint > 0) mas::joints(b, v0, joint, z0); out();
    }
    void put(const char* n, float x, float y, float z, float hw = 0, float hh = 0, Tint t = {}, float s = 1, float seed = -1) { w.put(n, at(x, y, z), f.yaw, hw, hh, t, s, seed); }
    void win(const char* n, const Op& o, float y, Tint sash) { w.put(n, at(o.x, y, (o.z0 + o.z1) / 2), f.yaw, o.hw, (o.z1 - o.z0) / 2, sash, 1, g.f()); }
    void trim(const char* n, const Op& o, Tint t, float y = 0) { w.put(n, at(o.x, y, (o.z0 + o.z1) / 2), f.yaw, o.hw, (o.z1 - o.z0) / 2, t); }
    void box(float x0, float x1, float y0, float y1, float z0, float z1, Mat m, Tint t, int skip = 8) { in(); b.tint = t; size_t v0 = b.v.size(); b.box({x0, y0, z0}, {x1, y1, z1}, m, skip); rain(v0); out(); }
    // A moulding along the wall. Where an opening reaches right through its height it stops at the jamb and turns into the wall
    void band(float z, float h, float proj, Mat m, Tint t, float x0 = 0, float x1 = -1, float y = 0) { if (x1 < 0) x1 = f.len; in(); b.tint = t; const std::vector<Prof> P{{0, z}, {proj * .5f, z + h * .12f}, {proj, z + h * .4f}, {proj, z + h * .84f}, {0, z + h}};
        std::vector<vec2> cut; if (std::fabs(y) < .02f) for (auto& q : holes) if (q.z0 < z + h * .2f && (q.arch ? q.z1 - q.hw * .3f : q.z1) > z + h * .8f && q.x + q.hw > x0 && q.x - q.hw < x1) cut.push_back({q.x - q.hw - .04f, q.x + q.hw + .04f}); std::sort(cut.begin(), cut.end(), [](vec2 a, vec2 c) { return a.x < c.x; }); cut.push_back({x1, x1});
        float x = x0; for (size_t k = 0; k < cut.size(); k++) { const bool l = k > 0, r = k + 1 < cut.size(); if (cut[k].x - x > .06f) { std::vector<vec2> p; if (l) p.push_back({x, y + .06f}); p.push_back({x, y}); p.push_back({cut[k].x, y}); if (r) p.push_back({cut[k].x, y + .06f}); b.sweep(p, false, P, 0, m); } x = std::max(x, cut[k].y); } out(); }
    // Decades of rain: a dull wash as wide as the window under each sill, often a darker run at one of its ends, and clouds of dirt hanging from the coping (drone1, 154 s). Quads of the stain pass, gone at 75 m
    void aged(const std::vector<Op>& o, float z1, float k, Tint t = {150, 140, 126}) {
        Rng r(hash2(int(f.o.x * 31 + z1), int(f.o.y * 29))); r.f(); auto run = [&](float x, float z, float hw, float l, int kind, float s, Tint c) { if (x - hw > .02f && x + hw < f.len - .02f && l > .15f) stain(w, at(x, 0, z), f.yaw, hw, l, kind, s, c, int(r.f() * 255)); };
        for (auto& a : o) { if (r.f() < .8f) run(a.x + r.range(-.1f, .1f), a.z0 - .10f, a.hw + r.range(.02f, .16f), r.range(.7f, 1.55f), STAIN_WASH, k * r.range(.5f, 1.f), t); for (int s = -1; s < 2; s += 2) if (r.f() < .45f) run(a.x + s * (a.hw + .02f), a.z0 - .10f, r.range(.10f, .22f), r.range(.6f, 1.6f), r.f() < .3f ? STAIN_DRIPS : STAIN_RUN, k * r.range(.6f, 1.2f), {104, 98, 88}); }
        for (float x = r.range(.4f, 1.4f); x < f.len - .4f; x += r.range(.7f, 2.4f)) run(x, z1 - .09f, r.range(.25f, .75f), r.range(.5f, 1.3f) * (r.f() < .25f ? 1.8f : 1), r.f() < .35f ? STAIN_DRIPS : STAIN_WASH, k * r.range(.5f, 1.1f), t); }
    void backing(float z0, float z1, float y = .7f, float x0 = .1f, float x1 = -1) { if (x1 < 0) x1 = f.len - .1f; in(); b.quad({x0, y, z0}, {x1, y, z0}, {x1, y, z1}, {x0, y, z1}, M_DARK); out(); }
};
inline std::vector<Op> row(const std::vector<float>& x, float hw, float z0, float z1, bool arch = false) { std::vector<Op> r; for (float a : x) r.push_back({a, hw, z0, z1, arch}); return r; }
inline std::vector<Op>& add(std::vector<Op>& a, const std::vector<Op>& c) { a.insert(a.end(), c.begin(), c.end()); return a; }
inline std::vector<std::vector<vec2>> outlines(const std::vector<Op>& o) { std::vector<std::vector<vec2>> r; for (auto& q : o) r.push_back({{q.x - q.hw, q.z0}, {q.x + q.hw, q.z0}, {q.x + q.hw, q.z1}, {q.x - q.hw, q.z1}}); return r; }
// the four fronts of a block: 0 south, 1 east, 2 north, 3 west
// the walls of a building whose roofs are laid `drop` below the survey's: walls that stand on such a roof reach down to it
inline std::vector<WallFace> facesDown(const Building& b, float drop) { auto W = wallFaces(b); for (auto& q : W) for (auto& s : b.surf) if (s.t == 'R' && std::fabs(s.p[0].z - q.z0) < .12f) { q.z0 -= drop + .05f; break; } return W; }
// air units, vents and pipes on the flat roofs of one building, kept off its edges and off whatever stands higher; `drop`: how far the roof lies below the survey's
inline void roofKit(World& w, const Building& b, float drop, float minArea = 40, float vents = 70) {
    auto in = [](const std::vector<vec3>& p, vec2 a) { bool r = false; for (size_t i = 0, j = p.size() - 1; i < p.size(); j = i++) if ((p[i].y > a.y) != (p[j].y > a.y) && a.x < (p[j].x - p[i].x) * (a.y - p[i].y) / (p[j].y - p[i].y) + p[i].x) r = !r; return r; };
    Rng g(uint64_t(b.bin) + 17); for (auto& s : b.surf) { if (s.t != 'R' || s.p.size() < 3) continue; vec2 lo{1e9f, 1e9f}, hi{-1e9f, -1e9f}; vec3 n{0, 0, 0}; const float z = s.p[0].z; bool flat = true; for (size_t i = 0; i < s.p.size(); i++) { auto& q = s.p[i]; n += cross(s.p[i], s.p[(i + 1) % s.p.size()]); lo = {std::min(lo.x, q.x), std::min(lo.y, q.y)}; hi = {std::max(hi.x, q.x), std::max(hi.y, q.y)}; if (std::fabs(q.z - z) > .1f) flat = false; } const float A = length(n) / 2; if (!flat || A < minArea) continue;
        auto free = [&](vec2 q, float r) { for (int e = 0; e < 4; e++) { vec2 a = q + vec2{e & 1 ? r : -r, e & 2 ? r : -r}; if (!in(s.p, a)) return false; for (auto& t : b.surf) if (t.t == 'R' && &t != &s && t.p[0].z > z + .2f && in(t.p, a)) return false; } return true; }; std::vector<vec3> used;
        auto place = [&](const char* nm, float r) { if (w.proto(nm) < 0) return; for (int t = 0; t < 12; t++) { vec2 q{g.range(lo.x, hi.x), g.range(lo.y, hi.y)}; bool ok = free(q, r); for (auto& u : used) if (length(vec2{u.x - q.x, u.y - q.y}) < r + u.z + .3f) ok = false; if (!ok) continue; used.push_back({q.x, q.y, r}); w.put(nm, {q.x, q.y, z - drop}, float(g.i(4)) * PI / 2); return; } };
        for (int k = 0; k < std::min(4, int(A / 130)); k++) place("ac_unit_roof", 1.5f); for (int k = 0; k < std::min(9, 1 + int(A / vents)); k++) place("roof_vent", .7f); }
}
inline Front side(World& w, float x0, float y0, float x1, float y1, int s, float top) { vec2 c[4] = {{x0, y0}, {x1, y0}, {x1, y1}, {x0, y1}}; return Front(w, c[s], c[(s + 1) % 4], top); }
// a part of fixed shape, drawn at two or three distances: the farthest version is kept for ever
inline void solid(World& w, const char* nm, int nlod, float d0, float d1, const std::function<void(MeshBuilder&, int)>& fn, bool shadow = true, float radius = 1.5f) {
    if (w.proto(nm) >= 0) return; Proto p; p.name = nm; p.nlod = nlod; p.dist[0] = d0; p.dist[1] = nlod > 2 ? d1 : 1e9f; p.dist[2] = 1e9f; p.shadow = shadow; p.collide = false; p.radius = radius; p.shadowLod = nlod - 1;
    for (int l = 0; l < nlod; l++) { MeshBuilder b; b.tint = {255, 255, 255}; fn(b, l); for (auto& v : b.v) { v.u = v.v = 0; v.ex[0] = 128; v.ex[1] = 255; v.ex[2] = 255; v.ex[3] = 0; } p.lod[l].v = b.v; p.lod[l].i = b.i; } w.addProto(std::move(p));
}
}
