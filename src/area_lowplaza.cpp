// The sunken lawns either side of Low Plaza: the panelled granite wall that holds up the upper campus, with its blind balustrades, the granite stairs with
// verdigris rails and globe lamps, the piers with urns by College Walk, and the great clipped yews beside the steps. Wall line from the city's survey
// (retaining structures) and the leaf-off aerial; heights measured in seconds 192, 200, 204, 210 and 280 of the walk: lawn 44.0 at the wall, coping 47.8.
#include "campus.h"
Tint stoneTint(vec3 albedo); void paleStone(MeshBuilder& b, size_t v0, float top);      // stonework.cpp
namespace {
const Tint WT = stoneTint({.250f, .208f, .190f}), CT = stoneTint({.240f, .203f, .187f});
const float CH = .98f, CZ = 47.58f, TOP = 47.80f;                         // stone courses: joints at 47.58, 46.60, 45.62, 44.64
void tag(MeshBuilder& b, size_t v0) { float ph = CZ / CH - std::floor(CZ / CH); for (size_t i = v0; i < b.v.size(); i++) { b.v[i].ex[3] = uint8_t(CH * 100); b.v[i].ex[1] = uint8_t(ph * 255); } }
struct Gap { float x, w; };                                               // a balustrade panel: centre along the wall, width
// wall from a to b, its face to the right of that direction, .75 m thick behind it
void run(World& w, vec2 a, vec2 b, float zf, float e0, float e1, std::vector<Gap> gaps) {
    auto& m = w.st; float L = length(b - a); m.frame({a.x, a.y, 0}, std::atan2(b.y - a.y, b.x - a.x)); const float T = .75f; m.tint = WT; size_t v0 = m.v.size(); const Mat G = M_GRANITE_PALE;
    m.box({-e0, 0, zf}, {L + e1, T, 46.05f}, G, 16 | 32); m.box({0, -.055f, zf}, {L, .02f, 44.30f}, G, 16 | 8); m.box({-e0, -.045f, 46.20f}, {L + e1, T, 46.60f}, G, 16);
    std::sort(gaps.begin(), gaps.end(), [](Gap p, Gap q) { return p.x < q.x; }); float x = -e0; for (size_t k = 0; k <= gaps.size(); k++) { float x1 = k < gaps.size() ? gaps[k].x - gaps[k].w / 2 : L + e1; m.box({x, .03f, 46.60f}, {x1, T - .03f, 47.58f}, G, 16 | 32); if (k < gaps.size()) x = gaps[k].x + gaps[k].w / 2; }
    tag(m, v0); paleStone(m, v0, 47.58f); m.tint = CT;
    for (float s : {0.f, 1.f}) { float h = .05f; m.box({-e0, -.09f - .04f * s, 46.07f + h * s}, {L + e1, .1f, 46.12f + h * s + .035f * s}, G, 8); }                                        // the shadow-casting moulding
    m.box({-e0, -.05f, 47.56f}, {L + e1, T + .05f, 47.62f}, G); m.box({-e0, -.11f, 47.62f}, {L + e1, T + .11f, TOP}, G);
    int id = w.proto("baluster"); vec2 d = normalize(b - a), n{-d.y, d.x}; for (auto& g : gaps) { int c = std::max(2, int(g.w / .335f + .5f)); for (int k = 0; k < c && id >= 0; k++) { vec2 p = a + d * (g.x - g.w / 2 + g.w * (k + .5f) / c) + n * (T / 2); w.put(id, {p.x, p.y, 46.60f}, std::atan2(d.y, d.x), 0, 0, {206, 192, 184}, 1.196f); } }
    m.tint = {}; m.frame({0, 0, 0}); vec2 q0 = a - d * e0, q1 = b + d * e1; for (float o : {-.05f, T}) { vec2 c0 = q0 + n * o, c1 = q1 + n * o; vec3 A{c0.x, c0.y, 42}, B{c1.x, c1.y, 42}, U{0, 0, TOP - 42}; for (vec3 t : {A, B, B + U, A, B + U, A + U}) w.colTri.push_back(t); }
    for (vec2 c : {q0, q1}) { vec3 A{c.x - n.x * .05f, c.y - n.y * .05f, 42}, B{c.x + n.x * T, c.y + n.y * T, 42}, U{0, 0, TOP - 42}; for (vec3 t : {A, B, B + U, A, B + U, A + U}) w.colTri.push_back(t); }
}
// street-lamp of the plaza stairs: cube pedestal, slender verdigris post, white globe
void globeLamp(World& w, vec2 c) {
    auto& m = w.st; float z = w.groundZ(c.x, c.y); m.frame({c.x, c.y, z}); m.tint = {150, 205, 176}; const Mat V = M_VERDIGRIS; m.box({-.24f, -.24f, -.1f}, {.24f, .24f, .10f}, V, 16); m.box({-.20f, -.20f, .10f}, {.20f, .20f, .74f}, V, 16 | 32); m.box({-.24f, -.24f, .74f}, {.24f, .24f, .82f}, V);
    m.lathe({{.15f, .82f}, {.15f, .88f}, {.09f, .96f}, {.07f, 1.10f}, {.06f, 1.14f}, {.05f, 1.2f}, {.042f, 3.02f}, {.07f, 3.05f}, {.07f, 3.09f}, {.045f, 3.13f}, {.10f, 3.20f}, {.12f, 3.24f}, {.10f, 3.27f}}, 12, {0, 0, 0}, V); m.tint = {}; m.sphere({0, 0, 3.47f}, {.225f, .225f, .225f}, 16, M_GLOBE); m.frame({0, 0, 0});
    light(w, {c.x, c.y, z + 3.47f}, WARM, 2600, 13); vec3 A{c.x - .24f, c.y - .24f, z}, B{c.x + .24f, c.y - .24f, z}, C{c.x + .24f, c.y + .24f, z}, D{c.x - .24f, c.y + .24f, z}, U{0, 0, 2}; for (auto& e : {std::pair<vec3, vec3>{A, B}, {B, C}, {C, D}, {D, A}}) for (vec3 q : {e.first, e.second, e.second + U, e.first, e.second + U, e.first + U}) w.colTri.push_back(q);
}
// verdigris rail down a stair that climbs along x: flat bars with a lattice between them
void lattice(World& w, float x0, float z0, float x1, float z1, float y) {
    auto& m = w.st; m.frame({0, 0, 0}); m.tint = {150, 205, 176}; const Mat V = M_VERDIGRIS; float L = std::fabs(x1 - x0); auto P = [&](float t, float h) { return vec3{mixf(x0, x1, t), y, mixf(z0, z1, t) + h}; };
    m.tube({P(0, .98f), P(1, .98f)}, .032f, 7, V); m.tube({P(0, .14f), P(1, .14f)}, .02f, 5, V); m.tube({P(0, .84f), P(1, .84f)}, .014f, 4, V); int np = std::max(2, int(L / 1.9f + .5f)); for (int k = 0; k <= np; k++) { vec3 a = P(float(k) / np, -.02f), b = P(float(k) / np, .98f); m.tube({a, b}, .026f, 6, V); }
    int n = int(L / .085f); for (int k = 0; k < n; k++) { float t = float(k) / n, u = t + .33f / L, v = t - .33f / L; if (u <= 1) m.tube({P(t, .14f), P(u, .84f)}, .0065f, 3, V); if (v >= 0) m.tube({P(t, .14f), P(v, .84f)}, .0065f, 3, V); }
    m.tint = {}; vec3 A = P(0, 0), B = P(1, 0), U{0, 0, 1}; for (vec3 q : {A, B, B + U, A, B + U, A + U}) w.colTri.push_back(q);
}
void pier(World& w, vec2 c) {
    auto& b = w.st; b.frame({c.x, c.y, 0}); const float h = .84f; const Mat G = M_GRANITE_PALE; auto bx = [&](float r, float z0, float z1, int sk = 0) { size_t v0 = b.v.size(); b.box({-r, -r, z0}, {r, r, z1}, G, sk); tag(b, v0); paleStone(b, v0, 48.6f); }; b.tint = WT;
    bx(h + .08f, 40.6f, 43.0f, 16); bx(h, 43.0f, 48.35f, 16); bx(h + .06f, 46.05f, 46.20f); bx(h + .06f, 48.35f, 48.48f); bx(h + .16f, 48.48f, 48.70f); bx(h + .06f, 48.70f, 48.78f); bx(h * .62f, 48.78f, 48.98f); w.put("urn_garland", {c.x, c.y, 48.98f}, 0, 0, 0, {118, 108, 102}, .86f); b.tint = {}; b.frame({0, 0, 0});
    const float r = h + .08f; vec3 A{c.x - r, c.y - r, 40}, B{c.x + r, c.y - r, 40}, C{c.x + r, c.y + r, 40}, D{c.x - r, c.y + r, 40}, U{0, 0, 9}; for (auto& e : {std::pair<vec3, vec3>{A, B}, {B, C}, {C, D}, {D, A}}) for (vec3 q : {e.first, e.second, e.second + U, e.first, e.second + U, e.first + U}) w.colTri.push_back(q);
}
// pier at the head of a stair: a high base with a heavy roll, two courses, cornice and block (second 1252; plan and heights from the 2017 lidar)
void stairPier(World& w, vec2 c, float zt) {
    auto& b = w.st; b.frame({c.x, c.y, 0}); b.tint = WT; const Mat G = M_GRANITE_PALE; const float h = .93f; auto sq = [](float r) { return std::vector<vec2>{{-r, -r}, {r, -r}, {r, r}, {-r, r}}; }; auto bx = [&](float r, float z0, float z1) { size_t v0 = b.v.size(); b.box({-r, -r, z0}, {r, r, z1}, G, 16); for (size_t i = v0; i < b.v.size(); i++) { b.v[i].ex[3] = 48; b.v[i].ex[1] = uint8_t(((zt + .84f) / .48f - std::floor((zt + .84f) / .48f)) * 255); } paleStone(b, v0, zt + 1.28f); };
    bx(h + .20f, zt - 3.4f, zt + .20f); size_t v0 = b.v.size(); b.sweep(sq(h), true, {{.20f, 0}, {.215f, .03f}, {.20f, .08f}, {.15f, .115f}, {.115f, .13f}, {.07f, .16f}, {.03f, .21f}, {0, .23f}}, zt + .19f, G); b.sweep(sq(h), true, {{0, 0}, {.03f, .01f}, {.045f, .05f}, {.09f, .08f}, {.12f, .13f}, {.12f, .20f}, {.10f, .22f}, {-.2f, .235f}}, zt + 1.05f, G); paleStone(b, v0, zt + 1.28f); bx(h, zt + .40f, zt + 1.06f); bx(h - .05f, zt + 1.24f, zt + 1.48f); b.tint = {}; b.frame({0, 0, 0});
    const float r = h + .2f; vec3 A{c.x - r, c.y - r, 42}, B{c.x + r, c.y - r, 42}, C{c.x + r, c.y + r, 42}, D{c.x - r, c.y + r, 42}, U{0, 0, zt + 1.5f - 42}; for (auto& e : {std::pair<vec3, vec3>{A, B}, {B, C}, {C, D}, {D, A}}) for (vec3 q : {e.first, e.second, e.second + U, e.first, e.second + U, e.first + U}) w.colTri.push_back(q);
}
void yew(World& w, vec2 c, float r, float h) {                            // clipped to a tall egg
    if (w.proto("yew_egg") < 0) { Proto P; P.name = "yew_egg"; P.foliage = true; P.nlod = 3; P.dist[0] = 16; P.dist[1] = 60; P.dist[2] = 400; P.radius = 2.4f;
        for (int l = 0; l < 3; l++) { Rng g(91); const int n = l == 0 ? 5200 : l == 1 ? 1500 : 420; const float sz = l == 0 ? .17f : l == 1 ? .30f : .54f; for (int k = 0; k < n; k++) {
            float u = (k + .5f) / n, a = k * 2.39996f, el = -.35f + u * 1.92f, lump = 1 + .035f * std::sin(a * 3 + el * 4) + .03f * std::sin(a * 7 + el * 9); vec3 o{std::cos(a) * std::cos(el), std::sin(a) * std::cos(el), std::sin(el)}; vec3 b{o.x * 1.3f * lump, o.y * 1.3f * lump, 1.15f + o.z * (o.z > 0 ? 2.65f : 3.2f) * lump}; if (b.z < .02f) b.z = .02f;
            vec3 N = normalize(vec3{o.x, o.y, o.z * .5f + .1f}), d = normalize(N * .45f + vec3{g.gauss() * .3f, g.gauss() * .3f, .8f + g.gauss() * .3f}), t = normalize(cross(d, N + vec3{g.gauss(), g.gauss(), g.gauss()} * .35f)); b = b - d * (sz * .45f) - N * (sz * .12f); uint32_t base = uint32_t(P.lod[l].v.size()); uint8_t q8 = uint8_t(84 + g.i(58));
            const vec3 q[4] = {b - t * (sz / 2), b + t * (sz / 2), b + t * (sz / 2) + d * sz, b - t * (sz / 2) + d * sz}; const float uv[4][2] = {{0, 1}, {1, 1}, {1, 0}, {0, 0}}; for (int i = 0; i < 4; i++) { Vtx v{}; v.p = q[i]; v.n = packN(normalize(N + (q[i] - b) * .5f)); v.u = uv[i][0]; v.v = uv[i][1]; v.c[0] = uint8_t(q8 * .92f); v.c[1] = q8; v.c[2] = uint8_t(q8 * .82f); v.mat = 3; v.ex[0] = 128; v.ex[1] = 6; v.ex[2] = uint8_t(i < 2 ? 120 : 235); v.ex[3] = 255; P.lod[l].v.push_back(v); }
            for (uint32_t i : {0u, 1u, 2u, 0u, 2u, 3u}) P.lod[l].i.push_back(base + i); } }
        w.addProto(std::move(P)); }
    float z = w.groundZ(c.x, c.y); w.put("yew_egg", {c.x, c.y, z}, c.x, 0, 0, {}, h / 3.8f, .4f); auto& m = w.st; m.frame({c.x, c.y, z}, 0, h / 3.8f); m.tint = {38, 56, 29}; m.lathe({{1.02f, 0}, {1.14f, .7f}, {1.16f, 1.3f}, {1.02f, 2.2f}, {.72f, 3.0f}, {.30f, 3.5f}, {0, 3.6f}}, 16, {0, 0, 0}, M_IVY); m.tint = {}; m.frame({0, 0, 0});
    for (int k = 0; k < 8; k++) { float a = k * PI / 4, e = a + PI / 4; vec3 A{c.x + r * std::cos(a), c.y + r * std::sin(a), z}, B{c.x + r * std::cos(e), c.y + r * std::sin(e), z}, U{0, 0, 2.5f}; for (vec3 q : {A, B, B + U, A, B + U, A + U}) w.colTri.push_back(q); }
}
void build(World& w) {
    const float XW = -50.0f, XE = 49.0f, YN = -50.0f, YS = -68.75f;
    run(w, {XW, YN}, {-23.42f, YN}, 43.3f, .75f, 0, {{11.8f, 5.0f}}); run(w, {22.42f, YN}, {XE, YN}, 43.3f, 0, .75f, {{14.78f, 5.0f}});
    run(w, {XW, YS}, {XW, YN}, 43.1f, 0, 0, {{8.4f, 3.0f}}); run(w, {XE, YN}, {XE, YS}, 43.1f, 0, 0, {{10.35f, 3.0f}});
    bool dodge = owned(1084457), kent = owned(1082159);
    for (int s = 0; s < 2; s++) {
        const float x0 = s ? 41.15f : -41.40f, x1 = s ? 48.95f : -49.85f, zf = w.groundZ(s ? 40.4f : -40.7f, -71.f) + .13f, zt = w.groundZ(s ? 51.6f : -51.8f, -71.f), zr = zf + (zt - zf) * std::fabs(x1 - x0) / 9.4f; for (float y : {-73.80f, -68.65f}) globeLamp(w, {s ? 40.75f : -41.05f, y}); for (float y : {-73.90f, -68.60f}) stairPier(w, {s ? 50.02f : -51.0f, y}, zt);
        for (float y : {-73.65f, -68.85f}) lattice(w, x0, zf, x1, zr, y);
        if (s ? false : dodge) continue;                                   // b_dodge.cpp draws its own side of the stair, and the terrace south of it
        if (s) run(w, {XE, -73.2f}, {XE, -88.3f}, 41.2f, 0, 0, {}); else run(w, {XW, -88.3f}, {XW, -73.2f}, 41.2f, 0, 0, {}); pier(w, {s ? XE + .3f : XW - .3f, -88.05f}); pier(w, {s ? XE + .3f : XW - .3f, -83.4f});
    }
    (void)kent; yew(w, {-23.75f, -51.95f}, 1.15f, 3.9f); yew(w, {22.75f, -51.95f}, 1.15f, 3.7f);
}
}  // namespace
static Own reg({}, build, 1);
