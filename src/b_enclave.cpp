// The two apartment buildings of 2015 on the north edge of the cathedral close, 113th Street (BIN 1089808 and 1090570): dark glass behind upright fins of pale precast concrete, whose front edges
// lean out to a knee four storeys below the roof and back again. Outline and height from the survey, fins counted in the aerial picture, their shape from the drone film (drone1, 154 s).
#include "frontkit.h"
using namespace fk;
namespace {
const Tint FIN{214, 216, 220}, PAN{186, 188, 192}, DK{58, 60, 64}, FR{52, 54, 58}; const float TOP = 82.6f, ST = 2.96f; const int NS = 15; const Mat PC = M_PALESTONE;
// the outer edge of a fin as (height, distance before the glass)
const std::vector<vec2> EDGE{{38.2f, 1.5f}, {56.f, 1.05f}, {70.6f, 2.6f}, {84.3f, 1.35f}};
const std::vector<vec2> FLAT{{38.2f, .62f}, {84.3f, .62f}};      // on the south they stand upright and shallow
void fin(Front& F, float x, float hw, float scale, float zLow) { const std::vector<vec2>& EDGE = scale < 1 ? FLAT : ::EDGE; if (scale < 1) scale = 1; F.in(); MeshBuilder& b = F.b; b.tint = FIN; std::vector<vec3> p; auto Y = [&](float d) { return -d * scale; }; for (size_t k = 0; k + 1 < EDGE.size(); k++) { vec2 a = EDGE[k], c = EDGE[k + 1]; if (c.x <= zLow) continue; if (a.x < zLow) a = {zLow, mixf(a.y, c.y, (zLow - a.x) / (c.x - a.x))}; const float ya = Y(a.y), yc = Y(c.y);
        b.quad({x - hw, ya, a.x}, {x + hw, ya, a.x}, {x + hw, yc, c.x}, {x - hw, yc, c.x}, PC); b.quad({x - hw, .05f, a.x}, {x - hw, ya, a.x}, {x - hw, yc, c.x}, {x - hw, .05f, c.x}, PC); b.quad({x + hw, ya, a.x}, {x + hw, .05f, a.x}, {x + hw, .05f, c.x}, {x + hw, yc, c.x}, PC); }
    const float yt = Y(EDGE.back().y), zt = EDGE.back().x; b.quad({x - hw, yt, zt}, {x + hw, yt, zt}, {x + hw, .05f, zt}, {x - hw, .05f, zt}, PC); b.quad({x + hw, .05f, TOP - .6f}, {x - hw, .05f, TOP - .6f}, {x - hw, .05f, zt}, {x + hw, .05f, zt}, PC); F.out(); }
// glass between the fins, one pane and one casement to a bay, a dark sheet over the edge of each floor
void glass(Front& F, float bay0, float bay, int n, bool fins, float scale) { const float L = F.len(), g = std::min(F.ground(0), F.ground(L)); std::vector<Op> o; for (int k = 0; k < NS; k++) { const float zf = TOP - .55f - (k + 1) * ST; if (zf < g + .3f) break; o.push_back({L / 2, L / 2 - .02f, zf + .42f, zf + ST - .12f}); } F.wall(0, L, g - .6f, TOP, o, M_PAINT, DK, 0); for (auto& q : o) for (int k = 0; k < n; k++) { const float a = std::max(.02f, bay0 + bay * k), c = std::min(L - .02f, bay0 + bay * (k + 1)); if (c - a < .4f) continue; F.win("win_fixed2", {(a + c) / 2, (c - a) / 2, q.z0, q.z1}, .02f, FR); }
    if (fins) for (int k = 0; k <= n; k++) { const float x = bay0 + bay * k; if (x > -.1f && x < L + .1f) fin(F, clampf(x, .2f, L - .2f), .22f, scale, g - .4f); } }
// end wall: a sheet of precast standing above the roof like the fins, a pale strip at each floor and a duller panel between; on the widest one the outer half is a window in each storey
void end(Front& F) { const float L = F.len(), g = std::min(F.ground(0), F.ground(L)), T = TOP + 1.7f; const bool W = sideOf(F.f) == 3; std::vector<Op> o; const float hw = 1.45f, c = W ? 1.75f : L - 1.75f; if (L > 5.3f) for (int k = 0; k < NS; k++) { const float zf = TOP - .55f - (k + 1) * ST; if (zf < g + .3f) break; o.push_back({c, hw, zf + .55f, zf + ST - .35f}); }
    F.wall(0, L, g - .6f, T, o, PC, PAN, .35f); for (auto& q : o) for (int k = 0; k < 3; k++) F.win("win_fixed", {q.x - q.hw + q.hw * 2 * (k + .5f) / 3, q.hw / 3, q.z0, q.z1}, .30f, FR); for (int k = 0; k <= NS; k++) { const float z = TOP - .55f - k * ST; if (z < g) break; F.box(0, L, -.05f, .02f, z - .3f, z + .5f, PC, FIN); } for (float e : {0.f, L - .42f}) F.box(e, e + .42f, -.07f, .02f, g - .6f, T, PC, FIN); F.in(); F.b.tint = FIN; F.b.box({0, 0, TOP - .6f}, {L, .42f, T}, PC, 4); F.out(); }
void house(World& w, int bin, const std::vector<vec2>& P, const std::vector<int>& kind, int nN, int nS) {      // kind of each side: 0 plain glass, 1 fins, 2 end wall
    Building* b = hero(w, bin); if (!b) return; b->hero = true; MeshBuilder& m = w.st;
    for (size_t k = 0; k < P.size(); k++) { Front F(w, P[k], P[(k + 1) % P.size()], TOP); const float L = F.len(); if (kind[k] == 2) end(F); else { const int n = kind[k] == 1 ? (sideOf(F.f) == 2 ? nN : nS) : std::max(1, int(L / 3.3f + .5f)); glass(F, 0, L / n, n, kind[k] == 1, sideOf(F.f) == 2 ? 1.f : .8f); } }
    m.frame({0, 0, 0}); m.tint = {150, 146, 138}; std::vector<vec3> r; for (auto& p : P) r.push_back({p.x, p.y, TOP - .5f}); m.poly(r, M_CITYROOF); Path in{P, true}; m.tint = FIN; m.sweep(in.p, true, {{0, TOP - .02f}, {.06f, TOP - .02f}, {.06f, TOP + .1f}, {-.35f, TOP + .1f}, {-.35f, TOP - .6f}}, 0, PC); m.tint = {};
}
void build(World& w) { fk::Count cn(w, "enclave");
    house(w, 1089808, {{171.4f, -382.6f}, {243.0f, -382.6f}, {243.0f, -380.6f}, {249.6f, -380.6f}, {249.6f, -374.f}, {256.8f, -374.f}, {256.8f, -367.6f}, {164.6f, -367.6f}, {164.6f, -373.1f}, {167.7f, -373.1f}, {167.7f, -378.3f}, {171.4f, -378.3f}}, {1, 0, 0, 2, 0, 2, 1, 2, 0, 2, 0, 2}, 24, 20);
    house(w, 1090570, {{291.8f, -382.8f}, {308.9f, -382.8f}, {308.9f, -367.8f}, {278.0f, -367.8f}, {278.0f, -374.f}, {285.3f, -374.f}, {285.3f, -380.7f}, {291.8f, -380.7f}}, {1, 2, 1, 2, 0, 2, 0, 0}, 8, 5);
    // roofs: white boxes for the lifts, long runs of pipe and small cooling plant
    const Tint WH{162, 162, 159}, GY{170, 174, 174}; for (vec4 q : {vec4{227.f, -380.4f, 238.f, -371.f}, vec4{184.6f, -377.8f, 189.4f, -371.f}, vec4{238.6f, -373.8f, 244.f, -371.2f}, vec4{295.2f, -382.f, 302.f, -375.6f}, vec4{280.f, -373.2f, 287.f, -370.2f}}) { boxW(w, {q.x, q.y, 82}, {q.z, q.w, 85.4f}, M_PAINT, WH, 16); boxW(w, {q.x - .15f, q.y - .15f, 85.4f}, {q.z + .15f, q.w + .15f, 85.55f}, M_PAINT, WH, 0); }
    for (vec4 q : {vec4{194.f, -376.f, 204.f, -372.4f}, vec4{209.f, -375.f, 215.f, -372.f}, vec4{209.f, -379.6f, 218.f, -377.f}, vec4{172.f, -376.f, 178.f, -373.f}, vec4{286.f, -381.f, 291.f, -375.2f}}) { boxW(w, {q.x, q.y, 82.5f}, {q.z, q.w, 84.1f}, M_PAINT, GY, 16); for (float x = q.x + 1; x < q.z - .6f; x += 1.7f) { w.st.tint = DK; w.st.cyl({x, (q.y + q.w) / 2, 84.1f}, {x, (q.y + q.w) / 2, 84.2f}, .55f, .55f, 10, M_PAINT); } }
    w.st.tint = GY; w.st.tube({{178.f, -372.f, 83.2f}, {184.f, -372.f, 83.2f}, {184.f, -370.4f, 83.2f}, {226.f, -370.4f, 83.2f}, {226.f, -380.f, 83.2f}, {206.f, -380.6f, 83.2f}}, .22f, 8, M_PAINT); w.st.tint = {};
}
Own reg({1089808, 1090570}, build);
}
