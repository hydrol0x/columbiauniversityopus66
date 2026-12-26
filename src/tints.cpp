// Colours that never reach the screen.
//     morningside --tints OUT.txt      a copy of a model may be put down with a colour of its own (World::put), but shaders/gbuffer.vert lays it on only where the corner of the model allows it (ex[1] > .1, or old bronze).
//                                      One line for each model whose copies carry a colour that nothing of the model takes: such a thing stands there in the bare colour of its material, mostly far too light.
#include "world.h"
#include <algorithm>
#include <cstdio>
namespace {
float lin(uint8_t c) { const float x = c / 255.f; return x * x * (x * .3f + .7f); }
}
int tintTest(const World& w, const std::string& file) {
    struct Row { float worth; std::string s; }; std::vector<Row> R; size_t lost = 0;
    for (size_t k = 0; k < w.protos.size() && k < w.inst.size(); k++) {
        const Proto& p = w.protos[k]; if (p.tree || p.foliage || w.inst[k].empty()) continue; size_t takes = 0, n = 0; float own = 0; for (auto& v : p.lod[0].v) { n++; takes += v.ex[1] > 25 || v.mat == M_VERDIGRIS; own += (lin(v.c[0]) + lin(v.c[1]) + lin(v.c[2])) / 3; }
        if (!n || takes) continue; own /= float(n); size_t dyed = 0; float mean = 0; const Inst* first = nullptr; for (auto& i : w.inst[k]) { const float t = (lin(i.c[0]) + lin(i.c[1]) + lin(i.c[2])) / 3; if (t < .85f) { dyed++; mean += t; if (!first) first = &i; } }
        if (!dyed) continue; mean /= float(dyed); lost++; char b[400]; snprintf(b, sizeof b, "%-26s %5zu copies, wanted %.2f of the light it gives now; its corners %.2f; first at %.1f %.1f %.1f, tint %d %d %d, material %d", p.name.c_str(), dyed, mean, own, first->p.x, first->p.y, first->p.z, first->c[0], first->c[1], first->c[2], int(p.lod[0].v[0].mat)); R.push_back({own * (1 - mean), b});
    }
    std::stable_sort(R.begin(), R.end(), [](const Row& a, const Row& b) { return a.worth > b.worth; }); FILE* f = fopen(file.c_str(), "w"); if (!f) return 1; for (auto& r : R) fprintf(f, "%s\n", r.s.c_str()); fclose(f); printf("%zu models drop the colour they are given: %s\n", lost, file.c_str()); return 0;
}
