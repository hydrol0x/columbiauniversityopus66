// Benches and tables of boards: no two boards lie quite alike, one is darker, now and then one is new (BACKLOG no. 57). Each such model gets three brothers whose boards end a few millimetres
// higher, lower or further forward and differ in tone; every copy that stands somewhere becomes one of the four, by its place.
#include "world.h"
#include "core.h"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <map>
#include <numeric>
#include <string>
#include <vector>
namespace {
bool wood(const Vtx& v) { return v.mat == M_WOOD; }
// what one board does: k: a number that is the same for it in every level of detail
struct Way { float z0, z1, y0, y1, tone, red; };
Way way(int k, int brother) {
    auto r = [&](int q) { return hashf(k * 7 + q, brother * 131 + q * 17 + 5); }; auto u = [&](int q) { return 2 * r(q) - 1; }; Way w{.0030f * u(1), .0030f * u(2), .0026f * u(3), .0026f * u(4), 1 + .13f * u(5), 1 + .04f * u(6)};
    if (brother == 2 && r(7) < .16f) { w.tone = 1.42f; w.red = 1.06f; w.z0 += .002f; w.z1 += .002f; }      // replaced not long ago
    if (brother == 3 && r(8) < .12f) { w.z0 -= .007f; w.tone *= .84f; } return w;      // a bolt has given way
}
bool vary(Mesh& m, int brother) {
    const size_t n = m.v.size(); std::vector<uint32_t> up(n); std::iota(up.begin(), up.end(), 0u); auto top = [&](uint32_t a) { while (up[a] != a) a = up[a] = up[up[a]]; return a; }; auto join = [&](uint32_t a, uint32_t b) { a = top(a); b = top(b); if (a != b) up[a] = b; };
    std::map<std::array<int, 3>, uint32_t> at; for (uint32_t k = 0; k < n; k++) if (wood(m.v[k])) { const vec3 p = m.v[k].p; auto q = at.emplace(std::array<int, 3>{int(std::lround(p.x * 4000)), int(std::lround(p.y * 4000)), int(std::lround(p.z * 4000))}, k); if (!q.second) join(k, q.first->second); }
    for (size_t k = 0; k + 2 < m.i.size(); k += 3) if (wood(m.v[m.i[k]])) { join(m.i[k], m.i[k + 1]); join(m.i[k], m.i[k + 2]); }
    std::map<uint32_t, std::array<vec3, 2>> box; for (uint32_t k = 0; k < n; k++) if (wood(m.v[k])) { auto [it, fresh] = box.emplace(top(k), std::array<vec3, 2>{m.v[k].p, m.v[k].p}); if (!fresh) { it->second[0] = vmin(it->second[0], m.v[k].p); it->second[1] = vmax(it->second[1], m.v[k].p); } }
    std::map<uint32_t, int> id; int boards = 0; for (auto& q : box) { const vec3 d = q.second[1] - q.second[0], c = (q.second[0] + q.second[1]) * .5f; if (std::max(d.x, d.y) < .7f || std::min(d.x, d.y) > .22f || d.z > .22f) continue; id[q.first] = int(std::lround(c.y * 50)) * 41 + int(std::lround(c.z * 50)) * 1009 + int(std::lround(c.x * 10)) * 7; boards++; }
    if (boards < 3) return false;
    for (uint32_t k = 0; k < n; k++) if (wood(m.v[k])) { auto it = id.find(top(k)); if (it == id.end()) continue; const Way w = way(it->second, brother); const auto& b = box[top(k)]; const bool lx = b[1].x - b[0].x > b[1].y - b[0].y; Vtx& v = m.v[k]; const float f = lx ? (v.p.x - b[0].x) / (b[1].x - b[0].x) : (v.p.y - b[0].y) / (b[1].y - b[0].y);
        v.p.z += mixf(w.z0, w.z1, f); (lx ? v.p.y : v.p.x) += mixf(w.y0, w.y1, f); auto c = [](float q) { return uint8_t(clampf(q + .5f, 0, 255)); }; v.c[0] = c(v.c[0] * w.tone * w.red); v.c[1] = c(v.c[1] * w.tone); v.c[2] = c(v.c[2] * w.tone / w.red); }
    return true;
}
}
void benchBoards(World& w) {
    int kinds = 0, things = 0; const size_t N = w.protos.size();
    for (size_t k = 0; k < N; k++) {
        const std::string name = w.protos[k].name; if ((name.find("bench") == std::string::npos && name.find("table") == std::string::npos && name.find("settee") == std::string::npos) || w.inst[k].size() < 4) continue;
        int bro[4] = {int(k), -1, -1, -1}; bool ok = true; for (int j = 1; j < 4 && ok; j++) { Proto p = w.protos[k]; p.name = name + "~" + char('0' + j); for (int l = 0; l < p.nlod && ok; l++) ok = vary(p.lod[l], j) || l > 1; if (ok) bro[j] = w.addProto(std::move(p)); } if (!ok) continue;
        std::vector<Inst> keep; for (Inst& i : w.inst[k]) { const int j = std::min(3, int(hashf(int(std::lround(i.p.x * 20)), int(std::lround(i.p.y * 20)) + 77) * 4)); if (!j) keep.push_back(i); else w.inst[size_t(bro[j])].push_back(i); things++; } w.inst[k].swap(keep); kinds++;
    }
    fprintf(stderr, "boards: %d kinds of benches and tables, %d of them about\n", kinds, things);
}
