// Loads the meshes authored in Blender (tools/blender) as instanced prototypes.
#include "render.h"
void loadModels(World& w) {
    std::string idx = readText(assetPath("assets/models/index.txt")); size_t p = 0; std::vector<std::string> names; while (p < idx.size()) { size_t e = idx.find('\n', p); if (e == std::string::npos) e = idx.size(); std::string s = idx.substr(p, e - p); while (!s.empty() && (s.back() == '\r' || s.back() == ' ')) s.pop_back(); if (!s.empty() && s[0] != '#') names.push_back(s); p = e + 1; }
    std::vector<Proto> pr(names.size()); std::vector<char> ok(names.size());
    parallelFor(int(names.size()), [&](int k) {
        std::vector<uint8_t> r; if (!packRead(assetPath("assets/models/" + names[k] + ".mdl"), r)) return; Proto& P = pr[k]; P.name = names[k]; Reader d; d.d = std::move(r); P.nlod = d.get<int>(); P.radius = d.get<float>(); for (float& f : P.dist) f = d.get<float>(); P.collide = d.get<int>() != 0; P.shadow = d.get<int>() != 0; d.get<int>();
        for (int l = 0; l < P.nlod && l < 3; l++) { int nv = d.get<int>(), ni = d.get<int>(); P.lod[l].v.resize(nv); memcpy(P.lod[l].v.data(), &d.d[d.p], size_t(nv) * 32); d.p += size_t(nv) * 32; P.lod[l].i.resize(ni); memcpy(P.lod[l].i.data(), &d.d[d.p], size_t(ni) * 4); d.p += size_t(ni) * 4; } ok[k] = 1;
    });
    for (size_t k = 0; k < names.size(); k++) if (ok[k]) w.addProto(std::move(pr[k])); else fprintf(stderr, "model missing: %s\n", names[k].c_str());
}
