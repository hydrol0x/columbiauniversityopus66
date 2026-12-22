// Rings of bark mulch round the trees that stand in grass or ivy, as in the footage at 42, 76 and 420 s; bare earth round the old planes by Low (348 to 362 s).
#include "campus.h"
float mulchR(const Tree& t) { Rng g(uint64_t(std::fabs(t.p.x * 91 + t.p.y * 37)) + 5); return g.range(.85f, 1.25f) * (t.dbh > .7f ? 1.4f : 1); }      // radius of the ring of bark round a trunk
static std::vector<vec3> rims;      // bare earth: centre and radius
static void build(World& w) {
    MeshBuilder& m = w.st; int cnt = 0;
    for (auto& t : w.trees) {
        if (std::fabs(t.p.x) > 190 || t.p.y < -330 || t.p.y > 330) continue; vec2 c{t.p.x, t.p.y}; bool in = false; for (const char* sf : {"lawn", "ivy"}) if (auto it = w.ground.find(sf); it != w.ground.end() && !in && (sf[0] == 'l' || t.dbh > .5f || !litterBed(c.x, c.y))) for (auto& s : it->second) { vec2 A{s.a.x, s.a.y}, B{s.b.x, s.b.y}, C{s.c.x, s.c.y}; float x0 = std::min(A.x, std::min(B.x, C.x)), x1 = std::max(A.x, std::max(B.x, C.x)); if (c.x < x0 || c.x > x1) continue; float q = cross(B - A, C - A), u = cross(B - c, C - c) / q, v = cross(C - c, A - c) / q; if (u >= 0 && v >= 0 && u + v <= 1) { in = true; break; } } if (!in) continue;
        Rng g(uint64_t(std::fabs(c.x * 91 + c.y * 37)) + 5); bool soil = litterBed(c.x, c.y) && c.y < 42 && t.dbh > .5f; const Mat mt = soil ? M_SOIL : M_MULCH; const float up = soil ? .45f : 1; float R0 = soil ? g.range(1.75f, 2.25f) : g.range(.85f, 1.25f) * (t.dbh > .7f ? 1.4f : 1), z0 = w.groundZ(c.x, c.y); const int S = soil ? 40 : 26; m.frame({0, 0, 0}); m.tint = {uint8_t(212 + g.i(18)), uint8_t(202 + g.i(16)), uint8_t(198 + g.i(16))}; uint32_t b = m.vert({c.x, c.y, z0 + .09f * up}, {0, 0, 1}, c.x, c.y, mt); float ph = g.f() * 6;
        for (int r = 0; r < 2; r++) for (int k = 0; k < S; k++) { float a = 6.28318f * k / S, R = R0 * (r ? 1 + .07f * std::sin(a * 3 + ph) + .05f * std::sin(a * 5 + ph * 2) + .03f * std::sin(a * 9 + ph * 5) + (soil ? g.range(-.035f, .035f) : 0) : .62f); vec2 q = c + vec2{std::cos(a), std::sin(a)} * R; m.vert({q.x, q.y, w.groundZ(q.x, q.y) + (r ? .004f : .055f * up)}, normalize(vec3{std::cos(a) * (r ? .22f : .06f), std::sin(a) * (r ? .22f : .06f), 1}), q.x, q.y, mt); }
        for (uint32_t k = 0; k < uint32_t(S); k++) { uint32_t n = (k + 1) % S; m.i.insert(m.i.end(), {b, b + 1 + k, b + 1 + n, b + 1 + k, b + 1 + S + k, b + 1 + S + n, b + 1 + k, b + 1 + S + n, b + 1 + n}); } if (soil) rims.push_back({c.x, c.y, R0});
        cnt++;
    }
    m.tint = {}; fprintf(stderr, "planting: %d mulch rings\n", cnt);
}
// n dead plane leaves on a square metre: five-lobed, curled up at the rim, buff, salmon and red-brown. s0 to s1: length from the stalk to the tip of the middle lobe
void deadLeaves(Mesh& M, Rng& g, int n, float s0, float s1, float tilt, float lift, bool coarse) {
    const float A[10] = {-108, -80, -52, -27, 0, 27, 52, 80, 108, 180}, R[10] = {.60f, .54f, .86f, .70f, 1, .70f, .86f, .54f, .60f, .34f}; const int pal[6][3] = {{152, 118, 104}, {130, 100, 84}, {104, 78, 68}, {164, 126, 112}, {126, 88, 72}, {112, 68, 52}}, S = coarse ? 2 : 1, N = 10 / S;
    for (int k = 0; k < n; k++) {
        vec3 o{g.range(-.5f, .5f), g.range(-.5f, .5f), g.f() * lift}; float a = g.f() * 6.283f, s = g.range(s0, s1), cu = g.range(-.3f, 1.3f), cv = g.range(.2f, 1.7f), tu = g.range(-tilt, tilt), tv = g.range(-tilt, tilt), tone = g.range(.80f, 1.12f), w = 1 - .28f * cv, ca = std::cos(a), sa = std::sin(a); const int* c = pal[g.i(6)]; uint32_t b = uint32_t(M.v.size());
        for (int i = 0; i <= N; i++) {
            int j = i ? (i - 1) * S : 0; float q = i ? A[j] * PI / 180 : 0, r = i ? R[j] * (coarse ? .92f : 1) * g.range(.70f, 1.14f) : 0, u = r * std::cos(q), v = r * std::sin(q), t = tone * (i ? 1.06f : .80f) * (i % 2 || coarse ? 1 : .9f); vec2 d{cu * u + tu, cv * v + tv}; Vtx x{};
            x.p = {o.x + s * (u * ca - v * w * sa), o.y + s * (u * sa + v * w * ca), std::max(.003f, o.z + s * (.5f * cu * u * u + .5f * cv * v * v + tu * u + tv * v))}; x.n = packN(normalize(vec3{-d.x * ca + d.y * sa, -d.x * sa - d.y * ca, 1})); for (int e = 0; e < 3; e++) x.c[e] = uint8_t(std::min(255.f, c[e] * t)); x.mat = M_LEAF; x.ex[0] = 128; x.ex[2] = i ? 245 : 190; x.ex[3] = 255; M.v.push_back(x);
        }
        for (uint32_t i = 1; i <= uint32_t(N); i++) for (uint32_t j : {0u, i, i % N + 1}) M.i.push_back(b + j);
    }
}
// the beds of the old planes lie deep in their own leaves, thinner towards the bare earth round the trunk
static void blown(World& w) {
    Proto P; P.name = "leaf_drift"; P.tree = true; P.shadow = false; P.nlod = 2; P.dist[0] = 7; P.dist[1] = 20; P.radius = .75f; { Rng g(31); deadLeaves(P.lod[0], g, 16, .045f, .092f, .55f, .022f, false); } { Rng g(31); deadLeaves(P.lod[1], g, 11, .06f, .10f, .45f, .022f, true); } w.addProto(std::move(P));
    Rng g(411); double carry = 0; auto it = w.ground.find("ivy"); if (it != w.ground.end()) for (auto& t : it->second) {
        vec3 c = (t.a + t.b + t.c) * (1 / 3.f); if (c.y < -60 || c.y > 42 || !litterBed(c.x, c.y)) continue; carry += length(cross(t.b - t.a, t.c - t.a)) * .5f * 10.f; int n = int(carry); carry -= n;
        for (int k = 0; k < n; k++) { float u = g.f(), v = g.f(); if (u + v > 1) { u = 1 - u; v = 1 - v; } vec3 p = t.a + (t.b - t.a) * u + (t.c - t.a) * v; bool bare = false; for (auto& q : rims) bare |= length(vec2{p.x - q.x, p.y - q.y}) < q.z * 1.02f + .28f * g.f(); if (!bare) w.put("leaf_drift", {p.x, p.y, w.groundZ(p.x, p.y) + .004f}, g.f() * 6.28318f, 0, 0, {}, g.range(.9f, 1.1f)); }
    }
    rims.clear(); fprintf(stderr, "planting: %d drifts of leaves\n", int(w.inst[size_t(w.proto("leaf_drift"))].size()));
}
static Own reg({}, build, 1), reg2({}, blown, 2);
