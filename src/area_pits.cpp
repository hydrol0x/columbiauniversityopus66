// Nothing stands in the earth of a street tree: hydrants, meters, sign posts and boxes that the city's lists put inside the frame of a pit move along the kerb to its nearer end.
// And a tree that grows out of a lawn has no pit with a guard: those are taken away again, for some lawns are laid only after the streets.
#include "campus.h"
#include <unordered_map>
namespace {
// the material of the uppermost ground at each place, -1: none
std::vector<int> groundAt(const World& w, const std::vector<vec2>& P) {
    auto key = [](int i, int j) { return j * 4096 + i; }; auto c8 = [](float x) { return int(std::floor(x / 8)); }; std::unordered_map<int, std::vector<uint32_t>> at; for (size_t k = 0; k < P.size(); k++) at[key(c8(P[k].x), c8(P[k].y))].push_back(uint32_t(k));
    std::vector<int> mat(P.size(), -1); std::vector<float> top(P.size(), -1e9f), base(P.size()); for (size_t k = 0; k < P.size(); k++) base[k] = w.groundZ(P[k].x, P[k].y); auto& V = w.st.v; auto& I = w.st.i;
    for (size_t k = 0; k + 2 < I.size(); k += 3) {
        const vec3 a = V[I[k]].p, b = V[I[k + 1]].p, c = V[I[k + 2]].p, n = cross(b - a, c - a); if (std::fabs(n.z) < .01f || std::fabs(n.z) < .8f * length(n)) continue; const vec3 lo = vmin(a, vmin(b, c)), hi = vmax(a, vmax(b, c));
        for (int j = c8(lo.y); j <= c8(hi.y); j++) for (int i = c8(lo.x); i <= c8(hi.x); i++) { auto it = at.find(key(i, j)); if (it == at.end()) continue;
            for (uint32_t q : it->second) { const vec2 p = P[q]; const float u = ((p.x - a.x) * (c.y - a.y) - (p.y - a.y) * (c.x - a.x)) / n.z, v = ((b.x - a.x) * (p.y - a.y) - (b.y - a.y) * (p.x - a.x)) / n.z; if (u < 0 || v < 0 || u + v > 1) continue;
                const float z = a.z + (b.z - a.z) * u + (c.z - a.z) * v; if (std::fabs(z - base[q]) < 2.5f && z > top[q]) { top[q] = z; mat[q] = V[I[k]].mat; } } } }
    return mat;
}
int offLawns(World& w) {
    std::vector<vec2> P; auto pit = [&](size_t k) { return w.protos[k].name.rfind("planter_tree_pit", 0) == 0; }; for (size_t k = 0; k < w.protos.size(); k++) if (pit(k)) for (auto& i : w.inst[k]) P.push_back({i.p.x, i.p.y});
    const auto mat = groundAt(w, P); size_t q = 0; int n = 0; for (size_t k = 0; k < w.protos.size(); k++) if (pit(k)) { auto& I = w.inst[k]; size_t to = 0; for (size_t i = 0; i < I.size(); i++, q++) { if (getenv("PITS")) fprintf(stderr, "ground of pit %.1f %.1f: %d\n", P[q].x, P[q].y, mat[q]); if (mat[q] == M_LAWN || mat[q] == M_IVY || mat[q] == M_LITTER) { if (getenv("PITS")) fprintf(stderr, "offlawn %.1f %.1f\n", P[q].x, P[q].y); n++; continue; } I[to++] = I[i]; } I.resize(to); }
    return n;
}
void build(World& w) {
    struct Pit { vec2 c, u; float s; }; std::vector<Pit> pits; int n = 0; const int grass = offLawns(w);
    for (size_t k = 0; k < w.protos.size(); k++) if (w.protos[k].name.rfind("planter_tree_pit", 0) == 0) for (auto& i : w.inst[k]) pits.push_back({{i.p.x, i.p.y}, {std::cos(i.yaw), std::sin(i.yaw)}, i.scale});
    for (size_t k = 0; k < w.protos.size(); k++) { const std::string& s = w.protos[k].name; if (s.rfind("parking_rail_", 0) == 0) continue; /* their plates are drawn in place (area_streetsigns.cpp) and stayed hanging in the air */ if (s != "hydrant" && s != "muni_meter" && s != "parking_sign" && s != "mailbox" && s != "newsbox" && s != "bike_rack" && s.rfind("parking_", 0) != 0) continue;
        for (auto& i : w.inst[k]) for (auto& p : pits) { const vec2 d = vec2{i.p.x, i.p.y} - p.c; const float a = dot(d, p.u), b = d.x * -p.u.y + d.y * p.u.x, L = 1.35f * p.s; if (std::fabs(a) > L + .12f || std::fabs(b) > .85f * p.s) continue;
            const vec2 q = p.c + p.u * ((a < 0 ? -1 : 1) * (L + .38f)) + vec2{-p.u.y, p.u.x} * b; i.p.z += w.groundZ(q.x, q.y) - w.groundZ(i.p.x, i.p.y); i.p.x = q.x; i.p.y = q.y; n++; break; } }
    fprintf(stderr, "tree pits: %zu, %d more would have stood on lawns, %d things beside them moved out\n", pits.size(), grass, n);
}
Own reg({}, build, 2);
}
