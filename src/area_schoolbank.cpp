// The bank between the Cathedral School and Morningside Drive: the terrace along the school behind a rubble wall, the steps down to it from the court, the path from the gate on the Drive, the low wall
// at the pavement and the trees on the shelf. Plan from the orthophoto of 2022, heights from the lidar (both in tools/cook_close.py); the masonry, the railing and the kinds of trees are guessed.
#include "cathedral.h"
#include "railkit.h"
#include <map>
#include <set>
namespace {
using namespace cath;
float edge(float y) { return y > -485 ? 355.71f - .2608f * (y + 460) : 362.23f - .2665f * (y + 485); }      // inner edge of the pavement
// height of the ground laid there, found in the triangles themselves: trees are planted before the world has its lookup
float onBank(World& w, float x, float y) {
    for (const char* n : {"leafbed", "concrete"}) for (auto& t : w.ground[n]) { const float d = (t.b.x - t.a.x) * (t.c.y - t.a.y) - (t.b.y - t.a.y) * (t.c.x - t.a.x); if (std::fabs(d) < 1e-6f) continue; const float u = ((x - t.a.x) * (t.c.y - t.a.y) - (y - t.a.y) * (t.c.x - t.a.x)) / d, v = ((t.b.x - t.a.x) * (y - t.a.y) - (t.b.y - t.a.y) * (x - t.a.x)) / d; if (u >= -.001f && v >= -.001f && u + v <= 1.002f) return t.a.z + (t.b.z - t.a.z) * u + (t.c.z - t.a.z) * v; }
    return closeZ(x, y); }
// a rubble wall with a coping along a line; foot and top at both ends
void wallRun(World& w, vec2 a, vec2 c, float th, float fa, float fc, float ta, float tc, Tint cap = {}) {
    const vec2 d = c - a; const float L = length(d); if (L < .05f) return; MeshBuilder& b = w.st; b.frame({a.x, a.y, 0}, std::atan2(d.y, d.x)); b.tint = {};
    auto pr = [&](float y0, float y1, float za, float zc, float ha, float hc, bool foot) { b.quad({0, y0, za}, {L, y0, zc}, {L, y0, hc}, {0, y0, ha}, CS); b.quad({L, y1, zc}, {0, y1, za}, {0, y1, ha}, {L, y1, hc}, CS); b.quad({0, y0, ha}, {L, y0, hc}, {L, y1, hc}, {0, y1, ha}, CS); if (foot) { b.quad({L, y0, zc}, {0, y0, za}, {0, y1, za}, {L, y1, zc}, CS); } b.quad({0, y1, za}, {0, y0, za}, {0, y0, ha}, {0, y1, ha}, CS); b.quad({L, y0, zc}, {L, y1, zc}, {L, y1, hc}, {L, y0, hc}, CS); };
    { S s(b, RUBBLE, .45f, std::max(ta, tc)); pr(-th / 2, th / 2, fa, fc, ta, tc, false); } { S s(b, SMOOTH, .55f); pr(-th / 2 - .05f, th / 2 + .05f, ta, tc, ta + .11f, tc + .11f, true); } b.frame({0, 0, 0}); b.tint = cap; b.tint = {};
}
}
// The last row of points of the beds lay on the line of the low wall at the height of the pavement: soil and rock came out through the front of the wall. It goes behind the wall and as high as the ground a metre further in.
// South of the wall's end the lawn stood upright at the pavement: it runs down to it with a fall of two in five.
void bankGround(World& w);      // area_bankrock.cpp
void bankRim(World& w) {      // called by closeGround before anything asks for heights there
    { auto& B = w.ground["leafbed"]; auto& L = w.ground["lawn"]; auto south = [](const SurfTri& t) { return (t.a.x + t.b.x + t.c.x) / 3 > 343 && (t.a.y + t.b.y + t.c.y) / 3 < -543.9f && (t.a.y + t.b.y + t.c.y) / 3 > -581; }; for (auto& t : B) if (south(t)) L.push_back(t); B.erase(std::remove_if(B.begin(), B.end(), south), B.end()); }      // a strip of the leaf bed two metres wide was left over beyond the end of the wall, a brown band in the lawn
    const float Y0 = -478.2f, Y1 = -544.f; std::map<int, float> H; auto top = [&](float y) { const int k = int(std::lround(y * 2)); auto it = H.find(k); if (it != H.end()) return it->second; const float q = k * .5f; return H[k] = std::max(onBank(w, edge(q) - 1.1f, q), w.groundZ(edge(q) + .4f, q) + .25f); };
    std::vector<vec3*> up; for (const char* n : {"leafbed", "lawn", "concrete", "yard"}) for (auto& t : w.ground[n]) for (vec3* p : {&t.a, &t.b, &t.c}) if (p->y < Y0 && p->y > Y1 && std::fabs(p->x - edge(p->y)) < .30f) { top(p->y); up.push_back(p); }
    for (vec3* p : up) { const float z = std::max(p->z, H[int(std::lround(p->y * 2))] - .04f); *p = {edge(p->y) - .27f, p->y, z}; }
    std::map<int, float> WZ; auto walkZ = [&](float y) { const int k = int(std::lround(y * 2)); auto it = WZ.find(k); if (it != WZ.end()) return it->second; const vec2 q{edge(k * .5f) + .6f, k * .5f}; float z = w.groundZ(q.x, q.y), best = 36; for (auto& t : w.ground["sidewalk"]) for (vec3 p : {t.a, t.b, t.c}) if (const vec2 d = vec2{p.x, p.y} - q; dot(d, d) < best) best = dot(d, d), z = p.z; return WZ[k] = z; };      // height of the pavement at its nearest point: the lookup behind groundZ() is not filled yet
    for (const char* n : {"lawn", "leafbed"}) for (auto& t : w.ground[n]) for (vec3* p : {&t.a, &t.b, &t.c}) if (p->y <= Y1 - .05f && p->y > -580 && p->x > 340) { const float d = edge(p->y) - p->x; if (d > 14 || d < -3.f) continue; const float zp = walkZ(p->y); p->z = std::min(p->z, zp + .03f + .40f * std::max(0.f, d - .25f)); }
    // and the lawn there is rounded: the heights of the lidar's grid stood in it as folds
    std::map<std::pair<int, int>, std::vector<vec3*>> P; auto key = [](vec3 p) { return std::make_pair(int(std::lround(p.x * 50)), int(std::lround(p.y * 50))); }; std::map<std::pair<int, int>, std::set<std::pair<int, int>>> near; std::map<std::pair<std::pair<int, int>, std::pair<int, int>>, int> side; for (const char* n : {"lawn", "leafbed"}) for (auto& t : w.ground[n]) { if (std::min({t.a.x, t.b.x, t.c.x}) < 343 || std::max({t.a.y, t.b.y, t.c.y}) > -542 || std::min({t.a.y, t.b.y, t.c.y}) < -581) continue; vec3* q[3] = {&t.a, &t.b, &t.c}; for (int k = 0; k < 3; k++) { const auto A = key(*q[k]), C = key(*q[(k + 1) % 3]); side[A < C ? std::make_pair(A, C) : std::make_pair(C, A)]++; P[A].push_back(q[k]); for (int e = 1; e < 3; e++) near[key(*q[k])].insert(key(*q[(k + e) % 3])); } }
    std::set<std::pair<int, int>> rim; for (auto& [e, n] : side) if (n == 1) rim.insert(e.first), rim.insert(e.second);      // the edge of the lawn keeps its height: it meets paving and walls there
    for (int it = 0; it < 14; it++) { std::map<std::pair<int, int>, float> Z; for (auto& [k, v] : P) { const vec3 p = *v[0]; const float d = edge(p.y) - p.x; if (rim.count(k) || p.y > -544.3f || p.y < -566 || d > 16) continue; float s = 0; for (auto& e : near[k]) s += P[e][0]->z; Z[k] = mixf(p.z, s / near[k].size(), .6f * clampf((p.x - 343) / 4, 0, 1)); } for (auto& [k, z] : Z) for (vec3* p : P[k]) p->z = z; }
    bankGround(w);
}
void schoolTrees(World& w) {      // called by closeGround
    struct T { float x, y, dbh; const char* sp; }; static const T TR[] = {{358.4f, -487.f, .34f, "pin oak"}, {361.6f, -496.5f, .42f, "northern red oak"}, {359.f, -503.8f, .30f, "Norway maple"}, {363.2f, -509.5f, .46f, "pin oak"}, {359.8f, -515.4f, .28f, "Norway maple"}, {365.4f, -520.6f, .38f, "American elm"}, {360.4f, -524.8f, .44f, "northern red oak"}, {366.8f, -530.6f, .30f, "Norway maple"}, {361.2f, -534.f, .33f, "littleleaf linden"}, {367.f, -540.4f, .40f, "pin oak"}, {349.6f, -457.f, .26f, "Norway maple"}, {346.9f, -446.5f, .30f, "Norway maple"}};
    for (auto& t : TR) w.trees.push_back({{t.x, t.y, onBank(w, t.x, t.y)}, t.dbh, t.sp});
}
void schoolBank(World& w) {
    const float X = 350.86f, Z = 33.75f; auto g = [&](float x, float y) { return onBank(w, x, y); };
    // wall of the terrace, from the head of the steps to the south wing, with an iron railing on it
    for (float y = -478.6f; y > -506.f; y -= 5.5f) { const float e = std::max(-506.1f, y - 5.5f); wallRun(w, {X, y}, {X, e}, .32f, g(X + .4f, y) - .4f, g(X + .4f, e) - .4f, Z + .16f, Z + .16f); }
    { rk::Rail r = rk::iron(.14f, .016f); r.t = {44, 46, 44}; r.h = .95f; rk::rail(w, {{X, -478.7f, Z + .27f}, {X, -505.9f, Z + .27f}}, r); }
    // the slope with its steps north of it, between the school and a cheek wall
    MeshBuilder& b = w.st; { S s(b, SMOOTH, .4f); for (int k = 0; k < 6; k++) { const float y = -467.4f - 1.95f * k, z = 34.65f - .15f * k; b.frame({0, 0, 0}); b.tint = {}; b.box({347.7f, y - 1.95f, z - .45f}, {350.68f, y, z + .01f}, CS, 16); } }
    for (int k = 0; k < 6; k++) { const float y = -466.3f - 2.05f * k, e = y - 2.05f, z = 34.65f - .15f * k; wallRun(w, {X, y}, {X, e}, .30f, std::min(g(X + .4f, y), g(X + .4f, e)) - .5f, std::min(g(X + .4f, y), g(X + .4f, e)) - .5f, z + .30f, z + .30f); }
    // south of the south wing: what holds the court above the path
    for (float y = -516.7f; y > -528.f; y -= 3) { const float e = y - 3, x0 = 354.1f; wallRun(w, {x0, y}, {x0, e}, .32f, g(x0 + .7f, y) - .5f, g(x0 + .7f, e) - .5f, std::max(closeZ(352.6f, y), g(x0 + .7f, y)) + .2f, std::max(closeZ(352.6f, e), g(x0 + .7f, e)) + .2f); }
    // low wall at the foot of the bank, stepping with the pavement
    const float dip = g(edge(-552.f) - .5f, -552.f) - .25f; for (float y = -478.f; y > -544.f; y -= 5) { const float e = y - 5, a = std::max(g(edge(y) - .5f, y), y < -537 ? dip : -99.f), c = std::max(g(edge(e) - .5f, e), e < -537 ? dip : -99.f), ho = clampf((-y - 480) / 10, .3f, 1) * .62f; const float th = y > -480 ? .9f : .36f, in = th / 2 - .015f; /* its head closes the cleft beside the rock */ wallRun(w, {edge(y) - in, y}, {edge(e) - in, e}, th, std::min(a - .9f, w.groundZ(edge(y) + .3f, y) - .35f), std::min(c - .9f, w.groundZ(edge(e) + .3f, e) - .35f), a + ho * .6f, c + .37f); }
    // beyond the bank it goes on before the lawn, lower and lower, and ends where the lawn has come down to the pavement (a guess: the lawn stood there as an upright sheet)
    const float h0 = std::max(g(edge(-548.f) - .5f, -548.f), dip) + .37f; for (float y = -548.f; y > -566.f; y -= 2.f) { const float e = y - 2.f; auto top = [&](float q) { float h = -1e9f; for (float o : {.30f, .55f, .9f}) h = std::max(h, w.groundZ(edge(q) - o, q)); return h; }; auto low = [&](float q) { return std::min(w.groundZ(edge(q) + .5f, q), w.groundZ(edge(q) + .9f, q)); }; const float a = top(y), c = top(e), pa = low(y), pc = low(e); if (std::max(a - pa, c - pc) < .10f) break; const float ta = std::max(a + .13f, pa + .16f), tc = std::max(c + .13f, pc + .16f); auto join = [&](float q, float t) { return mixf(t, std::max(t, h0), clampf((q + 554) / 6, 0, 1)); }; wallRun(w, {edge(y) - .165f, y}, {edge(e) - .165f, e}, .36f, pa - .5f, pc - .5f, join(y, ta), join(e, tc)); }
    // the gate: two stone piers at the mouth of the path
    for (vec2 p : {vec2{356.75f, -469.85f}, vec2{358.35f, -473.05f}}) w.put("cl_gatepier", {p.x, p.y, std::min({g(p.x - .4f, p.y), w.groundZ(p.x + .45f, p.y - .35f), w.groundZ(p.x + .45f, p.y + .35f), w.groundZ(p.x, p.y - .5f)})}, 1.03f, 0, 0, {}, .72f);
    // undergrowth on the shelf and the slope
    for (int k = 0; k < 34; k++) { const float y = -484 - 1.75f * k, u = hashf(k * 37 + 11, 5), x = mixf(357.6f, edge(y) - 1.f, u); if (x > edge(y) - .9f || y < -543) continue; const char* sp[4] = {"rhodo", "yew", "euonymus", "holly"}; plant(w, sp[int(hashf(k, 91) * 3.99f)], x, y, .4f + .5f * hashf(k, 7), .5f + .8f * hashf(k, 8), {}, g(x, y)); }
    b.frame({0, 0, 0}); b.tint = {};
}
