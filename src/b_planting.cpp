// Rings of bark mulch round the trees that stand in grass or ivy, as in the footage at 42, 76 and 420 s; bare earth round the old planes by Low (348 to 362 s).
#include "campus.h"
static std::vector<vec3> rims;      // bare earth: centre and radius
static void build(World& w) {
    MeshBuilder& m = w.st; int cnt = 0;
    for (auto& t : w.trees) {
        if (std::fabs(t.p.x) > 190 || t.p.y < -330 || t.p.y > 330) continue; vec2 c{t.p.x, t.p.y}; bool in = false; for (const char* sf : {"lawn", "ivy"}) if (auto it = w.ground.find(sf); it != w.ground.end() && !in && (sf[0] == 'l' || t.dbh > .5f || !litterBed(c.x, c.y))) for (auto& s : it->second) { vec2 A{s.a.x, s.a.y}, B{s.b.x, s.b.y}, C{s.c.x, s.c.y}; float x0 = std::min(A.x, std::min(B.x, C.x)), x1 = std::max(A.x, std::max(B.x, C.x)); if (c.x < x0 || c.x > x1) continue; float q = cross(B - A, C - A), u = cross(B - c, C - c) / q, v = cross(C - c, A - c) / q; if (u >= 0 && v >= 0 && u + v <= 1) { in = true; break; } } if (!in) continue;
        Rng g(uint64_t(std::fabs(c.x * 91 + c.y * 37)) + 5); bool soil = litterBed(c.x, c.y) && t.dbh > .5f; const Mat mt = soil ? M_SOIL : M_MULCH; const float up = soil ? .45f : 1; float R0 = soil ? g.range(1.75f, 2.25f) : g.range(.85f, 1.25f), z0 = w.groundZ(c.x, c.y); const int S = soil ? 40 : 14; m.frame({0, 0, 0}); m.tint = {uint8_t(212 + g.i(18)), uint8_t(202 + g.i(16)), uint8_t(198 + g.i(16))}; uint32_t b = m.vert({c.x, c.y, z0 + .09f * up}, {0, 0, 1}, c.x, c.y, mt); float ph = g.f() * 6;
        for (int r = 0; r < 2; r++) for (int k = 0; k < S; k++) { float a = 6.28318f * k / S, R = R0 * (r ? 1 + .07f * std::sin(a * 3 + ph) + .05f * std::sin(a * 5 + ph * 2) + (soil ? g.range(-.035f, .035f) : 0) : .62f); vec2 q = c + vec2{std::cos(a), std::sin(a)} * R; m.vert({q.x, q.y, w.groundZ(q.x, q.y) + (r ? -.012f : .055f * up)}, normalize(vec3{std::cos(a) * (r ? .22f : .06f), std::sin(a) * (r ? .22f : .06f), 1}), q.x, q.y, mt); }
        for (uint32_t k = 0; k < uint32_t(S); k++) { uint32_t n = (k + 1) % S; m.i.insert(m.i.end(), {b, b + 1 + k, b + 1 + n, b + 1 + k, b + 1 + S + k, b + 1 + S + n, b + 1 + k, b + 1 + S + n, b + 1 + n}); } if (soil) rims.push_back({c.x, c.y, R0});
        cnt++;
    }
    m.tint = {}; fprintf(stderr, "planting: %d mulch rings\n", cnt);
}
static void blown(World& w) {      // leaves caught along the edge of the bare earth
    Rng g(411); for (auto& q : rims) for (int k = 0; k < 34; k++) { float a = g.f() * 6.28318f, R = q.z * g.range(.86f, 1.16f), x = q.x + std::cos(a) * R, y = q.y + std::sin(a) * R; w.put("litter_leaf", {x, y, w.groundZ(x, y) + .012f}, g.f() * 6.28318f, 0, 0, {}, g.range(.5f, .8f)); }
    rims.clear();
}
static Own reg({}, build, 1), reg2({}, blown, 2);
