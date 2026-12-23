#include <filesystem>
// Loads the meshes authored in Blender (tools/blender) as instanced prototypes.
#include "render.h"
void loadModels(World& w) {
    std::vector<std::string> names; std::error_code ec; for (auto& e : std::filesystem::directory_iterator(assetPath("assets/models"), ec)) if (e.path().extension() == ".mdl") names.push_back(e.path().stem().string()); std::sort(names.begin(), names.end());
    std::vector<Proto> pr(names.size()); std::vector<char> ok(names.size());
    parallelFor(int(names.size()), [&](int k) {
        std::vector<uint8_t> r; if (!packRead(assetPath("assets/models/" + names[k] + ".mdl"), r)) return; Proto& P = pr[k]; P.name = names[k]; Reader d; d.d = std::move(r); P.nlod = d.get<int>(); P.radius = d.get<float>(); for (float& f : P.dist) f = d.get<float>(); P.collide = d.get<int>() != 0; P.shadow = d.get<int>() != 0; d.get<int>();
        for (int l = 0; l < P.nlod && l < 3; l++) { int nv = d.get<int>(), ni = d.get<int>(); P.lod[l].v.resize(nv); memcpy(P.lod[l].v.data(), &d.d[d.p], size_t(nv) * 32); for (auto& v : P.lod[l].v) { if (v.mat == M_CARPAINT) v.ex[1] = 255; if (v.p.z < -.02f && names[k] == "subway_entrance") v.ex[2] = uint8_t(v.ex[2] * std::exp(v.p.z * .95f)); } d.p += size_t(nv) * 32; P.lod[l].i.resize(ni); memcpy(P.lod[l].i.data(), &d.d[d.p], size_t(ni) * 4); d.p += size_t(ni) * 4; } ok[k] = 1;
    });
    for (size_t k = 0; k < names.size(); k++) if (ok[k]) w.addProto(std::move(pr[k])); else fprintf(stderr, "model missing: %s\n", names[k].c_str());
}
