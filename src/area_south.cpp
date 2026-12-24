// What one sees from 108th Street looking south: the malls of Broadway, which turns away to the south-east here, and Straus Park. Ground and trees: tools/cook_south.py far.
#include "world.h"
#include <algorithm>
namespace { std::vector<SurfTri> beds; void find(const World& w) { static bool done = false; if (done) return; done = true; auto it = w.ground.find("parkgrass"); if (it != w.ground.end()) for (auto& t : it->second) if (std::max({t.a.y, t.b.y, t.c.y}) < -759.9f && southBox(t.a.x, t.a.y - .05f)) beds.push_back(t); } }
bool southBed(const World& w, vec2 p) { find(w); for (auto& t : beds) { const vec2 a{t.a.x, t.a.y}, b{t.b.x, t.b.y}, c{t.c.x, t.c.y}; const float A = cross(b - a, c - a), u = cross(b - p, c - p) / A, v = cross(c - p, a - p) / A; if (u > -.02f && v > -.02f && 1 - u - v > -.02f) return true; } return false; }
void southPlants(World& w) {
    find(w); auto& m = w.st; m.frame({0, 0, 0}); Rng g(107); int c = 0; struct Span { float a, b; }; std::vector<Span> was; const float st = 1.5f;
    auto wall = [&](vec2 a, vec2 b, float h) { if (length(b - a) < .05f) return; const float za = w.groundZ(a.x, a.y), zb = w.groundZ(b.x, b.y); const vec2 d = normalize(b - a), s{-d.y * .13f, d.x * .13f}; m.tint = {150, 136, 124}; for (float e : {-1.f, 1.f}) { const vec2 p = e < 0 ? a - s : b + s, q = e < 0 ? b - s : a + s; const float zp = e < 0 ? za : zb, zq = e < 0 ? zb : za; m.quad({p.x, p.y, zp - .2f}, {q.x, q.y, zq - .2f}, {q.x, q.y, zq + h}, {p.x, p.y, zp + h}, M_CONCRETE); } m.quad({a.x - s.x, a.y - s.y, za + h}, {b.x - s.x, b.y - s.y, zb + h}, {b.x + s.x, b.y + s.y, zb + h}, {a.x + s.x, a.y + s.y, za + h}, M_CONCRETE); m.tint = {}; };
    for (float y = -939; y < -758; y += st) {      // row by row: where the beds are, a low stone kerb round them and evergreens in banks
        std::vector<Span> cut, now; for (auto& t : beds) { const vec3 v[3] = {t.a, t.b, t.c}; float lo = 1e9f, hi = -1e9f; for (int k = 0; k < 3; k++) { const vec3 a = v[k], b = v[(k + 1) % 3]; if ((a.y > y) == (b.y > y)) continue; const float x = a.x + (b.x - a.x) * (y - a.y) / (b.y - a.y); lo = std::min(lo, x); hi = std::max(hi, x); } if (hi > lo) cut.push_back({lo, hi}); }
        std::sort(cut.begin(), cut.end(), [](const Span& a, const Span& b) { return a.a < b.a; }); for (auto& q : cut) if (!now.empty() && q.a < now.back().b + .1f) now.back().b = std::max(now.back().b, q.b); else now.push_back(q);
        now.erase(std::remove_if(now.begin(), now.end(), [](const Span& q) { return q.b - q.a < 1.2f; }), now.end());
        std::vector<char> met(was.size(), 0); for (auto& q : now) { bool on = false; for (size_t k = 0; k < was.size() && !on; k++) if (!met[k] && was[k].a < q.b && was[k].b > q.a) { on = true; met[k] = 1; wall({was[k].a + .2f, y - st}, {q.a + .2f, y}, .24f); wall({was[k].b - .2f, y - st}, {q.b - .2f, y}, .24f); } if (!on) wall({q.a + .2f, y}, {q.b - .2f, y}, .40f); }
        for (size_t k = 0; k < was.size(); k++) if (!met[k]) wall({was[k].a + .2f, y - st}, {was[k].b - .2f, y - st}, .40f);
        for (auto& q : now) if (std::sin(y * .19f + 2 * std::sin(y * .043f)) > -.45f) for (float x = q.a + 1.1f; x < q.b - .8f; x += 1.7f) { if (g.f() > .72f) continue; const vec2 p{x + g.gauss() * .2f, y + g.gauss() * .3f}; bool near = false; for (auto& t : w.trees) near |= std::fabs(t.p.x - p.x) < 1.1f && std::fabs(t.p.y - p.y) < 1.1f; if (near) continue; const uint8_t b = uint8_t(205 + g.i(50)); const vec3 o{p.x, p.y, w.groundZ(p.x, p.y) - .05f}; const float k = g.range(.62f, 1.05f), yaw = g.f() * 6.283f, sd = g.f(); w.put("bush", o, yaw, 0, 0, {b, b, b}, k, sd); w.put("bush_core", o, yaw, 0, 0, {}, k, sd); c++; }
        was = now;
    }
    fprintf(stderr, "south: %d shrubs, %zu pieces of bed\n", c, beds.size());
}
