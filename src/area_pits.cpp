// Nothing stands in the earth of a street tree: hydrants, meters, sign posts and boxes that the city's lists put inside the frame of a pit move along the kerb to its nearer end.
#include "campus.h"
namespace {
void build(World& w) {
    struct Pit { vec2 c, u; float s; }; std::vector<Pit> pits; int n = 0;
    for (size_t k = 0; k < w.protos.size(); k++) if (w.protos[k].name.rfind("planter_tree_pit", 0) == 0) for (auto& i : w.inst[k]) pits.push_back({{i.p.x, i.p.y}, {std::cos(i.yaw), std::sin(i.yaw)}, i.scale});
    for (size_t k = 0; k < w.protos.size(); k++) { const std::string& s = w.protos[k].name; if (s.rfind("parking_rail_", 0) == 0) continue; /* their plates are drawn in place (area_streetsigns.cpp) and stayed hanging in the air */ if (s != "hydrant" && s != "muni_meter" && s != "parking_sign" && s != "mailbox" && s != "newsbox" && s != "bike_rack" && s.rfind("parking_", 0) != 0) continue;
        for (auto& i : w.inst[k]) for (auto& p : pits) { const vec2 d = vec2{i.p.x, i.p.y} - p.c; const float a = dot(d, p.u), b = d.x * -p.u.y + d.y * p.u.x, L = 1.35f * p.s; if (std::fabs(a) > L + .12f || std::fabs(b) > .85f * p.s) continue;
            const vec2 q = p.c + p.u * ((a < 0 ? -1 : 1) * (L + .38f)) + vec2{-p.u.y, p.u.x} * b; i.p.z += w.groundZ(q.x, q.y) - w.groundZ(i.p.x, i.p.y); i.p.x = q.x; i.p.y = q.y; n++; break; } }
    fprintf(stderr, "tree pits: %zu, %d things beside them moved out\n", pits.size(), n);
}
Own reg({}, build, 2);
}
