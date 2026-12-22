// The sunken lawns either side of Low Plaza: the panelled granite wall that holds up the upper campus, with its blind balustrades, the granite stairs with
// verdigris rails and globe lamps, the piers with urns by College Walk, and the great clipped yews beside the steps. Wall line from the city's survey
// (retaining structures) and the leaf-off aerial; heights measured in seconds 192, 200, 204, 210 and 280 of the walk: lawn 44.0 at the wall, coping 47.8.
#include "campus.h"
Tint stoneTint(vec3 albedo); void paleStone(MeshBuilder& b, size_t v0, float top);      // stonework.cpp
namespace {
const Tint WT = stoneTint({.250f, .208f, .190f}), CT = stoneTint({.240f, .203f, .187f});
const float TOP = 47.80f;                                                 // stone courses (second 260): joints at 44.96 and under the string at 45.86, plinth of the parapet from 46.50
void tag(MeshBuilder& b, size_t v0, float ch = .90f, float zj = 44.96f) { float ph = zj / ch - std::floor(zj / ch); for (size_t i = v0; i < b.v.size(); i++) { b.v[i].ex[3] = uint8_t(ch * 100); b.v[i].ex[1] = uint8_t(ph * 255); } }
struct Gap { float x, w; };                                               // a balustrade panel or a window: centre along the wall, width
// squat baluster of the plaza walls: a dome, a waist, a pear (seconds 204 and 260)
int balusterProto(World& w) {
    if (int k = w.proto("plaza_baluster"); k >= 0) return k; Proto P; P.name = "plaza_baluster"; P.nlod = 2; P.dist[0] = 22; P.dist[1] = 220; P.radius = .5f; for (int l = 0; l < 2; l++) { MeshBuilder m; m.tint = CT; m.box({-.135f, -.135f, 0}, {.135f, .135f, .05f}, M_GRANITE_PALE, 16); m.box({-.125f, -.125f, .755f}, {.125f, .125f, .82f}, M_GRANITE_PALE, 32);
        m.lathe({{.10f, .05f}, {.125f, .08f}, {.135f, .13f}, {.125f, .19f}, {.095f, .24f}, {.065f, .27f}, {.060f, .30f}, {.085f, .32f}, {.085f, .345f}, {.070f, .36f}, {.110f, .40f}, {.145f, .46f}, {.150f, .51f}, {.135f, .57f}, {.10f, .63f}, {.07f, .68f}, {.060f, .715f}, {.085f, .73f}, {.085f, .757f}}, l ? 8 : 16, {0, 0, 0}, M_GRANITE_PALE); for (auto& v : m.v) v.ex[0] = 40; P.lod[l].v = m.v; P.lod[l].i = m.i; }
    return w.addProto(std::move(P));
}
// wall from a to b, its face to the right of that direction, .75 m thick behind it; win: openings of the cellar windows
void run(World& w, vec2 a, vec2 b, float zf, float e0, float e1, std::vector<Gap> gaps, std::vector<Gap> win = {}) {
    auto& m = w.st; float L = length(b - a); m.frame({a.x, a.y, 0}, std::atan2(b.y - a.y, b.x - a.x)); const float T = .75f, X0 = -e0, X1 = L + e1, W0 = 44.20f, W1 = 45.84f; m.tint = WT; size_t v0 = m.v.size(); const Mat G = M_GRANITE_PALE; const std::vector<vec2> line{{X0, 0}, {X1, 0}};
    auto by = [](Gap p, Gap q) { return p.x < q.x; }; std::sort(gaps.begin(), gaps.end(), by); std::sort(win.begin(), win.end(), by);
    { float x = X0; for (size_t k = 0; k <= win.size(); k++) { float x1 = k < win.size() ? win[k].x - win[k].w / 2 : X1; m.box({x, 0, zf}, {x1, T, 45.95f}, G, 16 | 32); if (k < win.size()) { x = win[k].x + win[k].w / 2; m.box({x1, 0, zf}, {x, T, W0}, G, 16); m.box({x1, 0, W1}, {x, T, 45.95f}, G, 32); } } }
    m.box({X0, .02f, 45.95f}, {X1, T, 46.50f}, G, 16 | 32); tag(m, v0); paleStone(m, v0, 45.98f); v0 = m.v.size();
    m.sweep(line, false, {{.045f, zf}, {.045f, 44.08f}, {.03f, 44.10f}, {0, 44.105f}}, 0, G);
    m.tint = stoneTint({.105f, .086f, .078f}); m.sweep(line, false, {{0, 45.80f}, {.016f, 45.805f}, {.020f, 45.83f}, {.045f, 45.86f}, {.075f, 45.905f}, {.085f, 45.92f}, {.125f, 45.925f}}, 0, G); m.sweep(line, false, {{.115f, 46.0f}, {.060f, 46.02f}, {.045f, 46.035f}, {.0455f, 46.05f}}, 0, G);      // a century of soot under and on the string
    m.tint = CT; m.sweep(line, false, {{.125f, 45.925f}, {.125f, 45.985f}, {.115f, 46.0f}}, 0, G); m.tint = WT;
    m.sweep(line, false, {{.045f, 46.035f}, {.045f, 46.46f}, {.035f, 46.475f}, {0, 46.49f}, {0, 46.72f}, {-.015f, 46.75f}, {-.03f, 46.76f}, {-T, 46.76f}}, 0, G); paleStone(m, v0, 46.75f); v0 = m.v.size();
    { float x = X0; for (size_t k = 0; k <= gaps.size(); k++) { float x1 = k < gaps.size() ? gaps[k].x - gaps[k].w / 2 : X1; m.box({x, .03f, 46.60f}, {x1, T - .03f, 47.60f}, G, 16 | 32); if (k < gaps.size()) x = gaps[k].x + gaps[k].w / 2; } } tag(m, v0, .84f, 46.76f); paleStone(m, v0, 47.58f); v0 = m.v.size();
    m.tint = CT; m.box({X0, .0f, 47.58f}, {X1, T, 47.66f}, G, 32); m.sweep(line, false, {{0, 47.575f}, {.02f, 47.58f}, {.03f, 47.60f}, {.075f, 47.625f}, {.09f, 47.635f}, {.09f, 47.725f}, {.08f, 47.745f}, {-.05f, TOP}, {-T + .05f, TOP}, {-T - .08f, 47.745f}, {-T - .09f, 47.725f}, {-T - .09f, 47.635f}, {-T, 47.60f}}, 0, G);
    m.tint = stoneTint({.085f, .072f, .066f}); auto joint = [&](float x, float y, float z0, float z1) { m.quad({x - .004f, y, z0}, {x + .004f, y, z0}, {x + .004f, y, z1}, {x - .004f, y, z1}, G); };
    for (float x = X0 + 1.7f; x < X1 - .5f; x += 2.45f) { joint(x, -.0465f, 46.035f, 46.46f); joint(x + 1.1f, -.0015f, 46.49f, 46.73f); joint(x + .6f, -.0915f, 47.64f, 47.725f); m.quad({x + .596f, -.0815f, 47.7455f}, {x + .604f, -.0815f, 47.7455f}, {x + .604f, .05f, TOP + .0015f}, {x + .596f, .05f, TOP + .0015f}, G); m.quad({x + .596f, .05f, TOP + .0015f}, {x + .604f, .05f, TOP + .0015f}, {x + .604f, T - .05f, TOP + .0015f}, {x + .596f, T - .05f, TOP + .0015f}, G); }
    // cellar windows (second 260): an iron grille in the face of the wall, a dim lit room behind steel sashes
    for (auto& g : win) { const float x0 = g.x - g.w / 2, x1 = g.x + g.w / 2; m.tint = {40, 40, 44}; m.box({x0, .36f, W0}, {x1, .40f, W1}, M_SASH); m.tint = {}; const float s0 = x0 + .34f, s1 = x1 - .10f; m.quad({s0, .355f, W0 + .10f}, {s1, .355f, W0 + .10f}, {s1, .355f, W1 - .22f}, {s0, .355f, W1 - .22f}, M_GLASS); for (vec3 q : {vec3{.30f, .62f, .12f}, vec3{.52f, .60f, .20f}, vec3{.74f, .66f, .13f}}) { float xa = mixf(s0, s1, q.x), zb = mixf(W0, W1, q.y); m.quad({xa, .3535f, zb}, {xa + q.z, .3535f, zb}, {xa + q.z, .3535f, zb + .26f}, {xa, .3535f, zb + .26f}, M_LITROOM); }
        m.tint = {74, 70, 66}; for (int k = 0; k <= 12; k++) { float x = mixf(s0, s1, k / 12.f), h = k % 4 ? .010f : .030f; m.box({x - h, .325f, W0 + .10f}, {x + h, .356f, W1 - .22f}, M_SASH, 16 | 32); } for (int k = 0; k <= 5; k++) { float z = mixf(W0 + .10f, W1 - .22f, k / 5.f), h = k % 5 ? .010f : .028f; m.box({s0, .33f, z - h}, {s1, .356f, z + h}, M_SASH); }
        m.tint = {36, 36, 38}; const int n = int(g.w / .125f); for (int k = 1; k < n; k++) { float x = mixf(x0, x1, float(k) / n); m.cyl({x, .07f, W0 - .01f}, {x, .07f, W1 + .01f}, .008f, .008f, 5, M_IRON, false); } for (float z : {W0 + .12f, (W0 + W1) / 2, W1 - .12f}) m.box({x0, .058f, z - .018f}, {x1, .068f, z + .018f}, M_IRON); }
    const int id = balusterProto(w); vec2 d = normalize(b - a), n{-d.y, d.x}; for (auto& g : gaps) { int c = std::max(2, int(g.w / .415f + .5f)); for (int k = 0; k < c && id >= 0; k++) { vec2 p = a + d * (g.x - g.w / 2 + g.w * (k + .5f) / c) + n * (T / 2); w.put(id, {p.x, p.y, 46.76f}, std::atan2(d.y, d.x), 0, 0, {}); } }
    m.tint = {}; m.frame({0, 0, 0}); vec2 q0 = a - d * e0, q1 = b + d * e1; for (float o : {-.09f, T}) { vec2 c0 = q0 + n * o, c1 = q1 + n * o; vec3 A{c0.x, c0.y, 42}, B{c1.x, c1.y, 42}, U{0, 0, TOP - 42}; for (vec3 t : {A, B, B + U, A, B + U, A + U}) w.colTri.push_back(t); }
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
void yew(World& w, vec2 c, float r, float h) {                            // a broad dark holly beside each urn, seen from above and below at 272 and 282
    float z = w.groundZ(c.x, c.y); plant(w, "holly", c.x, c.y, r * 1.02f, h, {196, 206, 204}); const float o = c.x < 0 ? -1.f : 1.f; for (int k = 0; k < 9; k++) { const float x = c.x + o * (r * .75f + .30f * k), y = c.y - r * (.9f - .05f * k) + .55f * (k % 3); plant(w, k % 4 == 3 ? "juniper" : "lilyturf", x, y, .40f + .04f * (k % 3), .26f + .05f * (k & 1), {176, 190, 176}); }
    for (int k = 0; k < 8; k++) { float a = k * PI / 4, e = a + PI / 4; vec3 A{c.x + r * std::cos(a), c.y + r * std::sin(a), z}, B{c.x + r * std::cos(e), c.y + r * std::sin(e), z}, U{0, 0, 2.5f}; for (vec3 q : {A, B, B + U, A, B + U, A + U}) w.colTri.push_back(q); }
}
void build(World& w) {
    const float XW = -50.0f, XE = 49.0f, YN = -50.0f, YS = -68.75f;
    run(w, {XW, YN}, {-23.42f, YN}, 43.3f, .75f, 0, {{11.8f, 5.0f}}); run(w, {22.42f, YN}, {XE, YN}, 43.3f, 0, .75f, {{14.78f, 5.0f}});
    run(w, {XW, YS}, {XW, YN}, 43.1f, 0, 0, {{8.65f, 3.2f}}); run(w, {XE, YN}, {XE, YS}, 43.1f, 0, 0, {{8.35f, 3.4f}}, {{13.6f, 2.4f}});
    for (auto& s : std::vector<std::array<float, 4>>{{48.42f, -68.3f, 48.93f, -50.5f}, {-49.93f, -60.6f, -49.5f, -57.4f}, {-49.93f, -55.2f, -49.45f, -51.0f}, {-48.2f, -50.5f, -43.0f, -50.07f}, {-37.2f, -50.5f, -32.6f, -50.07f}}) lilyturf(w, {{s[0], s[1]}, {s[2], s[1]}, {s[2], s[3]}, {s[0], s[3]}}, .22f, {132, 146, 128});      // dark ground cover along the foot of the walls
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
