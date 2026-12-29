#include <filesystem>
// Loads the meshes authored in Blender (tools/blender) as instanced prototypes.
#include "render.h"
#include "vehicles.h"
static int vehicleKind(const std::string& n) { static const std::pair<const char*, int> K[] = {{"van_cargo", 17}, {"bus_coach", 18}, {"bus_school", 19}, {"ebike_ride", 20}, {"car_sedan_b", 12}, {"car_suv_b", 13}, {"car_minivan", 14}, {"car_pickup", 15}, {"truck_refuse", 16}, {"car_sedan", 1}, {"car_suvl", 8}, {"car_suv", 2}, {"car_hatch", 3}, {"car_taxi", 4}, {"van_delivery", 5}, {"van_shuttle", 6}, {"bus_mta", 7}, {"truck_box", 9}, {"food_truck", 10}, {"truck_kitchen", 11}}; for (auto& k : K) if (n.rfind(k.first, 0) == 0) return k.second; return 0; }
// the vertices of the wheels, so that gbuffer.vert can turn them: all that lies within the tyre's radius round an axle and outside the housing
static void markWheels(Proto& P) {
    const Kind* K = nullptr; for (auto& k : KIND_OF) if (P.name == k.n) K = &k; if (!K) return; float in = 1e9f; for (auto& M : P.lod) for (auto& v : M.v) if (v.mat == M_RUBBER && v.p.z > .1f) in = std::min(in, std::fabs(v.p.x));
    for (auto& M : P.lod) for (auto& v : M.v) { const float y = std::fabs(v.p.y + K->wf) < std::fabs(v.p.y + K->wr) ? v.p.y + K->wf : v.p.y + K->wr; v.ex[0] = std::fabs(v.p.x) > in - .004f && (K->hw > .5f || std::fabs(v.p.x) < .06f) /* not the pedal beside the wheel */ && v.mat != M_CARPAINT && y * y + (v.p.z - K->R) * (v.p.z - K->R) < (K->R + .004f) * (K->R + .004f) ? 252 : 0; }
}
// The flat dark patch under a car, which shaders/car.glsl lets fade out round body and tyres (shade() in tools/blender/street_cars.py). The three cars modelled through and through came without it: in traffic, where the baked map of the
// open sky does not know them, they hung over the road as soon as the sun was away
static void underCar(Proto& P) {
    const Kind* K = nullptr; for (auto& k : KIND_OF) if (P.name == k.n) K = &k; if (!K || K->hw < .5f) return; const float x = K->hw + .45f, y = K->hl + .45f; for (int l = 0; l < P.nlod && l < 3; l++) {
        Mesh& M = P.lod[l]; bool has = false; for (auto& v : M.v) has = has || (v.mat == M_RUBBER && std::fabs(v.p.z - .03f) < .002f && std::fabs(v.p.x) > K->hw + .2f); if (has || M.v.empty()) continue; const uint32_t o = uint32_t(M.v.size());
        for (vec2 q : {vec2{-x, -y}, {x, -y}, {x, y}, {-x, y}}) { Vtx v{}; v.p = {q.x, q.y, .03f}; v.n = packN({0, 0, 1}); v.c[0] = v.c[1] = v.c[2] = 40; v.mat = M_RUBBER; M.v.push_back(v); } for (uint32_t i : {0u, 1u, 2u, 0u, 2u, 3u}) M.i.push_back(o + i); }
}
// lenses of traffic lights by their colours (tools/blender/street_nyc.py), lit ones and dark ones alike: gbuffer.vert picks the one that is on
static void markLenses(Proto& P) {
    static const struct { Tint t; int e; } L[] = {{{255, 38, 26}, 3}, {{92, 20, 16}, 3}, {{255, 190, 30}, 2}, {{100, 66, 12}, 2}, {{40, 255, 150}, 1}, {{14, 74, 52}, 1}, {{255, 120, 40}, 4}, {{250, 250, 245}, 5}}; static const Tint LIT[] = {{}, {40, 255, 150}, {255, 170, 24}, {255, 38, 26}, {255, 104, 28}, {236, 240, 255}};
    for (auto& M : P.lod) for (auto& v : M.v) for (auto& q : L) if (std::abs(v.c[0] - q.t.r) < 3 && std::abs(v.c[1] - q.t.g) < 3 && std::abs(v.c[2] - q.t.b) < 3 && (v.mat == M_SIGN || v.mat == M_SASH)) { v.mat = M_SIGN; v.ex[0] = uint8_t(q.e); v.ex[3] = 240; v.c[0] = LIT[q.e].r; v.c[1] = LIT[q.e].g; v.c[2] = LIT[q.e].b; break; }
}
void loadModels(World& w) {
    std::vector<std::string> names; std::error_code ec; for (auto& e : std::filesystem::directory_iterator(assetPath("assets/models"), ec)) if (e.path().extension() == ".mdl") names.push_back(e.path().stem().string()); std::sort(names.begin(), names.end());
    std::vector<Proto> pr(names.size()); std::vector<char> ok(names.size());
    parallelFor(int(names.size()), [&](int k) {
        std::vector<uint8_t> r; if (!packRead(assetPath("assets/models/" + names[k] + ".mdl"), r)) return; Proto& P = pr[k]; P.name = names[k]; Reader d; d.d = std::move(r); P.nlod = d.get<int>(); P.vehicle = vehicleKind(names[k]); P.radius = d.get<float>(); for (float& f : P.dist) f = d.get<float>(); P.collide = d.get<int>() != 0; P.shadow = d.get<int>() != 0; d.get<int>();
        for (int l = 0; l < P.nlod && l < 3; l++) { int nv = d.get<int>(), ni = d.get<int>(); P.lod[l].v.resize(nv); memcpy(P.lod[l].v.data(), &d.d[d.p], size_t(nv) * 32); for (auto& v : P.lod[l].v) { if (v.mat == M_CARPAINT) v.ex[1] = 255; if (v.p.z < -.02f && names[k].rfind("subway_", 0) == 0) v.ex[2] = uint8_t(v.ex[2] * std::exp(v.p.z * .95f)); } d.p += size_t(nv) * 32; P.lod[l].i.resize(ni); memcpy(P.lod[l].i.data(), &d.d[d.p], size_t(ni) * 4); d.p += size_t(ni) * 4; } for (auto& v : P.lod[0].v) if (P.vehicle && v.mat == M_CARGLASS && v.ex[3] >= 30) { P.clear = true; break; } if (P.vehicle) { underCar(P); if (!P.clear) markWheels(P); P.body = .01f; P.dist[0] = std::min(P.dist[0], 16.f); P.dist[1] = std::min(P.dist[1], 55.f); }      // each car picks its version by its own distance, not the whole row by the nearest
        if (names[k].rfind("campus_lamp", 0) == 0) { P.body = .01f; P.shadowLod = 2; }      // a post is drawn as fine as its own distance asks, not as the nearest of its lawn; its shadow needs eight sides
        if (names[k].rfind("sig_", 0) == 0 || names[k] == "nyc_signal") markLenses(P); ok[k] = 1;
    });
    for (size_t k = 0; k < names.size(); k++) if (ok[k]) w.addProto(std::move(pr[k])); else fprintf(stderr, "model missing: %s\n", names[k].c_str());
    // From afar cars of one size are one shape, so they share a draw; in the outermost shadow map all of about one size do.
    static const char* const alike[][3] = {{"car_sedan_b", "car_sedan", "car_sedan"}, {"car_hatch", "", "car_sedan"}, {"car_suv_b", "car_suv", "car_suv"}, {"car_taxi", "", "car_suv"}, {"car_minivan", "", "car_suv"}, {"car_suvl", "", "car_suv"}, {"car_pickup", "", "car_suv"}, {"van_shuttle", "", "van_delivery"}, {"van_cargo", "", "van_delivery"}, {"truck_kitchen", "", "truck_box"}, {"food_truck", "", "truck_box"}, {"moped_b", "moped", "moped"}};
    for (auto& a : alike) if (const int k = w.proto(a[0]); k >= 0) { if (*a[1]) w.protos[size_t(k)].farAs = w.proto(a[1]); w.protos[size_t(k)].shadeAs = w.proto(a[2]); }
}
