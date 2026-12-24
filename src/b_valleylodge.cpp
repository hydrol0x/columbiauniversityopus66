// Valley Lodge on the north side of 108th Street, 2022: eleven storeys behind a grid of white panels, two storeys to a square, grey sheet between the upper and the lower window; the stair house at its western end, then one low wing.
// The city's footprint gives the outline and the height (1090749); the north front is read off the drone's film (drone2, 240 s), where the cathedral hides its eastern third; that third and the front on the street repeat the pattern.
#include "frontkit.h"
namespace {
using namespace fk;
const Tint PAN{178, 184, 187}, SHT{96, 94, 102}, FR{54, 56, 60}; const Mat PM = M_PAINT; const float TOP = 66.0f, PAIR = 5.88f, HEAD = 63.85f;
struct Col { float x, hw; bool tall; };      // x: metres east; tall: one opening through both storeys
void windows(Front& F, const std::vector<Col>& cs, float z0, float z1, bool east /* the front runs toward greater x */, float low) {
    std::vector<Op> o; std::vector<char> tall; const float L = F.len(); for (auto& c : cs) { const float u = east ? c.x - F.f.o.x : F.f.o.x - c.x; if (u - c.hw < .2f || u + c.hw > L - .2f) continue; for (int k = 0; k < 6; k++) { const float h = HEAD - PAIR * k; if (h - 4.75f < std::max(z0, low)) break; if (h > z1 - .3f) continue; if (c.tall) o.push_back({u, c.hw, h - 4.75f, h}), tall.push_back(1); else for (float q : {h, h - 2.8f}) o.push_back({u, c.hw, q - 1.95f, q}), tall.push_back(0); } }
    F.wall(0, L, z0, z1, o, PM, PAN, .24f); for (size_t k = 0; k < o.size(); k++) { const Op& a = o[k]; const char* n = a.hw > .95f ? "win_pair" : "win_fixed"; if (!tall[k]) { F.win(n, a, .20f, FR); continue; } F.win(n, {a.x, a.hw, a.z1 - 1.95f, a.z1}, .20f, FR); F.win(n, {a.x, a.hw, a.z0, a.z0 + 1.95f}, .20f, FR); F.box(a.x - a.hw, a.x + a.hw, .17f, .24f, a.z0 + 1.95f, a.z1 - 1.95f, M_ALU, SHT, 8); }
}
void build(World& w) {
    Building* b = hero(w, 1090749); if (!b) return; const Count count(w, "Valley Lodge"); b->hero = true; auto& m = w.st;
    const std::vector<Col> N{{183.5f, .70f, false}, {186.2f, .70f, false}, {189.1f, 1.40f, true}, {192.6f, 1.0f, false}, {195.1f, .72f, false}, {198.7f, 1.40f, true}, {204.0f, .85f, true}, {207.3f, 1.05f, false}, {211.5f, 1.40f, true}, {216.0f, 1.05f, false}, {220.4f, 1.40f, true}, {224.5f, 1.40f, true}, {228.4f, 1.40f, true}, {232.3f, .75f, false}, {235.6f, 1.40f, true}, {242.0f, 1.05f, false}, {246.2f, 1.40f, true}, {250.2f, 1.40f, true}, {254.4f, 1.05f, false}, {258.6f, 1.40f, true}, {262.8f, 1.40f, true}, {266.8f, .75f, false}};
    // round the outline as the city draws it, seen from above against the clock: street, east end, and the garden side in its three steps
    struct Edge { vec2 a, c; float z1; }; const float Y = -740.1f, W1 = 182.3f; const Edge E[] = {{{W1, Y}, {269, Y}, TOP}, {{269, Y}, {269, -716.8f}, TOP}, {{269, -716.8f}, {239.8f, -716.8f}, TOP}, {{239.8f, -716.8f}, {239.8f, -718.4f}, TOP}, {{239.8f, -718.4f}, {202.9f, -718.4f}, TOP}, {{202.9f, -718.4f}, {202.9f, -719.8f}, TOP}, {{202.9f, -719.8f}, {W1, -719.8f}, TOP}, {{W1, -719.8f}, {W1, Y}, TOP},
        {{177.6f, Y}, {W1, Y}, 54.9f}, {{W1, -719.8f}, {177.6f, -719.8f}, 54.9f}, {{177.6f, -719.8f}, {177.6f, Y}, 56.2f}};
    for (auto& e : E) { Front F(w, e.a, e.c, e.z1); const float L = F.len(), g = std::min(F.ground(0), F.ground(L)); const vec2 d = (e.c - e.a) * (1 / L); const bool street = d.x > .5f; float z0 = g - .5f;
        if (street) { z0 = std::max(F.ground(0), F.ground(L)) + 4.3f; const int n = std::max(1, int(L / 5.2f + .5f)); std::vector<Op> o; for (int k = 0; k < n; k++) o.push_back({L * (k + .5f) / n, L / n * .5f - .45f, z0 - 3.9f, z0 - .75f}); F.wall(0, L, g - .5f, z0, o, M_GRANITE, {120, 118, 116}, .3f); for (auto& a : o) for (int s = -1; s < 2; s += 2) F.win("win_fixed", {a.x + s * a.hw / 2, a.hw / 2, a.z0, a.z1}, .24f, FR); F.box(0, L, -.12f, .02f, z0 - .1f, z0 + .16f, M_ALU, SHT, 0); }
        if (std::fabs(d.x) > .5f) windows(F, L < 6 ? std::vector<Col>{{180.0f, 1.35f, true}} : N, z0, e.z1, d.x > 0, z0 + .3f);
        else { std::vector<Op> o; if (e.z1 == TOP && L > 15 && e.a.x < 200) for (float u : {4.f, 8.f, 12.f, 16.f}) for (int k = 0; k < 9; k++) if (const float h = HEAD - PAIR / 2 * k; h > 58 || h - 1.95f > z0 + 3) o.push_back({u, .45f, h - 1.95f, h}); F.wall(0, L, z0, e.z1, o, PM, PAN, .24f); for (auto& a : o) F.win("win_fixed", a, .20f, FR); }
        F.box(-.03f, L + .03f, -.04f, .30f, e.z1 - .16f, e.z1, M_ALU, {206, 210, 212}, 0); F.in(); m.tint = PAN; m.quad({L, .30f, e.z1 - .95f}, {0, .30f, e.z1 - .95f}, {0, .30f, e.z1 - .1f}, {L, .30f, e.z1 - .1f}, PM); F.out(); }
    m.frame({0, 0, 0}); m.tint = {150, 152, 154}; const float r = TOP - .9f; m.poly({{W1, Y, r}, {269, Y, r}, {269, -716.8f, r}, {239.8f, -716.8f, r}, {239.8f, -718.4f, r}, {202.9f, -718.4f, r}, {202.9f, -719.8f, r}, {W1, -719.8f, r}}, M_CITYROOF); m.poly({{177.6f, Y, 54.1f}, {W1, Y, 54.1f}, {W1, -719.8f, 54.1f}, {177.6f, -719.8f, 54.1f}}, M_CITYROOF); m.tint = {};
    boxW(w, {204.0f, -729.5f, r}, {213.8f, -718.45f, 69.5f}, PM, PAN, 16); boxW(w, {197.0f, -731.0f, r}, {204.0f, -719.85f, 71.5f}, PM, PAN, 16); boxW(w, {W1 + .02f, -726.0f, r}, {184.7f, -719.82f, 69.0f}, PM, PAN, 16);      // lift, stair and plant rooms flush with the garden front
    for (vec2 p : {vec2{191, -729}, vec2{222, -728}, vec2{231, -732}, vec2{247, -727}, vec2{258, -731}}) w.put("ac_unit_roof", {p.x, p.y, r}, 0); for (vec2 p : {vec2{188, -733}, vec2{217, -722}, vec2{236, -724}, vec2{252, -735}, vec2{264, -722}}) w.put("roof_vent", {p.x, p.y, r}, 0);
}
static Own reg({1090749}, build);
}
