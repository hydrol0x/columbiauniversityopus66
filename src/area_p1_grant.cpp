// The foot of the two towers of the General Grant Houses that stand on Broadway between La Salle Street and 125th Street: an iron fence between pavement and lawn, the house doors under flat canopies, a board with the name.
// Fence, canopy and dark doors after a photograph on Wikimedia Commons (La Salle Street and Broadway, 2010s, looked at only); where exactly a door stands and how it is divided is a guess.
#include "kit_p1_front.h"
#include "kit_p6.h"
#include "union_kit.h"
namespace {
using namespace un;
const float YA = 640, YB = 796, XA = -128, XB = -88;
void entrance(World& w, vec2 p, vec2 q, float t) {      // on the wall from p to q (building on the left), t: how far along
    const vec2 d = normalize(q - p); Fr F(w, p, std::atan2(d.y, d.x)); const float c = length(q - p) * t; const vec3 o = F.at(c, -2.2f, 0); const float g = std::max(w.groundZ(o.x, o.y), w.groundZ(F.at(c, -.4f, 0).x, F.at(c, -.4f, 0).y)) + .04f, X = 2.5f, D = 1.7f, H = 2.75f; const Tint BRN{58, 54, 50}, CNC{176, 174, 168};
    F.box(c - X - .5f, c + X + .5f, -D - 1.9f, .1f, g - .6f, g, M_CONCRETE, CNC, 0);      // its landing
    for (float s : {-1.f, 1.f}) { F.box(c + s * X - .22f, c + s * X + .22f, -D, .02f, g, g + H, M_BRICK_PALE, {200, 130, 112}, 0); F.box(c + s * (X - .22f) - .03f, c + s * (X - .22f) + .03f, -D + .10f, -D + .18f, g, g + H, M_PAINT, BRN, 0); }
    F.box(c - X - .55f, c + X + .55f, -D - 1.5f, .02f, g + H, g + H + .20f, M_CONCRETE, {190, 187, 180}, 0); F.box(c - X - .58f, c + X + .58f, -D - 1.53f, -D - 1.49f, g + H - .03f, g + H + .23f, M_PAINT, BRN, 0); F.box(c - X - .56f, c + X + .56f, -D - 1.51f, .02f, g + H + .20f, g + H + .225f, M_ROOFTAR, {}, 0);
    for (float s : {-1.f, 1.f}) F.box(c + s * (X + .3f) - .05f, c + s * (X + .3f) + .05f, -D - 1.3f, -D - 1.2f, g, g + H, M_PAINT, BRN, 0);
    // front: two doors in the middle, a fixed light on either side, all under a transom
    const int pane = w.proto("sh_pane"); const float zt = g + 2.16f, y = -D + .14f; F.box(c - X + .2f, c + X - .2f, y - .05f, y + .05f, zt, zt + .07f, M_PAINT, BRN, 0); F.box(c - X + .2f, c + X - .2f, y - .05f, y + .05f, g + H - .07f, g + H, M_PAINT, BRN, 0); for (float x : {-1.0f, 1.0f}) F.box(c + x - .035f, c + x + .035f, y - .05f, y + .05f, g, g + H, M_PAINT, BRN, 0); for (float s : {-1.f, 1.f}) F.box(c + s * 1.65f - .62f, c + s * 1.65f + .62f, y - .05f, y + .05f, g, g + .22f, M_PAINT, BRN, 0);
    auto glass = [&](float a, float b, float z0, float z1) { if (pane < 0) return; w.put(pane, F.at((a + b) / 2, y, (z0 + z1) / 2), F.yaw, (b - a) / 2, (z1 - z0) / 2, {uint8_t(((a + b) / 2 - c + X) / .08f), uint8_t((c + X - (a + b) / 2) / .08f), uint8_t(3 + 16 * 6)}, 1, .41f, 6, int(clampf(((z0 + z1) / 2 - g) * 20 + .5f, 1, 255))); auto& i = w.inst[size_t(pane)].back(); i.c[3] = 60; i.ex[2] = 70; };
    glass(c - 2.27f, c - 1.03f, g + .22f, zt); glass(c + 1.03f, c + 2.27f, g + .22f, zt); glass(c - 2.27f, c + 2.27f, zt + .07f, g + H - .07f); glass(c - .97f, c + .97f, g, zt); w.put("sh_door", F.at(c, y - .01f, g + 1.08f), F.yaw, .96f, 1.08f, {74, 70, 66}); p6::bells(w, F.at(c + X, -D - .002f, g + 1.45f), F.yaw, 1);
    auto& b = w.st; b.frame({0, 0, 0}); for (float s : {-1.2f, 1.2f}) { b.tint = {255, 232, 196}; b.lathe({{.13f, 0}, {0, .001f}}, 14, F.at(c + s, -D - .75f, g + H - .006f), M_LAMPGLOW); } b.tint = {}; w.lights.push_back({F.at(c, -D - .75f, g + H - .35f), 9, {1.f, .88f, .68f}, 900});
    w.colTri.push_back(F.at(c - X, -D, g)); w.colTri.push_back(F.at(c + X, -D, g)); w.colTri.push_back(F.at(c + X, -D, g + H)); w.colTri.push_back(F.at(c - X, -D, g)); w.colTri.push_back(F.at(c + X, -D, g + H)); w.colTri.push_back(F.at(c - X, -D, g + H)); }
void build(World& w) {
    p6::parts(w); entrance(w, {-99, 684.3f}, {-90.5f, 676}, .5f); entrance(w, {-98.5f, 767}, {-90, 759}, .5f);
    // where grass meets pavement: the westernmost grass in every half metre of the avenue
    std::vector<const SurfTri*> T; for (const char* s : {"lawn", "parkgrass", "bedsoil", "ivy"}) if (auto it = w.ground.find(s); it != w.ground.end()) for (auto& t : it->second) { const float lx = std::min({t.a.x, t.b.x, t.c.x}), hx = std::max({t.a.x, t.b.x, t.c.x}), ly = std::min({t.a.y, t.b.y, t.c.y}), hy = std::max({t.a.y, t.b.y, t.c.y}); if (hx > XA && lx < XB && hy > YA && ly < YB) T.push_back(&t); }
    auto grass = [&](vec2 q) { for (auto* t : T) { const vec2 a{t->a.x, t->a.y}, b{t->b.x, t->b.y}, c{t->c.x, t->c.y}; const float A = cross(b - a, c - a); if (std::fabs(A) < 1e-6f) continue; const float u = cross(b - q, c - q) / A, v = cross(c - q, a - q) / A; if (u > -1e-4f && v > -1e-4f && u + v < 1.0001f) return true; } return false; };
    std::vector<std::vector<vec3>> run; float last = 0; for (float y = YA; y <= YB; y += .5f) { float x = XA; while (x < XB && !grass({x, y})) x += .1f; if (x >= XB - .05f) { last = 0; continue; } x += .28f; if (last == 0 || std::fabs(x - last) > .8f) run.push_back({}); last = x; run.back().push_back({x, y, w.groundZ(x, y)}); }
    int n = 0; float len = 0; for (auto& r : run) { if (r.size() < 8) continue; std::vector<vec3> p{r[0]}; for (size_t k = 1; k < r.size(); k++) { const vec3 a = p.back(), e = r[k]; bool far = length(vec2{e.x - a.x, e.y - a.y}) > 7.5f || k + 1 == r.size(); if (far) p.push_back(e); } std::reverse(p.begin(), p.end()); p6::fence(w, p, {172, 170, 164}, -1, false, false, p6::SPEAR); n++; len += std::fabs(r.back().y - r[0].y); }
    fprintf(stderr, "Grant Houses on Broadway: %zu triangles of grass, %d fences, %.0f m\n", T.size(), n, len);
    // the board with the name, on two posts behind the fence at La Salle Street
    signProto(w, "gh_board", {60, 200}, [](MeshBuilder& b, int l) { for (float s : {-1.f, 1.f}) { b.tint = {70, 74, 76}; b.box({s * .86f - .03f, -.03f, -.2f}, {s * .86f + .03f, .03f, 1.95f}, M_PAINT); } b.tint = {38, 76, 112}; b.box({-.95f, -.055f, .95f}, {.95f, -.03f, 1.90f}, M_SIGN); b.tint = {214, 216, 212}; b.box({-.95f, -.057f, 1.02f}, {.95f, -.054f, 1.05f}, M_SIGN, 8); Type t; t.face = T_HELV; t.cap = .15f; t.ink = {228, 230, 226}; t.lod = l; t.fit = 1.6f; type(b, ahead(0, -.057f, 1.55f), "GENERAL GRANT", t); t.fit = .9f; type(b, ahead(0, -.057f, 1.27f), "HOUSES", t); t.cap = .06f; t.fit = 0; type(b, ahead(0, -.057f, 1.12f), "NYC HOUSING AUTHORITY", t); });
    if (!run.empty()) for (auto& r : run) if (r.size() > 16) { const vec3 p = r[r.size() / 2]; const vec3 q{p.x + 1.3f, p.y, w.groundZ(p.x + 1.3f, p.y)}; w.put("gh_board", q, -PI / 2 - .12f); break; }
}
Own reg({}, build, 1);
}
