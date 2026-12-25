// Cherry Walk along the Hudson, 100th to 125th Street, after panoramas of 31 March and 19 May 2024: an old, nearly black asphalt with cracks, patches and the rest of a green line in its middle,
// long grass hanging over its edges, thickets on the crown of the rip-rap, and elms whose dark trunks lean out over the water.
#include <cstring>
#include "tuft.h"
#include "campus.h"
#include "markings.h"
#include <unordered_map>
namespace {
const float Y0 = -690, ST = 2; const int N = 572; struct Row { float a = 1e9f, b = -1e9f; bool on() const { return b > a; } };      // western and eastern edge of the walk every two metres
std::vector<Row> rows(const World& w) {
    std::vector<Row> R(static_cast<size_t>(N)); for (const char* n : {"rp_cherry", "rp_slab"}) { auto it = w.ground.find(n); if (it == w.ground.end()) continue;
        for (auto& t : it->second) { const vec3 q[3] = {t.a, t.b, t.c}; const float lo = std::min({q[0].y, q[1].y, q[2].y}), hi = std::max({q[0].y, q[1].y, q[2].y}); for (int k = std::max(0, int(std::ceil((lo - Y0) / ST))); k < N && Y0 + k * ST <= hi; k++) { const float y = Y0 + k * ST; for (int e = 0; e < 3; e++) { const vec3 a = q[e], b = q[(e + 1) % 3]; if ((a.y - y) * (b.y - y) > 0 || std::fabs(a.y - b.y) < 1e-5f) continue; const float x = a.x + (b.x - a.x) * (y - a.y) / (b.y - a.y); auto& r = R[size_t(k)]; r.a = std::min(r.a, x); r.b = std::max(r.b, x); } } } }
    return R;
}
void marks(const std::vector<Row>& R) {
    Rng g(411); auto mid = [&](int k) { return vec2{(R[size_t(k)].a + R[size_t(k)].b) / 2, Y0 + k * ST}; }; auto good = [&](int k) { return k >= 0 && k < N && R[size_t(k)].on() && R[size_t(k)].b - R[size_t(k)].a < 6.5f; };
    for (int k = 0; k + 1 < N; k++) if (good(k) && good(k + 1)) { const float wear = .50f + .75f * (fbm2(k * .06f, 7, 2) - .32f); if (wear < .90f) addStripe(mid(k), mid(k + 1), .070f, clampf(wear - .15f, .20f, .75f), 3.f); }
    for (int k = 1; k + 3 < N; k++) { if (!good(k) || !good(k + 2)) continue; const float a = R[size_t(k)].a, b = R[size_t(k)].b, y = Y0 + k * ST, W = b - a; if (g.f() < .42f) { const float y1 = y + g.range(-.9f, .9f), u = g.f() < .5f ? 0 : g.range(.0f, .5f), v = std::min(1.f, u + g.range(.35f, 1)); addCrack({a + W * u, y}, {a + W * v, y1}, g.range(.10f, .35f), g.range(.006f, .017f), g.f() < .22f); }
        if (g.f() < .20f) { const float x = a + W * g.range(.12f, .88f); addCrack({x, y}, {x + g.range(-.4f, .4f), y + g.range(2, 6)}, g.range(.12f, .4f), g.range(.006f, .018f), g.f() < .25f); } if (g.f() < .035f) { const float x = a + W * g.range(.2f, .6f); addPatch(x, y, x + g.range(.7f, 1.9f), y + g.range(.9f, 3.2f), g.f() < .6f ? .78f : 1.22f, .02f, g.f() < .5f, g.range(-.05f, .05f)); } }
}
void grass(World& w, const std::vector<Row>& R) {      // nobody mows the last hand's breadth beside the asphalt
    Rng g(52); const int id[3] = {w.proto("grass0"), w.proto("grass1"), w.proto("grass2")}; if (id[0] < 0) return; size_t n = 0;
    for (int k = 0; k + 1 < N; k++) for (int side = -1; side < 2; side += 2) { auto &p = R[size_t(k)], &q = R[size_t(k) + 1]; if (!p.on() || !q.on()) continue; const float y0 = Y0 + k * ST; for (int i = 0; i < 26; i++) { const float t = g.f(), y = y0 + t * ST, e = side < 0 ? mixf(p.a, q.a, t) : mixf(p.b, q.b, t); const float bare = fbm2(y * .21f, side * 9.f, 2); float o = .02f + 1.25f * g.f() * g.f(); if (bare > .56f && o < .45f) continue; if (side < 0 && o > .72f) o += .95f; const float x = e + side * o; { const int v = g.i(3); const float a = g.f() * 6.283f; const Tint c{uint8_t(118 + g.i(40)), uint8_t(134 + g.i(38)), 122}; const float s = g.range(1.0f, 1.9f) * (o < .3f ? .85f : 1); tuft(w, id[v], {x, y, w.groundZ(x, y) - .008f}, lieOf(w, x, y), c, s, a, g.f()); } n++; } }
    fprintf(stderr, "cherry walk: %zu tufts\n", n);
}
void thickets(World& w) {
    auto it = w.ground.find("rp_rip"); if (it == w.ground.end()) return; const std::vector<SurfTri> T = it->second; Rng g(77); double c = 0; static const char* const SP[] = {"haze", "rose", "open", "haze", "rose", "tan"};
    for (auto& t : T) { const float A = length(cross(t.b - t.a, t.c - t.a)) * .5f; const vec3 m = (t.a + t.b + t.c) * (1 / 3.f); if (m.z < 1.f) continue; c += A * (.035f + .22f * smoothstep(.44f, .64f, fbm2(m.x * .05f, m.y * .045f + 9, 2))); for (; c >= 1; c--) { float u = g.f(), v = g.f(); if (u + v > 1) { u = 1 - u; v = 1 - v; } const vec3 p = t.a + (t.b - t.a) * u + (t.c - t.a) * v; float h = g.range(.9f, 2.2f) * (g.f() < .25f ? 1.6f : 1), r = h * g.range(.45f, .75f); const uint8_t q = uint8_t(196 + g.i(50)); const char* const sp = SP[g.i(6)]; if (!std::strcmp(sp, "rose")) { const float f = std::min(1.f, .95f / r); r *= f; h *= f; } /* its long canes look bare when blown up */ plant(w, sp, p.x, p.y, r, h, {q, uint8_t(q - 2), uint8_t(q - 10)}, p.z - .05f); } }
}
void litter(World& w, const std::vector<Row>& R) {      // leaves blown under the guard rail and against the edges of the asphalt
    Rng g(94); const int lf = w.proto("litter_leaf"), dr = w.proto("leaf_drift"), gp = w.proto("rp_gpost"); if (lf < 0 || dr < 0) return; auto put = [&](int id, float x, float y, float s) { const uint8_t q = uint8_t(150 + g.i(80)); w.put(id, {x, y, w.groundZ(x, y)}, g.f() * 6.283f, 0, 0, {q, uint8_t(q - 6), uint8_t(q - 16)}, s, g.f()); };
    if (gp >= 0) { const auto posts = w.inst[size_t(gp)]; for (auto& i : posts) { if (i.p.x > -505) continue; for (int k = 0; k < 3; k++) put(lf, i.p.x + g.range(-.45f, .35f), i.p.y + g.range(-.95f, .95f), g.range(.6f, 1.1f)); if (g.f() < .45f) put(dr, i.p.x + g.range(-.35f, .1f), i.p.y + g.range(-.8f, .8f), g.range(.35f, .7f)); } }
    for (int k = 0; k + 1 < N; k++) { auto& r = R[size_t(k)]; if (!r.on()) continue; for (int q = 0; q < 5; q++) { const float o = g.f() * g.f() * 1.6f, x = g.f() < .6f ? r.a + o : r.b - o; put(lf, x, Y0 + k * ST + g.f() * ST, g.range(.45f, .8f)); } }
}
void lean(World& w, const std::vector<Row>& R) {      // hw of 2 and more is not a width but a lean, see gbuffer.vert: along the tree's own x
    std::unordered_map<uint64_t, std::pair<float, float>> L; auto key = [](float x, float y) { return uint64_t(uint32_t(int(std::lround(x * 50)))) << 32 | uint32_t(int(std::lround(y * 50))); };
    for (auto& t : w.trees) { const int k = int((t.p.y - Y0) / ST + .5f); if (k < 0 || k >= N || !R[size_t(k)].on() || t.p.x > R[size_t(k)].a || t.p.x < R[size_t(k)].a - 14 || t.species.find("herry") != std::string::npos) continue; Rng g(uint64_t(std::fabs(t.p.x * 100)) * 31 + uint64_t(std::fabs(t.p.y * 100))); const float a = PI + g.gauss() * .75f + (g.f() < .16f ? PI : 0), s = std::min(.38f, .04f + std::fabs(g.gauss()) * .15f); L[key(t.p.x, t.p.y)] = {a, s}; }
    if (L.empty()) return; size_t n = 0; for (size_t k = 0; k < w.protos.size() && k < w.inst.size(); k++) { const std::string& nm = w.protos[k].name; const size_t u = nm.find('_'); if (u == std::string::npos) continue; const std::string h = nm.substr(0, u); const bool wood = h == "tree" || h == "trefar" || h == "bole" || h == "shoot" || h == "twig" || h == "twigfar", leaf = h == "leaf" || h == "leaffar" || h == "dry"; if (!wood && !leaf) continue;
        for (auto& i : w.inst[k]) { if (i.p.x > -525 || i.p.x < -575) continue; auto f = L.find(key(i.p.x, i.p.y)); if (f == L.end()) continue; i.yaw = f->second.first; i.hw = 2 + f->second.second; i.hh = 0; if (wood) { i.c[0] = uint8_t(i.c[0] * .60f); i.c[1] = uint8_t(i.c[1] * .55f); i.c[2] = uint8_t(i.c[2] * .52f); } else for (int q = 0; q < 3; q++) i.c[q] = uint8_t(i.c[q] * .90f); n++; } }
    fprintf(stderr, "cherry walk: %zu trees lean over the water (%zu parts)\n", L.size(), n);
}
}
// the other asphalt walks of the two parks: laid decades ago over roots, cracked along and across, patched here and there
static void oldPaths(World& w) {
    Rng g(1934); double c = 0, q = 0; for (const char* n : {"rp_path", "rp_mpath"}) { auto it = w.ground.find(n); if (it == w.ground.end()) continue; for (auto& t : it->second) { const float A = length(cross(t.b - t.a, t.c - t.a)) * .5f; c += A * .035f; q += A * .0014f; auto spot = [&]() { float u = g.f(), v = g.f(); if (u + v > 1) { u = 1 - u; v = 1 - v; } const vec3 p = t.a + (t.b - t.a) * u + (t.c - t.a) * v; return vec2{p.x, p.y}; };
        for (; c >= 1; c--) { const vec2 p = spot(); const float a = g.f() * 6.283f, L = g.range(.8f, 3.4f); addCrack(p, p + vec2{std::cos(a), std::sin(a)} * L, g.range(.1f, .4f), g.range(.005f, .015f), g.f() < .15f); }
        for (; q >= 1; q--) { const vec2 p = spot(); addPatch(p.x, p.y, p.x + g.range(.6f, 1.8f), p.y + g.range(.6f, 2.2f), g.f() < .6f ? .86f : 1.12f, 0, false, g.f() * 3.f); } } }
}
// where feet and tyres leave the asphalt on the river side, a strip of bare earth beside it a yard wide (panoramas at y = -190, -386, 103, 474); grass.cpp takes it into the map of the turf
void cherryWear(const World& w, std::vector<std::vector<vec2>>& T) { const auto R = rows(w); for (int k = 1; k + 1 < N; k++) { auto &p = R[size_t(k)], &q = R[size_t(k) + 1]; if (!p.on() || !q.on() || std::fabs(p.a - q.a) > 2) continue; const float y = Y0 + k * ST; const bool much = (y > -520 && y < -330) || (y > -215 && y < -150) || (y > 70 && y < 125) || y > 440; if (fbm2(y * .035f, 5, 2) < (much ? .30f : .53f)) continue; auto o = [&](float t) { return .28f + .75f * fbm2(t * .12f, 21, 2); }; T.push_back({{p.a - o(y), y}, {q.a - o(y + ST), y + ST}}); if (much) T.push_back({{p.a - .12f, y}, {q.a - .12f, y + ST}}); } }
void cherryWalk(World& w) {
    if (getenv("SEAM")) for (float x = -574; x < -300; x += x < -540 ? 1.f : 6.f) { auto top = [&](float y) { float b = -99; std::string n; for (auto& kv : w.ground) for (auto& t : kv.second) { const float A = (t.b.x - t.a.x) * (t.c.y - t.a.y) - (t.b.y - t.a.y) * (t.c.x - t.a.x); if (std::fabs(A) < 1e-6f) continue; const float u = ((t.b.x - x) * (t.c.y - y) - (t.b.y - y) * (t.c.x - x)) / A, v = ((t.c.x - x) * (t.a.y - y) - (t.c.y - y) * (t.a.x - x)) / A; if (u < 0 || v < 0 || u + v > 1) continue; const float z = u * t.a.z + v * t.b.z + (1 - u - v) * t.c.z; if (z > b) { b = z; n = kv.first; } } return std::make_pair(b, n); }; const auto a = top(690.1f), p = top(699.7f), q = top(700.3f), r = top(706.1f); fprintf(stderr, "SEAM %.0f %.2f %.2f %s | %.2f %s %.2f | terrain %.2f %.2f walk %.2f %.2f\n", x, a.first, p.first, p.second.c_str(), q.first, q.second.c_str(), r.first, w.terrain.at(x, 699.7f), w.terrain.at(x, 700.3f), w.groundZ(x, 699.7f), w.groundZ(x, 700.3f)); }
    oldPaths(w); const auto R = rows(w); marks(R); grass(w, R); thickets(w); litter(w, R); lean(w, R); }
