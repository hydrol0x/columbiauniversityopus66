#include "world.h"
#include "core.h"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <map>
#include <sstream>
#include <unordered_map>
// what clips.cpp looks at: things one could push aside
bool furniture(const std::string& n) {
    static const char* const part[] = {"bench", "trash", "_bin", "bin_", "_can", "basket", "table", "chair", "_seat", "newsbox", "mailbox", "planter", "_tub", "_toter", "np_bin"}; static const char* const no[] = {"tablet", "basketball", "cabin", "canopy", "canes", "candel", "sit_", "planter_tree", "litter", "chapel"};
    for (const char* q : no) if (n.find(q) != std::string::npos) return false; for (const char* q : part) if (n.find(q) != std::string::npos) return true; return n == "exedra_bench";
}
// what --clips-mend found (assets/world/moves.txt): the name of a thing and where it stood, then how far it goes and, on sloping ground, how steeply it lies along its own x and y; or "gone"
void pushAside(World& w) {
    std::vector<uint8_t> d; if (!readFile(assetPath("assets/world/moves.txt"), d)) return; std::istringstream f(std::string(d.begin(), d.end())); std::string l; std::unordered_map<std::string, size_t> id; for (size_t k = 0; k < w.protos.size(); k++) id[w.protos[k].name] = k; size_t n = 0, lost = 0; std::map<size_t, std::vector<uint8_t>> gone;
    while (std::getline(f, l)) { char name[96], to[16]; float x, y, z, a = 0, b = 0, c = 0, sx = 0, sy = 0; if (std::sscanf(l.c_str(), "%95s %f %f %f %15s %f %f %f %f", name, &x, &y, &z, to, &b, &c, &sx, &sy) < 5) continue; const auto it = id.find(name); if (it == id.end()) { lost++; continue; } auto& I = w.inst[it->second]; size_t best = I.size(); float e = .02f; for (size_t i = 0; i < I.size(); i++) { const float q = std::max({std::fabs(I[i].p.x - x), std::fabs(I[i].p.y - y), std::fabs(I[i].p.z - z)}); if (q < e) e = q, best = i; } if (best == I.size()) { lost++; continue; }
        n++; if (!std::strcmp(to, "gone")) { auto& g = gone[it->second]; g.resize(I.size(), 0); g[best] = 1; } else { a = float(std::atof(to)); if (std::strstr(name, "lamp")) for (auto& L : w.lights) { const vec3 d = L.p - I[best].p; if (std::hypot(d.x, d.y) < .35f && d.z > .5f && d.z < 6) L.p = L.p + vec3{a, b, c}; } /* its light goes with it */ I[best].p = I[best].p + vec3{a, b, c}; if ((sx || sy) && !I[best].hw && !I[best].hh) I[best].hw = 100 + sx, I[best].hh = sy; } }
    for (auto& g : gone) { auto& I = w.inst[g.first]; size_t o = 0; for (size_t i = 0; i < I.size(); i++) if (!g.second[i]) I[o++] = I[i]; I.resize(o); } fprintf(stderr, "pushed aside: %zu, not found: %zu\n", n, lost);
}
