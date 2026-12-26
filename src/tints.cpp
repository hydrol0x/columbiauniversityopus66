// Colours that never reach the screen.
//     morningside --tints OUT.txt      a copy of a model may be put down with a colour of its own (World::put), but shaders/gbuffer.vert lays it on only where the corner of the model allows it (ex[1] > .1, or old bronze).
//                                      One line for each model whose copies carry a colour that nothing of the model takes: such a thing stands there in the bare colour of its material, mostly far too light.
#include "world.h"
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <cmath>
namespace {
float lin(uint8_t c) { const float x = c / 255.f; return x * x * (x * .3f + .7f); }
}
int tintTest(const World& w, const std::string& file) {
    struct Row { float worth; std::string s; }; std::vector<Row> R; size_t lost = 0;
    if (const char* e = getenv("AT")) { vec3 q{}; float r = 1; if (sscanf(e, "%f %f %f %f", &q.x, &q.y, &q.z, &r) == 4) for (size_t k = 0; k < w.protos.size() && k < w.inst.size(); k++) for (const Inst& i : w.inst[k]) if (length(i.p - q) < r) printf("%-28s %8.2f %8.2f %7.2f yaw %6.1f half %.2f %.2f scale %.2f corners %zu levels %d to %.0f m\n", w.protos[k].name.c_str(), i.p.x, i.p.y, i.p.z, i.yaw * 57.29578f, i.hw, i.hh, i.scale, w.protos[k].lod[0].v.size(), w.protos[k].nlod, w.protos[k].dist[std::max(0, w.protos[k].nlod - 1)]); }      // which copies stand near a spot: AT="x y z radius" ; FACES=1 adds the fixed surfaces there, one line a triangle
    if (const char* e = getenv("AT"); e && getenv("FACES")) { vec3 q{}; float r = 1; const MeshBuilder& m = w.st; if (sscanf(e, "%f %f %f %f", &q.x, &q.y, &q.z, &r) == 4) for (size_t k = 0; k + 2 < m.i.size(); k += 3) { const Vtx &a = m.v[m.i[k]], &b = m.v[m.i[k + 1]], &c = m.v[m.i[k + 2]]; const vec3 lo{std::min({a.p.x, b.p.x, c.p.x}), std::min({a.p.y, b.p.y, c.p.y}), std::min({a.p.z, b.p.z, c.p.z})}, hi{std::max({a.p.x, b.p.x, c.p.x}), std::max({a.p.y, b.p.y, c.p.y}), std::max({a.p.z, b.p.z, c.p.z})}; if (lo.x > q.x + r || lo.y > q.y + r || lo.z > q.z + r || hi.x < q.x - r || hi.y < q.y - r || hi.z < q.z - r) continue; const vec3 n = normalize(cross(b.p - a.p, c.p - a.p)); printf("face %9zu mat %3d tint %3d %3d %3d ex %3d %3d %3d %3d n %5.2f %5.2f %5.2f  %9.3f %9.3f %8.3f to %9.3f %9.3f %8.3f\n", k / 3, a.mat, a.c[0], a.c[1], a.c[2], a.ex[0], a.ex[1], a.ex[2], a.ex[3], n.x, n.y, n.z, lo.x, lo.y, lo.z, hi.x, hi.y, hi.z); } }
    for (size_t k = 0; k < w.protos.size() && k < w.inst.size(); k++) {
        const Proto& p = w.protos[k]; if (p.tree || p.foliage || w.inst[k].empty()) continue; size_t takes = 0, n = 0; float own = 0; for (auto& v : p.lod[0].v) { n++; takes += v.ex[1] > 25 || v.mat == M_VERDIGRIS; own += (lin(v.c[0]) + lin(v.c[1]) + lin(v.c[2])) / 3; }
        if (!n || takes) continue; own /= float(n); size_t dyed = 0; float mean = 0; const Inst* first = nullptr; for (auto& i : w.inst[k]) { const float t = (lin(i.c[0]) + lin(i.c[1]) + lin(i.c[2])) / 3; if (t < .85f) { dyed++; mean += t; if (!first) first = &i; } }
        if (!dyed) continue; mean /= float(dyed); lost++; char b[400]; snprintf(b, sizeof b, "%-26s %5zu copies, wanted %.2f of the light it gives now; its corners %.2f; first at %.1f %.1f %.1f, tint %d %d %d, material %d", p.name.c_str(), dyed, mean, own, first->p.x, first->p.y, first->p.z, first->c[0], first->c[1], first->c[2], int(p.lod[0].v[0].mat)); R.push_back({own * (1 - mean), b});
    }
    std::stable_sort(R.begin(), R.end(), [](const Row& a, const Row& b) { return a.worth > b.worth; }); FILE* f = fopen(file.c_str(), "w"); if (!f) return 1; for (auto& r : R) fprintf(f, "%s\n", r.s.c_str()); fclose(f); printf("%zu models drop the colour they are given: %s\n", lost, file.c_str()); return 0;
}
// The last step but one of the building: stone, wood and copper set down in a colour that their corners do not let through (cornice brackets, balusters, doors of the streets) get it into the corners themselves.
// Whoever is set down in several colours is made once for each. Glass, screens and lettering use the colour of the copy in ways of their own and stay as they are.
void takeTints(World& w) {
    if (getenv("NOTINTS")) return; size_t models = 0, copies = 0; const size_t K = w.protos.size(); auto stone = [](uint8_t m) { return m == M_LIMESTONE || m == M_GRANITE || m == M_PINKGRANITE || m == M_COPPER || m == M_CONCRETE || m == M_WOOD || m == M_TERRACOTTA || m == M_JURA || m == M_GRANITE_PALE || m == M_CATHSTONE; };
    for (size_t k = 0; k < K; k++) {
        { const Proto& p = w.protos[k]; if (p.tree || p.foliage || p.lod[0].v.empty() || k >= w.inst.size() || w.inst[k].empty() || p.name.compare(0, 4, "txt_") == 0 || p.name == "bn_text" || p.name == "earth_grit") continue; size_t takes = 0, st = 0; float own = 0; for (auto& v : p.lod[0].v) { takes += v.ex[1] > 25 || v.mat == M_VERDIGRIS; st += stone(v.mat); own += lin(v.c[1]); }
          if (takes || st * 10 < p.lod[0].v.size() * 6 || own < .3f * float(p.lod[0].v.size())) continue; }
        struct Group { Tint t; std::vector<Inst> I; }; std::vector<Group> G; for (auto& i : w.inst[k]) { size_t g = 0; for (; g < G.size(); g++) if (std::abs(G[g].t.r - i.c[0]) < 6 && std::abs(G[g].t.g - i.c[1]) < 6 && std::abs(G[g].t.b - i.c[2]) < 6) break; if (g == G.size()) G.push_back({{i.c[0], i.c[1], i.c[2]}, {}}); G[g].I.push_back(i); }
        if (G.size() == 1 && lin(G[0].t.g) > .97f) continue; if (G.size() > 40) { fprintf(stderr, "colours: %s has %zu of them, left alone\n", w.protos[k].name.c_str(), G.size()); continue; } models++; copies += w.inst[k].size();
        std::stable_sort(G.begin(), G.end(), [](const Group& a, const Group& b) { return a.I.size() > b.I.size(); }); const Proto bare = w.protos[k];
        for (size_t g = 0; g < G.size(); g++) { Proto q = bare; for (int l = 0; l < q.nlod; l++) for (auto& v : q.lod[l].v) if (stone(v.mat)) { v.c[0] = uint8_t(v.c[0] * G[g].t.r / 255); v.c[1] = uint8_t(v.c[1] * G[g].t.g / 255); v.c[2] = uint8_t(v.c[2] * G[g].t.b / 255); } for (auto& i : G[g].I) if (i.c[3] == 255) i.c[0] = i.c[1] = i.c[2] = 255;
            if (!g) { w.protos[k] = std::move(q); w.inst[k] = std::move(G[g].I); continue; } q.name += "~" + std::to_string(g); const int id = w.addProto(std::move(q)); if (w.inst.size() <= size_t(id)) w.inst.resize(size_t(id) + 1); w.inst[size_t(id)] = std::move(G[g].I); }
    }
    fprintf(stderr, "colours: %zu models with %zu copies take the colour they were given\n", models, copies);
}
