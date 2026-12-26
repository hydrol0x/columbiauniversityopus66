// Fans, vents and pots on the roofs between 118th and 123rd Street east of Amsterdam Avenue are placed by the surfaces of the survey; the roofs that were built lie up to .75 m lower, stair houses stand elsewhere.
// Each is set down on the roof under it; what would have to move more than 1.2 m stood inside a stair house or over a court and goes.
#include "campus.h"
#include <algorithm>
#include <cstdio>
namespace {
void settleRoofs(World& w) {
    const float X0 = 140, X1 = 292, Y0 = 60, Y1 = 386; struct Item { int proto; size_t k; vec3 p; float top; }; std::vector<Item> q;
    for (const char* n : {"ac_unit_roof", "roof_vent", "chimney_pots"}) { const int id = w.proto(n); if (id < 0) continue; auto& I = w.inst[size_t(id)]; for (size_t k = 0; k < I.size(); k++) { const vec3 p = I[k].p; if (p.x > X0 && p.x < X1 && p.y > Y0 && p.y < Y1) q.push_back({id, k, p, -1e9f}); } }
    const auto& m = w.st; for (size_t i = 0; i + 2 < m.i.size() && !q.empty(); i += 3) {
        const vec3 a = m.v[m.i[i]].p, b = m.v[m.i[i + 1]].p, c = m.v[m.i[i + 2]].p; const float x0 = std::min({a.x, b.x, c.x}), x1 = std::max({a.x, b.x, c.x}), y0 = std::min({a.y, b.y, c.y}), y1 = std::max({a.y, b.y, c.y}); if (x1 < X0 || x0 > X1 || y1 < Y0 || y0 > Y1) continue;
        const float D = (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x); if (D < 1e-4f) continue;      // faces that look up
        for (auto& e : q) { if (e.p.x < x0 || e.p.x > x1 || e.p.y < y0 || e.p.y > y1) continue; const float u = ((e.p.x - a.x) * (c.y - a.y) - (e.p.y - a.y) * (c.x - a.x)) / D, v = ((b.x - a.x) * (e.p.y - a.y) - (b.y - a.y) * (e.p.x - a.x)) / D; if (u < 0 || v < 0 || u + v > 1) continue; const float z = a.z + (b.z - a.z) * u + (c.z - a.z) * v; if (z < e.p.z + 6) e.top = std::max(e.top, z); } }
    int down = 0, gone = 0; for (size_t k = q.size(); k-- > 0;) { auto& e = q[k]; auto& I = w.inst[size_t(e.proto)]; const float d = e.p.z - e.top; if (std::fabs(d) < .03f) continue; if (std::fabs(d) > 1.2f) { I.erase(I.begin() + std::ptrdiff_t(e.k)); gone++; } else { I[e.k].p.z = e.top; down++; } }
    fprintf(stderr, "roofs east of Amsterdam Avenue: %d of %zu things set down, %d taken away\n", down, q.size(), gone);
}
Own reg({}, settleRoofs, 2);
}  // namespace
