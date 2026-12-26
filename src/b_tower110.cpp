// The apartment tower of 1990 between 110th and 111th Street, west of Amsterdam Avenue: dark red brick, a white band at every floor, greenish glazed bays at the corners (drone2, 230 to 250 s).
// The survey gives its walls; the north front is read off the film, the other three follow its pattern. Its low wings on the streets stay with the plain blocks.
#include "frontkit.h"
namespace {
using namespace fk;
const Tint RED{148, 96, 98}, WHT{250, 248, 244}, GRN{168, 192, 184}; const float LOW = 44.8f, P = 2.73f, B1 = 91.2f, TOP = 95.8f; const Mat BR = M_BRICK_PALE;      // pale sheet, dark tint: the maroon of the film has more blue than the red sheet can give; a part of that blue is the haze of the air shot: at {149, 94, 107} it looked magenta from the pavement
struct Bay { float at, hw; bool glass; };
void build(World& w) {
    Building* b = hero(w, 1056982); if (!b) return; const Count count(w, "tower at 110th Street"); b->hero = false; std::vector<Building::Surf> keep; struct Wall { vec2 a, c; float z0, z1; }; std::vector<Wall> walls;
    for (auto& s : b->surf) { float lo = 1e9f, hi = -1e9f; for (auto& p : s.p) lo = std::min(lo, p.z), hi = std::max(hi, p.z); if (s.t != 'W' || hi < 50) { keep.push_back(s); continue; }
        vec3 n; vec2 a{s.p[0].x, s.p[0].y}, c = a; for (size_t i = 0; i < s.p.size(); i++) { n += cross(s.p[i], s.p[(i + 1) % s.p.size()]); const vec2 q{s.p[i].x, s.p[i].y}; if (length(q - vec2{s.p[0].x, s.p[0].y}) > length(c - a)) c = q; } n = normalize(n); if (n.x * (c.y - a.y) - n.y * (c.x - a.x) < 0) std::swap(a, c); walls.push_back({a, c, std::max(lo, LOW), hi});
        if (lo < LOW - 1) { for (auto& p : s.p) p.z = std::min(p.z, LOW); keep.push_back(s); } }
    b->surf.swap(keep);
    static const std::vector<Bay> N{{28.62f, 1.3f, true}, {24.95f, .85f, false}, {21.8f, .5f, false}, {19.7f, .5f, false}, {16.1f, 1.3f, true}}, E{{-446.3f, 1.25f, true}, {-450.6f, .85f, false}, {-453.3f, .5f, false}, {-457.2f, 1.2f, true}}, So{{13.1f, .85f, false}, {18.2f, .5f, false}, {21.4f, 1.2f, false}, {26.9f, 1.3f, true}}, We{{-458.4f, 1.0f, false}, {-453.8f, .5f, false}, {-451.2f, .5f, false}, {-446.0f, 1.0f, true}};
    for (auto& q : walls) { Front F(w, q.a, q.c, 95.8f); const float L = F.len(); if (L < .3f) continue; const vec2 d = (q.c - q.a) * (1 / L); const bool ns = std::fabs(d.x) > .5f, crown = q.z0 > 95.f; std::vector<Op> o; std::vector<char> glass;
        if (!crown) for (auto& y : ns ? d.x < 0 ? N : So : d.y > 0 ? E : We) { const float x = ns ? (y.at - q.a.x) * d.x : (y.at - q.a.y) * d.y; if (x - y.hw < .25f || x + y.hw > L - .25f) continue; for (int k = -1; k < 18; k++) { if (k < 0 && q.z1 < TOP - .5f) continue; const float z = k < 0 ? 92.4f : B1 - P * k; if (k == 0 && q.z1 > TOP - .5f) continue; if (z < q.z0 - .7f || z + 2.3f > q.z1 - .3f || (q.z0 < LOW + 2 && z + (y.glass ? .24f : .58f) < LOW + 1.15f) /* behind the parapet of the low front */) continue; o.push_back({x, y.hw, z + (y.glass ? .24f : .68f), z + 2.16f}); glass.push_back(y.glass); } }
        F.wall(0, L, q.z0, q.z1, o, BR, RED, .14f); for (size_t k = 0; k < o.size(); k++) { F.win(glass[k] || o[k].hw > .8f ? "win_pair" : "win_dh", o[k], .09f, glass[k] ? GRN : Tint{196, 198, 194}); if (!glass[k]) F.box(o[k].x - o[k].hw - .05f, o[k].x + o[k].hw + .05f, -.05f, .02f, o[k].z0 - .10f, o[k].z0, M_LIMESTONE, WHT); }
        if (crown) { for (float z : {100.5f, 103.6f}) if (z > q.z0 + .2f && z < q.z1 - .5f) F.box(0, L, -.05f, .02f, z, z + .26f, M_LIMESTONE, WHT); } else for (int k = -1; k < 18; k++) if (const float z = k < 0 ? 94.95f : B1 - P * k; z > q.z0 - .1f && z < q.z1 - .4f && !(q.z0 < LOW + 2 && z < LOW + 1.05f)) F.box(-.05f, L + .05f, -.07f, .02f, z, z + .19f, M_LIMESTONE, WHT);
        F.box(-.08f, L + .08f, -.10f, .30f, q.z1, q.z1 + .24f, M_LIMESTONE, WHT, 0); }
}
static Own reg({}, build);      // not among the owned: its wings and roofs are dressed like those of its neighbours
}
