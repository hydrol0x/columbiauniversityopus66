// The apartment house of 1912 at the north-east corner of Amsterdam Avenue and 119th Street (BIN 1059510), seen from the campus over the bridge and Revson Plaza: tan brick over two storeys of stone,
// the two upper storeys pale brick between white terracotta piers, under a parapet that rises in a low hump over every pair in the middle. Storeys, windows, belts and the crown measured in tour 962 to 986 s
// and sept 804 s; courts and back guessed.
#include "frontkit.h"
#include "shops.h"
#include "blocks.h"
using namespace fk;
namespace {
const Tint TAN{198, 166, 138}, TAN2{208, 180, 154}, CREAM{232, 218, 186}, TC{236, 233, 226}, TCD{212, 206, 194}, ST{230, 224, 210}, BACK{176, 158, 148}, SH{58, 52, 48}; const Mat BM = M_BRICK_PALE, T = M_PALESTONE;
const float H0 = 68.45f, P = 3.15f, WH = 1.88f, ZB = 40.85f, Z2 = 59.72f, Z1 = 62.85f, ZF = 69.55f, ZT = 70.5f, SW = .56f;      // head of the top windows, storey, height of a window, top of the stone, the two belts, foot and top of the parapet, half a window
struct Bay { float c, hw; };      // a front part with a single, a pair and a single
std::vector<float> xs(const Bay& b) { return {b.c - b.hw + 1.65f, b.c - .80f, b.c + .80f, b.c + b.hw - 1.65f}; }
// the hump over the pair: height above the parapet at u metres from its middle
float rise(float u) { u = std::fabs(u); return u < 1.35f ? .62f : u > 2.35f ? 0 : .62f * (.5f + .5f * std::cos((u - 1.35f) * PI)); }
void crown(Front& F, const std::vector<Bay>& B) {
    const float L = F.len(); MeshBuilder& b = F.b; for (auto& q : B) {
        const float l = std::max(0.f, q.c - q.hw), r = std::min(L, q.c + q.hw); std::vector<float> X{l}; for (int k = 0; k <= 16; k++) X.push_back(q.c - 2.4f + 4.8f * k / 16); X.push_back(r); F.in();
        for (size_t k = 0; k + 1 < X.size(); k++) { const float x = X[k], y = X[k + 1], a = ZT + rise(x - q.c), c = ZT + rise(y - q.c); const bool mid = std::fabs((x + y) / 2 - q.c) < 1.5f; b.tint = TC; b.quad({x, -.02f, ZF}, {y, -.02f, ZF}, {y, -.02f, c}, {x, -.02f, a}, T); if (mid) { b.tint = CREAM; b.quad({x, -.026f, ZF + .22f}, {y, -.026f, ZF + .22f}, {y, -.026f, c - .22f}, {x, -.026f, a - .22f}, BM); } b.tint = BACK; b.quad({y, .32f, ZF - .3f}, {x, .32f, ZF - .3f}, {x, .32f, a}, {y, .32f, c}, BM);
            b.tint = TC; b.quad({x, -.14f, a}, {y, -.14f, c}, {y, -.14f, c + .13f}, {x, -.14f, a + .13f}, T); b.quad({x, -.14f, a + .13f}, {y, -.14f, c + .13f}, {y, .38f, c + .15f}, {x, .38f, a + .15f}, T); b.quad({x, -.02f, a}, {y, -.02f, c}, {y, -.14f, c}, {x, -.14f, a}, T); }      // face, back, coping
        // openwork of the parapet: little sunk panels between posts
        for (int s = -1; s < 2; s += 2) for (int k = 0; k < 4; k++) { const float x = q.c + s * (1.95f + (k + .5f) * (q.hw - 2.2f) / 4), h = (q.hw - 2.2f) / 8 - .07f; if (x - h < .1f || x + h > L - .1f) continue; b.tint = TCD; b.quad({x - h, -.024f, ZF + .27f}, {x + h, -.024f, ZF + .27f}, {x + h, -.024f, ZT - .1f}, {x - h, -.024f, ZT - .1f}, T); }
        // blind arch over the pair with a shield in it
        const float zc = H0 + .22f, R = 1.42f, HT = 1.12f; const int N = 12; for (int k = 0; k < N; k++) { const float a = PI - PI * k / N, c = PI - PI * (k + 1) / N; auto p = [&](float t, float s, float y) { return vec3{q.c + std::cos(t) * R * s, y, zc + std::sin(t) * HT * s}; }; b.tint = TC; b.quad(p(a, .84f, -.13f), p(c, .84f, -.13f), p(c, 1, -.13f), p(a, 1, -.13f), T); b.quad(p(a, 1, -.13f), p(c, 1, -.13f), p(c, 1, .0f), p(a, 1, .0f), T); b.quad(p(a, .84f, -.04f), p(c, .84f, -.04f), p(c, .84f, -.13f), p(a, .84f, -.13f), T); b.tint = TCD; b.tri({q.c, -.04f, zc}, p(c, .84f, -.04f), p(a, .84f, -.04f), T); }
        F.out(); if (F.w.proto("cartouche") >= 0) F.put("cartouche", q.c, -.05f, zc + .42f, .42f, .40f, TC); }
}
void front(World& w, Front& F, float z0, const std::vector<Bay>& B, bool rich, bool shops) {
    const float L = F.len(), ga = F.ground(0), gc = F.ground(L); std::vector<float> X; for (auto& q : B) for (float x : xs(q)) if (x - SW > .15f && x + SW < L - .15f) X.push_back(x);
    std::vector<Op> st, br, mid, up; for (int k = 0; k < 11; k++) for (float x : X) { const float h = H0 - P * k; Op o{x, SW, h - WH, h}; if (const float g = F.ground(x) + .72f; o.z0 < g) { if (h - g < 1.05f) continue; o.z0 = g; /* the lowest windows are shorter where the street has risen */ } (h < ZB ? st : h < Z2 ? br : h < Z1 ? mid : up).push_back(o); }
    float zs = z0; if (shops) { zs = std::max(ga, gc) + 3.75f; if (shopWall(w, 1059510, F.f, true)) { shopFloor(w, {1059510, F.f, z0, ga, gc, zs, M_LIMESTONE, ST}); for (size_t k = 0; k < st.size();) if (st[k].z0 < zs + .3f) st.erase(st.begin() + long(k)); else k++; } else zs = z0; }
    F.wall(0, L, zs, ZB, st, M_LIMESTONE, ST, .24f, 0, .52f); F.wall(0, L, ZB, Z2, br, BM, TAN, .2f); F.wall(0, L, Z2, Z1, mid, BM, TAN2, .2f); F.wall(0, L, Z1, ZF, up, rich ? T : BM, rich ? TC : CREAM, .22f);
    for (auto* v : {&st, &br, &mid, &up}) for (auto& o : *v) { F.win("win_dh", o, .13f, SH); F.trim(v == &st ? "tr_plain" : "tr_sill", o, TC); } F.aged(br, Z2, .45f, {160, 142, 124});
    F.band(ZB - .1f, .45f, .22f, M_LIMESTONE, ST); F.band(Z2 - .08f, .26f, .12f, T, TC); F.band(Z1 - .05f, .55f, rich ? .30f : .12f, T, TC); F.band(ZF - .08f, .24f, rich ? .16f : .08f, T, TC);
    if (!rich) { F.wall(0, L, ZF, ZT, {}, BM, CREAM, 0); F.box(-.02f, L + .02f, -.07f, .34f, ZT - .02f, ZT + .13f, T, TC, 0); F.in(); w.st.tint = BACK; w.st.quad({L, .32f, ZF - .3f}, {0, .32f, ZF - .3f}, {0, .32f, ZT}, {L, .32f, ZT}, BM); F.out(); return; }
    crown(F, B); std::vector<float> Q; for (auto& q : B) { const float l = q.c - q.hw, r = q.c + q.hw; for (float x : {l + .42f, (l + 1.65f + q.c - .8f) / 2, (r - 1.65f + q.c + .8f) / 2, r - .42f}) if (Q.empty() || x - Q.back() > .9f) Q.push_back(x); }
    for (float x : Q) if (x > .3f && x < L - .3f) { F.box(x - .30f, x + .30f, -.10f, .02f, Z1 + .5f, ZF - .06f, T, TC, 8 | 16 | 32); for (float s : {-.17f, .17f}) F.box(x + s - .055f, x + s + .055f, -.15f, -.09f, Z1 + .62f, ZF - .3f, T, TC, 8); F.box(x - .50f, x + .50f, -.27f, .02f, Z1 - .52f, Z1 - .04f, T, TC, 8); F.box(x - .42f, x + .42f, -.16f, .02f, Z1 - .74f, Z1 - .52f, T, TCD, 8); }      // piers of the crown, and the heavy blocks under the belt that carry them
    for (auto& o : up) if (o.z1 < H0 - 1 && o.z0 > 63) F.box(o.x - SW - .04f, o.x + SW + .04f, -.035f, .02f, o.z1 + .2f, o.z1 + P - WH - .22f, BM, CREAM, 8);      // pale brick between the two storeys
}
void build(World& w) {
    fk::Count cn(w, "Laureate Hall"); Building* b = hero(w, 1059510); if (!b) return; b->hero = true; blockParts(w); MeshBuilder& m = w.st; const float D = .75f;
    for (auto& s : b->surf) if (s.t == 'R') { auto p = s.p; const bool flat = p[0].z < 72; if (flat) for (auto& q : p) q.z -= D; m.frame({0, 0, 0}); m.tint = flat ? Tint{134, 130, 124} : Tint{112, 110, 106}; m.poly(p, M_CITYROOF); } m.tint = {}; roofKit(w, *b, D, 30);
    for (auto& q : facesDown(*b, D)) { Front F(w, q); const float L = F.len(); const int s = sideOf(q.f); const vec3 c = F.at(L / 2, 0, 0); const bool low = q.z0 < 45;
        if (s == 3 && c.x < 150 && L > 15) front(w, F, q.z0, {{L * .25f, L * .25f}, {L * .75f, L * .25f}}, true, true);
        else if (s == 0 && c.y < 151 && L > 8 && L < 13) { front(w, F, q.z0, {{L / 2, L / 2}}, c.x < 160, false); if (c.x > 160) F.aged({}, ZF, .4f); }
        else { std::vector<Op> o; const bool court = c.y < 163 && L > 3; const int n = s & 1 || L > 4 ? std::max(1, int(L / 3.4f)) : 0; if (L > 2.2f) for (int k = 0; k < 11; k++) for (int j = 0; j < n; j++) { const float x = L * (j + .5f) / n, h = H0 - P * k; if (h > q.z1 - .5f || h - WH < q.z0 + .2f || h - WH < F.ground(x) + 1.2f) continue; if (L / n > 2.9f) { o.push_back({x - .72f, .5f, h - WH, h}); o.push_back({x + .72f, .5f, h - WH, h}); } else o.push_back({x, .5f, h - WH, h}); }
            const Tint t = court ? Tint{146, 124, 116} : Tint{168, 146, 136}; const Mat M_ = M_BRICK_BUFF; F.wall(0, L, q.z0, q.z1, o, M_, t, .16f); for (auto& a : o) { F.win("win_dh", a, .1f, SH); F.trim("tr_sill", a, TCD); } if (low) F.aged(o, q.z1, .5f, {130, 118, 108}); if (court) F.band(Z1, .3f, .08f, T, TCD); if (q.z1 < 72) F.box(-.02f, L + .02f, -.05f, .30f, q.z1 - .02f, q.z1 + .10f, M_CONCRETE, {176, 170, 160}, 0); if (q.z1 < 72) { F.in(); m.tint = BACK; m.quad({L, .28f, q.z1 - D - .1f}, {0, .28f, q.z1 - D - .1f}, {0, .28f, q.z1}, {L, .28f, q.z1}, M_); F.out(); }
            if (s == 0 && low && c.y > 160 && L > 4 && c.x < 166) { const float g = F.ground(L / 2); F.box(L / 2 - 1.7f, L / 2 + 1.7f, -.22f, .02f, g - .3f, g + 3.5f, M_LIMESTONE, ST, 8); F.put("door_wood", L / 2, -.24f, g + 1.35f, .9f, 1.3f, {60, 44, 36}); houseDoor(w, q.f, L / 2, g, {52, 62, 76}, false); } } }
}
Own reg({1059510}, build);
}
